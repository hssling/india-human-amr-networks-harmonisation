"""Parse single table cells as printed in the two networks' reports.

AMRSN prints "susceptible/tested (percent susceptible)", sometimes split over two lines, with "*" marking small
denominators. NARS-Net prints "tested (percent resistant) CI-low-CI-high"; "X" or an empty cell means not tested.
A cell is never dropped: anything that does not parse is returned with status "unparsed".
"""
from __future__ import annotations

import re

AMRSN = re.compile(r"^(\*)?(\d+)/(\d+)(?:\(([-\d.]+)%?\))?$")
_NUM = r"\d+(?:\.\d+)?"
# 2024-style "2278 (86) 85.0-87.8" and 2023-style "1901 87 85.9-88.9" (no brackets; then the CI is required, so a
# lone count never parses). Whitespace is significant in the second form, so these run on single-spaced text.
NARSNET = re.compile(r"^(\d+) ?\((\d+(?:\.(\d+))?)\)(?: ?(" + _NUM + r") ?- ?(" + _NUM + r"))?$")
NARSNET_BARE = re.compile(r"^(\d+) (\d+(?:\.(\d+))?) (" + _NUM + r") ?- ?(" + _NUM + r")$")
TOL = 0.15  # printed vs computed percent susceptible (study 04 rule)


def _squash(cell: str) -> str:
    return re.sub(r"\s+", "", cell or "")


def parse_amrsn(cell: str) -> dict:
    out = {"status": "unparsed", "n_s": None, "n_tested": None, "pct_s_printed": None, "pct_s_calc": None,
           "flag": ""}
    m = AMRSN.match(_squash(cell))
    if not m:
        return out
    star, s, n, pct = m.groups()
    s, n = int(s), int(n)
    flags = []
    calc = round(100 * s / n, 1) if n else None
    printed = float(pct) if pct not in (None, "-") else None
    if printed is not None and calc is not None and abs(printed - calc) > TOL:
        flags.append(f"printed {printed:.1f} != computed {calc:.1f}")
    if star:
        flags.append("asterisk in source (small denominator)")
    out.update(status="value", n_s=s, n_tested=n, pct_s_printed=printed, pct_s_calc=calc, flag="; ".join(flags))
    return out


def parse_narsnet(cell: str) -> dict:
    out = {"status": "unparsed", "n_tested": None, "pct_r_printed": None, "pct_decimals": None, "ci_lo": None,
           "ci_hi": None, "flag": ""}
    sq = _squash(cell)
    if sq in ("", "X", "x"):
        out["status"] = "not_tested"
        return out
    spaced = re.sub(r"\s+", " ", cell).strip()
    m = NARSNET.match(spaced) or NARSNET_BARE.match(spaced)
    if not m:
        return out
    n, pct, dec, lo, hi = m.groups()
    out.update(status="value", n_tested=int(n), pct_r_printed=float(pct), pct_decimals=len(dec) if dec else 0,
               ci_lo=float(lo) if lo else None, ci_hi=float(hi) if hi else None)
    return out
