---
name: visual-deck
description: Build a native editable PPTX from a small HTML outline for a fictional SAP workshop. Use for SAP 咨询课堂的流程页、问题清单、可编辑演示稿。只支持短步骤或小表格，不引入公司模板。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# 把 SAP 咨询练习提纲变成可编辑的幻灯片

先问清读者会后要改哪一格、移动哪个步骤。按这个动作选择页面。只用虚构内容，不收集企业材料。

## 准备提纲

1. 每页只讨论一个问题。步骤有明确先后顺序就用列表，问题、角色和状态需要逐行核对就用表格。缺信息写“待确认”，不要替人下结论。
2. 请使用 UTF-8、符合 XML 规则的 HTML 片段。下面一页可以直接另存为 `lesson.html`。
3. 保留需要编辑的文字。遇到分支、长注释或复杂表头时，先请用户审阅拆页建议。不能悄悄截短原文或贴图。

```html
<main>
  <section>
    <h1>谁来检查练习卡？</h1>
    <p>请复核人说明还缺什么。</p>
    <ol><li>起草</li><li>复核</li><li>记录答复</li></ol>
  </section>
</main>
```

一个 main 含 1 至 12 个 section。每个 section 依次写 h1、p，再写一个 ol 或 table。ol 含 2 至 4 个 li。table 每行用 tr，首行用 th，其余 1 至 5 行用 td，每行同为 2 至 4 列。不加属性、样式、脚本、外链、注释或内嵌标签。文字保持单行，特殊符号按 XML 转义。文件最多 64 KiB。

## 生成和核对

使用 Python 3.10+、python-pptx 1.0.2、defusedxml 0.7.1。从本 Skill 目录运行[生成脚本](scripts/build.py)。

```bash
python -B scripts/build.py lesson.html lesson.pptx
```

输出必须是新文件。若内容过长，报告具体问题，获得确认后拆页。脚本回读步骤与表格文字。请再打开文件核对字形、换行和遮挡，移动步骤并检查箭头，或修改单元格再保存。如未做视觉检查如实说明。回复时给出文件名、页数、每页可改的对象及待确认项。可用 slide-editability-review 核对后续版本。

## 范围

使用 python-pptx 自带空白版式和本练习自定的颜色、字号及容量。仅提供上述两种课堂页型。无网页渲染、模板导入、品牌资源和项目排版规则。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
