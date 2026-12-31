"""Fit classroom headlines to a character budget while retaining marked facts."""
import argparse
import json
from pathlib import Path
import re
import unicodedata


# Only these complete phrases can change. Everything else stays in order.
EDITS = {
    "从课堂记录可以看到，": "",
    "按这次课堂练习的记录，": "",
    "回到本次课堂练习，": "",
    "合计有": "有",
    "，占比为": "，占",
    "分别为": "为",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    value = dict(pairs)
    need(len(value) == len(pairs), "Duplicate JSON key")
    return value


def reject(_):
    raise ValueError("Non-finite JSON number")


def read(path):
    with Path(path).open("rb") as source:
        raw = source.read(262145)
    need(len(raw) <= 262144, "Use a small lesson file (256 KiB max)")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=reject)


def clean(s):
    return (isinstance(s, str) and bool(s) and s == s.strip()
            and all(not unicodedata.category(c).startswith("C") for c in s))


def key(s):
    return clean(s) and re.fullmatch("[a-z][a-z0-9_-]*", s)


def unpack(page):
    need(type(page) is dict and key(page.get("id")), "Check the page ID")
    pieces = page.get("pieces")
    need(type(pieces) is list and clean(page.get("title")), "Supply title and pieces")
    original, compact, locked = [], [], {}
    for position, item in enumerate(pieces):
        need(type(item) is list and len(item) == 2 and key(item[0]) and clean(item[1]),
             "Each piece needs a label and literal text")
        label, words = item
        original.append(words)
        if label == "edit":
            need(words in EDITS, "Only listed neutral phrases can be edited")
            if EDITS[words] == "":
                need(position == 0, "An opening phrase can only be removed at the start")
            else:
                need(locked and position < len(pieces) - 1, "Place a connector between facts")
            compact.append(EDITS[words])
        else:
            need(label not in locked, "Use a unique label for each protected phrase")
            locked[label] = words
            compact.append(words)
    need(locked and "".join(original) == page["title"], "Pieces must reconstruct the original title")
    return "".join(compact), locked


def assess(document, budget, supplied=None):
    need(budget > 0, "Use a positive character budget")
    need(type(document) is dict and type(document.get("pages")) is list and document["pages"],
         "Supply a non-empty pages list")
    if supplied is not None:
        need(type(supplied) is dict and all(key(k) and clean(v) for k, v in supplied.items()),
             "Review a JSON object mapping page IDs to titles")
    results, titles = [], {}
    for page in document["pages"]:
        compact, locked = unpack(page)
        pid, original = page["id"], page["title"]
        need(pid not in titles, "Repeated page ID")
        proposed = original if len(original) <= budget else compact
        candidate = proposed if supplied is None else supplied.get(pid)
        titles[pid] = candidate
        problems = []
        if candidate is None:
            problems.append("missing_page")
        else:
            if len(candidate) > budget:
                problems.append("over_budget")
            cursor = 0
            for label, words in locked.items():
                start = candidate.find(words, cursor)
                if start < 0:
                    problems.append("check:" + label)
                else:
                    cursor = start + len(words)
            if candidate not in (original, compact):
                problems.append("review_wording")
        results.append({"id": pid, "original": original, "compact": compact,
                        "characters": len(candidate) if candidate is not None else None,
                        "protected": locked, "problems": problems})
    if supplied is not None:
        for extra in sorted(supplied.keys() - titles.keys()):
            results.append({"id": extra, "problems": ["extra_page"]})
    ok = not any(row["problems"] for row in results)
    return {"result": "within_budget" if ok else "needs_review", "limit": budget,
            "titles": titles, "review": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story")
    parser.add_argument("--limit", required=True, type=int)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review")
    mode.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        candidate = None
        if args.review is not None:
            candidate = read(args.review)
            need(type(candidate) is dict, "Supply page IDs and titles")
        report = assess(read(args.story), args.limit, candidate)
        ok = report["result"] == "within_budget"
        if ok and args.out:
            text = json.dumps(report["titles"], ensure_ascii=False, indent=2) + "\n"
            with args.out.open("x", encoding="utf8", newline="\n") as output:
                output.write(text)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if ok else 1
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
