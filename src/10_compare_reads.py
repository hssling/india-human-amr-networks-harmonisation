"""Compare the second read (data_local/second_read/out/*.csv) with the script extraction (outputs/values_all.csv).

Labels are compared on canonical keys where possible (antibiotic names via data/antibiotic_synonyms.csv, column
labels case- and space-insensitive), and cells on their parsed values (counts and percentages), so that spacing such
as "84/ 183" vs "84 / 183" is not a disagreement. Run: python -I src/10_compare_reads.py
-> outputs/second_read_comparison.csv and a per-page summary.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.cells import parse_amrsn, parse_narsnet  # noqa: E402
from hnet.extract import amrsn_order  # noqa: E402
from hnet.matching import normalise_antibiotic  # noqa: E402


def abx(x):
    try:
        return normalise_antibiotic(x)
    except KeyError:
        return re.sub(r"\s+", " ", str(x)).strip().lower()


def col(x):
    return re.sub(r"\s+", "", str(x)).lower()


def parsed(cell, network):
    raw = "" if pd.isna(cell) else str(cell)
    p = parse_amrsn(amrsn_order(raw)) if network == "amrsn" else parse_narsnet(raw)
    keys = ("status", "n_s", "n_tested", "pct_s_printed") if network == "amrsn" else \
        ("status", "n_tested", "n_r", "pct_r_printed")
    return tuple(p.get(k) for k in keys)


def main() -> int:
    vals = pd.read_csv(REPO_ROOT / "outputs" / "values_all.csv", dtype=str, keep_default_na=False)
    rows = []
    for f in sorted((REPO_ROOT / "data_local" / "second_read" / "out").glob("*.csv")):
        b = pd.read_csv(f, dtype=str, keep_default_na=False)
        if b.empty:
            continue
        sid, page = b.iloc[0]["source_id"], str(int(b.iloc[0]["pdf_page"]))
        net = "amrsn" if sid.startswith("amrsn") else "narsnet"
        a = vals[(vals["source_id"] == sid) & (vals["pdf_page"] == page)]
        ka = {(str(r.table_no), abx(r.row_label), col(r.column_label)): r.cell_raw for r in a.itertuples()}
        kb = {(str(r.table_no), abx(r.row_label), col(r.column_label)): r.cell_raw for r in b.itertuples()}
        for k in sorted(set(ka) | set(kb)):
            ca, cb = ka.get(k), kb.get(k)
            if ca is None:
                kind = "missing_in_script"
            elif cb is None:
                kind = "missing_in_image_read"
            else:
                kind = "match" if parsed(ca, net) == parsed(cb, net) else "value_differs"
            rows.append({"source_id": sid, "pdf_page": page, "table_no": k[0], "antibiotic": k[1], "column": k[2],
                         "script": ca, "image_read": cb, "kind": kind})
    out = pd.DataFrame(rows)
    out.to_csv(REPO_ROOT / "outputs" / "second_read_comparison.csv", index=False)
    print(out.groupby("kind").size().to_string())
    print(out.groupby(["source_id", "pdf_page"])["kind"].apply(lambda s: (s == "match").mean()).round(3)
          .sort_values().head(15).to_string())
    from hnet.merge import resolve   # fixed resolution rules -> outputs/reads_resolved.csv (input to 13)
    res = resolve(out)
    res.to_csv(REPO_ROOT / "outputs" / "reads_resolved.csv", index=False)
    print(res["resolution"].value_counts().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
