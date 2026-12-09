"""India's SDG 3.d.2 values from the WHO Global Health Observatory (archived JSON, never a live call here).

`value` and `value_text` are the displayed figure (one decimal, as published); `numeric_value` is the API's
NumericValue, which can carry two decimals (2017 E. coli: displayed 75.1, numeric 75.11).
"""
from __future__ import annotations

import pandas as pd

COLUMNS = ["indicator", "year", "value", "value_text", "numeric_value", "source_comment", "gho_date"]


def parse_gho(payload: dict, indicator: str) -> pd.DataFrame:
    rows = []
    for d in payload["value"]:
        if d.get("SpatialDim") != "IND":
            continue
        rows.append({"indicator": indicator, "year": int(d["TimeDim"]), "value": float(d["Value"]),
                     "value_text": str(d["Value"]).strip(), "numeric_value": d.get("NumericValue"),
                     "source_comment": d.get("Comments") or "", "gho_date": (d.get("Date") or "")[:10]})
    return pd.DataFrame(rows, columns=COLUMNS).sort_values("year").reset_index(drop=True)
