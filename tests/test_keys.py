import pandas as pd

from hnet.keys import add_keys


def rows(*cells):
    return pd.DataFrame([{"source_id": "x", "pdf_page": 1, "table_no": "1", "row_label": r, "column_label": c,
                          "cell_raw": "", "status": "value", "flag": ""} for r, c in cells])


def test_amrsn_trend_column_gives_data_year_and_restated():
    inv = {"network": "amrsn", "report_year": 2024, "organism_raw": "E. coli",
           "specimen_raw": "all samples (except faeces and urine)", "layout": "trend"}
    out = add_keys(rows(("Pip/Taz", "Year-2017"), ("Piperacillin-tazobactam", "Year-2024")), inv)
    assert list(out["data_year"]) == [2017, 2024]
    assert list(out["restated"]) == [True, False]
    assert set(out["antibiotic"]) == {"piperacillin-tazobactam"}
    assert set(out["matched_specimen"]) == {"non-urine non-faecal"}
    assert set(out["organism"]) == {"Escherichia coli"}


def test_amrsn_location_columns_and_group_columns():
    inv = {"network": "amrsn", "report_year": 2023, "organism_raw": "E. coli", "specimen_raw": "urine",
           "layout": "location"}
    out = add_keys(rows(("Amikacin", "OPD"), ("Amikacin", "ICU")), inv)
    assert list(out["location"]) == ["OPD", "ICU"]
    assert set(out["matched_specimen"]) == {"urine"}
    inv = {"network": "amrsn", "report_year": 2023, "organism_raw": "staphylococci", "specimen_raw": "blood",
           "layout": "single"}
    out = add_keys(rows(("Cefoxitin", "MRSA"), ("Cefoxitin", "S. aureus")), inv)
    assert list(out["organism"]) == ["MRSA", "Staphylococcus aureus"]
    assert set(out["matched_specimen"]) == {"blood"}


def test_narsnet_specimen_columns():
    inv = {"network": "narsnet", "report_year": 2020, "organism_raw": "Staphylococcus aureus", "specimen_raw": "",
           "layout": "specimen"}
    out = add_keys(rows(("Cefoxitin", "Blood"), ("Cefoxitin", "Blood+PA+OSBF"), ("Cefoxitin", "PA+OSBF"),
                        ("Cefoxitin", "Urine")), inv)
    assert list(out["matched_specimen"]) == ["blood", "non-urine non-faecal", "pus+osbf", "urine"]
    assert set(out["location"]) == {"all"}
    assert not out["restated"].any()


def test_unmapped_names_are_marked_not_dropped():
    inv = {"network": "amrsn", "report_year": 2023, "organism_raw": "E. coli", "specimen_raw": "urine",
           "layout": "single"}
    out = add_keys(rows(("RC12", "OPD"),), inv)
    assert len(out) == 1
    assert out.iloc[0]["antibiotic"] == ""
    assert "unmapped antibiotic" in out.iloc[0]["key_flag"]


def test_amrsn_sample_wise_columns_give_the_specimen():
    inv = {"network": "amrsn", "report_year": 2019, "organism_raw": "A. baumannii", "specimen_raw": "",
           "layout": "specimen"}
    out = add_keys(rows(("Amikacin", "Blood"), ("Amikacin", "Urine"), ("Amikacin", "LRT")), inv)
    assert list(out["matched_specimen"]) == ["blood", "urine", "lrt"]
    assert set(out["location"]) == {"all"}


# ---- audit fixes (C1, I2, I3) -------------------------------------------------------------------------------------
def test_mrsa_trend_table_is_keyed_mrsa_not_s_aureus():
    inv = {"network": "amrsn", "report_year": 2023, "organism_raw": "MRSA", "specimen_raw": "all samples",
           "layout": "trend"}
    out = add_keys(rows(("Linezolid", "Year-2019"),), inv)
    assert out.iloc[0]["organism"] == "MRSA"


def test_all_samples_except_faeces_includes_urine_so_is_not_non_urine():
    inv = {"network": "amrsn", "report_year": 2024, "organism_raw": "A. baumannii",
           "specimen_raw": "all samples (except faeces)", "layout": "trend"}
    out = add_keys(rows(("Amikacin", "Year-2021"),), inv)
    assert out.iloc[0]["matched_specimen"] == "all except faeces"


def test_misspelt_names_now_map():
    inv = {"network": "amrsn", "report_year": 2022, "organism_raw": "Klebsellia pneumoniae", "specimen_raw": "urine",
           "layout": "location"}
    out = add_keys(rows(("Piperacillin/ Tazobactam", "OPD"), ("Trimethoprim/ Sulfamethoxazole", "OPD")), inv)
    assert set(out["organism"]) == {"Klebsiella pneumoniae"}
    assert list(out["antibiotic"]) == ["piperacillin-tazobactam", "trimethoprim-sulfamethoxazole"]
