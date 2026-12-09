"""Availability gate (design section 6, phase 0): stop rules evaluated on table structure only, before the freeze.

G2 proceeds if at least 3 report-years have matched cells in both networks. G3 runs for each indicator-year
2017-2023 where at least one network publishes blood-only inputs; AMRSN's ICU hospital-acquired BSI subset counts
but is labelled (g3_icu_only). Other years are "not reconstructable from published data".
"""
from __future__ import annotations

import re

import pandas as pd

from hnet.matching import normalise_organism

G2_MIN_YEARS = 3
SDG_YEARS = list(range(2017, 2024))
INDICATORS = {"ecoli_3gc_blood": "Escherichia coli", "mrsa_blood": "Staphylococcus aureus"}


def evaluate_gate(avail: pd.DataFrame) -> dict:
    both = avail[avail["both"].astype(bool)]
    g2_years = sorted(int(y) for y in both["year"].unique())
    g3_years, g3_icu, g3_none = {}, {}, {}
    for ind, org in INDICATORS.items():
        sub = avail[avail["organism"] == org]
        main = set(sub.loc[sub["blood_only_narsnet"].astype(bool) | sub["blood_only_amrsn"].astype(bool), "year"])
        icu = set(sub.loc[sub["amrsn_icu_bsi"].astype(bool), "year"])
        years = sorted(int(y) for y in (main | icu) if int(y) in SDG_YEARS)
        g3_years[ind] = years
        g3_icu[ind] = sorted(int(y) for y in icu - main if int(y) in SDG_YEARS)
        g3_none[ind] = [y for y in SDG_YEARS if y not in years]
    return {"g2_report_years": g2_years, "g2_proceeds": len(g2_years) >= G2_MIN_YEARS,
            "g3_years": g3_years, "g3_icu_only": g3_icu, "g3_not_reconstructable": g3_none}


# ---- availability (structure only) -------------------------------------------------------------------------------
NON_URINE = "non-urine non-faecal"
_TAIL = re.compile(r"\s+(observed|obtained|isolates?|reported|to different|in the year|in year)\b.*$", re.I)


def clean_organisms(raw: str) -> list[str]:
    """Canonical organisms named in a caption ("E. coli and Klebsiella species obtained" -> two). Raises KeyError
    for a name not in data/organism_synonyms.csv. MRSA counts as S. aureus availability (the MRSA share is the
    cefoxitin/oxacillin-resistant share of S. aureus)."""
    out = []
    for part in re.split(r"\s+and\s+|,\s*", str(raw).replace("*", "").strip()):
        name = _TAIL.sub("", part).strip(" ,")
        if not name:
            continue
        canon = normalise_organism(name)
        out.append("Staphylococcus aureus" if canon == "MRSA" else canon)
    return out


def _matched(network: str, specimens: str) -> list[str]:
    s = str(specimens).lower()
    parts = {x.strip() for x in s.split("|")} if network == "narsnet" else {s.strip()}
    out = set()
    for x in parts:
        if x.startswith("blood"):
            out.add("blood")
        elif x.startswith("urine"):
            out.add("urine")
        elif x in ("stool", "faeces", "faecal") or x.startswith("faec") or x.startswith("stool"):
            out.add("faeces")
        elif x.startswith("pus") or x == "pa":
            out.add("pus")
        elif "except" in x and "urine" in x and ("faec" in x or "fec" in x):
            out.add(NON_URINE)
    if network == "narsnet" and {"blood", "pa", "osbf"} <= parts:
        out.add(NON_URINE)
    return sorted(out)


def availability(inv: pd.DataFrame) -> pd.DataFrame:
    """One row per organism x matched specimen x year, with which network publishes it (from table/figure
    structure only). Unmapped organism names are listed in .attrs["unmapped"], never dropped silently."""
    recs, unmapped = [], set()
    for r in inv.itertuples():
        try:
            orgs = clean_organisms(r.organism_raw)
        except KeyError:
            unmapped.add(str(r.organism_raw))
            continue
        years = [int(y) for y in str(r.years).split("|") if y.strip()] or [int(r.report_year)]
        for org in orgs:
            for spec in _matched(r.network, r.specimens):
                for y in years:
                    recs.append({"organism": org, "matched_specimen": spec, "year": y, "network": r.network,
                                 "icu": bool(r.icu_bsi), "counts": str(r.has_counts) == "True",
                                 "source": f"{r.source_id}:{r.table_no}"})
    cols = ["organism", "matched_specimen", "year", "narsnet", "amrsn", "both", "blood_only_narsnet",
            "blood_only_amrsn", "amrsn_icu_bsi", "pair_type", "counts_narsnet", "counts_amrsn", "sources"]
    if not recs:
        out = pd.DataFrame(columns=cols)
        out.attrs["unmapped"] = sorted(unmapped)
        return out
    df = pd.DataFrame(recs)
    rows = []
    for (org, spec, y), g in df.groupby(["organism", "matched_specimen", "year"]):
        n = g[g["network"] == "narsnet"]
        a = g[(g["network"] == "amrsn") & ~g["icu"]]
        icu = g[(g["network"] == "amrsn") & g["icu"]]
        rows.append({"organism": org, "matched_specimen": spec, "year": int(y), "narsnet": len(n) > 0,
                     "amrsn": len(a) > 0, "both": len(n) > 0 and len(a) > 0,
                     "blood_only_narsnet": spec == "blood" and len(n) > 0,
                     "blood_only_amrsn": spec == "blood" and len(a) > 0,
                     "amrsn_icu_bsi": spec == "blood" and len(icu) > 0,
                     "pair_type": "constructed" if spec in (NON_URINE, "pus") else "direct",
                     "counts_narsnet": bool(n["counts"].any()), "counts_amrsn": bool(a["counts"].any()),
                     "sources": ";".join(sorted(set(g["source"])))})
    out = pd.DataFrame(rows, columns=cols)
    out.attrs["unmapped"] = sorted(unmapped)
    return out
