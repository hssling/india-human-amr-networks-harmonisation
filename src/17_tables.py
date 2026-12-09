"""Table 1 (design crosswalk, 2024 reports, with how often each dimension is stated 2017-2025) and Table 2 (minimum
common reporting standard, data/minimum_standard.csv, each element linked to the finding that motivates it).

Run: python -I src/17_tables.py -> outputs/tables/table1_crosswalk.csv, outputs/tables/table2_standard.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.crosswalk import is_stated  # noqa: E402

OUT = REPO_ROOT / "outputs" / "tables"
LABEL = {"governance": "Governance", "sites_number": "Sites", "level_of_care": "Level of care",
         "public_private": "Public/private sector", "specimen_groups": "Specimen groups",
         "location_strata": "Patient location strata", "breakpoint_standard": "Breakpoint standard and edition (whole report)",
         "metric_published": "Metric published", "intermediate_handling": "Intermediate/SDD handling",
         "deduplication": "Deduplication rule", "denominators": "Denominators", "confidence_intervals":
         "Confidence intervals", "data_system": "Data system", "data_availability": "Data beyond the PDF report",
         "glass_role": "Stated role in WHO GLASS"}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for net, sid, years in (("NARS-Net", "narsnet2024", r"^narsnet20\d\d$"), ("AMRSN", "amrsn2024", r"^amrsn20\d\d$")):
        d = pd.read_csv(REPO_ROOT / "data" / f"crosswalk_{net.lower().replace('-', '')}.csv", dtype=str,
                        keep_default_na=False)
        rep = d[d["source_id"].str.match(years)]
        for dim in LABEL:
            r = d[(d["source_id"] == sid) & (d["dimension"] == dim)]
            v = r.iloc[0] if len(r) else None
            sub = rep[rep["dimension"] == dim]
            stated = sub[sub["value"].map(lambda x: is_stated(dim, x))]["source_id"].nunique()
            rows.append({"dimension": LABEL[dim], "network": net, "value_2024": v["value"] if v is not None else "",
                         "page_2024": v["pdf_page"] if v is not None else "",
                         "reports_stating": f"{stated}/{rep['source_id'].nunique()}"})
    t1 = pd.DataFrame(rows).pivot(index="dimension", columns="network",
                                  values=["value_2024", "page_2024", "reports_stating"])
    t1.columns = [f"{b} {a}" for a, b in t1.columns]
    t1 = t1.reindex([LABEL[k] for k in LABEL]).reset_index()
    t1.to_csv(OUT / "table1_crosswalk.csv", index=False)
    std = pd.read_csv(REPO_ROOT / "data" / "minimum_standard.csv", dtype=str, keep_default_na=False)
    std.to_csv(OUT / "table2_standard.csv", index=False)
    print(t1[["dimension", "NARS-Net value_2024", "AMRSN value_2024"]].to_string(index=False, max_colwidth=60))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
