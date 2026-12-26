# 摩斯声波 · 阶段与门禁状态

2026-12-27 更新。**Gate G4 暂缓，禁止使用现有制造包下单。** 详见 [QA 报告第 4 节和第 8.1 节](qa_report.md)。

| 阶段 | 状态 | 验收范围与待办 |
|---|---|---|
| Phase 0 · G0 | PASS | 工程初始化、通道检查与仓库绑定 |
| Phase 1 · G1 | PASS | 架构、工艺目标和元件选型冻结 |
| Phase 2 · G2 | PASS | 声波、板框与旋律校验 29/29 |
| Phase 3-A · G3-A | PASS | ERC 0 错误、0 悬空类警告，另有 68 条图框及网格警告 |
| Phase 3-B · G3-B | PASS | 原理图审查 P0=0，允许进入 PCB 阶段 |
| Phase 4-A | 初版已构建 | 初版飞线为 0，DRC 仍有 1 条网表错误 |
| Phase 4-B · G4 | **HOLD（暂缓）** | P0-01 CLOSED（测试盘至 BT1 卡扣轮廓中心线最小垂直净距 4.237 mm），P1-03 CLOSED（真实焊盘与布线 QA 通过）。P0-02 仍有 1 条 Import Changes，待 GUI 核对网表、规则及实物装配。 |
| Phase 5 · 主机 | PASS | 静态检查 22/22，GCC 彩蛋开、关两种变体各 9/9 |
| Phase 5 · 目标板 | 待验证 | 参考手册适配、目标镜像、烧录恢复及 Stop 电流实测尚未完成 |
| Phase 6 | 文档完成 | [QA 报告](qa_report.md)、[最终 BOM](../output/bom_final_lcsc.csv)、[README](../README.md) 已整理，制造与烧录均未放行 |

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
