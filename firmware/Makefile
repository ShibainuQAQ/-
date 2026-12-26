# Morse Wave Mini Phase 5 firmware checks.
# Default targets use a host mock; they never access a real MCU or EDA.

HOST_CC ?= gcc
ARM_CC ?= arm-none-eabi-gcc
KEIL_ARMCLANG ?= armclang
BUILD_DIR ?= build/host
PY32_RM_OVERRIDES ?= py32_rm_overrides.h

WARNINGS := -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow -Wstrict-prototypes
C99 := -std=c99
OPT := -Os
SECTIONS := -ffunction-sections -fdata-sections
HOST_DEFS := -DPY32_HOST_TEST=1 -DPY32_NO_MAIN=1
APP_SOURCES := main.c buzzer_btl.c
HAL_SOURCE := py32_ll_hal.c
TEST_SOURCE := tests/test_firmware.c
HOST_SOURCES := $(APP_SOURCES) $(HAL_SOURCE) $(TEST_SOURCE)

.PHONY: all help host-check host-test arm-syntax keil-syntax target-syntax target clean

all: host-test

help:
	@echo "make host-check    - strict host C99 syntax/warning checks"
	@echo "make host-test     - run behavior tests with and without the Morse egg"
	@echo "make arm-syntax    - ARM GCC syntax-check application layers only"
	@echo "make keil-syntax   - Keil armclang syntax-check application layers only"
	@echo "make target-syntax - full syntax check with reviewed RM override"
	@echo "make target        - explain why a flashable target is still gated"

host-check:
	$(HOST_CC) $(C99) $(WARNINGS) $(OPT) -I. $(HOST_DEFS) -fsyntax-only $(HOST_SOURCES)
	$(HOST_CC) $(C99) $(WARNINGS) $(OPT) -I. $(HOST_DEFS) -DMORSE_WAVE_DISABLE_EASTER_EGG=1 -fsyntax-only $(HOST_SOURCES)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/test_firmware: $(HOST_SOURCES) | $(BUILD_DIR)
	$(HOST_CC) $(C99) $(WARNINGS) $(OPT) $(SECTIONS) -I. $(HOST_DEFS) $(HOST_SOURCES) -o $@

$(BUILD_DIR)/test_firmware_no_egg: $(HOST_SOURCES) | $(BUILD_DIR)
	$(HOST_CC) $(C99) $(WARNINGS) $(OPT) $(SECTIONS) -I. $(HOST_DEFS) -DMORSE_WAVE_DISABLE_EASTER_EGG=1 $(HOST_SOURCES) -o $@

host-test: host-check $(BUILD_DIR)/test_firmware $(BUILD_DIR)/test_firmware_no_egg
	./$(BUILD_DIR)/test_firmware
	./$(BUILD_DIR)/test_firmware_no_egg

# Application-only cross syntax checks do not pretend the target HAL is ready.
arm-syntax:
	$(ARM_CC) $(C99) $(WARNINGS) $(OPT) -mcpu=cortex-m0plus -mthumb -I. -DPY32_NO_MAIN=1 -fsyntax-only $(APP_SOURCES)

keil-syntax:
	$(KEIL_ARMCLANG) --target=arm-arm-none-eabi -mcpu=cortex-m0plus -mthumb $(C99) $(WARNINGS) $(OPT) -I. -DPY32_NO_MAIN=1 -fsyntax-only $(APP_SOURCES)

# The override must define every PY32_RM_* macro documented in py32_ll_hal.c.
target-syntax:
	@test -f "$(PY32_RM_OVERRIDES)" || (echo "TODO_VERIFY_RM: reviewed $(PY32_RM_OVERRIDES) is required"; exit 2)
	$(ARM_CC) $(C99) $(WARNINGS) $(OPT) -mcpu=cortex-m0plus -mthumb -I. -I$(dir $(PY32_RM_OVERRIDES)) -DPY32_RM_VERIFIED=1 -fsyntax-only $(APP_SOURCES) $(HAL_SOURCE)

target:
	@echo "TODO_VERIFY_RM/TODO_VERIFY_TOOLCHAIN: no flashable image is produced."
	@echo "Provide the reviewed RM override, official startup/vector file, linker script, PY32 flash algorithm and recovery evidence first."
	@exit 2

clean:
	rm -rf build
