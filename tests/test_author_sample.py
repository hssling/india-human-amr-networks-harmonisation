import pandas as pd

from hnet.author import author_sample


def cells(n, unresolved=()):
    return pd.DataFrame({"cell_id": [f"c{i}" for i in range(n)], "unresolved": [f"c{i}" in unresolved for i in range(n)]})


def test_sample_is_deterministic_and_ten_percent():
    a = author_sample(cells(500), seed=20261209)
    b = author_sample(cells(500), seed=20261209)
    assert list(a["cell_id"]) == list(b["cell_id"])
    assert (a["reason"] == "random 10%").sum() == 50


def test_sample_is_capped_at_300_random_cells():
    s = author_sample(cells(5000), seed=20261209)
    assert (s["reason"] == "random 10%").sum() == 300


def test_every_unresolved_cell_is_included():
    s = author_sample(cells(100, unresolved={"c1", "c2", "c99"}), seed=20261209)
    assert {"c1", "c2", "c99"} <= set(s["cell_id"])
    assert (s["reason"] == "unresolved disagreement").sum() == 3
    assert s["cell_id"].is_unique
