import json

from hnet import REPO_ROOT
from hnet.gho import parse_gho

FIX = REPO_ROOT / "tests" / "fixtures" / "gho_ind_ecoli.json"


def test_parse_gho_india_ecoli():
    df = parse_gho(json.loads(FIX.read_text(encoding="utf-8")), "AMR_INFECT_ECOLI")
    assert list(df.columns) == ["indicator", "year", "value", "value_text", "numeric_value", "source_comment", "gho_date"]
    assert len(df) == 7
    assert list(df["year"]) == list(range(2017, 2024))
    last = df[df["year"] == 2023].iloc[0]
    assert last["value"] == 80.1
    assert last["value_text"] == "80.1"
    assert "AMR Surveillance National Coordinating Center" in last["source_comment"]
    assert (df["indicator"] == "AMR_INFECT_ECOLI").all()


def test_displayed_value_and_api_numeric_value_kept_apart():
    df = parse_gho(json.loads(FIX.read_text(encoding="utf-8")), "AMR_INFECT_ECOLI")
    first = df[df["year"] == 2017].iloc[0]
    assert first["value_text"] == "75.1" and first["value"] == 75.1
    assert first["numeric_value"] == 75.11
