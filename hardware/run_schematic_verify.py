#!/usr/bin/env python3
"""Morse Wave Mini Phase 3-A local schematic QA.

--self-test validates the frozen truth, embedded JavaScript truth and JS syntax,
then exercises the real-result parser with synthetic evidence and negative cases.
It never claims that JLCEDA was run.

--result BUILD_RESULT.json independently validates a real JLCEDA build result.
Only this mode writes output/previews/schematic_preview.png.

Stdlib only. No EDA window, ordering, payment, or Git operation is performed.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import copy
import csv
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "hardware" / "schematic_netlist_spec.json"
DEFAULT_BOM = ROOT / "docs" / "bom_draft.csv"
DEFAULT_JS = ROOT / "hardware" / "build_schematic.js"
STATIC_REPORT = ROOT / "hardware" / "schematic_static_qa_report.json"
REAL_REPORT = ROOT / "hardware" / "schematic_real_qa_report.json"
SELF_TEST_DIR = ROOT / ".phase3_work"
REAL_PNG = ROOT / "output" / "previews" / "schematic_preview.png"
EXPECTED_SAFETY_TEXT = "NO BAT ON 3V3 (Remove CR1632 before connecting ST-Link 3.3V!)"
DESIGNATOR_RE = re.compile(r"[A-Za-z]+\d+")
ENDPOINT_RE = re.compile(r"^([A-Z]+\d+)\.(\d+)$")


class SchemaError(ValueError):
    """Raised for an unknown or ambiguous netlist/BOM structure."""


def normalize_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", str(value).lower())


def json_load(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def pick_field(
    obj: dict[str, Any],
    aliases: Iterable[str],
    path: str,
    *,
    required: bool = True,
    default: Any = None,
) -> Any:
    """Pick a documented/common alias, failing on missing or conflicting fields."""
    wanted = {normalize_key(alias) for alias in aliases}
    matches = [(key, value) for key, value in obj.items() if normalize_key(key) in wanted]
    if not matches:
        if required:
            raise SchemaError(
                f"{path}: none of {sorted(wanted)} exists; available keys={sorted(obj)}"
            )
        return default
    first = matches[0][1]
    if any(value != first for _, value in matches[1:]):
        raise SchemaError(f"{path}: conflicting aliased fields {[key for key, _ in matches]}")
    return first


def truth_pin_index(spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for designator, component in spec["components"].items():
        for number, pin in component["pins"].items():
            index[f"{designator}.{number}"] = pin
    return index


def parse_designators(value: Any, path: str) -> list[str]:
    found = [item.upper() for item in DESIGNATOR_RE.findall(str(value or ""))]
    if not found:
        raise SchemaError(f"{path}: no designator found in {value!r}")
    if len(found) != len(set(found)):
        raise SchemaError(f"{path}: duplicate designator inside cell {value!r}")
    return found


def parse_frozen_bom(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_designator: dict[str, dict[str, Any]] = {}
    by_lcsc: dict[str, dict[str, Any]] = {}
    for row_number, row in enumerate(rows, start=2):
        designator_cell = (row.get("Designator") or "").strip()
        if not designator_cell or designator_cell == "SUBTOTAL":
            continue
        designators = parse_designators(designator_cell, f"{path}:{row_number}")
        lcsc = (row.get("LCSC") or "").strip().upper()
        mpn = (row.get("MPN") or "").strip()
        qty = int((row.get("Qty") or "").strip())
        if qty != len(designators):
            raise SchemaError(
                f"{path}:{row_number}: Qty={qty} but designators={designators}"
            )
        if lcsc in by_lcsc:
            raise SchemaError(f"Frozen BOM unexpectedly repeats LCSC row {lcsc}")
        by_lcsc[lcsc] = {
            "designators": set(designators),
            "qty": qty,
            "mpn": mpn,
            "unitPriceUSD": row.get("UnitPriceUSD"),
        }
        for designator in designators:
            if designator in by_designator:
                raise SchemaError(f"Frozen BOM duplicate designator {designator}")
            by_designator[designator] = {"LCSC": lcsc, "MPN": mpn, "Qty": 1}
    return {"rows": rows, "byDesignator": by_designator, "byLcsc": by_lcsc}


def validate_static_truth(
    spec: dict[str, Any], frozen_bom: dict[str, Any], js_path: Path
) -> dict[str, Any]:
    errors: list[str] = []
    checks: dict[str, Any] = {}

    def check(name: str, condition: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(condition), "detail": detail}
        if not condition:
            errors.append(f"{name}: {detail}")

    components = spec.get("components", {})
    networks = spec.get("networks", {})
    no_connect = spec.get("noConnect", [])
    procurement = spec.get("procurement", {})
    designators = list(components)
    check(
        "designator_keys_match_properties",
        all(key == value.get("Designator") for key, value in components.items()),
        designators,
    )
    check(
        "unique_designators",
        len({value.get("Designator") for value in components.values()}) == len(components),
        len(components),
    )

    pin_index = truth_pin_index(spec)
    all_pin_numbers = sum(len(component["pins"]) for component in components.values())
    check("pin_count_43", all_pin_numbers == 43 and len(pin_index) == 43, all_pin_numbers)
    check("network_count_11", len(networks) == 11, len(networks))
    check("no_connect_count_11", len(no_connect) == 11, len(set(no_connect)))

    connected: dict[str, str] = {}
    malformed_endpoints: list[str] = []
    function_mismatches: list[dict[str, Any]] = []
    duplicate_endpoints: list[str] = []
    for net, endpoints in networks.items():
        for endpoint in endpoints:
            if not ENDPOINT_RE.fullmatch(endpoint) or endpoint not in pin_index:
                malformed_endpoints.append(endpoint)
                continue
            if endpoint in connected:
                duplicate_endpoints.append(endpoint)
            connected[endpoint] = net
            actual_function = pin_index[endpoint].get("function")
            if actual_function != net:
                function_mismatches.append(
                    {"endpoint": endpoint, "net": net, "pinFunction": actual_function}
                )
    check("all_network_endpoints_valid", not malformed_endpoints, malformed_endpoints)
    check("network_endpoint_functions_match", not function_mismatches, function_mismatches)
    check("no_duplicate_network_endpoint", not duplicate_endpoints, duplicate_endpoints)
    check(
        "connected_pin_count_32",
        len(connected) == 32,
        {"count": len(connected), "endpoints": sorted(connected)},
    )

    nc_set = set(no_connect)
    check("no_connect_not_nettted", not (nc_set & set(connected)), sorted(nc_set & set(connected)))
    check(
        "all_43_pins_covered_once",
        set(pin_index) == set(connected) | nc_set and not (set(connected) & nc_set),
        {
            "missing": sorted(set(pin_index) - set(connected) - nc_set),
            "extra": sorted((set(connected) | nc_set) - set(pin_index)),
        },
    )
    bad_nc_functions = [
        endpoint for endpoint in no_connect if pin_index.get(endpoint, {}).get("function") != "NO_CONNECT"
    ]
    check("no_connect_functions", not bad_nc_functions, bad_nc_functions)
    connected_nc_functions = [
        endpoint
        for endpoint, pin in pin_index.items()
        if endpoint not in nc_set and pin.get("function") == "NO_CONNECT"
    ]
    check("no_unclassified_no_connect", not connected_nc_functions, connected_nc_functions)

    expected_swd = {"TP1": "VCC", "TP2": "GND", "TP3": "SWDIO", "TP4": "SWCLK", "TP5": "NRST"}
    actual_swd = {
        designator: components[designator]["pins"]["1"]["function"]
        for designator in expected_swd
        if designator in components
    }
    check("swd_five_testpoints", actual_swd == expected_swd, actual_swd)
    check("safety_text_exact", spec.get("safetyText") == EXPECTED_SAFETY_TEXT, spec.get("safetyText"))
    check(
        "switch_internal_groups",
        components.get("SW1", {}).get("internalGroups") == [["1", "2"], ["3", "4"]],
        components.get("SW1", {}).get("internalGroups"),
    )

    bom_designators = set(frozen_bom["byDesignator"])
    bom_components = {key for key, value in components.items() if value.get("AddIntoBom")}
    check(
        "bom_designators_match_spec",
        bom_designators == bom_components,
        {"frozenBom": sorted(bom_designators), "specAddIntoBom": sorted(bom_components)},
    )
    bom_identity_mismatches = []
    for designator, expected in frozen_bom["byDesignator"].items():
        component = components.get(designator, {})
        if component.get("LCSC") != expected["LCSC"] or component.get("MPN") != expected["MPN"]:
            bom_identity_mismatches.append(
                {
                    "designator": designator,
                    "specLCSC": component.get("LCSC"),
                    "bomLCSC": expected["LCSC"],
                    "specMPN": component.get("MPN"),
                    "bomMPN": expected["MPN"],
                }
            )
    check("bom_lcsc_mpn_match_spec", not bom_identity_mismatches, bom_identity_mismatches)
    physical_count = sum(row["qty"] for row in frozen_bom["byLcsc"].values())
    unique_lcsc = {component.get("LCSC") for component in components.values() if component.get("AddIntoBom")}
    check(
        "procurement_9_components_8_lcsc",
        physical_count == 9
        and len(frozen_bom["byLcsc"]) == 8
        and len(unique_lcsc) == 8
        and procurement.get("physicalComponentCount") == 9
        and procurement.get("uniqueLcscCount") == 8,
        {"physicalCount": physical_count, "uniqueLCSC": sorted(unique_lcsc)},
    )
    testpoints = [key for key, value in components.items() if not value.get("AddIntoBom")]
    check(
        "testpoints_excluded_and_no_fake_lcsc",
        set(testpoints) == set(expected_swd)
        and all(components[key].get("LCSC") is None for key in testpoints),
        testpoints,
    )

    js_text = js_path.read_text(encoding="utf-8")
    marker = re.search(
        r"/\* EMBEDDED_TRUTH_JSON_BEGIN \*/\s*(\{.*?\})\s*/\* EMBEDDED_TRUTH_JSON_END \*/",
        js_text,
        flags=re.DOTALL,
    )
    embedded = None
    embedded_error = None
    if marker:
        try:
            embedded = json.loads(marker.group(1))
        except json.JSONDecodeError as exc:
            embedded_error = str(exc)
    else:
        embedded_error = "truth markers not found"
    check(
        "javascript_embedded_truth_exact",
        embedded == spec,
        embedded_error or ("exact JSON object match" if embedded == spec else "embedded JSON differs"),
    )

    required_tokens = [
        "eda.dmt_Project.getCurrentProjectInfo",
        "SAFE_ABORT",
        "eda.lib_Device.getByLcscIds",
        "eda.lib_Symbol.getGeometry",
        "eda.sch_SourcePrimitiveComponent.add",
        "eda.sch_SourcePin.getGeometry",
        "eda.sch_SourcePrimitiveWire.add",
        "eda.sch_SourcePrimitiveAttribute.addNetLabel",
        "eda.sch_SourcePin.setNoConnect",
        "eda.sch_SourceDocument.waitForPersistReady",
        "eda.sch_Document.waitForAllDocsConsistent",
        "eda.sch_Drc.check(true, false, true)",
        "eda.sch_Netlist.getNetlist('JLCEDA')",
        "eda.sch_ManufactureData.getBomFile",
        "eda.sch_ManufactureData.getPngFile",
    ]
    missing_tokens = [token for token in required_tokens if token not in js_text]
    check("required_real_api_calls_present", not missing_tokens, missing_tokens)
    forbidden_tokens = ["placePcbOrder", "placeComponentsOrder", "git commit", "git push"]
    present_forbidden = [token for token in forbidden_tokens if token in js_text]
    check("no_order_or_git_mutation_tokens", not present_forbidden, present_forbidden)
    precheck_index = js_text.find("eda.dmt_Project.getCurrentProjectInfo")
    create_index = js_text.find("eda.dmt_Project.createProject")
    open_index = js_text.find("eda.dmt_Project.openProject")
    check(
        "project_guard_precedes_create_and_open",
        -1 < precheck_index < create_index and create_index < open_index,
        {"precheck": precheck_index, "create": create_index, "open": open_index},
    )

    node_executable = shutil.which("node")
    if node_executable:
        completed = subprocess.run(
            [node_executable, "--check", str(js_path)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        node_result = {
            "run": True,
            "pass": completed.returncode == 0,
            "returnCode": completed.returncode,
            "stdout": completed.stdout.strip(),
            "stderr": completed.stderr.strip(),
        }
    else:
        node_result = {"run": False, "pass": False, "error": "node executable not found"}
    checks["node_syntax_check"] = node_result
    if not node_result["pass"]:
        errors.append(f"node_syntax_check: {node_result}")

    return {
        "pass": not errors,
        "errors": errors,
        "checks": checks,
        "counts": {
            "schematicComponents": len(components),
            "pins": len(pin_index),
            "connectedPins": len(connected),
            "noConnectPins": len(nc_set),
            "networks": len(networks),
            "procurementComponents": physical_count,
            "uniqueLCSC": len(unique_lcsc),
            "testPointsExcludedFromBom": len(testpoints),
        },
    }


def parse_netlist(raw: Any) -> dict[str, Any]:
    """Parse JLCEDA components[].pins; unknown shapes fail with their key path."""
    if isinstance(raw, str):
        if not raw.strip():
            raise SchemaError("netlist is an empty string")
        try:
            root = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise SchemaError(f"netlist is not valid JSON: {exc}") from exc
    elif isinstance(raw, dict):
        root = raw
    else:
        raise SchemaError(f"netlist: expected JSON string/object, got {type(raw).__name__}")
    if not isinstance(root, dict):
        raise SchemaError(f"netlist root: expected object, got {type(root).__name__}")
    components = pick_field(root, ["components"], "$netlist")
    if isinstance(components, dict) and root.get("version") == "2.0.0":
        components = [
            {"designator": pick_field(pick_field(c, ["props"], uid), ["Designator"], uid),
             "pins": pick_field(c, ["pinInfoMap"], uid)}
            for uid, c in components.items()
        ]
    if not isinstance(components, list):
        raise SchemaError(f"$netlist.components: expected array, got {type(components).__name__}")

    pins_by_endpoint: dict[str, str | None] = {}
    no_connect_flags: set[str] = set()
    component_designators: list[str] = []
    for component_index, component in enumerate(components):
        cpath = f"$netlist.components[{component_index}]"
        if not isinstance(component, dict):
            raise SchemaError(f"{cpath}: expected object, keys/shape={type(component).__name__}")
        designator = str(
            pick_field(
                component,
                ["designator", "reference", "refDes", "ref"],
                cpath,
            )
        ).strip().upper()
        if not DESIGNATOR_RE.fullmatch(designator):
            raise SchemaError(f"{cpath}: invalid designator {designator!r}; keys={sorted(component)}")
        if designator in component_designators:
            raise SchemaError(f"{cpath}: duplicate designator {designator}")
        component_designators.append(designator)
        pins = pick_field(component, ["pins"], cpath)

        pin_items: list[tuple[str | None, Any, str]] = []
        if isinstance(pins, list):
            pin_items = [(None, pin, f"{cpath}.pins[{index}]") for index, pin in enumerate(pins)]
        elif isinstance(pins, dict):
            pin_items = [(str(number), pin, f"{cpath}.pins[{number!r}]") for number, pin in pins.items()]
        else:
            raise SchemaError(f"{cpath}.pins: expected array/object, got {type(pins).__name__}")

        seen_numbers: set[str] = set()
        for key_number, pin, ppath in pin_items:
            if isinstance(pin, dict):
                number_value = pick_field(
                    pin,
                    ["pinNumber", "pinNum", "number", "num", "pin", "padNumber"],
                    ppath,
                    required=key_number is None,
                    default=key_number,
                )
                net_value = pick_field(
                    pin,
                    ["net", "netName", "network"],
                    ppath,
                    required=False,
                    default=None,
                )
                nc_value = pick_field(
                    pin,
                    ["noConnect", "no_connection", "nc"],
                    ppath,
                    required=False,
                    default=False,
                )
            elif key_number is not None and isinstance(pin, (str, int, float, type(None))):
                # Compatible with a mapping such as pins: {"1": "VCC"}.
                number_value = key_number
                net_value = pin
                nc_value = False
            else:
                raise SchemaError(
                    f"{ppath}: expected pin object (or scalar in pin-number mapping); "
                    f"got {type(pin).__name__}"
                )
            number = str(number_value).strip()
            if not number:
                raise SchemaError(f"{ppath}: empty pinNumber")
            if number in seen_numbers:
                raise SchemaError(f"{cpath}: duplicate pinNumber {number}")
            seen_numbers.add(number)
            if isinstance(net_value, dict):
                net_value = pick_field(
                    net_value,
                    ["name", "net", "netName"],
                    f"{ppath}.net",
                    required=False,
                    default=None,
                )
            net = None if net_value is None or str(net_value).strip() == "" else str(net_value).strip()
            endpoint = f"{designator}.{number}"
            pins_by_endpoint[endpoint] = net
            if nc_value is True or str(nc_value).strip().lower() in {"true", "yes", "1"}:
                no_connect_flags.add(endpoint)

    nets: dict[str, set[str]] = defaultdict(set)
    for endpoint, net in pins_by_endpoint.items():
        if net is not None:
            nets[net].add(endpoint)
    return {
        "designators": component_designators,
        "pins": pins_by_endpoint,
        "nets": {key: value for key, value in nets.items()},
        "noConnectFlags": no_connect_flags,
    }


def decode_csv_base64(encoded: Any) -> tuple[str, list[dict[str, str]], list[str]]:
    if not isinstance(encoded, str) or not encoded.strip():
        raise SchemaError("bomCsvBase64 is missing or not a non-empty string")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise SchemaError(f"bomCsvBase64 is invalid: {exc}") from exc
    text = None
    for encoding in (("utf-16",) if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else ("utf-8-sig", "gb18030")):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise SchemaError("BOM CSV is neither UTF-8 nor GB18030")
    reader = csv.DictReader(io.StringIO(text), delimiter="\t" if "\t" in text.partition("\n")[0] else ",")
    if not reader.fieldnames:
        raise SchemaError("BOM CSV has no header")
    return text, list(reader), list(reader.fieldnames)


def find_csv_column(fieldnames: list[str], aliases: Iterable[str], required: bool = True) -> str | None:
    wanted = {normalize_key(alias) for alias in aliases}
    matches = [name for name in fieldnames if normalize_key(name) in wanted]
    if len(matches) > 1:
        raise SchemaError(f"BOM has ambiguous columns {matches} for aliases {sorted(wanted)}")
    if not matches:
        if required:
            raise SchemaError(f"BOM lacks column {sorted(wanted)}; headers={fieldnames}")
        return None
    return matches[0]


def verify_bom_csv(encoded: Any, frozen_bom: dict[str, Any]) -> dict[str, Any]:
    _, rows, fieldnames = decode_csv_base64(encoded)
    des_col = find_csv_column(
        fieldnames, ["Designator", "Designators", "Reference", "References", "RefDes", "位号"]
    )
    lcsc_col = find_csv_column(
        fieldnames,
        ["LCSC", "LCSC Part", "LCSC Part Number", "Supplier Part", "Supplier Part Number", "立创编号", "立创料号"],
    )
    qty_col = find_csv_column(fieldnames, ["Qty", "Quantity", "Count", "数量"])
    mpn_col = find_csv_column(
        fieldnames,
        ["MPN", "Manufacturer Part", "Manufacturer Part Number", "原厂型号", "制造商型号"],
        required=False,
    )

    actual_des_lcsc: dict[str, str] = {}
    actual_by_lcsc_qty: dict[str, int] = defaultdict(int)
    actual_by_lcsc_des: dict[str, set[str]] = defaultdict(set)
    mpn_mismatches: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=2):
        if not any((value or "").strip() for value in row.values()):
            continue
        path = f"BOM row {index}"
        designators = parse_designators(row.get(des_col), path)
        lcsc = str(row.get(lcsc_col) or "").strip().upper()
        if not re.fullmatch(r"C\d+", lcsc):
            raise SchemaError(f"{path}: invalid LCSC value {lcsc!r}")
        try:
            qty = int(str(row.get(qty_col) or "").strip())
        except ValueError as exc:
            raise SchemaError(f"{path}: invalid quantity {row.get(qty_col)!r}") from exc
        if qty != len(designators):
            raise SchemaError(f"{path}: quantity {qty} != designator count {len(designators)}")
        for designator in designators:
            if designator in actual_des_lcsc:
                raise SchemaError(f"{path}: duplicate BOM designator {designator}")
            actual_des_lcsc[designator] = lcsc
            actual_by_lcsc_des[lcsc].add(designator)
        actual_by_lcsc_qty[lcsc] += qty
        if mpn_col:
            actual_mpn = str(row.get(mpn_col) or "").strip()
            expected_mpns = {frozen_bom["byDesignator"][des]["MPN"] for des in designators if des in frozen_bom["byDesignator"]}
            if expected_mpns and (len(expected_mpns) != 1 or actual_mpn != next(iter(expected_mpns))):
                mpn_mismatches.append(
                    {"row": index, "actual": actual_mpn, "expected": sorted(expected_mpns)}
                )

    errors: list[str] = []
    expected_des = set(frozen_bom["byDesignator"])
    actual_des = set(actual_des_lcsc)
    if actual_des != expected_des:
        errors.append(
            f"BOM designators differ: missing={sorted(expected_des - actual_des)} "
            f"extra={sorted(actual_des - expected_des)}"
        )
    expected_lcsc = set(frozen_bom["byLcsc"])
    actual_lcsc = set(actual_by_lcsc_des)
    if actual_lcsc != expected_lcsc:
        errors.append(
            f"BOM LCSC set differs: missing={sorted(expected_lcsc - actual_lcsc)} "
            f"extra={sorted(actual_lcsc - expected_lcsc)}"
        )
    for lcsc in sorted(expected_lcsc & actual_lcsc):
        expected = frozen_bom["byLcsc"][lcsc]
        if actual_by_lcsc_des[lcsc] != expected["designators"]:
            errors.append(
                f"{lcsc} designators differ: expected={sorted(expected['designators'])} "
                f"actual={sorted(actual_by_lcsc_des[lcsc])}"
            )
        if actual_by_lcsc_qty[lcsc] != expected["qty"]:
            errors.append(
                f"{lcsc} quantity differs: expected={expected['qty']} actual={actual_by_lcsc_qty[lcsc]}"
            )
    for designator in sorted(expected_des & actual_des):
        expected_lcsc_for_des = frozen_bom["byDesignator"][designator]["LCSC"]
        if actual_des_lcsc[designator] != expected_lcsc_for_des:
            errors.append(
                f"{designator} LCSC differs: expected={expected_lcsc_for_des} actual={actual_des_lcsc[designator]}"
            )
    if mpn_mismatches:
        errors.append(f"BOM MPN mismatches: {mpn_mismatches}")
    if len(actual_des) != 9 or len(actual_lcsc) != 8:
        errors.append(f"BOM count must be 9 components/8 LCSC, got {len(actual_des)}/{len(actual_lcsc)}")
    if any(designator.startswith("TP") for designator in actual_des):
        errors.append("Test points leaked into procurement BOM")

    return {
        "pass": not errors,
        "errors": errors,
        "componentCount": len(actual_des),
        "uniqueLCSCCount": len(actual_lcsc),
        "designators": sorted(actual_des),
        "lcsc": sorted(actual_lcsc),
        "mpnColumnChecked": bool(mpn_col),
    }


def decode_png_base64(encoded: Any, output_path: Path | None) -> dict[str, Any]:
    if not isinstance(encoded, str) or not encoded.strip():
        raise SchemaError("pngBase64 is missing or not a non-empty string")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise SchemaError(f"pngBase64 is invalid: {exc}") from exc
    if len(raw) < 33 or raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[12:16] != b"IHDR":
        raise SchemaError("decoded pngBase64 is not a PNG with an IHDR header")
    width, height = struct.unpack(">II", raw[16:24])
    if width < 1 or height < 1:
        raise SchemaError(f"invalid PNG dimensions {width}x{height}")
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(raw)
    return {
        "pass": True,
        "width": width,
        "height": height,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "savedTo": str(output_path) if output_path is not None else None,
    }


def verify_erc(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, list):
        raise SchemaError(f"erc must be a detailed array, got {type(raw).__name__}")
    errors: list[str] = []
    warnings: list[Any] = []
    floating_warnings: list[Any] = []
    fatal_count = 0
    error_count = 0
    for index, item in enumerate(raw):
        if not isinstance(item, dict) or "type" not in item:
            raise SchemaError(f"erc[{index}]: expected object with type; value={item!r}")
        violation_type = str(item["type"])
        normalized = violation_type.lower()
        if normalized == "fatalerror":
            fatal_count += 1
            errors.append(f"erc[{index}] fatalError: {item}")
        elif normalized == "error":
            error_count += 1
            errors.append(f"erc[{index}] error: {item}")
        elif normalized == "warn":
            warnings.append(item)
            rendered = json.dumps(item, ensure_ascii=False).upper()
            if re.search(r"CHECKFLOATPIN|SHOWFLOATING|SHOWDANDLING|FLOAT|DANGL", rendered):
                floating_warnings.append(item)
                errors.append(f"erc[{index}] floating/dangling warning: {item}")
        else:
            raise SchemaError(f"erc[{index}]: unknown violation type {violation_type!r}; item={item}")
    return {
        "pass": not errors,
        "errors": errors,
        "fatalErrorCount": fatal_count,
        "errorCount": error_count,
        "warningCount": len(warnings),
        "floatingOrDanglingWarningCount": len(floating_warnings),
        "nonFloatingWarnings": [item for item in warnings if item not in floating_warnings],
    }


def unwrap_build_result(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise SchemaError(f"build result root must be object, got {type(payload).__name__}")
    if payload.get("ok") is False:
        raise SchemaError(f"build/invoke returned failure: {payload.get('error', payload)}")
    current = payload
    # Accommodate an outer invoke {ok:true,value:{...}} without guessing arbitrary wrappers.
    if "netlist" not in current and isinstance(current.get("value"), dict):
        current = current["value"]
    if "netlist" not in current and isinstance(current.get("result"), dict):
        current = current["result"]
    if "netlist" not in current:
        raise SchemaError(f"build result lacks netlist; top-level keys={sorted(current)}")
    return current


def verify_build_payload(
    original_payload: Any,
    spec: dict[str, Any],
    frozen_bom: dict[str, Any],
    *,
    png_output: Path | None,
    mode: str,
) -> dict[str, Any]:
    errors: list[str] = []
    report: dict[str, Any] = {
        "schema": "morse-wave.schematic-qa-report.v1",
        "mode": mode,
        "pass": False,
        "errors": errors,
    }
    try:
        payload = unwrap_build_result(original_payload)
    except (SchemaError, ValueError) as exc:
        errors.append(str(exc))
        return report

    if not isinstance(payload.get("projectUuid"), str) or not payload.get("projectUuid"):
        errors.append("projectUuid is missing or empty")

    # Build-placed component identity is independent evidence in addition to the exported BOM.
    placed = payload.get("components")
    placed_check: dict[str, Any] = {}
    if not isinstance(placed, list):
        errors.append(f"components must be an array, got {type(placed).__name__}")
    else:
        placed_by_des: dict[str, dict[str, Any]] = {}
        for index, item in enumerate(placed):
            if not isinstance(item, dict) or not item.get("designator"):
                errors.append(f"components[{index}] lacks designator: {item!r}")
                continue
            designator = str(item["designator"]).upper()
            if designator in placed_by_des:
                errors.append(f"duplicate placed designator {designator}")
            placed_by_des[designator] = item
        expected_des = set(spec["components"])
        if set(placed_by_des) != expected_des:
            errors.append(
                f"placed designators differ: missing={sorted(expected_des - set(placed_by_des))} "
                f"extra={sorted(set(placed_by_des) - expected_des)}"
            )
        identity_mismatches = []
        for designator in sorted(expected_des & set(placed_by_des)):
            expected = spec["components"][designator]
            actual = placed_by_des[designator]
            if actual.get("LCSC") != expected.get("LCSC") or actual.get("AddIntoBom") != expected.get("AddIntoBom"):
                identity_mismatches.append(
                    {
                        "designator": designator,
                        "expectedLCSC": expected.get("LCSC"),
                        "actualLCSC": actual.get("LCSC"),
                        "expectedAddIntoBom": expected.get("AddIntoBom"),
                        "actualAddIntoBom": actual.get("AddIntoBom"),
                    }
                )
        if identity_mismatches:
            errors.append(f"placed component identity mismatches: {identity_mismatches}")
        placed_check = {
            "componentCount": len(placed_by_des),
            "designators": sorted(placed_by_des),
            "identityMismatches": identity_mismatches,
        }
    report["placedComponents"] = placed_check

    # Netlist: exact 43-pin coverage and exact 11-net equality.
    try:
        parsed = parse_netlist(payload.get("netlist"))
        expected_pins = truth_pin_index(spec)
        actual_pins = parsed["pins"]
        expected_endpoints = set(expected_pins)
        actual_endpoints = set(actual_pins)
        net_errors: list[str] = []
        if set(parsed["designators"]) != set(spec["components"]):
            net_errors.append(
                f"netlist designators differ: expected={sorted(spec['components'])} actual={sorted(parsed['designators'])}"
            )
        if actual_endpoints != expected_endpoints:
            net_errors.append(
                f"netlist pin coverage differs: missing={sorted(expected_endpoints - actual_endpoints)} "
                f"extra={sorted(actual_endpoints - expected_endpoints)}"
            )
        expected_nets = {net: set(endpoints) for net, endpoints in spec["networks"].items()}
        actual_nets = parsed["nets"]
        for net in sorted(set(expected_nets) | set(actual_nets)):
            if actual_nets.get(net, set()) != expected_nets.get(net, set()):
                net_errors.append(
                    f"net {net}: expected={sorted(expected_nets.get(net, set()))} "
                    f"actual={sorted(actual_nets.get(net, set()))}"
                )
        for endpoint in spec["noConnect"]:
            if actual_pins.get(endpoint) is not None:
                net_errors.append(f"NoConnect pin {endpoint} is incorrectly netted as {actual_pins.get(endpoint)}")
        unmarked_unconnected = sorted(
            endpoint
            for endpoint in expected_endpoints & actual_endpoints
            if actual_pins[endpoint] is None and endpoint not in set(spec["noConnect"])
        )
        if unmarked_unconnected:
            net_errors.append(f"critical/connected pins are floating: {unmarked_unconnected}")
        if net_errors:
            errors.extend(net_errors)
        report["netlist"] = {
            "pass": not net_errors,
            "errors": net_errors,
            "componentCount": len(parsed["designators"]),
            "pinCount": len(actual_pins),
            "networkCount": len(actual_nets),
            "noConnectFlagCount": len(parsed["noConnectFlags"]),
            "networks": {net: sorted(items) for net, items in sorted(actual_nets.items())},
        }
    except (SchemaError, ValueError, TypeError) as exc:
        errors.append(f"netlist schema/parse failure: {exc}")
        report["netlist"] = {"pass": False, "error": str(exc)}

    try:
        erc_report = verify_erc(payload.get("erc"))
        report["erc"] = erc_report
        errors.extend(erc_report["errors"])
    except (SchemaError, ValueError, TypeError) as exc:
        errors.append(f"ERC schema/parse failure: {exc}")
        report["erc"] = {"pass": False, "error": str(exc)}

    try:
        bom_report = verify_bom_csv(payload.get("bomCsvBase64"), frozen_bom)
        report["bom"] = bom_report
        errors.extend(bom_report["errors"])
    except (SchemaError, ValueError, TypeError) as exc:
        errors.append(f"BOM schema/parse failure: {exc}")
        report["bom"] = {"pass": False, "error": str(exc)}

    try:
        report["png"] = decode_png_base64(payload.get("pngBase64"), png_output)
    except (SchemaError, ValueError, TypeError, OSError) as exc:
        errors.append(f"PNG decode/save failure: {exc}")
        report["png"] = {"pass": False, "error": str(exc)}

    report["pass"] = not errors
    report["summary"] = {
        "errorCount": len(errors),
        "netlistPass": report.get("netlist", {}).get("pass", False),
        "ercPass": report.get("erc", {}).get("pass", False),
        "bomPass": report.get("bom", {}).get("pass", False),
        "pngPass": report.get("png", {}).get("pass", False),
    }
    return report


def make_test_png() -> bytes:
    """Small valid RGBA PNG used only in .phase3_work, never as a deliverable preview."""
    width = height = 16
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            row.extend((20 + x * 8, 80 + y * 6, 150, 255))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def make_synthetic_payload(spec: dict[str, Any], frozen_bom: dict[str, Any]) -> dict[str, Any]:
    pin_index = truth_pin_index(spec)
    endpoint_net = {
        endpoint: net for net, endpoints in spec["networks"].items() for endpoint in endpoints
    }
    components = []
    placed = []
    for designator, component in spec["components"].items():
        pins = []
        for number, pin in component["pins"].items():
            endpoint = f"{designator}.{number}"
            pins.append(
                {
                    "pinNumber": number,
                    "pinName": pin["name"],
                    "net": endpoint_net.get(endpoint),
                    "noConnect": endpoint in set(spec["noConnect"]),
                }
            )
        components.append(
            {
                "designator": designator,
                "LCSC": component["LCSC"],
                "pins": pins,
            }
        )
        placed.append(
            {
                "designator": designator,
                "LCSC": component["LCSC"],
                "AddIntoBom": component["AddIntoBom"],
            }
        )
    netlist = {"components": components}

    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=["Designator", "LCSC", "MPN", "Quantity"])
    writer.writeheader()
    for lcsc, row in frozen_bom["byLcsc"].items():
        writer.writerow(
            {
                "Designator": ",".join(sorted(row["designators"])),
                "LCSC": lcsc,
                "MPN": row["mpn"],
                "Quantity": row["qty"],
            }
        )
    return {
        "schema": "morse-wave.synthetic-build-result.NOT_REAL_EDA",
        "projectUuid": "SYNTHETIC-NOT-REAL-EDA",
        "components": placed,
        "erc": [],
        "netlist": json.dumps(netlist, ensure_ascii=False),
        "bomCsvBase64": base64.b64encode(output.getvalue().encode("utf-8")).decode("ascii"),
        "pngBase64": base64.b64encode(make_test_png()).decode("ascii"),
    }


def run_self_test(spec: dict[str, Any], frozen_bom: dict[str, Any], js_path: Path) -> dict[str, Any]:
    static = validate_static_truth(spec, frozen_bom, js_path)
    synthetic_payload = make_synthetic_payload(spec, frozen_bom)
    SELF_TEST_DIR.mkdir(parents=True, exist_ok=True)
    synthetic_png = SELF_TEST_DIR / "self_test_schematic_preview.png"
    synthetic = verify_build_payload(
        synthetic_payload,
        spec,
        frozen_bom,
        png_output=synthetic_png,
        mode="synthetic_parser_test/not_real_eda",
    )

    negative_cases: dict[str, Any] = {}

    wrong_net = copy.deepcopy(synthetic_payload)
    wrong_net_root = json.loads(wrong_net["netlist"])
    for component in wrong_net_root["components"]:
        if component["designator"] == "U1":
            for pin in component["pins"]:
                if pin["pinNumber"] == "13":
                    pin["net"] = "GND"
    wrong_net["netlist"] = json.dumps(wrong_net_root)
    wrong_net_report = verify_build_payload(
        wrong_net, spec, frozen_bom, png_output=None, mode="negative/wrong_net"
    )
    negative_cases["wrong_net_must_fail"] = {
        "pass": not wrong_net_report["pass"],
        "detected": wrong_net_report["errors"],
    }

    floating_erc = copy.deepcopy(synthetic_payload)
    floating_erc["erc"] = [
        {"type": "warn", "rule": "CHECKFLOATPIN", "message": "synthetic floating pin"}
    ]
    floating_report = verify_build_payload(
        floating_erc, spec, frozen_bom, png_output=None, mode="negative/floating_erc"
    )
    negative_cases["floating_warning_must_fail"] = {
        "pass": not floating_report["pass"],
        "detected": floating_report["errors"],
    }

    wrong_lcsc = copy.deepcopy(synthetic_payload)
    wrong_lcsc["components"][0]["LCSC"] = "C0"
    wrong_lcsc_report = verify_build_payload(
        wrong_lcsc, spec, frozen_bom, png_output=None, mode="negative/wrong_lcsc"
    )
    negative_cases["wrong_lcsc_must_fail"] = {
        "pass": not wrong_lcsc_report["pass"],
        "detected": wrong_lcsc_report["errors"],
    }

    unknown_schema = copy.deepcopy(synthetic_payload)
    unknown_schema["netlist"] = json.dumps(
        {"components": [{"designator": "U1", "pins": [{"mystery": "1"}]}]}
    )
    unknown_report = verify_build_payload(
        unknown_schema, spec, frozen_bom, png_output=None, mode="negative/unknown_schema"
    )
    negative_cases["unknown_pin_schema_must_fail_with_path"] = {
        "pass": not unknown_report["pass"]
        and any("$netlist.components[0].pins[0]" in error for error in unknown_report["errors"]),
        "detected": unknown_report["errors"],
    }

    negative_pass = all(case["pass"] for case in negative_cases.values())
    overall_pass = static["pass"] and synthetic["pass"] and negative_pass
    errors = list(static["errors"])
    if not synthetic["pass"]:
        errors.append(f"synthetic positive parser test failed: {synthetic['errors']}")
    if not negative_pass:
        errors.append("one or more negative mutation tests were not rejected")

    return {
        "schema": "morse-wave.schematic-static-qa-report.v1",
        "status": "static_only/not_real_eda",
        "realEdaExecuted": False,
        "realErcObtained": False,
        "pass": overall_pass,
        "errors": errors,
        "staticTruthAndJavaScript": static,
        "syntheticPositiveTest": {
            "pass": synthetic["pass"],
            "summary": synthetic.get("summary"),
            "netlist": synthetic.get("netlist"),
            "erc": synthetic.get("erc"),
            "bom": synthetic.get("bom"),
            "png": synthetic.get("png"),
            "errors": synthetic["errors"],
        },
        "negativeMutationTests": negative_cases,
        "boundary": "This report proves local/static/parser checks only. Real JLCEDA build, ERC, netlist, BOM and preview remain pending Codex CLI execution.",
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true", help="run static and synthetic QA only")
    mode.add_argument("--result", type=Path, help="real build result JSON from build_schematic.js")
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--bom", type=Path, default=DEFAULT_BOM)
    parser.add_argument("--build-js", type=Path, default=DEFAULT_JS)
    parser.add_argument("--report", type=Path, help="override QA report path")
    parser.add_argument("--png", type=Path, default=REAL_PNG, help="real-result PNG output path")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    spec = json_load(args.spec)
    frozen_bom = parse_frozen_bom(args.bom)

    if args.self_test:
        report = run_self_test(spec, frozen_bom, args.build_js)
        report_path = args.report or STATIC_REPORT
        write_json(report_path, report)
        counts = report["staticTruthAndJavaScript"]["counts"]
        print(
            "静态/合成自检："
            + ("通过" if report["pass"] else "失败")
            + f"；器件 {counts['schematicComponents']}，引脚 {counts['pins']}，"
            + f"网络 {counts['networks']}，NC {counts['noConnectPins']}，"
            + f"采购 {counts['procurementComponents']} 颗/{counts['uniqueLCSC']} 种。"
        )
        print("边界：static_only/not_real_eda；未执行真实 EDA 构建或取得真实 ERC。")
        print(f"报告：{report_path}")
        if not report["pass"]:
            for error in report["errors"]:
                print(f"ERROR: {error}", file=sys.stderr)
        return 0 if report["pass"] else 1

    payload = json_load(args.result)
    report = verify_build_payload(
        payload,
        spec,
        frozen_bom,
        png_output=args.png,
        mode="real_build_result_verification",
    )
    report["inputResult"] = str(args.result.resolve())
    report["note"] = "QA verdict applies to the supplied real build result; it is not a static/synthetic result."
    report_path = args.report or REAL_REPORT
    write_json(report_path, report)
    print("真实构建结果核验：" + ("通过" if report["pass"] else "失败"))
    print(f"摘要：{json.dumps(report.get('summary', {}), ensure_ascii=False)}")
    if report.get("png", {}).get("savedTo"):
        print(f"PNG：{report['png']['savedTo']}")
    print(f"报告：{report_path}")
    if not report["pass"]:
        for error in report["errors"]:
            print(f"ERROR: {error}", file=sys.stderr)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
