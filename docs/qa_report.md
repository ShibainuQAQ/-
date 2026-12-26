# 摩斯声波 Morse Wave Mini — Phase 6 终版工程质量保障与人工下单指南

日期：2026-12-26  
项目：`morse-wave-mini`  
工程 UUID：`870dbc7b710447098ba4cbff68b8d7ea`  
PCB：`PCB1`／`72f5cdc34da465b1`  
文档状态：**QA 汇总已完成；Gate G4 暂缓，产品、烧录和量产均未放行。**  
安全边界：**绝不自动下单、绝不自动支付；只允许人工在关闭阻断项后复核并提交。**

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
| 过孔 | 0.60／0.30 mm，过孔盖油 | 22 个实际 PTH 过孔；GTS 无过孔开窗 |
| 挂孔 | 单孔 NPTH Φ3.2 mm，中心 `(4.5,4.5)` | 真实 NPTH 文件已核实；孔边至左／下板边 2.9 mm |
| 测试盘 | 5 个 Bottom 裸盘，1.2×1.5 mm，2.0 mm 间距 | 最小垂直净距 4.237 mm，见 §8.1 |
| 艺术 | 48 根盖铜暗纹、9 组主丝印；ENIG 点缀关闭 | 数量与 GTS 已核实；局部过孔裁字待优化 |
| 付费工艺排除 | 不选 ENIG、四层、V-Cut、半孔、盲埋孔 | 免费资格及促销以当次下单页为准 |

> **当前版本不能投板。** P0-01 CLOSED（测试盘至 BT1 卡扣轮廓中心线最小垂直净距 4.237 mm），P1-03 CLOSED（真实焊盘与布线 QA 通过）。P0-02 仍有 1 条 Import Changes，待 GUI 核对网表、规则及实物装配。

## 2. Phase 0～Phase 6 门禁与验证总表

| 阶段 | 实测／交付结果 | 当前判定 |
|---|---|---|
| Phase 0 输入与约束 | 确立 42×24 mm、9 颗元件、CR1632、正面艺术、Bottom 元件、安全和禁止自动下单约束 | 输入基线完成 |
| Phase 1 架构／DFM／BOM | 默认方案获 G1 拍板；8 种料号、9 颗实体件，实算 0.9806 USD／片；保留工具链、机械、电气和电芯验证项 | 架构冻结，非投板放行 |
| Phase 2 几何／艺术／旋律 | G2 **29／29 PASS**；R3 板框、NPTH、48／9／4 艺术图元、三张 2460×1580 预览、20.000 s WAV；ENIG 点缀默认关闭 | 自动门禁通过；包络不等于真实封装 |
| Phase 3-A 真实原理图 | 14 个可转 PCB 对象、43 个逻辑引脚端点、11 网络；ERC **0 Error、0 悬空类警告**；另有 46 条图框外＋22 条网格警告 | 电气连接通过，警告分类记录 |
| Phase 3-B 原理图红队 | P0=0、P1=6、P2=3；九轴审查完成 | 仅允许进入 PCB，不是制造放行 |
| Phase 4-A 脚本静态自检 | 21／21 候选包络、13 项正反例通过；真实构建完成，169 段、22 信号过孔、飞线 0 | 静态脚本通过不等于真实 PCB 通过 |
| Phase 4-A 初版 PCB | 已报告几何 DRC 组均为 0；但 DRC 总状态 `failed`，有 1 条 `Import Changes`；独立 QA `pass=false`、35 条错误、26 个 GUI 项未解决 | **未通过** |
| Phase 4-B 初版红队 | **P0=2、P1=7、P2=3**；发现 BT1 卡扣轮廓直接穿过 TP1／TP2，NPTH／ZIP 实测通过 | **G4 暂缓** |
| Phase 5 固件静态检查 | **22／22 PASS**；引脚、AF12、旋律、定时、SWD／NRST 保护和 fail-closed 合同通过 | 静态范围通过 |
| Phase 5 主机 GCC 行为测试 | 真实记录使用 GCC，C99 严格警告；彩蛋开／关两种变体各 **9／9 PASS**，编译及运行返回码均为 0 | 主机 mock 通过，不是目标硬件通过 |
| Phase 5 目标固件 | `rmVerified=false`、`targetImageProduced=false`、`realStopCurrentMeasured=false` | **TODO_VERIFY_RM／TOOLCHAIN** |
| Phase 6 终版 QA／BOM | 本报告与 8 行最终 BOM 已生成；Gerber、NPTH、价格、命令和安全流程已汇总 | 文档完成；产品未放行 |

### 2.1 真实制造包核验

- ZIP：`output/gerber/morse-wave-mini-gerber.zip`
- 大小：43,139 字节；文件数：**15**；CRC 全通过。
- Gerber ZIP SHA-256 `0da93f1e358675fb2bc8d78705cdcaaa64d7ba3b2d4f4241f17e5394c4fae78b`
- PDF：`output/morse-wave-mini-pcb.pdf`，502,546 字节，6 页，文件头／EOF 正常。
- Top／Bottom PNG 均通过尺寸与文件检查，仍需人工复核。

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

两份 PTH 文件包含同一组 22 个 0.30 mm 钻孔坐标，独立去重为 22；提交时保留原 ZIP 由厂家 CAM 处理，不手工拼接钻孔文件。GTS 只在 NPTH 处有一个图形，48 根正面暗纹没有阻焊开窗。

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
| MCU 绑定／复用 | 20／20 引脚与冻结网表一致，11 个 NC | 真实封装 Pad 已读；PCB 网表差异待关闭 |
| Stop 静态漏电 | 无外部上拉或 LED 常亮路径；4.5 µA 仅为特定典型条件 | 整板 Stop／死压两态实测开放 |
| 按键 | SW1 同侧脚与按下连接关系正确 | 短按、死压、持续挤压测试开放 |
| LED | R1=470 Ω，1=A／2=K，电流方向正确 | PCB／实物方向和微光评审开放 |
| ERC 68 条非致命警告 | 46 条图框外＋22 条半网格；0 Error、0 悬空 | 不阻断原理图；文档美化可后续处理 |

### 3.3 Phase 4-B PCB 红队审查

| ID | 核心发现 | 闭环要求 | 状态 |
|---|---|---|---|
| P0-01 | 初版卡扣轮廓穿过测试盘 | 新包最小垂直净距 4.237 mm，见 §8.1 | **CLOSED** |
| P0-02 | 1 条 `Import Changes / Netlist Error` | GUI 差异明细、受控同步、ERC／网表复核 | **开放／投板阻断** |
| P1-01 | 设计规则未按项目目标锁定，丝印检查为空 | 设置、回读、完整 DRC | **开放** |
| P1-02 | GND 热连接／四辐条及 BT1 极性未闭环 | 逐盘目检、补标记 | **开放** |
| P1-03 | BT1 双翼模型 | 真实焊盘与布线复验通过，见 §8.1 | **CLOSED** |
| P1-04 | TP 位号与 SWD 标签挤叠，Bottom 阅读方向未实证 | 重排文字，元件面／1:1 打印 | **开放** |
| P1-05 | 插拔、courtyard、侧声孔、3D、保持力未闭环 | 结构和机械测试 | **开放** |
| P1-06 | 反充、BTL、电源、声学、Stop 实测未完成 | 单路供电，按首板手册实测 | **开放** |
| P1-07 | RM、目标镜像、PY32 烧录恢复未完成 | 完成目标工具链和真实硬件验证 | **开放** |
| P2-01 | 副标题／MW 附近盖油过孔影响白字 | 局部移孔／改线 | **开放** |
| P2-02 | 双面预览高度不足且非 3D | 高分辨率元件面图和 3D | **开放** |
| P2-03 | 两份 PTH 文件重复同组 22 孔 | 整包 CAM，去重核对 | 已记录，上传前再确认 |

## 4. 人工下单前 5 分钟 GUI 终检与参数清单

### 4.1 先完成阻断整改，再谈下单

- [ ] BT1 原厂金属实体／最大公差 courtyard 与 TP1／TP2 任意裸盘有经评审的安全间距，目标 ≥0.5 mm，探针可达；不是只删除丝印。
- [ ] `Import Changes` 差异已逐项查看，确认 11 网络、43 个逻辑端点及 11 个 NC 不变，并已完成受控同步／批准记录。
- [ ] 线宽／间距／电源线／过孔／板边／丝印规则已设置并回读，完整 DRC 无未批准项。
- [ ] 8 个 GND 端点的实际热连接和 4 辐条可见；BT1 正负极、U1 Pin 1、D1 方向正确。
- [ ] `NO BAT ON 3V3`、`3V3/GND/DIO/CLK/RST` 在 Bottom 元件面清晰、方向正确、无位号遮挡。
- [ ] BT1 插拔、BZ1 侧声孔、板边 R3、NPTH、3D 和 1:1 Bottom 打印已检查。
- [ ] 正面 48 根暗纹无开窗；`72 BPM / MINI` 和 MW 附近过孔不再破坏关键白字。
- [ ] 独立 QA 已修正 BT1 双翼模型并全量通过；重新导出 ZIP／PDF／双面高分辨率图，旧哈希作废。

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
| 钻孔 | 1 个 Φ3.2 mm NPTH，22 个 Φ0.30 mm PTH 过孔，外径 0.60 mm |
| 拼板／特殊工艺 | 不拼板、无 V-Cut、无半孔、无盲埋孔、无阻抗控制 |
| 上传包 | 只上传整改后重新导出且通过 G4 的完整 ZIP；当前 43,139 字节包仅为审查证据，**未放行** |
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

- **制造数据证据**：真实 Gerber／钻孔／PDF／双面图存在，ZIP 15 文件、CRC、NPTH、板框和暗纹盖油均已核实。
- **当前放行结论**：**G4 不通过／暂缓**。初审 P0=2、P1=7、P2=3；当前 ZIP 不是已授权生产包。
- **固件结论**：22 项静态检查及双变体主机行为测试通过，但目标 RM、交叉目标构建、PY32 烧录恢复和真实功耗尚未完成。
- **采购结论**：BOM 数量、真实 C 号和冻结单价已核对；0.9806 USD／片与 5.8836 USD／6 套用量均为重算结果，不是下单报价。
- **执行边界**：本任务未操作 EDA 窗口，未执行 `git commit`／`git push`，未下单或支付。

### 8.1 PCB1 重建与独立复验

2026-12-27 · PCB1 · **G4 HOLD，禁止投板。**

- **P0-01 CLOSED**。GBL 的 D25 为 1.2 × 1.5 mm，TP1、TP3～TP5 的 y 范围为 1.25000～2.75000 mm。TP2 使用 D26，中心 1.99898 mm，高 1.50114 mm，范围为 1.24841～2.74955 mm。GBO 卡扣水平中心线从 x=10.775 到 17.125 mm，y=6.987 mm。最小垂直净距为 6.987 − 2.750 = **4.237 mm**，TP2 为 4.23745 mm。此值仅描述图层纵向间隔，实体金属公差和探针可达性仍需检查。构建参数为竖排 SWD 字标 y=4.15 mm，NO BAT ON 3V3 y=5.85 mm。
- NPTH 钻孔文件包含 `TYPE=NON_PLATED`、`T01C3.20000`、`X4.5Y4.5`。GTS 仅在该孔处闪绘一次，暗纹开窗 0。两份 PTH 钻孔文件去重后共 22 孔。
- **P1-03 CLOSED**。BT1 双正极翼通过焊盘检查。152 条走线、22 条连接，飞线 0。`padsPass`、`routingPass`、`gerberPass`、`pdfPass`、双面预览检查均为 true。
- **P0-02 OPEN**。DRC 仅报 1 条 Import Changes / Netlist Error。需在 GUI 查看差异、核对并受控同步网表，复核规则、四辐热焊盘、器件极性和机械间距，再跑 DRC 与 QA。总 QA 为 false，31 条错误记录，回读报告列出 10 个待办，未涵盖全部人工检查。

本次只执行一次 resetPcb1，关闭 ENIG 点缀。原脚本的异步表达式没有顶层 return，CLI 返回 value=null。hardware/pcb_build_result.json 保存同一窗口的完整回读与重新导出结果，原调用回执在 value.buildInvocation。连接路径按实板线段和过孔构图，同层同网重叠端点合并容差为 0.002 mm。未取得原脚本的完整执行日志或独立云端持久化证明。

- Gerber ZIP SHA-256 `0da93f1e358675fb2bc8d78705cdcaaa64d7ba3b2d4f4241f17e5394c4fae78b`
- PCB PDF SHA-256 `a2e1d9e6cc15b718ee188e5d51d7b65eb255b2f18685df643d3c8151c20c32e2`
