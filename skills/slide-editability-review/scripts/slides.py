"""Compare slide objects in two related local PPTX drafts. No text is exported."""
import argparse
import json
import posixpath
import sys
from pathlib import Path
from zipfile import ZipFile, BadZipFile

from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException


def read_xml(z, path):
    info = z.getinfo(path)
    if info.file_size > 8 * 1024 * 1024:
        raise ValueError("XML too large for this exercise")
    return ET.fromstring(z.read(info), forbid_dtd=True)


def inspect(root):
    tree = root.find("./{*}cSld/{*}spTree")
    if tree is None:
        raise ValueError("No slide object tree")
    shapes = tree.findall(".//{*}sp")
    blocks = {s.find("./{*}nvSpPr/{*}cNvPr").attrib["id"] for s in shapes}
    connectors = tree.findall(".//{*}cxnSp")
    bound = 0
    arrows = {}
    for line in connectors:
        lid = line.find("./{*}nvCxnSpPr/{*}cNvPr").attrib["id"]
        ends = [line.find(".//{*}" + tag) for tag in ("stCxn","endCxn")]
        tips = [line.find("./{*}spPr/{*}ln/{*}"+tag) for tag in ("headEnd","tailEnd")]
        arrows[lid] = [e.get("id") if e is not None else None for e in ends] + [
            t.get("type","none") if t is not None else "none" for t in tips]
        if all(e is not None and e.get("id") in blocks for e in ends):
            bound += 1
    return {
        "text_shapes": sum(any(t.text and t.text.strip() for t in s.findall(".//{*}t"))
                           for s in shapes),
        "tables": len(tree.findall(".//{*}tbl")),
        "charts": len(tree.findall(".//{*}chart")),
        "pictures": len(tree.findall(".//{*}pic")),
        "connectors": len(connectors),
        "bound_connectors": bound,
        "line_ends": arrows,
    }


def inventory(path):
    result = {}
    with ZipFile(path) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or any(n.lower().endswith(".bin") and
                not n.startswith("ppt/printerSettings/") for n in names):
            raise ValueError("Duplicate parts or binary extensions are unsupported")
        doc = read_xml(z,"ppt/presentation.xml")
        rels = read_xml(z,"ppt/_rels/presentation.xml.rels")
        targets = {}
        for r in rels:
            if r.get("Type","").endswith("/slide"):
                if r.get("TargetMode","Internal") != "Internal" or r.get("Id") in targets:
                    raise ValueError("Unclear slide reference")
                targets[r.attrib["Id"]] = posixpath.normpath(
                    posixpath.join("ppt",r.attrib["Target"])).lstrip("/")
        for i,item in enumerate(doc.findall("./{*}sldIdLst/{*}sldId"),1):
            sid = item.attrib["id"]
            keys = [v for k,v in item.attrib.items() if k.endswith("}id")]
            if sid in result or len(keys)!=1:
                raise ValueError("Unclear slide ID")
            part = targets[keys[0]]
            if not part.startswith("ppt/slides/") or not part.endswith(".xml"):
                raise ValueError("Unexpected part")
            result[sid] = {"page":i, **inspect(read_xml(z,part))}
    if not result:
        raise ValueError("No slides")
    return result


def compare(before, after):
    reviews = []
    for sid in dict.fromkeys([*before,*after]):
        a,b = before.get(sid),after.get(sid)
        reasons = []
        if a is None or b is None:
            reasons.append("added" if a is None else "removed")
        else:
            for k in a:
                if k == "line_ends":
                    if any(a[k][i]!=b[k][i] for i in a[k].keys() & b[k].keys()):
                        reasons.append("check_arrow_or_endpoint")
                elif k == "page" and a[k]!=b[k]:
                    reasons.append("moved")
                elif k == "pictures" and a[k]<b[k]:
                    reasons.append("more_pictures")
                elif k not in ("page","pictures") and a[k]>b[k]:
                    reasons.append("fewer_"+k)
            if b["connectors"] > b["bound_connectors"]:
                reasons.append("check_unbound_lines")
        if reasons:
            reviews.append({"slide_id":sid, "before_page":a and a["page"],
                            "after_page":b and b["page"], "reasons":reasons})
    return {"before":before, "after":after, "review":reviews}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    args=parser.parse_args()
    try:
        result=compare(inventory(args.before),inventory(args.after))
    except (OSError, BadZipFile, KeyError, ValueError, RuntimeError, AttributeError,
            ET.ParseError, DefusedXmlException) as error:
        print(f"STOP: cannot compare these drafts ({type(error).__name__})",file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["review"]))


if __name__=="__main__":
    raise SystemExit(main())
