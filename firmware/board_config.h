#ifndef MORSE_WAVE_BOARD_CONFIG_H
#define MORSE_WAVE_BOARD_CONFIG_H

/*
 * Morse Wave Mini - frozen board configuration
 * MCU: PY32F002AF15P6TU / LCSC C5292059 / TSSOP-20
 *
 * Evidence labels:
 * [DS]  = PY32F002A Datasheet Rev0.4, .phase1_work/datasheets/C5292059.pdf.
 * [NET] = hardware/schematic_netlist_spec.json (read-only firmware input).
 * [RM]  = TODO_VERIFY_RM: register offset/bit/sequence is NOT in the datasheet.
 *
 * Do not add PA13/PA14/PF2 writes to any board or target-HAL path.
 */

#include <stdint.h>

#define BOARD_MCU_MPN                 "PY32F002AF15P6TU"
#define BOARD_MCU_LCSC                "C5292059"
#define BOARD_PACKAGE                 "TSSOP-20"
#define BOARD_CPU_HZ                  24000000UL /* [DS] maximum HSI mode. */
#define BOARD_HSI_RESET_HZ            8000000UL  /* [DS] reset default. */
#define BOARD_FLASH_BASE              0x08000000UL
#define BOARD_FLASH_BYTES             (20UL * 1024UL)
#define BOARD_SRAM_BASE               0x20000000UL
#define BOARD_SRAM_BYTES              (3UL * 1024UL)

/* Peripheral bases only: [DS] Rev0.4 Table 4-2, pages 23-24.
 * Base addresses are NOT permission to infer register offsets or bit fields.
 */
#define PY32_GPIOA_BASE               0x50000000UL
#define PY32_GPIOB_BASE               0x50000400UL
#define PY32_GPIOF_BASE               0x50001400UL
#define PY32_RCC_BASE                 0x40021000UL
#define PY32_EXTI_BASE                0x40021800UL
#define PY32_TIM1_BASE                0x40012C00UL
#define PY32_SYSCFG_BASE              0x40010000UL
#define PY32_PWR_BASE                 0x40007000UL

/* Frozen signal mapping: [NET] and [DS] TSSOP-20 pin table. */
#define BZ_A_GPIO_PORT_A              1u
#define BZ_A_GPIO_PIN                 0u
#define BZ_A_PACKAGE_PIN              11u
#define BZ_A_TIM_CHANNEL              3u
#define BZ_A_GPIO_AF                  12u /* [DS] page 20: PA0/TIM1_CH3=AF12. */

#define BZ_B_MCU_GPIO_PORT_A          1u
#define BZ_B_MCU_GPIO_PIN             1u
#define BZ_B_MCU_PACKAGE_PIN          12u
#define BZ_B_TIM_CHANNEL              4u
#define BZ_B_GPIO_AF                  12u /* [DS] page 20: PA1/TIM1_CH4=AF12. */
#define BZ_B_SERIES_RESISTOR_OHM      470u

#define KEY_GPIO_PORT_A               1u
#define KEY_GPIO_PIN                  2u
#define KEY_PACKAGE_PIN               13u
#define KEY_ACTIVE_LOW                1u
#define KEY_USE_INTERNAL_PULLUP       1u
#define KEY_USE_FALLING_EXTI_WAKE     1u

#define LED_GPIO_PORT_A               1u
#define LED_GPIO_PIN                  3u
#define LED_PACKAGE_PIN               14u
#define LED_ACTIVE_HIGH               1u
#define LED_SERIES_RESISTOR_OHM       470u
#define LED_LCSC                      "C2296"
#define LED_MPN                       "KT-0805Y"

/* Debug/reset pads are forever reserved. No GPIO/AF reconfiguration is allowed. */
#define SWDIO_GPIO_PIN                13u
#define SWDIO_PACKAGE_PIN             2u
#define SWCLK_GPIO_PIN                14u
#define SWCLK_PACKAGE_PIN             3u
#define NRST_GPIO_PORT_F              1u
#define NRST_GPIO_PIN                 2u
#define NRST_PACKAGE_PIN              10u
#define SWD_NRST_REMAPPING_FORBIDDEN  1u

/* Unused IO analog-mode masks. PA13/PA14 and PF2 are deliberately absent.
 * Pin 5 is the shared PB6/PF4-BOOT0 pad. Phase 5 requests analog mode for all
 * unused IO, but [DS] page 19 says PF4-BOOT0 defaults to digital input+pull-down.
 * TODO_VERIFY_RM/TODO_VERIFY_DATASHEET: prove that the PB6 analog write cannot
 * disturb BOOT0 sampling; otherwise omit bit 6 in the target override and record
 * the reviewed deviation. Never change option bytes from this firmware.
 */
#define UNUSED_GPIOA_MASK             ((1UL << 4) | (1UL << 5) | (1UL << 6) | (1UL << 7))
#define UNUSED_GPIOB_MASK             ((1UL << 0) | (1UL << 1) | (1UL << 2) | (1UL << 3) | (1UL << 6))
#define UNUSED_GPIOF_MASK             ((1UL << 0) | (1UL << 1))
#define SWD_PROTECTED_GPIOA_MASK      ((1UL << SWDIO_GPIO_PIN) | (1UL << SWCLK_GPIO_PIN))
#define NRST_PROTECTED_GPIOF_MASK     (1UL << NRST_GPIO_PIN)
#define BOOT_SHARED_GPIOB_MASK        (1UL << 6)

/* Timing and anti-pocket-press policy. */
#ifndef BOOT_RECOVERY_WINDOW_MS
#define BOOT_RECOVERY_WINDOW_MS       500u
#endif
#ifndef KEY_LONG_PRESS_MS
#define KEY_LONG_PRESS_MS             1000u /* Valid configurable range: 800..1200 ms. */
#endif
#define KEY_LONG_PRESS_MIN_MS         800u
#define KEY_LONG_PRESS_MAX_MS         1200u
#define KEY_DEBOUNCE_MS               25u
#define KEY_RELEASE_DEBOUNCE_MS       25u
#define KEY_SAMPLE_PERIOD_MS          5u
#define KEY_CONFIRM_LED_MS            60u
#define DEAD_PRESS_RELEASE_LOCKOUT    1u /* Rearm on release rising edge, never auto-replay. */

/* melody.h defines this default too. The #ifndef guard avoids a redefinition
 * when board_config.h is included after melody.h; application code includes
 * melody.h only in buzzer_btl.c, exactly one translation unit.
 */
#ifndef BUZZER_PWM_DUTY_PCT
#if defined(MORSE_WAVE_BUZZER_PWM_DUTY_PCT)
#define BUZZER_PWM_DUTY_PCT           MORSE_WAVE_BUZZER_PWM_DUTY_PCT
#else
#define BUZZER_PWM_DUTY_PCT           15u
#endif
#endif
#define BUZZER_MAX_SOFT_DUTY_PCT      50u
#define BUZZER_REST_FREQUENCY_HZ      0u

/* Stop target, not a measured product guarantee: [DS] Table 5-9 page 27,
 * LPR/VDD=1.0 V, LSI off, no peripheral clock, typical 4.5 uA; maximum absent.
 */
#define STOP_CURRENT_TYP_NA           4500u
#define STOP_USE_LPR_VDD_1P0V         1u
#define STOP_NO_PERIODIC_LED_WAKE     1u

/* Compile-time policy checks, valid in C99 and evaluated by the preprocessor. */
#if KEY_LONG_PRESS_MS < KEY_LONG_PRESS_MIN_MS || KEY_LONG_PRESS_MS > KEY_LONG_PRESS_MAX_MS
#error "KEY_LONG_PRESS_MS must remain in the reviewed 800..1200 ms range"
#endif
#if KEY_DEBOUNCE_MS == 0u || KEY_DEBOUNCE_MS >= KEY_LONG_PRESS_MS
#error "KEY_DEBOUNCE_MS must be nonzero and shorter than KEY_LONG_PRESS_MS"
#endif
#if KEY_SAMPLE_PERIOD_MS == 0u || KEY_SAMPLE_PERIOD_MS > KEY_DEBOUNCE_MS
#error "KEY_SAMPLE_PERIOD_MS must be nonzero and no greater than debounce time"
#endif
#if BUZZER_PWM_DUTY_PCT == 0u || BUZZER_PWM_DUTY_PCT > BUZZER_MAX_SOFT_DUTY_PCT
#error "BUZZER_PWM_DUTY_PCT must be 1..50% for the reviewed soft BTL mode"
#endif
#if SWD_NRST_REMAPPING_FORBIDDEN != 1u
#error "SWD/NRST remapping or disable is forbidden on every firmware path"
#endif

#endif /* MORSE_WAVE_BOARD_CONFIG_H */
