"""Offline regression tests, all inputs are synthetic."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

from pptx import Presentation

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/"skills/visual-deck/scripts/build.py"
CHECK=ROOT/"skills/slide-editability-review/scripts/slides.py"
FIXTURE=ROOT/"examples/workshop.html"


class Slides(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work=Path(tmp.name)
        self.a, self.b=self.work/"a.pptx",self.work/"b.pptx"

    def cli(self, expected, *args):
        r=run([sys.executable,"-I","-B","-X","utf8",*args],cwd=self.work,capture_output=True)
        self.assertEqual(r.returncode,expected,r.stderr)
        return r.stdout

    def test_editable(self):
        self.cli(0,BUILD,FIXTURE,self.a)
        report=json.loads(self.cli(0,CHECK,self.a,self.a))
        self.assertEqual(report["review"],[])
        first,second=report["after"].values()
        self.assertEqual(first["bound_connectors"],2)
        self.assertEqual(second["tables"],1)
        self.assertNotIn("Reviewer",str(report))
        deck=Presentation(self.a)
        table=next(s.table for s in deck.slides[1].shapes if s.has_table)
        table.cell(3,2).text="Answered"
        deck.save(self.b)
        self.assertEqual(next(s.table for s in Presentation(self.b).slides[1].shapes
                              if s.has_table).cell(3,2).text,"Answered")
        self.cli(0,CHECK,self.a,self.b)

    def test_lost_table(self):
        self.cli(0,BUILD,FIXTURE,self.a)
        self.cli(0,ROOT/"examples/make_revision.py",self.a,self.b)
        item,=json.loads(self.cli(1,CHECK,self.a,self.b))["review"]
        self.assertEqual(item["after_page"],2)
        self.assertEqual(set(item["reasons"]),{"more_pictures","fewer_tables"})

    def test_reordering(self):
        self.cli(0,BUILD,FIXTURE,self.a)
        deck=Presentation(self.a)
        ids=deck.slides._sldIdLst
        ids.insert(0,ids[1])
        deck.save(self.b)
        changes=json.loads(self.cli(1,CHECK,self.a,self.b))["review"]
        self.assertEqual([x["after_page"] for x in changes],[2,1])
        self.assertTrue(all(x["reasons"]==["moved"] for x in changes))
        self.assertIn("QUESTIONS",Presentation(self.b).slides[0].shapes[0].text)

    def test_removed_tip_without_removing_line(self):
        self.cli(0,BUILD,FIXTURE,self.a)
        deck=Presentation(self.a)
        line=next(s for s in deck.slides[0].shapes if s.name=="Link 2")
        tip=line._element.find(".//{*}tailEnd")
        tip.getparent().remove(tip)
        deck.save(self.b)
        change,=json.loads(self.cli(1,CHECK,self.a,self.b))["review"]
        self.assertEqual(change["reasons"],["check_arrow_or_endpoint"])

    def test_invalid_or_active_input(self):
        html=self.work/"input.html"
        for case in ["<main/>","<script/>","<main>","<main a='1'/>",
                     "<!DOCTYPE main><main/>",FIXTURE.read_text().replace("</tr>","<td>x</td></tr>",1),
                     FIXTURE.read_text().replace("Draft a card","x"*70)]:
            html.write_text(case,encoding="utf8")
            self.cli(2,BUILD,html,self.b)
            self.assertFalse(self.b.exists())
        self.cli(2,CHECK,html,html)

    def test_boundary_and_chinese(self):
        html=self.work/"two.html"
        html.write_text("<main><section><h1>练习</h1><p>记录问题</p><ol><li>提问</li>"
                        "<li>复核</li></ol></section></main>",encoding="utf8")
        self.cli(0,BUILD,html,self.a)
        self.assertEqual(Presentation(self.a).slides[0].shapes[3].text,"提问")

    def test_refuse_overwrite(self):
        self.a.write_bytes(b"keep")
        self.cli(2,BUILD,FIXTURE,self.a)
        self.assertEqual(self.a.read_bytes(),b"keep")


if __name__=="__main__":
    unittest.main()
