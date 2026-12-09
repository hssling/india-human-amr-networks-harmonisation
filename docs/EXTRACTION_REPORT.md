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
