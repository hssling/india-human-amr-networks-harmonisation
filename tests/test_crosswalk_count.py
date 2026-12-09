from hnet.crosswalk import is_stated


def test_hedged_values_are_not_statements():
    assert not is_stated("deduplication", "not stated")
    assert not is_stated("deduplication", "unique-patient isolates after validation (rule not stated)")
    assert is_stated("deduplication", "first isolate per patient per specimen type per pathogen")
    assert not is_stated("intermediate_handling", "colistin shown as % intermediate; general rule not stated")
    assert not is_stated("data_system", "ICMR data management unit; system not named")
    assert is_stated("data_system", "WHONET")


def test_breakpoint_row_counts_only_a_whole_report_edition():
    assert is_stated("breakpoint_standard", "CLSI M100 34th edition (2024)")
    assert not is_stated("breakpoint_standard", "CLSI, edition not stated")
    assert not is_stated("breakpoint_standard", "not stated (CLSI cited only for vancomycin BMD)")
    assert not is_stated("breakpoint_standard", "CLSI; 2020 edition cited only for diarrhoeal pathogens")


def test_published_intervals_count_even_without_their_method():
    assert is_stated("confidence_intervals", "95% CI for %R (method not stated)")
    assert not is_stated("level_of_care", "medical college laboratories (care level not stated)")
