"""Frozen comparison rules (analysis plan): rounding intervals, pooling, SDG reproduction, one-directional classes.

A printed value p with d decimals stands for [p - 0.5*10^-d, p + 0.5*10^-d], both ends inclusive. Counts consistent
with a printed percentage of n isolates run from ceil(n*lo/100) to floor(n*hi/100). Arithmetic is exact (Decimal),
so boundary cases are not decided by binary floating-point error.

Classes compare a resistant interval (NARS-Net %R) with a non-susceptible interval (AMRSN 100 - %S). %NS can never be
below %R for the same isolates, so only R_exceeds_NS is a disagreement the definitions cannot explain. Whether an
NS_exceeds_R gap is genuine or only an upper bound is decided outside this module (breakpoint edition).
"""
from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

CLASSES = ("consistent", "R_exceeds_NS", "NS_exceeds_R", "not_comparable")


def _half_unit(decimals: int) -> Decimal:
    return Decimal(5) / (Decimal(10) ** (decimals + 1))


def count_interval(n_tested: int, pct_printed: float, decimals: int) -> tuple[int, int]:
    if n_tested <= 0:
        raise ValueError("n_tested must be positive")
    p, h, n = Decimal(str(pct_printed)), _half_unit(decimals), Decimal(n_tested)
    lo = (n * (p - h) / 100).to_integral_value(rounding=ROUND_CEILING)
    hi = (n * (p + h) / 100).to_integral_value(rounding=ROUND_FLOOR)
    return max(int(lo), 0), min(int(hi), n_tested)


def pct_interval(lo: int, hi: int, n: int) -> tuple[float, float]:
    return float(Decimal(100 * lo) / n), float(Decimal(100 * hi) / n)


def pooled_interval(parts: list[tuple[int, float, int]]) -> tuple[float, float]:
    lo = hi = n = 0
    for n_tested, pct, dec in parts:
        a, b = count_interval(n_tested, pct, dec)
        lo, hi, n = lo + a, hi + b, n + n_tested
    return pct_interval(lo, hi, n)


def reproduces(sdg_value: float, sdg_decimals: int, interval: tuple[float, float]) -> bool:
    v, h = Decimal(str(sdg_value)), _half_unit(sdg_decimals)
    a, b = Decimal(str(interval[0])), Decimal(str(interval[1]))
    return v - h <= b and a <= v + h


def classify(r_interval, ns_interval) -> str:
    if r_interval is None or ns_interval is None or None in r_interval or None in ns_interval:
        return "not_comparable"
    r_lo, r_hi = r_interval
    ns_lo, ns_hi = ns_interval
    if r_lo > ns_hi:
        return "R_exceeds_NS"
    if ns_lo > r_hi:
        return "NS_exceeds_R"
    return "consistent"
