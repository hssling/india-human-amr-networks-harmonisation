"""G3: can India's SDG 3.d.2 values be reproduced from either network's published blood figures? (plan section 3)

(a) NARS-Net: its %R interval reproduces the SDG value or not (hnet.rules.reproduces).
(b) AMRSN: 100 - %S is an upper bound on %R, so AMRSN is "consistent with (upper bound)" when the SDG value's range
    reaches down to or below that bound, and "excludes" the SDG value otherwise.
(c) Pooled by isolate counts: lower = NARS-Net resistant count (lower end) / combined N; upper = (NARS-Net resistant
    count, upper end + AMRSN non-susceptible count) / combined N.
"""
from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

from hnet.rules import reproduces


def narsnet_outcome(sdg: float, decimals: int, r_interval) -> str:
    return "reproduces" if reproduces(sdg, decimals, r_interval) else "does not reproduce"


def amrsn_outcome(sdg: float, decimals: int, ns: Fraction) -> str:
    low = Fraction(Decimal(str(sdg))) - Fraction(5, 10 ** (decimals + 1))
    return "consistent with (upper bound)" if low <= ns else "excludes"


def pooled_bounds(nar: tuple[int, int, int], amr: tuple[int, int]) -> tuple[Fraction, Fraction]:
    """nar = (resistant count lower, upper, N tested); amr = (non-susceptible count, N tested)."""
    r_lo, r_hi, n1 = nar
    ns, n2 = amr
    n = n1 + n2
    return Fraction(100 * r_lo, n), Fraction(100 * (r_hi + ns), n)
