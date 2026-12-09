from hnet.inventory import parse_caption, resistant_count_layout


def test_amrsn_trend_caption():
    r = parse_caption("Table 2.6: Yearly susceptibility trend of E. coli isolated from all samples "
                      "(except faeces and urine)")
    assert r["table_no"] == "2.6"
    assert r["organism_raw"] == "E. coli"
    assert r["specimen_raw"] == "all samples (except faeces and urine)"
    assert r["layout"] == "trend"


def test_narsnet_resistance_profile_caption():
    r = parse_caption("Table 8: Resistance profile of Escherichia coli (N=64,254)")
    assert r["table_no"] == "8"
    assert r["organism_raw"] == "Escherichia coli"
    assert r["layout"] == "specimen"


def test_contents_line_is_not_a_caption():
    assert parse_caption("Table 8: Resistance profile of Escherichia coli (N=64,254) .......... 27") is None


def test_location_caption():
    r = parse_caption("Table 2.2: Location-wise susceptibility percentages of Escherichia coli isolated from OPD,")
    assert r["layout"] == "location"
    assert r["organism_raw"] == "Escherichia coli"


def test_blood_specimen_caption():
    r = parse_caption("Table 6.5: Susceptibility percentages of staphylococci isolated from blood")
    assert r["specimen_raw"] == "blood"
    assert r["organism_raw"] == "staphylococci"


def test_non_table_line():
    assert parse_caption("The most commonly isolated priority bacterial pathogen was E. coli (33%)") is None


def test_caption_without_colon_keeps_full_table_number():
    r = parse_caption("Table 3.2 Location-wise susceptible percentages of Escherichia coli isolated from all")
    assert r["table_no"] == "3.2"
    assert r["organism_raw"] == "Escherichia coli"
    assert r["layout"] == "location"


def test_caption_split_over_two_lines_is_joined():
    from hnet.inventory import caption_lines
    page = "Some text\nTable 8 \nResistance profile of Escherichia coli (N=58,316) \nAntibiotic\n"
    assert caption_lines(page) == ["Table 8 Resistance profile of Escherichia coli (N=58,316)"]


def test_contents_page_bare_numbers_are_not_joined():
    from hnet.inventory import caption_lines
    page = "List of Tables\nTable 1 \nTable 2 \nTable 3\nList of Figures\n"
    assert caption_lines(page) == []


def test_hyphen_separator_caption():
    r = parse_caption("Table 8- Resistance profile of Escherichia coli (N=48,239)")
    assert r["table_no"] == "8"
    assert r["organism_raw"] == "Escherichia coli"
    r = parse_caption("Table 10 \u2013 Resistance profile of Klebsiella species")
    assert r["table_no"] == "10" and r["organism_raw"] == "Klebsiella species"


def test_list_of_tables_page_gives_no_captions():
    from hnet.inventory import caption_lines
    page = "List of Tables\nTable 8\nResistance profile of Escherichia coli\nTable 9: Resistance profile of X\n"
    assert caption_lines(page) == []


def test_has_counts_recognises_both_narsnet_layouts():
    from hnet.inventory import _has_counts
    assert _has_counts("Ampicillin\n1901\n87\n85.9-88.9\n", "narsnet")
    assert _has_counts("Ampicillin 2278 (86) 85.0-87.8", "narsnet")
    assert not _has_counts("Figure 13 - Resistance profile (N=2,796)\n89\n85\n", "narsnet")


def test_figure_caption_is_inventoried_with_kind():
    r = parse_caption("Figure 7. Resistance in Escherichia coli isolated from blood")
    assert r["kind"] == "figure" and r["table_no"] == "F7"
    assert r["organism_raw"] == "Escherichia coli" and r["specimen_raw"] == "blood"
    t = parse_caption("Table 8: Resistance profile of Escherichia coli (N=64,254)")
    assert t["kind"] == "table" and t["table_no"] == "8"


def test_figure_with_dash_and_in_organism():
    r = parse_caption("Figure 13 - Resistance profile of Escherichia coli in blood (N=2,796)")
    assert r["table_no"] == "F13"
    assert r["organism_raw"] == "Escherichia coli"
    assert r["specimen_raw"] == "blood"


def test_narrative_sentence_is_not_a_caption():
    assert parse_caption("Table 6.8 summarizes the antibiotic susceptibility profile of Diarrheagenic E. coli") is None
    assert parse_caption("Table 5.3 and Figure 5.1 represent yearly susceptibility trends of Salmonella Typhi") is None
    assert parse_caption("Table 3.2 Location-wise susceptible percentages of Escherichia coli")["table_no"] == "3.2"


def test_has_counts_tested_resistant_layout_with_commas():
    from hnet.inventory import _has_counts
    page = "Antibiotic\nNumber tested\nNumber resistant\n%R\nCefoxitin\n3,650\n2,319\n64\nOxacillin\n8,203\n5,100\n62\n"
    assert _has_counts(page, "narsnet")
    assert not _has_counts("Figure 13 - Resistance profile\n89\n85\n81\n73\n", "narsnet")


def test_has_counts_number_and_percent_sign_layout_2018():
    from hnet.inventory import _has_counts
    assert _has_counts("Antibiotic tested\nNumber\n%R\nCefoxitin\n10607\n63%\n6645\n60%\n3962\n69%\n", "narsnet")


def test_caption_with_unclosed_bracket_is_joined_with_next_line():
    from hnet.inventory import caption_lines
    page = "Table 2.7: Susceptibility of E. coli isolated from all samples (except\nfaeces and urine)\nAMA\n"
    assert caption_lines(page) == ["Table 2.7: Susceptibility of E. coli isolated from all samples (except faeces "
                                   "and urine)"]


def test_amrsn_2017_resistance_tables_are_a_resistant_count_layout():
    assert resistant_count_layout("Table 3.4: Resistance percentages of Staphylococci isolated from different health")
    assert resistant_count_layout("Table 1.2: Resistance pattern of Salmonella isolates. (If number of")
    assert not resistant_count_layout("Table 2.19: Susceptibility pattern of carbapenem-resistant (CR) and susceptible")
    assert not resistant_count_layout("Table 6.19: Antibiotic resistance genes phenotypically resistant isolates")
