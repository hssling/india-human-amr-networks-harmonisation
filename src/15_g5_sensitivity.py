"""G5 restatements and sensitivity analyses S6 (NARS-Net printed %R instead of counts) for G2 and G3.

Run: python -I src/15_g5_sensitivity.py -> outputs/g5.csv, outputs/g2_summary_s6.csv, outputs/g3_s6.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.analysis import amrsn_cells, in_glass, match_cells, narsnet_cells, restatements  # noqa: E402
from hnet.g3 import narsnet_outcome  # noqa: E402

OUT = REPO_ROOT / "outputs"
vals = pd.read_csv(OUT / "values_final.csv", dtype=str, keep_default_na=False)
g5 = restatements(vals, min_later_report=2023)  # plan: later reports 2023-2024; 2019-2022 in study 04
restatements(vals).to_csv(OUT / "g5_all_later_reports.csv", index=False)
g5.to_csv(OUT / "g5.csv", index=False)
print("G5:", len(g5), "restated cells;", int(g5["changed"].sum()) if len(g5) else 0, "changed")
nar6, amr = narsnet_cells(vals, use_counts=False), amrsn_cells(vals)
m6 = match_cells(nar6, amr)
m6 = m6[in_glass(m6, pd.read_csv(REPO_ROOT / "data" / "glass_combinations.csv", dtype=str))]  # primary scope
d = m6["diff_pp"].abs()
pd.DataFrame([{"set": "S6 NARS-Net printed %R", "cells": len(m6),
               "R_exceeds_NS": int((m6["class"] == "R_exceeds_NS").sum()),
               "within_5pp": round(float((d <= 5).mean()), 4), "within_10pp": round(float((d <= 10).mean()), 4)}]
             ).to_csv(OUT / "g2_summary_s6.csv", index=False)
sdg = pd.read_csv(REPO_ROOT / "data" / "sdg_values.csv")
blood = nar6[nar6["matched_specimen"] == "blood"]
rows = []
for s in sdg.itertuples():
    org, drugs = {"AMR_INFECT_ECOLI": ("Escherichia coli", ["ceftriaxone", "cefotaxime"]),
                  "AMR_INFECT_MRSA": ("Staphylococcus aureus", ["cefoxitin"])}[s.indicator]
    for abx in drugs:
        n = blood[(blood["organism"] == org) & (blood["antibiotic"] == abx) & (blood["data_year"] == s.year)]
        if len(n):
            r = n.iloc[0]
            rows.append({"indicator": s.indicator, "year": s.year, "sdg": s.value_text, "antibiotic": abx,
                         "lo": float(r["r_lo"]), "hi": float(r["r_hi"]),
                         "outcome_S6": narsnet_outcome(s.value, 1, (r["r_lo"], r["r_hi"]))})
pd.DataFrame(rows).to_csv(OUT / "g3_s6.csv", index=False)
print(pd.read_csv(OUT / "g2_summary_s6.csv").to_string(index=False))
print(pd.DataFrame(rows).to_string(index=False))
