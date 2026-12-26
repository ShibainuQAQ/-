#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the exact Morse Wave Mini board outline in DXF and JSON.

Coordinates are millimetres, origin at the lower-left corner.  The ordered
outer contour alternates non-zero straight segments and true 90-degree arcs.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import ezdxf

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 42.0
HEIGHT = 24.0
RADIUS = 3.0
HOLE_CENTER = (4.5, 4.5)
HOLE_DIAMETER = 3.2


def clean(value: float) -> float:
    value = round(float(value), 9)
    return 0.0 if abs(value) < 1e-12 else value


def point(x: float, y: float) -> list[float]:
    return [clean(x), clean(y)]


def outer_segments() -> list[dict]:
    """Return a clockwise-free, counter-clockwise closed outer contour."""
    return [
        {"type": "line", "start": point(3, 0), "end": point(39, 0)},
        {"type": "arc", "center": point(39, 3), "radius": RADIUS,
         "start_angle_deg": 270.0, "end_angle_deg": 360.0},
        {"type": "line", "start": point(42, 3), "end": point(42, 21)},
        {"type": "arc", "center": point(39, 21), "radius": RADIUS,
         "start_angle_deg": 0.0, "end_angle_deg": 90.0},
        {"type": "line", "start": point(39, 24), "end": point(3, 24)},
        {"type": "arc", "center": point(3, 21), "radius": RADIUS,
         "start_angle_deg": 90.0, "end_angle_deg": 180.0},
        {"type": "line", "start": point(0, 21), "end": point(0, 3)},
        {"type": "arc", "center": point(3, 3), "radius": RADIUS,
         "start_angle_deg": 180.0, "end_angle_deg": 270.0},
    ]


def arc_point(segment: dict, angle_deg: float) -> tuple[float, float]:
    angle = math.radians(angle_deg)
    return (
        segment["center"][0] + segment["radius"] * math.cos(angle),
        segment["center"][1] + segment["radius"] * math.sin(angle),
    )


def validate_source_geometry(segments: list[dict]) -> None:
    """Fail before export if closure or non-zero segment invariants are broken."""
    previous_end: tuple[float, float] | None = None
    first_start: tuple[float, float] | None = None
    for index, segment in enumerate(segments):
        if segment["type"] == "line":
            start = tuple(segment["start"])
            end = tuple(segment["end"])
            assert math.dist(start, end) > 1e-9, f"zero-length line {index}"
        else:
            start = arc_point(segment, segment["start_angle_deg"])
            end = arc_point(segment, segment["end_angle_deg"])
            sweep = (segment["end_angle_deg"] - segment["start_angle_deg"]) % 360.0
            assert segment["radius"] > 0.0 and sweep > 1e-9, f"zero arc {index}"
        if first_start is None:
            first_start = start
        if previous_end is not None:
            assert math.dist(previous_end, start) < 1e-9, f"contour gap at {index}"
        previous_end = end
    assert first_start is not None and previous_end is not None
    assert math.dist(previous_end, first_start) < 1e-9, "outer contour is not closed"


def build_document(segments: list[dict]) -> ezdxf.document.Drawing:
    doc = ezdxf.new("R2013", setup=False)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.layers.add("BOARD_OUTLINE", color=7)
    doc.layers.add("NPTH_HOLES", color=1)
    msp = doc.modelspace()
    for segment in segments:
        if segment["type"] == "line":
            msp.add_line(segment["start"], segment["end"],
                         dxfattribs={"layer": "BOARD_OUTLINE"})
        else:
            msp.add_arc(
                center=segment["center"], radius=segment["radius"],
                start_angle=segment["start_angle_deg"],
                end_angle=segment["end_angle_deg"],
                dxfattribs={"layer": "BOARD_OUTLINE"},
            )
    msp.add_circle(HOLE_CENTER, HOLE_DIAMETER / 2.0,
                   dxfattribs={"layer": "NPTH_HOLES"})
    return doc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "assets")
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    segments = outer_segments()
    validate_source_geometry(segments)
    payload = {
        "schema": "morse-wave.board-outline.v1",
        "units": "mm",
        "coordinate_system": "origin lower-left; +X right; +Y up",
        "width": WIDTH,
        "height": HEIGHT,
        "corner_radius": RADIUS,
        "closed": True,
        "outer_contour": segments,
        "npth_holes": [{
            "type": "circle", "center": point(*HOLE_CENTER),
            "diameter": HOLE_DIAMETER, "radius": HOLE_DIAMETER / 2.0,
            "plated": False,
        }],
        "phase4_layer_map": {
            "BOARD_OUTLINE": "board outline native lines/arcs",
            "NPTH_HOLES": "non-plated through-hole circle",
        },
    }

    dxf_path = output_dir / "board_outline.dxf"
    json_path = output_dir / "board_outline.json"
    build_document(segments).saveas(dxf_path)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")

    print(f"[OK] DXF: {dxf_path}")
    print(f"[OK] JSON: {json_path}")
    print(f"[OK] contour: {WIDTH:.3f} x {HEIGHT:.3f} mm, R{RADIUS:.3f} mm, "
          f"8 ordered non-zero segments, closure error < 1e-9 mm")
    print(f"[OK] NPTH: diameter {HOLE_DIAMETER:.3f} mm at {HOLE_CENTER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
