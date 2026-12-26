#include "melody.h" /* The only translation unit that includes the score data. */

/* Project-level timbre override without editing generated melody.h. */
#if defined(MORSE_WAVE_BUZZER_PWM_DUTY_PCT)
#undef BUZZER_PWM_DUTY_PCT
#define BUZZER_PWM_DUTY_PCT MORSE_WAVE_BUZZER_PWM_DUTY_PCT
#endif

/* Optional project-level kill switch without editing generated melody.h.
 * The generated array may remain in the object when this is enabled after the
 * include; -fdata-sections + --gc-sections removes the unreferenced array.
 */
#if defined(MORSE_WAVE_DISABLE_EASTER_EGG) && MORSE_WAVE_DISABLE_EASTER_EGG
#undef ENABLE_MORSE_EASTER_EGG
#define ENABLE_MORSE_EASTER_EGG 0u
#endif

#include "buzzer_btl.h"
#include "py32_ll_hal.h"

void buzzer_force_silence(void)
{
    /* Required order: PWM/outputs off before forcing equal GPIO levels. */
    py32_hal_buzzer_stop();
    py32_hal_led_set(false);
}

uint32_t buzzer_melody_duration_ms(void)
{
    uint32_t total = 0u;
    uint32_t index;
    for (index = 0u; index < (uint32_t)MELODY_NOTE_COUNT; ++index) {
        total += (uint32_t)g_melody_notes[index].duration_ms;
    }
    return total;
}

uint32_t buzzer_melody_tone_duration_ms(void)
{
    uint32_t total = 0u;
    uint32_t index;
    for (index = 0u; index < (uint32_t)MELODY_NOTE_COUNT; ++index) {
        if (g_melody_notes[index].frequency_hz != (uint16_t)BUZZER_REST_FREQUENCY_HZ) {
            total += (uint32_t)g_melody_notes[index].gate_ms;
        }
    }
    return total;
}

uint32_t buzzer_easter_egg_duration_ms(void)
{
#if ENABLE_MORSE_EASTER_EGG
    uint32_t total = 0u;
    uint32_t index;
    for (index = 0u; index < (uint32_t)MORSE_PULSE_COUNT; ++index) {
        total += (uint32_t)g_morse_easter_egg[index].duration_ms;
    }
    return total;
#else
    return 0u;
#endif
}

uint32_t buzzer_easter_egg_tone_duration_ms(void)
{
#if ENABLE_MORSE_EASTER_EGG
    uint32_t total = 0u;
    uint32_t index;
    for (index = 0u; index < (uint32_t)MORSE_PULSE_COUNT; ++index) {
        if (g_morse_easter_egg[index].tone_on != 0u) {
            total += (uint32_t)g_morse_easter_egg[index].duration_ms;
        }
    }
    return total;
#else
    return 0u;
#endif
}

bool buzzer_validate_score(void)
{
    uint32_t index;
    uint32_t total = 0u;

    if (MELODY_NOTE_COUNT == 0u) {
        return false;
    }
    for (index = 0u; index < (uint32_t)MELODY_NOTE_COUNT; ++index) {
        const MelodyNote *note = &g_melody_notes[index];
        if (note->duration_ms == 0u || note->gate_ms > note->duration_ms) {
            return false;
        }
        if (UINT32_MAX - total < (uint32_t)note->duration_ms) {
            return false;
        }
        total += (uint32_t)note->duration_ms;
    }
    if (total != (uint32_t)MELODY_TOTAL_DURATION_MS) {
        return false;
    }

#if ENABLE_MORSE_EASTER_EGG
    if (MORSE_TONE_HZ == 0u || MORSE_PULSE_COUNT == 0u) {
        return false;
    }
    for (index = 0u; index < (uint32_t)MORSE_PULSE_COUNT; ++index) {
        if (g_morse_easter_egg[index].duration_ms == 0u) {
            return false;
        }
    }
#endif
    return true;
}

static bool buzzer_tone_gate(uint32_t frequency_hz, uint16_t gate_ms)
{
    if (frequency_hz == (uint32_t)BUZZER_REST_FREQUENCY_HZ || gate_ms == 0u) {
        if (gate_ms > 0u) {
            py32_hal_delay_ms((uint32_t)gate_ms);
        }
        return true;
    }

    if (!py32_hal_buzzer_start(frequency_hz, (uint8_t)BUZZER_PWM_DUTY_PCT)) {
        buzzer_force_silence();
        return false;
    }
    /* 470 ohm LED branch limits current; digital gate timing gives a soft,
     * low-current note indicator without any periodic sleep wake-up.
     */
    py32_hal_led_set(true);
    py32_hal_delay_ms((uint32_t)gate_ms);
    buzzer_force_silence();
    return true;
}

bool buzzer_play_melody(void)
{
    uint32_t index;
    buzzer_force_silence();

    if (!buzzer_validate_score()) {
        return false;
    }

    for (index = 0u; index < (uint32_t)MELODY_NOTE_COUNT; ++index) {
        const MelodyNote *note = &g_melody_notes[index];
        if (!buzzer_tone_gate(note->frequency_hz, note->gate_ms)) {
            return false;
        }
        /* The remainder of every slot is true silence, not a held DC level. */
        if (note->duration_ms > note->gate_ms) {
            py32_hal_delay_ms((uint32_t)(note->duration_ms - note->gate_ms));
        }
    }

#if ENABLE_MORSE_EASTER_EGG
    for (index = 0u; index < (uint32_t)MORSE_PULSE_COUNT; ++index) {
        const MorsePulse *pulse = &g_morse_easter_egg[index];
        if (pulse->tone_on != 0u) {
            if (!py32_hal_buzzer_start((uint32_t)MORSE_TONE_HZ,
                                       (uint8_t)BUZZER_PWM_DUTY_PCT)) {
                buzzer_force_silence();
                return false;
            }
            py32_hal_led_set(true);
        }
        py32_hal_delay_ms((uint32_t)pulse->duration_ms);
        buzzer_force_silence();
    }
#endif

    buzzer_force_silence();
    return true;
}
