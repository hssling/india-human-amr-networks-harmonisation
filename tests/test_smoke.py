import hnet


def test_constants():
    assert hnet.SEED == 20261209
    assert hnet.CUTOFF == "2026-12-31"
    assert (hnet.REPO_ROOT / "CITATION.cff").exists()
