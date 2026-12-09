import pandas as pd

from hnet.second_read import compare_reads

KEY = {"source_id": "narsnet2024", "pdf_page": 27, "table_no": "8"}


def frame(rows):
    return pd.DataFrame([{**KEY, "row_label": r, "column_label": c, "cell_raw": v} for r, c, v in rows])


def test_identical_reads_all_match():
    a = frame([("Ampicillin", "Blood", "2278 (86) 85.0-87.8"), ("Ciprofloxacin", "Urine", "X")])
    out = compare_reads(a, a.copy())
    assert set(out["kind"]) == {"match"}
    assert out["parsed_equal"].all()


def test_value_differs():
    a = frame([("Ampicillin", "Blood", "2278 (86)")])
    b = frame([("Ampicillin", "Blood", "2278 (85)")])
    out = compare_reads(a, b)
    assert list(out["kind"]) == ["value_differs"]
    assert not out["parsed_equal"].iloc[0]


def test_row_only_in_second_read():
    a = frame([("Ampicillin", "Blood", "2278 (86)")])
    b = frame([("Ampicillin", "Blood", "2278 (86)"), ("Colistin", "Blood", "3129 (74)")])
    out = compare_reads(a, b)
    assert sorted(out["kind"]) == ["match", "missing_in_a"]


def test_label_whitespace_and_case_ignored():
    a = frame([("Pip-Taz", "Blood", "2278 (86)")])
    b = frame([("pip-taz ", "blood", "2278  (86)")])
    out = compare_reads(a, b)
    assert list(out["kind"]) == ["match"]
