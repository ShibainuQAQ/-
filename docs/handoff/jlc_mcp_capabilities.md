# 嘉立创EDA专业版（JLCEDA Pro）MCP 能力矩阵（Phase 0 实测）

- **探测时间**：2026-12-26
- **客户端版本**：JLCEDA Pro `4.1.126.e878aa07`（大陆版 `lceda-pro`，构建 `v41.2.1-jlc-sa-win-x64.6`）
- **可执行文件路径**：`C:/111/eda/lceda-pro/lceda-pro.exe`（已加入 `PATH`）
- **MCP 协议**：`stdio`（`lceda-pro.exe --mcp stdio`，`protocolVersion: 2025-06-18`）
- **Codex CLI 实测参数**：
  - 版本：`codex-cli 0.174.0`
  - 模型与思考档位：`-m gpt-6.3-astra -c 'model_reasoning_effort="low"'`
  - **关键实测结论**：在 `codex exec` 非交互模式下，默认 `approval=on-request` 与 `-c 'approval_policy="never"'` 均会拒绝调用 `easyeda` MCP 工具；必须使用 **`--approve-for-me --trust`**（保持 `workspace-write` 沙箱）方可成功执行 `easyeda` MCP 调用。
  - 网络说明：本机 Codex CLI 的 Responses WebSocket 握手超时，会自动回退至 HTTPS 通道（单轮启动延迟约 30–40 秒）。

---

## 一、实测可见的 MCP 工具清单（共 3 个元工具）

通过 Codex CLI 宿主工具表与直接向 `lceda-pro.exe --mcp stdio` 发送 `initialize` + `tools/list` 双重核验：

| MCP 工具名 | 必填参数 | 全部参数 | 说明与调用风格 |
|---|---|---|---|
| `lceda-pro.help` | 无 | `path?: string` | 查询顶层命令或子命令树（点分路径，如 `session`、`mode`、`doc`、`invoke`） |
| `lceda-pro.discover` | `query` | `query: string`, `limit?: number` | 按英文关键词检索命令路径 |
| `lceda-pro.call` | `path` | `path: string`, `input?: object` | 执行指定点分路径命令（**注意：路径使用 `.` 分隔，如 `mode.query`、`session.list`，使用 `/` 会返回 `NOT_FOUND`**） |

### 实测已注册的顶层/子命令路径

- `doctor`：探测本地桥接服务（Codex CLI 通过 `--approve-for-me` 实测通过：`endpoint: "JLCEDAPro38f0546e"`, `connected: true`, `bridgeVersion: "4.1.126.e878aa07"`, `versionMatch: true`）
- `mode.query` / `mode.switch`：实测当前运行模式为 **`ONLINE`**（在线模式不可切换为 `offline`/`half_offline`）
- `session.list` / `session.close` / `session.abort`：实测发现 1 个用户已打开会话（`origin: "user"`, `title: "摩斯声波 | 嘉立创EDA(专业版) - V4.1.126"`, `sessionId: "e340573f-d5ce-4715-9410-218c701ba60c"`）；全程未触碰该窗口
- `open`：打开已有工程或空白编辑器（支持 `--headless`）
- `invoke`：在目标 `session` 的编辑器上下文中执行异步 JavaScript 代码（`eda.*` API，支持 `--code` / `--code-file` / `--args` / `--timeout`）
- `functions`：列出扩展函数索引
- `doc.api` / `doc.external` / `doc.format`：查询 `eda.*` API 参考、外部扩展 API 及 `.esch2`/`.epcb2` 设计格式
- `format.validate`：校验生成的 `.esch2`/`.epcb2`/`.epan2` 源数据流

---

## 二、核心设计能力矩阵（基于 `lceda-pro 4.1.126` 实测 `doc api`）

所有原理图/PCB 设计操作均通过 MCP 的 `lceda-pro.call(path="invoke", input={...})` 在编辑器上下文中调用 `eda.*` 异步 JS API 实现：

| # | 能力项 | Source API（快路径） | Canvas / 文档 API | 实测结论与注意事项 |
|---|---|---|---|---|
| 1 | 独立工程创建 | Alpha（文档未完整公开） | `DMT_Project.createProject` (`eda.dmt_Project`) | 支持；创建后需 `await eda.dmt_Project.waitForReady(...)`。严禁覆盖用户现有工程 |
| 2 | 原理图器件放置 | `SCH_SourcePrimitiveComponent` (`eda.sch_SourcePrimitiveComponent`) | `SCH_PrimitiveComponent` | 优先 Source API（支持 `add`/`addNetFlag`/`update`/`get`）；写入后需等待一致性屏障 |
| 3 | 原理图连线与网络标签 | `SCH_SourcePrimitiveWire` + `SCH_SourcePrimitiveAttribute` + `SCH_SourcePin.getGeometry` | `SCH_PrimitiveWire` | Source 导线不自动吸附，需用 `getGeometry` 精确对齐引脚端点 |
| 4 | 原理图网表生成与读取 | `ISCH_SourceNetlist*` 区域查询 | `SCH_Netlist.getNetlist` / `SCH_ManufactureData.getNetlistFile` | Source 写入后需调用 `SCH_Document.waitForAllDocsConsistent()` 再读网表 |
| 5 | 原理图 ERC / DRC | `ISCH_SourceDrcCheckResult` / `ISCH_SourceDrcViolation` | `SCH_Drc.check` (`eda.sch_Drc`) | 支持自动检查并返回错误条目（`ISCH_DrcError`） |
| 6 | PCB 板框绘制 | PCB Source 为 Alpha | `PCB_PrimitivePolyline` / `PCB_PrimitiveLine` / `PCB_PrimitiveRegion` | 通过 Canvas API 在板框层绘制严格闭合折线/圆弧轮廓；无需依赖外部导入即可精确控坐标 |
| 7 | DXF 艺术层导入 | 无直接 DXF 几何导入 API | `PCB_ManufactureData` 仅见 `getDxfFile`（导出）与 `importDxfConfigFile`（导出配置） | **关键边界**：API 侧无直接导入外部 `.dxf` 图形到板层的公开方法；艺术层与板框应优先由 Python 解析矢量坐标并通过 JS `invoke` 直接生成 `PCB_PrimitivePolyline` / `PCB_PrimitiveFill` / `PCB_PrimitiveString` / `PCB_PrimitiveImage`，或保留 GUI 手工导入 DXF 降级清单 |
| 8 | SVG 艺术层导入 | 无直接 SVG 文件导入 API | `PCB_MathPolygon.convertImageToComplexPolygon` + `PCB_PrimitiveImage` (`TPCB_LayersOfImage`) | 支持通过多边形/图像图元或 Python 矢量转原生折线/填充图元写入丝印/铜皮/开窗层 |
| 9 | PCB 器件布局与焊盘 | PCB Source 为 Alpha | `PCB_PrimitiveComponent` / `PCB_PrimitivePad` | 支持设置坐标、旋转、图层（Bottom Layer）与焊盘/非金属化孔（`EPCB_PrimitivePadHoleType`） |
| 10 | PCB 布线 | PCB Source 为 Alpha | `PCB_PrimitiveLine` / `PCB_PrimitiveVia` / `PCB_Document.startAutoRouting` | 优先脚本显式走线控制（避免长时自动布线）；支持过孔与线宽精确设定 |
| 11 | PCB 铺铜与花焊盘 | PCB Source 为 Alpha | `PCB_PrimitivePour` (`rebuildCopperRegion`) / `PCB_PrimitivePoured` / `IPCB_PrimitivePadHeatWelding` | 支持创建覆铜区、重建覆铜及热焊盘（十字散热花焊盘）参数 |
| 12 | PCB 规则设置与 DRC | 无 | `PCB_Drc.check` / `checkDetailed` / `getDrcResult` / `overwriteCurrentRuleConfiguration` | 支持完整 DRC 规则覆写与详细违规项输出（`IPCB_DrcViolation`） |
| 13 | PDF 导出 | — | `PCB_ManufactureData.getPdfFile` / `SCH_ManufactureData.getExportDocumentFile` | 支持 |
| 14 | 预览图导出 | — | `SCH_ManufactureData.getPngFile` / `DMT_EditorControl.getCurrentRenderedAreaImage` / `PCB_RayTracerEngine.exportImage` | 支持原理图 PNG、画布渲染图与 PCB 光追预览图 |
| 15 | BOM 导出 | — | `SCH_ManufactureData.getBomFile` / `PCB_ManufactureData.getBomFile` / `getInteractiveBomFile` | 支持 |
| 16 | 网表导出 | — | `SCH_ManufactureData.getNetlistFile` / `PCB_ManufactureData.getNetlistFile` | 支持 |
| 17 | Gerber 导出 | — | `PCB_ManufactureData.getGerberFile` / `getManufactureData` | 支持按层配置导出（`IPCB_ManufactureDataGerberLayerConfig`） |
| 18 | 钻孔文件导出 | — | 随 `getGerberFile` / `getManufactureData` 制造包导出（Phase 4/6 导出后实测校验钻孔文件存在） | 需在 Phase 4/6 落地文件校验确认 `.drl`/Excellon 包含在包内 |

---

## 三、安全禁用接口清单（红线）

实测确认 `PCB_ManufactureData` 与 `SCH_ManufactureData` 暴露了以下下单/支付入口，**本项目全流程严禁调用**：
- `placePcbOrder`、`placeComponentsOrder`、`placeSmtComponentsOrder`、`place3DShellOrder`
- `getPcbOrderUrl`、`getComponentsOrderUrl`、`getSmtComponentsOrderUrl`、`getLayoutOrderUrl`、`get3DShellOrderUrl`
