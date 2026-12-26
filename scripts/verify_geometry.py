#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent G2 gate: reload DXF/JSON, verify geometry, render previews."""

from __future__ import annotations

import hashlib
import json
import math
import wave
from pathlib import Path

import ezdxf
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
REPORT_PATH = ROOT / "docs" / "handoff" / "phase2_geom_report.json"
PREVIEW_DIR = ROOT / "output" / "previews"
WIDTH, HEIGHT, CORNER_RADIUS = 42.0, 24.0, 3.0
HOLE_CENTER = (4.5, 4.5)
HOLE_RADIUS = 1.6
COPPER_LAYERS = ("TOP_COPPER_DARKWAVE", "ENIG_ACCENTS")
SILK_LAYERS = ("TOP_SILK_MAINWAVE",)
ART_LAYERS = COPPER_LAYERS + SILK_LAYERS
SCALE = 50
CANVAS_W, CANVAS_H = 2460, 1580
BOARD_LEFT, BOARD_TOP = 180, 170


class GateReport:
    def __init__(self) -> None:
        self.checks: list[dict] = []

    def add(self, check_id: str, passed: bool, measured, required: str,
            details: str = "") -> None:
        item = {"id": check_id, "pass": bool(passed), "measured": measured,
                "required": required}
        if details:
            item["details"] = details
        self.checks.append(item)
        print(f"[{'PASS' if passed else 'FAIL'}] {check_id}: {measured} ({required})")

    @property
    def passed(self) -> bool:
        return all(item["pass"] for item in self.checks)


def clean(value: float) -> float:
    return round(float(value), 6)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def arc_point(center, radius: float, angle_deg: float) -> tuple[float, float]:
    angle = math.radians(angle_deg)
    return (center[0] + radius * math.cos(angle),
            center[1] + radius * math.sin(angle))


def arc_sweep(start: float, end: float) -> float:
    return (end - start) % 360.0


def angle_on_arc(angle: float, start: float, end: float) -> bool:
    return (angle - start) % 360.0 <= arc_sweep(start, end) + 1e-9


def segment_endpoints(segment: dict) -> tuple[tuple[float, float], tuple[float, float]]:
    if segment["type"] == "line":
        return tuple(segment["start"]), tuple(segment["end"])
    start = arc_point(segment["center"], segment["radius"], segment["start_angle_deg"])
    end = arc_point(segment["center"], segment["radius"], segment["end_angle_deg"])
    return start, end


def dxf_board_segments(doc) -> list[dict]:
    result = []
    for entity in doc.modelspace():
        if entity.dxf.layer != "BOARD_OUTLINE":
            continue
        if entity.dxftype() == "LINE":
            result.append({"type": "line", "start": tuple(entity.dxf.start)[:2],
                           "end": tuple(entity.dxf.end)[:2]})
        elif entity.dxftype() == "ARC":
            result.append({"type": "arc", "center": tuple(entity.dxf.center)[:2],
                           "radius": float(entity.dxf.radius),
                           "start_angle_deg": float(entity.dxf.start_angle),
                           "end_angle_deg": float(entity.dxf.end_angle)})
    return result


def exact_bounds(segments: list[dict]) -> tuple[float, float, float, float]:
    xs: list[float] = []
    ys: list[float] = []
    for segment in segments:
        start, end = segment_endpoints(segment)
        xs.extend((start[0], end[0]))
        ys.extend((start[1], end[1]))
        if segment["type"] == "arc":
            for angle in (0.0, 90.0, 180.0, 270.0):
                if angle_on_arc(angle, segment["start_angle_deg"], segment["end_angle_deg"]):
                    x, y = arc_point(segment["center"], segment["radius"], angle)
                    xs.append(x)
                    ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def flatten_contour(segments: list[dict]) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for segment in segments:
        start, end = segment_endpoints(segment)
        if segment["type"] == "line":
            sampled = [start, end]
        else:
            sweep = arc_sweep(segment["start_angle_deg"], segment["end_angle_deg"])
            steps = max(8, int(math.ceil(math.radians(sweep) * segment["radius"] / 0.04)))
            sampled = [arc_point(segment["center"], segment["radius"],
                                 segment["start_angle_deg"] + sweep * i / steps)
                       for i in range(steps + 1)]
        if points and math.dist(points[-1], sampled[0]) < 1e-7:
            points.extend(sampled[1:])
        else:
            points.extend(sampled)
    if len(points) > 1 and math.dist(points[0], points[-1]) < 1e-7:
        points.pop()
    return points


def orientation(a, b, c) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def on_segment(a, b, p) -> bool:
    return (min(a[0], b[0]) - 1e-9 <= p[0] <= max(a[0], b[0]) + 1e-9
            and min(a[1], b[1]) - 1e-9 <= p[1] <= max(a[1], b[1]) + 1e-9
            and abs(orientation(a, b, p)) <= 1e-8)


def segments_intersect(a, b, c, d) -> bool:
    o1, o2 = orientation(a, b, c), orientation(a, b, d)
    o3, o4 = orientation(c, d, a), orientation(c, d, b)
    if ((o1 > 1e-9 and o2 < -1e-9) or (o1 < -1e-9 and o2 > 1e-9)) and \
       ((o3 > 1e-9 and o4 < -1e-9) or (o3 < -1e-9 and o4 > 1e-9)):
        return True
    return ((abs(o1) <= 1e-9 and on_segment(a, b, c))
            or (abs(o2) <= 1e-9 and on_segment(a, b, d))
            or (abs(o3) <= 1e-9 and on_segment(c, d, a))
            or (abs(o4) <= 1e-9 and on_segment(c, d, b)))


def self_intersection_count(points: list[tuple[float, float]]) -> int:
    segments = [(points[i], points[(i + 1) % len(points)]) for i in range(len(points))]
    count = 0
    for i, (a, b) in enumerate(segments):
        for j in range(i + 1, len(segments)):
            if j == i + 1 or (i == 0 and j == len(segments) - 1):
                continue
            c, d = segments[j]
            if segments_intersect(a, b, c, d):
                count += 1
    return count


def compare_board_json(dxf_segments: list[dict], json_segments: list[dict]) -> float:
    if len(dxf_segments) != len(json_segments):
        return float("inf")
    maximum = 0.0
    for dxf, js in zip(dxf_segments, json_segments):
        if dxf["type"] != js["type"]:
            return float("inf")
        if dxf["type"] == "line":
            for key in ("start", "end"):
                maximum = max(maximum, *(abs(a - b) for a, b in zip(dxf[key], js[key])))
        else:
            maximum = max(maximum, abs(dxf["radius"] - js["radius"]),
                          *(abs(a - b) for a, b in zip(dxf["center"], js["center"])))
            d_start, d_end = segment_endpoints(dxf)
            j_start, j_end = segment_endpoints(js)
            maximum = max(maximum, math.dist(d_start, j_start), math.dist(d_end, j_end),
                          abs(arc_sweep(dxf["start_angle_deg"], dxf["end_angle_deg"])
                              - arc_sweep(js["start_angle_deg"], js["end_angle_deg"])))
    return maximum


def dxf_art_primitives(doc, layer: str) -> list[dict]:
    result = []
    for entity in doc.modelspace():
        if entity.dxf.layer != layer:
            continue
        if entity.dxftype() == "LWPOLYLINE":
            result.append({
                "type": "polyline",
                "points": [tuple(point) for point in entity.get_points("xy")],
                "width": float(entity.dxf.const_width), "closed": bool(entity.closed),
            })
        elif entity.dxftype() == "TEXT":
            result.append({"type": "text", "text": entity.dxf.text,
                           "position": tuple(entity.dxf.insert)[:2],
                           "height": float(entity.dxf.height), "stroke_width": 0.18})
    return result


def compare_art(dxf_primitives: list[dict], json_primitives: list[dict]) -> float:
    if len(dxf_primitives) != len(json_primitives):
        return float("inf")
    maximum = 0.0
    for dxf, js in zip(dxf_primitives, json_primitives):
        if dxf["type"] != js["type"]:
            return float("inf")
        if dxf["type"] == "polyline":
            if len(dxf["points"]) != len(js["points"]) or dxf["closed"] != js["closed"]:
                return float("inf")
            maximum = max(maximum, abs(dxf["width"] - js["width"]))
            for p, q in zip(dxf["points"], js["points"]):
                maximum = max(maximum, math.dist(p, q))
        else:
            if dxf["text"] != js["text"]:
                return float("inf")
            maximum = max(maximum, abs(dxf["height"] - js["height"]),
                          math.dist(dxf["position"], js["position"]))
    return maximum


def point_segment_distance(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    if length2 <= 1e-18:
        return math.dist(p, a)
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def segment_distance(a, b, c, d) -> float:
    if segments_intersect(a, b, c, d):
        return 0.0
    return min(point_segment_distance(a, c, d), point_segment_distance(b, c, d),
               point_segment_distance(c, a, b), point_segment_distance(d, a, b))


def rounded_board_clearance(point) -> float:
    """Signed-distance clearance; positive means inside the rounded rectangle."""
    qx = abs(point[0] - WIDTH / 2.0) - (WIDTH / 2.0 - CORNER_RADIUS)
    qy = abs(point[1] - HEIGHT / 2.0) - (HEIGHT / 2.0 - CORNER_RADIUS)
    sdf = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - CORNER_RADIUS
    return -sdf


def primitive_segments(primitive: dict) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    points = [tuple(point) for point in primitive["points"]]
    pairs = list(zip(points, points[1:]))
    if primitive.get("closed") and len(points) > 2:
        pairs.append((points[-1], points[0]))
    return pairs


def text_bbox(primitive: dict) -> tuple[float, float, float, float]:
    # Conservative monospace box: wider than the generated preview font.
    x, y = primitive["position"]
    width = len(primitive["text"]) * primitive["height"] * 0.75
    return x, y, x + width, y + primitive["height"]


def rect_point_distance(point, rect) -> float:
    xmin, ymin, xmax, ymax = rect
    dx = max(xmin - point[0], 0.0, point[0] - xmax)
    dy = max(ymin - point[1], 0.0, point[1] - ymax)
    return math.hypot(dx, dy)


def artwork_metrics(layers: dict[str, list[dict]]) -> dict:
    metrics = {
        "copper_min_width": float("inf"), "copper_min_edge_clearance": float("inf"),
        "copper_min_hole_center_clearance": float("inf"),
        "silk_min_width": float("inf"), "silk_min_text_height": float("inf"),
        "silk_min_edge_clearance": float("inf"),
        "silk_min_hole_center_clearance": float("inf"),
        "violations": [],
    }
    for layer in ART_LAYERS:
        is_copper = layer in COPPER_LAYERS
        width_min = 0.20 if is_copper else 0.15
        hole_min = 2.60 if is_copper else 3.10
        for index, primitive in enumerate(layers[layer]):
            prefix = "copper" if is_copper else "silk"
            if primitive["type"] == "text":
                if is_copper:
                    metrics["violations"].append(f"{layer}[{index}]: text on copper")
                    continue
                height = primitive["height"]
                metrics["silk_min_text_height"] = min(metrics["silk_min_text_height"], height)
                metrics["silk_min_width"] = min(metrics["silk_min_width"],
                                                primitive.get("stroke_width", 0.18))
                rect = text_bbox(primitive)
                corners = ((rect[0], rect[1]), (rect[0], rect[3]),
                           (rect[2], rect[1]), (rect[2], rect[3]))
                edge = min(rounded_board_clearance(point) for point in corners)
                hole = rect_point_distance(HOLE_CENTER, rect)
                metrics["silk_min_edge_clearance"] = min(metrics["silk_min_edge_clearance"], edge)
                metrics["silk_min_hole_center_clearance"] = min(
                    metrics["silk_min_hole_center_clearance"], hole)
                if height < 1.0 - 1e-9 or edge < 0.5 - 1e-9 or hole < hole_min - 1e-9:
                    metrics["violations"].append(f"{layer}[{index}]: text DFM")
                continue
            width = float(primitive["width"])
            metrics[f"{prefix}_min_width"] = min(metrics[f"{prefix}_min_width"], width)
            if width < width_min - 1e-9:
                metrics["violations"].append(f"{layer}[{index}]: width {width}")
            for a, b in primitive_segments(primitive):
                if math.dist(a, b) <= 1e-9:
                    metrics["violations"].append(f"{layer}[{index}]: zero-length segment")
                hole = point_segment_distance(HOLE_CENTER, a, b) - width / 2.0
                metrics[f"{prefix}_min_hole_center_clearance"] = min(
                    metrics[f"{prefix}_min_hole_center_clearance"], hole)
                steps = max(1, int(math.ceil(math.dist(a, b) / 0.15)))
                for step in range(steps + 1):
                    t = step / steps
                    p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    edge = rounded_board_clearance(p) - width / 2.0
                    metrics[f"{prefix}_min_edge_clearance"] = min(
                        metrics[f"{prefix}_min_edge_clearance"], edge)
            if (metrics[f"{prefix}_min_hole_center_clearance"] < -1e-6):
                metrics["violations"].append(f"{layer}[{index}]: invalid hole clearance")
    # Copper spacing is checked between separate primitives on the same physical netless art layer.
    copper_primitives = [(layer, index, primitive)
                         for layer in COPPER_LAYERS
                         for index, primitive in enumerate(layers[layer])
                         if primitive["type"] == "polyline"]
    min_spacing = float("inf")
    for i, (_, _, first) in enumerate(copper_primitives):
        for _, _, second in copper_primitives[i + 1:]:
            for a, b in primitive_segments(first):
                for c, d in primitive_segments(second):
                    spacing = segment_distance(a, b, c, d) - first["width"] / 2.0 - second["width"] / 2.0
                    min_spacing = min(min_spacing, spacing)
    metrics["copper_min_spacing"] = min_spacing
    for key in list(metrics):
        if key != "violations" and metrics[key] == float("inf"):
            metrics[key] = None
    return metrics


def mechanical_parts() -> list[dict]:
    parts = [
        {"id": "BT1", "name": "MY-1632-03", "rect": [2.2, 8.2, 25.7, 23.3], "kind": "holder"},
        {"id": "BZ1", "name": "FUET-1230", "rect": [27.8, 10.0, 39.8, 22.0], "kind": "buzzer"},
        {"id": "U1", "name": "PY32F002A TSSOP-20", "rect": [28.0, 0.65, 34.5, 7.05], "kind": "ic"},
        {"id": "SW1", "name": "TS3425BA", "rect": [35.9, 0.9, 40.1, 4.1], "kind": "switch"},
        {"id": "D1", "name": "KT-0805Y", "rect": [36.4, 5.2, 38.4, 6.45], "kind": "passive"},
        {"id": "R1", "name": "470R 0805", "rect": [9.0, 1.2, 11.0, 2.45], "kind": "passive"},
        {"id": "R2", "name": "470R 0805", "rect": [12.0, 1.2, 14.0, 2.45], "kind": "passive"},
        {"id": "C1", "name": "100nF 0805", "rect": [15.0, 1.2, 17.0, 2.45], "kind": "passive"},
        {"id": "C2", "name": "10uF 0805", "rect": [18.0, 1.2, 20.0, 2.45], "kind": "passive"},
    ]
    for index, label in enumerate(("3V3", "GND", "DIO", "CLK", "RST")):
        x = 14.5 + 2.0 * index
        parts.append({"id": f"TP{index + 1}", "name": label,
                      "rect": [x, 6.0, x + 1.2, 7.5], "kind": "swd"})
    return parts


def rect_overlap(first, second) -> bool:
    a, b = first["rect"], second["rect"]
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and \
           min(a[3], b[3]) - max(a[1], b[1]) > 1e-9


def mechanical_metrics(parts: list[dict]) -> dict:
    collisions = []
    for i, first in enumerate(parts):
        for second in parts[i + 1:]:
            if rect_overlap(first, second):
                collisions.append([first["id"], second["id"]])
    edge_values = {}
    hole_values = {}
    for part in parts:
        xmin, ymin, xmax, ymax = part["rect"]
        corners = ((xmin, ymin), (xmin, ymax), (xmax, ymin), (xmax, ymax))
        edge_values[part["id"]] = min(rounded_board_clearance(point) for point in corners)
        hole_values[part["id"]] = rect_point_distance(HOLE_CENTER, part["rect"]) - HOLE_RADIUS
    return {
        "collision_count": len(collisions), "collisions": collisions,
        "min_board_edge_clearance": min(edge_values.values()),
        "min_hole_edge_clearance": min(hole_values.values()),
        "board_edge_clearance_by_part": {key: clean(value) for key, value in edge_values.items()},
        "hole_edge_clearance_by_part": {key: clean(value) for key, value in hole_values.items()},
        "envelopes_only": True,
        "bt1_width_note": "23.5 mm envelope includes the drawing's 23.2 +/-0.3 mm length tolerance",
    }


def to_px(x: float, y: float) -> tuple[float, float]:
    return BOARD_LEFT + x * SCALE, BOARD_TOP + (HEIGHT - y) * SCALE


def font(size: int) -> ImageFont.ImageFont:
    return ImageFont.load_default(size=max(10, int(size)))


def base_canvas() -> Image.Image:
    y = np.linspace(0.0, 1.0, CANVAS_H, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, CANVAS_W, dtype=np.float32)[None, :]
    array = np.zeros((CANVAS_H, CANVAS_W, 3), dtype=np.uint8)
    array[:, :, 0] = np.clip(15 + 7 * x + 3 * y, 0, 255)
    array[:, :, 1] = np.clip(20 + 8 * x + 4 * y, 0, 255)
    array[:, :, 2] = np.clip(26 + 10 * x + 5 * y, 0, 255)
    return Image.fromarray(array, "RGB").convert("RGBA")


def add_green_board(image: Image.Image, enig: bool = False) -> None:
    board_w, board_h = int(WIDTH * SCALE), int(HEIGHT * SCALE)
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((BOARD_LEFT + 12, BOARD_TOP + 16,
                          BOARD_LEFT + board_w + 12, BOARD_TOP + board_h + 16),
                         radius=CORNER_RADIUS * SCALE, fill=(0, 0, 0, 150))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)))
    yy, xx = np.mgrid[0:board_h + 1, 0:board_w + 1].astype(np.float32)
    texture = 2.2 * np.sin(xx / 83.0) + 1.5 * np.cos(yy / 61.0) + 0.8 * np.sin((xx + yy) / 47.0)
    surface = np.zeros((board_h + 1, board_w + 1, 4), dtype=np.uint8)
    base = (18, 103, 67) if not enig else (18, 98, 64)
    for channel in range(3):
        surface[:, :, channel] = np.clip(base[channel] + texture, 0, 255)
    surface[:, :, 3] = 255
    board = Image.fromarray(surface, "RGBA")
    mask = Image.new("L", board.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, board_w, board_h),
                                          radius=CORNER_RADIUS * SCALE, fill=255)
    image.paste(board, (BOARD_LEFT, BOARD_TOP), mask)


def draw_polyline(draw: ImageDraw.ImageDraw, primitive: dict, fill, scale_factor: float = 1.0) -> None:
    points = [to_px(*point) for point in primitive["points"]]
    if primitive.get("closed"):
        points.append(points[0])
    width = max(1, round(primitive["width"] * SCALE * scale_factor))
    draw.line(points, fill=fill, width=width, joint="curve")


def draw_text_primitive(draw: ImageDraw.ImageDraw, primitive: dict, fill) -> None:
    x, y = primitive["position"]
    px, py_baseline = to_px(x, y)
    draw.text((px, py_baseline - primitive["height"] * SCALE), primitive["text"],
              font=font(round(primitive["height"] * SCALE)), fill=fill, anchor="lt")


def draw_hole(draw: ImageDraw.ImageDraw) -> None:
    cx, cy = to_px(*HOLE_CENTER)
    radius = HOLE_RADIUS * SCALE
    draw.ellipse((cx - radius - 5, cy - radius - 5, cx + radius + 5, cy + radius + 5),
                 fill=(11, 55, 41, 255), outline=(71, 139, 99, 255), width=3)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                 fill=(7, 12, 16, 255), outline=(104, 119, 82, 255), width=7)
    draw.ellipse((cx - radius + 13, cy - radius + 13, cx + radius - 13, cy + radius - 13),
                 fill=(3, 6, 9, 255))


def arrow(draw: ImageDraw.ImageDraw, point, direction, fill) -> None:
    x, y = point
    dx, dy = direction
    size = 10
    draw.polygon([(x, y), (x - dx * size - dy * 5, y - dy * size + dx * 5),
                  (x - dx * size + dy * 5, y - dy * size - dx * 5)], fill=fill)


def draw_dimensions(draw: ImageDraw.ImageDraw) -> None:
    color = (158, 179, 188, 255)
    y = BOARD_TOP + HEIGHT * SCALE + 70
    x1, x2 = BOARD_LEFT, BOARD_LEFT + WIDTH * SCALE
    draw.line((x1, y, x2, y), fill=color, width=2)
    arrow(draw, (x1, y), (1, 0), color)
    arrow(draw, (x2, y), (-1, 0), color)
    draw.text(((x1 + x2) / 2, y - 13), "42.00 mm", font=font(26), fill=color, anchor="mb")
    x = BOARD_LEFT + WIDTH * SCALE + 72
    y1, y2 = BOARD_TOP, BOARD_TOP + HEIGHT * SCALE
    draw.line((x, y1, x, y2), fill=color, width=2)
    arrow(draw, (x, y1), (0, 1), color)
    arrow(draw, (x, y2), (0, -1), color)
    label = Image.new("RGBA", (180, 45), (0, 0, 0, 0))
    ImageDraw.Draw(label).text((90, 22), "24.00 mm", font=font(26), fill=color, anchor="mm")
    label = label.rotate(90, expand=True)
    draw._image.alpha_composite(label, (int(x + 14), int((y1 + y2) / 2 - label.height / 2)))
    draw.text((BOARD_LEFT, BOARD_TOP + HEIGHT * SCALE + 112),
              "R3.00 mm  |  NPTH DIA 3.20 mm @ (4.50, 4.50)",
              font=font(23), fill=(131, 153, 163, 255), anchor="lt")


def render_front(artwork: dict, enig: bool, path: Path) -> None:
    image = base_canvas()
    add_green_board(image, enig)
    draw = ImageDraw.Draw(image)
    draw.text((BOARD_LEFT, 72), "MORSE WAVE MINI / FRONT", font=font(42),
              fill=(231, 238, 239, 255), anchor="lt")
    draw.text((CANVAS_W - 180, 82), "ENIG / GOLD ACCENTS" if enig else "HASL / GREEN SOLDER MASK",
              font=font(25), fill=(210, 179, 86, 255) if enig else (143, 174, 183, 255), anchor="rt")
    for primitive in artwork["layers"]["TOP_COPPER_DARKWAVE"]:
        draw_polyline(draw, primitive, (14, 73, 48, 255))
    for primitive in artwork["layers"]["TOP_SILK_MAINWAVE"]:
        if primitive["type"] == "polyline":
            draw_polyline(draw, primitive, (247, 250, 245, 255))
        else:
            draw_text_primitive(draw, primitive, (249, 252, 247, 255))
    if enig:
        for primitive in artwork["layers"]["ENIG_ACCENTS"]:
            points = [to_px(*point) for point in primitive["points"]]
            draw.polygon(points, fill=(218, 174, 55, 255), outline=(255, 226, 137, 255))
            draw_polyline(draw, primitive, (255, 222, 126, 255))
    outline = (BOARD_LEFT, BOARD_TOP, BOARD_LEFT + WIDTH * SCALE, BOARD_TOP + HEIGHT * SCALE)
    draw.rounded_rectangle(outline, radius=CORNER_RADIUS * SCALE,
                           outline=(92, 144, 112, 255), width=3)
    draw_hole(draw)
    draw_dimensions(draw)
    footer = "3 INDEPENDENT ART LAYERS / DIMENSIONS IN MM / 50 PX PER MM"
    if not enig:
        footer += " / ENIG_ACCENTS OFF"
    draw.text((BOARD_LEFT, CANVAS_H - 50), footer, font=font(21),
              fill=(118, 141, 151, 255), anchor="lt")
    image.convert("RGB").save(path, optimize=True)


def render_mechanical(parts: list[dict], metrics: dict, path: Path) -> None:
    image = base_canvas()
    add_green_board(image, False)
    draw = ImageDraw.Draw(image, "RGBA")
    draw.text((BOARD_LEFT, 72), "MECHANICAL BUDGET / BOTTOM VIEW", font=font(42),
              fill=(231, 238, 239, 255), anchor="lt")
    draw.text((CANVAS_W - 180, 82), "ENVELOPES ONLY - NOT FINAL FOOTPRINTS",
              font=font(24), fill=(235, 187, 93, 255), anchor="rt")
    cx, cy = to_px(*HOLE_CENTER)
    for radius, color in ((2.6, (230, 145, 71, 190)), (3.1, (240, 206, 85, 170))):
        r = radius * SCALE
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=3)
    draw_hole(draw)
    colors = {
        "holder": (80, 100, 111, 235), "buzzer": (61, 75, 86, 240),
        "ic": (32, 39, 46, 245), "switch": (192, 188, 169, 245),
        "passive": (188, 154, 104, 245), "swd": (203, 164, 70, 245),
    }
    for part in parts:
        xmin, ymin, xmax, ymax = part["rect"]
        left, top = to_px(xmin, ymax)
        right, bottom = to_px(xmax, ymin)
        draw.rounded_rectangle((left, top, right, bottom), radius=7,
                               fill=colors[part["kind"]], outline=(221, 231, 229, 220), width=2)
        center_x, center_y = (left + right) / 2, (top + bottom) / 2
        if part["kind"] == "holder":
            draw.text((center_x, center_y - 18), "BT1  MY-1632-03", font=font(30),
                      fill=(244, 247, 245, 255), anchor="mm")
            draw.text((center_x, center_y + 23), "23.5 x 15.1 mm / MAX LENGTH",
                      font=font(22), fill=(208, 220, 222, 255), anchor="mm")
        elif part["kind"] == "buzzer":
            draw.text((center_x, center_y - 18), "BZ1  FUET-1230", font=font(30),
                      fill=(241, 245, 245, 255), anchor="mm")
            draw.text((center_x, center_y + 24), "12 x 12 mm / 4 kHz", font=font(22),
                      fill=(207, 219, 222, 255), anchor="mm")
        elif part["kind"] == "ic":
            draw.text((center_x, center_y - 20), "U1  PY32F002A", font=font(23),
                      fill=(237, 241, 241, 255), anchor="mm")
            draw.text((center_x, center_y + 20), "TSSOP-20 / 6.5 x 6.4", font=font(19),
                      fill=(197, 207, 211, 255), anchor="mm")
        elif part["kind"] == "swd":
            draw.text((center_x, center_y), part["name"], font=font(16),
                      fill=(30, 34, 33, 255), anchor="mm")
        else:
            draw.text((center_x, center_y), part["id"], font=font(24),
                      fill=(32, 37, 39, 255), anchor="mm")
    draw.text(to_px(14.4, 5.15), "SWD / NO BAT ON 3V3", font=font(21),
              fill=(255, 219, 137, 255), anchor="lt")
    draw.rounded_rectangle((BOARD_LEFT, BOARD_TOP, BOARD_LEFT + WIDTH * SCALE,
                            BOARD_TOP + HEIGHT * SCALE), radius=CORNER_RADIUS * SCALE,
                           outline=(106, 151, 120, 255), width=3)
    draw_dimensions(draw)
    status = f"ENVELOPE CHECK: {'PASS' if metrics['collision_count'] == 0 else 'FAIL'}"
    status += f"  |  MIN BOARD {metrics['min_board_edge_clearance']:.3f} mm"
    status += f"  |  MIN HOLE EDGE {metrics['min_hole_edge_clearance']:.3f} mm"
    draw.text((BOARD_LEFT, CANVAS_H - 50), status, font=font(21),
              fill=(135, 203, 156, 255), anchor="lt")
    image.convert("RGB").save(path, optimize=True)


def main() -> int:
    board_dxf_path = ASSETS / "board_outline.dxf"
    art_dxf_path = ASSETS / "front_artwork.dxf"
    board_json_path = ASSETS / "board_outline.json"
    art_json_path = ASSETS / "front_artwork_primitives.json"
    input_paths = (board_dxf_path, art_dxf_path, board_json_path, art_json_path)
    gate = GateReport()
    gate.add("input_files", all(path.is_file() for path in input_paths),
             [path.name for path in input_paths], "all four files exist")
    board_doc = ezdxf.readfile(board_dxf_path)
    art_doc = ezdxf.readfile(art_dxf_path)
    board = json.loads(board_json_path.read_text(encoding="utf-8"))
    artwork = json.loads(art_json_path.read_text(encoding="utf-8"))

    dxf_segments = dxf_board_segments(board_doc)
    gate.add("board_entity_count", len(dxf_segments) == 8, len(dxf_segments), "8 lines/arcs")
    bounds = exact_bounds(dxf_segments)
    measured_size = [bounds[2] - bounds[0], bounds[3] - bounds[1]]
    gate.add("dxf_physical_size", all(abs(a - b) <= 0.02 for a, b in zip(measured_size, (WIDTH, HEIGHT))),
             [clean(v) for v in measured_size], "42.00 x 24.00 mm +/-0.02 mm")
    json_size = [float(board["width"]), float(board["height"])]
    gate.add("json_physical_size", all(abs(a - b) <= 0.02 for a, b in zip(json_size, (WIDTH, HEIGHT))),
             json_size, "42.00 x 24.00 mm +/-0.02 mm")

    endpoints = [segment_endpoints(segment) for segment in dxf_segments]
    gaps = [math.dist(endpoints[i][1], endpoints[(i + 1) % len(endpoints)][0])
            for i in range(len(endpoints))]
    max_gap = max(gaps)
    gate.add("board_closure", max_gap < 1e-4, f"{max_gap:.3e} mm", "< 1e-4 mm")
    min_line = min(math.dist(segment["start"], segment["end"])
                   for segment in dxf_segments if segment["type"] == "line")
    min_sweep = min(arc_sweep(segment["start_angle_deg"], segment["end_angle_deg"])
                    for segment in dxf_segments if segment["type"] == "arc")
    gate.add("no_zero_length", min_line > 1e-9 and min_sweep > 1e-9,
             {"min_line_mm": clean(min_line), "min_arc_sweep_deg": clean(min_sweep)}, "> 0")
    flattened = flatten_contour(dxf_segments)
    intersections = self_intersection_count(flattened)
    gate.add("no_self_intersection", intersections == 0, intersections, "0 intersections",
             f"adaptive arc flattening <=0.04 mm; {len(flattened)} vertices")
    arc_radii = [segment["radius"] for segment in dxf_segments if segment["type"] == "arc"]
    gate.add("corner_arcs", len(arc_radii) == 4 and all(abs(r - 3.0) < 1e-6 for r in arc_radii),
             [clean(r) for r in arc_radii], "four R3.00 mm arcs")
    board_delta = compare_board_json(dxf_segments, board["outer_contour"])
    gate.add("board_dxf_json_match", board_delta < 1e-6, f"{board_delta:.3e} mm", "< 1e-6 mm")

    holes = [entity for entity in board_doc.modelspace().query("CIRCLE")
             if entity.dxf.layer == "NPTH_HOLES"]
    hole_ok = len(holes) == 1
    hole_diameter = float("nan")
    hole_center_error = float("nan")
    hole_edge = float("nan")
    if hole_ok:
        hole = holes[0]
        hole_diameter = 2.0 * float(hole.dxf.radius)
        center = tuple(hole.dxf.center)[:2]
        hole_center_error = math.dist(center, HOLE_CENTER)
        hole_edge = min(center[0], center[1], WIDTH - center[0], HEIGHT - center[1]) - hole.dxf.radius
    gate.add("npth_diameter_and_center", hole_ok and abs(hole_diameter - 3.2) < 1e-6
             and hole_center_error < 1e-6,
             {"diameter_mm": clean(hole_diameter), "center_error_mm": clean(hole_center_error)},
             "D3.20 mm at (4.50,4.50)")
    gate.add("npth_fr4_edge", hole_edge >= 2.9 - 1e-9, clean(hole_edge), ">= 2.90 mm")
    gate.add("npth_json_match", len(board["npth_holes"]) == 1
             and abs(board["npth_holes"][0]["diameter"] - 3.2) < 1e-6
             and math.dist(board["npth_holes"][0]["center"], HOLE_CENTER) < 1e-6,
             board["npth_holes"], "same hole in JSON")

    actual_layers = {entity.dxf.layer for entity in art_doc.modelspace()}
    layers_exist = set(ART_LAYERS).issubset(actual_layers)
    gate.add("artwork_layers", layers_exist, sorted(actual_layers),
             "three named layers plus board reference")
    max_art_delta = 0.0
    art_counts = {}
    for layer in ART_LAYERS:
        dxf_primitives = dxf_art_primitives(art_doc, layer)
        json_primitives = artwork["layers"][layer]
        art_counts[layer] = len(json_primitives)
        max_art_delta = max(max_art_delta, compare_art(dxf_primitives, json_primitives))
    gate.add("artwork_dxf_json_match", max_art_delta < 1e-6,
             {"max_delta_mm": clean(max_art_delta), "primitive_counts": art_counts},
             "identical types/counts/coordinates; delta < 1e-6 mm")
    metrics = artwork_metrics(artwork["layers"])
    gate.add("copper_width", metrics["copper_min_width"] >= 0.20 - 1e-9,
             clean(metrics["copper_min_width"]), ">= 0.20 mm")
    gate.add("copper_spacing", metrics["copper_min_spacing"] >= 0.20 - 1e-9,
             clean(metrics["copper_min_spacing"]), ">= 0.20 mm")
    gate.add("copper_board_edge", metrics["copper_min_edge_clearance"] >= 0.50 - 1e-9,
             clean(metrics["copper_min_edge_clearance"]), ">= 0.50 mm")
    gate.add("copper_hole_keepout", metrics["copper_min_hole_center_clearance"] >= 2.60 - 1e-9,
             clean(metrics["copper_min_hole_center_clearance"]), ">= 2.60 mm from hole center")
    gate.add("silk_width", metrics["silk_min_width"] >= 0.15 - 1e-9,
             clean(metrics["silk_min_width"]), ">= 0.15 mm")
    gate.add("silk_text_height", metrics["silk_min_text_height"] >= 1.0 - 1e-9,
             clean(metrics["silk_min_text_height"]), ">= 1.00 mm")
    gate.add("silk_board_edge", metrics["silk_min_edge_clearance"] >= 0.50 - 1e-9,
             clean(metrics["silk_min_edge_clearance"]), ">= 0.50 mm")
    gate.add("silk_hole_keepout", metrics["silk_min_hole_center_clearance"] >= 3.10 - 1e-9,
             clean(metrics["silk_min_hole_center_clearance"]), ">= 3.10 mm from hole center")
    gate.add("enig_accent_count", 3 <= len(artwork["layers"]["ENIG_ACCENTS"]) <= 6,
             len(artwork["layers"]["ENIG_ACCENTS"]), "3–6 accents; default disabled")
    gate.add("artwork_metric_violations", len(metrics["violations"]) == 0,
             metrics["violations"], "no zero-length or DFM violations")

    parts = mechanical_parts()
    mechanical = mechanical_metrics(parts)
    gate.add("mechanical_no_overlap", mechanical["collision_count"] == 0,
             mechanical["collisions"], "0 overlapping envelopes")
    gate.add("mechanical_board_edge", mechanical["min_board_edge_clearance"] >= 0.50 - 1e-9,
             clean(mechanical["min_board_edge_clearance"]), ">= 0.50 mm for every envelope corner")
    gate.add("mechanical_hole_edge", mechanical["min_hole_edge_clearance"] >= 2.0 - 1e-9,
             clean(mechanical["min_hole_edge_clearance"]), ">= 2.00 mm from NPTH edge")

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    front_hasl = PREVIEW_DIR / "front_hasl_green_preview.png"
    front_enig = PREVIEW_DIR / "front_enig_gold_preview.png"
    mechanical_png = PREVIEW_DIR / "mechanical_budget_preview.png"
    render_front(artwork, False, front_hasl)
    render_front(artwork, True, front_enig)
    render_mechanical(parts, mechanical, mechanical_png)
    preview_info = []
    for path in (front_hasl, front_enig, mechanical_png):
        with Image.open(path) as image:
            width, height = image.size
        preview_info.append({"path": str(path.relative_to(ROOT)), "width_px": width,
                             "height_px": height, "bytes": path.stat().st_size})
    gate.add("preview_resolution", all(item["width_px"] >= 1200 for item in preview_info),
             preview_info, "all three previews >=1200 px wide")

    melody_path = PREVIEW_DIR / "melody_preview.wav"
    with wave.open(str(melody_path), "rb") as wav:
        melody_duration = wav.getnframes() / wav.getframerate()
        melody_format = {"channels": wav.getnchannels(), "sample_width": wav.getsampwidth(),
                         "sample_rate": wav.getframerate()}
    gate.add("melody_preview", abs(melody_duration - 20.0) < 1e-9
             and melody_format == {"channels": 1, "sample_width": 2, "sample_rate": 24000},
             {"duration_s": clean(melody_duration), **melody_format}, "20.000 s mono PCM16 at 24000 Hz")

    report = {
        "schema": "morse-wave.phase2-g2-report.v1",
        "overall_pass": gate.passed,
        "exit_code": 0 if gate.passed else 1,
        "units": "mm",
        "inputs": [{"path": str(path.relative_to(ROOT)), "sha256": sha256(path)}
                   for path in input_paths],
        "board": {"size_mm": [clean(v) for v in measured_size],
                  "closure_max_gap_mm": max_gap, "self_intersections": intersections,
                  "npth_diameter_mm": clean(hole_diameter), "npth_fr4_edge_mm": clean(hole_edge)},
        "artwork": {key: (clean(value) if isinstance(value, float) else value)
                    for key, value in metrics.items() if key != "violations"},
        "artwork_primitive_counts": art_counts,
        "mechanical": mechanical,
        "previews": preview_info,
        "checks": gate.checks,
        "notes": [
            "Mechanical rectangles are conservative envelopes, not released CAD footprints.",
            "BT1 envelope uses 23.5 mm length to include the 23.2 +/-0.3 mm drawing tolerance.",
            "Final sound-port, battery insertion and original-footprint courtyard DRC remain Phase 4 gates.",
        ],
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[{'PASS' if gate.passed else 'FAIL'}] G2 overall: {len(gate.checks)} checks")
    print(f"[OK] report: {REPORT_PATH}")
    for path in (front_hasl, front_enig, mechanical_png):
        print(f"[OK] preview: {path}")
    return 0 if gate.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
