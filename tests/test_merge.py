import pandas as pd

from hnet.merge import resolve


def comp(rows):
    return pd.DataFrame(rows, columns=["source_id", "pdf_page", "table_no", "antibiotic", "column", "script",
                                       "image_read", "kind"])


def test_match_keeps_script_value():
    r = resolve(comp([("a", "1", "1", "amikacin", "opd", "10/20 (50)", "10/20 (50)", "match")]))
    assert r.iloc[0]["final_raw"] == "10/20 (50)" and r.iloc[0]["resolution"] == "agreed"


def test_wrapped_digits_take_image_read():
    r = resolve(comp([("a", "1", "1", "amikacin", "year-2020", "6451/793 5 (81.3)", "6451/7935 (81.3)",
                       "value_differs")]))
    assert r.iloc[0]["final_raw"] == "6451/7935 (81.3)" and r.iloc[0]["resolution"] == "image: wrapped digits"


def test_misread_table_takes_image_read_for_whole_table():
    rows = [("a", "9", "3.17", f"d{i}", "y", f"{i}/10 (10)", f"{i + 1}/10 (10)", "value_differs") for i in range(4)]
    rows.append(("a", "9", "3.17", "d9", "y", "1/10 (10)", "1/10 (10)", "match"))
    r = resolve(comp(rows))
    assert (r["resolution"].str.startswith("image: table misread")).sum() == 4
    assert (r["resolution"] == "agreed").sum() == 1  # both reads agree: value identical either way


def test_isolated_disagreement_is_unresolved_and_missing_in_script_takes_image():
    rows = [("a", "1", "1", f"d{i}", "y", "5/10 (50)", "5/10 (50)", "match") for i in range(9)]
    rows += [("a", "1", "1", "x", "y", "5/10 (50)", "6/10 (60)", "value_differs"),
             ("a", "1", "1", "z", "y", None, "7/10 (70)", "missing_in_script")]
    r = resolve(comp(rows)).set_index("antibiotic")
    assert r.loc["x", "resolution"] == "unresolved"
    assert r.loc["z", "final_raw"] == "7/10 (70)" and r.loc["z", "resolution"] == "image: missed by script"


def test_script_only_row_with_values_in_label_is_discarded():
    r = resolve(comp([("a", "1", "1", "amikacin 616/850 (72.5)", "blood", "2729/3493", None, "missing_in_image_read")]))
    assert r.iloc[0]["resolution"] == "discarded: script row label held values"


def test_script_only_cell_under_a_label_fragment_is_discarded():
    r = resolve(comp([("a", "1", "2.6", "ciprofloxaci", "year-2017", "1028/5368", None, "missing_in_image_read")]))
    assert r.iloc[0]["resolution"] == "discarded: script label fragment"
