# 摩斯声波（Morse Wave Mini）

一款用 CR1632 供电的 PCB 钥匙扣。正面用覆绿油的铜暗纹和白色丝印呈现自定义声波。设计为长按 1 秒播放 Flash 中的旋律，双 IO 以 BTL 方式驱动无源压电蜂鸣器，背面配黄色微光 LED，可选摩斯彩蛋。

> **NO BAT ON 3V3**。TP1 与电池正极直连，无防反充隔离。接 ST-Link 3.3 V 或台式电源前必须取下 CR1632。装回电池前断开所有外部供电并确认 VCC 已掉电。任何时候只用一路电源。

**2026-12-30 skydive 缺陷修复完成（P0=0；规则已锁定回读；DRC 0 Error / passed，Netlist Error=0，飞线 0）。** 已修复 `Schematic1` 缺失的 32 条导线/标签与 11 个 NC（`mismatchCount=0`、`ERC Error=0`），锁定保守 DRC 规则（信号 `0.20/0.25 mm`、`VCC/GND` `0.40 mm`、过孔 `0.60/0.30 mm`、板边 `0.30 mm`、Track-Track `0.20 mm`、热焊盘 `4×90°/0.25 mm`），隐藏挤叠的 `TP1–TP5` 位号并将 `NO BAT ON 3V3` 移至 `(17.8, 5.30 mm)`、`3V3..RST` 移至 `(15.1..23.1, 3.60 mm)`。新版 Gerber ZIP/PDF/预览图已重新导出并更新哈希（旧哈希作废）。当前仍须人工 GUI 复核（确认导入无差异、丝印规则与 `R2` 位号边缘、8 盘四辐条特写、3D 模型遮挡及 1:1 Bottom 打印）；终检完成前禁止下单。详见 [QA 报告第 8.3 节](docs/qa_report.md)。固件仅通过主机验证，详见[阶段状态](docs/status.md)和[首板调试清单](docs/bringup_checklist.md)。

## 冻结规格与单板 BOM

42 × 24 mm，四角 R3，挂孔 Φ3.2 mm（NPTH）。目标工艺为双层 FR-4、1.6 mm 板厚、1 oz 铜厚、绿油白字、喷锡（HASL）和过孔盖油。9 颗元件全部贴在背面，TP1～TP5 为裸露测试盘。

| 位号 | 型号 | LCSC | 数量 | 小计（USD） |
|---|---|---|---:|---:|
| U1 | PY32F002AF15P6TU | C5292059 | 1 | 0.2130 |
| BZ1 | FUET-1230 | C391037 | 1 | 0.4885 |
| BT1 | MY-1632-03 | C2902337 | 1 | 0.1402 |
| SW1 | TS3425BA | C2681476 | 1 | 0.0305 |
| D1 | KT-0805Y | C2296 | 1 | 0.0147 |
| R1,R2 | 0805W8F4700T5E | C17710 | 2 | 0.0056 |
| C1 | CC0805KRX7R9BB104 | C49678 | 1 | 0.0189 |
| C2 | CL21A106KAYNNNE | C15850 | 1 | 0.0692 |
| **合计** | **8 种物料** | | **9** | **0.9806** |

[最终 BOM](output/bom_final_lcsc.csv) 按 2026-12-26 冻结单价估算，不含电池、PCB、贴片、运费和税费。采购前请复核现价。

## 仓库结构

- `assets/` — 原始语音素材（`.wav` 等）及中间矢量资产
- `scripts/` — 音频转矢量声波 SVG/DXF、板框生成、旋律转 C 数组与几何校验脚本
- `hardware/` — 嘉立创EDA专业版代码绘图源码与工程配置
- `firmware/` — 极简 MCU 固件源码（独立 `melody.h` 方便一键换曲）
- `docs/` — 架构规格、BOM 与规格、QA 报告、进度日志（`status.md`）与多代理交接记录（`handoff/`）
- `output/gerber/` — 仅供审查的 Gerber 与钻孔文件包
- `output/previews/` — 声波/板框叠层及 PCB 正反面预览图

## 一分钟自定义声波与旋律

在仓库根目录运行以下命令，Python 环境需安装 NumPy、SciPy、Pillow 和 ezdxf。

**替换正面声波**。将自己的 PCM WAV 保存为 `assets/custom.wav`。确认文件存在，路径错误时脚本会回退到演示音频。

```powershell
python scripts/audio_to_wave_vectors.py --wav assets/custom.wav --title "MORSE WAVE" --subtitle "72 BPM / MINI" --morse-text "MW"
python scripts/generate_board_outline.py
python scripts/verify_geometry.py
```

在 `assets/front_artwork.svg` 和 `output/previews/` 查看结果。更换图案后须重新构建 PCB、检查 DRC 并导出制造文件。

**替换播放旋律**。编辑 `assets/melody_score.json` 中的音符、拍数、`bpm` 和 `gate_ratio`。若修改速度，同步更新上面的副标题。

```powershell
python scripts/generate_melody.py --score assets/melody_score.json --egg-text "MW"
python scripts/verify_geometry.py
```

试听文件为 `output/previews/melody_preview.wav`，固件数据为 `firmware/melody.h`。这些命令不会生成可烧录镜像。
