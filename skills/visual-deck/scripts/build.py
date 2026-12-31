"""Bill's public HTML exercise. No browser, remote resources or input template."""
import argparse
from io import BytesIO
from pathlib import Path
import sys
from unicodedata import east_asian_width, category

from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt


def check(ok, message):
    if not ok:
        raise ValueError(message)


def content(node, limit):
    check(len(node) == 0, "Inline markup is not supported")
    value = (node.text or "").strip()
    check(value and all(not category(c).startswith("C") for c in value), "Use one nonempty line")
    check(sum(2 if east_asian_width(c) in "WFA" else 1 for c in value) <= limit,
          f"{node.tag} is too long for the practice page")
    return value


def parse(raw):
    check(len(raw) <= 65536, "Expected a small UTF-8 exercise")
    text = raw.decode("utf-8-sig")
    check("<!" not in text and "<?" not in text, "Declarations and comments are unsupported")
    root = ET.fromstring(text, forbid_dtd=True)
    check(root.tag == "main" and 1 <= len(root) <= 12, "Use main with 1 to 12 sections")
    for el in root.iter():
        check(not el.attrib and not (el.tail or "").strip(), "Unexpected attributes or text")
        if len(el):
            check(not (el.text or "").strip(), "Put text inside a leaf element")
    pages = []
    for page in root:
        check(page.tag == "section" and len(page) == 3 and [n.tag for n in page[:2]] == ["h1","p"],
              "Each section needs h1, p and one ol or table")
        title, summary, body = content(page[0], 43), content(page[1], 85), page[2]
        if body.tag == "ol":
            check(2 <= len(body) <= 4 and all(n.tag == "li" for n in body), "Use 2 to 4 steps")
            rows = [content(n, {2:27, 3:20, 4:14}[len(body)]) for n in body]
        else:
            check(body.tag == "table" and 2 <= len(body) <= 6, "Use one header and 1 to 5 data rows")
            cols = len(body[0])
            check(2 <= cols <= 4, "Use 2 to 4 columns")
            rows = []
            for i, row in enumerate(body):
                check(row.tag == "tr" and len(row) == cols, "Ragged or invalid table")
                check(all(n.tag == ("th" if i == 0 else "td") for n in row), "Check table cell types")
                rows.append([content(n, 84 // cols) for n in row])
        pages.append((title, summary, body.tag, rows))
    return pages


INK, TEAL, PALE, WHITE = "172F45", "006C66", "E4F4F1", "FFFFFF"


def paint(frame, value, size, color, *, bold=False, center=False):
    frame.clear()
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.word_wrap = True
    frame.auto_size = None
    para = frame.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    para.space_before = para.space_after = Pt(0)
    run = para.add_run()
    run.text = value
    run.font.name, run.font.size, run.font.bold = "Arial", Pt(size), bold
    run.font.color.rgb = RGBColor.from_string(color)


def text_box(slide, name, rect, value, size, color=INK, bold=False):
    shape = slide.shapes.add_textbox(*map(Pt, rect))
    shape.name = name
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = Pt(0)
    paint(frame, value, size, color, bold=bold)


def flow(slide, labels):
    gap = 52
    width = (864 - gap * (len(labels)-1)) / len(labels)
    boxes = []
    for i,label in enumerate(labels):
        x = 48 + i * (width + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *map(Pt,(x,235,width,110)))
        box.name = f"Step {i+1}"
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor.from_string(TEAL if i==0 else PALE)
        box.line.fill.background()
        box.shadow.inherit = False
        paint(box.text_frame, label, 18, WHITE if i==0 else INK, bold=True, center=True)
        boxes.append(box)
    for i,(left,right) in enumerate(zip(boxes,boxes[1:])):
        arrow = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,0,0,0,0)
        arrow.name = f"Link {i+1}"
        arrow.begin_connect(left,3)
        arrow.end_connect(right,1)
        arrow.line.color.rgb = RGBColor.from_string(TEAL)
        arrow.line.width = Pt(2)
        end = OxmlElement("a:tailEnd")
        end.set("type","triangle")
        arrow.line._get_or_add_ln().append(end)


def matrix(slide, rows):
    frame = slide.shapes.add_table(len(rows),len(rows[0]),*map(Pt,(48,180,864,270)))
    frame.name = "Practice table"
    for i,row in enumerate(rows):
        for j,label in enumerate(row):
            cell = frame.table.cell(i,j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(INK if i==0 else PALE if i%2 else "F2F6F8")
            cell.margin_left = Pt(14)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            paint(cell.text_frame, label, 16, WHITE if i==0 else INK, bold=i==0)


def build(pages):
    deck = Presentation()
    for rel in list(deck.part.rels.values()):
        if rel.reltype.endswith("/printerSettings"):
            deck.part.drop_rel(rel.rId)
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    deck._element.sldSz.set("type","custom")
    deck.core_properties.author = "Bill"
    deck.core_properties.last_modified_by = "Bill"
    deck.core_properties.title = "Practice deck"
    deck.core_properties.comments = ""
    for title, summary, kind, rows in pages:
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        section = "STEPS" if kind=="ol" else "QUESTIONS"
        text_box(slide,"Section",(48,20,864,28),"SAP   /   WORKSHOP PRACTICE   /   "+section,12,TEAL,True)
        text_box(slide,"Title",(48,48,864,57),title,32,INK,True)
        text_box(slide,"Question",(48,105,864,42),summary,17)
        (flow if kind=="ol" else matrix)(slide,rows)
        text_box(slide,"Attribution",(48,484,864,32),"Bill    /    Non-commercial learning only",12,TEAL)
    buf = BytesIO()
    deck.save(buf)
    result = Presentation(BytesIO(buf.getvalue()))
    check(len(result.slides)==len(pages),"Page count changed")
    for slide,(_,_,kind,rows) in zip(result.slides,pages):
        if kind=="table":
            table = next(s.table for s in slide.shapes if s.has_table)
            check([[c.text for c in r.cells] for r in table.rows]==rows,"Table round-trip failed")
        else:
            check([s.text for s in slide.shapes if s.name.startswith("Step ")]==rows,"Step round-trip failed")
    return buf.getvalue()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args=parser.parse_args()
    try:
        check(args.output.suffix.lower()==".pptx", "Use a new .pptx file")
        with args.source.open("rb") as f:
            data=build(parse(f.read(65537)))
        with args.output.open("xb") as f:
            f.write(data)
    except (OSError, ValueError, ET.ParseError, DefusedXmlException) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
