"""Turn a fictional card log into a three-page SAP consulting conversation."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from statistics import median


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read_cards(path, expected):
    with Path(path).open("rb") as source:
        raw = source.read(262145)
    need(len(raw) <= 262144, "Use a small lesson file (256 KiB max)")
    rows = json.loads(raw.decode("utf-8-sig"))
    need(type(rows) is list and rows and rows[0] == ["card", "batch", "reason", "group", "minutes"],
         "Check the five column names")
    seen = set()
    batches = {"start": [], "new": []}
    pending, timed = defaultdict(list), defaultdict(list)
    for line, row in enumerate(rows[1:], 2):
        need(type(row) is list and len(row) == 5 and all(type(v) is str for v in row),
             f"Row {line} needs five strings")
        key, batch, reason, group, minutes = row
        need(re.fullmatch("[A-Z][A-Z0-9]*", key) and key not in seen, f"Check card in row {line}")
        seen.add(key)
        need(batch in batches, f"Check batch in row {line}")
        batches[batch].append(key)
        if reason:
            need(not group and not minutes and re.fullmatch(r"[\u4e00-\u9fffA-Za-z]+", reason),
                 f"Pending row {line} needs one simple reason and no time")
            pending[reason].append(key)
        else:
            need(re.fullmatch(r"[\u4e00-\u9fffA-Za-z]+", group)
                 and re.fullmatch("[1-9][0-9]{0,3}", minutes),
                 f"Completed row {line} needs a group and positive whole minutes")
            timed[group].append([key, int(minutes)])
    need(sum(map(len, pending.values())) == expected, "Independent pending count does not match")
    need(len(pending) >= 2 and len(timed) == 2 and min(map(len, timed.values())) >= 2,
         "Use at least two reasons and two completed groups with two or more cards each")
    return batches, pending, timed


def page(key, question, pieces, proof, sources, caution, follow_up):
    return {"id": key, "question": question, "title": "".join(word for _, word in pieces),
            "pieces": pieces, "proof": proof, "sources": sources, "caution": caution,
            "follow_up": follow_up}


def prepare(path, expected):
    batches, pending, timed = read_cards(path, expected)
    start, added = len(batches["start"]), len(batches["new"])
    done = sorted(key for rows in timed.values() for key, _ in rows)
    closed = len(done)
    need(start + added - closed == expected, "Balance does not reconcile")
    first = page("balance", "核完这么多，手里还剩几张？", [
        ["edit", "从课堂记录可以看到，"], ["opening", f"期初{start}张，"],
        ["added", f"新收{added}张，"], ["closed", f"已核{closed}张，"],
        ["remaining", f"期末待核{expected}张"]],
        f"{start} + {added} - {closed} = {expected}。期末待核数已与另行清点的数量核对。",
        {**batches, "completed": done}, "算净变化还要计入新收的卡。",
        "把已核的卡放到一边，看看余下的卡分别缺什么。")

    ranked = sorted(pending, key=lambda k: (-len(pending[k]), k))
    n = 1 if len(ranked) == 2 else 2
    leaders = ranked[:n]
    subject = "第一类" if n == 1 else "前两类"
    count = sum(len(pending[name]) for name in leaders)
    # Match the public chart exercise at one decimal place.
    display = str(round(100 * count / expected, 1)).removesuffix(".0")
    approx = "约" if 1000 * count % expected else ""
    tied = len(pending[ranked[n-1]]) == len(pending[ranked[n]])
    same_top = len(pending[ranked[0]]) == len(pending[ranked[1]])
    rank = [["category", subject], ["edit", "合计有"]]
    if n == 1 and tied:
        rank = [["category", "两类"], ["tie", "并列，各"]]
    elif same_top:
        rank.insert(0, ["tie", "第一并列，"])
    elif tied:
        rank.insert(0, ["tie", "第二并列，"])
    breakdown = f"{subject}共{count}张" if not tied else (
        f"两类各{count}张" if n == 1 else f"取排序前两类共{count}张，并列处只取到第二位")
    facts = "、".join(f"{k}{len(pending[k])}张" for k in ranked)
    second = page("focus", "待核卡集中在哪些原因？", [
        ["edit", "按这次课堂练习的记录，"], ["scope", f"{expected}张待核卡中，"],
        *rank, ["count", f"{count}张"],
        ["edit", "，占比为"], ["share", f"{approx}{display}%"]],
        f"{facts}。{breakdown}，分母只取{expected}张待核卡。",
        {k: pending[k] for k in ranked},
        "分界处有并列，按名称排仅为展示，不据此决定先后。" if tied else
        "这只说明数量集中在哪些类别。能否处理、谁来处理仍需确认。",
        "先核对并列原因，再讨论分工。" if tied else "建议先核对" + "、".join(leaders) + "的处理条件。")

    # Group labels travel with their own median and sample, even after reordering.
    summary = []
    samples = []
    for group, rows in sorted(timed.items()):
        value = median(minutes for _, minutes in rows)
        summary.append(f"{group}{value:g}分钟")
        samples.append(f"{group}共{len(rows)}张，用时排序为" +
                       "、".join(str(m) for _, m in sorted(rows, key=lambda r: r[1])) + "分钟")
    third = page("time", "已核卡通常用了多久，能据此承诺下一批的完成时间吗？", [
        ["edit", "回到本次课堂练习，"], ["scope", f"仅看已核{closed}张，"],
        ["statistic", "用时中位数"], ["edit", "分别为"],
        ["group_a", summary[0]], ["separator", "、"], ["group_b", summary[1]]],
        "。".join(samples) + "。偶数样本取中间两项的平均值。", dict(timed),
        "仅描述已核样本。不能据此给两组排名或承诺剩余卡的处理时长。",
        "请主持人确认待核卡的难度是否可比，再讨论安排。")
    return {"audience": "SAP 顾问课堂的研讨会主持人",
            "decision": "先核对哪类待核卡，还缺什么信息才能安排下一步？",
            "pages": [first, second, third]}


def brief(story):
    lines = ["# " + story["decision"], "", "听众为 " + story["audience"] + "。"]
    for i, item in enumerate(story["pages"], 1):
        lines.extend(["", f"## {i}. " + item["title"], "", item["question"],
                      "", item["proof"], "", item["caution"], "", item["follow_up"]])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards")
    parser.add_argument("--expected-open", required=True, type=int)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--brief", action="store_true", help="Show the speaking outline as Markdown")
    args = parser.parse_args()
    try:
        result = prepare(args.cards, args.expected_open)
        text = brief(result) if args.brief else json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        need(len(text.encode()) <= 262144, "Split the lesson before handing it over")
        if args.out:
            with args.out.open("x", encoding="utf8", newline="\n") as output:
                output.write(text)
        else:
            print(text, end="")
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
