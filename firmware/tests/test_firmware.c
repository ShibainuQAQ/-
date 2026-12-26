#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#include "board_config.h"
#include "buzzer_btl.h"
#include "main.h"
#include "py32_ll_hal.h"

#define ASSERT_TRUE(condition) do { \
    if (!(condition)) { \
        (void)printf("ASSERT failed %s:%d: %s\n", __FILE__, __LINE__, #condition); \
        return false; \
    } \
} while (0)

#define ASSERT_U32(expected, actual) do { \
    const uint32_t assert_expected = (uint32_t)(expected); \
    const uint32_t assert_actual = (uint32_t)(actual); \
    if (assert_expected != assert_actual) { \
        (void)printf("ASSERT failed %s:%d: expected %lu, got %lu\n", \
                     __FILE__, __LINE__, (unsigned long)assert_expected, \
                     (unsigned long)assert_actual); \
        return false; \
    } \
} while (0)

static bool test_timer_math(void)
{
    Py32BuzzerTiming timing;
    ASSERT_TRUE(py32_hal_calculate_buzzer_timing(4000u, 15u, &timing));
    ASSERT_U32(0u, timing.psc);
    ASSERT_U32(5999u, timing.arr);
    ASSERT_U32(900u, timing.ccr);
    ASSERT_U32(4000u, timing.timer_hz);
    ASSERT_TRUE(!py32_hal_calculate_buzzer_timing(0u, 15u, &timing));
    ASSERT_TRUE(!py32_hal_calculate_buzzer_timing(4000u, 0u, &timing));
    ASSERT_TRUE(!py32_hal_calculate_buzzer_timing(4000u, 100u, &timing));
    ASSERT_TRUE(!py32_hal_calculate_buzzer_timing(4000u, 15u, NULL));
    return true;
}

static bool test_short_press_rejected(void)
{
    py32_hal_init();
    py32_mock_set_key(true);
    py32_mock_schedule_key(500u, false);
    ASSERT_TRUE(!firmware_key_confirm_long_press());
    ASSERT_U32(500u, py32_hal_now_ms());
    ASSERT_TRUE(!py32_mock_led_on());
    return true;
}

static bool test_debounce_release_rejected(void)
{
    py32_hal_init();
    py32_mock_set_key(true);
    py32_mock_schedule_key(10u, false);
    ASSERT_TRUE(!firmware_key_confirm_long_press());
    ASSERT_U32(10u, py32_hal_now_ms());
    return true;
}

static bool test_999ms_press_rejected(void)
{
    py32_hal_init();
    py32_mock_set_key(true);
    py32_mock_schedule_key(999u, false);
    ASSERT_TRUE(!firmware_key_confirm_long_press());
    ASSERT_TRUE(py32_hal_now_ms() >= 999u);
    return true;
}

static bool test_1000ms_press_accepted(void)
{
    py32_hal_init();
    py32_mock_set_key(true);
    py32_mock_schedule_key(1001u, false);
    ASSERT_TRUE(firmware_key_confirm_long_press());
    ASSERT_U32(1000u, py32_hal_now_ms());
    return true;
}

static bool test_release_debounce(void)
{
    py32_hal_init();
    py32_mock_schedule_key(10u, true);
    ASSERT_TRUE(!firmware_key_released_debounced());
    ASSERT_U32(10u, py32_hal_now_ms());

    py32_hal_init();
    ASSERT_TRUE(firmware_key_released_debounced());
    ASSERT_U32(KEY_RELEASE_DEBOUNCE_MS, py32_hal_now_ms());
    return true;
}

static bool test_score_validation_and_duration(void)
{
    py32_hal_init();
    ASSERT_TRUE(buzzer_validate_score());
    ASSERT_U32(20000u, buzzer_melody_duration_ms());
#if defined(MORSE_WAVE_DISABLE_EASTER_EGG) && MORSE_WAVE_DISABLE_EASTER_EGG
    ASSERT_U32(0u, buzzer_easter_egg_duration_ms());
    ASSERT_U32(0u, buzzer_easter_egg_tone_duration_ms());
#else
    ASSERT_U32(1330u, buzzer_easter_egg_duration_ms());
#endif
    return true;
}

static bool test_playback_events_and_safe_idle(void)
{
    size_t index;
    uint32_t sounded_ms = 0u;
    uint32_t active_since_ms = 0u;
    uint32_t starts = 0u;
    bool active = false;
    uint32_t expected_total_ms;
    uint32_t expected_tone_ms;

    py32_hal_init();
    ASSERT_TRUE(buzzer_play_melody());
    expected_total_ms = buzzer_melody_duration_ms() + buzzer_easter_egg_duration_ms();
    expected_tone_ms = buzzer_melody_tone_duration_ms() + buzzer_easter_egg_tone_duration_ms();
    ASSERT_U32(expected_total_ms, py32_hal_now_ms());

    for (index = 0u; index < py32_mock_event_count(); ++index) {
        const Py32MockEvent *event = py32_mock_event_at(index);
        ASSERT_TRUE(event != NULL);
        if (event->type == PY32_MOCK_EVENT_PWM_START) {
            ASSERT_TRUE(!active);
            ASSERT_TRUE(event->frequency_hz > 0u);
            ASSERT_U32(BUZZER_PWM_DUTY_PCT, event->duty_pct);
            active = true;
            active_since_ms = event->time_ms;
            ++starts;
        } else if (event->type == PY32_MOCK_EVENT_PWM_STOP) {
            ASSERT_U32(0u, event->bz_a_high);
            ASSERT_U32(0u, event->bz_b_high);
            if (active) {
                sounded_ms += event->time_ms - active_since_ms;
                active = false;
            }
        }
    }
    ASSERT_TRUE(!active);
    ASSERT_TRUE(starts > 0u);
    ASSERT_U32(expected_tone_ms, sounded_ms);
    ASSERT_TRUE(!py32_mock_pwm_active());
    ASSERT_TRUE(!py32_mock_led_on());
    ASSERT_TRUE(!py32_mock_bz_a_high());
    ASSERT_TRUE(!py32_mock_bz_b_high());
    return true;
}

static bool test_stop_mock_and_wake_edges(void)
{
    py32_hal_init();
    py32_hal_key_arm_wake(PY32_KEY_WAKE_FALLING);
    py32_mock_schedule_key(100u, true);
    py32_hal_enter_lpr_stop();
    ASSERT_TRUE(py32_hal_key_is_pressed());
    ASSERT_TRUE(py32_hal_key_wake_pending());
    py32_hal_restore_after_stop();
    py32_hal_key_clear_pending();
    ASSERT_TRUE(!py32_hal_key_wake_pending());

    py32_hal_key_arm_wake(PY32_KEY_WAKE_RISING);
    py32_mock_schedule_key(200u, false);
    py32_hal_enter_lpr_stop();
    ASSERT_TRUE(!py32_hal_key_is_pressed());
    ASSERT_TRUE(py32_hal_key_wake_pending());
    ASSERT_U32(200u, py32_hal_now_ms());
    return true;
}

typedef bool (*TestFunction)(void);

static bool run_test(const char *name, TestFunction function)
{
    const bool passed = function();
    (void)printf("%s: %s\n", passed ? "PASS" : "FAIL", name);
    return passed;
}

int main(void)
{
    unsigned failures = 0u;
    failures += run_test("timer_math", test_timer_math) ? 0u : 1u;
    failures += run_test("short_press_rejected", test_short_press_rejected) ? 0u : 1u;
    failures += run_test("debounce_release_rejected", test_debounce_release_rejected) ? 0u : 1u;
    failures += run_test("999ms_press_rejected", test_999ms_press_rejected) ? 0u : 1u;
    failures += run_test("1000ms_press_accepted", test_1000ms_press_accepted) ? 0u : 1u;
    failures += run_test("release_debounce", test_release_debounce) ? 0u : 1u;
    failures += run_test("score_validation_and_duration", test_score_validation_and_duration) ? 0u : 1u;
    failures += run_test("playback_events_and_safe_idle", test_playback_events_and_safe_idle) ? 0u : 1u;
    failures += run_test("stop_mock_and_wake_edges", test_stop_mock_and_wake_edges) ? 0u : 1u;
    (void)printf("HOST_TEST_SUMMARY: %s (%u failure(s))\n", failures == 0u ? "PASS" : "FAIL", failures);
    return failures == 0u ? 0 : 1;
}
