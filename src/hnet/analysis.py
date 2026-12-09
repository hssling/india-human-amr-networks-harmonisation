"""G2 matched cells (analysis plan section 3): one value per network per organism x antibiotic x specimen x year,
then pairs across networks with the frozen rules (hnet.rules) and organism matching (hnet.matching).

AMRSN: exact non-susceptible % from counts. Preference: first-published over restated; then a whole-table value
("all", then "Total"); else OPD+Ward+ICU pooled exactly. NARS-Net: exact %R from the resistant count when printed,
else the rounding interval of the printed %R; NARS-Net "non-urine non-faecal" is the printed Blood+PA+OSBF column
or, where absent, blood+pus+osbf pooled with hnet.rules.pooled_parts.
"""
from __future__ import annotations

import math
from fractions import Fraction

import pandas as pd

from hnet.matching import organism_pair_type
from hnet.rules import classify, count_interval, pct_interval, pooled_parts

KEY = ["organism", "antibiotic", "matched_specimen", "data_year"]
DIRECT_SPECIMENS = {"blood", "urine", "faeces"}
# the matched specimens of data/specimen_map.csv; anything else (e.g. "unstated") is never paired (DEV-9)
MATCHED_SPECIMENS = {"blood", "urine", "faeces", "pus", "non-urine non-faecal"}


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def _num(x):
    return None if x in (None, "") or (isinstance(x, float) and math.isnan(x)) else float(x)


def _prep(df: pd.DataFrame) -> pd.DataFrame:
    df = df[(df["status"] == "value") & (df["organism"] != "") & (df["antibiotic"] != "")].copy()
    df["data_year"] = df["data_year"].astype(int)
    df["restated"] = df["restated"].astype(str).str.lower().isin(["true", "1"])
    return df


def amrsn_cells(values: pd.DataFrame, locations: tuple = ("OPD", "Ward", "ICU")) -> pd.DataFrame:
    """locations=("OPD", "Ward") is sensitivity analysis S5 (pooled location tables without ICU)."""
    df = _prep(values[values["network"] == "amrsn"])
    rows = []
    for key, g in df.groupby(KEY):
        g = g.sort_values(["restated", "table_no"])
        g = g[g["restated"] == g["restated"].iloc[0]]
        pick, basis = None, None
        for loc, label in (("all", "whole table"), ("Total", "Total column")):
            h = g[g["location"] == loc]
            if len(h):
                r = h.iloc[0]
                pick, basis = (int(_num(r["n_s"])), int(_num(r["n_tested"])), r), label
                break
        if pick is None:
            parts = [g[g["location"] == loc].head(1) for loc in locations]
            if all(len(p) for p in parts):
                s = sum(int(_num(p.iloc[0]["n_s"])) for p in parts)
                n = sum(int(_num(p.iloc[0]["n_tested"])) for p in parts)
                pick, basis = (s, n, parts[0].iloc[0]), "pooled " + "+".join(locations)
        if pick is None or pick[1] <= 0:
            continue
        s, n, r = pick
        ns = Fraction(100 * (n - s), n)
        rows.append(dict(zip(KEY, key)) | {"n_s": s, "n_tested": n, "ns_lo": ns, "ns_hi": ns, "basis": basis,
                                          "restated": bool(r["restated"]), "flag": r.get("flag", ""),
                                          "source": f"{r['source_id']} p{r['pdf_page']} T{r['table_no']}"})
    return pd.DataFrame(rows)


CORRUPT_SHARE = 0.5


def _corrupt_columns(df: pd.DataFrame) -> set:
    """NARS-Net table columns whose printed resistant counts mostly contradict the printed %R (more than half of the
    cells with a count are flagged): the count column is treated as corrupt and %R is used (DEV-5)."""
    out = set()
    has = df[df["n_r"].map(lambda x: _num(x) is not None)] if "n_r" in df.columns else df.iloc[0:0]
    for k, g in has.groupby(["source_id", "table_no", "column_label"]):
        bad = g["flag"].astype(str).str.contains(r"printed .* != computed", regex=True).mean()
        if bad > CORRUPT_SHARE:
            out.add(k)
    return out


def _r_interval(r, use_counts: bool = True) -> tuple[Fraction, Fraction, int]:
    n = int(_num(r["n_tested"]))
    k = _num(r.get("n_r"))
    if k is not None and (use_counts or _num(r.get("pct_r_printed")) is None):
        v = Fraction(100 * int(k), n)
        return v, v, n
    lo, hi = count_interval(n, _num(r["pct_r_printed"]), int(_num(r["pct_decimals"]) or 0))
    a, b = pct_interval(lo, hi, n)
    return a, b, n


def narsnet_cells(values: pd.DataFrame, use_counts: bool = True) -> pd.DataFrame:
    """use_counts=False is sensitivity analysis S6 (DEV-4): printed %R instead of the printed resistant count."""
    df = _prep(values[values["network"] == "narsnet"])
    df = df[df["n_tested"].map(lambda x: (_num(x) or 0) > 0)].copy()
    if "column_label" not in df.columns:
        df["column_label"] = ""
    corrupt = _corrupt_columns(df)
    df["_corrupt"] = [(s, t, c) in corrupt for s, t, c in zip(df["source_id"], df["table_no"], df["column_label"])]
    rows = []
    for key, g in df.groupby(KEY):
        r = g.sort_values(["restated", "table_no"]).iloc[0]
        lo, hi, n = _r_interval(r, use_counts and not r["_corrupt"])
        flag = str(r.get("flag", "") or "")
        if r["_corrupt"]:
            flag = "; ".join(x for x in (flag, "corrupt count column: printed %R used (DEV-5)") if x)
        rows.append(dict(zip(KEY, key)) | {"n_tested": n, "r_lo": lo, "r_hi": hi, "basis": "printed",
                                          "counted": _num(r.get("n_r")) is not None and use_counts and not r["_corrupt"],
                                          "restated": bool(r["restated"]), "flag": flag,
                                          "source": f"{r['source_id']} p{r['pdf_page']} T{r['table_no']}"})
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    have = set(map(tuple, out[KEY].values.tolist()))
    extra = []
    for (org, abx, year), g in out.groupby(["organism", "antibiotic", "data_year"]):
        if (org, abx, "non-urine non-faecal", year) in have:
            continue
        parts = {s: g[g["matched_specimen"] == s] for s in ("blood", "pus", "osbf")}
        if not all(len(p) for p in parts.values()):
            continue
        spec, flags = [], []
        src = df[(df["organism"] == org) & (df["antibiotic"] == abx) & (df["data_year"] == year)]
        for s in ("blood", "pus", "osbf"):
            r = src[src["matched_specimen"] == s].sort_values(["restated", "table_no"]).iloc[0]
            k = _num(r.get("n_r"))
            n = int(_num(r["n_tested"]))
            spec.append(("count", int(k), n) if k is not None and use_counts and not r["_corrupt"]
                        else ("pct", _num(r["pct_r_printed"]), int(_num(r["pct_decimals"]) or 0), n))
            flags += [str(parts[s].iloc[0]["flag"])]
        lo, hi = pooled_parts(spec)
        extra.append({"organism": org, "antibiotic": abx, "matched_specimen": "non-urine non-faecal",
                      "data_year": year, "n_tested": sum(p[-1] for p in spec), "r_lo": lo, "r_hi": hi,
                      "basis": "pooled blood+pus+osbf", "restated": False, "counted": False,
                      "flag": "; ".join(sorted({f for f in flags if f and f != "nan"})),
                      "source": "; ".join(parts[s].iloc[0]["source"] for s in ("blood", "pus", "osbf"))})
    return pd.concat([out, pd.DataFrame(extra)], ignore_index=True) if extra else out


def match_cells(nar: pd.DataFrame, amr: pd.DataFrame) -> pd.DataFrame:
    rows = []
    if nar.empty or amr.empty:
        return pd.DataFrame()
    for _, a in amr.iterrows():
        if a["matched_specimen"] not in MATCHED_SPECIMENS:
            continue
        cand = nar[(nar["antibiotic"] == a["antibiotic"]) & (nar["matched_specimen"] == a["matched_specimen"])
                   & (nar["data_year"] == a["data_year"])]
        for _, n in cand.iterrows():
            org_pair = organism_pair_type(n["organism"], a["organism"])
            if org_pair is None:
                continue
            spec_pair = "direct" if a["matched_specimen"] in DIRECT_SPECIMENS else "constructed"
            pair = "direct" if org_pair == "direct" and spec_pair == "direct" else "constructed"
            r_mid = float((n["r_lo"] + n["r_hi"]) / 2)
            ns = float(a["ns_lo"])
            k_r = round(r_mid / 100 * n["n_tested"])
            rows.append({"organism_narsnet": n["organism"], "organism_amrsn": a["organism"],
                         "antibiotic": a["antibiotic"], "matched_specimen": a["matched_specimen"],
                         "data_year": int(a["data_year"]), "pair_type": pair,
                         "r_lo": float(n["r_lo"]), "r_hi": float(n["r_hi"]), "n_narsnet": int(n["n_tested"]),
                         "ns": ns, "n_amrsn": int(a["n_tested"]),
                         "class": classify((n["r_lo"], n["r_hi"]), (a["ns_lo"], a["ns_hi"])),
                         "ns_gap_is_upper_bound": True, "diff_pp": ns - r_mid,
                         "r_wilson": wilson(k_r, int(n["n_tested"])) if n.get("counted") else (math.nan, math.nan),
                         "ns_wilson": wilson(int(a["n_tested"]) - int(a["n_s"]), int(a["n_tested"])),
                         "restated": bool(n["restated"]) or bool(a["restated"]),
                         "basis_narsnet": n["basis"], "basis_amrsn": a["basis"],
                         "source_narsnet": n["source"], "source_amrsn": a["source"],
                         "flag": "; ".join(x for x in (str(n["flag"]), str(a["flag"])) if x and x != "nan")})
    return pd.DataFrame(rows)


def restatements(values: pd.DataFrame, min_later_report: int = 0) -> pd.DataFrame:
    """G5: AMRSN cells published for a data year in that year's report and again in a later report (trend tables).
    `changed` = the susceptible or tested count differs (counts are exact, so any difference is a restatement).
    A key with more than one distinct first-published value is ambiguous (two tables share the key) and is skipped.
    `min_later_report` limits the later reports (plan: 2023 and 2024; 2019-2022 were reported by study 04)."""
    df = _prep(values[values["network"] == "amrsn"])
    df = df[df["n_tested"].map(lambda x: (_num(x) or 0) > 0)]
    key = KEY + ["location"]
    rows = []
    for k, g in df.groupby(key):
        first = g[~g["restated"]]
        later = g[g["restated"]]
        later = later[later["report_year"].astype(int) >= min_later_report]
        if first.empty or later.empty:
            continue
        if first[["n_s", "n_tested"]].drop_duplicates().shape[0] > 1:
            continue
        f = first.iloc[0]
        for _, r in later.iterrows():
            a = (int(_num(f["n_s"])), int(_num(f["n_tested"])))
            b = (int(_num(r["n_s"])), int(_num(r["n_tested"])))
            rows.append(dict(zip(key, k)) | {"first_report": int(f["report_year"]), "later_report": int(r["report_year"]),
                                             "first_n_s": a[0], "first_n": a[1], "later_n_s": b[0], "later_n": b[1],
                                             "changed": a != b,
                                             "diff_pct_s": round(100 * b[0] / b[1] - 100 * a[0] / a[1], 2)})
    return pd.DataFrame(rows)


def in_glass(m: pd.DataFrame, combos: pd.DataFrame) -> pd.Series:
    """True where the AMRSN organism and the antibiotic form a pathogen-antimicrobial combination of the GLASS manual
    (data/glass_combinations.csv, any specimen): the plan's primary G2 scope (DEV-10)."""
    pairs = set(zip(combos["organism"], combos["antibiotic"]))
    return pd.Series([(o, a) in pairs for o, a in zip(m["organism_amrsn"], m["antibiotic"])], index=m.index)
