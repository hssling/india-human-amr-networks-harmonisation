from fractions import Fraction

import pandas as pd
import pytest

from hnet.analysis import amrsn_cells, in_glass, match_cells, narsnet_cells, wilson


def v(network, organism, antibiotic, spec, year, location="all", restated=False, n_s=None, n=None, n_r=None,
      pct=None, dec=0, table="1", page=1, report_year=None):
    return {"network": network, "organism": organism, "antibiotic": antibiotic, "matched_specimen": spec,
            "data_year": year, "report_year": report_year or year, "location": location, "restated": restated,
            "status": "value", "n_s": n_s, "n_tested": n, "n_r": n_r, "pct_r_printed": pct, "pct_decimals": dec,
            "source_id": f"{network}{year}", "pdf_page": page, "table_no": table, "flag": "", "key_flag": ""}


def test_wilson_interval():
    lo, hi = wilson(5, 10)
    assert round(lo, 4) == 0.2366 and round(hi, 4) == 0.7634


def test_amrsn_locations_pooled_exactly_when_no_total():
    df = pd.DataFrame([v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "OPD", n_s=70, n=235),
                       v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "Ward", n_s=147, n=713),
                       v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "ICU", n_s=63, n=329)])
    c = amrsn_cells(df).iloc[0]
    assert (c["n_s"], c["n_tested"]) == (280, 1277)
    assert c["ns_lo"] == c["ns_hi"] == Fraction(100 * (1277 - 280), 1277)
    assert c["basis"] == "pooled OPD+Ward+ICU"


def test_amrsn_first_published_preferred_over_restated():
    df = pd.DataFrame([v("amrsn", "Escherichia coli", "amikacin", "urine", 2022, n_s=10, n=20, report_year=2024,
                         restated=True),
                       v("amrsn", "Escherichia coli", "amikacin", "urine", 2022, n_s=12, n=20)])
    c = amrsn_cells(df).iloc[0]
    assert c["n_s"] == 12 and not c["restated"]


def test_narsnet_exact_count_or_rounding_interval_and_pooled_non_urine():
    df = pd.DataFrame([v("narsnet", "Staphylococcus aureus", "cefoxitin", "blood", 2020, n=3650, n_r=2319, pct=64),
                       v("narsnet", "Escherichia coli", "cefotaxime", "blood", 2023, n=1986, pct=82),
                       v("narsnet", "Escherichia coli", "cefotaxime", "pus", 2023, n=7728, pct=81),
                       v("narsnet", "Escherichia coli", "cefotaxime", "osbf", 2023, n=1495, pct=82)])
    c = narsnet_cells(df).set_index(["organism", "matched_specimen"])
    s = c.loc[("Staphylococcus aureus", "blood")]
    assert s["r_lo"] == s["r_hi"] == Fraction(231900, 3650)
    e = c.loc[("Escherichia coli", "blood")]
    assert e["r_lo"] < Fraction(82) < e["r_hi"]
    nu = c.loc[("Escherichia coli", "non-urine non-faecal")]
    assert nu["basis"] == "pooled blood+pus+osbf" and nu["n_tested"] == 1986 + 7728 + 1495


def test_match_cells_pairs_and_classes():
    n = pd.DataFrame([v("narsnet", "Klebsiella species", "meropenem", "urine", 2022, n=1000, pct=50),
                      v("narsnet", "Escherichia coli", "amikacin", "urine", 2022, n=1000, pct=30)])
    a = pd.DataFrame([v("amrsn", "Klebsiella pneumoniae", "meropenem", "urine", 2022, n_s=600, n=1000),
                      v("amrsn", "Escherichia coli", "amikacin", "urine", 2022, n_s=900, n=1000)])
    m = match_cells(narsnet_cells(n), amrsn_cells(a)).set_index("organism_narsnet")
    k = m.loc["Klebsiella species"]
    assert k["pair_type"] == "constructed" and k["class"] == "R_exceeds_NS"
    e = m.loc["Escherichia coli"]
    assert e["pair_type"] == "direct" and e["class"] == "R_exceeds_NS"
    assert e["diff_pp"] == pytest.approx(10 - 30)


def test_s6_uses_printed_percent_instead_of_counts():
    df = pd.DataFrame([v("narsnet", "Escherichia coli", "cefotaxime", "blood", 2021, n=1380, n_r=797, pct=77)])
    primary = narsnet_cells(df).iloc[0]
    s6 = narsnet_cells(df, use_counts=False).iloc[0]
    assert primary["r_lo"] == primary["r_hi"] == Fraction(79700, 1380)
    assert s6["r_lo"] < 77 < s6["r_hi"]


def test_g5_restatements_detects_changed_counts():
    from hnet.analysis import restatements
    df = pd.DataFrame([
        v("amrsn", "Escherichia coli", "amikacin", "urine", 2022, location="Total", n_s=900, n=1000),
        v("amrsn", "Escherichia coli", "amikacin", "urine", 2022, location="Total", n_s=905, n=1010,
          report_year=2024, restated=True),
        v("amrsn", "Escherichia coli", "meropenem", "urine", 2022, location="Total", n_s=50, n=100),
        v("amrsn", "Escherichia coli", "meropenem", "urine", 2022, location="Total", n_s=50, n=100,
          report_year=2024, restated=True),
    ])
    out = restatements(df).set_index("antibiotic")
    assert bool(out.loc["amikacin", "changed"]) and not bool(out.loc["meropenem", "changed"])
    assert out.loc["amikacin", "later_report"] == 2024


# ---- audit fixes (I1, C1/I6, minor) -------------------------------------------------------------------------------
def test_corrupt_count_column_uses_printed_percent():
    rows = []
    for i, abx in enumerate(["amikacin", "cefotaxime", "meropenem"]):
        r = v("narsnet", "Escherichia coli", abx, "blood", 2021, n=1000, n_r=100 + i, pct=77, table="6")
        r.update(flag="printed 77 != computed 10.0", column_label="Blood")
        rows.append(r)
    c = narsnet_cells(pd.DataFrame(rows)).set_index("antibiotic")
    assert c.loc["cefotaxime", "r_lo"] < 77 < c.loc["cefotaxime", "r_hi"]
    assert "corrupt count column" in c.loc["cefotaxime", "flag"]


def test_isolated_count_inconsistency_keeps_counts():
    a = v("narsnet", "Escherichia coli", "amikacin", "blood", 2020, n=1000, n_r=100, pct=10, table="5")
    b = v("narsnet", "Escherichia coli", "doxycycline", "blood", 2020, n=1000, n_r=24, pct=12, table="5")
    a.update(column_label="Blood")
    b.update(column_label="Blood", flag="printed 12 != computed 2.4")
    c = narsnet_cells(pd.DataFrame([a, b])).set_index("antibiotic")
    assert c.loc["doxycycline", "r_lo"] == c.loc["doxycycline", "r_hi"] == Fraction(2400, 1000)


def test_g5_skips_keys_with_two_different_first_values_and_respects_scope():
    from hnet.analysis import restatements
    df = pd.DataFrame([
        v("amrsn", "MRSA", "linezolid", "all", 2019, location="all", n_s=10, n=20, table="6.6"),
        v("amrsn", "MRSA", "linezolid", "all", 2019, location="all", n_s=12, n=20, table="6.9"),
        v("amrsn", "MRSA", "linezolid", "all", 2019, location="all", n_s=11, n=20, report_year=2024, restated=True),
        v("amrsn", "MRSA", "amikacin", "all", 2019, location="all", n_s=5, n=10),
        v("amrsn", "MRSA", "amikacin", "all", 2019, location="all", n_s=6, n=10, report_year=2021, restated=True),
    ])
    out = restatements(df, min_later_report=2023)
    assert out.empty


def test_s5_pools_opd_and_ward_only():
    df = pd.DataFrame([v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "OPD", n_s=70, n=235),
                       v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "Ward", n_s=147, n=713),
                       v("amrsn", "Escherichia coli", "ceftriaxone", "blood", 2023, "ICU", n_s=63, n=329)])
    c = amrsn_cells(df, locations=("OPD", "Ward")).iloc[0]
    assert (c["n_s"], c["n_tested"]) == (217, 948)


def test_match_cells_never_pairs_specimens_outside_the_specimen_map():
    # both specimens default to "unstated" when a table names none; they are not a planned pair (DEV-9)
    n = pd.DataFrame([v("narsnet", "Pseudomonas aeruginosa", "amikacin", "unstated", 2019, n=1000, pct=50),
                      v("narsnet", "Pseudomonas aeruginosa", "amikacin", "urine", 2019, n=1000, pct=50)])
    a = pd.DataFrame([v("amrsn", "Pseudomonas aeruginosa", "amikacin", "unstated", 2019, n_s=600, n=1000),
                      v("amrsn", "Pseudomonas aeruginosa", "amikacin", "urine", 2019, n_s=600, n=1000)])
    m = match_cells(narsnet_cells(n), amrsn_cells(a))
    assert list(m["matched_specimen"]) == ["urine"]


def test_glass_scope_uses_the_amrsn_species_and_antibiotic():
    combos = pd.DataFrame([{"organism": "Klebsiella pneumoniae", "antibiotic": "meropenem"},
                           {"organism": "Escherichia coli", "antibiotic": "nitrofurantoin"}])
    m = pd.DataFrame([{"organism_amrsn": "Klebsiella pneumoniae", "antibiotic": "meropenem"},   # in scope
                      {"organism_amrsn": "Klebsiella pneumoniae", "antibiotic": "nitrofurantoin"},  # E. coli only
                      {"organism_amrsn": "MRSA", "antibiotic": "linezolid"}])                 # not a GLASS pathogen
    assert list(in_glass(m, combos)) == [True, False, False]
