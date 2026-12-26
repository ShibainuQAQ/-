# 摩斯声波（Morse Wave Mini）

极简迷你、适配嘉立创双层喷锡免费打板、低成本、易手工焊接的定制 PCB 钥匙扣（舒缓八音盒旋律 + 可选摩斯彩蛋 + 正面矢量声波艺术层）。

## 仓库结构

- `assets/` — 原始语音素材（`.wav` 等）及中间矢量资产
- `scripts/` — 音频转矢量声波 SVG/DXF、板框生成、旋律转 C 数组与几何校验脚本
- `hardware/` — 嘉立创EDA专业版代码绘图源码与工程配置
- `firmware/` — 极简 MCU 固件源码（独立 `melody.h` 方便一键换曲）
- `docs/` — 架构规格、BOM 草案、QA 报告、进度日志（`status.md`）与多代理交接记录（`handoff/`）
- `output/gerber/` — 最终制板 Gerber 与钻孔文件包
- `output/previews/` — 声波/板框叠层及 PCB 正反面预览图

## 当前状态

请查看 [docs/status.md](docs/status.md) 了解各阶段门禁（G0~G4 / Phase 5~6）的实时状态与同步记录。
