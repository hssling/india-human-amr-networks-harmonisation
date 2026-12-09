"""Pinned cells read by eye from page images (9 Dec 2026): NARS-Net 2024 Table 8 (pdf page 34) and AMRSN 2023
Table 2.11 (pdf page 64). The PDFs are not committed; the test is skipped where they are absent."""
from pathlib import Path

import pytest

from hnet import REPO_ROOT
from hnet.extract import extract_table

FEAS = REPO_ROOT.parents[1] / "data_local" / "harmonisation_screen_2026-12-05" / "feas_A"
NARSNET = REPO_ROOT / "data_raw" / "sources" / "narsnet2024.pdf"
AMRSN = REPO_ROOT / "data_raw" / "sources" / "amrsn2023.pdf"


def pdf(primary: Path, fallback: str) -> Path:
    for p in (primary, FEAS / fallback):
        if p.exists():
            return p
    pytest.skip("source PDF not available")


def cell(df, row, col):
    hit = df[(df["row_label"].str.lower() == row.lower()) & (df["column_label"] == col)]
    assert len(hit) == 1, (row, col, df[["row_label", "column_label"]].drop_duplicates().to_string())
    return " ".join(hit.iloc[0]["cell_raw"].split())


@pytest.fixture(scope="module")
def narsnet():
    return extract_table(pdf(NARSNET, "amr30.pdf"), 34, "8", "narsnet")


@pytest.fixture(scope="module")
def amrsn():
    return extract_table(pdf(AMRSN, "amrsn2023.pdf"), 64, "2.11", "amrsn")


def test_narsnet_pinned_cells(narsnet):
    assert cell(narsnet, "Ampicillin", "Blood") == "2278 (86) 85.0-87.8"
    assert cell(narsnet, "Ceftriaxone", "Blood") == "2420 (80) 78.6-81.8"
    assert cell(narsnet, "Colistin", "Urine") == "20173 (0.035) 0-0.5"
    assert cell(narsnet, "Doxycycline", "PA") == "2080 (41) 37.5-42.8"


def test_narsnet_x_is_not_tested(narsnet):
    hit = narsnet[(narsnet["row_label"] == "Fosfomycin") & (narsnet["column_label"] == "Blood")].iloc[0]
    assert hit["cell_raw"].strip() == "X"
    assert hit["status"] == "not_tested"


def test_narsnet_row_and_column_count(narsnet):
    assert narsnet["row_label"].nunique() == 17
    assert sorted(narsnet["column_label"].unique()) == ["Blood", "OSBF", "PA", "Urine"]
    assert (narsnet["status"] == "unparsed").sum() == 0


def test_amrsn_pinned_cells(amrsn):
    assert cell(amrsn, "Amikacin", "OPD") == "2541 / 3378 (75.2%)"
    assert cell(amrsn, "Piperacillin-tazobactam", "Ward") == "1016 / 2055 (49.4%)"
    assert cell(amrsn, "Trimethoprim-sulfamethoxazole", "ICU") == "154 / 381 (40.4)"


def test_amrsn_all_cells_parse(amrsn):
    assert amrsn["row_label"].nunique() == 14
    assert sorted(amrsn["column_label"].unique()) == ["ICU", "OPD", "Ward"]
    assert (amrsn["status"] == "value").all()
    # Source inconsistency seen on the page image: Colistin 1945/1970 is printed as 99.7% (computes to 98.7%).
    flagged = amrsn[amrsn["flag"] != ""]
    assert set(flagged["row_label"]) == {"Colistin"}
    assert "printed 99.7 != computed 98.7" in flagged[flagged["column_label"] == "OPD"].iloc[0]["flag"]


def test_amrsn_label_between_lines_and_total_column():
    df = extract_table(pdf(AMRSN, "amrsn2023.pdf"), 114, "4.1", "amrsn")
    assert sorted(df["column_label"].unique()) == ["ICU", "OPD", "Total", "Ward"]
    assert cell(df, "Piperacillin-tazobactam", "Total") == "936/7260 (12.9)"
    assert cell(df, "Piperacillin-tazobactam", "OPD") == "193/621 (31.1)"
    assert cell(df, "Cefepime", "ICU") == "198/2978 (6.6)"


def test_narsnet_2023_layout_and_hyphen_caption():
    p = REPO_ROOT / "data_raw" / "sources" / "narsnet2023.pdf"
    if not p.exists():
        pytest.skip("source PDF not available")
    df = extract_table(p, 38, "8", "narsnet")
    assert cell(df, "Ampicillin", "Blood") == "1901 87 85.9-88.9"
    assert cell(df, "Pip/Taz", "Urine") == "21645 30 29.4-30.6"
    assert df[df["row_label"] == "Ampicillin"].iloc[0]["status"] == "value"


def test_narsnet_2023_staph_spelled_out_specimens():
    p = REPO_ROOT / "data_raw" / "sources" / "narsnet2023.pdf"
    if not p.exists():
        pytest.skip("source PDF not available")
    df = extract_table(p, 30, "6", "narsnet")
    assert sorted(df["column_label"].unique()) == ["Blood", "OSBF", "PA"]
    assert cell(df, "Cefoxitin", "Blood") == "4538 55 53.7-56.6"
    assert cell(df, "Cefoxitin", "PA") == "10146 54 53.0-55.0"
    assert cell(df, "Cefoxitin", "OSBF") == "650 45 41.1-48.8"


def test_amrsn_trend_table_year_columns():
    df = extract_table(pdf(AMRSN, "amrsn2023.pdf"), 81, "3.6", "amrsn")
    assert sorted(df["column_label"].unique()) == [f"Year-{y}" for y in range(2017, 2024)]
    assert cell(df, "Piperacillin-tazobactam", "Year-2017") == "3424/6030 (56.8)"


def test_amrsn_staphylococci_group_columns():
    df = extract_table(pdf(AMRSN, "amrsn2023.pdf"), 172, "7.5", "amrsn")
    assert sorted(df["column_label"].unique()) == ["CoNS", "MRSA", "MSSA", "S. aureus"]
    assert cell(df, "Cefoxitin", "S. aureus") == "599 / 1146 (52.3)"
    assert cell(df, "Cefoxitin", "MRSA") == "0 / 557 (-)"


def test_narsnet_2020_pooled_and_specimen_groups():
    p = REPO_ROOT / "data_raw" / "sources" / "narsnet2020.pdf"
    if not p.exists():
        pytest.skip("source PDF not available")
    df = extract_table(p, 25, "5", "narsnet")
    assert sorted(df["column_label"].unique()) == ["Blood", "Blood+PA+OSBF", "PA+OSBF"]
    assert cell(df, "Cefoxitin", "Blood") == "3,650 2,319 64"
    assert cell(df, "Cefoxitin", "Blood+PA+OSBF") == "8,203 4,664 57"
    assert cell(df, "Doxycycline", "PA+OSBF") == "2,867 402 14"
    assert df["row_label"].nunique() == 8


def test_amrsn_percent_printed_before_counts_is_reordered():
    from hnet.extract import amrsn_order
    assert amrsn_order("(55) 367/698") == "367/698 (55)"
    assert amrsn_order("367/698 (55)") == "367/698 (55)"


def test_narsnet_2021_rotated_subheaders_use_label_spans():
    p = REPO_ROOT / "data_raw" / "sources" / "narsnet2021.pdf"
    if not p.exists():
        pytest.skip("source PDF not available")
    df = extract_table(p, 29, "6", "narsnet")
    assert cell(df, "Cefotaxime", "Blood") == "1380 797 77"
    assert cell(df, "Cefotaxime", "PA") == "5302 4045 76"
    assert cell(df, "Amikacin", "Urine") == "12006 2323 19"


def test_narsnet_2018_number_percent_groups():
    p = REPO_ROOT / "data_raw" / "sources" / "narsnet2018.pdf"
    if not p.exists():
        pytest.skip("source PDF not available")
    df = extract_table(p, 7, "4", "narsnet")
    assert cell(df, "Cefoxitin", "Blood") == "3962 69%"
    assert df[(df["row_label"] == "Cefoxitin") & (df["column_label"] == "Blood")].iloc[0]["status"] == "value"
