"""G4: hospitals named by both networks. Fuzzy proposals (rapidfuzz token_set_ratio on the site name, cities must
agree after normalisation), each then confirmed or rejected by hand in data/site_matches_checked.csv."""
from __future__ import annotations

import re

import pandas as pd
from rapidfuzz import fuzz

THRESHOLD = 90
CITY_ALIAS = {"bangalore": "bengaluru", "bombay": "mumbai", "calcutta": "kolkata", "madras": "chennai",
              "delhi": "new delhi", "gurgaon": "gurugram", "trivandrum": "thiruvananthapuram", "mysore": "mysuru",
              "pondicherry": "puducherry", "vellore": "vellore"}


def _city(c: str) -> str:
    c = re.sub(r"[^a-z ]", " ", str(c).lower()).strip()
    c = re.sub(r"\s+", " ", c)
    return CITY_ALIAS.get(c, c)


def _name(n: str) -> str:
    n = str(n).lower().replace("&", " and ")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", n)).strip()


def propose_matches(a: pd.DataFrame, b: pd.DataFrame, threshold: int = THRESHOLD) -> pd.DataFrame:
    rows = []
    for _, x in a.iterrows():
        for _, y in b.iterrows():
            cx, cy = _city(x["city"]), _city(y["city"])
            if not cx or not cy or (cx != cy and cx not in cy and cy not in cx):
                continue
            s = fuzz.token_set_ratio(_name(x["site_name"]), _name(y["site_name"]))
            if s >= threshold:
                rows.append({"site_a": x["site_name"], "city_a": x["city"], "site_b": y["site_name"],
                             "city_b": y["city"], "score": round(s, 1)})
    return pd.DataFrame(rows, columns=["site_a", "city_a", "site_b", "city_b", "score"])


def named_sites(s: pd.DataFrame) -> dict[int, int]:
    """Named institutions per report year: distinct (name, city) pairs in annual reports (procedure documents are
    excluded). Name alone undercounts: AMRSN lists 'AIIMS' in New Delhi, Jodhpur and Bhopal as separate centres."""
    s = s[~s["source_id"].str.contains("sop")]
    keys = s.assign(n=s["site_name"].map(_name), c=s["city"].map(_city))
    return {int(y): len(set(zip(g["n"], g["c"]))) for y, g in keys.groupby("report_year")}
