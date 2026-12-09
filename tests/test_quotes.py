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


def test_dash_at_line_end_between_numbers_or_codes_is_kept(tmp_path):
    d = tmp_path / "narsnet2022"
    d.mkdir()
    (d / "p042.txt").write_text("resistance (95% CI 75.3-\n78) was observed\nMYS -\nMYSR Karnataka", encoding="utf-8")
    assert verify_quote("(95% CI 75.3- 78) was observed", "narsnet2022", 42, tmp_path) == "ok"
    assert verify_quote("MYS - MYSR Karnataka", "narsnet2022", 42, tmp_path) == "ok"


def test_quote_keeping_the_line_end_hyphen_is_accepted(tmp_path):
    d = tmp_path / "narsnet2023"
    d.mkdir()
    (d / "p017.txt").write_text("the semi-\nannual bulletins prepared by NCDC", encoding="utf-8")
    assert verify_quote("the semi- annual bulletins prepared by NCDC", "narsnet2023", 17, tmp_path) == "ok"
