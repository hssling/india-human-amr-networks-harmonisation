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
