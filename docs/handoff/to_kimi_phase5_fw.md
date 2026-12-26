# Phase 5 派单任务：PY32F002A 极简舒缓旋律固件框架与首板调试清单（Kimi Work 极致思考）

Codex CLI 正在通过嘉立创 MCP 实跑你刚完成的 `hardware/build_schematic.js`（互不冲突，本任务仅写入 `firmware/` 与 `docs/`，**严禁修改 `hardware/` 目录，严禁操作 EDA 窗口，严禁 `git commit/push`**）。

利用并行时间，请你基于已冻结的 `docs/design_spec.md`、`hardware/schematic_netlist_spec.json`、`firmware/melody.h` 以及你已保存在 `.phase1_work/datasheets/C5292059.pdf`（及 `datasheet_text/C5292059.txt`）中的 `PY32F002AF15P6TU` 官方资料，完成 **Phase 5 极简固件源码与首板调试手册**。

---

## 一、 固件核心功能与硬约束

1. **硬件宏完全一致（`firmware/board_config.h`）**：
   - MCU：`PY32F002AF15P6TU`（`TSSOP-20`, `C5292059`, Cortex-M0+, 24 MHz HSI, 20 KB Flash, 3 KB SRAM）
   - `BZ_A` = `PA0`（Pin 11，TIM1_CH3 或软件/定时器互补输出）
   - `BZ_B` = `PA1`（Pin 12，经 R2=470Ω 接蜂鸣器另一端，TIM1_CH4 严格反相 BTL）
   - `KEY` = `PA2`（Pin 13，SW1 接地，开启芯片内部上拉电阻 `PU`，下降沿触发 EXTI 唤醒）
   - `LED` = `PA3`（Pin 14，经 R1=470Ω 接 KT-0805Y 到 GND，高电平点亮）
   - `SWDIO` = `PA13`（Pin 2）、`SWCLK` = `PA14`（Pin 3）、`NRST` = `PF2`（Pin 10）：**严禁在任何代码路径重映射或禁用 SWD/NRST！**
   - 所有未用 IO（Pin 4, 5, 6, 7, 8, 9, 15, 16, 17, 18, 19）：初始化为低漏电模拟输入模式（Analog Mode）以防浮空漏电（同时严禁触碰 `PA13`/`PA14`/`PF2`）。
2. **寄存器与手册核验铁律**：
   - 优先从 `.phase1_work/datasheet_text/C5292059.txt` / PDF 核查 `PY32F002A` 的真实寄存器地址、时钟使能位、`GPIO AF` 编号、`TIM1` 通道与 `PWR` LPR Stop 序列；
   - 凡在现有 PDF 中无法逐位核实的具体寄存器偏移/位定义（例如官方 Reference Manual RM 才有的细节），**必须显式标注 `TODO_VERIFY_RM` / `TODO_VERIFY_DATASHEET`** 并封装在清晰的底层 HAL/寄存器抽象层中，严禁伪造“已核对参考手册”！
3. **BTL 柔和八音盒发声引擎（`firmware/buzzer_btl.c` / `.h` 或整合进 `firmware/main.c`）**：
   - 直接 `#include "melody.h"`（不修改 `melody.h` 的音符数据，兼容一键替换！）；
   - 支持低占空比柔化宏 `BUZZER_PWM_DUTY_PCT`（默认 `15u`）降低压电刺耳高次谐波；
   - 严格按每个音符的 `gate_ms` 发声、`duration_ms - gate_ms` 静音留白形成八音盒呼吸感；
   - **静音与休眠前 0 V DC 铁律**：每个音符静音期、播放结束及进入 Stop 前，必须关闭 PWM 并将 `PA0`、`PA1` 同时拉至**相同电平（均 LOW）**，确保压电片两端无直流偏置且无持续漏电！
   - 结尾支持 `#if ENABLE_MORSE_EASTER_EGG` 播放极短摩斯电码彩蛋（`g_morse_easter_egg`）。
4. **防口袋误触与极低功耗休眠**：
   - 上电初始化后保留短安全窗口（如 `500 ms` 延迟，便于 ST-Link 在误写固件时抓住 SWD 恢复），随后立即关闭负载进入 **LPR Stop 深度休眠**（目标典型 4.5 µA 场景，不为 LED 呼吸周期性唤醒）。
   - `PA2` 下降沿 EXTI 唤醒后：执行消抖（如 `25 ms`）并持续采样计时，必须连续稳定按下 **`KEY_LONG_PRESS_MS`（默认 `1000 ms`，可配 `800~1200 ms`）** 才判定有效唤醒并播放一次完整旋律；
   - 短按/瞬时挤压未满阈值：立即回到 Stop 休眠；
   - 持续死压防护：若播放结束后按键仍被口袋物品压住，等待释放或进入防重触发锁定，严禁陷入循环播放耗干电池！
   - LED 同步：仅在有效长按确认瞬间闪一下提示，播放期间随音符节拍柔和闪烁/微亮，静音与休眠严格熄灭。

---

## 二、 交付文件清单

1. **`firmware/board_config.h`**：引脚映射、BOM 对应关系、长按阈值、占空比宏、防死压保护与安全常量（与 `hardware/schematic_netlist_spec.json` 逐脚一致）。
2. **`firmware/main.c`**（可按需拆出 `firmware/py32_ll_hal.h`）：完整可阅读、结构清晰、零动态内存分配的 C99 固件源码（明确区分已核实寄存器与 `TODO_VERIFY_RM` 占位，并附带可在主机 GCC/Keil/arm-none-eabi-gcc 下进行语法/编译检查的构建说明与 `firmware/Makefile`）。
3. **`docs/bringup_checklist.md`**：首板手焊与调试完整操作手册，必须醒目包含：
   - **推荐手焊顺序**（先矮小阻容 `R1/R2/C1/C2` 与 `D1` → `U1 TSSOP-20` → `SW1` → `BZ1` → 最后焊 `BT1` 电池座，以及中性硅胶点固/硅胶套防松脱指引）；
   - **安全红线（醒目框强调）**：**连接 ST-Link 的 `3.3V` 供电前必须取下一次性 CR1632 纽扣电池，严禁并发供电导致反充损坏！**
   - 限流电源（建议 `3.3V / 20~30 mA` 限流）上电静态/播放预期电流核查表；
   - ST-Link 烧录、擦除、NRST 恢复、以及若 PY32 工具链受阻时切回 `STM32L010F4P6` 的应对步骤；
   - 示波器 BTL 差分波形核查、音色占空比/呼吸留白微调参数表、长按 `0.8~1.2s` 与防死压测试清单。
4. **`docs/handoff/from_kimi_phase5_fw.md`**：固件实现说明、`TODO_VERIFY_RM` 清单与静态检查结果。

请完成上述 4 份文件落盘并在聊天中输出简明摘要（严禁 `git commit/push`，严禁改动 `hardware/`）。
