"""Canonical keys for extracted cells: organism, antibiotic, matched specimen, location, data year, restated.

Inputs are the long rows of hnet.extract plus the table's inventory row (network, report_year, organism_raw,
specimen_raw, layout). A name not in the synonym files is never dropped: the key is left empty and `key_flag` says
which name was unmapped.
"""
from __future__ import annotations

import re

import pandas as pd

from hnet.gate import _TAIL, NON_URINE
from hnet.matching import normalise_antibiotic, normalise_organism

LOCATIONS = {"opd": "OPD", "ward": "Ward", "icu": "ICU", "total": "Total"}
GROUP_COLUMNS = {"s. aureus", "mssa", "mrsa", "cons"}
NARSNET_SPECIMEN = {"blood": "blood", "pa": "pus", "osbf": "osbf", "urine": "urine", "stool": "faeces",
                    "blood+pa+osbf": NON_URINE, "pa+osbf": "pus+osbf"}


AMRSN_SPECIMEN_COLUMNS = {"blood": "blood", "urine": "urine", "csf": "csf", "lrt": "lrt", "pus": "pus",
                          "pus/exudate": "pus", "pus/exudates": "pus", "faeces": "faeces", "stool": "faeces",
                          "superficialinfection": "superficial infection", "deepinfection": "deep infection",
                          "sterilesites": "sterile sites", "sterilebodyfluids": "sterile body fluids"}


def _amrsn_specimen(specimen_raw: str) -> str:
    s = str(specimen_raw).lower()
    if s.startswith("blood"):
        return "blood"
    if s.startswith("urine"):
        return "urine"
    if s.startswith("pus") or "exudate" in s:
        return "pus"
    if "except" in s and "urine" in s:
        return NON_URINE
    if "faec" in s or "fecal" in s or s.startswith("stool"):
        # "all samples (except faeces)" still contains urine: not comparable with non-urine non-faecal
        return "faeces" if "except" not in s else "all except faeces"
    return s or "unstated"


def _organism(column: str, organism_raw: str) -> tuple[str, str]:
    if column.lower() in GROUP_COLUMNS:
        try:
            return normalise_organism(column), ""
        except KeyError:
            return "", f"unmapped organism {column!r}"
    try:
        # keys use the organism as named (MRSA stays MRSA, staphylococci stay a group); the S. aureus alias in
        # gate.clean_organisms is for availability only (final review of the audit, C1)
        orgs = [normalise_organism(_TAIL.sub("", p).strip(" ,"))
                for p in re.split(r"\s+and\s+|,\s*", str(organism_raw).replace("*", "").strip()) if p.strip(" ,")]
    except KeyError:
        return "", f"unmapped organism {organism_raw!r}"
    if len(orgs) != 1:
        return "", f"caption names {len(orgs)} organisms"
    return orgs[0], ""


def add_keys(df: pd.DataFrame, inv: dict) -> pd.DataFrame:
    out = df.copy()
    report_year = int(inv["report_year"])
    keys = []
    for r in out.itertuples():
        col = str(r.column_label)
        flags = []
        org, f = _organism(col, inv["organism_raw"])
        if f:
            flags.append(f)
        try:
            abx = normalise_antibiotic(r.row_label)
        except KeyError:
            abx = ""
            flags.append(f"unmapped antibiotic {r.row_label!r}")
        m = re.match(r"^Year-?(20\d\d)$", col)
        data_year = int(m.group(1)) if m else report_year
        location = LOCATIONS.get(col.lower(), "all")
        if inv["network"] == "narsnet":
            spec = NARSNET_SPECIMEN.get(col.lower().replace(" ", ""), "unstated")
        elif col.lower().replace(" ", "") in AMRSN_SPECIMEN_COLUMNS:
            # sample-wise tables: the column is the specimen
            spec = AMRSN_SPECIMEN_COLUMNS[col.lower().replace(" ", "")]
        else:
            spec = _amrsn_specimen(inv.get("specimen_raw", ""))
        keys.append({"network": inv["network"], "report_year": report_year, "data_year": data_year,
                     "organism": org, "antibiotic": abx, "matched_specimen": spec, "location": location,
                     "restated": data_year < report_year, "key_flag": "; ".join(flags)})
    return pd.concat([out.reset_index(drop=True), pd.DataFrame(keys)], axis=1)
