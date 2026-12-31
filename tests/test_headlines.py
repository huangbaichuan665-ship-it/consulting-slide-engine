"""Run the public headline exercises end to end from an unrelated directory."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "skills/sap-bd-storyline/scripts/story.py"
FIT = ROOT / "skills/sap-bd-copy-fit/scripts/shorten.py"
CARDS = ROOT / "examples/charts/cards.json"
WRONG = ROOT / "examples/headlines/wrong.json"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


class Headlines(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.story = self.tmp / "story.json"
        self.out = self.tmp / "titles.json"

    def save(self, obj):
        file = self.tmp / "input.json"
        file.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf8")
        return file

    def call(self, code, *args):
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", *map(str, args)],
                           cwd=self.tmp, capture_output=True)
        err = p.stderr.decode("utf8", "replace")
        self.assertEqual(p.returncode, code, err)
        self.assertNotIn("Traceback", err)
        return p.stdout.decode("utf8")

    def outline(self):
        self.call(0, STORY, CARDS, "--expected-open", 10, "--out", self.story)
        return read(self.story)

    def adapt(self, budget=24, code=0, *options):
        return json.loads(self.call(code, FIT, self.story, "--limit", budget, *options))

    def test_populations_and_decision(self):
        before = CARDS.read_bytes()
        doc = self.outline()
        a, b, c = doc["pages"]
        self.assertEqual([a["id"], b["id"], c["id"]], ["balance", "focus", "time"])
        self.assertIn("12 + 7 - 9 = 10", a["proof"])
        self.assertEqual({k:len(v) for k,v in b["sources"].items()},
                         {"缺说明":5, "待复核":3, "缺提问人":2})
        pending = {card for group in b["sources"].values() for card in group}
        timed = {card for group in c["sources"].values() for card, _ in group}
        self.assertEqual(pending, set("ABCDEFGHIJ"))
        self.assertEqual(timed, set("KLMNOPQRS"))
        self.assertEqual(timed, set(a["sources"]["completed"]))
        self.assertIn("甲组4分钟", c["title"])
        self.assertIn("乙组6分钟", c["title"])
        self.assertEqual(CARDS.read_bytes(), before)

    def test_readable_brief(self):
        brief = self.call(0, STORY, CARDS, "--expected-open", 10, "--brief")
        doc = self.outline()
        self.assertIn(doc["decision"], brief)
        self.assertEqual(brief.count("\n## "), 3)
        for page in doc["pages"]:
            for key in ("question", "title", "proof", "caution", "follow_up"):
                self.assertIn(page[key], brief)

    def test_bad_count_and_bad_rows_block_writes(self):
        self.call(2, STORY, CARDS, "--expected-open", 11, "--out", self.story)
        for row in (["B","start","缺说明","",""], ["A","new","未核","甲组","2"],
                    ["A","start","","甲组","-1"], ["A","start","待核","","\n"],
                    ["A","new","缺说明","",False], ["A","extra","缺说明","",""]):
            data = read(CARDS)
            data[1] = row
            self.call(2, STORY, self.save(data), "--expected-open", 10, "--out", self.story)
        self.assertFalse(self.story.exists())

    def test_tie_and_two_reasons(self):
        rows = read(CARDS)
        rows[3][2] = "缺提问人"
        page = json.loads(self.call(0, STORY, self.save(rows), "--expected-open", 10))["pages"][1]
        self.assertIn("并列", page["caution"])
        self.assertIn("第二并列", page["title"])
        self.assertIn("70%", page["title"])
        for row in rows[1:]:
            if row[2] == "缺提问人":
                row[2] = "缺说明"
        page = json.loads(self.call(0, STORY, self.save(rows), "--expected-open", 10))["pages"][1]
        self.assertIn("第一类", page["title"])
        self.assertIn("70%", page["title"])

    def test_tie_survives_shortening(self):
        rows = read(CARDS)
        for row in rows[1:]:
            if row[2] and row[2] != "缺说明":
                row[2] = "待复核"
        self.call(0,STORY,self.save(rows),"--expected-open",10,"--out",self.story)
        titles = self.adapt(24)["titles"]
        self.assertEqual(titles["focus"], "10张待核卡中，两类并列，各5张，占50%")
        titles["focus"] = titles["focus"].replace("并列，", "")
        issues = self.adapt(24,1,"--review",self.save(titles))["review"][1]["problems"]
        self.assertIn("check:tie", issues)

    def test_top_three_tied(self):
        rows = read(CARDS)
        for i, row in enumerate(rows[1:10]):
            row[2] = ["缺说明", "缺提问人", "待复核"][i % 3]
        rows[10][2] = "待补充"
        self.call(0,STORY,self.save(rows),"--expected-open",10,"--out",self.story)
        self.assertIn("第一并列", self.adapt(24)["titles"]["focus"])
        self.assertIn("60%", self.adapt(24)["titles"]["focus"])

    def test_reorder_and_even_sample(self):
        rows = read(CARDS)
        rows[-1][-1] = "4"
        doc = json.loads(self.call(0, STORY, self.save([rows[0]] + rows[:0:-1]), "--expected-open", 10))
        self.assertIn("乙组4.5分钟", doc["pages"][2]["title"])
        self.assertIn("甲组4分钟", doc["pages"][2]["title"])

    def test_exact_fit_and_one_character_short(self):
        doc = self.outline()
        result = self.adapt(24, 0, "--out", self.out)
        self.assertEqual([p["characters"] for p in result["review"]], [23,19,24])
        self.assertEqual(read(self.out)["focus"], "10张待核卡中，前两类有8张，占80%")
        self.assertEqual(self.adapt(24, 0, "--review", self.out)["result"], "within_budget")
        self.assertEqual(self.adapt(80)["titles"], {p["id"]:p["title"] for p in doc["pages"]})
        smaller = self.tmp / "smaller.json"
        failure = self.adapt(23, 1, "--out", smaller)
        self.assertEqual(failure["review"][2]["problems"], ["over_budget"])
        self.assertFalse(smaller.exists())

    def test_denominator_and_swapped_values(self):
        self.outline()
        result = self.adapt(24, 1, "--review", WRONG)
        a,b,c = [r["problems"] for r in result["review"]]
        self.assertEqual(a, [])
        self.assertIn("check:scope", b)
        self.assertTrue({"check:group_a","check:group_b"} <= set(c))

    def test_missing_extra_pages_and_new_meaning(self):
        self.outline()
        data = self.adapt()["titles"]
        data["another"] = data.pop("balance")
        data["focus"] = "并非" + data["focus"]
        result = self.adapt(40, 1, "--review", self.save(data))
        by_id = {row["id"]:row["problems"] for row in result["review"]}
        self.assertIn("missing_page", by_id["balance"])
        self.assertIn("extra_page", by_id["another"])
        self.assertIn("review_wording", by_id["focus"])

    def test_keep_conditions_and_refuse_unauthorized_deletion(self):
        parts = [["edit","从课堂记录可以看到，"],["scope","仅本轮"],["limit","至少3张"],["state","尚未确认"]]
        page = {"id":"one","title":"".join(p[1] for p in parts),"pieces":parts}
        def check(code):
            return self.call(code, FIT, self.save({"pages":[page]}), "--limit", 12)
        self.assertEqual(json.loads(check(0))["titles"]["one"], "仅本轮至少3张尚未确认")
        parts[-1][0] = "edit"
        check(2)
        parts[-1][0] = "limit"
        check(2)
        parts.pop()
        check(2)

    def test_do_not_remove_context_mid_sentence(self):
        intro = ["edit", "按这次课堂练习的记录，"]
        for parts in ([["earlier","上次待核3张，"],intro,["current","待核5张"]],
                      [intro,intro,["current","待核5张"]]):
            page = {"id":"compare","pieces":parts,"title":"".join(s for _,s in parts)}
            src = self.save({"pages":[page]})
            self.call(2, FIT, src, "--limit", 13, "--out", self.out)
            self.assertFalse(self.out.exists())

    def test_bad_files_and_repeated_ids(self):
        doc = self.outline()
        doc["pages"].append(doc["pages"][0])
        self.call(2,FIT,self.save(doc),"--limit",24)
        self.call(2,FIT,self.story,"--limit",0)
        for raw in ('{"time":"A","time":"B"}', 'null', '["a"]', '{"bad":NaN}', json.dumps({"a":chr(8203)})):
            self.out.write_text(raw,encoding="utf8")
            self.call(2,FIT,self.story,"--limit",24,"--review",self.out)

    def test_files_stay_unchanged(self):
        self.outline()
        before = self.story.read_bytes()
        self.call(2,STORY,CARDS,"--expected-open",10,"--out",self.story)
        self.call(2,FIT,self.story,"--limit",24,"--out",self.story)
        self.assertEqual(self.story.read_bytes(), before)

    def test_each_skill_can_run_alone(self):
        def example(script):
            md = (script.parents[1]/"SKILL.md").read_text(encoding="utf8")
            sample = json.loads(re.search(r"\x60{3}json\n(.*?)\n\x60{3}",md,re.S).group(1))
            return self.save(sample)
        doc = json.loads(self.call(0, STORY, example(STORY), "--expected-open", 3))
        self.assertIn("约66.7%", doc["pages"][1]["title"])
        copy = example(FIT)
        fitted = json.loads(self.call(0, FIT, copy, "--limit", 19))
        self.assertEqual(fitted["titles"]["focus"], "10张待核卡中，前两类有8张，占80%")
        self.call(1, FIT, copy, "--limit", 18)


if __name__ == "__main__":
    unittest.main()
