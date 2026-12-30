# 摩斯声波 Morse Wave Mini — Phase 6 终版工程质量保障与人工下单指南

初版日期：2026-12-26；终版复核：2026-12-27  
项目：`morse-wave-mini`  
工程 UUID：`870dbc7b710447098ba4cbff68b8d7ea`  
PCB：`PCB1`／`72f5cdc34da465b1`  
文档状态：**P0=0，七项自动真实 QA 通过；Gate G4 有条件进入人工 GUI 3 分钟终检。总 QA 仍为 `pass=false`，终检未完成前禁止下单，产品、烧录和量产均未放行。**  
安全边界：**绝不自动下单、绝不自动支付；只允许人工完成剩余终检后复核并提交。**

## 1. 项目总览与冻结设计基线

Morse Wave Mini 是 42×24 mm 的 PCB 钥匙扣：CR1632 供电，长按 1.0 s 播放内部 Flash 旋律，单颗黄色背面微光 LED，双 IO BTL 驱动无源压电蜂鸣器。全部 9 颗实体元件位于 Bottom，正面保留声波铜暗纹与白色丝印。

| 项目 | 冻结设计基线 | 证据边界 |
|---|---|---|
| 外形 | 42×24 mm，四角 R3 mm | 真实 GKO 已核实尺寸和圆弧 |
| 叠层／基材 | 双层标准 FR-4，1.6 mm，1 oz | 双层有制造数据；板厚、铜厚须人工下单核对 |
| 表面与颜色 | HASL，绿色阻焊、白色丝印 | 设计／下单参数，Gerber 不证明颜色或表面工艺 |
| 元件 | 9 颗实体元件、8 种唯一 LCSC 料号 | BOM 与原理网表一致；TP1～TP5 不是采购物料 |
| 单板物料估算 | **0.9806 USD／片** | 2026-12-26 冻结顶层单价；不是实时报价 |
| 信号／电源线 | ≥0.20／0.40 mm | 构建记录如此；项目 DRC 规则尚未锁定回读 |
| 过孔 | 0.60／0.30 mm，过孔盖油 | 21 个实际 PTH 过孔（16 信号＋5 缝合）；GTS 无过孔开窗 |
| 挂孔 | 单孔 NPTH Φ3.2 mm，中心 `(4.5,4.5)` | 真实 NPTH 文件已核实；孔边至左／下板边 2.9 mm |
| 测试盘 | 5 个 Bottom 裸盘，约 1.2×1.5 mm，2.0 mm 间距 | 卡扣轮廓中心线至最高铜边的最小名义纵向间隔 4.237 mm，见 §8.2 |
| 艺术 | 48 根盖铜暗纹、9 组主丝印；ENIG 点缀关闭 | 数量与 GTS 已核实；副标题禁布区 0 过孔，P2-01 已关闭 |
| 付费工艺排除 | 不选 ENIG、四层、V-Cut、半孔、盲埋孔 | 免费资格及促销以当次下单页为准 |

> **自动 P0 已清零，但当前 ZIP 尚非自动放行生产包。** P0-01、P0-02、P1-03、P2-01、P2-02 已凭当前文件关闭；DRC 为 `passed / totalCount=0 / failedItems=0`，飞线为 0。仍须完成规则表、8 盘热连接、3D／声孔／1:1 打印等人工终检；总 QA 仍为 `pass=false`。

## 2. Phase 0～Phase 6 门禁与验证总表

| 阶段 | 实测／交付结果 | 当前判定 |
|---|---|---|
| Phase 0 输入与约束 | 确立 42×24 mm、9 颗元件、CR1632、正面艺术、Bottom 元件、安全和禁止自动下单约束 | 输入基线完成 |
| Phase 1 架构／DFM／BOM | 默认方案获 G1 拍板；8 种料号、9 颗实体件，实算 0.9806 USD／片；保留工具链、机械、电气和电芯验证项 | 架构冻结，非投板放行 |
| Phase 2 几何／艺术／旋律 | G2 **29／29 PASS**；R3 板框、NPTH、48／9／4 艺术图元、三张 2460×1580 预览、20.000 s WAV；ENIG 点缀默认关闭 | 自动门禁通过；包络不等于真实封装 |
| Phase 3-A 真实原理图 | 终版交接记录：14 个可转 PCB 对象、43 个逻辑引脚端点（含 11 NC）、11 网络、9 个 BOM 项；ERC **0 Error、0 悬空类警告、1 条 GND `NETOBJECTONGRID` 警告** | 电气连接记录通过；本次未重跑 EDA |
| Phase 3-B 原理图红队 | P0=0、P1=6、P2=3；九轴审查完成 | 仅允许进入 PCB，不是制造放行 |
| Phase 4-A 脚本静态自检 | 21／21 候选包络、19 个反例通过；当前真实构建完成，160 段、16 个信号过孔＋5 个缝合孔、飞线 0 | 静态脚本通过不等于制造放行 |
| Phase 4-A 初版 PCB（历史） | 初版 DRC 总状态 `failed`，有 1 条 `Import Changes`；独立 QA `pass=false`、35 条错误、26 个 GUI 项未解决 | 历史问题，终版见下一行 |
| Phase 4-B · G4 终版 | **P0=0、P1=6、P2=1**；DRC `state=passed / totalCount=0 / failedItems=0`，Netlist Error=0；七项自动真实 QA 全为 `true` | **有条件进入人工 GUI 3 分钟终检**；总 QA `pass=false`，27 条错误记录、26 个 GUI 项未解决，非自动放行 |
| Phase 5 固件静态检查 | **22／22 PASS**；引脚、AF12、旋律、定时、SWD／NRST 保护和 fail-closed 合同通过 | 静态范围通过 |
| Phase 5 主机 GCC 行为测试 | 真实记录使用 GCC，C99 严格警告；彩蛋开／关两种变体各 **9／9 PASS**，编译及运行返回码均为 0 | 主机 mock 通过，不是目标硬件通过 |
| Phase 5 目标固件 | `rmVerified=false`、`targetImageProduced=false`、`realStopCurrentMeasured=false` | **TODO_VERIFY_RM／TOOLCHAIN** |
| Phase 6 终版 QA／BOM | 当前 ZIP／PDF／PNG 已独立复核；本报告与 8 行最终 BOM 已更新 | 文档完成；GUI 终检、首板和量产仍未自动放行 |

### 2.1 真实制造包核验

- ZIP：`output/gerber/morse-wave-mini-gerber.zip`
- 大小：**40,731 字节**；文件数：**15**；`testzip()` 无错误，逐成员重算 CRC32 全部匹配。
- Gerber ZIP SHA-256：`355ab6f706baaeba10d8959438e0b33e0ba1f4a909f3f16b4766548aaaf01146`
- PDF：`output/morse-wave-mini-pcb.pdf`，**499,080 字节**，6 页，文件头／EOF 正常。
- PDF SHA-256：`352e2708f0865c46ab3213ba81c58e3b46ac4aa6328d5b9d98f79a0955787635`
- Top／Bottom PNG 均为 **1881×1203**；Top 408,852 字节，SHA-256 `c8a3d23aaf6060f5ebc606bec6c0eeff0765c804c036bfa45d31ef0c91112d98`；Bottom 640,361 字节，SHA-256 `c96d58de48302a49974105e7c1be64f0f78b4e67ac3feb1af3c3e64cea264d4e`。
- 双面图已目检：副标题未被过孔裁字，测试盘组已离开 BT1 卡扣轮廓区域；仍是二维隔离层视图，须完成 3D／1:1 打印终检。
- 自动 QA 的 `padsPass / routingPass / drcPass / gerberPass / topPreviewPass / bottomPreviewPass / pdfPass` 七项全为 `true`；但总 QA `pass=false`，仍有 27 条错误记录和 26 个未解决 GUI 项。

ZIP 实际成员：

```text
Gerber_TopLayer.GTL
Gerber_BottomLayer.GBL
Gerber_TopSilkscreenLayer.GTO
Gerber_BottomSilkscreenLayer.GBO
Gerber_TopSolderMaskLayer.GTS
Gerber_BottomSolderMaskLayer.GBS
Gerber_BottomPasteMaskLayer.GBP
Gerber_BoardOutlineLayer.GKO
Gerber_DocumentLayer.GDL
Gerber_DrillDrawingLayer.GDD
Drill_PTH_Through.DRL
Drill_NPTH_Through.DRL
Drill_PTH_Through_Via.DRL
FlyingProbeTesting.json
PCB下单必读.txt
```

NPTH 实证：

```text
;TYPE=NON_PLATED
T01C3.20000
X4.5Y4.5
```

两份 PTH 文件包含同一组 **21 个** 0.30 mm 钻孔坐标，独立去重为 21（16 个信号过孔＋5 个 GND 缝合孔）；提交时保留原 ZIP 由厂家 CAM 处理，不手工拼接钻孔文件。GTS 只在 NPTH `(4.5,4.5)` 处有一次闪绘，48 根正面暗纹没有阻焊开窗。

## 3. Kimi 三阶段红队审查闭环台账

“已关闭”只指对应分析或连接检查完成；标为“开放”的项目不得因进入下一阶段而自动消失。

### 3.1 Phase 1 选型与规格审查

| 关键发现 | 处置 | 当前状态 |
|---|---|---|
| `C5292059` TSSOP-20 提供独立 SWD／NRST 和 IO 余量 | 选为主控，禁止固件复用／禁用调试脚 | 引脚基线关闭；工具链开放 |
| ST-Link 的 SWD 电气兼容不等于 PY32 Flash 软件支持 | 空片识别、擦除、重复烧录、NRST 恢复为硬门禁 | **开放** |
| CR1632 座无拉脱力数据，电芯容量／内阻／自放电未选定 | 50 次插拔、甩动、1 m 跌落；电芯 `TODO_VERIFY_DATASHEET` | **开放** |
| FUET-1230 高度 PDF 3.0 mm、JSON 3.3 mm | 按 3.3 mm 预留，实物／最新原厂图复核 | **开放** |
| R2=470 Ω 时理想 BTL 峰值约 13.62 mA；100／220 Ω 不可直接替换 | 冻结两颗 `C17710`，首板测峰值／RMS | 计算关闭；实测开放 |
| C2 直流偏压下有效容量、旧／低温电池压降未知 | 测 VCC 谷值、纹波和复位；不宣称 10 µF 标称值已解决问题 | **开放** |
| 9 颗／8 种、0.9806 USD／片 | 冻结 BOM 与顶层单价；排除电池、PCB、贴片、运费、税费 | 成本快照关闭；实时采购价开放 |

### 3.2 Phase 3-B 原理图九轴审查

| 审查轴 | 结论 | 后续状态 |
|---|---|---|
| CR1632 压降与去耦 | BT1、C1、C2、U1 电源拓扑正确 | 样机压降／复位测试开放 |
| BTL 与 R2 | PA0 直连一端，PA1 经 470 Ω 到另一端，未错并电阻 | 差分波形和双低实测开放 |
| SWD／NRST／BOOT | 独立调试连接正确；BOOT0 默认下拉已有 PDF 证据 | option bytes、烧录恢复开放 |
| 一次性电池反充 | TP1 与电池正极同网，无二极管／OR-ing | 操作控制有效；硬件保护不存在 |
| MCU 绑定／复用 | 20／20 引脚与冻结网表一致，11 个 NC | 终版 PCB `Netlist Error=0`，P0-02 已关闭，见 §3.3 |
| Stop 静态漏电 | 无外部上拉或 LED 常亮路径；4.5 µA 仅为特定典型条件 | 整板 Stop／死压两态实测开放 |
| 按键 | SW1 同侧脚与按下连接关系正确 | 短按、死压、持续挤压测试开放 |
| LED | R1=470 Ω，1=A／2=K，电流方向正确 | PCB／实物方向和微光评审开放 |
| ERC 警告 | 初版曾记录 46 条图框外＋22 条半网格；终版交接记录为 0 Error、0 悬空、1 条 GND `NETOBJECTONGRID` | 当前仅记录终版交接数据，本次未重跑 EDA |

### 3.3 Phase 4-B PCB 红队审查

| ID | 核心发现 | 当前实证／剩余动作 | 状态 |
|---|---|---|---|
| P0-01 | 初版卡扣轮廓穿过测试盘 | GBO 卡扣下横段 `y=6.987 mm`，GBL 最高测试盘铜边 `y=2.75000 mm`，中心线到铜边名义纵向间隔 **4.237 mm**；实体公差和探针空间仍归 GUI／结构检查，见 §8.2 | **CLOSED** |
| P0-02 | 初版 1 条 `Import Changes / Netlist Error` | TP1～TP5 已同步 `Test-Point-0.5mm`；当前 DRC `passed / totalCount=0 / failedItems=0`，`Netlist Error=0` | **CLOSED** |
| P1-01 | 设计规则未按项目目标锁定，丝印检查未验证 | `rules.applied=false`、`readbackVerified=false`；人工设置、回读，改动后重跑完整 DRC | **开放** |
| P1-02 | GND 热连接／四辐条及 BT1 极性未闭环 | 8 盘逐盘目检、极性／Pin 1／安全字复核 | **开放** |
| P1-03 | BT1 双翼模型曾导致焊盘失败、布线漏验 | 44 个物理焊盘通过；160 段、22 条连接通过；七项自动真实 QA 全为 `true`，见 §8.2 | **CLOSED** |
| P1-04 | TP 位号与 SWD 标签挤叠，Bottom 阅读方向未实证 | 高分辨率 2D 图已更新；仍须元件面／1:1 打印确认可读性 | **开放** |
| P1-05 | 插拔、courtyard、侧声孔、3D、保持力未闭环 | 下单前完成 GUI／3D／打印；首板继续结构和机械测试 | **开放** |
| P1-06 | 反充、BTL、电源、声学、Stop 实测未完成 | 单路供电，按首板手册实测 | **开放** |
| P1-07 | RM、目标镜像、PY32 烧录恢复未完成 | 完成目标工具链和真实硬件验证 | **开放** |
| P2-01 | 初版副标题附近盖油过孔影响白字 | 16＋5 个过孔在副标题禁布区内计数为 0；Top 图未见 `72 BPM / MINI` 被过孔裁字 | **CLOSED** |
| P2-02 | 双面预览高度不足且非 3D | 已升级为 **1881×1203** 并目检；2D 证据项关闭，3D 仍归 P1-05 | **CLOSED（2D）** |
| P2-03 | 两份 PTH 文件重复同组过孔 | 当前各列同组 **21 孔**；整包 CAM，去重核对，不手工叠加 | 已记录，上传前再确认 |

**当前分级计数：P0=0、P1=6、P2=1。** “CLOSED”只核销对应缺陷或证据项，不把开放的 GUI、结构、固件和首板实测项一并放行。

## 4. 人工下单前 GUI 3 分钟终检与参数清单

### 4.1 三项剩余 GUI 终检（未完成前禁止下单）

自动 P0 已清零，七项自动真实 QA 已通过；以下是没有自动化完成证据的剩余终检，不是可选优化：

- [ ] **规则表锁定回读**：信号线宽／间距 ≥0.20 mm（间距优先 0.25 mm）、VCC／GND 0.40 mm、过孔 0.60／0.30 mm、铜到板边 ≥0.30 mm、丝印线宽 ≥0.15 mm；启用并检查丝印压盘／压孔。若修改任何规则，重跑完整 DRC，必须仍为 `passed / 0 / 0`。
- [ ] **8 盘热连接 4 辐条目检**：BT1.2、C1.2、C2.2、D1.2、SW1.3、SW1.4、U1.1、TP2.1 逐盘确认 4 辐条、连接宽／间隙约 0.25 mm、90°；同时确认 BT1 正负极、U1 Pin 1、D1 方向和安全丝印。
- [ ] **3D／声孔／1:1 打印**：确认 BT1 实体金属卡扣、courtyard、插拔路径和 TP 探针空间；BZ1 侧声孔无遮挡，NPTH 与金属钥匙环无短路风险；用实际 Bottom 元件面 1:1 打印确认 `NO BAT ON 3V3` 与 `3V3/GND/DIO/CLK/RST` 清晰、方向正确且无位号遮挡。2D PNG 不能替代本项。

任何布局、规则、铺铜或丝印改动都会使当前 ZIP／PDF／PNG 和哈希失效；必须重新导出、重跑七项自动 QA 并复核新文件。上述 3 分钟终检只决定是否可进入首板打样，不关闭 BTL、电源、Stop、声学、烧录恢复、插拔／甩动／跌落等后续实测项。

### 4.2 人工逐项对照下单页

| 参数 | 人工选择／核对 |
|---|---|
| 板层 | **2 层**，不是 4 层 |
| 数量 | 首轮 5 片；不自动追加数量 |
| 尺寸 | 42×24 mm，四角 R3 |
| 材料／板厚 | 标准 FR-4，1.6 mm |
| 铜厚 | 1 oz |
| 阻焊／丝印 | 绿色阻焊、白色丝印 |
| 表面处理 | HASL；按产品要求选有铅或无铅喷锡，**不选 ENIG** |
| 过孔处理 | 双面过孔盖油／塞孔显示按厂家常规盖油选项核对，不选额外付费工艺 |
| 客编 | 选择“指定位置”；Bottom 的 `JLCJLCJLCJLC` 不被裁切、不压声孔／安全字 |
| 钻孔 | 1 个 Φ3.2 mm NPTH，**21 个** Φ0.30 mm PTH 过孔，外径 0.60 mm |
| 拼板／特殊工艺 | 不拼板、无 V-Cut、无半孔、无盲埋孔、无阻抗控制 |
| 上传包 | 当前完整 ZIP 为 40,731 字节，SHA-256 `355ab6f706baaeba10d8959438e0b33e0ba1f4a909f3f16b4766548aaaf01146`；**仅在 GUI 3 分钟终检全部通过且未再改动时上传**。如有改动，上传重新导出并复核的新包 |
| 费用 | 核对当次免费规则、NPTH、客编、HASL、扩展料费、运费和税费；免费资格不作预设 |

**最后一步仍由人完成：逐页预览 Gerber／钻孔和订单参数后才能提交。本报告及任何脚本都不会点击下单或支付。**

## 5. 最终 LCSC BOM 与 5 片备件采购估算

最终可导入表：`output/bom_final_lcsc.csv`。只有 9 颗实体元件／8 行唯一 C 号，不含 TP1～TP5，不含 CR1632 电池本体。

备件规则统一为：**5 片实际用量＋额外完整 1 套装机用量**。因此单件物料购 6 颗，R1／R2 共用料购 12 颗。下表“推荐小计”按冻结顶层单价实算，不使用阶梯价，不是实时采购报价。

| 位号 | 单板数量 | LCSC／MPN | 制造商 | 单价 USD | 推荐数量 | 推荐小计 USD |
|---|---:|---|---|---:|---:|---:|
| U1 | 1 | `C5292059`／PY32F002AF15P6TU | PUYA | 0.2130 | 6 | 1.2780 |
| BZ1 | 1 | `C391037`／FUET-1230 | FUET | 0.4885 | 6 | 2.9310 |
| BT1 | 1 | `C2902337`／MY-1632-03 | MYOUNG | 0.1402 | 6 | 0.8412 |
| SW1 | 1 | `C2681476`／TS3425BA | SHOU HAN | 0.0305 | 6 | 0.1830 |
| D1 | 1 | `C2296`／KT-0805Y | Hubei KENTO Elec | 0.0147 | 6 | 0.0882 |
| R1、R2 | 2 | `C17710`／0805W8F4700T5E | UNI-ROYAL | 0.0028 | 12 | 0.0336 |
| C1 | 1 | `C49678`／CC0805KRX7R9BB104 | YAGEO | 0.0189 | 6 | 0.1134 |
| C2 | 1 | `C15850`／CL21A106KAYNNNE | Samsung Electro-Mechanics | 0.0692 | 6 | 0.4152 |
| **合计** | **9** | **8 种唯一料号** |  | **0.9806／片** | **6 套用量** | **5.8836** |

其中 5 片净用量估算为 4.9030 USD，额外 1 套备件估算为 0.9806 USD。以上不含 CR1632 电池、PCB、贴片／扩展料费、运费和税费；价格、库存和制造商信息源于 2026-12-26 冻结快照，实际采购前须人工核对商品页。

## 6. 一分钟自定义声波与旋律

以下命令在项目根目录 `D:\dsh work\摩斯声波` 执行。已用项目环境 `"D:\python\python.exe"` 实际读取两个脚本的 `--help`，参数如下所述；该环境需保留 Phase 2 已使用的 NumPy／SciPy／Pillow／ezdxf。

### 6.1 替换声波与正面文字

1. 先备份原始 `assets/demo_voice.wav`，再把自定义 PCM WAV 放到该路径。支持 8／16／32-bit PCM，多声道会混为单声道。
2. 执行：

```bash
"D:\python\python.exe" "scripts/audio_to_wave_vectors.py" --wav "assets/demo_voice.wav" --title "MORSE WAVE" --subtitle "72 BPM / MINI" --morse-text "MW"
"D:\python\python.exe" "scripts/generate_board_outline.py"
"D:\python\python.exe" "scripts/verify_geometry.py"
```

生成／更新：

- `assets/front_artwork.dxf`
- `assets/front_artwork.svg`
- `assets/front_artwork_primitives.json`
- `output/previews/front_hasl_green_preview.png`
- `output/previews/front_enig_gold_preview.png`
- `output/previews/mechanical_budget_preview.png`

`ENIG_ACCENTS` 虽保留在源数据中，HASL 默认仍关闭。若 `--wav` 指向不存在文件，脚本会警告并回退到默认演示音频，因此命令中显式传入并检查日志。

### 6.2 修改旋律并生成试听

1. 编辑 `assets/melody_score.json` 的 `title`、`bpm`、`gate_ratio` 和各乐句 `[音符, 拍数]`。
2. 执行：

```bash
"D:\python\python.exe" "scripts/generate_melody.py" --score "assets/melody_score.json" --egg-text "MW"
"D:\python\python.exe" "scripts/verify_geometry.py"
```

默认输出正是：

- C 数据：`firmware/melody.h`
- 试听：`output/previews/melody_preview.wav`

可选参数为 `--bpm`、`--gate-ratio`、`--output-header`、`--output-wav`。默认限制 BPM 68～80、gate ratio 0.68～0.75；每次修改后检查总时长和 `verify_geometry.py` 结果。若改变 BPM，应同步修改声波脚本的 `--subtitle`，避免正面文字与固件不一致。

> 这些命令只更新主机侧资产，不会自动修改当前 EDA PCB，也不会生成可烧录目标镜像。声波变化必须重新进入原生 PCB 构图／DRC／Gerber 流程；旋律变化必须在目标 RM、启动文件、链接脚本和烧录工具链闭环后重新编译、验证和烧录。

## 7. 首次上电、烧录与安全红线速查

完整步骤和记录表见 `docs/bringup_checklist.md`。以下是任何调试前必须复述的铁律：

> **NO BAT ON 3V3：连接 ST-Link 3.3 V 或任何外部供电前，必须取下一次性 CR1632。板上没有充电 IC、反接保护或电源 OR-ing。**

1. **电池全程不装**，按手册顺序焊接，BT1 最后焊；检查 U1、D1、BT1 方向及 VCC－GND 无短路。
2. 首次只用 **3.3 V／20 mA 限流**台式电源。若需要 SWD 信号而由台式电源供电，ST-Link 的 3.3 V 线必须断开。
3. 若由已验证的 ST-Link 方案供电，也只能接这一路 3.3 V；不得再同时接台式电源或电池。PY32 Flash 算法和 connect-under-reset 流程仍是 `TODO_VERIFY_TOOLCHAIN`。
4. 先确认识别、擦除、烧录、校验、完全断电重连和错误固件 NRST 恢复可复现，再开展功能测试。
5. 用差分探头或共地双通道 `A-B` 检查 BTL；普通地夹不得接 BTL 热端。留白、结束和 Stop 前 PA0／PA1 必须双低，蜂鸣器两端 0 V DC。
6. 记录释放／死压两态 Stop 电流、播放平均／峰值、VCC 谷值、复位、声压和听感；4.5 µA 和 5 mA 均不是整板保证值。
7. 换电池测试前，先关闭并移除所有外部供电，确认 VCC 已掉电，再按极性装 CR1632。再次调试前必须先取电池。
8. 短按、上电死压、持续死压不得循环播放；有效长按默认 1.0 s。机械交付前完成插拔、甩动、跌落和声孔／金属环短路检查。

## 8. 最终 QA 结论

- **制造数据证据**：当前 Gerber／钻孔／PDF／双面图已独立复核，ZIP 15 文件及逐成员 CRC、NPTH、GTS、GBO／GBL 坐标、PDF 和 1881×1203 双面图均有实测证据。
- **当前放行结论**：**P0=0、P1=6、P2=1；DRC 0 Error（passed）、飞线 0，七项自动真实 QA 全为 `true`。Gate G4 有条件进入人工 GUI 3 分钟终检；总 QA 仍为 `pass=false`，终检完成前禁止下单，且不构成量产放行。**
- **固件结论**：22 项静态检查及双变体主机行为测试通过，但目标 RM、交叉目标构建、PY32 烧录恢复和真实功耗尚未完成。
- **采购结论**：BOM 数量、真实 C 号和冻结单价已核对；0.9806 USD／片与 5.8836 USD／6 套用量均为重算结果，不是下单报价。
- **执行边界**：本次终版复核未操作 EDA 窗口，未执行 `git commit`／`git push`，未下单或支付。

### 8.1 PCB1 重建与独立复验（历史中间记录）

2026-12-27 · PCB1 · **当时 G4 HOLD，禁止投板。** 本节保留中间版本的 152 段走线、22 孔和旧哈希作为历史脉络；当前终版数据与放行边界以 §8.2 为准。

- **P0-01 CLOSED**。GBL 的 D25 为 1.2 × 1.5 mm，TP1、TP3～TP5 的 y 范围为 1.25000～2.75000 mm。TP2 使用 D26，中心 1.99898 mm，高 1.50114 mm，范围为 1.24841～2.74955 mm。GBO 卡扣水平中心线从 x=10.775 到 17.125 mm，y=6.987 mm。最小垂直净距为 6.987 − 2.750 = **4.237 mm**，TP2 为 4.23745 mm。此值仅描述图层纵向间隔，实体金属公差和探针可达性仍需检查。构建参数为竖排 SWD 字标 y=4.15 mm，NO BAT ON 3V3 y=5.85 mm。
- NPTH 钻孔文件包含 `TYPE=NON_PLATED`、`T01C3.20000`、`X4.5Y4.5`。GTS 仅在该孔处闪绘一次，暗纹开窗 0。两份 PTH 钻孔文件去重后共 22 孔。
- **P1-03 CLOSED**。BT1 双正极翼通过焊盘检查。152 条走线、22 条连接，飞线 0。`padsPass`、`routingPass`、`gerberPass`、`pdfPass`、双面预览检查均为 true。
- **P0-02 OPEN**。DRC 仅报 1 条 Import Changes / Netlist Error。需在 GUI 查看差异、核对并受控同步网表，复核规则、四辐热焊盘、器件极性和机械间距，再跑 DRC 与 QA。总 QA 为 false，31 条错误记录，回读报告列出 10 个待办，未涵盖全部人工检查。

本次只执行一次 resetPcb1，关闭 ENIG 点缀。原脚本的异步表达式没有顶层 return，CLI 返回 value=null。hardware/pcb_build_result.json 保存同一窗口的完整回读与重新导出结果，原调用回执在 value.buildInvocation。连接路径按实板线段和过孔构图，同层同网重叠端点合并容差为 0.002 mm。未取得原脚本的完整执行日志或独立云端持久化证明。

- Gerber ZIP SHA-256 `0da93f1e358675fb2bc8d78705cdcaaa64d7ba3b2d4f4241f17e5394c4fae78b`（历史中间包，已作废）
- PCB PDF SHA-256 `a2e1d9e6cc15b718ee188e5d51d7b65eb255b2f18685df643d3c8151c20c32e2`（历史中间 PDF，已作废）

### 8.2 P0 清零与 DRC 0-Error 终版复核

2026-12-27 · 当前真实文件独立复核 · **P0=0；有条件进入人工 GUI 3 分钟终检，非自动放行。**

1. **构建与 DRC**：`hardware/pcb_build_result.json` 当前记录为 `constructionComplete=true`、160 段走线、22 条连接、16 个信号过孔＋5 个 GND 缝合孔、`ratlines.count=0`、`save.returned=true`。`drc.detailed.state=passed`、`totalCount=0`、`failedItems=0`，包括 `Netlist Error=0`。这只是当前规则配置下的 0 Error；`rules.applied=false`、`readbackVerified=false`，所以 GUI 规则表回读仍是放行动作。
2. **P0-01 CLOSED**：GBO 的 BT1 卡扣下横段为 `G01X1077500Y698700D02*` → `G01X1712500Y698700D01*`，即 `x=10.775…17.125 mm、y=6.987 mm`。GBL 的 D25 为 `1.2×1.5 mm`，TP1／TP3～TP5 铜盘范围 `y=1.25000…2.75000 mm`；TP2 D26 为 `1.19888×1.50114 mm`，中心 `(17.09928,1.99898)`，范围 `y=1.24841…2.74955 mm`。最小名义纵向间隔为 `6.987−2.750=` **4.237 mm**。这是轮廓中心线到铜边的二维名义间隔，未扣丝印线宽，也不证明金属实体最大公差或 3D 空间。
3. **P0-02 CLOSED**：构建记录中 TP1～TP5 为 `Schematic1-synced Test-Point-0.5mm`，终版交接记录载明 11 组端点、43 引脚（含 11 NC）及 9 个 BOM 项匹配；当前 PCB DRC 的 Netlist Error 为 0，原 Import Changes 问题已核销。
4. **P1-03 CLOSED**：44 个物理焊盘通过独立检查，BT1 双正极翼不再触发误报；`padsPass / routingPass / drcPass / gerberPass / topPreviewPass / bottomPreviewPass / pdfPass` 七项全为 `true`。但总 QA 仍为 `pass=false`，有 **27 条错误记录、26 个未解决 GUI 项**，不能写成“QA 全部放行”。
5. **P2-01／P2-02 CLOSED**：逐一检查 21 个过孔，`x=10.6…21.8、y=0.9…2.7 mm` 副标题禁布区内为 0；Top 图中 `72 BPM / MINI` 未被过孔裁字。Top／Bottom PNG 均为 **1881×1203** 并已目检，但仍属二维隔离层视图，机械 3D 和 1:1 打印未自动关闭。
6. **ZIP 实测**：40,731 字节、15 个成员，`testzip()` 无错误且 15 个 CRC32 全部匹配。NPTH 原文含 `TYPE=NON_PLATED`、`T01C3.20000`、`X4.5Y4.5`；GTS 仅在 `(4.5,4.5)` 有一次 D03 闪绘，暗纹及过孔开窗为 0；两份 PTH 文件各含同一组 21 个 Φ0.30 mm 坐标，去重为 21，不手工叠加。
7. **当前终版 SHA-256**：
   - ZIP：`355ab6f706baaeba10d8959438e0b33e0ba1f4a909f3f16b4766548aaaf01146`
   - PDF：`352e2708f0865c46ab3213ba81c58e3b46ac4aa6328d5b9d98f79a0955787635`
   - Top PNG：`c8a3d23aaf6060f5ebc606bec6c0eeff0765c804c036bfa45d31ef0c91112d98`
   - Bottom PNG：`c96d58de48302a49974105e7c1be64f0f78b4e67ac3feb1af3c3e64cea264d4e`
8. **剩余项与 Gate G4**：历史版本记录见上；2026-12-30 针对 skydive 目检发现的 P0/P1 缺陷已完成修复并重新导出，详见 **§8.3**。

### 8.3 2026-12-30 skydive 目检退回修复与重导出记录

依据用户提供的 skydive 只读目检报告（27 项清单），通过 `lceda-pro` CLI（`4.1.126.e878aa07`，`ONLINE` 模式）对云端工程 `morse-wave-mini`（`870dbc7b710447098ba4cbff68b8d7ea`）完成修复并保存（`saveRes=true`）；CLI 临时会话 `423582fa-03f3-4b99-a2cf-58e81fc66918` 已 `--destroy` 关闭。

1. **P0（#01 网表不一致）已修复**：
   - 根因确认：`Schematic1` / `P1`（`74d0e5e4acaaa77b`）内虽保留全部 14 颗器件（`gge1..gge9, gge16..gge20`），但**实测导线数为 `0`、网络标签数为 `0`**，全部引脚 `"net": ""`，导致 `PCB1` GUI DRC 报 `Import Changes / Netlist Error: 1` 且预览试图将 `BT1.1/BT1.2` 清空为 `-`。
   - 修复：保留全部 14 颗器件原 `Unique ID` 不动，按 `SPEC.networks` 重新写入 **32 条正交引线（`LEAD_LENGTH=15`）+ 32 个网络标签 + 11 个 NC 标记**，执行 `waitForPersistReady`、`waitForAllDocsConsistent` 与 `sch_Document.save()`。
   - 实证：原理图网表 `connectedPinCount=32`、**`mismatchCount=0`**（`BT1.1=VCC`、`BT1.2=GND` 等全量匹配）；`sch_Drc.check(true, false, true)` 为 **0 Error**（仅 1 条 `GND` `NETOBJECTONGRID` 警告）；`PCB1` 的 `checkDetailed` 中 **`Netlist Error=0`**。
   - 注：新导出的 `schematic_preview.png`（`2400×1711`）电气连接 100% 正确，个别短引线网络标签文字在图纸上略有视觉贴近（不影响网表与制造）。

2. **P1（#02–05）保守 DRC 规则已锁定并回读**：
   - 通过 `overwriteCurrentRuleConfiguration` 与 `overwriteNetRules` 写入并回读确认（`owCfgOk=true`、`owNetOk=true`）：
     - `Physics.Track.copperThickness1oz`：`minValue = 0.20 mm`、`defaultValue = 0.25 mm`、`maxValue = 2.54 mm`
     - `Physics.Track.power040`（绑定 `VCC`、`GND`）：`minValue = 0.40 mm`、`defaultValue = 0.40 mm`、`maxValue = 2.54 mm`
     - `Physics.Via Size`：`viaOuterdiameterMin = Default = 0.60 mm`、`viaInnerdiameterMin = Default = 0.30 mm`
     - `Spacing.Safe Spacing`（1oz）：`Board Outline` 行 `0.30 mm`、`Copper/Plane Zone` 行 `0.254 mm`、其余 `Track/Pad/TP/Via/Fill` `>= 0.20 mm`；`Track-Track` 先试 `0.25 mm` 触发 10 条 `U1` 扇出违例（`minDistance = 0.200 mm`），按计划回调为 **`0.20 mm`**
     - `Plane.Copper Zone`（单层/多层焊盘热连接）：`connectMode = 0`、`lineClearance = 0.25 mm`、`lineWidth = 0.25 mm`、`lineAngle = 90`
   - 锁定后重跑 `eda.pcb_Drc.checkDetailed({ includeGroups: true })`：**`state: "passed"`、`totalCount: 0`、`failedItems: 0`**（8 个分组全部 `0`）。
   - **仍待人工核验（#07）**：`Silkscreen Analysis`（丝印线宽/压盘/压孔）在规则 JSON 中仍为空数组，须在 GUI 中确认启用状态与无违规。

3. **P1（#19）Bottom 丝印挤叠与警示文字位置已修复**：
   - 隐藏 `TP1–TP5` 默认挤叠的 `Designator` 属性（`valueVisible=false`）。
   - 将竖排 SWD 标签（`3V3 / GND / DIO / CLK / RST`）调整至 `x = 15.1..23.1 mm, y = 3.60 mm, h = 0.75 mm, w = 0.15 mm, rot = 90`。
   - 将 `NO BAT ON 3V3` 调整至 `x = 17.8 mm, y = 5.30 mm, h = 0.80 mm, w = 0.15 mm`（位于 `BT1` 卡扣 `y=6.987 mm` 下方且避开 SWD 标签）。
   - 同步微调位号避免贴边：`C1` -> `(25.1, 1.85 mm)`、`R2` -> `(25.1, 6.55 mm)`、`BT1` -> `(6.2, 6.90 mm)`（均 `h = 0.85 mm, w = 0.15 mm`）。
   - 已核对全部 Bottom 丝印文本与器件位号 `mirror` 属性均为 `false`（JLCEDA Pro 第 4 层背面正读一致）。目检新版 `pcb_bottom_preview.png` 可辨 `TP` 标签与警示语分离清晰，`R2` 位号在 2D 缩略图中贴近焊盘上沿，建议 GUI 终检时复核。

4. **2026-12-30 最新重导出生产包与 SHA-256（取代 §8.2 旧哈希）**：
   - `output/gerber/morse-wave-mini-gerber.zip`：**39,798 字节**，15 文件，`testzip=None`；NPTH 含 `NON_PLATED`、`T01C3.20000`、`X4.5Y4.5`；两份 PTH 去重同组 **21** 孔；GTS `D03=1 / D01=0`；`GBO=20,246 字节`
     - SHA-256：`7e86c64d9b00fa794789674b1a3a3c81cc9942f2c87c5fac2ddaab0a9774aeca`
   - `output/morse-wave-mini-pcb.pdf`：**497,052 字节**（`%PDF-1.4`，EOF 正常）
     - SHA-256：`8f322df95008631ae8f4c438864f818e655b64c1ddd7d6a776ab74083e6cac12`
   - `output/previews/pcb_top_preview.png`：**155,658 字节**，`924×762`
     - SHA-256：`b233e37afdc81292ac12110841160860fd6b8fd02a4361bf0668f97124a7b1c6`
   - `output/previews/pcb_bottom_preview.png`：**235,228 字节**，`924×762`
     - SHA-256：`61d001b68629e98375c9c7a2cb100b0b58efd06f02db242f361a9a2d76532925`
   - `output/previews/schematic_preview.png`：**427,756 字节**，`2400×1711`
     - SHA-256：`8682e2ffc430420247a5df7ab2016183be243f82baef9c223fc2c49c4753ec60`

5. **仍未闭环项（禁止跳过）**：
   - 重新在桌面端/skydive 复核：确认 GUI「导入变更 / DRC」中 `Netlist Error=0` 且 `BT1.1=VCC / BT1.2=GND` 无清除提示；确认 `Silkscreen Analysis`（#07）与 `R2` 位号是否压焊盘；
   - 8 个 GND 焊盘四辐条热连接单层特写目检（#08–15）；
   - `BT1 +/-`、`U1 Pin 1`、`D1 A/K` 单层放大及 `JLCJLCJLCJLC` 边缘复核（#16–18、#20）；
   - 3D 视图复核 `BT1` 实体卡扣与 `NO BAT ON 3V3` 遮挡、`BZ1` 侧声孔、Courtyard、NPTH 钥匙环防短路与 1:1 Bottom 打印（#21–24）；
   - 顶层阻焊 Gerber 48 根暗纹核对、当月免费打板券规则与人工下单、PY32 目标固件编译/烧录及首板实测。
