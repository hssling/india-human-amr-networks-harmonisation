from fractions import Fraction

import pandas as pd
import pytest

from hnet.analysis import amrsn_cells, match_cells, narsnet_cells, wilson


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
