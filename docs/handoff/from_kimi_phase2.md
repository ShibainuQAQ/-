# Morse Wave Mini — Phase 2 完成汇报

日期：2026-12-26  
状态：**G2 自动门禁通过，29/29 checks PASS；等待 Phase 4 原生 PCB 绘制与实图复核**

## 1. 交付结论

已编写并按顺序实际运行以下 4 个 Python 脚本，最终连续复跑全部返回退出码 `0`：

1. `scripts/generate_board_outline.py`
2. `scripts/audio_to_wave_vectors.py`
3. `scripts/generate_melody.py`
4. `scripts/verify_geometry.py`

已生成严格闭合的 42 × 24 mm / R3 mm 板框、Φ3.2 mm NPTH 挂孔、音频驱动的三层正面艺术 DXF/SVG/JSON、20 秒旋律 C 数据与 WAV、三张 2460 × 1580 px 叠层预览，以及独立回读校验报告。

未执行 `git commit` 或 `git push`，未打开、控制或修改用户的嘉立创 EDA 窗口。

## 2. 运行环境与最终执行方式

实际使用任务指定环境：

```text
Python  D:\python\python.exe 3.14.3
numpy   2.5.3
scipy   1.18.1
Pillow  12.3.0
ezdxf   1.4.4
```

所有脚本均为 UTF-8，使用 `pathlib.Path` 和基于 `__file__` 的项目根目录，实测可在含中文与空格的 `D:\dsh work\摩斯声波` 下运行。SVG 使用标准库 `xml.etree.ElementTree`，未引入 `svgwrite`。

Git Bash 最终连续复跑命令：

```bash
set -euo pipefail
"D:\python\python.exe" "scripts/generate_board_outline.py"
"D:\python\python.exe" "scripts/audio_to_wave_vectors.py"
"D:\python\python.exe" "scripts/generate_melody.py"
"D:\python\python.exe" "scripts/verify_geometry.py"
```

四个 Python 文件另经 `python -m py_compile` 语法检查通过。自定义 WAV/文字和 JSON 换曲参数也已输出到 `.phase2_work/cli_test/` 做隔离冒烟测试，未覆盖默认交付物。

## 3. 最终执行日志摘要

### 3.1 板框

```text
[OK] contour: 42.000 x 24.000 mm, R3.000 mm
[OK] 8 ordered non-zero segments, closure error < 1e-9 mm
[OK] NPTH: diameter 3.200 mm at (4.5, 4.5)
exit code = 0
```

外框由 4 条直线和 4 段真实 90° 圆弧按顺序组成。DXF 图层为 `BOARD_OUTLINE`、`NPTH_HOLES`，单位 mm；JSON 保留线/圆弧类型、圆心、半径、起止角和孔属性，便于 Phase 4 原生创建图元。

### 3.2 音频与三层艺术

```text
[OK] WAV: assets/demo_voice.wav (2.500 s, 24000 Hz)
[OK] RMS envelope: 248 frames -> 48 bars
[OK] TOP_COPPER_DARKWAVE: 48 primitives
[OK] TOP_SILK_MAINWAVE: 9 primitives
[OK] ENIG_ACCENTS: 4 primitives
exit code = 0
```

无外部 WAV 时，脚本以固定随机种子生成 2.500 s 仿真语音包络复合信号。读取 WAV 后采用 25 ms RMS 窗、10 ms hop、奇数 Hann 平滑核、95 百分位归一化和 0.72 次幂视觉压缩，最终重采样为 48 条声波竖纹。

三层 SVG 组、DXF 图层和 JSON key 完全一致：

| 层 | 内容 | 默认 HASL 显示 |
|---|---|---|
| `TOP_COPPER_DARKWAVE` | 48 条 0.25 mm 宽阻焊盖铜暗纹 | 开启 |
| `TOP_SILK_MAINWAVE` | 双包络主波形、`MORSE WAVE`、`72 BPM / MINI`、`MW` 点划 | 开启 |
| `ENIG_ACCENTS` | 4 处小型菱形开窗点缀 | **关闭** |
| `BOARD_REFERENCE` / `*_REF` | 板框与挂孔参考 | 仅参考 |

坐标原点为左下角，+X 向右、+Y 向上，单位 mm。SVG 显示时转换为 SVG 的向下 Y 坐标，DXF/JSON 保持工程坐标不变。

### 3.3 旋律

```text
[OK] score: Morse Wave Mini — original; 6 phrases / 36 notes
[OK] tempo: 72 BPM; gate ratio: 0.71; total: 20.000 s
[OK] Morse egg: 'MW'; 9 pulses / 1.330 s
[OK] WAV preview: 24000 Hz mono PCM16
[OK] final RMS 0.225818
exit code = 0
```

默认原创曲谱共 6 个乐句、24 拍、36 个音符。时长使用累计拍数取整，避免逐音符取整累积误差，最终总时长精确为 **20,000 ms（20.000 s）**。

`firmware/melody.h` 包含：

```c
#define MELODY_BPM 72u
#define MELODY_GATE_RATIO_PERCENT 71u
#define MELODY_TOTAL_DURATION_MS 20000u
#define MELODY_NOTE_COUNT 36u
#define BUZZER_PWM_DUTY_PCT 15u
#define ENABLE_MORSE_EASTER_EGG 1u
```

`g_melody_notes[]` 为 `static const` C99 数组，每项含频率、完整音符时值和实际发声时长；`g_morse_easter_egg[]` 受 `#if ENABLE_MORSE_EASTER_EGG` 控制。数组按 Flash/rodata 设计，不在运行时堆叠到 3 KB SRAM；最终链接 map 中的落区仍需固件阶段确认。

预览 WAV 使用正弦占主导的柔和三角波、少量低占空比脉冲成分、攻击/衰减/释放包络。它只是听感与节奏参考，不代表 FUET-1230 在 CR1632/BTL 下的真实频响和声压。

### 3.4 G2 验证与预览

`verify_geometry.py` 独立重新加载两份 DXF 和两份 JSON，不依赖生成脚本的内存对象。最终日志：

```text
[PASS] G2 overall: 29 checks
[OK] report: docs/handoff/phase2_geom_report.json
[OK] preview: front_hasl_green_preview.png
[OK] preview: front_enig_gold_preview.png
[OK] preview: mechanical_budget_preview.png
exit code = 0
```

完整逐条结果、输入 SHA-256、包络坐标测量和预览尺寸见 `docs/handoff/phase2_geom_report.json`。执行日志另存于 `output/logs/phase2_01_board.log` 至 `phase2_04_verify.log`。

## 4. G2 实测数据

| 检查项 | 实测结果 | 门槛 |
|---|---:|---:|
| DXF 外形 | 42.000 × 24.000 mm | 42 × 24 mm，±0.02 mm |
| 板框最大闭合误差 | 8.882 × 10⁻¹⁶ mm | < 1 × 10⁻⁴ mm |
| 零长度图元 / 自交 | 0 / 0 | 0 / 0 |
| 圆弧 | 4 × R3.000 mm，90° | R3 mm |
| NPTH | Φ3.200 mm，(4.5, 4.5) | Φ3.2 mm，指定圆心 |
| 孔边到左/下板边 FR-4 | 2.900 mm | ≥ 2.900 mm |
| DXF ↔ JSON 板框最大差 | 0.000000 mm | < 0.000001 mm |
| DXF ↔ JSON 艺术最大差 | 0.000000 mm | < 0.000001 mm |
| 铜皮最小线宽 | 0.200 mm | ≥ 0.200 mm |
| 铜皮最小间距 | 0.337234 mm | ≥ 0.200 mm |
| 铜皮最小板边净空 | 2.160 mm | ≥ 0.500 mm |
| 铜皮最小挂孔圆心净空 | 5.369698 mm | ≥ 2.600 mm |
| 丝印最小线宽 | 0.180 mm | ≥ 0.150 mm |
| 丝印最小字高 | 1.000 mm | ≥ 1.000 mm |
| 丝印最小板边净空 | 1.350 mm | ≥ 0.500 mm |
| 丝印最小挂孔圆心净空 | 6.600187 mm | ≥ 3.100 mm |
| ENIG 点缀数量 | 4 | 3～6，默认关闭 |
| 背面包络重叠 | 0 | 0 |
| 背面包络最小板边净空 | 0.564841 mm | ≥ 0.500 mm |
| 背面元件最小孔边净空 | 2.100 mm | ≥ 2.000 mm |
| 三张预览分辨率 | 2460 × 1580 px | 宽 ≥ 1200 px |
| 旋律 WAV | 20.000 s，mono PCM16，24 kHz | 16～20 s 目标范围 |

自交检查对圆弧采用不大于约 0.04 mm 弦长的自适应细分；闭合、尺寸、圆弧半径和 DXF/JSON 一致性另用原始线/圆弧参数检查，不只依赖渲染图。

## 5. 三张预览与美学说明

### HASL 绿色正面

![HASL 绿色正面](../../output/previews/front_hasl_green_preview.png)

### ENIG 金色点缀对比

![ENIG 金色点缀](../../output/previews/front_enig_gold_preview.png)

### 背面机械预算

![背面机械预算](../../output/previews/mechanical_budget_preview.png)

构图把主视觉放在挂孔右侧，保留左下机械与视觉呼吸区。盖铜竖纹表现语音节奏，白色上下包络提供远距离主轮廓；标题、摩斯点划和副标题分别占据上、中下、底部，不追求密集填满。HASL 默认不显示四处 ENIG 开窗点缀；金色预览仅表示独立层启用后的效果。

三张预览均已实际回读检查。挂孔使用非金属质感表现，避免把 NPTH 误读成金属化环。

## 6. 背面建议包络坐标

以下为 `verify_geometry.py` 中实际参与碰撞计算的矩形，均为左下角原点的 `[xmin, ymin, xmax, ymax]`，单位 mm：

| 位号 | 包络坐标 | 说明 |
|---|---|---|
| BT1 / MY-1632-03 | `[2.20, 8.20, 25.70, 23.30]` | 23.5 × 15.1 mm；长度含 23.2 ±0.3 mm 公差 |
| BZ1 / FUET-1230 | `[27.80, 10.00, 39.80, 22.00]` | 12 × 12 mm 包络 |
| U1 / PY32F002A | `[28.00, 0.65, 34.50, 7.05]` | TSSOP-20 含引脚总包络 6.5 × 6.4 mm |
| SW1 / TS3425BA | `[35.90, 0.90, 40.10, 4.10]` | 已避开右下 R3 圆角 |
| D1 / KT-0805Y | `[36.40, 5.20, 38.40, 6.45]` | 0805 包络 |
| R1 / 470 Ω | `[9.00, 1.20, 11.00, 2.45]` | 0805 包络 |
| R2 / 470 Ω | `[12.00, 1.20, 14.00, 2.45]` | 0805 包络 |
| C1 / 100 nF | `[15.00, 1.20, 17.00, 2.45]` | 0805 包络 |
| C2 / 10 µF | `[18.00, 1.20, 20.00, 2.45]` | 0805 包络 |
| SWD 五盘 | `x=14.5+2i，y=6.0～7.5，i=0…4` | 单盘 1.2 × 1.5 mm，2.0 mm 间距 |

机械初检曾发现 SW1 在右下圆角处仅 0.494007 mm，小于 0.500 mm；已将 SW1 内移并重新运行，最终整板最小值变为 0.564841 mm，没有放宽阈值。

**这些矩形不是最终生产 footprint。** BT1 的 0.565 mm 圆角余量仍偏紧，Phase 4 必须叠加原厂焊盘、装配 courtyard、电池插拔轨迹、蜂鸣器声孔和弹片活动区复验；不能把本次包络 PASS 当作实物装配放行。

## 7. 一键替换说明

### 7.1 替换 WAV 与正面文字

把自定义 PCM WAV 放入 `assets/`，例如 `assets/my voice.wav`，然后运行：

```bash
"D:\python\python.exe" "scripts/audio_to_wave_vectors.py" \
  --wav "assets/my voice.wav" \
  --title "MORSE WAVE" \
  --subtitle "FOR YOU / 2026" \
  --morse-text "MW"
"D:\python\python.exe" "scripts/verify_geometry.py"
```

- 支持 8/16/32-bit PCM，单声道或多声道；多声道先混为单声道。
- 不传 `--wav` 或所传文件不存在时，会明确警告并回退到确定性 `assets/demo_voice.wav`。
- 摩斯支持 A–Z、0–9 和空格；过长点划会在生成阶段报错，不静默越界。
- 自定义文字后必须重跑 `verify_geometry.py`，让板边、挂孔和字高门禁重新判定。
- 若改变 BPM，请同步修改 `--subtitle`；音频脚本不会自行读取旋律头文件。

### 7.2 一键换曲

1. 编辑 `assets/melody_score.json` 中的 `title`、`bpm`、`gate_ratio` 和各乐句 `[音符, 拍数]`。
2. 运行：

```bash
"D:\python\python.exe" "scripts/generate_melody.py" \
  --score "assets/melody_score.json" \
  --egg-text "MW"
"D:\python\python.exe" "scripts/verify_geometry.py"
```

音符支持字母、八度、升降号及 `REST`。默认限制 BPM 为 68～80、`gate_ratio` 为 0.68～0.75。也可用 `--bpm 72 --gate-ratio 0.71` 临时覆盖 JSON。头文件由脚本重建，不需要手改 C 数组。

固件播放时只在 `gate_ms` 内启动 PWM，剩余时值静音；停止和进入 Stop 前必须让两个 BTL 引脚同电平。将 `ENABLE_MORSE_EASTER_EGG` 改为 `0` 可在编译期排除彩蛋数组。

## 8. Phase 4 原生绘图桥接约定

| Phase 2 输入 | Phase 4 建议映射 |
|---|---|
| `board_outline.json / outer_contour` | 原生 line + arc，保持顺序、R3 和闭合关系 |
| `npth_holes` | 真正 NPTH/钻孔对象，不能只画普通铜圆 |
| `TOP_COPPER_DARKWAVE` | Top Copper 原生 polyline，阻焊覆盖，不生成开窗 |
| `TOP_SILK_MAINWAVE` | Top Silkscreen 原生 polyline + string，保持 mm 坐标和字高 |
| `ENIG_ACCENTS` | 独立层/组，HASL 默认跳过；ENIG 时同步处理铜与阻焊开窗 |
| 参考层 `*_REF` | 仅核对，不重复生成生产板框/孔 |

JSON 已保留每个 polyline 的点列、线宽、闭合状态和文字锚点。Phase 4 写图后仍须回读实际 PCB 图元，检查文字字体宽度、圆弧方向、层归属、NPTH 属性以及阻焊开窗，不能仅凭 JSON 校验替代 EDA 内 DRC。

## 9. 文件清单

### 脚本

- `scripts/generate_board_outline.py`
- `scripts/audio_to_wave_vectors.py`
- `scripts/generate_melody.py`
- `scripts/verify_geometry.py`

### 矢量与数据资产

- `assets/board_outline.dxf`
- `assets/board_outline.json`
- `assets/demo_voice.wav`
- `assets/front_artwork.svg`
- `assets/front_artwork.dxf`
- `assets/front_artwork_primitives.json`
- `assets/melody_score.json`

### 固件与预览

- `firmware/melody.h`
- `output/previews/melody_preview.wav`
- `output/previews/front_hasl_green_preview.png`
- `output/previews/front_enig_gold_preview.png`
- `output/previews/mechanical_budget_preview.png`

### 报告与日志

- `docs/handoff/phase2_geom_report.json`
- `docs/handoff/from_kimi_phase2.md`
- `output/logs/phase2_01_board.log`
- `output/logs/phase2_02_audio_vectors.log`
- `output/logs/phase2_03_melody.log`
- `output/logs/phase2_04_verify.log`

## 10. 后续阻断项

1. Phase 4 在嘉立创 EDA 中生成原生对象后，必须重新做层映射、字体、NPTH、板框闭合和 DRC 校验。
2. BT1 圆角余量、插拔轨迹、弹片活动区、BZ1 声孔禁布区与真实 footprint courtyard 未在本轮完全释放。
3. `melody_preview.wav` 只是合成参考；实际压电音色、声压、IO 电流和电池压降仍须样机实测。
4. `melody.h` 已生成 C99 `static const` 数据，但本机没有可用 GCC，本轮未声称完成嵌入式编译或链接 map 验证。
