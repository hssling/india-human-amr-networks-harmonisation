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
