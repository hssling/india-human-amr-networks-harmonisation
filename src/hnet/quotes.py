"""Verify that a quoted passage is verbatim on the cited page text (whitespace collapsed, line-end hyphens joined,
quote marks and dashes normalised). Returns "ok", "on adjacent page N" or "not found"."""
from __future__ import annotations

import re
from pathlib import Path

from hnet import REPO_ROOT

TEXT = REPO_ROOT / "data_local" / "text"


def _norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ")
    s = re.sub(r"([A-Za-z])-[ \t]*\n\s*([a-z])", r"\1\2", s)  # only a word hyphenated across a line end
    return re.sub(r"\s+", " ", s).strip().lower()


def _page(root: Path, source_id: str, page: int) -> str:
    f = Path(root) / source_id / f"p{int(page):03d}.txt"
    return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""


def verify_quote(quote: str, source_id: str, page: int, root: Path = TEXT) -> str:
    q = _norm(quote)
    if not q:
        return "not found"
    # a quote may keep a line-end hyphen ("semi- annual") where the page text joins it ("semiannual")
    variants = {q, re.sub(r"([a-z])- ([a-z])", r"\1\2", q)}

    def found(text: str) -> bool:
        t = _norm(text)
        return any(v in t for v in variants)

    if found(_page(root, source_id, page)):
        return "ok"
    for p in (int(page) - 1, int(page) + 1):
        if p > 0 and found(_page(root, source_id, p)):
            return f"on adjacent page {p}"
    return "not found"
