# PCB1 重建与复验记录

2026-12-27 · PCB1 · **G4 HOLD，禁止投板。**

- **P0-01 CLOSED**。GBL 的 D25 为 1.2 × 1.5 mm，TP1、TP3～TP5 的 y 范围为 1.25000～2.75000 mm。TP2 使用 D26，中心 1.99898 mm，高 1.50114 mm，范围为 1.24841～2.74955 mm。GBO 卡扣水平中心线从 x=10.775 到 17.125 mm，y=6.987 mm。最小垂直净距为 6.987 − 2.750 = **4.237 mm**，TP2 为 4.23745 mm。此值仅描述图层纵向间隔，实体金属公差和探针可达性仍需检查。构建参数为竖排 SWD 字标 y=4.15 mm，NO BAT ON 3V3 y=5.85 mm。
- NPTH 钻孔文件包含 `TYPE=NON_PLATED`、`T01C3.20000`、`X4.5Y4.5`。GTS 仅在该孔处闪绘一次，暗纹开窗 0。两份 PTH 钻孔文件去重后共 22 孔。
- **P1-03 CLOSED**。BT1 双正极翼通过焊盘检查。152 条走线、22 条连接，飞线 0。`padsPass`、`routingPass`、`gerberPass`、`pdfPass`、双面预览检查均为 true。
- **P0-02 OPEN**。DRC 仅报 1 条 Import Changes / Netlist Error。需在 GUI 查看差异、核对并受控同步网表，复核规则、四辐热焊盘、器件极性和机械间距，再跑 DRC 与 QA。总 QA 为 false，31 条错误记录，回读报告列出 10 个待办，未涵盖全部人工检查。

本次只执行一次 resetPcb1，关闭 ENIG 点缀。原脚本的异步表达式没有顶层 return，CLI 返回 value=null。hardware/pcb_build_result.json 保存同一窗口的完整回读与重新导出结果，原调用回执在 value.buildInvocation。连接路径按实板线段和过孔构图，同层同网重叠端点合并容差为 0.002 mm。未取得原脚本的完整执行日志或独立云端持久化证明。

- Gerber ZIP SHA-256 `0da93f1e358675fb2bc8d78705cdcaaa64d7ba3b2d4f4241f17e5394c4fae78b`
- PCB PDF SHA-256 `a2e1d9e6cc15b718ee188e5d51d7b65eb255b2f18685df643d3c8151c20c32e2`

专用 CLI 会话已销毁，未操作用户窗口。
