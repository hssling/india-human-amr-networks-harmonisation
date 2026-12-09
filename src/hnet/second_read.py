"""Second, independent read of table pages (from page images) and its comparison with the word-position extraction.

The second read is made by an AI vision model pinned in the analysis plan (Claude Opus, claude-opus-5-5) from page
images rendered here, using docs/SECOND_READ_PROMPT.md; its output uses the same long format as hnet.extract.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

KEY = ["source_id", "pdf_page", "table_no", "row_label", "column_label"]


def render_page(pdf: Path, pdf_page: int, out: Path, dpi: int = 200) -> Path:
    import fitz
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(pdf) as doc:
        doc[pdf_page - 1].get_pixmap(dpi=dpi).save(out)
    return out


def _label(s) -> str:
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def _cell(s) -> str:
    return re.sub(r"\s+", "", "" if pd.isna(s) else str(s))


def compare_reads(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    def keyed(df):
        df = df.copy()
        df["pdf_page"] = df["pdf_page"].astype(int)
        df["table_no"] = df["table_no"].astype(str)
        df["row_label"] = df["row_label"].map(_label)
        df["column_label"] = df["column_label"].map(_label)
        return df[KEY + ["cell_raw"]]
    m = keyed(a).merge(keyed(b), on=KEY, how="outer", suffixes=("_a", "_b"), indicator=True)
    m = m.rename(columns={"cell_raw_a": "cell_a", "cell_raw_b": "cell_b"})
    m["parsed_equal"] = [(_cell(x) == _cell(y)) and ind == "both"
                         for x, y, ind in zip(m["cell_a"], m["cell_b"], m["_merge"])]
    m["kind"] = [("match" if eq else "value_differs") if ind == "both" else
                 ("missing_in_a" if ind == "right_only" else "missing_in_b")
                 for eq, ind in zip(m["parsed_equal"], m["_merge"])]
    return m.drop(columns="_merge")[KEY + ["cell_a", "cell_b", "parsed_equal", "kind"]]
