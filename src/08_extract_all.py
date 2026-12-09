"""Extract every inventoried table that prints counts, in every annual report of both networks, with canonical keys.

Run: python -I src/08_extract_all.py   -> outputs/values_all.csv, outputs/extraction_tables.csv,
outputs/unmapped_names.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.extract import extract_table  # noqa: E402
from hnet.inventory import resistant_count_layout  # noqa: E402
from hnet.keys import add_keys  # noqa: E402

inv = pd.read_csv(REPO_ROOT / "data" / "table_inventory.csv", dtype=str, keep_default_na=False)
reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", dtype=str, keep_default_na=False).set_index("source_id")
todo = inv[(inv["kind"] == "table") & (inv["has_counts"] == "True")
           & inv["source_id"].str.match(r"^(narsnet|amrsn)20\d\d$")
           & inv["caption"].str.contains(r"suscept|resist|profile|\bAMS\b", case=False, regex=True)
           & ~inv["caption"].str.contains(r"RC[- ]wise|region|Candida|Aspergillus|yeast|carbapenem-resistant and|across hospital|bed[- ]size",
                                          case=False, regex=True)]
frames, summary = [], []
for r in todo.drop_duplicates(["source_id", "pdf_page", "table_no"]).itertuples():
    pdf = REPO_ROOT / reg.loc[r.source_id, "local_file"]
    rec = {"source_id": r.source_id, "pdf_page": r.pdf_page, "table_no": r.table_no, "caption": r.caption[:90]}
    try:
        df = extract_table(pdf, int(r.pdf_page), r.table_no, r.network, source_id=r.source_id)
        df = add_keys(df, {"network": r.network, "report_year": r.report_year, "organism_raw": r.organism_raw,
                           "specimen_raw": r.specimen_raw, "layout": r.layout})
        if r.network == "amrsn" and resistant_count_layout(r.caption):
            # resistant/tested (%R): not the AMRSN susceptible layout; kept as a record, never parsed into n_s
            df.loc[df["status"] == "value", ["n_s", "n_tested"]] = None
            df.loc[df["status"] != "", "status"] = "resistant-count layout"
        frames.append(df)
        rec.update(cells=len(df), unparsed=int((df["status"] == "unparsed").sum()),
                   flagged=int((df["flag"] != "").sum()), unkeyed=int((df["key_flag"] != "").sum()), error="")
    except Exception as exc:
        rec.update(cells=0, unparsed=0, flagged=0, unkeyed=0, error=f"{type(exc).__name__}: {exc}"[:90])
    summary.append(rec)
vals = pd.concat([f for f in frames if len(f)], ignore_index=True)
out = REPO_ROOT / "outputs"
vals.to_csv(out / "values_all.csv", index=False)
s = pd.DataFrame(summary)
s.to_csv(out / "extraction_tables.csv", index=False)
names = vals.loc[vals["key_flag"] != "", "key_flag"].str.split("; ").explode().value_counts()
names.rename_axis("key_flag").reset_index(name="cells").to_csv(out / "unmapped_names.csv", index=False)
print(s.groupby(s["source_id"])[["cells", "unparsed", "flagged", "unkeyed"]].sum().to_string())
print("tables", len(s), "errors", int((s["error"] != "").sum()), "cells", len(vals))
