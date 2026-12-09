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
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def _page(root: Path, source_id: str, page: int) -> str:
    f = Path(root) / source_id / f"p{int(page):03d}.txt"
    return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""


def verify_quote(quote: str, source_id: str, page: int, root: Path = TEXT) -> str:
    q = _norm(quote)
    if not q:
        return "not found"
    if q in _norm(_page(root, source_id, page)):
        return "ok"
    for p in (int(page) - 1, int(page) + 1):
        if p > 0 and q in _norm(_page(root, source_id, p)):
            return f"on adjacent page {p}"
    return "not found"
