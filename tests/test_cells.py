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


# ---- final review fixes (I4, I5, M3) ------------------------------------------------------------------------------
def test_amrsn_stray_digit_is_not_glued_into_numerator():
    assert parse_amrsn("4539 9/99492 ( 4.6)")["status"] == "unparsed"


def test_amrsn_numerator_above_denominator_is_implausible():
    r = parse_amrsn("1595688 / 942 (73)")
    assert r["status"] == "implausible"


def test_amrsn_integer_percent_within_rounding_is_not_flagged():
    assert parse_amrsn("10/88 (11)")["flag"] == ""
    assert "printed" in parse_amrsn("10/88 (13)")["flag"]


def test_amrsn_bare_dot_percent_does_not_raise():
    assert parse_amrsn("3/8 (.)")["status"] in ("value", "unparsed")


def test_label_with_value_tokens_is_detected():
    from hnet.cells import label_has_values
    assert label_has_values("1511 / Vancomycin (9")
    assert not label_has_values("Piperacillin-tazobactam")


# ---- Phase 2 Task 1: NARS-Net 2018-2021 layout (DEV-2) -----------------------------------------------------------
def test_narsnet_tested_resistant_percent_layout():
    r = parse_narsnet("3,650 2,319 64")
    assert r["status"] == "value"
    assert (r["n_tested"], r["n_r"], r["pct_r_printed"], r["pct_decimals"]) == (3650, 2319, 64, 0)
    assert r["flag"] == ""


def test_narsnet_resistant_count_inconsistent_with_percent_is_flagged():
    r = parse_narsnet("2,638 24 12")   # NARS-Net 2020 Table 5, doxycycline/blood, as printed
    assert r["status"] == "value"
    assert "printed 12" in r["flag"]


def test_narsnet_older_layouts_have_no_resistant_count():
    assert parse_narsnet("2278 (86) 85.0-87.8")["n_r"] is None


def test_narsnet_2018_number_and_percent_sign_layout():
    r = parse_narsnet("3962 69%")
    assert r["status"] == "value"
    assert (r["n_tested"], r["pct_r_printed"], r["pct_decimals"], r["n_r"]) == (3962, 69, 0, None)
    assert parse_narsnet("10,607 63%")["n_tested"] == 10607


def test_narsnet_misprinted_ci_is_not_read_as_a_resistant_count():
    # NARS-Net 2025 Table 9 (blood) prints 'tested %R' and, in place of the CI, a long decimal: no report prints a
    # percentage to more than two decimals, so this is the 'N %R CI' layout with a misprinted CI, not 'N resistant %R'
    p = parse_narsnet("4399 69 2.068652")
    assert p["status"] == "value" and p["n_tested"] == 4399 and p["pct_r_printed"] == 69.0
    assert p["n_r"] is None and p["ci_lo"] is None
    assert p["flag"] == "CI misprinted (2.068652)"
    assert parse_narsnet("3,650 2,319 64")["n_r"] == 2319          # the 2018-2021 layout is unchanged
