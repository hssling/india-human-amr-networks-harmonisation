from hnet.quotes import verify_quote


def test_quote_found_with_collapsed_whitespace(tmp_path):
    d = tmp_path / "narsnet2024"
    d.mkdir()
    (d / "p018.txt").write_text("In this report, M100 34th Ed. of Clinical &\nLaboratory Standards Institute (CLSI)\n",
                                encoding="utf-8")
    assert verify_quote("M100 34th Ed. of Clinical & Laboratory Standards Institute", "narsnet2024", 18, tmp_path) == "ok"


def test_quote_on_wrong_page_or_paraphrased(tmp_path):
    d = tmp_path / "amrsn2023"
    d.mkdir()
    (d / "p003.txt").write_text("AMRSN uses CLSI guidelines", encoding="utf-8")
    (d / "p004.txt").write_text("nothing here", encoding="utf-8")
    assert verify_quote("AMRSN uses CLSI guidelines", "amrsn2023", 4, tmp_path) == "on adjacent page 3"
    assert verify_quote("AMRSN follows CLSI", "amrsn2023", 3, tmp_path) == "not found"


def test_hyphenated_line_break_is_tolerated(tmp_path):
    d = tmp_path / "amrsn2023"
    d.mkdir()
    (d / "p010.txt").write_text("antimicrobial suscepti-\nbility testing was done", encoding="utf-8")
    assert verify_quote("antimicrobial susceptibility testing was done", "amrsn2023", 10, tmp_path) == "ok"
