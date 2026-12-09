from hnet.cells import parse_amrsn, parse_narsnet


def test_amrsn_fraction_with_percent():
    r = parse_amrsn("3424/6030 (56.8)")
    assert r["status"] == "value"
    assert (r["n_s"], r["n_tested"], r["pct_s_printed"]) == (3424, 6030, 56.8)
    assert r["flag"] == ""


def test_amrsn_count_split_over_two_lines():
    r = parse_amrsn("11138 /\n14477 (76.9)")
    assert (r["n_s"], r["n_tested"], r["pct_s_printed"]) == (11138, 14477, 76.9)
    assert r["flag"] == ""


def test_amrsn_asterisk_small_denominator():
    r = parse_amrsn("*0/8 (-)")
    assert r["status"] == "value"
    assert r["n_tested"] == 8
    assert "asterisk" in r["flag"]


def test_amrsn_printed_percent_disagrees_with_fraction():
    r = parse_amrsn("100/200 (60.0)")
    assert "printed 60.0 != computed 50.0" in r["flag"]


def test_narsnet_value_with_ci():
    r = parse_narsnet("2278 (86) 85.0-87.8")
    assert r["status"] == "value"
    assert (r["n_tested"], r["pct_r_printed"], r["pct_decimals"]) == (2278, 86, 0)
    assert (r["ci_lo"], r["ci_hi"]) == (85.0, 87.8)


def test_narsnet_small_percent_keeps_decimals():
    r = parse_narsnet("2351 (0.09) 0-0.3")
    assert r["pct_r_printed"] == 0.09
    assert r["pct_decimals"] == 2


def test_narsnet_not_tested_and_unparsed():
    assert parse_narsnet("X")["status"] == "not_tested"
    assert parse_narsnet("")["status"] == "not_tested"
    assert parse_narsnet("abc")["status"] == "unparsed"


def test_amrsn_percent_sign_inside_brackets():
    r = parse_amrsn("2541 / 3378\n(75.2%)")
    assert (r["n_s"], r["n_tested"], r["pct_s_printed"]) == (2541, 3378, 75.2)
    assert r["flag"] == ""
    assert parse_amrsn("156 / 1413 (11%)")["pct_s_printed"] == 11.0


def test_narsnet_2023_style_without_brackets():
    r = parse_narsnet("1901 87 85.9-88.9")
    assert r["status"] == "value"
    assert (r["n_tested"], r["pct_r_printed"], r["pct_decimals"]) == (1901, 87, 0)
    assert (r["ci_lo"], r["ci_hi"]) == (85.9, 88.9)
    r = parse_narsnet("2441 0.17 0-0.5")
    assert (r["pct_r_printed"], r["pct_decimals"]) == (0.17, 2)


def test_narsnet_bare_number_alone_is_unparsed():
    assert parse_narsnet("1901")["status"] == "unparsed"
