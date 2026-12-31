---
name: sap-bd-copy-fit
description: Shorten and review SAP consulting slide headlines under a user-specified character limit while preserving scope, numbers, units and caveats. Use for SAP 汇报标题精简、PPT 文案适配、占比口径与改稿复核。仅作离线文本练习。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# 缩短 SAP 汇报标题 · 让读者知道 80% 是谁的 80%

先圈出改掉就会变意思的字。标题写不下，优先去掉开场话。数字、单位、分母、限定条件和给谁算的必须留在一起。

## 接到改稿时

1. 只用虚构材料。先拿到已经核过的原句、来源和标题长度要求。若没有上限，给出长短两版并注明字符数。不要把示例长度当作公司的要求。
2. 把“10 张待核卡”当作一个整体。把组名和所属数字也配成对。将“仅”“约”“至少”“尚未确认”等限制词与它们限定的内容一起保护。
3. 修改时先去掉套话，再压缩连接词。删完还超长，就建议换行或另排一页。不能删掉分母来凑字数。
4. 回读新标题，专门找数字都在但意思变了的情形。调换组名、把“待核”换成“全部”、把“约”删掉都要回到原稿复核。
5. 同时给出原句、缩写、字数、保留了什么和仍需人工确认的地方。字符数符合要求后，还要在目标字体与文本框里检查换行和遮挡。

## 独立练习

用本例保存为 story.json，也可用配套提纲脚本输出的 JSON。每页需要唯一 id、原始 title 和按顺序拼回原句的 pieces。除 edit 外的标签都必须唯一。标签和页名用小写英文字母开头，后接小写字母、数字、短横线或下划线。

```json
{
  "pages": [{
    "id": "focus",
    "title": "按这次课堂练习的记录，10张待核卡中，前两类合计有8张，占比为80%",
    "pieces": [
      ["edit","按这次课堂练习的记录，"], ["scope","10张待核卡中，"],
      ["category","前两类"], ["edit","合计有"], ["count","8张"],
      ["edit","，占比为"], ["share","80%"]
    ]
  }]
}
```

在本 Skill 目录使用 Python 3.10 及以上标准库运行[标题脚本](scripts/shorten.py)。这里选择 19 个字符以演示刚好装下。

```bash
python -B -X utf8 scripts/shorten.py story.json --limit 19 --out titles.json
python -B -X utf8 scripts/shorten.py story.json --limit 19 --review titles.json
```

输出应为“10张待核卡中，前两类有8张，占80%”。把 titles.json 另存一份，把“待核”换成“全部”后使用同样的 review 命令检查副本。应出现 `check:scope`。将上限改为 18 应提示 `over_budget`，不会写出不合格的文件。

## 如何读结果

- 只有三种完整开场白可以去掉，分别是“从课堂记录可以看到，”“按这次课堂练习的记录，”“回到本次课堂练习，”。只能在句首标记一次。若时间或范围会影响结论，应把相应文字标成受保护的事实。其余允许改写的连接词只有“合计有”“，占比为”“分别为”，对应“有”“，占”“为”。原文放得下就保留原文。
- `--review` 接受一个由页名对应到标题的 JSON 对象。它对照原稿检查遗漏、顺序、增页和超长。只自动认可完整原句或脚本给出的精简句。其他写法标记 `review_wording`，交给人判断。
- 返回 0 表示文字检查通过，1 表示需要复核，2 表示输入或文件操作有问题。只写新文件。按 Unicode 码点计数，数字和标点也计入。无法判断原始口径是否真实，不修改 PPT 文件，不测实际像素宽度。

原作者 Bill。仅限个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等须事先取得 Bill 的书面授权。详见[许可](LICENSE)。
