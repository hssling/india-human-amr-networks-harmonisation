# Analysis plan v1.0: India's two national human AMR surveillance networks and its reports to WHO GLASS

Study 23. Author: Siddalingaiah H S (single author; ORCID 0000-0002-4771-8285). Frozen: 9 Dec 2026, before any
cross-network or SDG comparison was computed. Target journal: The National Medical Journal of India (Original
article: structured abstract <= 300 words, main text <= 3000 words, <= 5 tables or figures).

Every later change goes in `docs/DEVIATIONS.md` (dated, stating whether results had been seen). The plan was revised
once before freezing, after an independent whole-branch review (9 Dec 2026); that revision is part of v1.0.

Frozen files (SHA-256 of the file with line endings normalised to LF):

| File | Role | SHA-256 |
|---|---|---|
| `src/hnet/rules.py` | intervals, pooling, SDG reproduction, classes | 3da8a4a02161b955b6b1f4e848df82421ee31a2d68296c3b73e42022d83570a4 |
| `src/hnet/cells.py` | cell parsing and printed-versus-computed rule | e4af59de75b8877767e6e466dccd4b03e990c450f1dbba1f7955caebe6cb65e7 (DEV-14; DEV-3 b8d3de690908; DEV-2 765c488f0d38; v0.1.0: 077de1cfe6a5) |
| `src/hnet/matching.py` | organism, antibiotic and specimen matching | 62d5b96d684de71e5cae59c73da8b0e64ebe5ac2865bcfd5c64d486fe5b0dc25 |
| `src/hnet/gate.py` | availability and stop rules | 7e16853ef7caed91a2ce1de2f54202506dcf510219bc665be9c8688d9268f85b |
| `data/specimen_map.csv` | matched specimen groups | ed7e20e68b776077baeb19db42046f661294834bedd92483e766dd1b64501912 |
| `data/organism_synonyms.csv` | organism names and levels | 5e09839dc68a884638b41770e5656f8353f9e3bf4546c3130894f55b14e2dcad (DEV-11; DEV-7: 23705d01495b; v0.1.0: eab6549f7a52) |
| `data/antibiotic_synonyms.csv` | antibiotic names | aa875ff4d808cd789d8b3f5c9ba4c603b3119b7ddf463786f242b6528c8172e3 (DEV-7; v0.1.0: ce359e004e7a) |

A name seen in Phase 2 that is not in a synonym file is added by a dated DEVIATIONS row (a name addition only; no
rule changes without a deviation either).

## 1. Question

When India reports one national antimicrobial resistance figure, what is it made of, and do its two national
networks for human patients, NCDC's NARS-Net and ICMR's AMRSN, tell the same story? NCDC is India's national
coordinating centre for GLASS (MoHFW notification, July 2017; `glass_notification_2017`). WHO's Global Health
Observatory lists India's SDG 3.d.2 values for 2017-2023, credited to the "AMR Surveillance National Coordinating
Center" (`data/sdg_values.csv`).

## 2. Sources

`data/source_register.csv` (34 sources; sha256 per file; 19 of 19 held copies with a known address matched the live
file on 9 Dec 2026). NARS-Net annual reports 2017-2025, half-yearly bulletins 2023-2026, NARS-Net SOP 2023 and WHONET
SOP; AMRSN annual reports 2019-2024, AMRSN bacteriology SOP 2019; NAP-AMR 2017 and 2.0; the 2017 GLASS notification
and NCDC's GLASS enrolment; GHO indicators AMR_INFECT_ECOLI and AMR_INFECT_MRSA. On the author download list (the
sites refuse automated access, which is not bypassed): AMRSN 2017 and 2018 reports (AMRSN's 2024 trend tables cover
2017-2024) and the WHO GLASS manual for early implementation (2015). Cut-off date 2026-12-31: every source with an
address (scripted and locally held alike) is re-fetched and re-hashed; a changed file is kept beside the original,
never overwritten; an HTML page served in place of a file is reported as `error_page`, not as a new version.

## 3. Analyses

### G1. Design crosswalk

Per network and report year, each with quote and page or "not stated": governance and mandate; sites (number, States,
level of care, public/private); reporting period; pathogens; specimen groups; patient-location strata; antibiotic
panel per pathogen; AST method; breakpoint standard and edition (`data/breakpoint_editions.csv`; a standard found only
in an acronym list counts as "mentioned only", not as the standard used; so far only NARS-Net 2024 and 2025, CLSI
M100 34th edition, state an edition for the report as a whole); metric published (%R, %S) and handling of
intermediate/SDD; deduplication; denominators (n/N or % only); confidence intervals; data system; publication lag;
data availability beyond the PDF; stated role in GLASS.

### G2. Number comparison (matched cells)

Cells are organism x antibiotic x matched specimen x data year.

- Specimens: `data/specimen_map.csv`. Direct pairs urine-urine, blood-blood, stool-faeces; constructed pairs
  NARS-Net blood+PA+OSBF pooled against AMRSN "all specimens except urine and faeces", and NARS-Net PA against AMRSN
  pus/exudates. AMRSN location tables without a total are pooled by summing OPD, ward and ICU counts (exact).
- Organisms: `data/organism_synonyms.csv`. Same species = direct; a genus-level or group column against a species
  of that genus = constructed; two different species = never paired; a phenotype (MRSA) is never paired with a
  species.
- Antibiotics: `data/antibiotic_synonyms.csv`. Ceftriaxone and cefotaxime are separate antibiotics, never pooled.
- Scope: pathogen-antibiotic combinations in the GLASS manual for early implementation (2015), built in Phase 2 by
  script from that manual's table with quote and page; until it is in hand, all matched combinations are extracted
  and the GLASS restriction is applied at analysis.
- Primary value: the value as first published for that data year (the report for that year). A value available
  only from a later trend table or bulletin is used, flagged `restated`, and excluded in S1.
- Counts over percentages: where an AMRSN cell's printed percentage disagrees with its own n/N, the counts are used
  and the cell is flagged.

Common metric. NARS-Net prints %R (with N tested, and in 2018-2021 the number resistant); AMRSN prints n
susceptible / N tested. Non-susceptible (100 - %S) can never be below %R for the same isolates. Intervals are exact
(`rules.py`): an exact count gives a point; a printed value with d decimals stands for +/- half a unit of its last
decimal, both ends inclusive, and counts run from ceil to floor; a percentage printed without N keeps only its
rounding interval. Classes: `R_exceeds_NS` (NARS-Net %R interval wholly above AMRSN %NS: a disagreement the
definitions cannot explain), `NS_exceeds_R`, `consistent`, `not_comparable`. An `NS_exceeds_R` gap is a genuine
disagreement only where the stated breakpoint edition has no intermediate/SDD category for that pair; where the
edition is not stated it is reported as an upper bound (`ns_gap_is_upper_bound`).

Agreement summary (descriptive only; both networks are non-random hospital samples, so no significance tests):
difference in percentage points with each figure's Wilson 95% CI where counts are printed; share of cells within 5
and within 10 points; a Bland-Altman-style plot across cells.

### G3. GLASS / SDG 3.d.2 reconstruction

For each year 2017-2023: E. coli bloodstream isolates resistant to third-generation cephalosporins (ceftriaxone and
cefotaxime each, as printed) and MRSA among S. aureus bloodstream isolates (cefoxitin or oxacillin, as printed). G3
uses blood-only inputs with denominators (printed counts); charts without printed values and pooled-specimen charts
do not count.

- (a) NARS-Net alone: its %R interval.
- (b) AMRSN alone: AMRSN prints %S, so 100 - %S is an upper bound on %R (exact only where the stated edition has no
  intermediate category). AMRSN is "consistent with" the SDG value if the SDG value is at or below the upper bound,
  and "excludes" it otherwise; it reproduces the value only where %R and %NS coincide. The ICU hospital-acquired BSI
  subset is labelled as a different population.
- (c) Both pooled by isolate counts: lower bound = NARS-Net resistant count (lower end) / combined N; upper bound =
  (NARS-Net resistant count, upper end + AMRSN non-susceptible count) / combined N.

A candidate reproduces the SDG value if `reproduces()` is true, using the displayed SDG value with one decimal
(primary) and the API NumericValue (sensitivity S4). "Not reproducible from any published network figure" is a
pre-specified result, framed as the case for a published method note.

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
method note on how the GLASS/SDG figure is built; (c) document-level corrections, each verified on the page image
(for example AMRSN 2023 Table 2.11: colistin 1945/1970 printed as 99.7%).

## 4. Availability gate (evaluated on structure only before this freeze)

`outputs/gate.json` (from `src/06_availability.py`; gate code `src/hnet/gate.py`):

- G2: matched cells exist in data years 2018-2024 (both networks in their own first reports from 2019);
  `g2_proceeds` = true (rule: at least 3 data years).
- G3: blood-only inputs with denominators are published for both indicators in 2019-2023. 2017 and 2018 are
  "not reconstructable from published data" for both: NARS-Net 2017-2018 publish blood data for these organisms only
  as charts (some pooled across blood, pus aspirate and other sterile fluids, some without printed values), and
  AMRSN 2017-2018 reports are not yet in hand (if the author obtains them, their blood tables are checked by the same
  rule and any change is logged as a deviation).

## 5. Extraction and reliability

Two independent reads. Read 1: word-position extraction (`src/hnet/extract.py`, cells parsed by `cells.py`). A
printed fraction is consistent with its printed percentage when the count lies in the percentage's rounding interval
at its printed precision; otherwise the cell is flagged. Whitespace is accepted only around "/" and brackets; a count
above its denominator is `implausible`; a row label holding value tokens is flagged as an extraction error. For
NARS-Net 2018-2021 the number resistant is checked against N tested and %R in the same way. Read 2: transcription from
200-dpi page images by Claude Opus (`claude-opus-5-5`), one page per call, prompt `docs/SECOND_READ_PROMPT.md`.
Pilot on 2023 (`docs/PILOT_2023.md`): 175 of 175 cells matched on four key tables. A cell the script cannot read is
never imputed; it is read from the image and enters the author check. Disagreements are re-read against the page by
the builder; the author then checks a seeded random 10% of extracted cells (capped at 300; seed 20261209) plus every
unresolved disagreement, in one batched hold. Source inconsistencies are flagged and kept, never corrected, and are
called source inconsistencies only after the page image is checked.

## 6. Sensitivity analyses

S1: exclude constructed pairs and `restated` values. S2: exclude cells with fewer than 30 isolates in either network.
S3: G3 tolerance widened by one extra half-unit of the SDG value. S4: G3 with the SDG NumericValue. S5: AMRSN
location tables pooled from OPD+ward only (excluding ICU).

## 7. Disclosure of what was seen before the freeze

While designing, checking feasibility and piloting on 9 Dec 2026, the designer saw: the GHO SDG 3.d.2 values for
India; NARS-Net 2024 Table 8; AMRSN 2023 Tables 2.7, 2.11, 4.1, 7.5 and AMRSN 2024 Tables 2.6, 6.5, 9.27. The pilot
extracted every 2023 table of both networks into `outputs/pilot2023_values.csv` (each network on its own), which
includes the G3 2023 inputs: NARS-Net 2023 Table 8 (E. coli, ceftriaxone and cefotaxime, blood) and Table 6
(S. aureus, cefoxitin, blood), and AMRSN 2023 Tables 2.7 (E. coli, blood) and 7.5 (staphylococci, blood). No
cross-network or SDG comparison was computed. The comparison rules, matching maps, tolerance and stop rules above were
fixed from the table structure and the rounding arithmetic alone.

## 8. Reporting and display items

Document analysis (READ approach, citation to be verified) with secondary comparison of published aggregate data.
Display items (NMJI cap 5): Fig 1 timeline of both networks and India's GLASS reporting; Fig 2 matched-cell agreement
plot; Fig 3 SDG 3.d.2 values against each network's figures 2017-2023; Table 1 design crosswalk; Table 2 the minimum
common reporting standard. Supplement: all matched cells, site list, restatements, sensitivity results, source
inconsistencies. Cut-off 2026-12-31; seed 20261209.
