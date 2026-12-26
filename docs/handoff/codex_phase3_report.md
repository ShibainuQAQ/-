## Phase 3-A 第 2 轮实测报告

**真实建图成功，QA 退出码为 0，ERC 仍有 68 条警告。**

| 项目 | 实测结果 |
|---|---|
| projectUuid | `870dbc7b710447098ba4cbff68b8d7ea` |
| 图页 | Schematic1 / P1 |
| 实际放置 | 14 个器件，含 5 个测试点 |
| BOM | 9 颗，8 种 C 号 |
| ERC 错误 | **0** |
| ERC 警告 | **68** |
| 真实 QA | **通过，退出码 0** |
| PNG | 已生成，853,899 字节 |

### ERC 警告明细

| 规则 | 数量 | 涉及对象 |
|---|---:|---|
| `OBJECTOUTSIDESHEET` | 46 | 全部 14 个器件及 32 个网络对象超出图框 |
| `NETOBJECTONGRID` | 22 | BZ1、SW1、D1、R1、C1、C2 及 16 个网络对象存在网格警告 |

图框和网格问题仍需后续整改，当前尚未达到零警告状态。

### 源码修复

`hardware/build_schematic.js`

- 空页检查识别默认 `Drawing-Symbol_A4` 图框及其 32 个附属属性，保留非空拒绝机制。
- U1 第 2、3 脚分别兼容真实库名 `PA13-SWD`、`PA14-SWC`。
- BT1 通过符号 UUID、引脚坐标及电池长短极板几何验证极性，确认 1 正、2 负。
- D1 实测为 1 正、2 负，无须修改。
- 移除导致仅导出测试点的 BOM 过滤参数，重新导出真实 BOM，保留首次导出数据。

`hardware/run_schematic_verify.py`

- 支持真实网表 v2 的 `components` 字典、`props.Designator` 和 `pinInfoMap`。
- 支持 UTF-16 编码及制表符分隔的 BOM。

8 个 BOM C 号均未改变，Python 静态自检通过。直接使用 Node 执行建图脚本会因缺少 EDA 环境而失败。

### 交付文件

- [完整构建结果](hardware/schematic_build_result.json)
- [真实 QA 报告](hardware/schematic_real_qa_report.json)
- [原理图预览 PNG](output/previews/schematic_preview.png)

本轮隔离 CLI 会话已通过 `destroy: true` 关闭。未操作用户原会话，未调用下单或支付 API，未执行 Git 提交或推送。