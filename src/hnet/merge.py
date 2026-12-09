"""Resolve the two reads (plan section 5): agreement keeps the script value; a disagreement explained by a known
extraction artefact takes the image read; anything else is unresolved and goes to the author's check.

Rules, in order:
1. match -> script value ("agreed").
2. wrapped digits: the script value with spaces removed equals the image read with spaces removed -> image read.
3. table misread: in a table where more than 25% of compared cells disagree, the script's layout handling failed,
   so every cell of that table takes the image read (each such cell is also eligible for the author's sample).
4. a script-only row whose label holds values, or whose label is not an antibiotic name (a fragment of a wrapped
   name), is an extraction artefact: discarded.
5. missing in script -> image read. Missing in image read (a cell only the script found) -> unresolved.
6. any other disagreement -> unresolved.
"""
from __future__ import annotations

import re

import pandas as pd

TABLE_MISREAD = 0.25


def _canonical() -> set[str]:
    from hnet.matching import _antibiotics
    return set(_antibiotics().values())


def _sq(x) -> str:
    return re.sub(r"\s+", "", "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x))


def resolve(comp: pd.DataFrame) -> pd.DataFrame:
    df = comp.copy()
    bad = df.groupby(["source_id", "pdf_page", "table_no"])["kind"].transform(lambda s: (s != "match").mean())
    finals, how = [], []
    for r, share in zip(df.itertuples(), bad):
        if r.kind == "match":
            finals.append(r.script), how.append("agreed")
        elif r.kind == "value_differs" and _sq(r.script) == _sq(r.image_read):
            finals.append(r.image_read), how.append("image: wrapped digits")
        elif share > TABLE_MISREAD and r.kind != "missing_in_image_read":
            finals.append(r.image_read), how.append("image: table misread by script")
        elif r.kind == "missing_in_image_read" and re.search(r"\d+\s*/|\(\s*\d", str(r.antibiotic)):
            finals.append(None), how.append("discarded: script row label held values")
        elif r.kind == "missing_in_image_read" and str(r.antibiotic) not in _canonical():
            finals.append(None), how.append("discarded: script label fragment")
        elif r.kind == "missing_in_script":
            finals.append(r.image_read), how.append("image: missed by script")
        else:
            finals.append(r.script if r.kind == "missing_in_image_read" else r.image_read)
            how.append("unresolved")
    df["final_raw"], df["resolution"] = finals, how
    return df
