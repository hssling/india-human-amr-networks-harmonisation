import hashlib

from hnet import REPO_ROOT

PLAN = REPO_ROOT / "docs" / "ANALYSIS_PLAN.md"


def sha_lf(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def test_plan_names_every_analysis():
    text = PLAN.read_text(encoding="utf-8")
    for token in ["G1", "G2", "G3", "G4", "G5", "G6", "S1", "S5", "2026-12-31", "20261209", "claude-opus-5-5",
                  "R_exceeds_NS", "not reconstructable from published data"]:
        assert token in text, token
    assert sha_lf(REPO_ROOT / "src" / "hnet" / "rules.py") in text
    assert sha_lf(REPO_ROOT / "data" / "specimen_map.csv") in text
