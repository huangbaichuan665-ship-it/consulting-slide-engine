"""Design native PowerPoint objects and a matching, static SVG from one layout."""
from io import BytesIO
from math import atan2, degrees, hypot
from xml.etree.ElementTree import Element, SubElement, tostring

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

from cards import require

INK, GREEN, RUST = "163249", "007567", "AE4720"
GREY, RULE = "475F70", "C8D6DB"
FONT = "Microsoft YaHei"


def fmt(v):
    return f"{v:g}"


class Sheet:
    def __init__(self, deck, title, section, caption):
        self.slide = deck.slides.add_slide(deck.slide_layouts[6])
        self.svg = Element("svg", xmlns="http://www.w3.org/2000/svg",
                           width="960", height="540", viewBox="0 0 960 540")
        SubElement(self.svg, "title").text = title
        self.texts = []
        self.bar(0, 0, 960, 540, "FFFFFF")
        self.text(44, 21, 640, 24, "SAP   /   顾问课堂     +     "+section, 13, GREEN, bold=True)
        self.text(680, 21, 236, 24, "虚构练习    ·    Bill", 13, GREY, "right")
        self.text(44, 52, 872, 52, title, 28, bold=True)
        self.text(44, 106, 872, 26, caption, 16, GREY)
        self.bar(44, 149, 872, 1, RULE)
        self.bar(44, 472, 872, 1, RULE)
        self.text(44, 485, 872, 28, "来源   /   虚构练习卡记录      ·      仅限非商业学习、教学与研究", 13, GREY)

    def text(self, x, y, w, h, content, size=16, color=INK, align="left", bold=False):
        s = str(content)
        self.texts.append(s)
        shape = self.slide.shapes.add_textbox(*map(Pt, (x, y, w, h)))
        frame = shape.text_frame
        frame.word_wrap = False
        frame.auto_size = None
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        p = frame.paragraphs[0]
        p.space_before = p.space_after = Pt(0)
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        r = p.add_run()
        r.text = s
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
        r.font.color.rgb = RGBColor.from_string(color)
        pos = {"left": x, "center": x+w/2, "right": x+w}[align]
        anchor = {"left": "start", "center": "middle", "right": "end"}[align]
        SubElement(self.svg, "text", x=fmt(pos), y=fmt(y+h/2+size*.34), fill="#"+color,
                   **{"font-size": str(size), "font-weight": "700" if bold else "400",
                      "text-anchor": anchor, "font-family": FONT+", sans-serif"}).text = s

    def bar(self, x, y, width, height, color, angle=0):
        if width == 0 or height == 0:
            return
        require(width > 0 and height > 0, "Invalid object dimensions")
        rect = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *map(Pt,(x,y,width,height)))
        rect.fill.solid()
        rect.fill.fore_color.rgb = RGBColor.from_string(color)
        rect.line.fill.background()
        rect.shadow.inherit = False
        rect.rotation = angle
        element = SubElement(self.svg, "rect", x=fmt(x), y=fmt(y), width=fmt(width),
                             height=fmt(height), fill="#"+color)
        if angle:
            element.set("transform", f"rotate({fmt(angle)} {fmt(x+width/2)} {fmt(y+height/2)})")

    def line(self, x1, y1, x2, y2, color, thickness=2):
        length = hypot(x2-x1, y2-y1)
        self.bar((x1+x2-length)/2, (y1+y2-thickness)/2, length, thickness,
                 color, degrees(atan2(y2-y1, x2-x1)))


def waterfall(deck, report):
    b = report["balance"]
    s, a, c, e = [b[k] for k in ("start", "new", "closed", "open")]
    page = Sheet(deck, f"待核练习卡从 {s} 张变为 {e} 张", "01    瀑布图",
                 f"期初 {s} 张，加上新收的 {a} 张，再减去已核的 {c} 张。每张卡只计一次。")
    scale = 194/(s+a)
    require(all(not v or v*scale >= 1 for v in (s,a,c,e)), "Use a table for very small changes")
    steps = [("期初待核",0,s,str(s),INK),("新收",s,s+a,"+"+str(a),GREEN),
             ("已核",s+a,e,"−"+str(c),RUST),("期末待核",0,e,str(e),INK)]
    page.bar(64, 402, 832, 1, GREY)
    for i,(name,low,high,value,color) in enumerate(steps):
        x = 100+210*i
        top = 402-max(low,high)*scale
        page.bar(x, top, 130, abs(high-low)*scale, color)
        if i<3:
            page.bar(x+130, 402-high*scale, 80, 1.5, GREY)
        page.text(x-35,top-41,200,36,value,23,color,"center",True)
        page.text(x-35,416,200,30,name,17,INK,"center",True)
    return page


def pareto(deck, report):
    data = report["pareto"]
    n, total = len(data), report["balance"]["open"]
    first = data[0]["count"]
    title = (f"第一类原因占待核卡的 {fmt(data[0]['cumulative_pct'])}%" if n == 2
             else f"前两类原因合计占待核卡的 {fmt(data[1]['cumulative_pct'])}%")
    page = Sheet(deck, title,
                 "02    帕累托图", f"只看期末待核的 {total} 张卡。每张卡归入一个原因，按数量从高到低排列。")
    spacing = 744/n
    page.text(44,163,105,27,"累计占比",14,RUST,bold=True)
    page.text(44,296,105,27,"数量（张）",14,GREEN,bold=True)
    page.bar(147,265,752,1,RULE)
    page.bar(147,401,752,1,GREY)
    page.text(59,253,72,24,"0%",12,GREY,"right")
    page.text(59,191,72,24,"100%",12,GREY,"right")
    page.text(59,389,72,24,"0",12,GREY,"right")
    prior = None
    for i,row in enumerate(data):
        x = 150+spacing*(i+.5)
        y = 265-62*row["running"]/total
        if prior:
            page.line(*prior,x,y,RUST,2)
        page.bar(x-4,y-4,8,8,RUST)
        prior = x,y
        page.text(x-66,y-36,132,28,fmt(row["cumulative_pct"])+"%",16,RUST,"center",True)
        height = 90*row["count"]/first
        require(height >= 1, "Use a table for this distribution")
        page.bar(x-48,401-height,96,height,GREEN)
        page.text(x-66,370-height,132,27,row["count"],17,INK,"center",True)
        size = 16 if len(row["reason"])<=8 else 11
        page.text(x-72,413,144,32,row["reason"],size,INK,"center",True)
    return page


def boxes(deck, report):
    data = report["minutes"]
    n = len(data)
    upper = max(row["max"] for row in data)
    page = Sheet(deck,"已核练习卡的复核时间分布", "03    箱线图",
                 "单位为分钟。线的两端是最短和最长时间，色块覆盖中间一半，深色竖线表示中位数。")
    step = 240/n
    def x(v):
        return 198+462*v/upper
    for tick in (0, upper/2, upper):
        page.bar(x(tick),190,1,235,RULE)
        page.text(x(tick)-35,155,70,29,fmt(tick),13,GREY,"center")
    page.text(684,155,234,29,"最小 / 下四分位 / 中位 / 上四分位 / 最大",11,GREY,"center")
    for i,row in enumerate(data):
        y = 190+step*(i+.5)
        nums = [row[k] for k in ("min","q1","median","q3","max")]
        a,b,m,c,d = [x(v) for v in nums]
        require(all(x2==x1 or x2-x1>=1 for x1,x2 in zip([a,b,m,c],[b,m,c,d])),
                "Use a table for very close quartiles")
        page.text(44,y-23,148,24,row["group"],15 if len(row["group"])<=8 else 11,INK,bold=True)
        page.text(44,y+1,144,21,f"{row['n']} 张卡",13,GREY)
        page.bar(a,y-1,d-a,2,INK)
        for edge in (a,d):
            page.bar(edge-1,y-8,2,16,INK)
        page.bar(b,y-13,c-b,26,"8AD4C6")
        page.bar(m-2,y-16,4,32,INK)
        summary = " / ".join(map(fmt,nums))
        size = 13 if len(summary)<=29 else 11
        if len(summary)>35:
            summary = "/".join(map(fmt,nums))
        page.text(676,y-14,244,28,summary,size,INK,"center",True)
    page.text(44,437,872,24,"四分位数用包含端点的线性插值计算。样本有限，不能据此判断小组表现。",13,GREY)
    return page


def render(report):
    deck = Presentation()
    for rel in list(deck.part.rels.values()):
        if rel.reltype.endswith("/printerSettings"):
            deck.part.drop_rel(rel.rId)
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    deck._element.sldSz.set("type","custom")
    deck.core_properties.author = deck.core_properties.last_modified_by = "Bill"
    deck.core_properties.title = "SAP workshop practice"
    deck.core_properties.comments = ""
    pages = [fn(deck,report) for fn in (waterfall,pareto,boxes)]
    buffer = BytesIO()
    deck.save(buffer)
    saved = Presentation(BytesIO(buffer.getvalue()))
    require(len(saved.slides)==len(pages), "Slide count changed")
    for slide,page in zip(saved.slides,pages):
        actual = [s.text for s in slide.shapes if s.has_text_frame and s.text]
        require(actual == page.texts, "PowerPoint labels changed on save")
    files = {"workshop.pptx":buffer.getvalue()}
    for key,page in zip(("waterfall","pareto","box"),pages):
        files[key+".svg"] = tostring(page.svg,encoding="utf-8")+b"\n"
    return files
