# Pilot on the 2023 reports (Phase 1, Task 5-6)

Date: 9 Dec 2026. Scope: extraction only, network by network. No value of one network was joined to, or compared
with, a value of the other network or with the SDG 3.d.2 values.

## Inventory (all registered reports)

`src/03_inventory.py` -> `data/table_inventory.csv`: 1,696 table and figure captions across NARS-Net 2017-2025, the
NARS-Net bulletins 2023-2026 and AMRSN 2019-2024. Lessons built into the code (each with a test):

- NARS-Net 2023 separates caption and title with a hyphen ("Table 8- Resistance profile ..."); 2024 uses a colon.
- Contents pages ("List of Tables") list bare "Table N" lines; they are skipped.
- Sentences that mention a table ("Table 6.8 summarizes ...") are not captions.
- NARS-Net 2017-2021 publish much of their resistance data as labelled charts and narrative percentages, so figure
  captions are inventoried too (`kind = figure`); tables with counts start in 2022.

## Extraction (`src/04_extract.py --year 2023`)

| Report | Tables tried | Cells | Unparsed cells | Flagged cells |
|---|---|---|---|---|
| NARS-Net 2023 | 7 | 303 | 11 | 0 |
| AMRSN 2023 | 128 | 2,635 | 611 | 79 |

Of 77 national susceptibility/resistance tables (regional-centre, species-mix, carbapenem-subgroup, Candida, HAI
and invasive-isolate tables excluded), 42 extract with no unparsed cell. Supported layouts, each pinned by cells read
from the page image (`tests/test_extract.py`):

- NARS-Net specimen tables, 2024 style "2278 (86) 85.0-87.8" and 2023 style "1901 87 85.9-88.9", including "X" (not
  in the surveillance panel) and spelled-out specimen headers ("Pus Aspirate", "Other Sterile Body Fluids").
- AMRSN specimen, location (OPD/Ward/ICU, with Total), year-trend (Year-2017 ... Year-2023) and staphylococcal group
  (S. aureus/MSSA/MRSA/CoNS) tables, including drug names that sit between the count line and the percent line.

The tables that matter most for the planned comparisons extract cleanly in 2023: NARS-Net Table 6 (S. aureus) and
Table 8 (E. coli); AMRSN Tables 2.7 (E. coli, blood), 2.11 (E. coli, urine), 3.6 and 3.17 (E. coli trends) and 7.5
(staphylococci, blood).

## Source inconsistencies found (kept and flagged, never corrected)

- AMRSN 2023 Table 2.11, colistin: 1945/1970 printed as 99.7% (computes to 98.7%); 967/978 printed 99.6% (98.9%);
  305/305 printed 99.6% (100%). Checked against the page image.
- Further printed-versus-computed flags: 79 AMRSN 2023 cells in total (listed in `outputs/pilot2023_values.csv`).
- NARS-Net 2023: E. coli from blood is N = 2,833 in Table 8 but N = 2,796 in Figure 13 (to be logged in Phase 2).

## Not yet supported (Phase 2 work, listed per the plan)

1. Layouts whose column headers are not yet anchors: AMRSN S. Typhi/S. Paratyphi A trend tables (5.2-5.4),
   Aeromonas/Shigella/Vibrio/DEC tables (6.1-6.8), A. baumannii trend (4.3), CoNS (7.10), enterococci trend (7.17).
   Shigella, V. cholerae and S. Typhi are reported by both networks, so these are extended in Phase 2. Aeromonas,
   DEC, Stenotrophomonas, Burkholderia, CoNS and Candida are AMRSN-only and outside the matched cells.
2. Partly unparsed: NARS-Net Table 10 (Salmonella, 7 of 8 cells), Table 11 (4 cells); AMRSN 3.2/3.3 (4 cells
   each), 3.8, 3.17 (14 cells), 4.2, 7.2, 7.7, 7.12, 7.14. To be inspected against page images in Phase 2.
3. Tables continued on a second page are not joined yet.
4. NARS-Net 2017-2021 data published only as charts or narrative: read in Phase 2 from page images (second-read
   method) and from the narrative text, flagged as "published % without denominator" where no N is printed.

Rule carried into the analysis plan: a cell the script cannot read is never imputed; it is read from the page image
by the second-read method and enters the author's check.

## Second read (Task 6)

Four key 2023 tables were transcribed independently from 200-dpi page images by Claude Opus (`claude-opus-5-5`, one
page per call, prompt `docs/SECOND_READ_PROMPT.md`, no access to the PDF or the script output) and compared with the
word-position extraction (`hnet.second_read.compare_reads`, `outputs/pilot2023_second_read_comparison.csv`):

| Table | Cells | Match |
|---|---|---|
| NARS-Net 2023 Table 6 (S. aureus) | 27 | 27 |
| NARS-Net 2023 Table 8 (E. coli) | 68 | 68 |
| AMRSN 2023 Table 2.7 (E. coli, blood) | 36 | 36 |
| AMRSN 2023 Table 7.5 (staphylococci, blood) | 44 | 44 |
| Total | 175 | 175 (100%) |

Points the image reader raised, kept as printed: NARS-Net marks cells outside its panel with lowercase "x" and once
with capital "X" (both parse as `not_tested`); NARS-Net 2023 Table 8 Doxycycline/Blood is blank and unshaded rather
than marked x (also `not_tested`; the distinction is recorded in `cell_raw`).
