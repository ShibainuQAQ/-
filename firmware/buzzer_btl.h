#ifndef MORSE_WAVE_BUZZER_BTL_H
#define MORSE_WAVE_BUZZER_BTL_H

#include <stdbool.h>
#include <stdint.h>

/* Always safe to call: PWM off, PA0=LOW, PA1=LOW, LED off. */
void buzzer_force_silence(void);

bool buzzer_validate_score(void);
uint32_t buzzer_melody_duration_ms(void);
uint32_t buzzer_melody_tone_duration_ms(void);
uint32_t buzzer_easter_egg_duration_ms(void);
uint32_t buzzer_easter_egg_tone_duration_ms(void);

/* Blocking, zero-allocation playback of g_melody_notes and optional MW egg.
 * Returns false without starting playback if score validation fails; a runtime
 * PWM setup failure stops immediately and leaves both buzzer pins LOW.
 */
bool buzzer_play_melody(void);

#endif /* MORSE_WAVE_BUZZER_BTL_H */
