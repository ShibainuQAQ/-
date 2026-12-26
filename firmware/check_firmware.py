#!/usr/bin/env python3
"""Phase 5 static firmware checks and optional host-C test runner.

This script reads hardware/schematic_netlist_spec.json but never writes hardware/.
A static pass is not a target-HAL/RM, C compiler, flashing, or hardware-pass claim.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

FW = Path(__file__).resolve().parent
ROOT = FW.parent
REPORT_PATH = FW / "static_check_report.json"


def macro(text: str, name: str) -> str | None:
    match = re.search(rf"^\s*#define\s+{re.escape(name)}\s+([^\s/]+)", text, re.MULTILINE)
    return match.group(1) if match else None


def number(value: str | None) -> int | None:
    if value is None:
        return None
    cleaned = value.rstrip("uUlL")
    try:
        return int(cleaned, 0)
    except ValueError:
        return None


def parse_melody(text: str) -> dict[str, Any]:
    note_block = text.split("g_melody_notes", 1)[1].split("};", 1)[0]
    notes = [tuple(map(int, item)) for item in re.findall(
        r"\{\s*(\d+)u\s*,\s*(\d+)u\s*,\s*(\d+)u\s*\}", note_block
    )]
    morse_block = text.split("g_morse_easter_egg", 1)[1].split("};", 1)[0]
    pulses = [tuple(map(int, item)) for item in re.findall(
        r"\{\s*(\d+)u\s*,\s*([01])u\s*\}", morse_block
    )]
    return {
        "notes": notes,
        "pulses": pulses,
        "declaredNotes": number(macro(text, "MELODY_NOTE_COUNT")),
        "declaredPulses": number(macro(text, "MORSE_PULSE_COUNT")),
        "declaredTotalMs": number(macro(text, "MELODY_TOTAL_DURATION_MS")),
        "dutyPct": number(macro(text, "BUZZER_PWM_DUTY_PCT")),
        "eggEnabled": number(macro(text, "ENABLE_MORSE_EASTER_EGG")),
    }


def timer_math(frequency_hz: int, duty_pct: int) -> dict[str, Any]:
    if frequency_hz <= 0 or duty_pct <= 0 or duty_pct >= 100:
        raise ValueError("invalid frequency/duty")
    for psc in range(65536):
        divider = psc + 1
        denominator = frequency_hz * divider
        cycles = (24_000_000 + denominator // 2) // denominator
        if cycles < 2:
            raise ValueError("insufficient timer resolution")
        if cycles > 65536:
            continue
        compare = (cycles * duty_pct + 50) // 100
        if compare <= 0 or compare >= cycles:
            raise ValueError("compare outside period")
        return {
            "psc": psc,
            "arr": cycles - 1,
            "ccr": compare,
            "actualHz": 24_000_000 // (cycles * divider),
            "exactHz": 24_000_000 / (cycles * divider),
        }
    raise ValueError("no timer divider")


def run_host_tests(compiler: str) -> dict[str, Any]:
    build = FW / "build" / "host"
    build.mkdir(parents=True, exist_ok=True)
    sources = ["main.c", "buzzer_btl.c", "py32_ll_hal.c", "tests/test_firmware.c"]
    common = [
        compiler, "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wpedantic",
        "-Wconversion", "-Wshadow", "-Wstrict-prototypes", "-Os",
        "-ffunction-sections", "-fdata-sections", "-I.", "-DPY32_HOST_TEST=1",
        "-DPY32_NO_MAIN=1",
    ]
    exe_ext = ".exe" if sys.platform == "win32" else ""
    variants = [
        ("with_egg", [], f"build/host/test_firmware{exe_ext}"),
        ("no_egg", ["-DMORSE_WAVE_DISABLE_EASTER_EGG=1"], f"build/host/test_firmware_no_egg{exe_ext}"),
    ]
    results = []
    for name, extra, rel_output in variants:
        command = common + extra + sources + ["-o", rel_output]
        compiled = subprocess.run(command, cwd=FW, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, check=False)
        item: dict[str, Any] = {
            "variant": name,
            "compileReturnCode": compiled.returncode,
            "compileStdout": compiled.stdout,
            "compileStderr": compiled.stderr,
        }
        if compiled.returncode == 0:
            executed = subprocess.run([str(FW / rel_output)], cwd=FW, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, check=False)
            item.update({
                "testReturnCode": executed.returncode,
                "testStdout": executed.stdout,
                "testStderr": executed.stderr,
                "pass": executed.returncode == 0,
            })
        else:
            item["pass"] = False
        results.append(item)
    return {"executed": True, "compiler": compiler, "pass": all(item["pass"] for item in results), "variants": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-cc", help="optional host GCC/Clang executable; run both C behavior variants")
    parser.add_argument("--require-compiler", action="store_true", help="fail if no host C compiler is available")
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    args = parser.parse_args()

    board = (FW / "board_config.h").read_text(encoding="utf-8")
    main_c = (FW / "main.c").read_text(encoding="utf-8")
    buzzer_c = (FW / "buzzer_btl.c").read_text(encoding="utf-8")
    hal_c = (FW / "py32_ll_hal.c").read_text(encoding="utf-8")
    hal_h = (FW / "py32_ll_hal.h").read_text(encoding="utf-8")
    melody_text = (FW / "melody.h").read_text(encoding="utf-8")
    makefile = (FW / "Makefile").read_text(encoding="utf-8")
    tests_c = (FW / "tests" / "test_firmware.c").read_text(encoding="utf-8")
    spec = json.loads((ROOT / "hardware" / "schematic_netlist_spec.json").read_text(encoding="utf-8"))
    datasheet = (ROOT / ".phase1_work" / "datasheet_text" / "C5292059.txt").read_text(encoding="utf-8")
    melody = parse_melody(melody_text)

    checks: dict[str, dict[str, Any]] = {}
    errors: list[str] = []

    def check(name: str, condition: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(condition), "detail": detail}
        if not condition:
            errors.append(f"{name}: {detail}")

    pin_expectations = {
        "BZ_A": ("U1", "11", "PA0", "BZ_A_GPIO_PIN", "BZ_A_PACKAGE_PIN"),
        "BZ_B_MCU": ("U1", "12", "PA1", "BZ_B_MCU_GPIO_PIN", "BZ_B_MCU_PACKAGE_PIN"),
        "KEY": ("U1", "13", "PA2", "KEY_GPIO_PIN", "KEY_PACKAGE_PIN"),
        "LED_CTRL": ("U1", "14", "PA3", "LED_GPIO_PIN", "LED_PACKAGE_PIN"),
    }
    pin_details = {}
    for net, (designator, pin_number, pin_name, gpio_macro, package_macro) in pin_expectations.items():
        expected_gpio = int(pin_name[2:])
        actual = {
            "netlistPinName": spec["components"][designator]["pins"][pin_number]["name"],
            "netlistFunction": spec["components"][designator]["pins"][pin_number]["function"],
            "boardGpioPin": number(macro(board, gpio_macro)),
            "boardPackagePin": number(macro(board, package_macro)),
        }
        pin_details[net] = actual
        check(
            f"pin_{net}_matches_frozen_truth",
            actual["netlistPinName"] == pin_name
            and actual["netlistFunction"] == net
            and actual["boardGpioPin"] == expected_gpio
            and actual["boardPackagePin"] == int(pin_number),
            actual,
        )

    check("mcu_identity", macro(board, "BOARD_MCU_MPN") == '"PY32F002AF15P6TU"'
          and macro(board, "BOARD_MCU_LCSC") == '"C5292059"'
          and spec["components"]["U1"]["LCSC"] == "C5292059", "PY32F002AF15P6TU/C5292059")
    check("memory_sizes", number(macro(board, "BOARD_FLASH_BYTES")) is None
          and "20UL * 1024UL" in board and "3UL * 1024UL" in board
          and number(macro(board, "BOARD_CPU_HZ")) == 24_000_000,
          "20 KB Flash / 3 KB SRAM expressions / 24 MHz")
    check("verified_af12", macro(board, "BZ_A_GPIO_AF") == "12u"
          and macro(board, "BZ_B_GPIO_AF") == "12u"
          and "AF12" in datasheet and "TIM1_CH3" in datasheet and "TIM1_CH4" in datasheet,
          "PA0 TIM1_CH3=AF12; PA1 TIM1_CH4=AF12; datasheet pages 17/20")
    check("swd_nrst_macros", number(macro(board, "SWDIO_PACKAGE_PIN")) == 2
          and number(macro(board, "SWCLK_PACKAGE_PIN")) == 3
          and number(macro(board, "NRST_PACKAGE_PIN")) == 10
          and number(macro(board, "SWD_NRST_REMAPPING_FORBIDDEN")) == 1
          and "SWD_PROTECTED_GPIOA_MASK" in board and "NRST_PROTECTED_GPIOF_MASK" in board,
          "SWD Pin2/3 and NRST Pin10 protected")

    notes = melody["notes"]
    pulses = melody["pulses"]
    total_ms = sum(note[1] for note in notes)
    morse_ms = sum(pulse[0] for pulse in pulses)
    check("melody_note_count_and_total", len(notes) == 36 == melody["declaredNotes"]
          and total_ms == 20000 == melody["declaredTotalMs"],
          {"notes": len(notes), "totalMs": total_ms})
    check("melody_every_gate_valid", all(note[2] > 0 and note[2] <= note[1] for note in notes),
          "all 36 gates are nonzero and no greater than their slots")
    check("morse_count_and_duration", len(pulses) == 9 == melody["declaredPulses"] and morse_ms == 1330,
          {"pulses": len(pulses), "durationMs": morse_ms})
    check("soft_pwm_and_egg_default", melody["dutyPct"] == 15 and melody["eggEnabled"] == 1,
          {"dutyPct": melody["dutyPct"], "eggEnabled": melody["eggEnabled"]})

    timing_details = []
    timing_ok = True
    for frequency in sorted({note[0] for note in notes if note[0] != 0} | {4000}):
        try:
            timing = timer_math(frequency, 15)
            timing["frequencyHz"] = frequency
            timing["errorPpm"] = round((timing["exactHz"] - frequency) * 1_000_000 / frequency, 3)
            timing_details.append(timing)
            if abs(timing["errorPpm"]) > 1000:
                timing_ok = False
        except ValueError:
            timing_ok = False
    check("timer_math_all_score_frequencies", timing_ok, timing_details)
    check("timer_4khz_exact", any(item["frequencyHz"] == 4000 and item["psc"] == 0
          and item["arr"] == 5999 and item["ccr"] == 900 and item["actualHz"] == 4000
          for item in timing_details), "PSC=0 ARR=5999 CCR=900 at 24 MHz/15%")

    for name, text, tokens in [
        ("main_behavior_contracts", main_c, [
            "BOOT_RECOVERY_WINDOW_MS", "KEY_DEBOUNCE_MS", "KEY_LONG_PRESS_MS",
            "release_lockout", "PY32_KEY_WAKE_RISING", "PY32_KEY_WAKE_FALLING",
            "py32_hal_enter_lpr_stop", "buzzer_force_silence",
        ]),
        ("buzzer_silence_and_score_contracts", buzzer_c, [
            '#include "melody.h"', "note->duration_ms - note->gate_ms",
            "py32_hal_delay_ms((uint32_t)gate_ms)", "g_morse_easter_egg",
            "#if ENABLE_MORSE_EASTER_EGG", "buzzer_validate_score", "buzzer_force_silence",
        ]),
        ("rm_fail_closed_contracts", hal_c, [
            '#error "TODO_VERIFY_RM', '#include "py32_rm_overrides.h"',
            "PY32_RM_GPIO_SAFE_INIT", "PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW",
            "PY32_RM_ENTER_LPR_STOP", "PY32_RM_RESTORE_AFTER_STOP",
        ]),
        ("makefile_test_variants", makefile, [
            "host-check", "host-test", "arm-syntax", "keil-syntax", "target-syntax",
            "MORSE_WAVE_DISABLE_EASTER_EGG=1", "PY32_RM_VERIFIED=1",
        ]),
        ("host_behavior_test_coverage", tests_c, [
            "999ms_press_rejected", "1000ms_press_accepted", "release_debounce",
            "playback_events_and_safe_idle", "expected_tone_ms", "stop_mock_and_wake_edges",
        ]),
    ]:
        missing = [token for token in tokens if token not in text]
        check(name, not missing, {"missingTokens": missing})

    all_c = "\n".join([main_c, buzzer_c, hal_c])
    dynamic_calls = re.findall(r"\b(?:malloc|calloc|realloc|free)\s*\(", all_c)
    check("zero_dynamic_allocation", not dynamic_calls, dynamic_calls)
    check("single_melody_translation_unit", buzzer_c.count('#include "melody.h"') == 1
          and '#include "melody.h"' not in main_c and '#include "melody.h"' not in hal_c,
          "buzzer_btl.c only")
    forbidden_debug_calls = re.findall(
        r"\b(?:SWDIO|SWCLK|NRST)_(?:WRITE|SET|CLEAR|DISABLE|REMAP)\s*\(",
        main_c + hal_c, flags=re.IGNORECASE)
    check("no_explicit_swd_nrst_mutation_calls", not forbidden_debug_calls,
          {"forbiddenCalls": forbidden_debug_calls, "note": "Target GPIO adapter must still be RM-reviewed."})

    compiler = args.host_cc or shutil.which("gcc") or shutil.which("clang") or shutil.which("cc")
    if compiler:
        try:
            host_result = run_host_tests(compiler)
        except (OSError, subprocess.SubprocessError) as exc:
            host_result = {"executed": False, "compiler": compiler, "pass": False, "error": str(exc)}
    else:
        host_result = {
            "executed": False,
            "pass": None,
            "reason": "No gcc/clang/cc found in PATH; host C tests are provided but were not compiled or run.",
        }
    if args.require_compiler and not host_result.get("executed"):
        errors.append(f"host compiler required: {host_result}")
    elif host_result.get("executed") and not host_result.get("pass"):
        errors.append("host C build/behavior tests failed")

    report = {
        "schema": "morse-wave.firmware-static-report.v1",
        "status": "static_and_optional_host_only/not_target_hardware",
        "pass": not errors,
        "errors": errors,
        "checks": checks,
        "hostCBuildAndBehavior": host_result,
        "targetStatus": {
            "rmVerified": False,
            "targetImageProduced": False,
            "realStopCurrentMeasured": False,
            "edaWindowTouched": False,
            "hardwareDirectoryWritten": False,
            "note": "Real-target HAL remains intentionally blocked pending py32_rm_overrides.h, official startup/linker/flash support and board tests.",
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"Phase 5 静态检查：{'通过' if not errors else '失败'}；检查项 {len(checks)}，错误 {len(errors)}。")
    print(f"旋律：{len(notes)} 音符/{total_ms} ms；彩蛋 {len(pulses)} 段/{morse_ms} ms；PWM 15%。")
    if host_result.get("executed"):
        print(f"主机 C 测试：{'通过' if host_result.get('pass') else '失败'}（{compiler}，两种彩蛋变体）。")
    else:
        print("主机 C 测试：未编译/未运行（PATH 无可用 C 编译器）；不得视为目标固件通过。")
    print(f"报告：{args.report}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
