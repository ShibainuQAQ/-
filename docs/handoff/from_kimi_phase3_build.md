# Phase 3-A 交付汇报：代码绘原理图、真值网表与本地 QA

日期：2026-12-26  
目标工程：`morse-wave-mini`  
目标环境：嘉立创 EDA 专业版 4.1.126  
本阶段状态：**代码与静态／合成自检完成；真实 EDA 构建及真实 ERC 尚未执行，G3 不在本阶段宣告通过。**

## 1. 交付文件

1. `hardware/schematic_netlist_spec.json`
   - 冻结原理图真值：14 个原理图器件、43 个引脚、32 个联网引脚、11 个 NoConnect、11 个网络。
   - 采购实体保持 9 颗／8 种真实 LCSC C 号；TP1～TP5 不进入采购 BOM。
2. `hardware/build_schematic.js`
   - 可由 `lceda-pro invoke --code-file hardware/build_schematic.js` 执行的完整异步 IIFE。
   - 返回 `projectUuid`、`components`、`erc`、`netlist`、`pngBase64`，并附带原理图／图页 UUID、BOM CSV base64、真实库器件与引脚几何证据。
3. `hardware/run_schematic_verify.py`
   - `--self-test`：静态真值、BOM、JS 内嵌真值、JS 语法、合成正例及负向注入测试。
   - `--result <真实构建JSON>`：独立核验真实 JLCEDA 网表、ERC、BOM、PNG，并输出真实 QA 报告。
4. `hardware/schematic_static_qa_report.json`
   - 本阶段实际运行产生的自检证据；明确写入 `status = static_only/not_real_eda`、`realEdaExecuted = false`、`realErcObtained = false`。
5. 本汇报：`docs/handoff/from_kimi_phase3_build.md`。

未执行 `git commit`／`git push`，未调用下单或支付接口，未操作当前打开的 EDA 窗口／工程。对本机 EDA 仅执行了只读 `doc api` 查询。

## 2. 冻结电气真值

### 2.1 采购器件

| 位号 | LCSC | MPN | 数量 | 用途 |
|---|---|---|---:|---|
| U1 | C5292059 | PY32F002AF15P6TU | 1 | MCU，TSSOP-20 |
| BZ1 | C391037 | FUET-1230 | 1 | 无源压电蜂鸣器 |
| BT1 | C2902337 | MY-1632-03 | 1 | CR1632 电池座 |
| SW1 | C2681476 | TS3425BA | 1 | 防误触轻触开关 |
| D1 | C2296 | KT-0805Y | 1 | 黄色 0805 LED |
| R1、R2 | C17710 | 0805W8F4700T5E | 2 | 470 Ω／0805 |
| C1 | C49678 | CC0805KRX7R9BB104 | 1 | 100 nF／0805 |
| C2 | C15850 | CL21A106KAYNNNE | 1 | 10 µF／0805 |

合计 9 颗、8 种唯一 C 号，与 `docs/bom_draft.csv` 逐位号、逐 MPN 比对一致。脚本未引入任何替代 C 号。

TP1～TP5 使用运行时从库中筛选的 1-pin TestPoint：必须绑定 footprint，且符号必须恰好只有一个 `pinNumber = 1` 的引脚；统一写入 `Add into BOM = no`。当前规格没有为测试点伪造 C 号或封装尺寸；1.2 × 1.5 mm 仅是 Phase 4 结构目标，须在 Phase 4 对运行时实际选中的封装再核验。

### 2.2 网络逐脚清单

| 网络 | 精确连接列表 |
|---|---|
| VCC | BT1.1、C1.1、C2.1、U1.20、TP1.1 |
| GND | BT1.2、C1.2、C2.2、U1.1、SW1.3、SW1.4、D1.2、TP2.1 |
| BZ_A | U1.11、BZ1.1 |
| BZ_B_MCU | U1.12、R2.1 |
| BZ_B | R2.2、BZ1.2 |
| KEY | U1.13、SW1.1、SW1.2 |
| LED_CTRL | U1.14、R1.1 |
| LED_A | R1.2、D1.1 |
| SWDIO | U1.2、TP3.1 |
| SWCLK | U1.3、TP4.1 |
| NRST | U1.10、TP5.1 |

显式 NoConnect：U1 的 4、5、6、7、8、9、15、16、17、18、19 脚，共 11 脚。

关键核对：

- U1：1=VSS、2=PA13-SWDIO、3=PA14-SWCLK、10=PF2-NRST、11=PA0、12=PA1、13=PA2、14=PA3、20=VCC。
- SW1：依据 Phase 1 原厂图，1～2 同侧常通，3～4 同侧常通，按下连接两侧；因此 SW1.1／2 接 KEY，SW1.3／4 接 GND。
- BT1：预期 1=正、2=负，但图纸不能证明库符号 pinName；脚本在库符号和放置后 Source 几何两处都核验 pinName，缺失、矛盾或不明确即失败，不自动换脚。
- D1：预期 1=A、2=K；同样执行双向 pinName 极性核验，失败即停止。
- BZ1 按两脚无源压电器件连接，不额外声称极性。

SWD 测试点旁写入的安全文本保持逐字一致：

`NO BAT ON 3V3 (Remove CR1632 before connecting ST-Link 3.3V!)`

## 3. 构建脚本实现与安全策略

### 3.1 工程安全前置检查

调用顺序固定在脚本前部：

1. 只读 `eda.dmt_Project.getCurrentProjectInfo()`。
2. 若当前存在 `name !== morse-wave-mini` 的工程，抛出 `SAFE_ABORT`，在任何创建、打开或 Source 写入之前停止。
3. 只有“无当前工程”时才创建目标工程，并对新建 UUID 调用 `openProject`；已有目标工程则不调用 `openProject`。
4. 通过 `waitForReady(projectUuid, 60000)` 后再次读取当前工程，核对 UUID 和 `name`。
5. 已有目标工程若存在 PCB／Board、多个原理图、多图页，立即 `SAFE_ABORT`。
6. 打开唯一图页并等待文档就绪，检查器件、导线、文本、属性四类 ID 均为 0；非空或无法证明为空即停止，避免重复放置。

此策略是为了避免 `DMT_Project.openProject` 文档明确提示的风险：切换工程可能直接丢失另一工程未保存修改。真实执行仍应使用无其他工程的隔离会话，或当前已是空白 `morse-wave-mini` 的会话。

### 3.2 真实库解析与 fail-closed 规则

- 8 个 C 号分别调用 `LIB_Device.getByLcscIds`，每次只传一个已核实的字符串 C 号，不猜测批量分隔符。
- `getByLcscIds` 的返回类型文档仅写 `{}`，所以脚本递归遍历数组／对象，依据已核实的 `name`、`libraryUuid`、`symbol.uuid`、`symbol.libraryUuid` 提取器件摘要并去重；不是假定存在未见过的 `devices` 字段。
- 每个 C 号必须得到且只得到一个唯一器件摘要，否则停止并输出候选路径与名称。
- TestPoint 用 `LIB_Device.search('TestPoint', undefined, undefined, 2, 50, 1)` 获取 COMPONENT 候选，再逐个调用 `LIB_Symbol.getGeometry`；无合格候选即停止，不以未知符号代替。
- 放置前读取 `fullBBox` 自动分带布局；放置后再次读取全部真实引脚几何。预期与实际 pinNumber 集合必须不多不少，重复 pinNumber 也会失败。
- BT1／D1 极性脚和 U1 关键脚的 pinName 在库符号与放置后各核验一次。

### 3.3 分区、布线与 NoConnect

五个功能区按 `POWER_BATTERY → MCU_CORE → BTL_PIEZO → KEY_LED → SWD_DEBUG` 排列，使用符号 `fullBBox` 计算锚点和区间，不使用固定引脚坐标。

联网脚采用“短正交引出线＋同名网络标签”：

- 坐标来自放置后的 `SCH_SourcePin.getGeometry`，不是盲猜。
- 左／右脚由 `side`、本体中心和 `bodyBBox` 计算向外方向；连接点若落在本体内部则停止，避免穿本体。
- 上／下脚根据实际 pin/bodyBBox 距离推导 Source Y 向外方向，不假定屏幕 Y 与 Source Y 同向。
- 导线端点严格等于引脚连接点；不依赖吸附，不创建跨区域长线或 T 型连接。
- `unknown` side 的联网脚直接失败；NoConnect 脚不画引线。

每个 Source 写调用都经过 `sourceOk`：只有 `res.ok === true` 才继续，否则抛出包含调用名及 `JSON.stringify(res.error)` 的错误。`waitForAllDocsConsistent` 不是 Source 包装，单独检查其原始结果的 `ok === true`。

### 3.4 导出与返回

写完 Source 后依次等待：

1. `SCH_SourceDocument.waitForPersistReady({projectId, docIds:[pageUuid], timeoutMs:120000})`。
2. `SCH_Document.waitForAllDocsConsistent({timeoutMs:60000})`。

随后真实执行：

- `SCH_Drc.check(true, false, true)` 获取详细 ERC 数组；
- `SCH_Netlist.getNetlist('JLCEDA')` 获取 JSON 文本；
- `SCH_ManufactureData.getBomFile(..., 'csv', ..., [{property:'Add into BOM', includeValue:'yes'}])`；
- `SCH_ManufactureData.getPngFile('morse-wave-mini', {width:2400, height:1600})`。

File 通过 `arrayBuffer()` 转 base64，优先 `btoa`，Node 环境可回退 `Buffer`。构建脚本只返回证据，不把“导出完成”当作“ERC／QA 通过”。

## 4. 已核实的 API 签名要点

以下均来自本机 `lceda-pro doc api` 只读返回，不依赖猜测：

### 4.1 工程与文档

- `DMT_Project.getCurrentProjectInfo() -> IDMT_ProjectItem | undefined`；工程字段含 `uuid`、`friendlyName`、`name`、`data`。
- `DMT_Project.createProject(projectFriendlyName, projectName?, teamUuid?, folderUuid?, description?, collaborationMode?, fileFormat?) -> string | undefined`，是位置参数。
- `DMT_Project.openProject(projectUuid) -> boolean`；仅打开工程不会激活文档。
- `DMT_Project.waitForReady(projectUuid?, timeoutMs?) -> boolean`。
- `DMT_Schematic.createSchematic(boardName?) -> string | undefined`；新工程需显式创建原理图。
- `DMT_Schematic.getSchematicInfo(uuid)` 的 `page[]` 提供图页 `uuid/name`；`getAllSchematicsInfo()` 提供 Source identity 所需名称。
- `DMT_EditorControl.openDocument(documentUuid) -> tabId | undefined`；之后必须 `waitForDocumentReady(tabId, timeoutMs?) -> boolean`。
- 空页只读检查使用 `SCH_PrimitiveComponent.getAllPrimitiveId(undefined, false)`、`SCH_PrimitiveWire.getAllPrimitiveId()`、`SCH_PrimitiveText.getAllPrimitiveId()`、`SCH_PrimitiveAttribute.getAllPrimitiveId()`。

### 4.2 库器件与几何

- `LIB_Device.getByLcscIds(lcscIds:string, libraryUuid?, allowMultiMatch?)`。
- `LIB_Device.search(key, libraryUuid?, classification?, symbolType?, itemsOfPage?, page?) -> ILIB_DeviceSearchItem[]`。
- `ILIB_DeviceSearchItem` 已核实字段含 `name`、`libraryUuid`、`symbol:{name,uuid,libraryUuid}`、`footprint:{name,uuid,libraryUuid}`、`description`、`otherProperty`。
- `LIB_Symbol.getGeometry(symbolUuid, libraryUuid, subPartName?) -> ILIB_SymbolGeometry | undefined`；几何含 `bodyBBox`、`fullBBox`、`pins`、`textAnchors`。
- 原理图 Source 几何单位为 10 mil。

### 4.3 Source 写入

所有 Source identity 均为 `{projectId, schematicName, pageName}`。

- `SCH_SourcePrimitiveComponent.add({...identity, libraryUuid, name, x, y, designator, rotation, mirror, subPartName, properties})`。
- `properties` 为 `{[key:string]:string}`；`Symbol/SymbolName/Device/DeviceName/Devices/Footprint/FootprintName/Footprints/Unique ID` 为内部保留键，脚本不传。
- 自定义属性使用 `Add into BOM = yes/no`、`LCSC`、`MPN`、`Package`。
- `SCH_SourcePrimitiveWire.add({...identity, line:[[x,y],...], net})`；只接受水平／垂直段，连接点必须作为线段端点，API 不吸附。
- `SCH_SourcePrimitiveAttribute.addNetLabel({...identity, net, x, y, rotation, mirror})`。
- `SCH_SourcePin.getGeometry({...identity, primitiveId})` 返回 Source 包装数组，引脚字段含 `pinId`、`pinNumber`、`pinName`、`x`、`y`、`side`、`length`、`direction`、`bodyBBox`。
- `SCH_SourcePin.setNoConnect({...identity, primitiveId, pinId, noConnect:true})`；NoConnect 是引脚属性，不是独立图元。
- `SCH_SourcePrimitiveText.add({...identity, text, x, y, rotation})`；该 Source API 故意不提供字号、颜色、对齐参数。

### 4.4 屏障、ERC 与导出

- `waitForPersistReady` 返回 Source 包装结果；`docIds` 可选，`timeoutMs` 上限 120000。
- `waitForAllDocsConsistent` 返回原始结果对象，不是 Source 包装。
- `SCH_Drc.check(true,false,true)` 返回详细数组；级别字面量为 `fatalError/error/warn`。布尔模式会把 warning 也计入失败，因此这里使用详细模式分级。
- `SCH_Netlist.getNetlist('JLCEDA')` 返回 JSON 文本，连接关系在 `components[].pins`，没有顶层 `nets`；枚举值不能写成 `JLCEDA_PRO`。
- `SCH_ManufactureData.getBomFile(fileName?, fileType?, template?, filterOptions?, ...)` 返回 File。
- `SCH_ManufactureData.getPngFile(fileName?, {width,height})` 返回 File；单图页导出 PNG，多图页可能为 ZIP。本构建限定单图页。

## 5. QA 脚本判定规则

### 5.1 `--self-test`

实际校验：

- 外部 JSON 与 JS `EMBEDDED_TRUTH_JSON` 标记内的对象完全相等，避免两份真值漂移。
- 冻结 BOM 与规格逐位号核对 LCSC／MPN，核对 9 颗／8 种及 TP 排除。
- 43 个引脚被“网络或 NoConnect”恰好覆盖一次；32 个联网点、11 个 NC、11 个网络。
- 每个网络的 pin function 与网络名一致；SWD 五盘映射、安全文本、SW1 内部常通组一致。
- 必需真实 API 调用、安全前置顺序存在；不含下单、支付、Git 提交／推送调用。
- 调用 `node --check` 验证 JS 语法。
- 从规格构造合成 JLCEDA 网表、空 ERC、采购 BOM 与一张 16 × 16 PNG，走与真实结果相同的解析、比对、base64 解码路径；合成 PNG 仅写 `.phase3_work/self_test_schematic_preview.png`，绝不冒充正式原理图预览。
- 四个负向用例必须失败：错误 KEY 网络、悬空 ERC warning、错误 U1 C 号、未知 pin 字段结构。未知结构测试同时要求错误中包含精确键路径。

### 5.2 `--result`

- 接受构建结果本体，或外层 `{ok:true,value:{...}}`／`{result:{...}}` 包装。
- 网表按 `components[].pins` 解析；兼容常见 designator／pinNumber／net 别名及 pin-number 映射，但缺字段、冲突字段、重复位号／脚号、未知结构都会失败并打印键路径，不会把未知数据当作通过。
- 实际 43 脚、14 器件及 11 网络必须与真值完全相等；任一关键脚浮空、NC 脚入网、额外／缺失网络均失败。
- ERC 的 `fatalError/error` 均失败；`warn` 中 `CHECKFLOATPIN/SHOWFLOATING/SHOWDANDLING` 或其他 floating/dangling 信息也失败。其他 warning 保留在报告中，不静默丢弃。
- BOM 支持常见中英列表头，按 LCSC 聚合位号与数量，校验 9 颗／8 种、MPN（若列存在）、无 TP、无重复位号。
- PNG base64 必须严格解码并含合法 PNG signature／IHDR；只有 `--result` 模式才写正式 `output/previews/schematic_preview.png`。
- 默认真实报告为 `hardware/schematic_real_qa_report.json`，退出码 0 表示通过，非 0 表示失败。

## 6. 本阶段实测记录

最终实际执行：

```bash
node --check hardware/build_schematic.js
python hardware/run_schematic_verify.py --self-test
```

本机 Node 为 `v24.21.0`，`node --check` 返回码 0。Python 最终输出：

```text
静态/合成自检：通过；器件 14，引脚 43，网络 11，NC 11，采购 9 颗/8 种。
边界：static_only/not_real_eda；未执行真实 EDA 构建或取得真实 ERC。
```

自检报告顶层 `pass = true`；四个负向用例均按预期被拦截。首轮自检曾发现 QA 自身读取冻结 BOM 聚合数量时 `qty` 键大小写错误，已修正并完成上述最终复跑；最终报告对应当前脚本。

## 7. 明确边界与 Codex CLI 下一步

本阶段**没有**执行真实 `invoke`，因此尚不存在可声称通过的真实库放置、真实 ERC、真实 JLCEDA 网表、真实采购 BOM 或真实原理图截图。静态／合成通过不等同于 G3 通过。

请在无其他打开工程的隔离 EDA 会话，或当前已是空白 `morse-wave-mini` 的会话中执行：

```bash
"C:/111/eda/lceda-pro/lceda-pro.exe" invoke --code-file hardware/build_schematic.js
```

将结构化返回保存为真实构建 JSON 后运行：

```bash
python hardware/run_schematic_verify.py --result <真实构建JSON>
```

真实执行可能暴露当前无法静态预见的库返回结构、pinName、器件版本或 ERC 差异。遇到极性不明、pinNumber 集合不符、未知网表结构或非空工程时，应保留失败证据并回报，不应为追求通过而自动换脚、忽略错误或放宽真值。真实结果核验通过后，再进入 Phase 3-B 红队评审；测试点实际封装的 1.2 × 1.5 mm 结构适配留待 Phase 4 核验。
