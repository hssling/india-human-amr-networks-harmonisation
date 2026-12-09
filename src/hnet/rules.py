"""Frozen comparison rules (analysis plan): rounding intervals, pooling, SDG reproduction, one-directional classes.

A printed value p with d decimals stands for [p - 0.5*10^-d, p + 0.5*10^-d], both ends inclusive. Counts consistent
with a printed percentage of n isolates run from ceil(n*lo/100) to floor(n*hi/100). All arithmetic is exact
(Decimal for printed values, Fraction for proportions), so no boundary case is decided by floating-point error.
Percent intervals are returned as Fractions (they compare equal to the matching floats, e.g. Fraction(99, 2) == 49.5).

Classes compare a resistant interval (NARS-Net %R) with a non-susceptible interval (AMRSN 100 - %S). %NS can never be
below %R for the same isolates, so only R_exceeds_NS is a disagreement the definitions cannot explain. Whether an
NS_exceeds_R gap is genuine or only an upper bound is decided outside this module (breakpoint edition).
"""
from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from fractions import Fraction

CLASSES = ("consistent", "R_exceeds_NS", "NS_exceeds_R", "not_comparable")


def _exact(x) -> Fraction:
    """Exact value of a printed number or of an interval end (floats are read through their shortest repr)."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, (int, Decimal)):
        return Fraction(x)
    return Fraction(str(x))


def _half_unit(decimals: int) -> Decimal:
    return Decimal(5) / (Decimal(10) ** (decimals + 1))


def count_interval(n_tested: int, pct_printed: float, decimals: int) -> tuple[int, int]:
    """Integer counts out of n_tested consistent with a printed percentage."""
    if n_tested <= 0:
        raise ValueError("n_tested must be positive")
    p, h, n = Decimal(str(pct_printed)), _half_unit(decimals), Decimal(n_tested)
    lo = (n * (p - h) / 100).to_integral_value(rounding=ROUND_CEILING)
    hi = (n * (p + h) / 100).to_integral_value(rounding=ROUND_FLOOR)
    return max(int(lo), 0), min(int(hi), n_tested)


def pct_interval(lo: int, hi: int, n: int) -> tuple[Fraction, Fraction]:
    """Percent interval of counts lo..hi out of n."""
    return Fraction(100 * lo, n), Fraction(100 * hi, n)


def pct_only_interval(pct_printed: float, decimals: int) -> tuple[Fraction, Fraction]:
    """Percent interval of a printed percentage with no denominator (charts, narrative)."""
    p, h = _exact(Decimal(str(pct_printed))), _exact(_half_unit(decimals))
    return max(p - h, Fraction(0)), min(p + h, Fraction(100))


def ns_interval_from_counts(n_susceptible: int, n_tested: int) -> tuple[Fraction, Fraction]:
    """Exact non-susceptible percentage from AMRSN susceptible/tested counts (a point interval)."""
    if n_tested <= 0:
        raise ValueError("n_tested must be positive")
    v = Fraction(100 * (n_tested - n_susceptible), n_tested)
    return v, v


def ns_interval_from_pct(pct_s_printed: float, decimals: int) -> tuple[Fraction, Fraction]:
    """Non-susceptible interval (100 - %S) from a printed percentage susceptible."""
    lo, hi = pct_only_interval(pct_s_printed, decimals)
    return 100 - hi, 100 - lo


def pooled_parts(parts: list[tuple]) -> tuple[Fraction, Fraction]:
    """Pooled percent interval. Each part is ("count", k, n) for an exact count k of n, or ("pct", p, d, n) for a
    printed percentage p with d decimals of n isolates."""
    lo = hi = n = 0
    for part in parts:
        if part[0] == "count":
            _, k, m = part
            a = b = int(k)
        elif part[0] == "pct":
            _, p, d, m = part
            a, b = count_interval(int(m), p, int(d))
        else:
            raise ValueError(f"unknown part kind: {part[0]!r}")
        lo, hi, n = lo + a, hi + b, n + int(m)
    return pct_interval(lo, hi, n)


def pooled_interval(parts: list[tuple[int, float, int]]) -> tuple[Fraction, Fraction]:
    """Pooled interval of printed percentages: parts are (n_tested, pct_printed, decimals)."""
    return pooled_parts([("pct", p, d, n) for n, p, d in parts])


def reproduces(sdg_value: float, sdg_decimals: int, interval) -> bool:
    """True if the SDG value's own half-unit range overlaps the interval."""
    v, h = _exact(Decimal(str(sdg_value))), _exact(_half_unit(sdg_decimals))
    a, b = _exact(interval[0]), _exact(interval[1])
    return v - h <= b and a <= v + h


def classify(r_interval, ns_interval) -> str:
    if r_interval is None or ns_interval is None or None in r_interval or None in ns_interval:
        return "not_comparable"
    r_lo, r_hi = (_exact(x) for x in r_interval)
    ns_lo, ns_hi = (_exact(x) for x in ns_interval)
    if r_lo > ns_hi:
        return "R_exceeds_NS"
    if ns_lo > r_hi:
        return "NS_exceeds_R"
    return "consistent"
