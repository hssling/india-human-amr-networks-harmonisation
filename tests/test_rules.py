import pytest

from hnet.rules import classify, count_interval, pct_interval, pooled_interval, reproduces


def test_count_interval_integer_percent():
    # 85.5% to 86.5% of 2278 = 1947.69 to 1970.47 -> integer counts 1948..1970
    assert count_interval(2278, 86, 0) == (1948, 1970)


def test_count_interval_two_decimals():
    # 0.085% to 0.095% of 2351 = 1.998 to 2.233 -> 2..2
    assert count_interval(2351, 0.09, 2) == (2, 2)


def test_count_interval_boundary_is_inclusive():
    # 49.5% to 50.5% of 200 = 99 to 101 exactly: both ends allowed
    assert count_interval(200, 50, 0) == (99, 101)


def test_pct_interval():
    assert pct_interval(99, 101, 200) == (49.5, 50.5)


def test_pooled_interval_exact_case():
    assert pooled_interval([(100, 50, 0), (100, 30, 0)]) == (40.0, 40.0)


def test_pooled_interval_widens():
    assert pooled_interval([(1000, 25, 0), (1000, 10, 0)]) == (17.0, 18.0)


def test_reproduces():
    assert reproduces(80.1, 1, (80.0, 80.4)) is True
    assert reproduces(80.1, 1, (81.0, 82.0)) is False
    # SDG half-unit range 80.05..80.15 touches an interval ending at 80.05
    assert reproduces(80.1, 1, (79.0, 80.05)) is True


def test_classify():
    assert classify((40, 42), (38, 45)) == "consistent"
    assert classify((50, 52), (38, 45)) == "R_exceeds_NS"
    assert classify((30, 32), (38, 45)) == "NS_exceeds_R"
    assert classify((40, 42), None) == "not_comparable"
    assert classify(None, (38, 45)) == "not_comparable"


def test_count_interval_rejects_zero_tested():
    with pytest.raises(ValueError):
        count_interval(0, 50, 0)
