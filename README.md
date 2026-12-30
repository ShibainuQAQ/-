# 摩斯声波（Morse Wave Mini）

一款用 CR1632 供电的 PCB 钥匙扣。正面用覆绿油的铜暗纹和白色丝印呈现自定义声波。设计为长按 1 秒播放 Flash 中的旋律，双 IO 以 BTL 方式驱动无源压电蜂鸣器，背面配黄色微光 LED，可选摩斯彩蛋。

> **NO BAT ON 3V3**。TP1 与电池正极直连，无防反充隔离。接 ST-Link 3.3 V 或台式电源前必须取下 CR1632。装回电池前断开所有外部供电并确认 VCC 已掉电。任何时候只用一路电源。

**P0=0、P1=6、P2=1；DRC 0 Error（passed），飞线 0；7 项自动真实 QA 全绿，但总 QA 仍为 `pass=false`。** BT1 卡扣轮廓中心线至测试盘最高铜边的最小名义纵向间隔为 **4.237 mm**（不等于实体 3D 公差净距），双面 PCB 预览均为 **1881×1203**。当前仅有条件进入**下单前人工 GUI 3 分钟终检**，并非自动放行：仍须核对规则回读、8 个 GND 盘四辐条热连接、极性／安全丝印、courtyard、3D、声孔及 1:1 Bottom 打印；任何修改都须重跑 DRC／QA、重新导出并复核哈希。终检完成前禁止下单，现有 Gerber 和 PDF 仅供审查。详见 [QA 报告第 4 节清单及第 8.2 节终版复核](docs/qa_report.md)。固件仅通过主机验证，详见[阶段状态](docs/status.md)和[首板调试清单](docs/bringup_checklist.md)。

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
