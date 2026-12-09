"""G2: matched cells and agreement summary (plan section 3). Primary scope: GLASS pathogen-antimicrobial combinations
(data/glass_combinations.csv, GLASS manual 2023 Table 7.2; DEV-10); S1, S2 and S5 within that scope; S8 = all matched
cells.

Run: python -I src/11_g2.py   -> outputs/g2_cells.csv, outputs/g2_summary.csv, outputs/analysed_pages.csv
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.analysis import amrsn_cells, in_glass, match_cells, narsnet_cells  # noqa: E402

OUT = REPO_ROOT / "outputs"
GLASS = pd.read_csv(REPO_ROOT / "data" / "glass_combinations.csv", dtype=str)
G3 = {("Escherichia coli", "ceftriaxone"), ("Escherichia coli", "cefotaxime"),
      ("Staphylococcus aureus", "cefoxitin"), ("Staphylococcus aureus", "oxacillin"), ("MRSA", "cefoxitin")}


def summarise(m: pd.DataFrame, label: str) -> dict:
    if m.empty:
        return {"set": label, "cells": 0}
    d = m["diff_pp"].abs()
    return {"set": label, "cells": len(m), "direct": int((m["pair_type"] == "direct").sum()),
            "R_exceeds_NS": int((m["class"] == "R_exceeds_NS").sum()),
            "NS_exceeds_R": int((m["class"] == "NS_exceeds_R").sum()),
            "consistent": int((m["class"] == "consistent").sum()),
            "within_5pp": round(float((d <= 5).mean()), 4), "within_10pp": round(float((d <= 10).mean()), 4),
            "median_diff_pp": round(float(m["diff_pp"].median()), 2), "years": f"{m['data_year'].min()}-{m['data_year'].max()}"}


def main() -> int:
    vals = pd.read_csv(OUT / ("values_final.csv" if (OUT / "values_final.csv").exists() else "values_all.csv"), dtype=str, keep_default_na=False)
    nar, amr = narsnet_cells(vals), amrsn_cells(vals)
    m = match_cells(nar, amr)
    m["glass"] = in_glass(m, GLASS)
    m.to_csv(OUT / "g2_cells.csv", index=False)
    g = m[m["glass"]]
    small = (g["n_narsnet"] < 30) | (g["n_amrsn"] < 30)
    m5 = match_cells(nar, amrsn_cells(vals, locations=("OPD", "Ward")))
    m5 = m5[in_glass(m5, GLASS)]
    rows = [summarise(g, "primary"),
            summarise(g[(g["pair_type"] == "direct") & ~g["restated"]], "S1 direct, first-published only"),
            summarise(g[~small], "S2 >= 30 isolates in both"),
            summarise(m5, "S5 AMRSN location tables pooled OPD+Ward"),
            summarise(m, "S8 all matched cells (no GLASS restriction)")]
    pd.DataFrame(rows).to_csv(OUT / "g2_summary.csv", index=False)
    # analysed pages: every page holding a matched cell or a G3 input
    refs = set()
    for col in ("source_narsnet", "source_amrsn"):
        for s in m[col]:
            refs.update(re.findall(r"(\w+) p(\d+) T", s))
    blood = vals[(vals["matched_specimen"] == "blood") & vals.apply(lambda r: (r["organism"], r["antibiotic"]) in G3, axis=1)]
    refs.update(zip(blood["source_id"], blood["pdf_page"].astype(str)))
    pd.DataFrame(sorted(refs), columns=["source_id", "pdf_page"]).to_csv(OUT / "analysed_pages.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print("analysed pages:", len(refs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
