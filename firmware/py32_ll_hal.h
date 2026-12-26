#ifndef MORSE_WAVE_PY32_LL_HAL_H
#define MORSE_WAVE_PY32_LL_HAL_H

/*
 * Narrow board HAL. Application logic is host-testable C99.
 *
 * Real-target builds are intentionally fail-closed until a reviewed
 * py32_rm_overrides.h is supplied with PY32_RM_VERIFIED=1. The override must
 * implement every PY32_RM_* contract used in py32_ll_hal.c from the actual
 * PY32F002A Reference Manual/vendor pack. No register offset is guessed here.
 */

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "board_config.h"

typedef enum {
    PY32_KEY_WAKE_FALLING = 0,
    PY32_KEY_WAKE_RISING = 1
} Py32KeyWakeEdge;

typedef struct {
    uint16_t psc;       /* Timer prescaler register value (divider = psc+1). */
    uint16_t arr;       /* Auto-reload register value (period = arr+1). */
    uint16_t ccr;       /* CH3 pulse compare; CH4 is configured complementary. */
    uint32_t timer_hz;  /* BOARD_CPU_HZ / ((psc+1)*(arr+1)), integer Hz. */
} Py32BuzzerTiming;

void py32_hal_init(void);
void py32_hal_led_set(bool on);
bool py32_hal_key_is_pressed(void);
void py32_hal_key_arm_wake(Py32KeyWakeEdge edge);
void py32_hal_key_clear_pending(void);
bool py32_hal_key_wake_pending(void);
void py32_hal_delay_ms(uint32_t delay_ms);
uint32_t py32_hal_now_ms(void);

bool py32_hal_calculate_buzzer_timing(uint32_t frequency_hz,
                                      uint8_t duty_pct,
                                      Py32BuzzerTiming *out);
bool py32_hal_buzzer_start(uint32_t frequency_hz, uint8_t duty_pct);
/* Contract: disable TIM1 outputs first, then switch PA0 and PA1 to GPIO LOW.
 * This function must never return with one side high or with PWM still active.
 */
void py32_hal_buzzer_stop(void);

/* Contract: LPR VDD=1.0 V Stop, no periodic wake, SWD/NRST left untouched. */
void py32_hal_enter_lpr_stop(void);
/* Contract: restore HSI 24 MHz and the millisecond timebase after Stop. */
void py32_hal_restore_after_stop(void);

#if defined(PY32_HOST_TEST) && PY32_HOST_TEST
/* Host-only deterministic mock instrumentation; excluded from target image. */
typedef enum {
    PY32_MOCK_EVENT_PWM_START = 1,
    PY32_MOCK_EVENT_PWM_STOP = 2,
    PY32_MOCK_EVENT_LED = 3,
    PY32_MOCK_EVENT_WAKE_ARM = 4,
    PY32_MOCK_EVENT_STOP_ENTER = 5,
    PY32_MOCK_EVENT_CLOCK_RESTORE = 6
} Py32MockEventType;

typedef struct {
    Py32MockEventType type;
    uint32_t time_ms;
    uint32_t frequency_hz;
    uint8_t duty_pct;
    uint8_t bz_a_high;
    uint8_t bz_b_high;
    uint8_t led_on;
    uint8_t wake_edge;
} Py32MockEvent;

void py32_mock_reset(bool key_pressed);
void py32_mock_set_key(bool pressed);
void py32_mock_schedule_key(uint32_t at_ms, bool pressed);
size_t py32_mock_event_count(void);
const Py32MockEvent *py32_mock_event_at(size_t index);
bool py32_mock_pwm_active(void);
bool py32_mock_led_on(void);
bool py32_mock_bz_a_high(void);
bool py32_mock_bz_b_high(void);
size_t py32_mock_count_event(Py32MockEventType type);
#endif /* PY32_HOST_TEST */

#endif /* MORSE_WAVE_PY32_LL_HAL_H */
