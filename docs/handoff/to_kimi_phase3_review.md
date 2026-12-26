# Phase 3-B 派单任务：真实原理图红队评审（Gate G3-B）+ Phase 4-A PCB 构图脚本准备（Kimi Work 极致思考）

Codex CLI 已通过 `easyeda` MCP 在新建独立工程 **`morse-wave-mini`**（`projectUuid: 870dbc7b710447098ba4cbff68b8d7ea`）中完成真实原理图构建与 ERC 检查，并已通过 `hardware/run_schematic_verify.py --result` 独立核验（退出码 `0`，**0 ERC Errors**，**0 悬空引脚警告**，43 引脚 / 11 网络 100% 匹配真值网表，9 颗/8 种 BOM 100% 一致）。

请你作为 **红队评审员与资深 DFM/PCB 架构师**，完成以下两项高价值重任务（严禁修改用户打开的 `摩斯声波` 窗口，严禁调用下单接口，严禁 `git commit/push`）：

---

## 任务一：Gate G3-B 真实原理图独立红队评审 -> `docs/handoff/from_kimi_phase3_review.md`

请直接审查本次真实产出的全部一手证据：
- `hardware/schematic_build_result.json`（真实导出的网表、ERC 原始数组、库器件引脚几何与极性实测证据、BOM CSV）
- `hardware/schematic_real_qa_report.json`（独立 QA 核验结果）
- `output/previews/schematic_preview.png`（请务必实际查看该原理图渲染图！）
- `hardware/build_schematic.js`（Codex 本轮修复后的最终源码）
- `docs/bom_draft.csv`、`docs/design_spec.md`

必须逐项覆盖以下 **9 项红队审查维度**（输出 Markdown 对比/核查表 + 风险分级 `P0 阻断 / P1 重要 / P2 建议` + 明确放行结论）：
1. **纽扣电池压降与复位风险**（CR1632 + 10uF `C2` + 100nF `C1` + PY32 1.7V 下限）
2. **BTL 压电驱动电气安全与 IO 限流**（PA0/PA1 + R2=470Ω + FUET-1230 16nF，复核实测库符号引脚连接）
3. **ST-Link / SWD 烧录与脱机启动**（PA13-SWD、PA14-SWC、PF2-NRST、PB6/PF4-BOOT0 悬空+NC 对启动模式有无风险？是否需核查内部下拉！）
4. **一次性纽扣电池反充安全隐患（最高红线）**（核查原理图文字警告 `NO BAT ON 3V3` 与 TP1..TP5 拓扑）
5. **TSSOP-20 引脚绑定/复用冲突复核**（对照实测立创库 `C5292059` 符号的真实 20 脚定义）
6. **休眠静态漏电流风险**（SW1 内部上拉 + LED 关闭 + BTL 双脚同电平 + 11 个 NC 未用脚）
7. **防误触按键电路**（核查实测 `TS3425BA` 1–2 / 3–4 接法与原理图网表一致性）
8. **LED 限流与极性**（核查实测 `KT-0805Y` 1=A / 2=K 与 `R1=470Ω` 连接）
9. **ERC 68 条非致命版面警告分析**（46 条 `OBJECTOUTSIDESHEET` + 22 条 `NETOBJECTONGRID` — 明确判定是否影响电气/网表/转 PCB，以及是否值得顺手收拢进 A4 图框内或直接放行进 Phase 4）

---

## 任务二：Phase 4-A 编写嘉立创代码绘 PCB 脚本与机械 DRC 校验器 -> `hardware/build_pcb.js` & `hardware/run_pcb_verify.py`

若任务一红队评审确认 **无 P0 电气阻断项**，请紧接着读取：
- `docs/handoff/jlc_pcb_api_ref.txt`（刚从本机 `lceda-pro 4.1.126` 导出的权威 PCB API 清单；可按需只读运行 `lceda-pro doc api --class-name <Name> --method-name <Method>` 核对精确参数，**严禁猜测参数**！）
- `assets/board_outline.json`（精确 `42×24mm` R3 圆角闭合轮廓 + `(4.5, 4.5)` `Φ3.2mm` NPTH 挂孔）
- `assets/front_artwork_primitives.json`（精确 3 层正面艺术图元：`TOP_COPPER_DARKWAVE`、`TOP_SILK_MAINWAVE`、`ENIG_ACCENTS`）
- `output/previews/mechanical_budget_preview.png` 与 `docs/handoff/phase2_geom_report.json`（已验证 0 碰撞的背面分区坐标）

编写以下 2 个文件（同样采用**非目标工程 `morse-wave-mini` 立即 SAFE_ABORT** 的强护栏，绝不触碰用户 `摩斯声波` 窗口，绝不调用下单 API）：
1. **`hardware/build_pcb.js`**：
   - 在目标工程 `morse-wave-mini`（`projectUuid: 870dbc7b710447098ba4cbff68b8d7ea`）的 `PCB1` 中执行（先将原理图网表同步/导入 PCB，或按实测 `lceda-pro` API 将器件放置到 Bottom Layer）：
     - 精确绘制 `42×24mm` R3 闭合板框（`BoardOutLine` 层）与 `(4.5, 4.5)` `Φ3.2mm` **独立非金属化安装孔 NPTH**（孔边绝不走信号线，铜皮净空 ≥1.0mm，信号净空 ≥1.5mm）；
     - 全部 9 颗 SMD 实体元件 + 5 个 SWD 裸露测试盘（`TP1..TP5`，背面靠内 2.0mm 间距）严格放置于 **Bottom Layer（背面）**，保留充足手焊烙铁空间、电池插拔路径，C1 紧贴 U1 电源脚，C2 靠近电源入口；
     - 在背面空白区添加丝印：`NO BAT ON 3V3`、SWD 标签（`3V3/GND/DIO/CLK/RST`）、电池极性、U1 1 脚标记，以及客编 **`JLCJLCJLCJLC`** 放背面不显眼空白处；
     - 按 `assets/front_artwork_primitives.json` 在 **Top Layer（正面）** 精确写入三层艺术图元：
       - `TOP_COPPER_DARKWAVE` -> Top Layer 铜皮（被阻焊覆盖形成暗纹，不加开窗！）
       - `TOP_SILK_MAINWAVE` -> Top Silkscreen 白色主波形 + 摩斯点划 + `MORSE WAVE` / `72 BPM / MINI`
       - `ENIG_ACCENTS` -> 默认 HASL 模式由参数 `enableEnigAccents = false` 控制关闭（一键置 `true` 即输出 Top SolderMask 开窗 + 铜点缀，方便切沉金版！）
     - 覆写保守免费打板 DRC 规则（信号 ≥0.20mm 线宽/间距、电源 0.40mm、过孔 0.6/0.3mm、板边铜净空 ≥0.30mm、丝印 ≥0.15mm）；
     - 完成全网无冲突布线（或按 `PCB_PrimitiveLine` / `PCB_PrimitiveVia` 显式正交布线，严禁在 NPTH 孔边走线）、Bottom/Top 合理 GND 铺铜（**强制十字散热花焊盘 Thermal Relief**，正面避开视觉主波形暗纹干扰区）、地孔缝合、清理孤岛；
     - 执行 `eda.pcb_Drc.checkDetailed(...)` / `check(...)`，导出完整 DRC 报告、制造 Gerber 压缩包（base64）、PCB PDF（base64）及正反面预览渲染图（base64）！
   - 若实查 `lceda-pro 4.1.126` 某些 PCB API 存在限制（如某些图形/花焊盘/铺铜属性无法通过 JS 100% 精调），严禁乱凑坐标，在脚本注释与 `docs/handoff/from_kimi_phase4_build.md` 中如实列出精确的 GUI 接管坐标清单。
2. **`hardware/run_pcb_verify.py`**：
   - 支持 `--self-test`（静态语法 + 坐标碰撞/净空预检 + 无禁用 API 检查）和 `--result hardware/pcb_build_result.json`（解析真实 DRC 报告、解码落盘 `output/gerber/morse-wave-mini-gerber.zip`、核查 Gerber 压缩包内含顶底层铜/阻焊/丝印/板框/钻孔文件、解码落盘 `output/previews/pcb_top_preview.png` 和 `pcb_bottom_preview.png`）。

完成后将 Phase 4-A 实现说明与 API 核查记录写入 **`docs/handoff/from_kimi_phase4_build.md`**。严禁 `git commit/push`。
