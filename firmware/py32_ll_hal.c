#include "py32_ll_hal.h"

/* Pure C99 timing calculation shared by host and target. It uses only the
 * datasheet-verified 24 MHz clock target, never an unverified TIM1 offset.
 */
bool py32_hal_calculate_buzzer_timing(uint32_t frequency_hz,
                                      uint8_t duty_pct,
                                      Py32BuzzerTiming *out)
{
    uint32_t psc;
    if (out == NULL || frequency_hz == 0u || duty_pct == 0u || duty_pct >= 100u) {
        return false;
    }

    for (psc = 0u; psc <= 65535u; ++psc) {
        const uint32_t divider = psc + 1u;
        const uint64_t denominator = (uint64_t)frequency_hz * (uint64_t)divider;
        const uint64_t cycles = ((uint64_t)BOARD_CPU_HZ + (denominator / 2u)) / denominator;
        uint64_t compare;
        if (cycles < 2u) {
            return false; /* Increasing prescaling cannot recover timer resolution. */
        }
        if (cycles > 65536u) {
            continue;
        }
        compare = ((cycles * (uint64_t)duty_pct) + 50u) / 100u;
        if (compare == 0u || compare >= cycles) {
            return false;
        }
        out->psc = (uint16_t)psc;
        out->arr = (uint16_t)(cycles - 1u);
        out->ccr = (uint16_t)compare;
        out->timer_hz = (uint32_t)((uint64_t)BOARD_CPU_HZ / ((uint64_t)cycles * (uint64_t)divider));
        return true;
    }
    return false;
}

#if defined(PY32_HOST_TEST) && PY32_HOST_TEST

#define PY32_MOCK_MAX_EVENTS 1024u

typedef struct {
    uint32_t now_ms;
    bool key_pressed;
    bool schedule_valid;
    bool schedule_pressed;
    uint32_t schedule_at_ms;
    Py32KeyWakeEdge armed_edge;
    bool wake_pending;
    bool pwm_active;
    bool led_on;
    bool bz_a_high;
    bool bz_b_high;
    Py32MockEvent events[PY32_MOCK_MAX_EVENTS];
    size_t event_count;
} Py32MockState;

static Py32MockState g_mock;

static void mock_record(Py32MockEventType type, uint32_t frequency_hz, uint8_t duty_pct)
{
    Py32MockEvent *event;
    if (g_mock.event_count >= (size_t)PY32_MOCK_MAX_EVENTS) {
        return;
    }
    event = &g_mock.events[g_mock.event_count++];
    event->type = type;
    event->time_ms = g_mock.now_ms;
    event->frequency_hz = frequency_hz;
    event->duty_pct = duty_pct;
    event->bz_a_high = g_mock.bz_a_high ? 1u : 0u;
    event->bz_b_high = g_mock.bz_b_high ? 1u : 0u;
    event->led_on = g_mock.led_on ? 1u : 0u;
    event->wake_edge = (uint8_t)g_mock.armed_edge;
}

void py32_mock_reset(bool key_pressed)
{
    g_mock = (Py32MockState){0};
    g_mock.key_pressed = key_pressed;
    g_mock.armed_edge = PY32_KEY_WAKE_FALLING;
}

void py32_mock_set_key(bool pressed)
{
    const bool changed = g_mock.key_pressed != pressed;
    g_mock.key_pressed = pressed;
    if (changed && ((pressed && g_mock.armed_edge == PY32_KEY_WAKE_FALLING)
                    || (!pressed && g_mock.armed_edge == PY32_KEY_WAKE_RISING))) {
        g_mock.wake_pending = true;
    }
}

static void mock_apply_schedule(void)
{
    if (g_mock.schedule_valid && g_mock.now_ms >= g_mock.schedule_at_ms) {
        const bool pressed = g_mock.schedule_pressed;
        g_mock.schedule_valid = false;
        py32_mock_set_key(pressed);
    }
}

void py32_mock_schedule_key(uint32_t at_ms, bool pressed)
{
    g_mock.schedule_valid = true;
    g_mock.schedule_at_ms = at_ms;
    g_mock.schedule_pressed = pressed;
    mock_apply_schedule();
}

size_t py32_mock_event_count(void)
{
    return g_mock.event_count;
}

const Py32MockEvent *py32_mock_event_at(size_t index)
{
    return index < g_mock.event_count ? &g_mock.events[index] : NULL;
}

bool py32_mock_pwm_active(void) { return g_mock.pwm_active; }
bool py32_mock_led_on(void) { return g_mock.led_on; }
bool py32_mock_bz_a_high(void) { return g_mock.bz_a_high; }
bool py32_mock_bz_b_high(void) { return g_mock.bz_b_high; }

size_t py32_mock_count_event(Py32MockEventType type)
{
    size_t index;
    size_t count = 0u;
    for (index = 0u; index < g_mock.event_count; ++index) {
        if (g_mock.events[index].type == type) {
            ++count;
        }
    }
    return count;
}

void py32_hal_init(void)
{
    py32_mock_reset(false);
    /* Safe startup state without emitting synthetic playback events. */
    g_mock.pwm_active = false;
    g_mock.bz_a_high = false;
    g_mock.bz_b_high = false;
    g_mock.led_on = false;
}

void py32_hal_led_set(bool on)
{
    g_mock.led_on = on;
    mock_record(PY32_MOCK_EVENT_LED, 0u, 0u);
}

bool py32_hal_key_is_pressed(void)
{
    return g_mock.key_pressed;
}

void py32_hal_key_arm_wake(Py32KeyWakeEdge edge)
{
    g_mock.armed_edge = edge;
    g_mock.wake_pending = false; /* Clear stale pending before unmasking. */
    mock_record(PY32_MOCK_EVENT_WAKE_ARM, 0u, 0u);
}

void py32_hal_key_clear_pending(void)
{
    g_mock.wake_pending = false;
}

bool py32_hal_key_wake_pending(void)
{
    return g_mock.wake_pending;
}

void py32_hal_delay_ms(uint32_t delay_ms)
{
    uint32_t index;
    for (index = 0u; index < delay_ms; ++index) {
        ++g_mock.now_ms;
        mock_apply_schedule();
    }
}

uint32_t py32_hal_now_ms(void)
{
    return g_mock.now_ms;
}

bool py32_hal_buzzer_start(uint32_t frequency_hz, uint8_t duty_pct)
{
    Py32BuzzerTiming timing;
    if (!py32_hal_calculate_buzzer_timing(frequency_hz, duty_pct, &timing)) {
        py32_hal_buzzer_stop();
        return false;
    }
    (void)timing;
    g_mock.pwm_active = true;
    /* Start phase is both-low; subsequent complementary waveform is hardware. */
    g_mock.bz_a_high = false;
    g_mock.bz_b_high = false;
    mock_record(PY32_MOCK_EVENT_PWM_START, frequency_hz, duty_pct);
    return true;
}

void py32_hal_buzzer_stop(void)
{
    g_mock.pwm_active = false;
    g_mock.bz_a_high = false;
    g_mock.bz_b_high = false;
    mock_record(PY32_MOCK_EVENT_PWM_STOP, 0u, 0u);
}

void py32_hal_enter_lpr_stop(void)
{
    mock_record(PY32_MOCK_EVENT_STOP_ENTER, 0u, 0u);
    if (!g_mock.wake_pending && g_mock.schedule_valid) {
        g_mock.now_ms = g_mock.schedule_at_ms;
        mock_apply_schedule();
    }
}

void py32_hal_restore_after_stop(void)
{
    mock_record(PY32_MOCK_EVENT_CLOCK_RESTORE, 0u, 0u);
}

#else /* !PY32_HOST_TEST: real PY32 target */

#if !defined(PY32_RM_VERIFIED) || PY32_RM_VERIFIED != 1
#error "TODO_VERIFY_RM: real-target HAL is blocked. Supply a reviewed py32_rm_overrides.h and set PY32_RM_VERIFIED=1. Datasheet base addresses alone are insufficient."
#endif

/* Required adapter macros (implemented from the actual RM/vendor pack):
 * PY32_RM_CLOCK_INIT_24MHZ()
 * PY32_RM_TIME_BASE_INIT()
 * PY32_RM_GPIO_SAFE_INIT() -- analog unused masks; never PA13/PA14/PF2 writes.
 * PY32_RM_LED_WRITE(on)
 * PY32_RM_KEY_READ_IS_LOW()
 * PY32_RM_KEY_ARM_WAKE(edge) -- clear pending, route PA2 EXTI, selected edge.
 * PY32_RM_KEY_CLEAR_PENDING()
 * PY32_RM_KEY_WAKE_PENDING()
 * PY32_RM_DELAY_MS(ms)
 * PY32_RM_NOW_MS()
 * PY32_RM_BUZZER_PWM_START(timing) -- PA0/AF12 CH3 + PA1/AF12 CH4, CH4 inverse;
 *      returns nonzero only after successful output enable, zero on failure.
 * PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW() -- disable outputs, then GPIO LOW/LOW.
 * PY32_RM_ENTER_LPR_STOP() -- LPR/VDD=1.0 V, SLEEPDEEP, WFI; no periodic wake.
 * PY32_RM_RESTORE_AFTER_STOP() -- restore HSI 24 MHz and millisecond timebase.
 */
#include "py32_rm_overrides.h"

void py32_hal_init(void)
{
    PY32_RM_CLOCK_INIT_24MHZ();
    PY32_RM_TIME_BASE_INIT();
    PY32_RM_GPIO_SAFE_INIT();
    PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW();
    PY32_RM_LED_WRITE(0);
}

void py32_hal_led_set(bool on) { PY32_RM_LED_WRITE(on); }
bool py32_hal_key_is_pressed(void) { return PY32_RM_KEY_READ_IS_LOW() != 0; }
void py32_hal_key_arm_wake(Py32KeyWakeEdge edge) { PY32_RM_KEY_ARM_WAKE(edge); }
void py32_hal_key_clear_pending(void) { PY32_RM_KEY_CLEAR_PENDING(); }
bool py32_hal_key_wake_pending(void) { return PY32_RM_KEY_WAKE_PENDING() != 0; }
void py32_hal_delay_ms(uint32_t delay_ms) { PY32_RM_DELAY_MS(delay_ms); }
uint32_t py32_hal_now_ms(void) { return (uint32_t)PY32_RM_NOW_MS(); }

bool py32_hal_buzzer_start(uint32_t frequency_hz, uint8_t duty_pct)
{
    Py32BuzzerTiming timing;
    if (!py32_hal_calculate_buzzer_timing(frequency_hz, duty_pct, &timing)) {
        PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW();
        return false;
    }
    if (PY32_RM_BUZZER_PWM_START(timing) == 0) {
        PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW();
        return false;
    }
    return true;
}

void py32_hal_buzzer_stop(void) { PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW(); }
void py32_hal_enter_lpr_stop(void) { PY32_RM_ENTER_LPR_STOP(); }
void py32_hal_restore_after_stop(void) { PY32_RM_RESTORE_AFTER_STOP(); }

#endif /* PY32_HOST_TEST */
