# G1 design crosswalk and G4 site lists: extraction instructions (one network per call; model claude-opus-5-5)

Repository root: `D:/AI Book and Content Writer/One_Health_Nutrition_AMR_Manuscript/nexus_studies/code/india-human-amr-networks-harmonisation`

You are given ONE network: `narsnet` or `amrsn`. Its reports are page-text files:
`data_local/text/<source_id>/pNNN.txt` (NNN = 1-based PDF page). Reports:
- narsnet: narsnet2017 ... narsnet2025, plus narsnet_sop_2023 (SOP) and narsnet_whonet_sop.
- amrsn: amrsn2019 ... amrsn2024, plus amrsn_sop_2019 (SOP).
Use only these files (search them with Grep/Read). Do not use the web or memory.

## Output 1: `data/crosswalk_<network>.csv`

Columns exactly: `network,source_id,report_year,dimension,value,quote,pdf_page`

One row per report-year x dimension (SOP rows use the SOP's source_id and its year). Dimensions (exact names):
`governance`, `sites_number`, `states_covered`, `level_of_care`, `public_private`, `reporting_period`,
`pathogens`, `specimen_groups`, `location_strata`, `antibiotic_panel`, `ast_method`, `breakpoint_standard`,
`metric_published`, `intermediate_handling`, `deduplication`, `denominators`, `confidence_intervals`,
`data_system`, `publication_lag`, `data_availability`, `glass_role`.

- `value`: a short plain answer (e.g. "33 laboratories", "%R by specimen", "CLSI, edition not stated").
- `quote`: a VERBATIM passage copied character for character from the page text (whitespace may be collapsed to
  single spaces; 8-40 words) that supports the value. No paraphrase, no ellipsis.
- `pdf_page`: the NNN of the file the quote came from (as an integer).
- If the report does not state it: `value` = "not stated", `quote` and `pdf_page` empty. Never infer.

## Output 2: `data/sites_<network>.csv`

Columns exactly: `network,source_id,report_year,site_name,city,state,pdf_page,quote`

Every named participating hospital/laboratory per report (a list of sites, a map legend in text, or a table). If a
report names only regional centres (e.g. "RC1"), write one row with `site_name` = "regional centres only" and the
quote; if no list is published, one row with `site_name` = "site list not published".

Quote every CSV field. Reply with one line: rows written to each file.
