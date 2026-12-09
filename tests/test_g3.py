from fractions import Fraction

from hnet.g3 import amrsn_outcome, narsnet_outcome, pooled_bounds


def test_narsnet_interval_reproduces_or_not():
    assert narsnet_outcome(80.1, 1, (Fraction(79), Fraction(81))) == "reproduces"
    assert narsnet_outcome(80.1, 1, (Fraction(82), Fraction(83))) == "does not reproduce"


def test_amrsn_upper_bound_logic():
    assert amrsn_outcome(80.1, 1, Fraction(85)) == "consistent with (upper bound)"
    assert amrsn_outcome(80.1, 1, Fraction(70)) == "excludes"
    assert amrsn_outcome(80.1, 1, Fraction(8010, 100)) == "consistent with (upper bound)"


def test_pooled_bounds():
    # NARS-Net R 50..52 of 100, AMRSN NS 30 of 100: lower 50/200, upper (52+30)/200
    lo, hi = pooled_bounds((50, 52, 100), (30, 100))
    assert (lo, hi) == (Fraction(25), Fraction(41))
