#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a C99 Flash-resident melody and a deterministic music-box WAV.

The score is data, not hand-edited C.  Edit the exported melody_score.json and
rerun with --score to replace the tune without touching firmware logic.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BPM = 72
DEFAULT_GATE_RATIO = 0.71
SAMPLE_RATE = 24000
NOTE_OFFSETS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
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
# Original six-phrase score: 6 * 4 beats = 24 beats = 20.000 s at 72 BPM.
DEFAULT_PHRASES = [
    [("E6", 0.5), ("G6", 0.5), ("A6", 1.0), ("G6", 0.5), ("E6", 0.5), ("D6", 1.0)],
    [("C6", 0.5), ("E6", 0.5), ("G6", 1.0), ("E6", 0.5), ("D6", 0.5), ("B5", 1.0)],
    [("A5", 0.5), ("C6", 0.5), ("E6", 1.0), ("D6", 0.5), ("C6", 0.5), ("B5", 1.0)],
    [("G5", 0.5), ("B5", 0.5), ("D6", 1.0), ("E6", 0.5), ("D6", 0.5), ("C6", 1.0)],
    [("E6", 0.5), ("G6", 0.5), ("A6", 1.0), ("G6", 0.5), ("E6", 0.5), ("D6", 1.0)],
    [("C6", 0.5), ("D6", 0.5), ("E6", 1.0), ("D6", 0.5), ("B5", 0.5), ("C6", 1.0)],
]


def note_frequency(name: str) -> int:
    if name.upper() == "REST":
        return 0
    match = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d+)", name)
    if not match:
        raise ValueError(f"Invalid note name: {name}")
    letter, accidental, octave_text = match.groups()
    semitone = NOTE_OFFSETS[letter.upper()]
    if accidental == "#":
        semitone += 1
    elif accidental == "b":
        semitone -= 1
    midi = 12 * (int(octave_text) + 1) + semitone
    return int(round(440.0 * 2.0 ** ((midi - 69) / 12.0)))


def load_score(path: Path | None) -> tuple[list[list[tuple[str, float]]], int, float, str]:
    if path is None:
        return DEFAULT_PHRASES, DEFAULT_BPM, DEFAULT_GATE_RATIO, "Morse Wave Mini — original"
    payload = json.loads(path.read_text(encoding="utf-8"))
    phrases = [[(str(note), float(beats)) for note, beats in phrase]
               for phrase in payload["phrases"]]
    return (phrases, int(payload.get("bpm", DEFAULT_BPM)),
            float(payload.get("gate_ratio", DEFAULT_GATE_RATIO)),
            str(payload.get("title", path.stem)))


def build_events(phrases: list[list[tuple[str, float]]], bpm: int,
                 gate_ratio: float) -> tuple[list[dict], int]:
    if not 68 <= bpm <= 80:
        raise ValueError("BPM must remain within the frozen 68–80 range")
    if not 0.68 <= gate_ratio <= 0.75:
        raise ValueError("gate_ratio must remain within 0.68–0.75")
    events: list[dict] = []
    cumulative_beats = 0.0
    previous_ms = 0
    for phrase_index, phrase in enumerate(phrases, start=1):
        for note, beats in phrase:
            if beats <= 0.0:
                raise ValueError("Every note/rest duration must be positive")
            cumulative_beats += beats
            end_ms = round(cumulative_beats * 60000.0 / bpm)
            duration_ms = end_ms - previous_ms
            previous_ms = end_ms
            events.append({
                "note": note, "frequency_hz": note_frequency(note),
                "duration_ms": duration_ms,
                "gate_ms": round(duration_ms * gate_ratio),
                "beats": beats, "phrase": phrase_index,
            })
    return events, previous_ms


def morse_pulses(text: str, unit_ms: int = 70) -> list[tuple[int, int]]:
    pulses: list[tuple[int, int]] = []
    chars = list(text.upper())
    for char_index, char in enumerate(chars):
        if char == " ":
            pulses.append((0, unit_ms * 7))
            continue
        if char not in MORSE:
            raise ValueError(f"Unsupported Morse character: {char!r}")
        code = MORSE[char]
        for index, symbol in enumerate(code):
            pulses.append((1, unit_ms * (3 if symbol == "-" else 1)))
            if index != len(code) - 1:
                pulses.append((0, unit_ms))
        if char_index != len(chars) - 1:
            pulses.append((0, unit_ms * 3))
    # Merge adjacent silent intervals while retaining audible pulses exactly.
    merged: list[tuple[int, int]] = []
    for enabled, duration in pulses:
        if merged and merged[-1][0] == enabled == 0:
            merged[-1] = (0, merged[-1][1] + duration)
        else:
            merged.append((enabled, duration))
    return merged


def render_header(events: list[dict], total_ms: int, bpm: int, gate_ratio: float,
                  title: str, score_path: Path, egg_text: str,
                  pulses: list[tuple[int, int]]) -> str:
    lines = [
        "/* Auto-generated by scripts/generate_melody.py.  DO NOT hand-edit note data.",
        f" * Score: {title}",
        " * One-command tune replacement:",
        " *   1. Edit assets/melody_score.json (note names and beat durations).",
        " *   2. Run: python scripts/generate_melody.py --score assets/melody_score.json",
        " * The regenerated const arrays remain in Flash/rodata, not the 3 KB SRAM.",
        " */",
        "#ifndef MORSE_WAVE_MELODY_H",
        "#define MORSE_WAVE_MELODY_H",
        "",
        "#include <stdint.h>",
        "",
        f"#define MELODY_BPM {bpm}u",
        f"#define MELODY_GATE_RATIO_PERCENT {round(gate_ratio * 100)}u",
        f"#define MELODY_TOTAL_DURATION_MS {total_ms}u",
        f"#define MELODY_NOTE_COUNT {len(events)}u",
        "#define BUZZER_PWM_DUTY_PCT 15u",
        "#define ENABLE_MORSE_EASTER_EGG 1u",
        "#define MORSE_UNIT_MS 70u",
        "#define MORSE_TONE_HZ 4000u",
        f"#define MORSE_EASTER_EGG_TEXT \"{egg_text}\"",
        f"#define MORSE_PULSE_COUNT {len(pulses)}u",
        "",
        "typedef struct {",
        "    uint16_t frequency_hz; /* 0 means REST; otherwise BTL toggle frequency. */",
        "    uint16_t duration_ms;  /* Complete note slot, including breathing silence. */",
        "    uint16_t gate_ms;      /* Sound only for this initial part of the slot. */",
        "} MelodyNote;",
        "",
        "typedef struct {",
        "    uint16_t duration_ms;",
        "    uint8_t tone_on;     /* 1 = MORSE_TONE_HZ, 0 = silence. */",
        "} MorsePulse;",
        "",
        "/* Include this header from exactly one C translation unit. */",
        "static const MelodyNote g_melody_notes[MELODY_NOTE_COUNT] = {",
    ]
    for event in events:
        lines.append(
            f"    {{{event['frequency_hz']:4d}u, {event['duration_ms']:4d}u, "
            f"{event['gate_ms']:4d}u}}, /* P{event['phrase']} {event['note']}, "
            f"{event['beats']:g} beat */"
        )
    lines.extend([
        "};",
        "",
        "#if ENABLE_MORSE_EASTER_EGG",
        "static const MorsePulse g_morse_easter_egg[MORSE_PULSE_COUNT] = {",
    ])
    for enabled, duration in pulses:
        lines.append(f"    {{{duration:3d}u, {enabled}u}},")
    lines.extend([
        "};",
        "#endif /* ENABLE_MORSE_EASTER_EGG */",
        "",
        "/* Playback contract:",
        " * - Use the hardware timer/PWM at BUZZER_PWM_DUTY_PCT during gate_ms.",
        " * - Keep both BTL pins at the SAME level during silence and before Stop.",
        " * - Set ENABLE_MORSE_EASTER_EGG to 0 at build time to omit the egg array.",
        " * - Confirm the linker map places both static const arrays in Flash/rodata.",
        " */",
        "",
        "#endif /* MORSE_WAVE_MELODY_H */",
        "",
    ])
    return "\n".join(lines)


def synthesize(events: list[dict], total_ms: int, path: Path) -> tuple[float, float]:
    total_samples = round(total_ms * SAMPLE_RATE / 1000.0)
    mix = np.zeros(total_samples, dtype=np.float64)
    cursor_ms = 0
    for event in events:
        start = round(cursor_ms * SAMPLE_RATE / 1000.0)
        gate_samples = round(event["gate_ms"] * SAMPLE_RATE / 1000.0)
        cursor_ms += event["duration_ms"]
        if event["frequency_hz"] == 0 or gate_samples <= 0:
            continue
        t = np.arange(gate_samples, dtype=np.float64) / SAMPLE_RATE
        gate_s = event["gate_ms"] / 1000.0
        phase = 2.0 * np.pi * event["frequency_hz"] * t
        triangle = 2.0 / np.pi * np.arcsin(np.sin(phase))
        low_duty = np.where(np.mod(phase / (2.0 * np.pi), 1.0) < 0.15, 1.0, -1.0)
        # Sine-dominant triangle, restrained harmonics, and a hint of 15% pulse.
        tone = 0.78 * np.sin(phase) + 0.16 * triangle + 0.04 * low_duty
        tone += 0.055 * np.sin(2.0 * phase) * np.exp(-5.0 * t / gate_s)
        attack = 1.0 - np.exp(-t / 0.009)
        decay = np.exp(-2.4 * t / gate_s)
        release = np.clip((gate_s - t) / 0.055, 0.0, 1.0)
        release = release * release * (3.0 - 2.0 * release)
        envelope = attack * decay * release
        end = min(start + gate_samples, total_samples)
        mix[start:end] += tone[:end - start] * envelope[:end - start]
    peak = float(np.max(np.abs(mix)))
    if peak > 0.0:
        mix *= 0.82 / peak
    pcm = np.round(np.clip(mix, -1.0, 1.0) * 32767.0).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm.tobytes())
    rms = float(np.sqrt(np.mean(mix * mix)))
    return peak, rms


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, default=None,
                        help="JSON with title, bpm, gate_ratio and phrases")
    parser.add_argument("--bpm", type=int, default=None)
    parser.add_argument("--gate-ratio", type=float, default=None)
    parser.add_argument("--egg-text", default="MW")
    parser.add_argument("--output-header", type=Path, default=ROOT / "firmware" / "melody.h")
    parser.add_argument("--output-wav", type=Path,
                        default=ROOT / "output" / "previews" / "melody_preview.wav")
    args = parser.parse_args()
    phrases, score_bpm, score_gate, title = load_score(args.score)
    bpm = args.bpm if args.bpm is not None else score_bpm
    gate_ratio = args.gate_ratio if args.gate_ratio is not None else score_gate
    events, total_ms = build_events(phrases, bpm, gate_ratio)
    if args.score is None and not 16 <= total_ms / 1000.0 <= 20:
        raise ValueError("Default melody must remain within 16–20 seconds")
    pulses = morse_pulses(args.egg_text)

    score_export = ROOT / "assets" / "melody_score.json"
    if args.score is None and not score_export.exists():
        score_export.parent.mkdir(parents=True, exist_ok=True)
        score_export.write_text(json.dumps({
            "title": title, "bpm": DEFAULT_BPM, "gate_ratio": DEFAULT_GATE_RATIO,
            "phrases": DEFAULT_PHRASES,
            "instructions": "Edit notes/beats, then run generate_melody.py --score assets/melody_score.json",
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    score_name = str(args.score) if args.score is not None else "assets/melody_score.json"
    header = render_header(events, total_ms, bpm, gate_ratio, title,
                           Path(score_name), args.egg_text, pulses)
    args.output_header.parent.mkdir(parents=True, exist_ok=True)
    args.output_header.write_text(header, encoding="utf-8", newline="\n")
    peak, rms = synthesize(events, total_ms, args.output_wav)
    print(f"[OK] score: {title}; {len(phrases)} phrases / {len(events)} notes")
    print(f"[OK] tempo: {bpm} BPM; gate ratio: {gate_ratio:.2f}; total: {total_ms / 1000.0:.3f} s")
    print(f"[OK] Morse egg: {args.egg_text!r}; {len(pulses)} pulses / "
          f"{sum(duration for _, duration in pulses) / 1000.0:.3f} s")
    print(f"[OK] C99 header: {args.output_header}")
    print(f"[OK] WAV preview: {args.output_wav}; {SAMPLE_RATE} Hz mono PCM16")
    print(f"[OK] synthesis: pre-normalization peak {peak:.6f}; final RMS {rms:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
