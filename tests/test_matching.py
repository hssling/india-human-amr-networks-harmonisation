import pytest

from hnet.matching import normalise_organism, organism_level, organism_pair_type, pair_type


def test_full_and_abbreviated_names_match():
    assert normalise_organism("Escherichia coli") == normalise_organism("E. coli") == "Escherichia coli"
    assert normalise_organism("  E.  coli ") == "Escherichia coli"


def test_genus_and_species_levels():
    assert organism_level("Klebsiella species") == "genus"
    assert organism_level("K. pneumoniae") == "species"


def test_genus_never_pairs_direct_with_species():
    assert organism_pair_type("Klebsiella species", "K. pneumoniae") == "constructed"
    assert organism_pair_type("E. coli", "Escherichia coli") == "direct"
    assert organism_pair_type("E. coli", "K. pneumoniae") is None


def test_unmapped_name_raises():
    with pytest.raises(KeyError):
        normalise_organism("Foo bar")


def test_specimen_pair_types():
    assert pair_type("urine", "urine") == "direct"
    assert pair_type("blood", "blood") == "direct"
    assert pair_type("blood+pus/aspirate+other sterile body fluids", "all specimens except urine and faeces") \
        == "constructed"
    assert pair_type("urine", "blood") is None


def test_two_species_of_one_genus_never_pair():
    assert organism_pair_type("Enterococcus faecalis", "Enterococcus faecium") is None
    assert organism_pair_type("S. Typhi", "S. Paratyphi A") is None
    assert organism_pair_type("Enterococcus species", "Enterococcus faecium") == "constructed"


def test_staphylococci_group_never_direct_with_s_aureus():
    assert organism_pair_type("staphylococci", "S. aureus") != "direct"


def test_antibiotic_names_normalise_and_unmapped_raises():
    from hnet.matching import normalise_antibiotic
    assert normalise_antibiotic("Pip/Taz") == normalise_antibiotic("Piperacillin-tazobactam")
    assert normalise_antibiotic("TMP-SMX") == normalise_antibiotic("Trimethoprim/Sulfamethoxazole")
    assert normalise_antibiotic("Colistin*") == "colistin"
    assert normalise_antibiotic("Ceftriaxone") != normalise_antibiotic("Cefotaxime")
    with pytest.raises(KeyError):
        normalise_antibiotic("RC12")
