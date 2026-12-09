# Extraction and reliability report (Phase 2)

Date: 9 Dec 2026.

## Extraction

- Inventory: 1,696 table and figure captions (NARS-Net 2017-2025 annual reports and 2023-2026 bulletins; AMRSN
  2019-2024 annual reports). Tables with counts extracted by word position: 411 tables, 12,527 cells
  (`outputs/values_all.csv`; per-table summary `outputs/extraction_tables.csv`).
- Analysed pages: the 72 pages holding any cell used in G2 (matched cells) or G3 (SDG inputs)
  (`outputs/analysed_pages.csv`).

## Second read (independent, from page images)

- All 72 analysed pages transcribed from 200-dpi images by Claude Opus (`claude-opus-5-5`), one page per call
  (`docs/SECOND_READ_BATCH.md`), with no access to the PDF text or the script output.
- Comparison (`outputs/second_read_comparison.csv`): 3,583 keyed cells; 3,223 agreed (90.0%).
- Resolution by fixed rules (`src/hnet/merge.py`, `outputs/reads_resolved.csv`): image read taken where the script
  misread a table layout (168), missed a cell (22) or split a wrapped number (7); 163 script-only rows discarded as
  extraction fragments (labels holding values, or label fragments of wrapped names; none carried an antibiotic name).
- Builder re-read (plan section 5): the 197 image-resolved cells were re-checked against the page images by a
  third, independent Opus read shown both candidates (`docs/ADJUDICATION.md`); 190 matched the image read and 7
  were identical apart from spacing; none favoured the script and none matched neither. Unresolved: 0.

## Author check

- Seeded random 10% of analysed cells, capped at 300 (seed 20261209; pool 3,073 cells; 175 AMRSN, 125 NARS-Net;
  66 pages; `src/14_author_workbook.py`). No unresolved disagreements remained to add.
- Method as reported by the author (9 Dec 2026): each extracted value was compared with the selectable text of
  the specified table on the referenced PDF page.
- Result: 300 of 300 matched (100%; Wilson 95% CI 98.7% to 100%). No corrections and no notes.

## Design crosswalk (G1) and site lists (G4)

- One Claude Opus reader per network extracted the 21 crosswalk dimensions per report with verbatim quotes and pages
  (`docs/CROSSWALK_EXTRACTION.md`; `data/crosswalk_narsnet.csv` 231 rows, `data/crosswalk_amrsn.csv` 147 rows) and
  every named site (`data/sites_narsnet.csv` 369 rows, `data/sites_amrsn.csv` 177 rows). All 827 quotes were verified
  verbatim on the cited page by `hnet.quotes.verify_quote` (after fixing the verifier's handling of line-end dashes).
  State names not printed in the report were removed (the AMRSN reader had added them from general knowledge).
- Site overlap: fuzzy matching found no candidates (AMRSN names institutions mostly by acronym), so every pair of
  sites in the cities both networks cover (Bhopal, Chandigarh, Chennai, Hyderabad, Kolkata, Mumbai, New Delhi,
  Puducherry, Pune, Srinagar) was compared by hand: no institution appears in both networks
  (`data/site_matches_checked.csv` empty by decision; `outputs/site_overlap.csv`). NARS-Net 2020's site list is printed
  only as an image (recorded "site list not published" in the text layer).

## Update after the independent audit (10 Dec 2026)

The audit (re-derivation of headline numbers, spot-check of 15 G2 rows and all 13 G3 NARS-Net rows against the
pages: all matched) led to the corrections in DEV-5 to DEV-8. Name additions brought four further pages into the
analysed set (amrsn2021 p62, amrsn2022 p63 and p82, amrsn2023 p65); they were second-read in the same way, so 76
pages were second-read in total. Final comparison: 3,772 keyed cells, 3,448 agreed (91.4%); image read taken for 176
(table misread 148, missed by script 21, wrapped digits 7); 148 script-only fragments discarded. All image-resolved
cells were re-checked by the third read (203 cells on 15 pages, including 4 cells whose antibiotic name was later
normalised): every one matched the image read or differed only in spacing. Unresolved: 0. The author check (300
cells, 9 Dec) was drawn before these corrections; its cells are a subset of the final analysed set.

## Cut-off re-check (DEV-1)

10 Dec 2026: every registered source with an address (29) was re-fetched and re-hashed; all 29 unchanged
(`outputs/cutoff_recheck.csv`).

## Scope extension and final-review fixes (10 Dec 2026; DEV-9 to DEV-14)

- Sources: AMRSN 2017, 2018 and 2025 reports and the WHO GLASS manual 2023 added from the author's copies (sha256
  recorded; AMRSN 2017, 2018 and 2025 identical to the live ICMR files). Register: 37 documents. Extraction: 489 tables,
  14,729 cells (the 12,527 earlier cells unchanged except four NARS-Net 2025 cells corrected by DEV-14).
- GLASS 2023 combinations: `data/glass_combinations.csv` (165 rows, quotes from Table 7.2, pages 31-34). Primary G2 =
  270 cells within those combinations; S8 (no restriction) = 444.
- Second read: 88 pages (11 added: amrsn2025 p69, 71, 106, 108, 178; narsnet2025 p34; amrsn2018 p43, 47, 74, 85, 86;
  narsnet2018 p15). AMRSN 2018 tables are images, so the script reads nothing there and both reads come from the
  image. Keyed cells 4,826, agreed 3,964 (82.1%; 91.9% on pages with a text layer). Image read taken for 711.
- Third read: 535 new image-resolved cells on 6 pages (amrsn2018 p43, 47, 74, 85, 86; amrsn2025 p178): all 535
  confirmed the image read. Adjudicated in total: 738 cells on 21 pages; coverage of every image-resolved cell is
  checked by key in the manuscript's nums.py. Unresolved: 0.
- Crosswalk and sites: 63 crosswalk rows and 93 site rows added (all 132 quotes verified by `hnet.quotes`). Site
  counts are now distinct name-and-city pairs (`src/09_sites.py`, DEV-13); every same-city pair was checked by hand
  (`outputs/site_city_pairs.csv`): no institution is named by both networks in any year.
- Source inconsistencies on analysed pages: 28 beyond rounding (18 NARS-Net, 10 AMRSN), 51 within rounding, 106
  AMRSN cells printed 0/0 (94 of them in AMRSN 2018).
- Author check, second round: `data_local/author/author_check_add.xlsx` (74 cells on 11 pages first analysed after
  v1.0.0; seed 20261210; `python -I src/14_author_workbook.py --add`).
