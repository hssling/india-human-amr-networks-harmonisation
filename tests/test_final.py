import pandas as pd

from hnet.final import build_final, column_keys, table_templates


def vals():
    base = {"source_id": "amrsn2023", "pdf_page": "60", "table_no": "2.7", "status": "value", "flag": "",
            "network": "amrsn", "report_year": "2023", "data_year": "2023", "organism": "Escherichia coli",
            "matched_specimen": "blood", "location": "OPD", "restated": "False", "key_flag": ""}
    return pd.DataFrame([
        base | {"row_label": "Amikacin", "column_label": "OPD", "cell_raw": "10/20 (50)", "antibiotic": "amikacin",
                "n_s": "10", "n_tested": "20"},
        base | {"row_label": "Ceftriaxone", "column_label": "OPD", "cell_raw": "1/20 (5)", "antibiotic": "ceftriaxone",
                "n_s": "1", "n_tested": "20"},
        base | {"row_label": "ciprofloxaci", "column_label": "OPD", "cell_raw": "3/9", "antibiotic": "",
                "n_s": "3", "n_tested": "9"},
    ])


def resolved():
    k = {"source_id": "amrsn2023", "pdf_page": "60", "table_no": "2.7", "column": "opd"}
    return pd.DataFrame([
        k | {"antibiotic": "amikacin", "final_raw": "10/20 (50)", "resolution": "agreed"},
        k | {"antibiotic": "ceftriaxone", "final_raw": "2/20 (10)", "resolution": "image: table misread by script"},
        k | {"antibiotic": "ciprofloxaci", "final_raw": None, "resolution": "discarded: script label fragment"},
        k | {"antibiotic": "meropenem", "final_raw": "15/20 (75)", "resolution": "image: missed by script"},
    ])


def test_build_final_applies_every_resolution():
    f = build_final(vals(), resolved()).set_index("antibiotic")
    assert f.loc["amikacin", "cell_raw"] == "10/20 (50)" and f.loc["amikacin", "read_resolution"] == "agreed"
    assert f.loc["ceftriaxone", "cell_raw"] == "2/20 (10)" and int(f.loc["ceftriaxone", "n_s"]) == 2
    assert "ciprofloxaci" not in f.index and "" not in f.index
    m = f.loc["meropenem"]
    assert m["cell_raw"] == "15/20 (75)" and int(m["n_tested"]) == 20
    assert m["organism"] == "Escherichia coli" and m["matched_specimen"] == "blood" and m["location"] == "OPD"
    assert m["read_resolution"] == "image: missed by script"


def test_image_only_cell_in_sample_wise_table_takes_specimen_from_its_column():
    base = {"source_id": "amrsn2019", "pdf_page": "68", "table_no": "4.6", "status": "value", "flag": "",
            "network": "amrsn", "report_year": "2019", "data_year": "2019", "organism": "Acinetobacter baumannii",
            "matched_specimen": "blood", "location": "all", "restated": "False", "key_flag": ""}
    vals = pd.DataFrame([base | {"row_label": "Amikacin", "column_label": "Blood", "cell_raw": "616/850 (72.5)",
                                 "antibiotic": "amikacin", "n_s": "616", "n_tested": "850"}])
    res = pd.DataFrame([{"source_id": "amrsn2019", "pdf_page": "68", "table_no": "4.6", "column": "lrt",
                         "antibiotic": "amikacin", "final_raw": "2729/3493 (78.1)", "resolution": "image: table misread by script"}])
    f = build_final(vals, res)
    lrt = f[f["column_label"].str.lower() == "lrt"].iloc[0]
    assert lrt["matched_specimen"] == "lrt"


def test_image_only_table_is_keyed_from_its_inventory_caption():
    # AMRSN 2018 tables are images: the script read nothing, so the template comes from the table inventory
    inv = pd.DataFrame([{"source_id": "amrsn2018", "network": "amrsn", "report_year": "2018", "pdf_page": "43",
                         "kind": "table", "table_no": "4.2", "caption": "Table 4.2: Sample-wise susceptible percentage of A.baumanii",
                         "organism_raw": "A.baumanii", "specimen_raw": "", "layout": "single", "has_counts": "False"}])
    res = pd.DataFrame([{"source_id": "amrsn2018", "pdf_page": "43", "table_no": "4.2", "column": "blood",
                         "antibiotic": "amikacin", "final_raw": "166/589 (28.2)", "resolution": "image: missed by script"}])
    t = table_templates(vals(), res, inv)
    assert len(t) == 1 and t.iloc[0]["status"] == "template"
    out = build_final(pd.concat([vals(), t], ignore_index=True), res)
    out = out[out["status"] != "template"]
    r = out[out["source_id"] == "amrsn2018"].iloc[0]
    assert r["organism"] == "Acinetobacter baumannii" and r["matched_specimen"] == "blood"
    assert int(r["n_s"]) == 166 and int(r["n_tested"]) == 589 and str(r["data_year"]) == "2018"


def test_two_level_column_labels_carry_organism_and_location_or_specimen():
    assert column_keys("S. aureus Total", "amrsn") == {"organism": "Staphylococcus aureus", "location": "Total"}
    assert column_keys("MRSA ICU", "amrsn") == {"organism": "MRSA", "location": "ICU"}
    assert column_keys("Blood E.faecalis", "amrsn") == {"organism": "Enterococcus faecalis",
                                                        "matched_specimen": "blood", "location": "all"}
    assert column_keys("E.faecium", "amrsn") == {"organism": "Enterococcus faecium"}
    assert column_keys("Urine", "amrsn") == {"matched_specimen": "urine", "location": "all"}
    assert column_keys("OPD", "amrsn") == {"location": "OPD"}
    assert column_keys("MSSA Total", "amrsn") == {"organism": "", "location": "Total"}   # MSSA is never keyed
