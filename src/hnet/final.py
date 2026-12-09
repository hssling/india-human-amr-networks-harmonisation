"""Final cell values: the script extraction with the resolved second read applied (plan section 5).

Rows on analysed pages are matched to the resolution sheet by source, page, table, canonical antibiotic and column
label (case- and space-insensitive). "agreed" keeps the row; an image resolution replaces the raw cell and re-parses
it; a discarded row is dropped; a cell only the image read found is added, with its keys copied from a row of the
same table and column. Rows on pages that were not analysed are kept unchanged (read_resolution "not analysed").
"""
from __future__ import annotations

import re

import pandas as pd

from hnet.cells import parse_amrsn, parse_narsnet
from hnet.extract import amrsn_order
from hnet.keys import AMRSN_SPECIMEN_COLUMNS, LOCATIONS, NARSNET_SPECIMEN
from hnet.matching import normalise_antibiotic

PARSED = ["status", "n_s", "n_tested", "n_r", "pct_s_printed", "pct_s_calc", "pct_r_printed", "pct_decimals",
          "ci_lo", "ci_hi", "flag"]


def _abx(x) -> str:
    try:
        return normalise_antibiotic(x)
    except KeyError:
        return re.sub(r"\s+", " ", str(x)).strip().lower()


def _col(x) -> str:
    return re.sub(r"\s+", "", str(x)).lower()


def _parse(raw: str, network: str) -> dict:
    p = parse_amrsn(amrsn_order(raw)) if network == "amrsn" else parse_narsnet(raw)
    return {k: p.get(k) for k in PARSED}


def build_final(values: pd.DataFrame, resolved: pd.DataFrame) -> pd.DataFrame:
    v = values.copy()
    for c in PARSED:
        if c not in v.columns:
            v[c] = None
    v["read_resolution"] = "not analysed"
    pages = set(zip(resolved["source_id"].astype(str), resolved["pdf_page"].astype(str)))
    v["_k"] = list(zip(v["source_id"].astype(str), v["pdf_page"].astype(str), v["table_no"].astype(str),
                       v["row_label"].map(_abx), v["column_label"].map(_col)))
    index = {k: i for i, k in zip(v.index, v["_k"])}
    drop, extra = [], []
    for r in resolved.itertuples():
        k = (str(r.source_id), str(r.pdf_page), str(r.table_no), str(r.antibiotic), str(r.column))
        i = index.get(k)
        how = str(r.resolution)
        if how.startswith("discarded"):
            if i is not None:
                drop.append(i)
            continue
        if i is not None:
            v.at[i, "read_resolution"] = how
            if how != "agreed" and isinstance(r.final_raw, str):
                v.at[i, "cell_raw"] = r.final_raw
                for c, val in _parse(r.final_raw, v.at[i, "network"]).items():
                    v.at[i, c] = val
            continue
        if not isinstance(r.final_raw, str):
            continue
        same = v[(v["source_id"].astype(str) == k[0]) & (v["pdf_page"].astype(str) == k[1])
                 & (v["table_no"].astype(str) == k[2])]
        same_col = same[same["column_label"].map(_col) == k[4]]
        tmpl = (same_col if len(same_col) else same)
        if tmpl.empty:
            continue
        row = tmpl.iloc[0].to_dict()
        row.update(row_label=r.antibiotic, antibiotic=r.antibiotic if r.antibiotic else "", cell_raw=r.final_raw,
                   read_resolution=how, key_flag="")
        if not len(same_col):
            row["column_label"] = r.column
            # keys that the column carries (specimen, location, year) come from this column, not the template row
            col = str(r.column).lower().replace(" ", "")
            row.update(column_keys(r.column, row["network"]))
            m = re.match(r"^year-?(20\d\d)$", col)
            if m:
                row.update(data_year=m.group(1), restated=str(int(m.group(1)) < int(row["report_year"])))
        row.update(_parse(r.final_raw, row["network"]))
        extra.append(row)
    for i in v.index:
        if (str(v.at[i, "source_id"]), str(v.at[i, "pdf_page"])) in pages and v.at[i, "read_resolution"] == "not analysed":
            v.at[i, "read_resolution"] = "analysed page, not compared"
    v = v.drop(index=drop)
    out = pd.concat([v, pd.DataFrame(extra)], ignore_index=True) if extra else v.reset_index(drop=True)
    return out.drop(columns=["_k"])


def table_templates(values: pd.DataFrame, resolved: pd.DataFrame, inventory: pd.DataFrame) -> pd.DataFrame:
    """One placeholder row (status "template") per resolved table that has no script row, keyed from the table
    inventory (organism and specimen from the caption), so that build_final can key cells only the image reads
    found (image-only tables, e.g. AMRSN 2018). The caller drops the placeholders after build_final."""
    from hnet.keys import add_keys

    have = set(zip(values["source_id"].astype(str), values["pdf_page"].astype(str), values["table_no"].astype(str)))
    inv = inventory[inventory["kind"] == "table"].astype(str)
    rows = []
    for k in sorted(set(zip(resolved["source_id"].astype(str), resolved["pdf_page"].astype(str),
                            resolved["table_no"].astype(str))) - have):
        hit = inv[(inv["source_id"] == k[0]) & (inv["table_no"] == k[2])]
        if hit.empty:
            continue
        r = hit.iloc[0]
        base = pd.DataFrame([{"source_id": k[0], "pdf_page": k[1], "table_no": k[2], "row_label": "",
                              "column_label": "", "cell_raw": "", "status": "template", "flag": ""}])
        keyed = add_keys(base, {"network": r["network"], "report_year": r["report_year"],
                                "organism_raw": r["organism_raw"], "specimen_raw": r["specimen_raw"],
                                "layout": r["layout"]})
        rows.append(keyed.iloc[0].to_dict())
    return pd.DataFrame(rows)


UNKEYED_GROUPS = {"mssa", "cons", "sosa"}   # printed groups that are never paired (not in the synonym files)


def _place(part: str, network: str) -> dict | None:
    from hnet.keys import _amrsn_specimen

    k = part.lower().replace(" ", "")
    if network == "amrsn" and k in AMRSN_SPECIMEN_COLUMNS:
        return {"matched_specimen": AMRSN_SPECIMEN_COLUMNS[k], "location": "all"}
    if network == "narsnet" and k in NARSNET_SPECIMEN:
        return {"matched_specimen": NARSNET_SPECIMEN[k], "location": "all"}
    if k in LOCATIONS:
        return {"location": LOCATIONS[k]}
    if network == "amrsn" and _amrsn_specimen(part) != part.lower():   # a specimen rule fired
        return {"matched_specimen": _amrsn_specimen(part), "location": "all"}
    return None


def _org(part: str) -> str | None:
    from hnet.matching import normalise_organism

    if part.lower().replace(" ", "") in UNKEYED_GROUPS:
        return ""
    try:
        return normalise_organism(part)
    except KeyError:
        return None


def column_keys(col: str, network: str) -> dict:
    """Keys a column label carries in an image-only table: a location or specimen, an organism, or (two-level
    headers transcribed as one label, e.g. "S. aureus Total", "Blood E.faecalis") both."""
    col = re.sub(r"\s+", " ", str(col)).strip()
    k = col.lower().replace(" ", "")
    if k in LOCATIONS or k in (AMRSN_SPECIMEN_COLUMNS if network == "amrsn" else NARSNET_SPECIMEN):
        return _place(col, network)
    o = _org(col)
    if o is not None:
        return {"organism": o}
    words = col.split(" ")
    for i in range(1, len(words)):
        left, right = " ".join(words[:i]), " ".join(words[i:])
        for org_part, place_part in ((left, right), (right, left)):
            o, p = _org(org_part), _place(place_part, network)
            if o is not None and p is not None:
                return {"organism": o} | p
    p = _place(col, network)   # a specimen phrase such as "All Specimens (except urine)"
    return p if p is not None else {}
