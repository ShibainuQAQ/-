# Phase 3-A 派单任务：编写嘉立创EDA专业版代码绘原理图脚本与真值网表（Kimi Work 极致思考）

你是「摩斯声波（Morse Wave Mini）」项目的 **硬件主力工程师**。Phase 2（G2 全部 29 项校验）已通过并提交。
现在进入 **Phase 3（代码绘制原理图、ERC 与红队评审）** 的前半程（Phase 3-A）：由你基于本机 `JLCEDA Pro 4.1.126` 的真实 API 文档编写可直接通过嘉立创 MCP / `invoke` 执行的原理图构建脚本，随后我会交给 Codex CLI 在新建独立工程 `morse-wave-mini` 中真实运行并导回真实 ERC 报告、网表与原理图截图供你做 Phase 3-B 红队评审。

---

## 一、 必读输入文件

1. `docs/design_spec.md`（冻结引脚分配表、电气规格、安全红线）
2. `docs/bom_draft.csv`（冻结 9 颗元件 / 8 种真实立创 `C` 号）
3. `docs/handoff/jlc_sch_api_ref.txt`（刚从本机 `lceda-pro 4.1.126` 导出的权威 `doc api` 原始签名；如需额外查询某个入参接口如 `ISCH_SourcePrimitiveComponentAddOptions`、`ISCH_SourcePrimitiveWireAddOptions`、`ISCH_SourcePrimitiveAttributeAddNetLabelOptions`、`ISCH_SourcePinSetNoConnectOptions`、`IDMT_ProjectCreateOptions` 等，可直接在本机只读运行 `"C:/111/eda/lceda-pro/lceda-pro.exe" doc api --class-name <Name> | Out-String` 核实，**严禁猜测任何字段名！**）
4. `.phase1_work/datasheets/`（你 Phase 1 已下载的官方 PDF，必要时复核引脚号）

---

## 二、 核心任务与硬约束

1. **严禁触碰用户当前已打开的 `摩斯声波` 窗口/工程！** 脚本必须通过 `DMT_Project.createProject` 创建全新独立工程（工程名：`morse-wave-mini`），或在已有 `morse-wave-mini` 空工程会话上幂等构建。
2. **严禁调用任何下单/支付接口**（`placePcbOrder` / `placeComponentsOrder` 等）。
3. **严禁执行 `git commit` / `git push`**。
4. **BOM 100% 一致**：
   - 全部 9 颗主体器件必须通过 `LIB_Device.getByLcscIds`（精确对应以下 8 个 `C` 号）从立创库获取真实器件 UUID 与符号/封装：
     - `U1`: `C5292059` (`PY32F002AF15P6TU`, `TSSOP-20`)
     - `BZ1`: `C391037` (`FUET-1230`, `SMD,12x12mm`)
     - `BT1`: `C2902337` (`MY-1632-03`, `CR1632 Holder`)
     - `SW1`: `C2681476` (`TS3425BA`, `SMD-4P,4.2x3.2mm`)
     - `D1`: `C2296` (`KT-0805Y`, `0805 Yellow LED`)
     - `R1`, `R2`: `C17710` (`0805W8F4700T5E`, `470Ω 0805`)
     - `C1`: `C49678` (`CC0805KRX7R9BB104`, `100nF 0805`)
     - `C2`: `C15850` (`CL21A106KAYNNNE`, `10uF 0805`)
   - **SWD 5 个裸露测试盘**（`TP1=VCC`, `TP2=GND`, `TP3=SWDIO`, `TP4=SWCLK`, `TP5=NRST`）：请选用立创标准单焊盘测试点器件（或 `AddIntoBom = false` 的 1-pin TestPoint 符号/1.2×1.5mm 测试盘），确保它们进入网表但**不计入贴片采购 BOM 元件数**（BOM 采购实体元件保持 9 颗 / 8 种物料！），并在原理图测试点旁放置明确文本备注 **`NO BAT ON 3V3 (Remove CR1632 before connecting ST-Link 3.3V!)`**。
5. **精确电气连接（必须用 `SCH_SourcePin.getGeometry` 动态读取每个器件放好后的真实引脚坐标与朝向，禁止盲猜符号引脚位置！）**：
   - `VCC`：`BT1` 正极 + `C1` 一端 + `C2` 一端 + `U1` Pin 20 (`VCC`) + `TP1` (`VCC`)
   - `GND`：`BT1` 负极 + `C1` 另一端 + `C2` 另一端 + `U1` Pin 1 (`VSS`) + `SW1` 接地侧 + `D1` 阴极 (`K`) + `TP2` (`GND`)
   - `BZ_A`：`U1` Pin 11 (`PA0`) -> `BZ1` Pin 1
   - `BZ_B_MCU`：`U1` Pin 12 (`PA1`) -> `R2` Pin 1
   - `BZ_B`：`R2` Pin 2 -> `BZ1` Pin 2
   - `KEY`：`U1` Pin 13 (`PA2`) -> `SW1` 按键侧（注意核对 `TS3425BA` 4 脚内部连通关系，避免把常通脚接反！）
   - `LED_CTRL`：`U1` Pin 14 (`PA3`) -> `R1` Pin 1
   - `LED_A`：`R1` Pin 2 -> `D1` 阳极 (`A`)
   - `SWDIO`：`U1` Pin 2 (`PA13`) -> `TP3`
   - `SWCLK`：`U1` Pin 3 (`PA14`) -> `TP4`
   - `NRST`：`U1` Pin 10 (`PF2-NRST`) -> `TP5`
   - 其余未用引脚（`U1` Pin 4, 5, 6, 7, 8, 9, 15, 16, 17, 18, 19）：全部显式放置 **非连接标志（NoConnect）**，确保原理图 ERC 零悬空报错！
6. **清晰的原理图可读性与工程分区**：
   - 按电源/电池、MCU 核心、BTL 压电发声、防误触按键与微光 LED、SWD 烧录测试点与安全红线说明五个功能区整齐排版，引脚引出线水平/垂直正交，绝不交叉穿过器件本体。
   - Source API 写入后必须正确 `await` `SCH_SourceDocument.waitForPersistReady` 与 `SCH_Document.waitForAllDocsConsistent`。
   - 脚本末段自动执行：
     1. `eda.sch_Drc.check(...)` 抓取完整 ERC 结果；
     2. `eda.sch_Netlist.getNetlist(...)` 抓取网表文本；
     3. `eda.sch_ManufactureData.getBomFile(...)` / `getPngFile(...)` 导出原理图 PNG（转 base64 返回，方便外层直接落盘到 `output/previews/schematic_preview.png`）与网表。

---

## 三、 请交付以下 3 个文件

1. **`hardware/schematic_netlist_spec.json`**：原理图真值网表规格（每个器件的 `Designator`、`LCSC`、`MPN`、全部引脚功能，以及每个网络的精确 `Designator.Pin` 连接列表和 `NoConnect` 清单），用于 Phase 3 门禁自动比对。
2. **`hardware/build_schematic.js`**：可直接传给 `lceda-pro invoke --code-file hardware/build_schematic.js` 的完整异步 JS 源码（支持先在只读模式验证接口字段后再运行；对每个 `Source` 调用的 `res.ok` 做严格校验并抛出可读错误；最后返回结构化 JSON 含 `projectUuid`, `components`, `erc`, `netlist`, `pngBase64`）。
3. **`hardware/run_schematic_verify.py`**：本地 QA 辅助脚本，读取导出的真实网表与 ERC JSON，对照 `hardware/schematic_netlist_spec.json` 与 `docs/bom_draft.csv` 自动校验：0 悬空关键脚、0 重复位号、电源/地连通、所有 8 个 `C` 号匹配、SWD 5 盘完整连通，并把 `pngBase64` 解码保存为 `output/previews/schematic_preview.png`。

请把实现说明与所有核验过的 API 签名要点写入 **`docs/handoff/from_kimi_phase3_build.md`**。注意：**你可以运行只读的 `lceda-pro doc api` 来核对精确参数类型，但不要修改或操作任何打开的嘉立创 EDA 窗口，也不要执行 `git commit/push`。** 完成后回复简明摘要。
