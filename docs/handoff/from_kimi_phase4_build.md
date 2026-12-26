# Phase 4-A PCB 构图脚本与独立校验器交接

日期：2026-12-26  
目标工程：`morse-wave-mini`  
`projectUuid`：`870dbc7b710447098ba4cbff68b8d7ea`  
目标文档：`PCB1`  
冻结原理图：`Schematic1` / `fb6c973f7632c091`，页面 `P1` / `74d0e5e4acaaa77b`

## 1. 结论与边界

**Phase 4-A 脚本准备和静态自检已完成。** 已交付：

- `hardware/build_pcb.js`：目标工程护栏、真实原理图导入、Bottom 布局、真实焊盘读取、板框／NPTH、三层正面艺术、显式避让布线、GND 热连接与铺铜、DRC 和制造导出流程。
- `hardware/run_pcb_verify.py`：`--self-test` 静态／合成检查和 `--result` 真实结果独立门禁。
- `hardware/pcb_static_qa_report.json`：本轮实际运行生成的自检报告。

实跑命令：

```bash
python hardware/run_pcb_verify.py --self-test
```

实际结果：**通过，退出码 0**。21／21 个不重复候选布局通过保守机械包络预检，13 项正例／负例测试通过；Node.js `v24.21.0` 执行 `node --check hardware/build_pcb.js` 通过。

**本轮没有执行 `build_pcb.js`，没有打开、激活或修改任何 EDA 窗口／工程，没有真实 PCB DRC、Gerber、钻孔、PDF 或正反面预览结果，也没有 `hardware/pcb_build_result.json`。因此没有执行或声称 `--result` 通过，当前绝非投板放行。**

## 2. 工程安全护栏

脚本在任何打开／导入／创建／修改调用之前执行只读身份检查：

1. `__CLI__.args.projectUuid` 若提供，必须等于固定 UUID，否则 `SAFE_ABORT`。
2. `DMT_Project.getCurrentProjectInfo()` 返回非目标工程时立即 `SAFE_ABORT`，不会调用 `openProject`。
3. 目标名称支持 `shiba-inuqaq/morse-wave-mini`、`name` 末段 `morse-wave-mini` 或 `friendlyName === "morse-wave-mini"`，同时强制 UUID 精确相等。
4. 无当前工程时才允许打开固定 UUID；打开后再次 `waitForReady` 并复核身份。
5. 必须唯一定位 `PCB1`，且冻结 `Schematic1` UUID／页面 UUID 均匹配。
6. 导入前逐一读取器件、直线、圆弧、折线、过孔、独立焊盘、铺铜、文字、填充、区域数量；任何非零或无法证明为空均 `SAFE_ABORT`，所以脚本不会覆盖一块已有 PCB。
7. 脚本没有下单／支付、保存对话框、外部进程或 Git 调用；静态检查也以正则阻断这些能力。

## 3. API 实查记录与坐标约定

本轮使用的接口和精确约定如下；未公开或未证明的能力不作成功声明。

| 项目 | 已核实接口／约定 | 脚本处理 |
|---|---|---|
| 工程与文档 | `DMT_Project.getCurrentProjectInfo/openProject/waitForReady`；`DMT_EditorControl.openDocument/waitForDocumentReady` | 固定 UUID、唯一 `PCB1`、打开后等待就绪 |
| 原理图同步 | `PCB_Document.importChanges(uuid?, force?)` 返回 boolean；`force=true` 全量导入并等待 | 使用冻结原理图 UUID，不用不存在的 `importChangesFromSchematic` |
| 原点与单位 | PCB 图元坐标、尺寸和 DRC `position` 使用 mil；`setCanvasOrigin(0,0)` 对齐前端与数据原点 | 唯一换算 `mm × 1000 / 25.4`，JSON 输入／结果坐标为 mm |
| 多边形坐标 | `pcb_MathPolygon` 源数组是 SVG 风格 Y 向下；普通 PCB 图元／文字为笛卡尔 Y 向上 | 仅 MathPolygon 对项目 Y 取负；文字不取负；反射后板框圆弧角取 `-90°`，最终由图元回读／Gerber 复核 |
| 板框 | 层 11 为 `BOARD_OUTLINE`；板框使用 `PCB_PrimitivePolyline.create(net,layer,polygon,lineWidth,lock)` | 一个闭合 R3 圆角多边形，不用普通 Line 拼凑板框 |
| 焊盘外形／孔 | SMD：`['RECT',w,h,round]` 或 `['ELLIPSE',w,h]`；圆孔：`['ROUND',diameter]`；尺寸均为 mil | TP 为 1.2×1.5 mm 矩形；NPTH 为 3.2 mm 圆孔、非金属化、空网络 |
| NPTH 无铜环 | 没有另查得独立 Hole 图元接口；使用 MULTI 独立 Pad 的 `hole` 与 `metallization=false` | 焊盘圆直径与孔径均为 3.2 mm，不伪造 0 尺寸；必须回读并核查 NPTH 钻孔文件，失败则 GUI 接管 |
| 真实器件焊盘 | `component.getAllPins()` / `getAllPinsByPrimitiveId()`；`getState_Pads()` 提供编号／网络摘要 | 逐器件、逐 `primitiveId` 关联，不依赖数组顺序；摘要与完整 Pad 交叉比对 |
| 文档不一致 | `IPCB_PrimitiveComponentPad` 方法清单未列完整坐标 getter，但官方示例使用 `getState_X/Y` | 优先按 ID 用 `PCB_PrimitivePad.get` 重读完整 Pad；失败即停止，不猜坐标 |
| 器件修改 | `PCB_PrimitiveComponent.modify(id,{layer,x,y,rotation,...})` 后须重新 `get()` | 逐颗回读 Bottom、中心、位号；NC／网络／编号再次与冻结真值核对 |
| 目标 TP 删除 | `PCB_PrimitiveComponent.delete(primitiveIds)` | 仅在证明恰好 5 个目标 TP、每个 1 号单盘且网络正确后删除这 5 个导入对象，不碰其他器件 |
| 布线／过孔 | `PCB_PrimitiveLine.create`；`PCB_PrimitiveVia.create`，外径必须大于孔径 | 信号 0.20 mm、VCC/GND 0.40 mm；缝合孔固定 0.60／0.30 mm |
| 区域 | `PCB_PrimitiveRegion.create`；规则 5=禁布线、6=禁填充、7=禁覆铜 | NPTH 铜皮和信号分别设禁区；BT1/BZ1 禁填充／覆铜；Top 主波形区禁覆铜 |
| 铺铜 | `PCB_PrimitivePour.create(...,'solid',preserveSilos=false,...)`；`rebuildAllCopperRegions()`；`getCopperRegion()` | Top/Bottom GND 实心铺铜，不保留孤岛，读取实际填充图元 |
| 热连接 | `heatWelding={connectionMethod:'Divergent',divergenceSpacing,divergenceLineWidth,divergenceAngle}` | 请求 0.25／0.25 mm、90°；逐盘回读。90°只能支持四向设置，不能代替实际四个铜连接臂的目检 |
| DRC | `checkDetailed({includeGroups:true})`；状态只接受 `notChecked/checking/passed/failed/incomplete` | 保存原始违规数组；`failedItems>0`、非 `passed`、任一违规均不通过 |
| DRC 规则 | 配置类型公开为不透明 `{[key:string]:any}`，没有稳定字段架构；示例可原样写回 `current.config` | **不猜字段、不把原样写回冒充保守规则**。保存原配置，`applied/readbackVerified=false`，转 GUI 门禁 |
| Gerber／PDF | `getGerberFile` 支持 mm、数字格式、PTH/NPTH、层和对象数组；`getPdfFile` 支持 `paged` | 显式导出顶底铜、顶底阻焊、顶底丝印、板框、PTH/NPTH；返回 base64，不弹保存框 |
| 预览 | PCB 无已核实 `getPngFile`；`PCB_RayTracerEngine.init()` 可无头不可用，`exportImage()` 可返回 null | 不伪造双面图。最多保留未分配视角的当前帧，Top/Bottom 字段保持 null，转 GUI |
| 保存 | `PCB_Document.save()` 的 true 仅表示保存调用无报错 | 不把返回值当成独立磁盘一致性证明 |

## 4. 布局与机械实现

### 4.1 真实网表与 Bottom 顺序

1. 导入后必须恰好出现 9 颗实体元件＋TP1～TP5，共 14 个对象、43 个焊盘、11 个网络；所有编号／网络与 `schematic_netlist_spec.json` 一致，11 个 MCU NC 脚不得意外入网。
2. 所有导入对象先修改到 Bottom 并回读。
3. 原库 TP 为 `TESTPOINT-TH_BD3.2`，不符合 1.2×1.5 mm 裸露盘要求。完成身份检查后，仅删除这 5 个 TP 对象，再创建 Bottom 独立 SMD TEST Pad；最终为 9 个 Bottom 实体器件＋5 个 Bottom 裸露盘，不把 TP 加入采购 BOM。
4. 最终再次读取 43 个实际焊盘中心、外形、旋转、层和网络；不同网络焊盘间距、板边和 NPTH 铜皮净空不合格即失败关闭。

### 4.2 固定锚点与保守包络（mm，左下原点，Y 向上）

| 位号 | 锚点 | Phase-2 保守包络 `[xmin,ymin,xmax,ymax]` |
|---|---|---|
| BT1 | `(13.95,15.75)` | `[2.2,8.2,25.7,23.3]` |
| BZ1 | `(33.8,16.0)` | `[27.8,10.0,39.8,22.0]` |
| U1 | `(31.25,3.85)` | `[28.0,0.65,34.5,7.05]` |
| SW1 | `(38.0,2.5)` | `[35.9,0.9,40.1,4.1]` |
| D1 | `(37.4,5.825)` | `[36.4,5.2,38.4,6.45]` |
| R1 | `(10.0,1.825)` | `[9.0,1.2,11.0,2.45]` |

这些矩形只是 Phase-2 面积预算，**不是已放行 CAD courtyard**。真实 Pad 会另行检查，真实本体／丝印／声孔／插拔空间仍须 GUI 审核。

### 4.3 C1／C2／R2 候选位置

三者 0805 包络均为 2.0×1.25 mm。候选如下：

| 位号 | 候选中心（mm） | 运行时选择依据 |
|---|---|---|
| C1 | `(25.8,1.825)`、`(25.8,3.625)`、`(25.8,5.425)` | 到 U1.20/VCC 与 U1.1/GND 的真实焊盘距离 |
| C2 | 上述三槽，另加 `(10.0,5.0)` | 到 BT1.1／BT1.2 的真实焊盘距离，权重次于 C1 贴近 MCU |
| R2 | 上述三槽，另加 `(13.0,1.825)` | 到 U1.12 与 BZ1.2 的真实焊盘距离 |

脚本穷举不共槽组合，先通过包络和投影真实 Pad 检查，再按上述电气距离加权选择；最终结果写入 `layout.assignmentMm`，当前不预选或伪造最终坐标。静态自检中 21 个唯一组合全部满足：包络无重叠、包络角到板边 ≥0.50 mm、包络到 NPTH 孔边 ≥2.0 mm。

### 4.4 SWD 与安全丝印

| 对象 | 中心／左下锚点（mm） | 网络／文字 |
|---|---|---|
| TP1 | `(15.1,6.75)` | VCC／`3V3` |
| TP2 | `(17.1,6.75)` | GND／`GND` |
| TP3 | `(19.1,6.75)` | SWDIO／`DIO` |
| TP4 | `(21.1,6.75)` | SWCLK／`CLK` |
| TP5 | `(23.1,6.75)` | NRST／`RST` |

- 盘尺寸 1.2×1.5 mm，中心间距 2.0 mm，`padType=TEST=1`，Bottom，无孔。
- SWD 标签采用中心上对齐锚点 `y=5.75 mm`，字高 1.0 mm、线宽 0.15 mm。
- `NO BAT ON 3V3`：Bottom `(14.4,3.3)`，字高 1.0 mm、线宽 0.15 mm。
- `JLCJLCJLCJLC`：Bottom `(29.0,22.35)`，字高 1.0 mm、线宽 0.15 mm。
- BT1 `+`／`-` 和 U1 Pin 1 标记根据真实焊盘与器件锚点外偏 1.1 mm；若与焊盘冲突，不强行落字，生成带建议坐标的 GUI 项。
- Bottom 文字请求镜像以便背面阅读，但最终必须由真实 Bottom 预览检查，不以参数代替目检。

## 5. 板框、NPTH、艺术与布线

### 5.1 板框和挂孔

- 板框严格取冻结 `board_outline.json`：42×24 mm、四角 R3、四直线＋四段 90° 圆弧。
- NPTH 中心 `(4.5,4.5)`、直径 3.2 mm、`metallization=false`、空网络、Pad 外径与孔径一致以消除孔外铜环。
- `(4.5,4.5)` 半径 2.6 mm 创建禁填充／禁覆铜区，对应孔边铜皮净空 1.0 mm；半径 3.1 mm 创建禁布线区。
- 走线几何检查更保守：轨迹中心到孔中心至少 `1.6 + 1.5 + 线宽/2`，确保是**轨迹边缘**到孔边 ≥1.5 mm，而非只检查中心线。

### 5.2 正面三层艺术

- 48 条 `TOP_COPPER_DARKWAVE` 原坐标写入 Top Copper，线宽 0.25 mm；**没有对应阻焊开窗**。
- 9 组 `TOP_SILK_MAINWAVE` 写入 Top Silkscreen，保留主波形、摩斯点划、`MORSE WAVE`、`72 BPM / MINI`，线宽／字高取冻结 JSON。
- 4 处 `ENIG_ACCENTS` 只有 `__CLI__.args.enableEnigAccents === true` 时生成 Top Copper＋Top SolderMask 实心点缀；其他值均按 false，HASL 默认不生成。
- 嵌入的三份 JSON 与源文件逐对象相等；板框和艺术源文件 SHA-256 也与 Phase-2 报告一致。

### 5.3 全网布线

- 以真实焊盘中心为端点，不用包络中心代替电气连接。
- 每网络用欧氏距离 Prim 树拆分连接；两 pin 信号优先，VCC、GND 后布。
- Bottom 0.20 mm 网格正交 A*，焊盘入场采用两个正交 dogleg；路径合并后再次逐段检查。
- 不同网络 Pad 使用有向矩形／保守外包几何；不同网络已有轨迹做线间距检查；BT1 本体仅允许 VCC/GND，BZ1 本体仅允许 BZ_A/BZ_B。
- 信号线宽 ≥0.20 mm，VCC/GND=0.40 mm；不同网络轨迹优先间距 0.25 mm；走线板边采用 0.50 mm，比最低 0.30 mm 更保守。
- 找不到无碰撞路径时 `ROUTE_ABORT`，绝不画穿其他焊盘、NPTH 或禁布本体来凑“全网布通”。

### 5.4 GND 铺铜、热连接和缝合

- Top／Bottom GND 实心铺铜，`preserveSilos=false`，轮廓内缩 0.5 mm；重建后必须存在实际填充图元。
- Top `(10.7,7.5)–(39.3,15.7)` 设置禁覆铜，保护主波形／暗纹视觉区。
- Bottom BT1、BZ1 保守包络设置禁填充／禁覆铜，避免金属壳／座体下大面积铜；声孔和真实 courtyard 仍需封装级审核。
- 所有 GND Pad 请求 `Divergent`、间距 0.25 mm、连接宽 0.25 mm、90°；逐盘回读，实际四连接臂另设目检门禁。
- 缝合过孔从冻结候选中选取，避开真实 Pad、异网轨迹、NPTH、元件包络和正面暗纹；固定 0.60／0.30 mm，至少 2 个，最多 6 个，结果记录实际坐标。

## 6. 静态自检实测结果

报告：`hardware/pcb_static_qa_report.json`，`status=static_only/not_real_eda`，`pass=true`，`errors=[]`。

| 检查 | 实测结果 |
|---|---|
| JavaScript 语法 | Node `--check` 通过 |
| 三份嵌入 JSON | 与冻结源文件精确一致 |
| 源文件哈希 | 板框／艺术 SHA-256 均与 Phase-2 报告一致 |
| 板框闭合 | 最大间隙约 `8.88e-16 mm` |
| 艺术数量 | 暗纹 48、主丝印 9、ENIG 4，默认 HASL 关闭 ENIG |
| 铜艺术最小间距 | 约 0.337234 mm，≥0.20 mm |
| 铜艺术最小板边净空 | 约 2.160 mm，≥0.30 mm |
| 铜艺术到 NPTH 孔边净空 | 约 3.769698 mm，≥1.0 mm |
| 丝印最小板边净空 | 约 1.260 mm，≥0.50 mm |
| 丝印到 NPTH 中心最小距离 | 约 6.600187 mm，≥3.10 mm |
| 候选布局 | 21／21 唯一组合通过保守包络检查 |
| 正／负例 | 13 项通过：DRC 通过与违规／不完整／未知状态、PNG 有效／低分辨率／CRC、Gerber 全层／缺 NPTH、跨孔几何、圆角板外、同网连接图／孤岛 |

这些结果只证明脚本结构、冻结数据和静态几何。它们不证明真实库封装、A* 在实测焊盘上的成功率、EDA DRC、Gerber 内容或装配可制造性。

## 7. 精确 GUI／后续接管清单

构建脚本会把未完成项写入 `guiTakeover`，默认 `status=UNRESOLVED`、`verified=false`。以下门禁未逐项以真实证据关闭前，`pass/releaseReady` 必须保持 false。

| ID／范围 | 坐标或定位 | 必须完成的事项 |
|---|---|---|
| `DRC_RULES` | 整板 `[0,0,42,24]` | 设置并回读：信号宽／间距 ≥0.20 mm、优先间距 0.25 mm、VCC/GND 0.40 mm、过孔 0.60／0.30 mm、铜到板边 ≥0.30 mm、丝印 ≥0.15 mm；重跑完整 DRC。结果需附 `verifiedValuesMm` 和回读证据。 |
| `COURTYARD_<DES>`（9 颗实体） | 使用结果中实际器件锚点；固定包络见第 4.2 节，C1/C2/R2 见 `layout.assignmentMm` | 审查真实封装 courtyard、本体、Pin 1／极性、手焊空间；不能用 Phase-2 矩形签字代替。 |
| `BATTERY_AND_BUZZER_MECHANICAL` | BT1 `[2.2,8.2,25.7,23.3]`；BZ1 `[27.8,10.0,39.8,22.0]` | 核查 23.2±0.3 mm 座体、电池插拔路径、声孔、金属壳禁布和 1:1 Bottom 装配打印。 |
| `NPTH_GEOMETRY`（条件项） | 中心 `(4.5,4.5)`，D3.2 mm | 若创建／回读不一致，手工建立独立非金属化孔，确认无孔外铜环；无论是否出现该项，都须核对导出的 NPTH 钻孔文件并置真实核验证据。 |
| `THERMAL_<endpoint>`（回读失败时） | 每个 GND Pad 的 `thermalRelief.pads[].centerMm`；TP2 固定 `(17.1,6.75)`，其他坐标以实跑 Pad 为准 | 设置 4 向、0.25 mm 连接宽、0.25 mm 隙、90°，重建铺铜。不得凭空填写实体焊盘坐标。 |
| `THERMAL_VISUAL_<endpoint>`（所有 GND Pad） | 同上，逐端点生成 | 目检实际四个铜连接臂；`divergenceAngle=90` 本身不是四臂已形成的证明。 |
| `POLARITY_BT1.1/BT1.2/U1.1`（条件项） | 结果提供基于真实 Pad 的建议坐标 | 仅在自动建议与 Pad 冲突时出现；手工放清晰极性／Pin 1 标记并检查不压盘。 |
| `PCB_TOP_PREVIEW` | 整板 `[0,0,42,24]` | 输出真实 `pcb_top_preview.png`，宽 ≥1200 px；检查板框、暗纹、主丝印、ENIG 模式和铺铜。 |
| `PCB_BOTTOM_PREVIEW` | 整板 `[0,0,42,24]` | 输出真实 `pcb_bottom_preview.png`，宽 ≥1200 px；检查安全字镜像、极性、五盘、走线和丝印。不得用 Phase-2 艺术图替代。 |

另外，`npth.gerberNpthVerified` 初始固定为 false，`topPreviewBase64/bottomPreviewBase64` 初始为 null，`rules.applied/readbackVerified` 初始为 false。只有实际证据齐全后才可由后续评审流程更新这些字段；不得仅编辑 JSON 文字来跳过门禁。

## 8. 真实结果校验器的门禁与输出

后续真实执行产生 `hardware/pcb_build_result.json` 后运行：

```bash
python hardware/run_pcb_verify.py --result hardware/pcb_build_result.json
```

校验器会独立检查：

- 固定工程／PCB 身份、构建完成、43 个 Bottom Pad、11 网络及 NC 覆盖。
- 实际走线宽度、板边、NPTH、异网 Pad／轨迹间距、本体禁布、每网连接图和零飞线。
- 原始 DRC 必须为 `passed`、`failedItems=0`、`totalCount=0`、`violations=[]`。
- 规则回读、所有 GND 热连接参数和四臂目检、双面板 GND 实际填充、无孤岛。
- NPTH 非金属化回读和 Gerber NPTH 证据、48／9 艺术数量与 ENIG 模式。
- Gerber ZIP 顶／底铜、顶／底阻焊、顶／底丝印、板框、PTH、NPTH 文件及 ZIP CRC。
- 两张 PNG 的 base64、chunk CRC、IEND、分辨率且双面哈希不同；PDF 文件头／EOF。
- 所有 GUI 项必须为 `VERIFIED`，构建方和独立校验均满足后才返回退出码 0。

实际解码输出路径：

- `output/gerber/morse-wave-mini-gerber.zip`
- `output/previews/pcb_top_preview.png`
- `output/previews/pcb_bottom_preview.png`
- `output/morse-wave-mini-pcb.pdf`
- 独立报告：`hardware/pcb_real_qa_report.json`

本轮未调用 EDA 构建或任何窗口，未调用下单接口，未执行 `git commit`／`git push`。
