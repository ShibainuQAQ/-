# Phase 5 固件与首板调试手册交付汇报

日期：2026-12-26  
主控：`PY32F002AF15P6TU`／`C5292059`／TSSOP-20  
状态：**C99 应用框架、主机 mock／测试源码、目标 HAL 隔离层、构建文件和首板手册已完成；22 项静态检查通过。真实目标 HAL、C 编译、烧录和硬件验证尚未完成。**

## 1. 交付文件

### 1.1 派单要求的核心文件

- `firmware/board_config.h`
  - 冻结 MCU、C 号、封装、Flash／SRAM、HSI 时钟、引脚、AF、未用 IO 掩码、占空比、消抖、长按、恢复窗口和防死压常量。
- `firmware/main.c`
  - 完整应用状态流：500 ms 恢复窗口、上电死压锁定、下降沿唤醒、连续采样长按、确认闪灯、一次播放、释放沿解锁、LPR Stop。
- `firmware/Makefile`
  - `host-check`、`host-test`、`arm-syntax`、`keil-syntax`、`target-syntax` 和有意失败的 `target` 门禁。
- `docs/bringup_checklist.md`
  - 手焊顺序、安全互斥、限流上电、电流表、ST-Link／NRST 恢复、工具链受阻切换、BTL 示波器、音色、按键、休眠和机械测试。

### 1.2 为可测试性和底层隔离新增

- `firmware/buzzer_btl.c`／`.h`：旋律校验、逐音符 gate／留白、彩蛋、LED 同步、双低静音。
- `firmware/py32_ll_hal.c`／`.h`：窄 HAL、纯 C 定时参数计算、主机 mock、真实目标适配宏边界。
- `firmware/main.h`：主机测试所需的长按／释放去抖接口。
- `firmware/tests/test_firmware.c`：9 组主机行为测试，支持彩蛋开／关两种构建。
- `firmware/check_firmware.py`：22 项静态检查及可选主机 C 构建／运行器。
- `firmware/static_check_report.json`：最终实测静态报告，明确写入未编译、未生成目标镜像、未实测 Stop 电流。

本任务未修改 `firmware/melody.h`，未写入 `hardware/`，未操作 EDA 窗口，未执行 `git commit`／`git push`。

## 2. 数据手册核验结果

依据 `.phase1_work/datasheets/C5292059.pdf` 及既有文本提取，另用 PDF 处理工具重新提取文本交叉核对。随料版本为 **PY32F002A Datasheet Rev0.4，43 页**。

### 2.1 可以直接用于固件的事实

| 项目 | 已核实内容 | PDF 位置 |
|---|---|---|
| 内核与存储 | Cortex-M0+、20 KB Flash、3 KB SRAM | 第 1、4、22～23 页 |
| 时钟 | 最高 24 MHz；复位默认 HSI 8 MHz；HSI 可配 8／24 MHz | 第 1、7 页 |
| 工作电压 | 1.7～5.5 V | 第 1、26 页 |
| PA0 | TSSOP-20 Pin 11，TIM1_CH3，**AF12** | 第 16～17、20 页 |
| PA1 | TSSOP-20 Pin 12，TIM1_CH4，**AF12** | 第 16～17、20 页 |
| PA2／PA3 | Pin 13／14，冻结为 KEY／LED | 第 16、18 页及冻结网表 |
| SWD | PA13 Pin 2、PA14 Pin 3；复位后为 SWDIO／SWCLK，带上拉／下拉 | 第 16、19～20 页 |
| NRST | PF2-NRST Pin 10；PF2／NRST 由 option bytes 选择 | 第 16～17、19 页 |
| Stop 唤醒 | GPIO／EXTI 可从 Stop 唤醒，EXTI 可捕获短脉冲并锁存事件 | 第 9～11 页 |
| Stop 典型电流 | LPR、VDD=1.0 V、LSI OFF、无外设时钟时典型 4.5 µA，最大值未给 | 第 27 页表 5-9 |
| 唤醒时间 | LPR Stop 至 Flash 执行、HSI 系统时钟，典型 6 µs | 第 28 页表 5-10 |
| IO 电流与上拉 | 单 IO 绝对最大灌／拉 ±20 mA；上拉典型 50 kΩ、30～70 kΩ | 第 25、30 页 |
| 外设基址 | GPIOA `0x50000000`、GPIOB `0x50000400`、GPIOF `0x50001400`、RCC `0x40021000`、EXTI `0x40021800`、TIM1 `0x40012C00`、SYSCFG `0x40010000`、PWR `0x40007000` | 第 23～24 页表 4-2 |

**AF12 和外设基址已核实，不代表寄存器偏移、位域或写入序列已核实。**

### 2.2 启动共享脚的特别风险

Phase 5 要求 Pin 5 的未用 IO 进入模拟模式，但 PDF 第 19 页明确说明 PF4-BOOT0 默认数字输入并启用下拉。Pin 5 又是 PB6／PF4-BOOT0 共享封装脚。

因此 `UNUSED_GPIOB_MASK` 按需求包含 PB6，同时在 `board_config.h` 留下显著 `TODO_VERIFY_RM/TODO_VERIFY_DATASHEET`：真实适配必须证明 PB6 的模拟配置不会破坏 BOOT0 默认下拉／启动采样；若不能证明，应在目标适配中保留默认启动状态、省略该位，并记录经评审的偏差。不得由本固件自动修改 option bytes。

## 3. 固件行为实现

### 3.1 引脚与调试保护

| 功能 | 冻结配置 |
|---|---|
| BZ_A | PA0／Pin 11／TIM1_CH3／AF12 |
| BZ_B_MCU | PA1／Pin 12／TIM1_CH4／AF12，经 R2=470 Ω |
| KEY | PA2／Pin 13，低有效、内部上拉、EXTI 唤醒 |
| LED | PA3／Pin 14，高有效，经 R1=470 Ω 和 KT-0805Y 到 GND |
| SWDIO／SWCLK | PA13 Pin 2／PA14 Pin 3，永不改写、重映射或禁用 |
| NRST | PF2 Pin 10，不重映射、不禁用，不由固件写 option bytes |
| 未用 IO | PA4／5／6／7，PB0／1／2／3／6，PF0／1 模拟模式掩码；排除 PA13／PA14／PF2 |

应用与当前目标适配调用中没有 SWD／NRST 写操作。真实 `PY32_RM_GPIO_SAFE_INIT()` 仍需按 RM 审查掩码和读改写过程，避免整寄存器写入误伤调试脚。

### 3.2 长按与防死压状态机

1. 上电后先关闭 PWM、LED 和负载，保留 `BOOT_RECOVERY_WINDOW_MS=500 ms`。
2. 若复位时按键已经低电平，直接进入 `release_lockout`，不把死压当作新长按。
3. 正常状态只武装 PA2 下降沿；锁定状态只武装释放上升沿。
4. 进入 Stop 前同时检查 pending 和当前电平，关闭“布防—睡眠”竞争窗口；无 wake due 才进入 LPR Stop。
5. 下降沿唤醒后，以 5 ms 采样；前 25 ms 消抖包含在 1000 ms 总时长内，任何提前释放都立即失败。
6. 连续稳定低电平达到 `KEY_LONG_PRESS_MS` 才有效；默认 1000 ms，编译期允许 800～1200 ms。
7. 有效后 LED 亮 60 ms作确认，再播放一次。短按不确认、不播放。
8. 播放结束仍按住则进入释放锁定；释放沿只清锁定、不发声，释放去抖 25 ms 后才允许下一次新长按。
9. 不为 LED 呼吸或状态轮询配置周期性休眠唤醒。

### 3.3 BTL、旋律和静音

- `buzzer_btl.c` 是唯一 `#include "melody.h"` 的 C translation unit，音符数组未修改。
- 播放前验证 36 个音符均 `duration_ms>0`、`gate_ms<=duration_ms`，总时长必须等于 `MELODY_TOTAL_DURATION_MS`。
- 每个音符只在起始 `gate_ms` 内启动 PWM，之后经过 `duration_ms-gate_ms` 的真实静音留白。
- 默认旋律 36 音符／20000 ms；摩斯 `MW` 为 9 段／1330 ms；默认完整播放为 21330 ms。
- 彩蛋使用 `#if ENABLE_MORSE_EASTER_EGG`。`MORSE_WAVE_DISABLE_EASTER_EGG=1` 可在不改生成文件的前提下关闭播放；配合 `-fdata-sections` 和链接 GC 移除未引用数组。
- `MORSE_WAVE_BUZZER_PWM_DUTY_PCT` 是新增的项目级音色覆盖宏，默认仍使用 `melody.h` 的 15%；例如构建时设为 20 即覆盖为 20%，编译期限制 1～50%。
- LED 只在有效确认和音符／摩斯发声段点亮，利用 470 Ω 低电流形成微光；所有留白、结束和 Stop 前严格熄灭。

`buzzer_force_silence()` 固定先调用 `py32_hal_buzzer_stop()`，再关闭 LED。真实目标适配合同要求：**先关闭 TIM1 输出，再切 PA0／PA1 为 GPIO，并同时写 LOW**；任何路径都不得留下 PA0=HIGH、PA1=LOW 或相反的直流状态。

15% 的含义是 CH3 高脉冲占空比，CH4 由目标适配配置为反相互补。示波器必须验证反相、无同时高电平、启动／停止顺序和静音双低；不能只观察单端频率就判定 BTL 正确。

### 3.4 TIM1 参数计算

共享纯 C99 函数 `py32_hal_calculate_buzzer_timing()` 只使用已核实的 24 MHz 时钟目标，不依赖未知寄存器：

- 搜索 PSC，使周期计数 `cycles=ARR+1` 落在 2～65536；
- `CCR=round(cycles×duty/100)`，且必须位于周期内部；
- 返回 PSC、ARR、CCR 和整数 Hz 供适配层使用。

4 kHz、24 MHz、15% 时得到 `PSC=0、ARR=5999、CCR=900、4000 Hz`。静态检查还对全部旋律频率逐一计算并检查量化误差；实际声音频率还需计入 HSI 自身温漂。

## 4. 真实目标 HAL 的 fail-closed 设计

`py32_ll_hal.c` 分为两部分：

- `PY32_HOST_TEST=1`：确定性的主机 mock，时间、按键计划、PWM／LED／Stop 事件均可检查，不访问硬件。
- 真实目标：默认 `#error TODO_VERIFY_RM`。只有提供经评审的 `py32_rm_overrides.h` 且设置 `PY32_RM_VERIFIED=1` 才会继续。

目标适配必须实现以下宏合同：

- `PY32_RM_CLOCK_INIT_24MHZ()`、`PY32_RM_TIME_BASE_INIT()`；
- `PY32_RM_GPIO_SAFE_INIT()`；
- `PY32_RM_LED_WRITE(on)`；
- `PY32_RM_KEY_READ_IS_LOW()`、`PY32_RM_KEY_ARM_WAKE(edge)`、`PY32_RM_KEY_CLEAR_PENDING()`、`PY32_RM_KEY_WAKE_PENDING()`；
- `PY32_RM_DELAY_MS(ms)`、`PY32_RM_NOW_MS()`；
- `PY32_RM_BUZZER_PWM_START(timing)`，返回非零才表示输出成功启用；
- `PY32_RM_BUZZER_PWM_STOP_AND_BOTH_LOW()`；
- `PY32_RM_ENTER_LPR_STOP()`、`PY32_RM_RESTORE_AFTER_STOP()`。

这套边界避免把 STM32 的寄存器布局或记忆里的 PY32 位域冒充为已核实事实。`make target` 也有意失败，直到 RM、启动文件、链接脚本和 Flash 支持齐备。

## 5. `TODO_VERIFY_RM`／工具链清单

### 5.1 RCC／时间基准

- HSI 从复位 8 MHz 切至 24 MHz 的寄存器、分频、就绪等待和 Flash 等待周期。
- GPIOA／B／F、TIM1、SYSCFG／EXTI、PWR 的真实时钟使能位。
- 毫秒时基的 SysTick／定时器配置、ISR／向量、24 MHz 下延时精度、Stop 后恢复。

### 5.2 GPIO／AF／EXTI

- MODER／OTYPER／OSPEEDR／PUPDR／IDR／ODR／BSRR／AFR 的真实偏移、位宽和读改写约束。
- PA2 内部上拉、PA3 推挽输出、未用 IO 模拟模式、BZ 双低的安全启动序列。
- PA0／PA1 的 AF12 写法和共享脚处理；PA13／PA14／PF2 的完整保护。
- PA2→EXTI2 的端口路由、下降／上升沿、pending 清除、NVIC 和 Stop 唤醒顺序。
- PB6／PF4-BOOT0 模拟配置对启动下拉的影响。

### 5.3 TIM1 BTL

- CCMR／CCER／CCR／PSC／ARR／BDTR／EGR／CR1 的真实定义。
- CH3 15% 与 CH4 反相的极性、主输出使能、预装载、更新事件和启动相位。
- 停止时先禁 PWM／MOE，再安全切 GPIO 双低；故障返回也必须双低。

### 5.4 PWR／Stop／option bytes

- LPR 选择、VDD=1.0 V、SLEEPDEEP、WFI 的精确序列和必需屏障。
- 唤醒后 HSI 24 MHz、Flash／时间基准恢复，避免用复位默认 8 MHz 继续跑 24 MHz 定时参数。
- NRST 选择、nBOOT1／BOOT0、BOR／RDP 的最终 option-byte 评审；固件不得自动写。
- 4.5 µA 是典型场景而非保证，必须实测整板 Stop 和不同按键状态。

### 5.5 构建与烧录

- PY32 官方 Keil PACK、ARM GCC 启动向量、链接脚本、map 审查和 20 KB／3 KB 限制。
- OpenOCD／PyOCD／厂商烧录工具与 ST-Link 的真实 PY32 Flash 算法支持。
- 识别、擦除、重复烧录、校验、完全断电重连和错误固件 NRST 恢复。
- 若工具链不可复现，按手册切回 `C529415 / STM32L010F4P6` 路线，并重新进行完整电气、引脚、PCB、BOM 和固件评审，不能视为直接替换。

## 6. 主机测试源码覆盖

`firmware/tests/test_firmware.c` 提供 9 组测试：

1. 4 kHz 定时参数及非法频率／占空比拒绝；
2. 500 ms 短按拒绝；
3. 消抖期间提前释放拒绝；
4. 999 ms 拒绝；
5. 1000 ms 接受；
6. 25 ms 释放去抖及中途再按下拒绝；
7. 36 音符／20 s 与 9 段／1.33 s 彩蛋校验；
8. 逐 PWM 事件统计总发声时间、总播放时间、占空比、结束双低和 LED 灭；
9. mock Stop 中下降沿／上升沿唤醒与 pending 清除。

Makefile 和 Python 运行器均支持“彩蛋启用”和“彩蛋关闭”两种变体。**这些测试源码已交付，但本机未找到 C 编译器，因此本次没有执行它们，不能把覆盖清单写成已通过。**

## 7. 本机实际验证结果

实际执行：

```bash
python firmware/check_firmware.py
```

最终输出：

```text
Phase 5 静态检查：通过；检查项 22，错误 0。
旋律：36 音符/20000 ms；彩蛋 9 段/1330 ms；PWM 15%。
主机 C 测试：未编译/未运行（PATH 无可用 C 编译器）；不得视为目标固件通过。
```

22 项静态检查包括：

- 冻结引脚／功能／封装脚与只读原理图真值一致；
- MCU C 号、24 MHz、Flash／SRAM 表达式、AF12、SWD／NRST 保护宏；
- 36 音符、20 s、全部 gate 合法、9 段彩蛋、1.33 s、15% 默认值；
- 全频率定时参数和 4 kHz 精确参数；
- 长按、释放锁定、Stop、音符留白、彩蛋、RM fail-closed 和构建变体源码合同；
- 无 `malloc/calloc/realloc/free` 调用、单一 melody translation unit、无显式 SWD／NRST 修改调用。

环境探测结果：当前 PATH 中没有 `gcc`、`clang`、`cc`、`arm-none-eabi-gcc`、`make` 或 Keil 工具，故没有声称完成 C 编译、ARM 编译、链接或烧录。`firmware/static_check_report.json` 中：

- 顶层 `pass=true` 仅指静态检查；
- `hostCBuildAndBehavior.executed=false`；
- `rmVerified=false`；
- `targetImageProduced=false`；
- `realStopCurrentMeasured=false`；
- `status=static_and_optional_host_only/not_target_hardware`。

## 8. 后续最短路径

1. 在有主机 GCC／Clang 和 make 的环境执行 `cd firmware && make host-test`，先消除所有严格警告并跑通两种变体。
2. 获取并审核 PY32F002A Reference Manual／官方 PACK，完成 `py32_rm_overrides.h`，逐项关闭第 5 节 TODO。
3. 执行 ARM GCC／Keil 应用语法检查及完整 `target-syntax`，加入官方启动、链接和 map 门禁。
4. 按 `docs/bringup_checklist.md` 完成手焊、单路限流供电、PY32 识别／烧录／恢复，再进行示波器、电流、按键、声学和机械验证。
5. 特别保留三条硬门禁：**电池与 ST-Link 3.3 V 互斥、静音／Stop 前 BZ 双低 0 V DC、持续死压绝不循环播放。**

在以上证据齐备前，本交付是完整、可评审的应用框架与调试流程，不是可直接量产烧录的已验证固件。
