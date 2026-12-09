# One country, two resistance figures? A pre-registered comparison of India's two national antimicrobial resistance surveillance networks and its reports to WHO GLASS

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** v1.0.0 = analysis complete (10 Dec 2026): extraction, two-read verification, author check, analyses G1-G6 and sensitivity analyses, figures and tables. v0.1.0 = pre-registration (analysis plan frozen 9 Dec 2026, `docs/ANALYSIS_PLAN.md`); every later change is in `docs/DEVIATIONS.md`.

Code, data and results (v1.1.0, final analysis for submission): https://doi.org/10.5281/zenodo.25023445 (v1.0.0: https://doi.org/10.5281/zenodo.25021302). Pre-registration DOI (v0.1.0): https://doi.org/10.5281/zenodo.25017921 (all versions: https://doi.org/10.5281/zenodo.25017920). The analysis plan is released here before any outcome is analysed; that
release carries a Zenodo DOI and serves as the pre-registration. Code and outputs follow in later releases.

## Data

NCDC NARS-Net and ICMR AMRSN annual reports, India's national action plans on AMR, and WHO Global Health Observatory SDG 3.d.2 values (published documents and open data). The reports are not redistributed: `data/source_register.csv` identifies each one (address, access date, SHA-256), and `python -I src/01_register_sources.py` re-fetches them.
Only code and aggregate outputs are kept here.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. The DOI is added at the first release.
