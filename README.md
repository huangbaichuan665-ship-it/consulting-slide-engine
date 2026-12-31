# Consulting Slide Engine · Bill 的 SAP 咨询课件练习

**开完 SAP 研讨会，怎么做出一份同事能接着改、数字也能解释清楚的课件？**

这里有五个 Skill。用虚构练习卡写三页汇报，把长标题改短，核对占比有没有算错。再动手做流程图、表格和图表，检查别人拿到课件后还能不能改。

[汇报故事线](skills/sap-bd-storyline/SKILL.md) · [标题精简](skills/sap-bd-copy-fit/SKILL.md) · [生成课件](skills/visual-deck/SKILL.md) · [选择图表与核对数字](skills/sap-bd-data-visualization/SKILL.md) · [复核可编辑性](skills/slide-editability-review/SKILL.md) · [非商业许可](LICENSE)

**原作者 Bill**　仅供个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得 Bill 的书面授权。

## 汇报练习 · 两句标题一样长，为什么只能留一句？

“全部19张卡中，前两类有8张，占80%”看起来挺顺。可把分母换成 19，8 张只占约 42.1%。顾问把标题改短时，最不能省的是“10张待核卡”这几个字。

![从三页汇报查到两句标题的分母](examples/headlines/lesson.svg)

1. [sap-bd-storyline · 汇报故事线](skills/sap-bd-storyline/SKILL.md)　把同一份记录写成三页讲稿。每页都有听众的问题、可查的卡号和下一步要确认的事。
2. [sap-bd-copy-fit · 标题精简](skills/sap-bd-copy-fit/SKILL.md)　压缩套话，保留分母、单位和限定条件。再试着调换两个小组的用时，看看能否查出来。

[一分钟跑完练习，看看 Bill 怎样复核标题](examples/headlines/README.md) · [查看模拟错稿](examples/headlines/wrong.json)。这两个脚本只用 Python 标准库。文字检查通过后，仍需在实际页面查看换行和字号。

## 图表练习 · 为什么 19 张记录只用 10 张算占比？

SAP 顾问要说明还有哪些提问没核完。19 张练习卡里已经核完了 9 张，剩下 10 张。前两类原因占 8 张，应该用 8 除以 10。

![虚构课堂练习的帕累托图，5 张缺说明，3 张待复核，2 张缺提问人，前两类累计占 80%。](examples/charts/pareto.svg)

[60 秒生成三页可编辑 PPT](examples/charts/README.md) · [虚构记录](examples/charts/cards.json) · [瀑布图](examples/charts/waterfall.svg) · [箱线图](examples/charts/box.svg)

## 课件练习 · 为什么表格点进去变成一张图？

先用[虚构提纲](examples/workshop.html)生成两页课件，再故意把第二页表格换成图片。看看复核脚本能不能指出哪一页出了问题。

下载并解压仓库，进入根目录。需要 Python 3.10 或更高版本。首次请在独立虚拟环境按 [requirements.txt](requirements.txt) 安装依赖。安装需要软件包来源，准备好后下面三条命令可以断网运行，无需 PowerPoint 或 SAP 账号。

```bash
python -B skills/visual-deck/scripts/build.py examples/workshop.html first.pptx
python -B examples/make_revision.py first.pptx second.pptx
python -B skills/slide-editability-review/scripts/slides.py first.pptx second.pptx
```

| 打开哪里 | 试着做什么 | 应该看到什么 |
| --- | --- | --- |
| first.pptx 第 1 页 | 移动中间的复核步骤 | 3 个独立框，2 条连接线的两端都有绑定 |
| first.pptx 第 2 页 | 把最后一格 Open 改成 Answered | 表格里能单独改一个单元格 |
| second.pptx 第 2 页 | 再点同一格 | 这次选中的是一张图片 |
| 命令行的 review | 看标出的页码和原因 | 只提醒第 2 页，表格从 1 到 0，图片从 0 到 1 |

第二条命令专门制造这个问题。第三条预期返回 **1**，表示有项目要复核。把两个参数都换成 first.pptx 应返回 0。返回 2 则要检查输入。重复练习请换新文件名。运行 `python -B -m unittest discover -s tests -v` 可复查示例。

## Bill 的思路

做 SAP 咨询课件时，我会先想下一位接手的人要做什么。他要移动一个步骤，框和箭头就得连着。他要给问题改状态，就应该能点进那一个格子。验收时我会请他亲手改一次。

同样追求可编辑输出的 [ppt-html-skill](https://github.com/positer/ppt-html-skill/blob/19e6e0c5e7234b16fdd5409d58ccb9378f55579d/SKILL.md) 支持更广的 HTML 制稿和反向转换。这里集中练两种常见页面，另附一份故意做坏的版本。你能对照前后两份文件，学会用对象变化定位问题。对象数量一样也可能有问题，最后仍要打开文件操作。

## 可以直接问助手

把相应 Skill 文件夹、脚本和许可一起保留，在支持 Agent Skills 的助手中加载。在线助手对输入的处理取决于服务方，请只用虚构材料。

- “把起草、复核、记录答复画成三个能移动的框。先给我看提纲。”
- “把练习里的问题、负责人和状态做成一张表。还没定的地方写待确认。”
- “比较两版课件，指出哪一页可能把表格换成图片，告诉我怎么验证。”

## 公开范围和许可

提纲练习支持受限的 HTML 片段，输出原生步骤框、连接线和小表格。图表练习接受指定格式的 JSON 或 CSV，输出可分别编辑的图形和文字，改数后须重新生成。全部内容为课堂虚构。未提供企业模板、项目素材、内部调优规则、复杂网页转换或自动排版验收。代码使用 [python-pptx](https://github.com/scanny/python-pptx)、defusedxml 和 Pillow，第三方依赖依各自许可使用。未附带第三方 Skill。

**Bill · Source available for non-commercial use only.** Plan an evidence-based briefing, shorten headlines, build editable workshop slides, check three charts against a fictional card log and detect a table replaced with a picture. Paid consulting, internal business use and resale require prior written permission.

新 Skill、示例、测试及新增说明采用 [Bill 非商业使用许可](LICENSE)。既有发布检查工具与根目录的忽略规则沿用 [MIT 许可](scripts/LICENSE)。旧版已授予的 MIT 权利不变。可通过 [Issues](https://github.com/huangbaichuan665-ship-it/consulting-slide-engine/issues) 询问授权，请勿附上企业资料。本项目由 Bill 独立制作，与 SAP 或 Microsoft 没有隶属或背书关系。
