# Deviations from the analysis plan

| id | date | change | results seen (yes/no) | reason |
|---|---|---|---|---|
| DEV-1 | 2026-12-09 | Cut-off re-check moved from 2026-12-31 to the day before submission. | no | The author asked to complete and submit as soon as possible; the sources are annual reports already archived with sha256. |
| DEV-2 | 2026-12-09 | cells.py: add the NARS-Net 2018-2021 layout (number tested, number resistant, %R, thousands commas), checking the resistant count against N and %R with the same rounding rule. Frozen-file hash updated in the plan. | no | The final review (C2) found this layout; the plan already states it is parsed in Phase 2. |
| DEV-3 | 2026-12-09 | cells.py: add the NARS-Net 2018 layout (number tested and %R printed with a percent sign). Extraction showed NARS-Net 2018 blood tables print N and %R, so under the plan's own G3 rule (blood-only inputs with denominators) 2018 enters G3; plan section 4 had listed 2018 as not reconstructable from table structure alone. | values extracted, no SDG or cross-network comparison computed | The structure-only detector missed this layout. |
