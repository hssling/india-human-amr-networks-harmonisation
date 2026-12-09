"""G2: matched cells and agreement summary (plan section 3), with S1, S2 and S5 variants.

Run: python -I src/11_g2.py   -> outputs/g2_cells.csv, outputs/g2_summary.csv, outputs/analysed_pages.csv
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.analysis import amrsn_cells, match_cells, narsnet_cells  # noqa: E402

OUT = REPO_ROOT / "outputs"
# WHO GLASS early-implementation priority pathogens (2015): E. coli, K. pneumoniae, A. baumannii, S. aureus,
# S. pneumoniae, Salmonella spp., Shigella spp., N. gonorrhoeae (matched by genus: S7, DEV-6)
GLASS_GENERA = {"Escherichia", "Klebsiella", "Acinetobacter", "Staphylococcus", "Streptococcus", "Salmonella",
                "Shigella", "Neisseria"}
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
    m.to_csv(OUT / "g2_cells.csv", index=False)
    small = (m["n_narsnet"] < 30) | (m["n_amrsn"] < 30)
    m5 = match_cells(nar, amrsn_cells(vals, locations=("OPD", "Ward")))
    glass = m["organism_narsnet"].str.split().str[0].isin(GLASS_GENERA)
    rows = [summarise(m, "primary"),
            summarise(m[(m["pair_type"] == "direct") & ~m["restated"]], "S1 direct, first-published only"),
            summarise(m[~small], "S2 >= 30 isolates in both"),
            summarise(m5, "S5 AMRSN location tables pooled OPD+Ward"),
            summarise(m[glass], "S7 GLASS early-implementation pathogens only")]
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
