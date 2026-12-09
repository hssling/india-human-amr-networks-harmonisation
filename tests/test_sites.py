import pandas as pd

from hnet.sites import propose_matches


def test_same_hospital_different_spelling_is_proposed_and_others_not():
    a = pd.DataFrame({"site_name": ["Lady Hardinge Medical College", "SMS Medical College"],
                      "city": ["New Delhi", "Jaipur"]})
    b = pd.DataFrame({"site_name": ["Lady Hardinge Medical College & Associated Hospitals", "AIIMS"],
                      "city": ["New Delhi", "Jodhpur"]})
    m = propose_matches(a, b)
    assert list(m["site_a"]) == ["Lady Hardinge Medical College"]
    assert m.iloc[0]["score"] >= 90


def test_city_must_agree():
    a = pd.DataFrame({"site_name": ["All India Institute of Medical Sciences"], "city": ["New Delhi"]})
    b = pd.DataFrame({"site_name": ["All India Institute of Medical Sciences"], "city": ["Jodhpur"]})
    assert propose_matches(a, b).empty


def test_named_sites_counts_same_name_in_different_cities_and_skips_sops():
    from hnet.sites import named_sites
    s = pd.DataFrame({"source_id": ["amrsn2019"] * 4 + ["amrsn_sop_2019"],
                      "report_year": ["2019"] * 5,
                      "site_name": ["AIIMS", "AIIMS", "AIIMS", "PGIMER", "Other"],
                      "city": ["New Delhi", "Jodhpur", "new delhi ", "Chandigarh", "Pune"]})
    assert named_sites(s) == {2019: 3}
