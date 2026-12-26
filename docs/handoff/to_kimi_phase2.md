# Phase 2 派单任务：声波矢量化、严格闭合板框、舒缓旋律脚本与叠加预览（Kimi Work 极致思考）

你是「摩斯声波（Morse Wave Mini）」项目的 **重度工程主力与计算几何/脚本工程师**。
Phase 1 架构与 BOM 已获用户全量按默认方案拍板通过（见 `docs/design_spec.md` 与 `docs/bom_draft.csv`）。当前工作区路径保留为 `D:\dsh work\摩斯声波`，所有 Python 脚本请务必使用 **UTF-8 编码** 与 `pathlib.Path` 相对/标准路径处理，确保在含中文与空格的 Windows 路径下 100% 稳定运行。

---

## 一、 必须严格遵守的 Phase 1 冻结约束

1. **外形与挂孔**：
   - 外形：**`42.0 × 24.0 mm`** 圆角矩形（四角圆角 **`R3.0 mm`**），坐标原点 `(0, 0)` 在左下角，`x ∈ [0, 42]`，`y ∈ [0, 24]`。
   - 独立 **NPTH 挂孔**：**`Φ3.2 mm`**，圆心 **`(4.5, 4.5)`**（孔边到左/下板边 FR-4 实体厚度均 ≥ `2.9 mm`）。
   - 挂孔净空：孔边到铜皮 ≥ `1.0 mm`（即圆心半径 `2.6 mm` 内禁止铜皮），孔边到信号线/丝印 ≥ `1.5 mm`（圆心半径 `3.1 mm` 内禁止丝印与走线）。
2. **嘉立创双层喷锡（HASL）工艺红线**：
   - 铜皮最小线宽/线距 ≥ `0.20 mm`（艺术暗纹建议 ≥ `0.25 mm` 更稳妥美观）；铜皮距板边 ≥ `0.50 mm`（高于 0.30 mm 下限）。
   - 丝印最小线宽 ≥ `0.15 mm`（推荐 `0.18–0.25 mm`），微缩文字字高 ≥ `1.0 mm`（推荐 `1.1–1.2 mm`），距板边 ≥ `0.50 mm`。
   - 严禁大面积细密喷锡开窗：正面严格拆分 3 层：
     1. **`TOP_COPPER_DARKWAVE`**：阻焊盖铜暗纹层（绿油覆盖下的暗色立体波纹纹理，不裸露喷锡）；
     2. **`TOP_SILK_MAINWAVE`**：高对比白色丝印主波形层 + 简约摩斯点划 + 克制微缩文字（如 `MORSE WAVE` / 日期或极简坐标占位，支持 CLI 参数一键定制）；
     3. **`ENIG_ACCENTS`**：独立可开关的少量开窗点缀层（仅 3~6 处克制星点/起止标记，默认 HASL 打板可关闭或极简保留，沉金版一键切换启用）。
3. **无外部音频兜底**：
   - 当前 `assets/` 尚无用户自定义 `.wav`；脚本须先确定性生成一段仿真语音包络示例音频 `assets/demo_voice.wav`，再从 `.wav` 走完整声波提取与矢量化流程，同时支持 `--wav <path>`、`--title`、`--subtitle`、`--morse-text` 参数一键替换。
4. **舒缓八音盒旋律与摩斯彩蛋**：
   - 目标节奏：**`72 BPM`**（支持 68–80 BPM 配置），柔和中音区，音符尾部带静音呼吸留白（`gate_ratio ≈ 0.68–0.75`），预留低占空比柔化宏（如 `#define BUZZER_PWM_DUTY_PCT 15`）和摩斯彩蛋开关宏（`#define ENABLE_MORSE_EASTER_EGG 1`）。
   - 曲谱数据严格独立于 **`firmware/melody.h`**，带清晰注释说明如何一键换曲。
5. **Phase 4 嘉立创 MCP 原生绘图桥接友好（极其重要）**：
   - Phase 0 实测确认嘉立创 EDA API 无直接外部 DXF 几何导入接口，但支持通过 JS `invoke` 精确绘制原生 `PCB_PrimitivePolyline` / `PCB_PrimitiveLine` / `PCB_PrimitiveArc` / `PCB_PrimitiveFill` / `PCB_PrimitiveString`。
   - 因此除输出标准 `.dxf` 和 `.svg` 外，请同步导出机器可直接读取的 **`assets/board_outline.json`** 与 **`assets/front_artwork_primitives.json`**（精确到 mm 坐标的线段/折线/圆弧/矩形/文字基元清单），方便 Phase 4 无损直写 PCB！

---

## 二、 请编写并实测运行以下 4 个可复现 Python 脚本

（本机 Python 为 `D:\python\python.exe` 3.14.3，已安装 `numpy`、`scipy`、`ezdxf`、`Pillow`；**未安装 `svgwrite`**，请直接用 Python 标准库 `xml.etree.ElementTree` 或纯文本模板生成规范 SVG，不要依赖未安装的第三方包。）

1. **`scripts/generate_board_outline.py`**
   - 生成严格闭合、无自交、无零长度线段的 `assets/board_outline.dxf`（图层 `BOARD_OUTLINE` 与 `NPTH_HOLES`，单位 mm）及 `assets/board_outline.json`。
   - 外框精确 `42.0 × 24.0 mm`，四角 `R3.0 mm` 平滑圆弧（首尾精确闭合，公差 `< 1e-6 mm`）；挂孔 `Φ3.2 mm` 圆心 `(4.5, 4.5)`。
2. **`scripts/audio_to_wave_vectors.py`**
   - 若未传 `--wav` 或文件不存在，先生成示例音频 `assets/demo_voice.wav`（约 2.5s 语音包络感复合信号）；
   - 读取 `.wav`，计算平滑 RMS 包络并重采样为克制美观的声波竖条/波形序列，合理布局在 `42×24mm` 正面视觉安全区内（避开左侧挂孔 `(4.5, 4.5)` 净空区与板边留白，留出高级呼吸感）；
   - 输出：
     - `assets/front_artwork.svg`（包含独立 `<g id="TOP_COPPER_DARKWAVE">`、`<g id="TOP_SILK_MAINWAVE">`、`<g id="ENIG_ACCENTS">` 以及板框参考组）
     - `assets/front_artwork.dxf`（对应三个命名 DXF 图层 + 参考板框层）
     - `assets/front_artwork_primitives.json`（按层拆分的精确几何基元，单位 mm，供 Phase 4 嘉立创 JS 直接生成图元）
3. **`scripts/generate_melody.py`**
   - 生成 **`firmware/melody.h`**（舒缓八音盒风原创原创/公版经典八音盒风格旋律，约 16–20 秒，72 BPM，柔和音区、含静音呼吸留白、可配置占空比宏、可关闭的极短摩斯电码彩蛋数组，兼容 C99/ARM Cortex-M0+ `const` 存 Flash，不占宝贵 3KB SRAM）；
   - 同时合成一段预览音频 **`output/previews/melody_preview.wav`**（用柔和三角波/低占空比脉冲模拟八音盒听感与节奏呼吸感）。
4. **`scripts/verify_geometry.py`**
   - 独立加载 `assets/board_outline.dxf`、`assets/front_artwork.dxf`、`assets/board_outline.json`、`assets/front_artwork_primitives.json`，执行严格门禁 G2 自动校验：
     - 物理尺寸精确等于 `42.0 × 24.0 mm`（容差 `±0.02 mm`）；
     - 板框严格闭合（端点误差 `< 1e-4 mm`）、无零长度线段、无自交；
     - NPTH 挂孔直径 `3.2 mm`、孔边到板边距离 `≥ 2.9 mm`；
     - 所有铜皮图元线宽 `≥ 0.20 mm`、距板边 `≥ 0.50 mm`、距挂孔圆心 `≥ 2.60 mm`；
     - 所有丝印图元线宽 `≥ 0.15 mm`、字高 `≥ 1.0 mm`、距板边 `≥ 0.50 mm`、距挂孔圆心 `≥ 3.10 mm`；
   - 校验结果输出至 **`docs/handoff/phase2_geom_report.json`**（全部通过返回退出码 `0`，否则非零退出）；
   - 使用 `Pillow` 渲染 3 张高分辨率（≥ 1200 px 宽）真实感叠层预览图到 `output/previews/`：
     - `output/previews/front_hasl_green_preview.png`（绿油 FR-4 + 暗绿盖铜暗纹 + 纯白丝印主波形与微缩字 + NPTH 挂孔 + 尺寸标尺）
     - `output/previews/front_enig_gold_preview.png`（同版面开启 `ENIG_ACCENTS` 沉金开窗点缀层效果对比）
     - `output/previews/mechanical_budget_preview.png`（1:1 背面布局包络核对图：显示 `42×24mm` 外框、`Φ3.2mm` 挂孔净空圈、以及 `MY-1632-03`、`FUET-1230`、`PY32F002A TSSOP-20`、`TS3425BA`、`KT-0805Y`、`0805` 阻容与 `SWD` 5 焊盘的建议安全排布，提前为 Phase 4 消除碰撞隐患！）

---

## 三、 输出与交付契约

1. 依次运行上述 4 个脚本并确保全部以退出码 `0` 通过（严禁跳过实测）。
2. 将执行日志、参数说明、美学设计说明与一键替换 `.wav` / `melody.h` 操作简报写入 **`docs/handoff/from_kimi_phase2.md`**。
3. **严禁执行 `git commit` / `git push`**，也不要修改用户已打开的嘉立创 EDA 窗口。完成后在聊天中简明汇报落盘文件清单与 `verify_geometry.py` 实测结果。
