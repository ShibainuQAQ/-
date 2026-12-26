#include "main.h"

#include <stdbool.h>
#include <stdint.h>

#include "board_config.h"
#include "buzzer_btl.h"
#include "py32_ll_hal.h"

/* Sample a required level continuously. Returning early is what rejects bounce;
 * elapsed time includes every debounce/sample delay and has no dynamic state.
 */
static bool firmware_key_wait_level(bool pressed, uint32_t required_ms)
{
    uint32_t elapsed_ms = 0u;
    while (elapsed_ms < required_ms) {
        const uint32_t remaining_ms = required_ms - elapsed_ms;
        const uint32_t slice_ms = remaining_ms < (uint32_t)KEY_SAMPLE_PERIOD_MS
            ? remaining_ms : (uint32_t)KEY_SAMPLE_PERIOD_MS;
        if (py32_hal_key_is_pressed() != pressed) {
            return false;
        }
        py32_hal_delay_ms(slice_ms);
        elapsed_ms += slice_ms;
    }
    return py32_hal_key_is_pressed() == pressed;
}

bool firmware_key_confirm_long_press(void)
{
    /* Debounce is part of (not added to) the total 1000 ms continuous press. */
    if (!firmware_key_wait_level(true, (uint32_t)KEY_DEBOUNCE_MS)) {
        return false;
    }
    return firmware_key_wait_level(true,
                                   (uint32_t)(KEY_LONG_PRESS_MS - KEY_DEBOUNCE_MS));
}

bool firmware_key_released_debounced(void)
{
    return firmware_key_wait_level(false, (uint32_t)KEY_RELEASE_DEBOUNCE_MS);
}

#ifndef PY32_NO_MAIN
static void firmware_confirm_flash_and_play(void)
{
    py32_hal_led_set(true);
    py32_hal_delay_ms((uint32_t)KEY_CONFIRM_LED_MS);
    py32_hal_led_set(false);
    (void)buzzer_play_melody(); /* Any failure already returns to safe silence. */
}

int main(void)
{
    bool release_lockout;

    py32_hal_init();
    buzzer_force_silence();

    /* Deliberate recovery window. No SWD/NRST remap/disable exists anywhere. */
    py32_hal_delay_ms((uint32_t)BOOT_RECOVERY_WINDOW_MS);
    buzzer_force_silence();

    /* A key already held at reset is never interpreted as a fresh long press. */
    release_lockout = py32_hal_key_is_pressed();

    for (;;) {
        buzzer_force_silence();

        if (release_lockout) {
            if (firmware_key_released_debounced()) {
                release_lockout = false;
            }
        } else if (py32_hal_key_is_pressed()) {
            /* Held-at-boot / pre-arm low level: wait for release, do not replay. */
            release_lockout = true;
        }

        /* Normal mode wakes only on a new falling edge. Lockout wakes on the
         * release rising edge solely to clear lockout, then returns to Stop.
         */
        py32_hal_key_arm_wake(release_lockout
            ? PY32_KEY_WAKE_RISING : PY32_KEY_WAKE_FALLING);

        /* Close the arm/sleep race by checking both pending and current level.
         * If no wake is due, enter LPR Stop; no periodic LED/timer wake exists.
         */
        if (py32_hal_key_wake_pending()
            || (!release_lockout && py32_hal_key_is_pressed())
            || (release_lockout && !py32_hal_key_is_pressed())) {
            py32_hal_key_clear_pending();
        } else {
            py32_hal_enter_lpr_stop();
            py32_hal_restore_after_stop();
            py32_hal_key_clear_pending();
        }

        if (release_lockout) {
            if (firmware_key_released_debounced()) {
                release_lockout = false;
            }
            continue; /* Release wake never plays a note. */
        }

        if (!py32_hal_key_is_pressed()) {
            continue; /* Glitch or unrelated wake: loads remain off. */
        }

        if (firmware_key_confirm_long_press()) {
            firmware_confirm_flash_and_play();
            if (py32_hal_key_is_pressed()) {
                /* Dead-pressure guard: only a debounced release can rearm. */
                release_lockout = true;
            }
        }
        /* Short press falls through with loads off and rearms falling-edge Stop. */
    }
}
#endif /* PY32_NO_MAIN */
