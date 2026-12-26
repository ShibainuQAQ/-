#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn a WAV RMS envelope into three-layer, millimetre PCB front artwork.

No svgwrite dependency is used.  SVG is emitted with ElementTree; DXF and the
Phase-4 primitive JSON carry the same geometry and layer names.
"""

from __future__ import annotations

import argparse
import json
import math
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

import ezdxf
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LAYERS = ("TOP_COPPER_DARKWAVE", "TOP_SILK_MAINWAVE", "ENIG_ACCENTS")
BAR_COUNT = 48
CENTER_Y = 11.6
X_START = 11.2
X_END = 38.8
MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
    "3": "...--", "4": "....-", "5": ".....", "6": "-....",
    "7": "--...", "8": "---..", "9": "----.",
}


def clean(value: float) -> float:
    value = round(float(value), 6)
    return 0.0 if abs(value) < 0.0000005 else value


def xy(x: float, y: float) -> list[float]:
    return [clean(x), clean(y)]


def polyline(points: list[list[float]], width: float, closed: bool = False) -> dict:
    return {"type": "polyline", "points": points, "width": clean(width),
            "closed": bool(closed)}


def text_primitive(text: str, x: float, y: float, height: float) -> dict:
    return {"type": "text", "text": text, "position": xy(x, y),
            "height": clean(height), "stroke_width": 0.18,
            "font": "monospace", "anchor": "lower-left"}


def generate_demo_wav(path: Path, sample_rate: int = 24000) -> None:
    """Deterministic 2.5 s speech-like composite; no external audio needed."""
    duration = 2.5
    t = np.arange(round(sample_rate * duration), dtype=np.float64) / sample_rate
    envelope = np.zeros_like(t)
    syllables = [
        (0.08, 0.38, 0.85), (0.46, 0.76, 0.62), (0.91, 1.31, 1.00),
        (1.40, 1.63, 0.52), (1.77, 2.15, 0.90), (2.24, 2.42, 0.58),
    ]
    for start, end, amplitude in syllables:
        u = np.clip((t - start) / (end - start), 0.0, 1.0)
        gate = ((t >= start) & (t <= end)).astype(np.float64)
        envelope += amplitude * gate * np.sin(np.pi * u) ** 1.4
    f0 = 145.0 + 16.0 * np.sin(2.0 * np.pi * 0.8 * t)
    phase = 2.0 * np.pi * np.cumsum(f0) / sample_rate
    voiced = (np.sin(phase) + 0.42 * np.sin(2.0 * phase + 0.2)
              + 0.22 * np.sin(3.0 * phase + 0.5))
    formants = (0.20 * np.sin(2.0 * np.pi * 720.0 * t)
                + 0.12 * np.sin(2.0 * np.pi * 1220.0 * t)
                + 0.06 * np.sin(2.0 * np.pi * 2380.0 * t))
    rng = np.random.default_rng(20261226)
    noise = rng.normal(0.0, 1.0, len(t))
    noise = np.convolve(noise, np.ones(9) / 9.0, mode="same")
    signal = envelope * (0.50 * voiced + formants + 0.055 * noise)
    signal += 0.006 * np.sin(2.0 * np.pi * 180.0 * t) * envelope
    peak = float(np.max(np.abs(signal)))
    pcm = np.round(signal / max(peak, 1e-12) * 0.88 * 32767.0).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        sample_width = wav.getsampwidth()
        sample_rate = wav.getframerate()
        frames = wav.getnframes()
        raw = wav.readframes(frames)
    if sample_width == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sample_width == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sample_width == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported PCM width: {sample_width * 8} bit")
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    if len(data) < 128:
        raise ValueError("WAV is too short for a stable RMS envelope")
    return data, sample_rate


def extract_envelope(samples: np.ndarray, sample_rate: int) -> tuple[np.ndarray, dict]:
    frame = max(1, round(0.025 * sample_rate))
    hop = max(1, round(0.010 * sample_rate))
    squared = samples.astype(np.float64) ** 2
    valid = np.convolve(squared, np.ones(frame) / frame, mode="valid")
    rms = np.sqrt(np.maximum(valid[::hop], 0.0))
    times = (np.arange(len(rms)) * hop + frame / 2.0) / sample_rate
    smooth_length = nine_if_possible(len(rms))
    kernel = np.hanning(smooth_length)
    kernel /= kernel.sum()
    smoothed = np.convolve(np.pad(rms, smooth_length // 2, mode="edge"),
                           kernel, mode="valid")[:len(rms)]
    positions = np.linspace(times[0], times[-1], BAR_COUNT)
    envelope = np.interp(positions, times, smoothed)
    scale = float(np.percentile(envelope, 95))
    envelope = np.clip(envelope / max(scale, 1e-12), 0.0, 1.0) ** 0.72
    metadata = {
        "rms_window_ms": 25.0, "rms_hop_ms": 10.0,
        "rms_frames": int(len(rms)), "resampled_bars": BAR_COUNT,
        "normalization_percentile": 95.0, "envelope_exponent": 0.72,
        "sample_rate_hz": int(sample_rate),
        "duration_s": clean(len(samples) / sample_rate),
        "normalized_envelope": [clean(v) for v in envelope],
    }
    return envelope, metadata


def nine_if_possible(length: int) -> int:
    """Odd smoothing-kernel length, bounded to the available frame count."""
    value = min(9, length)
    return value if value % 2 == 1 else value - 1


def make_morse(text: str, x: float = 11.2, y: float = 4.45) -> list[dict]:
    primitives: list[dict] = []
    cursor = x
    for char_index, char in enumerate(text.upper()):
        if char == " ":
            cursor += 0.75
            continue
        if char not in MORSE:
            raise ValueError(f"Unsupported Morse character: {char!r}")
        code = MORSE[char]
        for symbol_index, symbol in enumerate(code):
            length = 0.28 if symbol == "." else 0.82
            if cursor + length > 39.2:
                raise ValueError("Morse text exceeds the safe artwork width; shorten it")
            primitives.append(polyline([xy(cursor, y), xy(cursor + length, y)], 0.20))
            cursor += length
            if symbol_index != len(code) - 1:
                cursor += 0.22
        if char_index != len(text) - 1:
            cursor += 0.58
    return primitives


def make_layers(envelope: np.ndarray, title: str, subtitle: str,
                morse_text: str) -> dict[str, list[dict]]:
    layers = {name: [] for name in LAYERS}
    xs = np.linspace(X_START, X_END, BAR_COUNT)
    heights = 0.55 + 6.45 * envelope
    for x, height in zip(xs, heights):
        layers["TOP_COPPER_DARKWAVE"].append(polyline(
            [xy(x, CENTER_Y - height / 2.0), xy(x, CENTER_Y + height / 2.0)], 0.25))
    upper = [xy(x, CENTER_Y + height / 2.0 + 0.38) for x, height in zip(xs, heights)]
    lower = [xy(x, CENTER_Y - height / 2.0 - 0.38) for x, height in zip(xs, heights)]
    layers["TOP_SILK_MAINWAVE"].append(polyline(upper, 0.18))
    layers["TOP_SILK_MAINWAVE"].append(polyline(lower, 0.18))
    if title:
        layers["TOP_SILK_MAINWAVE"].append(text_primitive(title, 11.2, 19.0, 1.20))
    if subtitle:
        layers["TOP_SILK_MAINWAVE"].append(text_primitive(subtitle, 11.2, 1.35, 1.00))
    if morse_text:
        layers["TOP_SILK_MAINWAVE"].extend(make_morse(morse_text))
    for x, y in ((10.0, 17.6), (39.5, 17.6), (10.0, 6.0), (39.5, 6.0)):
        radius = 0.24
        layers["ENIG_ACCENTS"].append(polyline(
            [xy(x, y + radius), xy(x + radius, y), xy(x, y - radius),
             xy(x - radius, y)], 0.20, closed=True))
    return layers


def add_reference_board(msp, board: dict) -> None:
    for segment in board["outer_contour"]:
        if segment["type"] == "line":
            msp.add_line(segment["start"], segment["end"],
                         dxfattribs={"layer": "BOARD_OUTLINE_REF"})
        else:
            msp.add_arc(segment["center"], segment["radius"],
                        segment["start_angle_deg"], segment["end_angle_deg"],
                        dxfattribs={"layer": "BOARD_OUTLINE_REF"})
    for hole in board["npth_holes"]:
        msp.add_circle(hole["center"], hole["radius"],
                       dxfattribs={"layer": "NPTH_HOLES_REF"})


def write_dxf(path: Path, layers: dict[str, list[dict]], board: dict) -> None:
    doc = ezdxf.new("R2013", setup=False)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    for name, color in (("TOP_COPPER_DARKWAVE", 3), ("TOP_SILK_MAINWAVE", 7),
                        ("ENIG_ACCENTS", 2), ("BOARD_OUTLINE_REF", 8),
                        ("NPTH_HOLES_REF", 1)):
        doc.layers.add(name, color=color)
    msp = doc.modelspace()
    add_reference_board(msp, board)
    for layer_name, primitives in layers.items():
        for primitive in primitives:
            if primitive["type"] == "polyline":
                msp.add_lwpolyline(
                    primitive["points"], close=primitive["closed"],
                    dxfattribs={"layer": layer_name,
                                "const_width": primitive["width"]},
                )
            elif primitive["type"] == "text":
                entity = msp.add_text(primitive["text"], dxfattribs={
                    "layer": layer_name, "height": primitive["height"],
                    "style": "Standard",
                })
                entity.set_placement(primitive["position"])
            else:
                raise ValueError(primitive["type"])
    doc.saveas(path)


def write_svg(path: Path, layers: dict[str, list[dict]], board: dict,
              title: str) -> None:
    namespace = "http://www.w3.org/2000/svg"
    ET.register_namespace("", namespace)
    root = ET.Element(f"{{{namespace}}}svg", {
        "width": "42mm", "height": "24mm", "viewBox": "0 0 42 24",
        "version": "1.1", "role": "img", "aria-label": title or "Morse Wave artwork",
    })
    metadata = ET.SubElement(root, f"{{{namespace}}}metadata")
    metadata.text = "Morse Wave Mini; units mm; origin lower-left in primitive JSON"
    reference = ET.SubElement(root, f"{{{namespace}}}g", {
        "id": "BOARD_REFERENCE", "fill": "none", "stroke": "#7f8c8d",
        "stroke-width": "0.08", "stroke-dasharray": "0.5 0.35",
    })
    ET.SubElement(reference, f"{{{namespace}}}rect", {
        "x": "0", "y": "0", "width": "42", "height": "24", "rx": "3", "ry": "3",
    })
    for hole in board["npth_holes"]:
        ET.SubElement(reference, f"{{{namespace}}}circle", {
            "cx": str(hole["center"][0]), "cy": str(24.0 - hole["center"][1]),
            "r": str(hole["radius"]),
        })
    style = {
        "TOP_COPPER_DARKWAVE": ("#285f46", "none"),
        "TOP_SILK_MAINWAVE": ("#ffffff", "none"),
        "ENIG_ACCENTS": ("#c9a227", "#c9a227"),
    }
    for layer_name, primitives in layers.items():
        stroke, fill = style[layer_name]
        group = ET.SubElement(root, f"{{{namespace}}}g", {
            "id": layer_name, "fill": fill, "stroke": stroke,
            "stroke-linecap": "round", "stroke-linejoin": "round",
            "data-default-visible": "false" if layer_name == "ENIG_ACCENTS" else "true",
        })
        for primitive in primitives:
            if primitive["type"] == "polyline":
                points = " ".join(f"{p[0]},{24.0 - p[1]}" for p in primitive["points"])
                tag = "polygon" if primitive["closed"] else "polyline"
                ET.SubElement(group, f"{{{namespace}}}{tag}", {
                    "points": points, "stroke-width": str(primitive["width"]),
                    "fill": fill if primitive["closed"] else "none",
                })
            else:
                node = ET.SubElement(group, f"{{{namespace}}}text", {
                    "x": str(primitive["position"][0]),
                    "y": str(24.0 - primitive["position"][1]),
                    "font-size": str(primitive["height"]),
                    "font-family": "Consolas, 'Liberation Mono', monospace",
                    "fill": "#ffffff", "stroke": "none",
                })
                node.text = primitive["text"]
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wav", type=Path, default=None)
    parser.add_argument("--title", default="MORSE WAVE")
    parser.add_argument("--subtitle", default="72 BPM / MINI")
    parser.add_argument("--morse-text", default="MW")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "assets")
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    demo_path = ROOT / "assets" / "demo_voice.wav"
    if args.wav is None or not args.wav.expanduser().is_file():
        if args.wav is not None:
            print(f"[WARN] WAV not found, generating deterministic demo: {args.wav}")
        generate_demo_wav(demo_path)
        wav_path = demo_path
    else:
        wav_path = args.wav.expanduser().resolve()
    board_path = ROOT / "assets" / "board_outline.json"
    if not board_path.is_file():
        raise FileNotFoundError("Run generate_board_outline.py first: " + str(board_path))
    board = json.loads(board_path.read_text(encoding="utf-8"))
    samples, sample_rate = read_wav(wav_path)
    envelope, audio_metadata = extract_envelope(samples, sample_rate)
    audio_metadata["source_wav"] = wav_path.name
    layers = make_layers(envelope, args.title, args.subtitle, args.morse_text)
    payload = {
        "schema": "morse-wave.front-artwork.v1",
        "units": "mm",
        "coordinate_system": "origin lower-left; +X right; +Y up",
        "board_size": [42.0, 24.0],
        "layers": layers,
        "default_visible_layers": ["TOP_COPPER_DARKWAVE", "TOP_SILK_MAINWAVE"],
        "enig_accents_default_visible": False,
        "audio": audio_metadata,
        "text_options": {"title": args.title, "subtitle": args.subtitle,
                         "morse_text": args.morse_text},
    }
    json_path = output_dir / "front_artwork_primitives.json"
    dxf_path = output_dir / "front_artwork.dxf"
    svg_path = output_dir / "front_artwork.svg"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    write_dxf(dxf_path, layers, board)
    write_svg(svg_path, layers, board, args.title)
    print(f"[OK] WAV: {wav_path} ({audio_metadata['duration_s']:.3f} s, {sample_rate} Hz)")
    print(f"[OK] RMS envelope: {audio_metadata['rms_frames']} frames -> {BAR_COUNT} bars")
    for name, primitives in layers.items():
        print(f"[OK] {name}: {len(primitives)} primitives")
    for path in (svg_path, dxf_path, json_path):
        print(f"[OK] wrote: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
