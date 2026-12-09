"""G3: India's SDG 3.d.2 values against each network's published blood figures, 2017-2023 (plan section 3).

E. coli: third-generation cephalosporin resistance in blood (ceftriaxone and cefotaxime, each). MRSA: cefoxitin (and
oxacillin) resistance among S. aureus in blood. Primary: displayed SDG value, one decimal; S3: one extra half-unit;
S4: the API NumericValue with two decimals. Run: python -I src/12_g3.py -> outputs/g3.csv
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.analysis import amrsn_cells, narsnet_cells  # noqa: E402
from hnet.g3 import amrsn_outcome, narsnet_outcome, pooled_bounds  # noqa: E402
from hnet.rules import reproduces  # noqa: E402

IND = {"AMR_INFECT_ECOLI": ("Escherichia coli", ["ceftriaxone", "cefotaxime"]),
       "AMR_INFECT_MRSA": ("Staphylococcus aureus", ["cefoxitin", "oxacillin"])}


def main() -> int:
    vals = pd.read_csv(REPO_ROOT / "outputs" / ("values_final.csv" if (REPO_ROOT / "outputs" / "values_final.csv").exists() else "values_all.csv"), dtype=str, keep_default_na=False)
    sdg = pd.read_csv(REPO_ROOT / "data" / "sdg_values.csv")
    nar = narsnet_cells(vals)
    amr = amrsn_cells(vals)
    nar = nar[nar["matched_specimen"] == "blood"]
    amr = amr[amr["matched_specimen"] == "blood"]
    rows = []
    for s in sdg.itertuples():
        org, drugs = IND[s.indicator]
        for abx in drugs:
            n = nar[(nar["organism"] == org) & (nar["antibiotic"] == abx) & (nar["data_year"] == s.year)]
            a = amr[(amr["organism"] == org) & (amr["antibiotic"] == abx) & (amr["data_year"] == s.year)]
            base = {"indicator": s.indicator, "year": s.year, "sdg": s.value_text, "sdg_numeric": s.numeric_value,
                    "antibiotic": abx}
            if len(n):
                r = n.iloc[0]
                iv = (r["r_lo"], r["r_hi"])
                rows.append(base | {"candidate": "NARS-Net", "lo": float(iv[0]), "hi": float(iv[1]),
                                    "n": int(r["n_tested"]), "outcome": narsnet_outcome(s.value, 1, iv),
                                    # S3: the SDG value's range widened by one extra half-unit (+/-0.10)
                                    "S3_wider": "reproduces" if reproduces(s.value, 1, (iv[0] - Fraction(5, 100),
                                                                                         iv[1] + Fraction(5, 100)))
                                    else "does not reproduce",
                                    "S4_numeric": narsnet_outcome(s.numeric_value, 2, iv), "source": r["source"]})
            if len(a):
                r = a.iloc[0]
                rows.append(base | {"candidate": "AMRSN (upper bound)", "lo": None, "hi": float(r["ns_hi"]),
                                    "n": int(r["n_tested"]), "outcome": amrsn_outcome(s.value, 1, r["ns_hi"]),
                                    "S4_numeric": amrsn_outcome(s.numeric_value, 2, r["ns_hi"]),
                                    "source": r["source"]})
            if len(n) and len(a):
                rn, ra = n.iloc[0], a.iloc[0]
                N1 = int(rn["n_tested"])
                k_lo = int(rn["r_lo"] * N1 / 100)
                k_hi = int(-(-rn["r_hi"] * N1 // 100))
                lo, hi = pooled_bounds((k_lo, k_hi, N1), (int(ra["n_tested"]) - int(ra["n_s"]), int(ra["n_tested"])))
                rows.append(base | {"candidate": "pooled", "lo": float(lo), "hi": float(hi),
                                    "n": N1 + int(ra["n_tested"]),
                                    "outcome": "reproduces" if reproduces(s.value, 1, (lo, hi)) else "does not reproduce",
                                    "source": f"{rn['source']}; {ra['source']}"})
            if not len(n) and not len(a):
                rows.append(base | {"candidate": "none", "outcome": "not reconstructable from published data"})
    out = pd.DataFrame(rows)
    out.to_csv(REPO_ROOT / "outputs" / "g3.csv", index=False)
    print(out[["indicator", "year", "sdg", "antibiotic", "candidate", "lo", "hi", "outcome"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
