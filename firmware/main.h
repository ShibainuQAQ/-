#ifndef MORSE_WAVE_MAIN_H
#define MORSE_WAVE_MAIN_H

#include <stdbool.h>

/* Exposed for host behavior tests; no mutable global application state. */
bool firmware_key_confirm_long_press(void);
bool firmware_key_released_debounced(void);

#endif /* MORSE_WAVE_MAIN_H */
