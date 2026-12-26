# Phase 4-A 派单任务：嘉立创EDA专业版代码绘 PCB 脚本与机械/DRC 校验器（Kimi Work 极致思考）

你是「摩斯声波（Morse Wave Mini）」项目的 **硬件主力与 PCB DFM 架构师**。
Phase 1~3 与 Phase 5 均已通过验收并归档：
- 原理图已实跑构建于新建独立云工程 **`morse-wave-mini`**（`projectUuid: "870dbc7b710447098ba4cbff68b8d7ea"`），**0 ERC Error / 0 悬空引脚**，Gate G3-B 红队评审已确认 `P0=0` 通过（见 `docs/handoff/from_kimi_phase3_review.md`）。

现在请在本独立新会话中专心完成 **Phase 4-A**：编写可直接通过 `lceda-pro invoke` 执行的 **`hardware/build_pcb.js`** 与本地/实跑 QA 校验器 **`hardware/run_pcb_verify.py`**，随后交由 Codex CLI + `easyeda` MCP 在工程 `870dbc7b710447098ba4cbff68b8d7ea` 的 `PCB1` 中真实执行并导出 DRC、Gerber 与正反面预览图。

---

## 一、 必读输入文件

1. `docs/design_spec.md`（冻结工艺规则、布局约束与安全红线）
2. `docs/handoff/from_kimi_phase3_review.md`（G3-B 红队强制输入清单）
3. `docs/handoff/jlc_pcb_api_ref.txt`（本机 `JLCEDA Pro 4.1.126` 导出的权威 PCB API 参考；如需查具体入参可只读运行 `"C:/111/eda/lceda-pro/lceda-pro.exe" doc api --class-name <Name> --method-name <Method> | Out-String`，**严禁猜测参数**！）
4. `assets/board_outline.json`（精确 `42.0 × 24.0 mm` R3 圆角闭合板框 + `(4.5, 4.5)` `Φ3.2 mm` NPTH 挂孔）
5. `assets/front_artwork_primitives.json`（正面三层矢量图元：`TOP_COPPER_DARKWAVE` 48 条暗纹、`TOP_SILK_MAINWAVE` 9 组主波形/摩斯/文字、`ENIG_ACCENTS` 4 处可开关点缀）
6. `hardware/schematic_netlist_spec.json` 与 `hardware/schematic_build_result.json`（14 个器件与 11 个网络的真实真值）

---

## 二、 硬约束与安全护栏

1. **严禁触碰用户当前打开的 `摩斯声波` 窗口/工程！** 脚本前部必须强制核验 `projectUuid === "870dbc7b710447098ba4cbff68b8d7ea"` 且 `isTargetProject(current)`（支持 `shiba-inuqaq/morse-wave-mini` / `friendlyName === "morse-wave-mini"`），非目标工程立即 `SAFE_ABORT`！
2. **严禁调用任何下单/支付 API**（`placePcbOrder`、`placeComponentsOrder` 等）。
3. **严禁操作打开的 EDA 窗口，严禁执行 `git commit/push`**。
4. **单位换算精确**：务必核查 `lceda-pro 4.1.126` PCB API 坐标单位（`mil` vs `mm`，嘉立创 Pro PCB API 内部常用 `mil`，`1 mm = 39.37007874 mil` — 请用 `doc api` 核实确认，绝不盲猜单位！）。

---

## 三、 `hardware/build_pcb.js` 必须完成的核心内容

1. **打开/定位目标工程与 `PCB1`**：
   - 打开 `projectUuid = __CLI__.args.projectUuid || "870dbc7b710447098ba4cbff68b8d7ea"`，定位其 `PCB1` 文档并等待就绪（`DMT_EditorControl.openDocument` + `waitForDocumentReady`）。
   - 将已建好的原理图 `Schematic1` 导入/更新至 `PCB1`（若 `lceda-pro` 提供 `pcb_Document.importChangesFromSchematic` 等公开 API 则直接调用；若无公开自动导入接口，则通过 `PCB_PrimitiveComponent.create` 或先查 `doc api --search schematic` / `import` 确认真实 API，并在 `from_kimi_phase4_build.md` 中如实写明）。
2. **精确板框与独立 NPTH 挂孔**：
   - 按 `assets/board_outline.json` 在 `BOARD_OUTLINE` 层绘制严格闭合的 `42.0 × 24.0 mm`、`R3.0 mm` 四圆角轮廓；
   - 在 `(4.5, 4.5)` 放置 **`Φ3.2 mm` 独立非金属化安装孔 NPTH**（`PCB_PrimitivePad` 非金属孔类型，无铜环，禁止连网络），并在其周围预留铜皮净空 `≥1.0 mm`（半径 `2.6 mm`）与信号净空 `≥1.5 mm`（半径 `3.1 mm`）。
3. **Bottom 单面贴装与手焊安全布局**：
   - 读取全部 14 个器件（9 颗实体 + `TP1..TP5`）放置后的真实封装边界与每个焊盘坐标/网络；
   - 全部 14 个器件严格置于 **Bottom Layer（背面）**，参考 Phase 2 已验证的 0 碰撞机械分区（左上 `BT1`、右上 `BZ1`、中上靠内 `TP1..TP5` 2.0mm 间距、中下 `R1/R2/C1/C2`、右下靠内 `U1`、右下 `SW1` & `D1`，根据真实焊盘封装微调确保 0 重叠、板边 `≥0.50 mm`、挂孔边 `≥2.0 mm`、C1 紧贴 U1 VCC/VSS、C2 靠近电源入口）；
   - 背面清晰丝印：`NO BAT ON 3V3`、`3V3/GND/DIO/CLK/RST`、电池 `+`/`-`、U1 Pin 1 标记，以及客编 **`JLCJLCJLCJLC`** 置于背面不显眼空白处。
4. **Top 正面三层艺术合成（原生图元直写）**：
   - 按 `assets/front_artwork_primitives.json` 直接创建原生 PCB 图元：
     - `TOP_COPPER_DARKWAVE` → Top Layer 铜皮线段/填充（**被阻焊覆盖，不开窗**，形成暗纹）；
     - `TOP_SILK_MAINWAVE` → Top Silkscreen 白色主波形、摩斯点划与 `MORSE WAVE` / `72 BPM / MINI` 文字；
     - `ENIG_ACCENTS` → 受 `__CLI__.args.enableEnigAccents === true` 控制（默认 `false`，HASL 版关闭避免正面开窗鼓包；置 `true` 时一键生成 Top SolderMask 开窗点缀）。
5. **保守免费打板 DRC 规则、全网布线与 GND 十字花铺铜**：
   - 设置保守规则（线宽/间距 `≥0.20 mm`、电源 `0.40 mm`、过孔 `0.60/0.30 mm`、板边净空 `≥0.30 mm`）；
   - 基于实测焊盘坐标执行 11 个网络的正交/45° 显式布线（或经核实的安全布线路径，**孔边严禁走信号线**）；
   - 创建 Bottom Layer（及 Top Layer 避让主波形视觉区）`GND` 铺铜并重建，设置 **十字散热花焊盘（Thermal Relief：4 连接、0.25mm 宽、0.25mm 隙）**，放置合理 GND 缝合过孔并清理孤岛。
6. **DRC 检查与全量制造/预览导出**：
   - 执行 `eda.pcb_Drc.checkDetailed(...)` / `check(...)` 收集完整 DRC 违规清单；
   - 导出 Gerber 制造包（`getGerberFile` → base64）、PCB PDF（`getPdfFile` → base64）以及正反面预览渲染图（`getCurrentRenderedAreaImage` / `PCB_RayTracerEngine.exportImage` → base64），随结构化 JSON 一起返回！
   - 若实查发现某些细项受限于 API 能力（如部分热焊盘/孤岛/导入步骤需 GUI 点击），严禁乱凑假坐标，在报告中给出精确的 GUI 接管清单与坐标表。

---

## 四、 请交付以下 3 个文件

1. **`hardware/build_pcb.js`**：完整、API 核验过、通过 JS 语法检查的异步构建脚本（外层兼容 `return await` 以便 `lceda-pro invoke` 直接取回完整 JSON）。
2. **`hardware/run_pcb_verify.py`**：
   - `--self-test`：静态校验 `build_pcb.js` 语法、无禁用下单 API、目标工程护栏、坐标单位一致、机械包络预检；
   - `--result hardware/pcb_build_result.json`：独立解析真实 DRC 报告、解码落盘 `output/gerber/morse-wave-mini-gerber.zip` 并检查包内含顶/底层铜皮、阻焊、丝印、板框与钻孔文件、解码落盘 `output/previews/pcb_top_preview.png` 与 `output/previews/pcb_bottom_preview.png` 及 `output/morse-wave-mini-pcb.pdf`，输出 `hardware/pcb_real_qa_report.json`。
3. **`docs/handoff/from_kimi_phase4_build.md`**：API 实查记录、坐标/单位换算说明、`--self-test` 结果，以及（如有）精确 GUI 降级项清单。

完成后在聊天中简明汇报摘要（严禁操作打开的 EDA 窗口，严禁 `git commit/push`）。
