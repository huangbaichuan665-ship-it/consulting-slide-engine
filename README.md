# Consulting Slide Engine · Bill 的 SAP 咨询课件练习

**SAP 研讨会结束了，复核人只想把表格里的“待确认”改成“已答复”。为什么点一下，选中的却是一整张图？**

这里有两个 Skill。第一个把几行提纲做成能改字、能移动步骤框的 PowerPoint。第二个对比两版稿子，告诉你先检查哪一页。你可以故意把表格变成图片，看看它能不能找出来。

[生成课件](skills/visual-deck/SKILL.md) · [复核可编辑性](skills/slide-editability-review/SKILL.md) · [虚构提纲](examples/workshop.html) · [非商业许可](LICENSE)

**原作者 Bill**　仅供个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得 Bill 的书面授权。

## 60 秒试一次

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

只支持受限的 HTML 片段，输出原生步骤框、连接线和小表格。未提供企业模板、项目素材、内部调优规则、复杂网页转换或自动排版验收。两页内容均为课堂虚构。代码使用 [python-pptx](https://github.com/scanny/python-pptx)、defusedxml 和 Pillow，第三方依赖依各自许可使用。未附带第三方 Skill。

**Bill · Source available for non-commercial use only.** Build two editable workshop slides, then detect a table replaced with a picture. Paid consulting, internal business use and resale require prior written permission.

新 Skill、示例、测试及新增说明采用 [Bill 非商业使用许可](LICENSE)。既有发布检查工具与根目录的忽略规则沿用 [MIT 许可](scripts/LICENSE)。旧版已授予的 MIT 权利不变。可通过 [Issues](https://github.com/huangbaichuan665-ship-it/consulting-slide-engine/issues) 询问授权，请勿附上企业资料。本项目由 Bill 独立制作，与 SAP 或 Microsoft 没有隶属或背书关系。
