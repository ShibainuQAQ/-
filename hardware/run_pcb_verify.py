#!/usr/bin/env python3
"""Morse Wave Mini Phase 4-A local/static and real-result PCB QA.

--self-test checks JavaScript syntax, exact frozen JSON embedding, project guards,
forbidden APIs, board/artwork geometry, every unique candidate envelope layout,
and negative parser/geometry cases. It never invokes EDA or claims fabrication QA.

--result hardware/pcb_build_result.json independently verifies real build evidence,
decodes manufacturing/preview artifacts, and writes pcb_real_qa_report.json.
Missing DRC, rules, thermal visual proof, NPTH drill, either preview, or any GUI
release gate is a hard failure. Stdlib only; no EDA/order/Git operation is done.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import copy
import hashlib
import io
import itertools
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
JS_PATH = ROOT / "hardware" / "build_pcb.js"
SPEC_PATH = ROOT / "hardware" / "schematic_netlist_spec.json"
BOARD_PATH = ROOT / "assets" / "board_outline.json"
ART_PATH = ROOT / "assets" / "front_artwork_primitives.json"
PHASE2_REPORT_PATH = ROOT / "docs" / "handoff" / "phase2_geom_report.json"
STATIC_REPORT = ROOT / "hardware" / "pcb_static_qa_report.json"
REAL_REPORT = ROOT / "hardware" / "pcb_real_qa_report.json"
GERBER_OUT = ROOT / "output" / "gerber" / "morse-wave-mini-gerber.zip"
TOP_PNG_OUT = ROOT / "output" / "previews" / "pcb_top_preview.png"
BOTTOM_PNG_OUT = ROOT / "output" / "previews" / "pcb_bottom_preview.png"
PDF_OUT = ROOT / "output" / "morse-wave-mini-pcb.pdf"
PROJECT_UUID = "870dbc7b710447098ba4cbff68b8d7ea"
SCHEMATIC_UUID = "fb6c973f7632c091"
MIL_PER_MM = 1000 / 25.4
PHYSICAL = {"BT1", "BZ1", "U1", "SW1", "D1", "R1", "R2", "C1", "C2"}
TESTPOINTS = {f"TP{i}" for i in range(1, 6)}
FIXED_RECTS = {
    "BT1": [2.2, 8.2, 25.7, 23.3],
    "BZ1": [27.8, 10.0, 39.8, 22.0],
    "U1": [28.0, 1.2, 34.5, 7.6],
    "SW1": [35.9, 1.4, 40.1, 4.6],
    "D1": [36.4, 5.2, 38.4, 6.45],
    "R1": [9.0, 1.2, 11.0, 2.45],
}


class QaError(ValueError):
    """A missing, inconsistent, or unsafe evidence field."""


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def embedded_json(js: str, marker: str) -> Any:
    match = re.search(
        rf"/\* {re.escape(marker)}_BEGIN \*/\s*(\{{.*?\}})\s*/\* {re.escape(marker)}_END \*/",
        js,
        flags=re.DOTALL,
    )
    if not match:
        raise QaError(f"{marker}: markers/JSON object not found")
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise QaError(f"{marker}: invalid embedded JSON: {exc}") from exc


def point(value: Iterable[float]) -> tuple[float, float]:
    x, y = value
    if not math.isfinite(x) or not math.isfinite(y):
        raise QaError(f"non-finite point {value!r}")
    return float(x), float(y)


def distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def point_segment_distance(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return distance(p, a)
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def orient(a, b, c) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segments_intersect(a, b, c, d) -> bool:
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if ((o1 > 1e-10 and o2 < -1e-10) or (o1 < -1e-10 and o2 > 1e-10)) and (
        (o3 > 1e-10 and o4 < -1e-10) or (o3 < -1e-10 and o4 > 1e-10)
    ):
        return True
    return (
        (abs(o1) <= 1e-10 and point_segment_distance(c, a, b) <= 1e-10)
        or (abs(o2) <= 1e-10 and point_segment_distance(d, a, b) <= 1e-10)
        or (abs(o3) <= 1e-10 and point_segment_distance(a, c, d) <= 1e-10)
        or (abs(o4) <= 1e-10 and point_segment_distance(b, c, d) <= 1e-10)
    )


def segment_distance(a, b, c, d) -> float:
    if segments_intersect(a, b, c, d):
        return 0.0
    return min(
        point_segment_distance(a, c, d), point_segment_distance(b, c, d),
        point_segment_distance(c, a, b), point_segment_distance(d, a, b),
    )


def board_sdf(p) -> float:
    qx, qy = abs(p[0] - 21) - 18, abs(p[1] - 12) - 9
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - 3


def rect_corners(rect):
    x0, y0, x1, y1 = rect
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rect_overlap(a, b) -> bool:
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-9


def rect_point_distance(rect, p) -> float:
    dx = max(rect[0] - p[0], 0, p[0] - rect[2])
    dy = max(rect[1] - p[1], 0, p[1] - rect[3])
    return math.hypot(dx, dy)


def segment_rect_intersects(a, b, rect) -> bool:
    x0, y0, x1, y1 = rect
    if any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in (a, b)):
        return True
    corners = rect_corners(rect)
    return any(segments_intersect(a, b, corners[i], corners[(i + 1) % 4]) for i in range(4))


def expand_rect(rect, amount):
    return [rect[0] - amount, rect[1] - amount, rect[2] + amount, rect[3] + amount]


def pad_shape_mm(pad) -> tuple[float, float, float]:
    shape = pad.get("shape")
    if not isinstance(shape, list) or not shape:
        raise QaError(f"{pad.get('endpoint')}: missing pad shape")
    kind = shape[0]
    if kind in {"ELLIPSE", "OVAL", "RECT"} and len(shape) >= 3:
        w, h = float(shape[1]) / MIL_PER_MM, float(shape[2]) / MIL_PER_MM
    elif kind == "NGON" and len(shape) >= 2:
        w = h = float(shape[1]) / MIL_PER_MM
    else:
        raise QaError(f"{pad.get('endpoint')}: unsupported pad shape {shape!r}")
    if w <= 0 or h <= 0:
        raise QaError(f"{pad.get('endpoint')}: non-positive pad dimensions")
    return w, h, -math.radians(float(pad.get("rotation") or 0))


def pad_corners(pad, extra=0.0):
    w, h, angle = pad_shape_mm(pad)
    c, s = math.cos(angle), math.sin(angle)
    hw, hh = w / 2 + extra, h / 2 + extra
    return [
        (pad["x"] + x * c - y * s, pad["y"] + x * s + y * c)
        for x, y in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    ]


def segment_pad_intersects(a, b, pad, gap) -> bool:
    w, h, angle = pad_shape_mm(pad)
    c, s = math.cos(angle), math.sin(angle)
    def local(p):
        dx, dy = p[0] - pad["x"], p[1] - pad["y"]
        return dx * c + dy * s, -dx * s + dy * c
    return segment_rect_intersects(local(a), local(b), [-w / 2 - gap, -h / 2 - gap, w / 2 + gap, h / 2 + gap])


def validate_board(board: dict[str, Any]) -> dict[str, Any]:
    errors = []
    if board.get("schema") != "morse-wave.board-outline.v1" or board.get("units") != "mm":
        errors.append("board schema/units mismatch")
    if board.get("width") != 42.0 or board.get("height") != 24.0 or board.get("corner_radius") != 3.0:
        errors.append("board must be 42x24mm R3")
    contour = board.get("outer_contour", [])
    if len(contour) != 8 or sum(p["type"] == "line" for p in contour) != 4 or sum(p["type"] == "arc" for p in contour) != 4:
        errors.append("outline must contain four lines and four arcs")
    current = None
    max_gap = 0.0
    first = None
    for index, primitive in enumerate(contour):
        if primitive["type"] == "line":
            start, end = point(primitive["start"]), point(primitive["end"])
        else:
            center = point(primitive["center"])
            radius, a0, a1 = primitive["radius"], math.radians(primitive["start_angle_deg"]), math.radians(primitive["end_angle_deg"])
            start = center[0] + radius * math.cos(a0), center[1] + radius * math.sin(a0)
            end = center[0] + radius * math.cos(a1), center[1] + radius * math.sin(a1)
            if radius != 3.0 or abs((primitive["end_angle_deg"] - primitive["start_angle_deg"]) - 90) > 1e-9:
                errors.append(f"arc {index}: expected R3 +90 degrees")
        if first is None:
            first = start
        if current is not None:
            max_gap = max(max_gap, distance(current, start))
        current = end
    if first is not None and current is not None:
        max_gap = max(max_gap, distance(current, first))
    if max_gap > 1e-6:
        errors.append(f"outline closure gap {max_gap}")
    holes = board.get("npth_holes", [])
    if holes != [{"type": "circle", "center": [4.5, 4.5], "diameter": 3.2, "radius": 1.6, "plated": False}]:
        errors.append("NPTH must be independent D3.2 at (4.5,4.5), plated=false")
    return {"pass": not errors, "errors": errors, "closureMaxGapMm": max_gap}


def artwork_segments(primitives):
    for primitive in primitives:
        if primitive["type"] == "polyline":
            pts = [point(p) for p in primitive["points"]]
            if primitive.get("closed"):
                pts.append(pts[0])
            for a, b in zip(pts, pts[1:]):
                yield a, b, primitive["width"]


def validate_artwork(art: dict[str, Any], phase2: dict[str, Any]) -> dict[str, Any]:
    errors = []
    layers = art.get("layers", {})
    expected_counts = {"TOP_COPPER_DARKWAVE": 48, "TOP_SILK_MAINWAVE": 9, "ENIG_ACCENTS": 4}
    counts = {name: len(layers.get(name, [])) for name in expected_counts}
    if counts != expected_counts:
        errors.append(f"art primitive counts {counts} != {expected_counts}")
    if art.get("enig_accents_default_visible") is not False:
        errors.append("ENIG accents must default off")
    if art.get("default_visible_layers") != ["TOP_COPPER_DARKWAVE", "TOP_SILK_MAINWAVE"]:
        errors.append("default visible art layers mismatch")
    metrics = {"copperMinSpacingMm": math.inf, "copperBoardMarginMm": math.inf, "copperHoleMarginMm": math.inf,
               "silkMinBoardMarginMm": math.inf, "silkMinHoleCenterMarginMm": math.inf}
    dark = list(artwork_segments(layers.get("TOP_COPPER_DARKWAVE", [])))
    copper = dark + list(artwork_segments(layers.get("ENIG_ACCENTS", [])))
    for index, (a, b, width) in enumerate(copper):
        if width < 0.20:
            errors.append(f"copper art {index}: width {width}<0.20")
        for p in (a, b):
            metrics["copperBoardMarginMm"] = min(metrics["copperBoardMarginMm"], -board_sdf(p) - width / 2)
            metrics["copperHoleMarginMm"] = min(metrics["copperHoleMarginMm"], distance(p, (4.5, 4.5)) - 1.6 - width / 2)
        # Darkwave bars are independent; ENIG segments within one closed diamond
        # intentionally share vertices and must not be treated as foreign copper.
        if index < len(dark):
            for c, d, other_width in copper[index + 1:]:
                metrics["copperMinSpacingMm"] = min(metrics["copperMinSpacingMm"], segment_distance(a, b, c, d) - (width + other_width) / 2)
    if metrics["copperMinSpacingMm"] < 0.20:
        errors.append(f"darkwave spacing {metrics['copperMinSpacingMm']}<0.20")
    if metrics["copperBoardMarginMm"] < 0.30:
        errors.append(f"darkwave board margin {metrics['copperBoardMarginMm']}<0.30")
    if metrics["copperHoleMarginMm"] < 1.0:
        errors.append(f"darkwave hole copper margin {metrics['copperHoleMarginMm']}<1.0")
    for primitive in layers.get("TOP_SILK_MAINWAVE", []):
        width = primitive.get("stroke_width", primitive.get("width"))
        if width is None or width < 0.15:
            errors.append(f"silk width missing/too small: {primitive}")
        if primitive["type"] == "text":
            if primitive.get("height", 0) < 1.0:
                errors.append(f"silk text height <1.0: {primitive}")
            x, y = point(primitive["position"])
            height = primitive["height"]
            rect = [x, y, x + len(primitive["text"]) * height * 0.65, y + height]
            for p in rect_corners(rect):
                metrics["silkMinBoardMarginMm"] = min(metrics["silkMinBoardMarginMm"], -board_sdf(p) - width / 2)
                metrics["silkMinHoleCenterMarginMm"] = min(metrics["silkMinHoleCenterMarginMm"], distance(p, (4.5, 4.5)) - width / 2)
        else:
            for a, b, line_width in artwork_segments([primitive]):
                metrics["silkMinBoardMarginMm"] = min(metrics["silkMinBoardMarginMm"], -board_sdf(a) - line_width / 2, -board_sdf(b) - line_width / 2)
                metrics["silkMinHoleCenterMarginMm"] = min(metrics["silkMinHoleCenterMarginMm"], point_segment_distance((4.5, 4.5), a, b) - line_width / 2)
    if metrics["silkMinBoardMarginMm"] < 0.50:
        errors.append(f"silk board margin {metrics['silkMinBoardMarginMm']}<0.50")
    if metrics["silkMinHoleCenterMarginMm"] < 3.10:
        errors.append(f"silk NPTH-center margin {metrics['silkMinHoleCenterMarginMm']}<3.10")
    for name in ("TOP_COPPER_DARKWAVE", "TOP_SILK_MAINWAVE"):
        if phase2.get("artwork_primitive_counts", {}).get(name) != counts[name]:
            errors.append(f"Phase-2 count mismatch for {name}")
    if phase2.get("overall_pass") is not True:
        errors.append("Phase-2 geometry report is not passed")
    return {"pass": not errors, "errors": errors, "counts": counts,
            "metrics": {key: (None if math.isinf(value) else value) for key, value in metrics.items()}}


def envelope_for(designator, layout, assignment):
    if designator in layout["fixed"]:
        return layout["fixed"][designator]["rect"]
    if designator.startswith("TP"):
        item = next(item for item in layout["testPads"]["items"] if item["designator"] == designator)
        w, h = layout["testPads"]["size"]
        return [item["x"] - w / 2, item["y"] - h / 2, item["x"] + w / 2, item["y"] + h / 2]
    x, y = assignment[designator]
    w, h = layout["variables"][designator]["size"]
    return [x - w / 2, y - h / 2, x + w / 2, y + h / 2]


def validate_layout_assignment(layout, assignment):
    errors = []
    names = sorted(PHYSICAL | TESTPOINTS)
    boxes = {name: envelope_for(name, layout, assignment) for name in names}
    for a, b in itertools.combinations(names, 2):
        if rect_overlap(boxes[a], boxes[b]):
            errors.append(f"envelope overlap {a}/{b}")
    for name, rect in boxes.items():
        if any(board_sdf(p) > -0.50 for p in rect_corners(rect)):
            errors.append(f"{name}: board envelope margin <0.50mm")
        clearance = rect_point_distance(rect, (4.5, 4.5)) - 1.6
        if clearance < 2.0 - 1e-9:
            errors.append(f"{name}: NPTH edge clearance {clearance}<2.0mm")
    return errors


def validate_layouts(layout: dict[str, Any]) -> dict[str, Any]:
    errors = []
    for name, rect in FIXED_RECTS.items():
        fixed = layout.get("fixed", {}).get(name, {})
        if fixed.get("rect") != rect:
            errors.append(f"{name}: frozen rect changed")
        elif not (math.isclose(fixed.get("x"), (rect[0] + rect[2]) / 2) and math.isclose(fixed.get("y"), (rect[1] + rect[3]) / 2)):
            errors.append(f"{name}: anchor is not envelope center")
    items = layout.get("testPads", {}).get("items", [])
    expected_nets = ["VCC", "GND", "SWDIO", "SWCLK", "NRST"]
    expected_labels = ["3V3", "GND", "DIO", "CLK", "RST"]
    if layout.get("testPads", {}).get("size") != [1.2, 1.5] or len(items) != 5:
        errors.append("SWD test-pad count/size mismatch")
    else:
        if [item["net"] for item in items] != expected_nets or [item["label"] for item in items] != expected_labels:
            errors.append("SWD labels/nets mismatch")
        for index, item in enumerate(items):
            if not math.isclose(item["x"], 15.1 + 2 * index) or not math.isclose(item["y"], 2.00):
                errors.append(f"TP{index + 1}: coordinate/pitch mismatch")
    passing = []
    failing = []
    variables = layout.get("variables", {})
    try:
        candidates = [variables[name]["candidates"] for name in ("C1", "C2", "R2")]
        for c1, c2, r2 in itertools.product(*candidates):
            assignment = {"C1": c1, "C2": c2, "R2": r2}
            if len({tuple(value) for value in assignment.values()}) != 3:
                continue
            layout_errors = validate_layout_assignment(layout, assignment)
            (passing if not layout_errors else failing).append({"assignment": assignment, "errors": layout_errors})
    except (KeyError, TypeError) as exc:
        errors.append(f"candidate layout schema: {exc}")
    if not passing:
        errors.append("no unique candidate assignment passes mechanical envelope precheck")
    return {"pass": not errors, "errors": errors, "uniqueCandidateCount": len(passing) + len(failing),
            "passingCandidateCount": len(passing), "passingAssignments": passing,
            "failingCandidateCount": len(failing), "failingAssignments": failing}


def validate_javascript(js: str, spec, board, art) -> dict[str, Any]:
    checks = {}
    errors = []
    def check(name, condition, detail):
        checks[name] = {"pass": bool(condition), "detail": detail}
        if not condition:
            errors.append(f"{name}: {detail}")
    for marker, expected in (("EMBEDDED_TRUTH_JSON", spec), ("EMBEDDED_BOARD_JSON", board), ("EMBEDDED_ARTWORK_JSON", art)):
        try:
            actual = embedded_json(js, marker)
            check(marker, actual == expected, "exact source JSON match" if actual == expected else "embedded JSON differs")
        except QaError as exc:
            check(marker, False, str(exc))
    try:
        layout = embedded_json(js, "EMBEDDED_LAYOUT_JSON")
    except QaError as exc:
        layout = {}
        errors.append(str(exc))
    required = [
        "eda.dmt_Project.getCurrentProjectInfo", "SAFE_ABORT", "eda.dmt_Project.openProject(PROJECT_UUID)",
        "eda.dmt_EditorControl.openDocument", "eda.dmt_EditorControl.waitForDocumentReady",
        "eda.pcb_Document.importChanges(SCHEMATIC_UUID, true)", "eda.pcb_Document.setCanvasOrigin(0, 0)",
        "component.getAllPins()", "eda.pcb_PrimitivePad.get(padId)", "getState_PadNumber()",
        "eda.pcb_PrimitivePolyline.create('', BOARD_OUTLINE", "['ROUND', mm(holeSpec.diameter)]",
        "eda.pcb_PrimitivePad.create(MULTI", "eda.pcb_PrimitiveLine.create(conn.net, seg.layer",
        "eda.pcb_PrimitivePour.create('GND'", "preserveSilos", "rebuildAllCopperRegions",
        "eda.pcb_Drc.checkDetailed({includeGroups: true})", "eda.pcb_ManufactureData.getGerberFile",
        "eda.pcb_ManufactureData.getPdfFile", "eda.dmt_EditorControl.getCurrentRenderedAreaImage",
        "divergenceAngle: 90", "topPreviewBase64: null", "bottomPreviewBase64: null",
        "darkWaveSolderMaskOpenings: 0", "cliArgs.enableEnigAccents === true",
    ]
    missing = [token for token in required if token not in js]
    check("required_api_and_fail_closed_tokens", not missing, missing)
    forbidden_patterns = {
        "order_or_payment_api": r"eda\.pcb_ManufactureData\.(?:place\w*Order|get\w*OrderUrl)",
        "git_mutation": r"git\s+(?:commit|push)",
        "filesystem_dialog": r"sys_FileSystem\.saveFile",
        "project_creation": r"dmt_Project\.createProject",
        "arbitrary_drc_schema_write": r"overwriteCurrentRuleConfiguration\s*\(",
        "external_process": r"child_process|require\s*\(\s*['\"](?:fs|path|process)['\"]",
    }
    present = [name for name, pattern in forbidden_patterns.items() if re.search(pattern, js)]
    check("no_forbidden_or_unsafe_calls", not present, present)
    for exact in (PROJECT_UUID, SCHEMATIC_UUID, "PCB1", "1000 / 25.4", "NPTH_SIGNAL_CLEAR_MM = 1.50",
                  "NPTH_COPPER_CLEAR_MM = 1.00", "VIA_DIAMETER_MM = 0.60", "VIA_HOLE_MM = 0.30",
                  "POWER_WIDTH_MM = 0.40", "SIGNAL_WIDTH_MM = 0.20"):
        check(f"literal_{exact}", exact in js, exact)
    guard = js.find("eda.dmt_Project.getCurrentProjectInfo")
    opened = js.find("eda.dmt_Project.openProject(PROJECT_UUID)")
    imported = js.find("eda.pcb_Document.importChanges(SCHEMATIC_UUID, true)")
    empty = js.find("empty_pcb_precheck")
    check("guard_precedes_open_import", -1 < guard < opened < imported and -1 < empty < imported,
          {"guard": guard, "open": opened, "empty": empty, "import": imported})
    check("async_iife", js.lstrip().startswith("/*") and "(async () => {" in js and js.rstrip().endswith("})();"), "async IIFE return value")
    node = shutil.which("node")
    if node:
        completed = subprocess.run([node, "--check", str(JS_PATH)], capture_output=True, text=True, timeout=30, check=False)
        node_result = {"run": True, "pass": completed.returncode == 0, "returnCode": completed.returncode,
                       "stdout": completed.stdout.strip(), "stderr": completed.stderr.strip()}
    else:
        node_result = {"run": False, "pass": False, "error": "node executable not found"}
    checks["node_syntax_check"] = node_result
    if not node_result["pass"]:
        errors.append(f"node_syntax_check: {node_result}")
    return {"pass": not errors, "errors": errors, "checks": checks, "layout": layout}


def verify_drc(raw: Any) -> dict[str, Any]:
    errors = []
    if not isinstance(raw, dict):
        return {"pass": False, "errors": ["detailed DRC is not an object"]}
    allowed_states = {"notChecked", "checking", "passed", "failed", "incomplete"}
    state = raw.get("state")
    if state not in allowed_states:
        errors.append(f"unknown DRC state {state!r}")
    if state != "passed":
        errors.append(f"DRC state is {state}, not passed")
    if raw.get("failedItems") != 0:
        errors.append(f"DRC failedItems={raw.get('failedItems')}; result incomplete/failed")
    if raw.get("totalCount") != 0:
        errors.append(f"DRC totalCount={raw.get('totalCount')}, expected 0")
    violations = raw.get("violations")
    if not isinstance(violations, list):
        errors.append("DRC violations is not an array")
    elif violations:
        errors.append(f"DRC contains {len(violations)} violations")
        for index, violation in enumerate(violations):
            if not isinstance(violation, dict) or not all(key in violation for key in ("ruleName", "errorType", "layerIds", "position", "globalIndex")):
                errors.append(f"DRC violation {index} lacks documented fields")
    return {"pass": not errors, "errors": errors, "state": state, "totalCount": raw.get("totalCount"),
            "failedItems": raw.get("failedItems"), "violationCount": len(violations) if isinstance(violations, list) else None,
            "violations": violations}


def decode_base64(raw: Any, label: str) -> bytes:
    if not isinstance(raw, str) or not raw.strip():
        raise QaError(f"{label}: missing/non-string base64")
    try:
        data = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise QaError(f"{label}: invalid base64: {exc}") from exc
    if not data:
        raise QaError(f"{label}: empty decoded data")
    return data


def classify_gerber(names: list[str]) -> dict[str, list[str]]:
    categories = {"topCopper": [], "bottomCopper": [], "topMask": [], "bottomMask": [], "topSilk": [], "bottomSilk": [],
                  "outline": [], "pthDrill": [], "npthDrill": []}
    for name in names:
        base = Path(name).name
        lower = base.lower()
        ext = Path(lower).suffix
        compact = re.sub(r"[^a-z0-9]", "", lower)
        if ext == ".gtl" or ("top" in compact and ("copper" in compact or "layer" in compact) and ext in {".gbr", ".ger"}): categories["topCopper"].append(name)
        if ext == ".gbl" or ("bottom" in compact and ("copper" in compact or "layer" in compact) and ext in {".gbr", ".ger"}): categories["bottomCopper"].append(name)
        if ext == ".gts" or ("top" in compact and "soldermask" in compact): categories["topMask"].append(name)
        if ext == ".gbs" or ("bottom" in compact and "soldermask" in compact): categories["bottomMask"].append(name)
        if ext == ".gto" or ("top" in compact and "silk" in compact): categories["topSilk"].append(name)
        if ext == ".gbo" or ("bottom" in compact and "silk" in compact): categories["bottomSilk"].append(name)
        if ext in {".gko", ".gm1", ".gm13"} or "boardoutline" in compact or "boardprofile" in compact: categories["outline"].append(name)
        if ext in {".drl", ".txt", ".xln"} or "drill" in compact:
            if "npth" in compact or "nonmetallic" in compact or "nonplated" in compact: categories["npthDrill"].append(name)
            elif "pth" in compact or "plated" in compact or "through" in compact: categories["pthDrill"].append(name)
    return categories


def inspect_gerber_bytes(raw: bytes, output: Path | None) -> dict[str, Any]:
    errors = []
    try:
        archive = zipfile.ZipFile(io.BytesIO(raw))
        bad = archive.testzip()
        if bad:
            errors.append(f"ZIP CRC failure: {bad}")
        names = [info.filename for info in archive.infolist() if not info.is_dir()]
        if any(name.startswith(("/", "\\")) or ".." in Path(name).parts for name in names):
            errors.append("unsafe ZIP member path")
        categories = classify_gerber(names)
        for category, files in categories.items():
            if not files:
                errors.append(f"Gerber lacks {category}")
            elif all(archive.getinfo(name).file_size < 20 for name in files):
                errors.append(f"Gerber {category} files are empty/trivial")
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(raw)
        return {"pass": not errors, "errors": errors, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                "files": names, "categories": categories, "savedTo": str(output) if output else None}
    except (zipfile.BadZipFile, KeyError, OSError) as exc:
        return {"pass": False, "errors": [f"invalid Gerber ZIP: {exc}"], "bytes": len(raw)}


def inspect_png_bytes(raw: bytes, output: Path | None, minimum_width=1200, minimum_height=600) -> dict[str, Any]:
    errors = []
    width = height = None
    try:
        if len(raw) < 45 or raw[:8] != b"\x89PNG\r\n\x1a\n":
            raise QaError("not a PNG")
        offset, saw_idat, saw_iend = 8, False, False
        while offset < len(raw):
            if offset + 12 > len(raw):
                raise QaError("truncated PNG chunk")
            size = struct.unpack(">I", raw[offset:offset + 4])[0]
            kind = raw[offset + 4:offset + 8]
            end = offset + 12 + size
            if end > len(raw):
                raise QaError("PNG chunk exceeds file")
            data = raw[offset + 8:offset + 8 + size]
            crc = struct.unpack(">I", raw[offset + 8 + size:end])[0]
            if zlib.crc32(kind + data) & 0xFFFFFFFF != crc:
                raise QaError(f"PNG {kind!r} CRC mismatch")
            if offset == 8:
                if kind != b"IHDR" or size != 13:
                    raise QaError("first PNG chunk is not IHDR")
                width, height = struct.unpack(">II", data[:8])
            if kind == b"IDAT" and size:
                saw_idat = True
            if kind == b"IEND":
                saw_iend = True
                if end != len(raw):
                    raise QaError("trailing data after IEND")
            offset = end
        if not width or not height or not saw_idat or not saw_iend:
            raise QaError("PNG lacks dimensions/IDAT/IEND")
        if width < minimum_width or height < minimum_height:
            errors.append(f"PNG resolution {width}x{height} below {minimum_width}x{minimum_height}")
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(raw)
        return {"pass": not errors, "errors": errors, "width": width, "height": height, "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(), "savedTo": str(output) if output else None}
    except (QaError, struct.error, OSError) as exc:
        return {"pass": False, "errors": [str(exc)], "bytes": len(raw)}


def inspect_pdf_bytes(raw: bytes, output: Path | None) -> dict[str, Any]:
    errors = []
    if not raw.startswith(b"%PDF-") or len(raw) < 1000 or b"%%EOF" not in raw[-2048:]:
        errors.append("invalid/truncated PDF header, size, or EOF")
    if output and not errors:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(raw)
    return {"pass": not errors, "errors": errors, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "savedTo": str(output) if output and not errors else None}


def unwrap_result(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise QaError("build result root is not an object")
    if payload.get("ok") is False and "value" not in payload:
        raise QaError(f"invoke/build returned failure: {payload.get('error', payload.get('errors'))}")
    current = payload
    if "schema" not in current and isinstance(current.get("value"), dict):
        current = current["value"]
    if "schema" not in current and isinstance(current.get("result"), dict):
        current = current["result"]
    if current.get("schema") != "morse-wave.pcb-build-result.v1":
        raise QaError(f"unexpected result schema {current.get('schema')!r}")
    return current


def validate_final_pads(payload, spec) -> dict[str, Any]:
    errors = []
    pads = payload.get("finalPads")
    if not isinstance(pads, list):
        return {"pass": False, "errors": ["finalPads is not an array"]}
    wings = [pad for pad in pads if pad.get("endpoint") == "BT1.1"]
    if len(wings) != 2 or len({(pad.get("x"), pad.get("y")) for pad in wings}) != 2:
        errors.append("BT1.1 requires two distinct C2902337 wing pads")
    by_endpoint = {}
    for pad in pads:
        endpoint = pad.get("endpoint")
        if not isinstance(endpoint, str) or (endpoint in by_endpoint and endpoint != "BT1.1"):
            errors.append(f"duplicate/missing endpoint {endpoint!r}")
            continue
        if endpoint == "BT1.1" and pad.get("net") != "VCC":
            errors.append("BT1.1 wing net mismatch")
        by_endpoint[endpoint] = pad
        if pad.get("layer") != 2:
            errors.append(f"{endpoint}: not Bottom layer")
        try:
            pad_shape_mm(pad)
            if any(board_sdf(corner) > -0.30 for corner in pad_corners(pad)):
                errors.append(f"{endpoint}: copper board margin <0.30mm")
            w, h, _ = pad_shape_mm(pad)
            if math.hypot(pad["x"] - 4.5, pad["y"] - 4.5) - math.hypot(w, h) / 2 - 1.6 < 1.0:
                errors.append(f"{endpoint}: conservative NPTH copper margin <1.0mm")
        except (QaError, KeyError, TypeError) as exc:
            errors.append(str(exc))
    expected = {f"{designator}.{number}": pin for designator, component in spec["components"].items() for number, pin in component["pins"].items()}
    if set(by_endpoint) != set(expected):
        errors.append(f"pad endpoint coverage differs: missing={sorted(set(expected)-set(by_endpoint))}, extra={sorted(set(by_endpoint)-set(expected))}")
    for endpoint, pin in expected.items():
        if endpoint in by_endpoint:
            expected_net = "" if pin["function"] == "NO_CONNECT" else pin["function"]
            if (by_endpoint[endpoint].get("net") or "") != expected_net:
                errors.append(f"{endpoint}: net {by_endpoint[endpoint].get('net')!r} != {expected_net!r}")
    for designator in PHYSICAL:
        component = next((c for c in payload.get("finalComponents", []) if c.get("designator") == designator), None)
        if not component or component.get("layer") != 2:
            errors.append(f"{designator}: physical component missing/not Bottom")
    for designator in TESTPOINTS:
        pad = by_endpoint.get(f"{designator}.1")
        if pad and abs(pad["y"] - 2.0) > 0.002:
            errors.append(f"{designator}: expected y=2.00mm")
        if pad and (pad.get("padType") != 1 or pad.get("hole") is not None):
            errors.append(f"{designator}: not standalone exposed SMD TEST pad")
    return {"pass": not errors, "errors": errors, "padCount": len(pads), "pads": by_endpoint}


def validate_routes(payload, pads_report) -> dict[str, Any]:
    errors = []
    routing = payload.get("routing", {})
    routes = routing.get("routes", [])
    pads = payload.get("finalPads", list(pads_report["pads"].values()))
    dark = list(artwork_segments(load_json(ART_PATH)["layers"]["TOP_COPPER_DARKWAVE"]))
    if routing.get("complete") is not True or not isinstance(routes, list) or not routes:
        return {"pass": False, "errors": ["routing incomplete or route array empty"]}
    for index, route in enumerate(routes):
        try:
            a, b = point((route["from"]["x"], route["from"]["y"])), point((route["to"]["x"], route["to"]["y"]))
            net, width = route["net"], float(route["width"])
            if route.get("layer") not in (1, 2) or net not in {"VCC", "GND", "BZ_A", "BZ_B_MCU", "BZ_B", "KEY", "LED_CTRL", "LED_A", "SWDIO", "SWCLK", "NRST"}:
                errors.append(f"route {index}: invalid layer/net")
            required_width = 0.40 if net in {"VCC", "GND"} else 0.20
            if width < required_width - 1e-9:
                errors.append(f"route {index}: width {width} < {required_width}")
            if distance(a, b) < 1e-8:
                errors.append(f"route {index}: zero length")
            if board_sdf(a) > -(0.30 + width / 2) or board_sdf(b) > -(0.30 + width / 2):
                errors.append(f"route {index}: board copper margin <0.30mm")
            if point_segment_distance((4.5, 4.5), a, b) < 1.6 + 1.5 + width / 2 - 1e-8:
                errors.append(f"route {index}: NPTH signal clearance <1.50mm")
            if route["layer"] == 1 and any(
                segment_distance(a, b, c, d) < (width + stroke) / 2 + 0.20 - 1e-8
                for c, d, stroke in dark
            ):
                errors.append(f"route {index}: insufficient Top darkwave clearance")
            for pad in pads:
                if route["layer"] == pad["layer"] and (pad.get("net") or "") != net and segment_pad_intersects(a, b, pad, width / 2 + 0.20):
                    errors.append(f"route {index}: crosses foreign pad {pad['endpoint']}")
            for body_name, allowed in (("BT1", {"VCC", "GND"}), ("BZ1", {"BZ_A", "BZ_B"})):
                if route["layer"] == 2 and net not in allowed and segment_rect_intersects(a, b, expand_rect(FIXED_RECTS[body_name], width / 2 + 0.20)):
                    errors.append(f"route {index}: crosses {body_name} body keepout")
            for other in routes[:index]:
                if other["layer"] == route["layer"] and other["net"] != net:
                    c, d = point((other["from"]["x"], other["from"]["y"])), point((other["to"]["x"], other["to"]["y"]))
                    if segment_distance(a, b, c, d) < (width + other["width"]) / 2 + 0.20 - 1e-8:
                        errors.append(f"route {index}: insufficient clearance to prior {other['net']} track")
        except (KeyError, TypeError, QaError) as exc:
            errors.append(f"route {index}: {exc}")
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    def union(a, b):
        parent[find(a)] = find(b)
    for index, connection in enumerate(routing.get("connections", [])):
        source, target = connection.get("fromEndpoint"), connection.get("toEndpoint")
        if source not in pads_report["pads"] or target not in pads_report["pads"]:
            errors.append(f"connection {index}: unknown endpoints {source}/{target}")
            continue
        net = connection.get("net")
        if pads_report["pads"][source].get("net") != net or pads_report["pads"][target].get("net") != net:
            errors.append(f"connection {index}: net mismatch")
        path = connection.get("pathMm", [])
        if len(path) < 2:
            errors.append(f"connection {index}: path too short")
        else:
            for endpoint, coordinate in ((source, path[0]), (target, path[-1])):
                if not any(pad["endpoint"] == endpoint and distance(point(coordinate), (pad["x"], pad["y"])) <= 0.002
                           for pad in pads):
                    errors.append(f"connection {index}: {endpoint} path does not end at real pad")
        union(f"{net}:{source}", f"{net}:{target}")
    for net, endpoints in ((net, endpoints) for net, endpoints in ((n, e) for n, e in payload_spec_networks(pads_report["pads"]).items())):
        roots = {find(f"{net}:{endpoint}") for endpoint in endpoints}
        if len(roots) > 1:
            errors.append(f"{net}: explicit connection graph has {len(roots)} islands")
    return {"pass": not errors, "errors": errors, "segmentCount": len(routes),
            "connectionCount": len(routing.get("connections", []))}


def payload_spec_networks(pads_by_endpoint):
    networks = defaultdict(list)
    for endpoint, pad in pads_by_endpoint.items():
        if pad.get("net"):
            networks[pad["net"]].append(endpoint)
    return networks


def verify_result(original: dict[str, Any], spec, layout) -> dict[str, Any]:
    errors = []
    report = {"schema": "morse-wave.pcb-real-qa-report.v1", "mode": "real_build_result_verification", "pass": False, "errors": errors}
    try:
        payload = unwrap_result(original)
    except QaError as exc:
        errors.append(str(exc))
        return report
    report["projectUuid"] = payload.get("projectUuid")
    if payload.get("projectUuid") != PROJECT_UUID or payload.get("projectName") != "morse-wave-mini" or payload.get("pcbName") != "PCB1":
        errors.append("target project/PCB identity mismatch")
    if payload.get("ok") is not True or payload.get("constructionComplete") is not True:
        errors.append(f"build did not complete: {payload.get('failureStage')} {payload.get('errors')}")
    if payload.get("layoutVerification", {}).get("pass") is not True:
        errors.append("runtime layout verification not passed")
    pads_report = validate_final_pads(payload, spec)
    report["pads"] = {key: value for key, value in pads_report.items() if key != "pads"}
    errors.extend(pads_report["errors"])
    if pads_report["pass"]:
        routes_report = validate_routes(payload, pads_report)
    else:
        routes_report = {"pass": False, "errors": ["routes skipped because final pads are invalid"]}
    report["routing"] = routes_report
    errors.extend(routes_report["errors"])
    if payload.get("ratlines", {}).get("count") != 0:
        errors.append(f"unconnected ratlines: {payload.get('ratlines', {}).get('count')}")
    drc_report = verify_drc(payload.get("drc", {}).get("detailed"))
    report["drc"] = drc_report
    errors.extend(drc_report["errors"])
    rules = payload.get("rules", {})
    if rules.get("applied") is not True or rules.get("readbackVerified") is not True:
        errors.append("conservative DRC rules are not applied and readback-verified")
    required_rules = {"signalWidthMinimum": 0.20, "signalClearanceMinimum": 0.20, "powerWidth": 0.40,
                      "viaDiameter": 0.60, "viaHole": 0.30, "boardCopperMinimum": 0.30, "silkWidthMinimum": 0.15}
    for key, expected in required_rules.items():
        if rules.get("verifiedValuesMm", {}).get(key) != expected:
            errors.append(f"verified rule {key} is not {expected}mm")
    thermal = payload.get("thermalRelief", {})
    if thermal.get("allReadbackMatched") is not True or thermal.get("allVisualFourSpokesVerified") is not True:
        errors.append("GND thermal relief readback/four-spoke visual verification incomplete")
    for item in thermal.get("pads", []):
        readback = item.get("readback") or {}
        if readback.get("connectionMethod") != "Divergent" or not math.isclose(readback.get("divergenceSpacing", -1), 0.25 * MIL_PER_MM, abs_tol=0.01) \
                or not math.isclose(readback.get("divergenceLineWidth", -1), 0.25 * MIL_PER_MM, abs_tol=0.01) or readback.get("divergenceAngle") != 90:
            errors.append(f"{item.get('endpoint')}: thermal readback mismatch")
        if item.get("visualFourSpokesVerified") is not True:
            errors.append(f"{item.get('endpoint')}: four-spoke visual proof missing")
    pours = payload.get("pours", {})
    if pours.get("allFillPresent") is not True or pours.get("noSilos") is not True:
        errors.append("GND pours missing fill or preserveSilos is not false")
    if len(pours.get("items", [])) != 2 or {item.get("layer") for item in pours.get("items", [])} != {1, 2}:
        errors.append("expected actual GND fills on Top and Bottom")
    npth = payload.get("npth", {})
    readback = npth.get("readback") or {}
    if readback.get("metallization") is not False or (readback.get("net") or "") != "" or not isinstance(readback.get("hole"), list) \
            or readback["hole"][0] != "ROUND" or not math.isclose(readback["hole"][1] / MIL_PER_MM, 3.2, abs_tol=0.002):
        errors.append("NPTH readback is not blank-net non-plated ROUND D3.2mm")
    if npth.get("gerberNpthVerified") is not True:
        errors.append("NPTH Gerber/drill verification flag is not true")
    artwork = payload.get("artwork", {})
    ids = artwork.get("primitiveIds", {})
    if len(ids.get("TOP_COPPER_DARKWAVE", [])) != 48 or len(ids.get("TOP_SILK_MAINWAVE", [])) != 9 or artwork.get("darkWaveSolderMaskOpenings") != 0:
        errors.append("real artwork primitive counts/darkwave mask evidence mismatch")
    expected_enig = 8 if payload.get("enableEnigAccents") is True else 0
    if len(ids.get("ENIG_ACCENTS", [])) != expected_enig:
        errors.append("ENIG primitive count/mode mismatch")
    exports = payload.get("exports", {})
    try:
        report["gerber"] = inspect_gerber_bytes(decode_base64(exports.get("gerberZipBase64"), "Gerber"), GERBER_OUT)
    except QaError as exc:
        report["gerber"] = {"pass": False, "errors": [str(exc)]}
    errors.extend(report["gerber"]["errors"])
    for name, key, output in (("topPreview", "topPreviewBase64", TOP_PNG_OUT), ("bottomPreview", "bottomPreviewBase64", BOTTOM_PNG_OUT)):
        try:
            report[name] = inspect_png_bytes(decode_base64(exports.get(key), name), output)
        except QaError as exc:
            report[name] = {"pass": False, "errors": [str(exc)]}
        errors.extend(report[name]["errors"])
    if report["topPreview"].get("sha256") and report["topPreview"].get("sha256") == report["bottomPreview"].get("sha256"):
        errors.append("Top and Bottom previews are identical; orientation not proven")
    try:
        report["pdf"] = inspect_pdf_bytes(decode_base64(exports.get("pdfBase64"), "PDF"), PDF_OUT)
    except QaError as exc:
        report["pdf"] = {"pass": False, "errors": [str(exc)]}
    errors.extend(report["pdf"]["errors"])
    unresolved = [item for item in payload.get("guiTakeover", []) if item.get("verified") is not True or item.get("status") != "VERIFIED"]
    report["unresolvedGuiTakeover"] = unresolved
    if unresolved:
        errors.append(f"{len(unresolved)} GUI/release takeover items remain unresolved")
    if payload.get("pass") is not True or payload.get("releaseReady") is not True:
        errors.append("builder does not declare completed release gates")
    report["summary"] = {"errorCount": len(errors), "padsPass": pads_report["pass"], "routingPass": routes_report["pass"],
                         "drcPass": drc_report["pass"], "gerberPass": report["gerber"]["pass"],
                         "topPreviewPass": report["topPreview"]["pass"], "bottomPreviewPass": report["bottomPreview"]["pass"],
                         "pdfPass": report["pdf"]["pass"], "unresolvedGuiCount": len(unresolved)}
    report["pass"] = not errors
    return report


def make_test_png(width=16, height=16):
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            row.extend((x & 255, y & 255, 128, 255))
        rows.append(bytes(row))
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b"")


def run_self_test(spec, board, art, phase2) -> dict[str, Any]:
    js = JS_PATH.read_text(encoding="utf-8")
    script_report = validate_javascript(js, spec, board, art)
    board_report = validate_board(board)
    art_report = validate_artwork(art, phase2)
    layout_report = validate_layouts(script_report.pop("layout"))
    frozen_hashes = {item["path"].replace("\\", "/"): item["sha256"] for item in phase2.get("inputs", [])}
    hash_checks = {}
    for path in (BOARD_PATH, ART_PATH):
        relative = str(path.relative_to(ROOT)).replace("\\", "/")
        actual = sha256(path)
        hash_checks[relative] = {"pass": frozen_hashes.get(relative) == actual, "expected": frozen_hashes.get(relative), "actual": actual}
    negative = {}
    good_drc = {"state": "passed", "totalCount": 0, "failedItems": 0, "violations": []}
    negative["drc_pass_fixture"] = {"pass": verify_drc(good_drc)["pass"]}
    for name, mutation in (("violation", {"totalCount": 1, "violations": [{"ruleName": "x", "errorType": "x", "layerIds": [2], "position": {"x": 0, "y": 0}, "globalIndex": "x"}]}),
                           ("incomplete", {"failedItems": 1}), ("unknown_state", {"state": "done"})):
        raw = copy.deepcopy(good_drc)
        raw.update(mutation)
        result = verify_drc(raw)
        negative[f"drc_{name}_must_fail"] = {"pass": not result["pass"], "detected": result["errors"]}
    png = make_test_png()
    negative["png_valid_fixture"] = {"pass": inspect_png_bytes(png, None, minimum_width=1, minimum_height=1)["pass"]}
    negative["png_low_resolution_must_fail"] = {"pass": not inspect_png_bytes(png, None)["pass"]}
    corrupted = bytearray(png)
    corrupted[29] ^= 1
    negative["png_crc_must_fail"] = {"pass": not inspect_png_bytes(bytes(corrupted), None, minimum_width=1, minimum_height=1)["pass"]}
    gerber_names = ["Gerber_TopLayer.GTL", "Gerber_BottomLayer.GBL", "Gerber_TopSolderMask.GTS", "Gerber_BottomSolderMask.GBS",
                    "Gerber_TopSilkscreen.GTO", "Gerber_BottomSilkscreen.GBO", "Gerber_BoardOutline.GKO", "Drill_PTH_Through.DRL", "Drill_NPTH_Through.DRL"]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in gerber_names:
            archive.writestr(name, b"G04 synthetic parser fixture only; not manufacturing data*\n" * 2)
    zip_bytes = buffer.getvalue()
    negative["gerber_filename_fixture"] = {"pass": inspect_gerber_bytes(zip_bytes, None)["pass"]}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in gerber_names[:-1]:
            archive.writestr(name, b"G04 synthetic parser fixture only; not manufacturing data*\n" * 2)
    negative["gerber_missing_npth_must_fail"] = {"pass": not inspect_gerber_bytes(buffer.getvalue(), None)["pass"]}
    negative["npth_crossing_geometry_must_fail"] = {"pass": point_segment_distance((4.5, 4.5), (0, 4.5), (9, 4.5)) < 3.2}
    negative["rounded_corner_board_outside"] = {"pass": board_sdf((41.9, 23.9)) > 0}
    synthetic_pads = {}
    for index, x in enumerate((10.0, 12.0), start=1):
        endpoint = f"X{index}.1"
        synthetic_pads[endpoint] = {"endpoint": endpoint, "net": "GND", "layer": 2, "x": x, "y": 10.0,
                                    "rotation": 0, "shape": ["RECT", 0.5 * MIL_PER_MM, 0.5 * MIL_PER_MM, 0]}
    wing = {**synthetic_pads["X1.1"], "endpoint": "BT1.1", "net": "VCC"}
    wing_spec = {"components": {"BT1": {"pins": {"1": {"function": "VCC"}}}}}
    for count in (1, 2, 3):
        fixture = {"finalComponents": [{"designator": name, "layer": 2} for name in PHYSICAL],
                   "finalPads": [{**wing, "x": 10 + 5 * i} for i in range(count)]}
        check = validate_final_pads(fixture, wing_spec)
        negative[f"bt1_wings_{count}"] = {"pass": check["pass"] == (count == 2), "detected": check["errors"]}
    synthetic_route = {"net": "GND", "layer": 2, "width": 0.4,
                       "from": {"x": 10.0, "y": 10.0}, "to": {"x": 12.0, "y": 10.0}}
    synthetic_connection = {"net": "GND", "fromEndpoint": "X1.1", "toEndpoint": "X2.1", "pathMm": [[10.0, 10.0], [12.0, 10.0]]}
    synthetic_routing = {"complete": True, "routes": [synthetic_route], "connections": [synthetic_connection]}
    graph_positive = validate_routes({"routing": synthetic_routing}, {"pads": synthetic_pads})
    negative["same_net_graph_fixture"] = {"pass": graph_positive["pass"], "detected": graph_positive["errors"]}
    dark_a, dark_b, _ = next(artwork_segments(art["layers"]["TOP_COPPER_DARKWAVE"]))
    for name, a, b, expected_error in (
        ("top_clear", (12, 3), (14, 3), None),
        ("top_darkwave", dark_a, dark_b, "darkwave"),
        ("top_npth", (3, 4.5), (6, 4.5), "NPTH"),
    ):
        segment = {**synthetic_route, "layer": 1, "from": dict(zip("xy", a)), "to": dict(zip("xy", b))}
        check = validate_routes({"routing": {**synthetic_routing, "routes": [segment]}}, {"pads": synthetic_pads})
        negative[name] = {"pass": check["pass"] if not expected_error else any(
            expected_error in error for error in check["errors"]), "detected": check["errors"]}
    graph_negative = validate_routes({"routing": {"complete": True, "routes": [synthetic_route], "connections": []}}, {"pads": synthetic_pads})
    negative["same_net_graph_island_must_fail"] = {"pass": not graph_negative["pass"], "detected": graph_negative["errors"]}
    errors = list(script_report["errors"]) + list(board_report["errors"]) + list(art_report["errors"]) + list(layout_report["errors"])
    errors.extend(f"frozen hash mismatch {name}" for name, result in hash_checks.items() if not result["pass"])
    errors.extend(f"negative test failed: {name}" for name, result in negative.items() if not result["pass"])
    return {"schema": "morse-wave.pcb-static-qa-report.v1", "status": "static_only/not_real_eda",
            "realEdaExecuted": False, "realDrcObtained": False, "realGerberObtained": False,
            "pass": not errors, "errors": errors, "javascript": script_report, "board": board_report,
            "artwork": art_report, "candidateLayouts": layout_report, "frozenHashes": hash_checks,
            "negativeTests": negative,
            "boundary": "Static/synthetic evidence only. Real PCB build, DRC, Gerber, NPTH drill, PDF and two previews remain unexecuted."}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--result", type=Path)
    parser.add_argument("--report", type=Path)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    spec, board, art, phase2 = (load_json(path) for path in (SPEC_PATH, BOARD_PATH, ART_PATH, PHASE2_REPORT_PATH))
    if args.self_test:
        report = run_self_test(spec, board, art, phase2)
        path = args.report or STATIC_REPORT
        write_json(path, report)
        print("PCB 静态/合成自检：" + ("通过" if report["pass"] else "失败"))
        print(f"候选布局 {report['candidateLayouts']['passingCandidateCount']}/{report['candidateLayouts']['uniqueCandidateCount']} 通过包络预检；负例 {len(report['negativeTests'])} 项。")
        print("边界：static_only/not_real_eda；未执行真实 PCB 构建、DRC 或制造导出。")
        print(f"报告：{path}")
        for error in report["errors"]:
            print(f"ERROR: {error}", file=sys.stderr)
        return 0 if report["pass"] else 1
    layout = embedded_json(JS_PATH.read_text(encoding="utf-8"), "EMBEDDED_LAYOUT_JSON")
    report = verify_result(load_json(args.result), spec, layout)
    report["inputResult"] = str(args.result.resolve())
    path = args.report or REAL_REPORT
    write_json(path, report)
    print("真实 PCB 结果核验：" + ("通过" if report["pass"] else "失败"))
    print(json.dumps(report.get("summary", {}), ensure_ascii=False))
    print(f"报告：{path}")
    for error in report["errors"]:
        print(f"ERROR: {error}", file=sys.stderr)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
