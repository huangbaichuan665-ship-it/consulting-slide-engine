"""Reproduce a lost table in the two-page classroom example only."""
from io import BytesIO
from pathlib import Path
import argparse

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation


def revise(src, dst):
    deck = Presentation(src)
    if len(deck.slides)!=2 or dst.suffix.lower()!=".pptx":
        raise ValueError("Use the two-page classroom deck and a new .pptx destination")
    page=deck.slides[1]
    tables=[s for s in page.shapes if s.has_table and s.name=="Practice table"]
    if len(tables)!=1:
        raise ValueError("Use the original workshop example")
    obj=tables[0]
    rows=[[c.text for c in r.cells] for r in obj.table.rows]
    if len(rows)!=4 or rows[0]!=["Question","Owner","Status"]:
        raise ValueError("Use the original workshop table")
    image=Image.new("RGB",(1728,540),"white")
    draw=ImageDraw.Draw(image)
    face=ImageFont.load_default(size=32)
    for i,row in enumerate(rows):
        for j,label in enumerate(row):
            x,y=j*576,i*135
            draw.rectangle((x,y,x+575,y+134),fill="#172F45" if not i else "#E4F4F1",outline="white")
            draw.text((x+24,y+46),label,font=face,fill="white" if not i else "#172F45")
    buf=BytesIO()
    image.save(buf,format="PNG")
    page.shapes.add_picture(buf,obj.left,obj.top,obj.width,obj.height)
    obj._element.getparent().remove(obj._element)
    with dst.open("xb") as f:
        deck.save(f)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    try:
        revise(args.source,args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
