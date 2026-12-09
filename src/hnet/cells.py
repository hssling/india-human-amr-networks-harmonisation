"""Parse single table cells as printed in the two networks' reports.

AMRSN prints "susceptible/tested (percent susceptible)", sometimes split over two lines, with "*" marking small
denominators. NARS-Net prints "tested (percent resistant) CI-low-CI-high"; "X" or an empty cell means not tested.
A cell is never dropped: anything that does not parse is returned with status "unparsed".
"""
from __future__ import annotations

import re

from hnet.rules import count_interval

# Whitespace is allowed only around "/", "(", ")" and "%" (a cell split over two lines), never inside a number,
# so a stray digit beside a count ("4539 9/99492") does not parse instead of being glued into the numerator.
AMRSN = re.compile(r"^(\*)? ?(\d+) ?/ ?(\d+)(?: ?\( ?(-|\d+(?:\.\d+)?)? ?%? ?\))?$")
_NUM = r"\d+(?:\.\d+)?"
# 2024-style "2278 (86) 85.0-87.8" and 2023-style "1901 87 85.9-88.9" (no brackets; then the CI is required, so a
# lone count never parses). Whitespace is significant in the second form, so these run on single-spaced text.
NARSNET = re.compile(r"^(\d+) ?\((\d+(?:\.(\d+))?)\)(?: ?(" + _NUM + r") ?- ?(" + _NUM + r"))?$")
# 2018-2021 layout: number tested, number resistant, %R, with thousands commas ("3,650 2,319 64") (DEV-2)
NARSNET_COUNTS = re.compile(r"^(\d{1,3}(?:,\d{3})+|\d+) (\d{1,3}(?:,\d{3})+|\d+) (\d+(?:\.(\d+))?)$")
# 2018 layout: number tested and %R with a percent sign ("3962 69%") (DEV-3)
NARSNET_PCT = re.compile(r"^(\d{1,3}(?:,\d{3})+|\d+) (\d+(?:\.(\d+))?) ?%$")
NARSNET_BARE = re.compile(r"^(\d+) (\d+(?:\.(\d+))?) (" + _NUM + r") ?- ?(" + _NUM + r")$")
# printed vs computed percent susceptible: consistent when the count lies in the rounding interval of the printed
# percentage at its printed precision (hnet.rules.count_interval)


def _squash(cell: str) -> str:
    return re.sub(r"\s+", "", cell or "")


def label_has_values(label: str) -> bool:
    """A row label that holds value tokens ("1511 / Vancomycin (9") signals a misassigned row."""
    return bool(re.search(r"\d+\s*/|\(\s*\d", label or ""))


def parse_amrsn(cell: str) -> dict:
    out = {"status": "unparsed", "n_s": None, "n_tested": None, "pct_s_printed": None, "pct_s_calc": None,
           "flag": ""}
    m = AMRSN.match(re.sub(r"\s+", " ", cell or "").strip())
    if not m:
        return out
    star, s, n, pct = m.groups()
    s, n = int(s), int(n)
    flags = []
    if n == 0 or s > n:
        out.update(status="implausible", n_s=s, n_tested=n, flag="numerator above denominator or zero denominator")
        return out
    calc = round(100 * s / n, 1)
    printed = float(pct) if pct not in (None, "-") else None
    if printed is not None:
        decimals = len(pct.split(".")[1]) if "." in pct else 0
        lo, hi = count_interval(n, printed, decimals)
        if not lo <= s <= hi:
            flags.append(f"printed {printed:.1f} != computed {calc:.1f}")
    if star:
        flags.append("asterisk in source (small denominator)")
    out.update(status="value", n_s=s, n_tested=n, pct_s_printed=printed, pct_s_calc=calc, flag="; ".join(flags))
    return out


def parse_narsnet(cell: str) -> dict:
    out = {"status": "unparsed", "n_tested": None, "n_r": None, "pct_r_printed": None, "pct_decimals": None,
           "ci_lo": None, "ci_hi": None, "flag": ""}
    sq = _squash(cell)
    if sq in ("", "X", "x"):
        out["status"] = "not_tested"
        return out
    spaced = re.sub(r"\s+", " ", cell).strip()
    c = NARSNET_COUNTS.match(spaced)
    if c and c.group(4) and len(c.group(4)) > 2:
        # no report prints a percentage to more than two decimals: 'N %R <long decimal>' is the 'N %R CI' layout with
        # a misprinted CI (NARS-Net 2025 Table 9, blood), not 'N resistant %R'
        n, pct = c.group(1), c.group(2)
        out.update(status="value", n_tested=int(n.replace(",", "")), pct_r_printed=float(pct),
                   pct_decimals=len(pct.split(".")[1]) if "." in pct else 0, flag=f"CI misprinted ({c.group(3)})")
        return out
    if c:
        n, k, pct, dec = c.groups()
        n, k = int(n.replace(",", "")), int(k.replace(",", ""))
        d = len(dec) if dec else 0
        if n == 0 or k > n:
            out.update(status="implausible", n_tested=n, n_r=k, flag="resistant count above number tested")
            return out
        lo, hi = count_interval(n, float(pct), d)
        flag = "" if lo <= k <= hi else f"printed {float(pct):g} != computed {100 * k / n:.1f}"
        out.update(status="value", n_tested=n, n_r=k, pct_r_printed=float(pct), pct_decimals=d, flag=flag)
        return out
    q = NARSNET_PCT.match(spaced)
    if q:
        n, pct, dec = q.groups()
        out.update(status="value", n_tested=int(n.replace(",", "")), pct_r_printed=float(pct),
                   pct_decimals=len(dec) if dec else 0)
        return out
    m = NARSNET.match(spaced) or NARSNET_BARE.match(spaced)
    if not m:
        return out
    n, pct, dec, lo, hi = m.groups()
    out.update(status="value", n_tested=int(n), pct_r_printed=float(pct), pct_decimals=len(dec) if dec else 0,
               ci_lo=float(lo) if lo else None, ci_hi=float(hi) if hi else None)
    return out
