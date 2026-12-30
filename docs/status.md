# 摩斯声波 · 阶段与门禁状态

2026-12-30 skydive 缺陷修复更新。**已闭环 P0（`Schematic1`↔`PCB1` 网表不一致，`Netlist Error=0`）、锁定并回读保守 DRC 规则（`state=passed / totalCount=0 / failedItems=0`），并修复 `TP1–TP5` 位号挤叠与 `NO BAT ON 3V3` 位置；新版 Gerber/PDF/预览图已重导出。** 仍须人工在 GUI 复核并完成 8 盘热连接特写、丝印规则/3D/1:1 Bottom 打印终检，终检完成前禁止下单。详见 [QA 报告第 8.3 节](qa_report.md)。

| 阶段 | 状态 | 验收范围与待办 |
|---|---|---|
| Phase 0 · G0 | PASS | 工程初始化、通道检查与仓库绑定 |
| Phase 1 · G1 | PASS | 架构、工艺目标和元件选型冻结 |
| Phase 2 · G2 | PASS | 声波、板框与旋律校验 29/29 |
| Phase 3-A · G3-A | PASS | 实时网表 11 网络、43 个逻辑端点（含 11 NC）一致；ERC 0 Error、0 悬空类警告，另有 1 条 GND 网格警告 |
| Phase 3-B · G3-B | PASS | 原理图审查 P0=0，允许进入 PCB 阶段 |
| Phase 4-A | 自动项 PASS | 160 段导线、16 个信号过孔＋5 个缝合孔，飞线 0；详细 DRC `state=passed / totalCount=0 / failedItems=0` |
| Phase 4-B · G4 | **有条件进入人工终检** | **P0=0、P1=6、P2=1**；P0-01、P0-02、P1-03、P2-01、P2-02 已关闭；焊盘／布线／DRC／Gerber／Top 预览／Bottom 预览／PDF 共 7 项自动真实 QA 全绿。总 QA 仍为 `pass=false`（27 条错误记录、26 个 GUI／放行项未解决）；规则回读、8 盘热连接四辐条、极性、courtyard、3D／声孔／1:1 打印仍须人工终检。 |
| Phase 5 · 主机 | PASS | 静态检查 22/22，GCC 彩蛋开、关两种变体各 9/9 |
| Phase 5 · 目标板 | 待验证 | 参考手册适配、目标镜像、烧录恢复及 Stop 电流实测尚未完成 |
| Phase 6 | 文档完成 | [QA 报告](qa_report.md)、[最终 BOM](../output/bom_final_lcsc.csv)、[README](../README.md) 已整理；自动证据齐全不等于制造、烧录或量产放行 |

## Phase 1 完成与独立 QA 验收摘要（2026-12-26）

### 1. 立创候选料号实查
- 通过本地 `lcsc` Skill 实测拉取 44 颗候选物料的真实 `C` 号、MPN、品牌、封装、库存、阶梯单价与官方 PDF 数据手册直链，落盘至 `docs/handoff/lcsc_candidates.json`。

### 2. Kimi Work 桌面端（`K3.1 Pro · 极致思考`）深度架构评审
- 通过用户授权的 `--headed` 模式成功派单（`docs/handoff/to_kimi_phase1.md`），Kimi Work 自动下载全部候选器件官方 PDF 并渲染电池座/微动开关机械图纸进行视觉复核。
- 三份交付件已完整落盘：
  - `docs/handoff/from_kimi_phase1.md`（22.5 KB 深度分析、机械/电气定量核算、P0/P1/P2 风险分级）
  - `docs/design_spec.md`（冻结版产品与工程规格书、TSSOP-20 引脚分配、保守 DFM 规则与安全红线）
  - `docs/bom_draft.csv`（标准 BOM 草案）

### 3. 主控独立 QA 校验结果
- **元件总数**：`9` 颗（符合 `7~9` 颗红线）
- **唯一物料数**：`8` 种（符合 `6~8` 种红线；R1/R2 共用 `470Ω` `C17710`）
- **BOM 预估单价**：`$0.9806 USD/板`（约 ¥7 元/板，不含电池本体/PCB/运费；所有 `C` 号、MPN、单价与 `lcsc_candidates.json` 核对 **0 差异**）
- **封装红线**：**0 违规**（阻容全 `0805`，MCU 为 `TSSOP-20`，无 `0402`/`0201`/`QFN`/`DFN`/`BGA`/`WLCSP`）
- **关键工程发现**：
  - 排除 `CR2032`（座体短边 28.6 mm 超出 24 mm 板宽），采用 `CR1632`（`C2902337` 约 `23.2×15.1×4.0 mm`）；
  - 核算 BTL 2×VBAT 瞬态电流（新电池 3.2 V 下 `100Ω` 达 64 mA、`220Ω` 达 29 mA 均超 PY32 单 IO ±20 mA 极限），选定 `470Ω`（13.62 mA 峰值，保留 6.38 mA 裕量）；
  - 选用 `TSSOP-20`（`PY32F002AF15P6TU` `C5292059`）保留独立 `SWDIO`/`SWCLK`/`NRST`，避免 `SOP-8` 引脚复用导致烧录锁死。

---

## Phase 0 通道实测记录归档（2026-12-26）

- 初始提交 `32672a4` 已推送至 `origin/main`。
- 详尽嘉立创 MCP 能力矩阵见 [jlc_mcp_capabilities.md](handoff/jlc_mcp_capabilities.md)。
