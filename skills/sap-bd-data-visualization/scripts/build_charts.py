"""Convert one fictional SAP classroom log into three editable slide illustrations."""
import argparse
import csv
import json
from pathlib import Path
from cards import load
from draw import render


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--expected-open", required=True, type=int)
    args=parser.parse_args()
    try:
        report=load(args.source,args.expected_open)
        files=render(report)
        files["audit.json"]=(json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
        args.destination.mkdir()
        for name,raw in files.items():
            with (args.destination/name).open("xb") as f:
                f.write(raw)
    except FileExistsError:
        parser.error("Destination exists. Use a fresh directory.")
    except (ValueError,OSError,csv.Error,RecursionError) as error:
        parser.error(str(error))
    print("Created workshop.pptx, three SVGs and audit.json. Check the rendered slides.")


if __name__=="__main__":
    main()
