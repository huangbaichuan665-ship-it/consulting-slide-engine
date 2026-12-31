"""Offline checks using only synthetic classroom cards."""
import csv
import hashlib
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT/"examples/charts"
BUILD = ROOT/"skills/sap-bd-data-visualization/scripts/build_charts.py"


class ChartTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = self.root/"log.json"
        self.out = self.root/"result"
        self.sample = CHARTS/"cards.json"
        self.rows = json.loads(self.sample.read_text(encoding="utf8"))

    def save(self):
        self.data.write_text(json.dumps(self.rows,ensure_ascii=False), encoding="utf8")

    def execute(self, code, path=None, expected=10):
        source = path or self.data
        result = run([sys.executable,"-B","-X","utf8",BUILD,source,self.out,
                      "--expected-open",str(expected)],cwd=self.root,capture_output=True)
        self.assertEqual(result.returncode,code,result.stderr.decode("utf8","replace"))
        if code==0:
            report=json.loads((self.out/"audit.json").read_text(encoding="utf8"))
            self.assertEqual(report["source_sha256"],hashlib.sha256(source.read_bytes()).hexdigest())
            return report

    def test_reconcile_and_review_objects(self):
        audit=self.execute(0,self.sample)
        self.assertEqual(audit["balance"],{"start":12,"new":7,"closed":9,"open":10})
        self.assertEqual([x["count"] for x in audit["pareto"]],[5,3,2])
        self.assertEqual([x["cumulative_pct"] for x in audit["pareto"]],[50,80,100])
        stats={x["group"]:[x[k] for k in ("min","q1","median","q3","max")] for x in audit["minutes"]}
        self.assertEqual(stats,{"甲组":[2,3,4,5,8],"乙组":[3,4.5,6,7.5,9]})
        path=self.out/"workshop.pptx"
        deck=Presentation(path)
        self.assertEqual(len(deck.slides),3)
        with ZipFile(path) as z:
            self.assertFalse(any(n.startswith("ppt/media/") or n.endswith(".bin")
                                 or b"TargetMode=" in z.read(n) for n in z.namelist()))
        targets=[("waterfall.svg","−9"),("pareto.svg","80%"),("box.svg","3 / 4.5 / 6 / 7.5 / 9")]
        for slide,(name,required) in zip(deck.slides,targets):
            texts=[s.text for s in slide.shapes if s.has_text_frame and s.text]
            self.assertIn(required,texts)
            svg=(self.out/name).read_bytes()
            self.assertEqual(svg,(CHARTS/name).read_bytes().replace(b"\r\n",b"\n"))
            self.assertEqual(texts,[e.text for e in ElementTree.fromstring(svg).findall("{*}text")])
        shape=next(s for s in deck.slides[1].shapes if s.has_text_frame and s.text=="80%")
        shape.text="edited"
        deck.save(self.root/"changed.pptx")
        saved=Presentation(self.root/"changed.pptx")
        self.assertIn("edited",[s.text for s in saved.slides[1].shapes if s.has_text_frame])

    def test_wrong_total(self):
        self.execute(2,self.sample,expected=11)
        self.assertFalse(self.out.exists())

    def test_duplicate_or_conflicting_card(self):
        for index,value in [(0,"B"),(1,"other"),(2,""),(3,"甲组"),(4,"3"),(2,"<script>")]:
            self.rows=json.loads(self.sample.read_text(encoding="utf8"))
            self.rows[1][index]=value
            self.save()
            self.execute(2)
            self.assertFalse(self.out.exists())

    def test_csv_and_permutation(self):
        path=self.root/"log.csv"
        with path.open("w",newline="",encoding="utf-8-sig") as f:
            csv.writer(f).writerows([self.rows[0],*reversed(self.rows[1:])])
        report=self.execute(0,path)
        self.assertEqual([x["running"] for x in report["pareto"]],[5,8,10])

    def test_rebuild_after_change(self):
        self.rows[1][2:]=["","甲组","6"]
        self.save()
        self.execute(2)
        report=self.execute(0,expected=9)
        self.assertEqual(report["balance"]["closed"],10)
        self.assertEqual(report["pareto"][1]["cumulative_pct"],88.9)
        self.assertIn("88.9%",(self.out/"pareto.svg").read_text(encoding="utf8"))

    def test_two_categories_use_first_share(self):
        for row in self.rows[1:]:
            if row[2]=="缺提问人":
                row[2]="缺说明"
        self.save()
        report=self.execute(0)
        self.assertEqual([x["cumulative_pct"] for x in report["pareto"]],[70,100])
        svg=(self.out/"pareto.svg").read_text(encoding="utf8")
        self.assertIn("第一类原因占待核卡的 70%",svg)

    def test_small_sample_and_bad_time(self):
        for value in ["0","-1","2.5","", "10 min"]:
            self.rows[-1][4]=value
            self.save()
            self.execute(2)
        self.rows=self.rows[:-3]
        self.save()
        self.execute(2)
        self.assertFalse(self.out.exists())

    def test_equal_times_and_no_incoming(self):
        for row in self.rows[1:]:
            row[1]="start"
            if row[4]:
                row[4]="4"
        self.save()
        audit=self.execute(0)
        self.assertEqual(audit["balance"]["new"],0)
        self.assertTrue(all(x["min"]==x["max"]==4 for x in audit["minutes"]))

    def test_never_overwrite(self):
        self.out.mkdir()
        (self.out/"audit.json").write_bytes(b"keep")
        self.execute(2,self.sample)
        self.assertEqual((self.out/"audit.json").read_bytes(),b"keep")
        self.assertEqual(len(list(self.out.iterdir())),1)


if __name__=="__main__":
    unittest.main()
