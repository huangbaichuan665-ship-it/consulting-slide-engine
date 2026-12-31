---
name: slide-editability-review
description: Compare two related PPTX drafts offline and locate lost native tables, text, charts or connectors. Use for SAP 咨询课件改版复核、表格变图片、连线丢失、页序调整。输出逐页证据和手工复核项。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# 改完一版 SAP 咨询课件，哪些地方还改得动？

拿到同一份练习稿的前后两版，先确认顺序、允许变更的页面和应保留的可编辑对象。只处理来源可信的虚构练习 PPTX，不请求企业文件。

## 读取

用 Python 3.10+ 和 defusedxml 0.7.1，在本 Skill 目录运行[对象清点脚本](scripts/slides.py)。

```bash
python -B scripts/slides.py first.pptx second.pptx
```

脚本在本地读取压缩包中的幻灯片顺序、页 ID 和对象结构，不执行宏、不提取图片、不输出原文。退出码 0 表示未触发所列信号，1 表示请复核，2 表示输入无法比较。遇到 2 请先确认文件可读且是受支持的 PPTX。

## 解释结果

1. 先看 review。按页 ID 配对，分别给出原页码和新页码。页面增删或重排时请先核对标题。若另存工具重建了 ID 或两稿来自不同文档，须手工确认对应关系。
2. 对照 before 与 after。统计有文字的形状、表格、图表、图片、连接线和两端引用普通形状的连接线。组合内对象也计数。普通线段可能原本就没有绑定。
3. 例如“第 2 页表格少 1 个，图片多 1 张。请点一下状态这一格，确认能否改字。”如果这是有意加的示意图，保留理由。未核实前只写“待复核”。
4. 在副本里编辑一个单元格、移动一个框、打开图表数据，保存重开。按“页码、对象变化、手工证据、结论、下一步”回复。未实际操作的项目单列。

同一页、同一连接线 ID 的端点引用或显式箭尖类型变化时，check_arrow_or_endpoint 提醒你复核方向。重新画线、样式继承和连接位置变化仍需看图。数量相同也可能有对象被替换。脚本不验证内容、母版、图表数据源、遮挡、只读限制或图片里的字，也不判定每一张图片的用途。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
