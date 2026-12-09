"""Extract every inventoried table that prints counts, for one report year, network by network (no joining).

Run: python -I src/04_extract.py --year 2023   -> outputs/pilot<year>_values.csv and a per-table summary
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.extract import extract_table  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--year", type=int, required=True)
args = ap.parse_args()
inv = pd.read_csv(REPO_ROOT / "data" / "table_inventory.csv", dtype=str, keep_default_na=False)
reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", dtype=str, keep_default_na=False).set_index("source_id")
todo = inv[(inv["report_year"] == str(args.year)) & (inv["kind"] == "table") & (inv["has_counts"] == "True")
           & inv["source_id"].str.match(r"^(narsnet|amrsn)20\d\d$")]
frames, summary = [], []
for r in todo.itertuples():
    pdf = REPO_ROOT / reg.loc[r.source_id, "local_file"]
    try:
        df = extract_table(pdf, int(r.pdf_page), r.table_no, r.network, source_id=r.source_id)
        frames.append(df)
        summary.append({"source_id": r.source_id, "pdf_page": r.pdf_page, "table_no": r.table_no,
                        "caption": r.caption[:70], "cells": len(df), "unparsed": int((df["status"] == "unparsed").sum()),
                        "flagged": int((df["flag"] != "").sum()), "error": ""})
    except Exception as exc:
        summary.append({"source_id": r.source_id, "pdf_page": r.pdf_page, "table_no": r.table_no,
                        "caption": r.caption[:70], "cells": 0, "unparsed": 0, "flagged": 0,
                        "error": f"{type(exc).__name__}: {exc}"[:80]})
out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
(REPO_ROOT / "outputs").mkdir(exist_ok=True)
out.to_csv(REPO_ROOT / "outputs" / f"pilot{args.year}_values.csv", index=False)
s = pd.DataFrame(summary)
s.to_csv(REPO_ROOT / "outputs" / f"pilot{args.year}_summary.csv", index=False)
print(s.groupby("source_id")[["cells", "unparsed", "flagged"]].sum().to_string())
print("tables:", len(s), "errors:", int((s["error"] != "").sum()))
