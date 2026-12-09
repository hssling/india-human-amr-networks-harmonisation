import pandas as pd

from hnet.gate import evaluate_gate

COLS = ["organism", "matched_specimen", "year", "narsnet", "amrsn", "both", "blood_only_narsnet",
        "blood_only_amrsn", "amrsn_icu_bsi"]


def avail(rows):
    df = pd.DataFrame(rows, columns=COLS)
    return df.assign(counts_narsnet=True, counts_amrsn=True, counts_icu=True)


def test_g2_needs_three_report_years():
    two = avail([("Escherichia coli", "urine", 2019, True, True, True, False, False, False),
                 ("Escherichia coli", "urine", 2020, True, True, True, False, False, False),
                 ("Escherichia coli", "urine", 2021, True, False, False, False, False, False)])
    g = evaluate_gate(two)
    assert g["g2_report_years"] == [2019, 2020]
    assert g["g2_proceeds"] is False
    three = two.copy()
    three.loc[2, ["amrsn", "both"]] = True
    assert evaluate_gate(three)["g2_proceeds"] is True


def test_g3_years_and_not_reconstructable():
    a = avail([("Escherichia coli", "blood", 2018, True, False, False, True, False, False),
               ("Escherichia coli", "blood", 2019, False, True, False, False, False, True),
               ("Staphylococcus aureus", "blood", 2020, True, True, True, True, True, False)])
    g = evaluate_gate(a)
    assert g["g3_years"]["ecoli_3gc_blood"] == [2018, 2019]
    assert g["g3_icu_only"]["ecoli_3gc_blood"] == [2019]
    assert g["g3_years"]["mrsa_blood"] == [2020]
    assert g["g3_not_reconstructable"]["ecoli_3gc_blood"] == [2017, 2020, 2021, 2022, 2023]
    assert 2017 in g["g3_not_reconstructable"]["mrsa_blood"]


def inv(rows):
    return pd.DataFrame(rows, columns=["source_id", "network", "report_year", "kind", "table_no", "organism_raw",
                                       "specimens", "years", "icu_bsi", "has_counts"])


def test_availability_matches_blood_and_constructs_non_urine():
    from hnet.gate import availability
    a = availability(inv([
        ("narsnet2023", "narsnet", 2023, "table", "8", "Escherichia coli", "blood|PA|OSBF|urine", "", False, True),
        ("amrsn2023", "amrsn", 2023, "table", "2.7", "E. coli", "blood", "", False, True),
        ("amrsn2023", "amrsn", 2023, "table", "3.6", "E. coli", "all specimens except urine and faeces",
         "2017|2023", False, True),
    ]))
    blood = a[(a["organism"] == "Escherichia coli") & (a["matched_specimen"] == "blood") & (a["year"] == 2023)].iloc[0]
    assert blood["both"] and blood["blood_only_narsnet"] and blood["blood_only_amrsn"]
    nonu = a[(a["matched_specimen"] == "non-urine non-faecal") & (a["year"] == 2023)].iloc[0]
    assert nonu["both"] and nonu["pair_type"] == "constructed"
    y2017 = a[(a["matched_specimen"] == "non-urine non-faecal") & (a["year"] == 2017)].iloc[0]
    assert y2017["amrsn"] and not y2017["narsnet"]


def test_availability_icu_bsi_and_unmapped_organisms_reported():
    from hnet.gate import availability
    a = availability(inv([
        ("amrsn2024", "amrsn", 2024, "table", "9.27", "E. coli", "blood", "", True, True),
        ("amrsn2024", "amrsn", 2024, "table", "1.1", "organisms causing BSIs", "blood", "", False, False),
    ]))
    row = a[a["organism"] == "Escherichia coli"].iloc[0]
    assert row["amrsn_icu_bsi"] and not row["blood_only_amrsn"]
    assert a.attrs["unmapped"] == ["organisms causing BSIs"]


def test_clean_organisms_keeps_spp_period_and_splits():
    from hnet.gate import clean_organisms
    assert clean_organisms("E. coli and Klebsiella spp. obtained") == ["Escherichia coli", "Klebsiella species"]
    assert clean_organisms("Acinetobacter baumanii") == ["Acinetobacter baumannii"]


# ---- final review fixes (C1) --------------------------------------------------------------------------------------
def test_pooled_multi_specimen_figure_is_not_blood_only():
    from hnet.gate import availability
    a = availability(inv([
        ("narsnet2018", "narsnet", 2018, "figure", "F4a", "Staph. aureus", "blood|PA|OSBF", "", False, False),
    ]))
    assert a[a["matched_specimen"] == "blood"].empty


def test_g3_needs_denominators():
    from hnet.gate import availability, evaluate_gate
    a = availability(inv([
        ("narsnet2017", "narsnet", 2017, "figure", "F9", "Escherichia coli", "blood", "", False, False),
        ("narsnet2020", "narsnet", 2020, "table", "8", "E. coli", "blood|PA|OSBF|urine", "", False, True),
    ]))
    g = evaluate_gate(a)
    assert g["g3_years"]["ecoli_3gc_blood"] == [2020]
    assert 2017 in g["g3_not_reconstructable"]["ecoli_3gc_blood"]


def test_staphylococci_alias_counts_for_s_aureus_availability():
    from hnet.gate import clean_organisms
    assert clean_organisms("staphylococci") == ["Staphylococcus aureus"]
