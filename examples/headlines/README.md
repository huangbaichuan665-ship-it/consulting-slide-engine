# “前两类占 80%”，到底是哪一批卡的 80%？

SAP 顾问讲研讨会进度时，常会遇到两个追问。“还剩多少没处理？”“这两类问题占了八成，那八成是怎么算的？”这里用 19 张虚构练习卡，先写出三页能查回原始记录的提纲，再把标题缩到一行需要的字数。

![三页提纲和两句同样长、分母却不同的标题](lesson.svg)

## 先读这三页，再看数字从哪来

| 页 | 可以直接拿来讲的标题 | 回到原始记录怎么查 |
| --- | --- | --- |
| 1 | 期初12张，新收7张，已核9张，期末待核10张 | 期初加新收共 19 张。核完 9 张，待核数比期初净少 2 张 |
| 2 | 10张待核卡中，前两类有8张，占80% | 只看 A 到 J。缺说明的 C、D、F、H、J 有 5 张，待复核的 B、E、I 有 3 张 |
| 3 | 仅看已核9张，用时中位数为乙组6分钟、甲组4分钟 | 只看 K 到 S。乙组中间两项是 5 和 7，甲组中间一项是 4 |

**主持人接下来能做什么？** 先确认谁能补说明、谁能复核。剩余卡的难度还没确认，不能拿已核卡的中位数承诺完成时间，也不能据此给小组排名。

## 一分钟动手

下载完整仓库，在根目录用 Python 3.10 或更高版本运行。用了仓库已有的虚构图表记录。两个新脚本只需标准库，不用安装 PowerPoint 或访问 SAP。老师另行点过期末待核卡，共 10 张。

```bash
python -B -X utf8 skills/sap-bd-storyline/scripts/story.py examples/charts/cards.json --expected-open 10 --brief
python -B -X utf8 skills/sap-bd-storyline/scripts/story.py examples/charts/cards.json --expected-open 10 --out story.json
python -B -X utf8 skills/sap-bd-copy-fit/scripts/shorten.py story.json --limit 24 --out titles.json
python -B -X utf8 skills/sap-bd-copy-fit/scripts/shorten.py story.json --limit 24 --review titles.json
```

第一条直接显示讲稿。第二条保存每页的结论、依据、卡号和待确认事项。后两条生成并复核标题，三页分别为 **23、19、24 个字符**。打开 titles.json 就能复制文字。改用 23 再生成一次，第三页会报 `over_budget`，需要调整版式。指定输出时只写新文件，重做请换新文件名。

## 找出两处改稿错误

[这份模拟改稿](wrong.json)保留了 80%、4 分钟和 6 分钟。先自己读一遍，再运行下面的复核命令。

```bash
python -B -X utf8 skills/sap-bd-copy-fit/scripts/shorten.py story.json --limit 24 --review examples/headlines/wrong.json
```

- 第 1 页没有问题。
- 第 2 页出现 `check:scope`。把范围换成全部 19 张后，8 除以 19 只有约 42.1%。**两种标题恰好都是 19 个字符**，只查长度会放过这个错误。
- 第 3 页出现 `check:group_a` 和 `check:group_b`。两组的分钟数调换了位置。拿组名连着数字一起核对就能找到问题。标签按原稿排列，具体组名请看 protected。

这两页还会提示 `review_wording`。返回 1 代表需要人复核。返回 2 请检查输入和文件名。课堂里的 24 是为了让第三页恰好放下，非通用排版标准。脚本按 Unicode 码点计数，不能判断字体、行宽和实际溢出。

## Bill 的思路

把图拿走，只念标题。听众还知道从哪批记录里挑出了这 8 张吗？再把标题拿走，另一位顾问能按卡号算回 80% 吗？两个方向都能查清，才适合继续精简。遇到并列，标题要保留“并列”。遇到四舍五入，标题要保留“约”。

| 公开方法 | 它着重解决的问题 | 这组练习怎样验证 |
| --- | --- | --- |
| [Slide Deck Builder](https://github.com/SkillMedev/document-studio/blob/3bad79a5947e9fbf5e507acde6c704fe84344348/skills/slide-deck-builder/SKILL.md) | 用每页观点组织整场叙事 | 每一页同时给出证据、不能推出的结论和下一问 |
| [Copy Editing](https://github.com/coreyhaines31/marketingskills/blob/47035bbd89c1b472dc54c011189d234d68e9c234/skills/copy-editing/SKILL.md) | 分轮检查表达是否清楚具体、主张是否有依据 | 从同一份提纲提取受保护的短语，故意换错分母和组名试一次 |
| [python-pptx 的 fit_text](https://github.com/scanny/python-pptx/blob/278b47b1dedd5b46ee84c286e77cdfb0bf4594be/src/pptx/text/text.py) | 按文本框和字体条件计算字号 | 先检查精简后的文字是否保留了事实，装不下就交回排版处理 |

以上仅供比较。新脚本、教学图和测试独立编写，不下载或执行外部工具。脚本读取人工标记的结构，不能辨别原始数据是否真实，也不能替人认定其他改写一定错误。

## 三句可直接使用的提问

- “只给我看三页标题，讲清剩余量、主要原因和已核用时。每页写一句听众可能追问的话。”
- “第二页精简到 19 字，分母、张数和占比都保留。告诉我删了什么。”
- “请把改稿与原稿按页对照。特别检查小组和分钟数有没有配错，证据不足就写待确认。”

只用虚构材料。公开版不含真实业务数据、公司模板、内部调优参数、自动制稿环境或在线服务配置。原作者 Bill。仅限个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等须事先取得 Bill 的书面授权。详细条款见仓库及两个 Skill 目录内的 LICENSE。
