# Analysis plan v1.0: India's two national human AMR surveillance networks and its reports to WHO GLASS

Study 23. Author: Siddalingaiah H S (single author; ORCID 0000-0002-4771-8285). Frozen: 9 Dec 2026, before any
cross-network or SDG comparison was computed. Target journal: The National Medical Journal of India (Original
article: structured abstract <= 300 words, main text <= 3000 words, <= 5 tables or figures).

Every later change goes in `docs/DEVIATIONS.md` (dated, stating whether results had been seen). Hashes below are
SHA-256 of the file with line endings normalised to LF.

## 1. Question

When India reports one national antimicrobial resistance figure, what is it made of, and do its two national
networks for human patients, NCDC's NARS-Net and ICMR's AMRSN, tell the same story? NCDC is India's national
coordinating centre for GLASS (MoHFW notification, July 2017; `glass_notification_2017`). WHO's Global Health
Observatory lists India's SDG 3.d.2 values for 2017-2023, credited to the "AMR Surveillance National Coordinating
Center" (`data/sdg_values.csv`).

## 2. Sources

`data/source_register.csv` (33 sources; sha256 per file; 19 of 19 held copies with a known address matched the live
file on 9 Dec 2026). NARS-Net annual reports 2017-2025, half-yearly bulletins 2023-2026, NARS-Net SOP 2023 and WHONET
SOP; AMRSN annual reports 2019-2024 (2017 and 2018 are on the author download list; the ICMR site refuses automated
access and is not bypassed; AMRSN's 2024 trend tables cover 2017-2024), AMRSN bacteriology SOP 2019; NAP-AMR 2017 and
2.0; the 2017 GLASS notification and NCDC's GLASS enrolment; GHO indicators AMR_INFECT_ECOLI and AMR_INFECT_MRSA.
Cut-off date 2026-12-31: every scripted source is re-fetched and re-hashed then; a changed source is kept beside the
original, never overwritten, and reported.

## 3. Analyses

### G1. Design crosswalk

Per network and report year, each with quote and page or "not stated": governance and mandate; sites (number, States,
level of care, public/private); reporting period; pathogens; specimen groups; patient-location strata; antibiotic
panel per pathogen; AST method; breakpoint standard and edition (`data/breakpoint_editions.csv`: AMRSN 2021-2024 and
NARS-Net 2017-2023 state no edition; NARS-Net 2024 and 2025 cite CLSI M100 34th edition); metric published (%R, %S)
and handling of intermediate/SDD; deduplication; denominators (n/N or % only); confidence intervals; data system;
publication lag; data availability beyond the PDF; stated role in GLASS.

### G2. Number comparison (matched cells)

Cells are organism x antibiotic x matched specimen x year. Matching map: `data/specimen_map.csv` (sha256
ed7e20e68b776077baeb19db42046f661294834bedd92483e766dd1b64501912): direct pairs urine-urine, blood-blood,
stool-faeces; constructed pairs NARS-Net blood+PA+OSBF pooled against AMRSN "all specimens except urine and
faeces", and NARS-Net PA against AMRSN pus/exudates. Organisms: `data/organism_synonyms.csv`; a genus-level group is
never paired `direct` with a species. AMRSN location tables without a total are pooled by summing OPD, ward and ICU
counts (exact).

Common metric. NARS-Net prints %R; AMRSN prints n susceptible / N tested. Non-susceptible (100 - %S) can never be
below %R for the same isolates. Intervals come from rounding only (`src/hnet/rules.py`, sha256
6762ef3be4d4587a6e391589e2ca22454a4b9db74285b5787d80fcbad1706788): a printed value with d decimals stands for
+/- half a unit of its last decimal, both ends inclusive; counts run from ceil to floor. Classes:
`R_exceeds_NS` (NARS-Net %R interval wholly above AMRSN %NS: a disagreement the definitions cannot explain),
`NS_exceeds_R`, `consistent`, `not_comparable`. An `NS_exceeds_R` gap is a genuine disagreement only where the
stated breakpoint edition has no intermediate/SDD category for that organism-antibiotic pair; where the edition is
not stated it is reported as an upper bound (`ns_gap_is_upper_bound`).

Agreement summary (descriptive only; both networks are non-random hospital samples, so no significance tests):
difference in percentage points with each figure's Wilson 95% CI where n/N is printed; share of cells within 5 and
within 10 points; a Bland-Altman-style plot across cells.

### G3. GLASS / SDG 3.d.2 reconstruction

For each year 2017-2023: E. coli bloodstream isolates resistant to third-generation cephalosporins (ceftriaxone or
cefotaxime as printed; both reported) and MRSA among S. aureus bloodstream isolates (cefoxitin or oxacillin, as
printed). Candidate figures: (a) NARS-Net alone, (b) AMRSN alone (blood tables; the ICU hospital-acquired BSI subset
is labelled as a different population), (c) both pooled by isolate counts. A candidate reproduces the SDG value if
`reproduces()` is true, using the displayed SDG value with one decimal (primary) and the API NumericValue with two
decimals (sensitivity). "Not reproducible from any published network figure" is a pre-specified result, framed as
the case for a published method note.

### G4. Site overlap

Hospitals listed by each network per year, matched on name, city and State (fuzzy match, then manual check). A
network-year that names only regional centres, or no sites, is reported as "site list not published".

### G5. Restatements

The same cell as first published and as given for that year in later trend tables or bulletins; changes beyond
rounding are reported. AMRSN 2019-2022 restatements were reported by study 04 (`amrsn_revisions.csv` in
india-amr-surveillance-harmonisation) and are cited, not re-presented; this study adds NARS-Net and AMRSN 2023-2024.

### G6. Outputs

(a) A minimum common reporting standard for India's pooled national figure (core data elements; R, I and S counts
with denominators; breakpoint standard and edition; deduplication rule; site list); (b) the case for a published
method note on how the GLASS/SDG figure is built; (c) document-level corrections found during extraction (for
example AMRSN 2023 Table 2.11: colistin 1945/1970 printed as 99.7%).

## 4. Availability gate (evaluated on structure only before this freeze)

`outputs/gate.json` (from `src/06_availability.py`; gate code `src/hnet/gate.py`):

- G2: matched cells exist in report years 2017-2024; `g2_proceeds` = true (rule: at least 3 report-years).
- G3: blood-only inputs are published for the E. coli indicator in every year 2017-2023, and for MRSA in 2018-2023;
  MRSA 2017 is "not reconstructable from published data".
- Availability counts published tables and labelled charts; NARS-Net 2017-2021 publish mainly charts and narrative
  percentages without denominators, which are flagged "published % without denominator".

## 5. Extraction and reliability

Two independent reads. Read 1: word-position extraction (`src/hnet/extract.py`, cells parsed by `src/hnet/cells.py`;
every printed fraction checked against its printed percentage, tolerance 0.15 points). Read 2: transcription from
200-dpi page images by Claude Opus (`claude-opus-5-5`), one page per call, prompt `docs/SECOND_READ_PROMPT.md`.
Pilot on 2023 (`docs/PILOT_2023.md`): 175 of 175 cells matched on four key tables. A cell the script cannot read is
never imputed; it is read from the image and enters the author check. Disagreements are re-read against the page by
the builder; the author then checks a seeded random 10% of extracted cells (capped at 300; seed 20261209) plus every
unresolved disagreement, in one batched hold. Source inconsistencies are flagged and kept, never corrected.

## 6. Sensitivity analyses

S1: exclude constructed pairs. S2: exclude cells with fewer than 30 isolates in either network. S3: G3 tolerance
widened by one extra half-unit of the SDG value. S4: G3 with the SDG NumericValue (two decimals). S5: AMRSN location
tables pooled from OPD+ward only (excluding ICU).

## 7. Disclosure of what was seen before the freeze

While designing and checking feasibility on 9 Dec 2026, the designer saw: the GHO SDG 3.d.2 values for India; NARS-Net
2024 Table 8 and 2023 Tables 6 and 8; AMRSN 2023 Tables 2.7, 2.11, 4.1, 7.5 and AMRSN 2024 Tables 2.6, 6.5, 9.27.
No cross-network or SDG comparison was computed. The comparison rules, matching map, tolerance and stop rules above
were fixed from the table structure and the rounding arithmetic alone.

## 8. Reporting and display items

Document analysis (READ approach, citation to be verified) with secondary comparison of published aggregate data.
Display items (NMJI cap 5): Fig 1 timeline of both networks and India's GLASS reporting; Fig 2 matched-cell agreement
plot; Fig 3 SDG 3.d.2 values against each network's figures 2017-2023; Table 1 design crosswalk; Table 2 the minimum
common reporting standard. Supplement: all matched cells, site list, restatements, sensitivity results, source
inconsistencies. Cut-off 2026-12-31; seed 20261209.
