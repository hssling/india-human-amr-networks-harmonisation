import hashlib

from hnet import REPO_ROOT

PLAN = REPO_ROOT / "docs" / "ANALYSIS_PLAN.md"
FROZEN = ["src/hnet/rules.py", "src/hnet/cells.py", "src/hnet/matching.py", "src/hnet/gate.py",
          "data/specimen_map.csv", "data/organism_synonyms.csv", "data/antibiotic_synonyms.csv"]


def sha_lf(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def test_plan_names_every_analysis():
    text = PLAN.read_text(encoding="utf-8")
    for token in ["G1", "G2", "G3", "G4", "G5", "G6", "S1", "S5", "2026-12-31", "20261209", "claude-opus-5-5",
                  "R_exceeds_NS", "not reconstructable from published data", "with denominators"]:
        assert token in text, token


def test_plan_hashes_every_frozen_file():
    text = PLAN.read_text(encoding="utf-8")
    for rel in FROZEN:
        assert sha_lf(REPO_ROOT / rel) in text, rel
