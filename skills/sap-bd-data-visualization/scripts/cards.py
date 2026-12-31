"""One fictional workshop log, three views. Reads local UTF-8 JSON or CSV."""
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from statistics import median, quantiles
from unicodedata import east_asian_width

HEADER = ["card", "batch", "reason", "group", "minutes"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(s):
    require(re.fullmatch(r"[\w -]+", s) and s.strip() == s and s[0].isalnum(),
            "Use simple labels without leading or trailing spaces")
    require(sum(2 if east_asian_width(c) in "WFA" else 1 for c in s) <= 12,
            "Shorten the display label or use a table")
    return s


def analyze(rows, expected):
    require(isinstance(rows, list) and rows and rows[0] == HEADER, "Check the five headers")
    require(type(expected) is int and expected >= 0, "Specify the independently expected open count")
    keys = set()
    start = added = 0
    reasons = Counter()
    groups = defaultdict(list)
    for number, row in enumerate(rows[1:], 2):
        require(isinstance(row, list) and len(row) == 5 and all(type(s) is str for s in row),
                f"Row {number}: expected five strings")
        card, batch, reason, group, minutes = row
        require(re.fullmatch(r"[A-Z][A-Z0-9]*", card) and card not in keys,
                f"Row {number}: missing, invalid or repeated card")
        keys.add(card)
        require(batch in ("start", "new"), f"Row {number}: check batch")
        start += batch == "start"
        added += batch == "new"
        if reason:
            require(not group and not minutes, f"Row {number}: open and closed fields conflict")
            reasons[label(reason)] += 1
        else:
            require(group and re.fullmatch(r"[1-9][0-9]{0,3}", minutes),
                    f"Row {number}: supply a group and positive integer minutes")
            groups[label(group)].append(int(minutes))
    closed = sum(map(len, groups.values()))
    end = start + added - closed
    require(end == expected == sum(reasons.values()), "Open count mismatch: check the source and expectation")
    require(2 <= len(reasons) <= 5 and 2 <= len(groups) <= 5,
            "This three-page exercise needs 2 to 5 open reasons and 2 to 5 completed groups")
    cumulative = 0
    ranked = []
    for reason, count in sorted(reasons.items(), key=lambda item: (-item[1], item[0])):
        cumulative += count
        ranked.append({"reason": reason, "count": count, "running": cumulative,
                       "cumulative_pct": round(100*cumulative/end, 1)})
    boxes = []
    for name, values in sorted(groups.items()):
        require(len(values) >= 2, "A group needs at least two observations for this exercise")
        q1, _, q3 = quantiles(values, n=4, method="inclusive")
        boxes.append({"group": name, "n": len(values), "min": min(values), "q1": q1,
                      "median": median(values), "q3": q3, "max": max(values)})
    return {"exercise": "Fictional SAP workshop", "expected_open": expected,
            "balance": {"start": start, "new": added, "closed": closed, "open": end},
            "pareto": ranked, "minutes": boxes,
            "quartiles": "inclusive linear interpolation; whiskers = minimum and maximum"}


def load(path, expected):
    with path.open("rb") as handle:
        raw = handle.read(262145)
    require(len(raw) <= 262144, "Use a small exercise file (256 KiB max)")
    body = raw.decode("utf-8-sig")
    if path.suffix.lower() == ".csv":
        rows = list(csv.reader(io.StringIO(body, newline=""), strict=True))
    else:
        require(path.suffix.lower() == ".json", "Choose .json or .csv")
        rows = json.loads(body)
    result = analyze(rows, expected)
    result["source_sha256"] = hashlib.sha256(raw).hexdigest()
    return result
