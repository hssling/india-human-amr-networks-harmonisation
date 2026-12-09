"""G4: named sites per report year and sites named by both networks.

Fuzzy proposals (hnet.sites.propose_matches) plus every pair of sites in a city both networks cover are written for a
hand check; confirmed matches go in data/site_matches_checked.csv (site_narsnet, site_amrsn, city, checked_by,
decision). Run: python -I src/09_sites.py -> outputs/site_match_proposals.csv, outputs/site_city_pairs.csv,
outputs/site_overlap.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.sites import _city, named_sites, propose_matches  # noqa: E402

DATA, OUT = REPO_ROOT / "data", REPO_ROOT / "outputs"
NOTE = "site list not published"

nar = pd.read_csv(DATA / "sites_narsnet.csv", dtype=str, keep_default_na=False)
amr = pd.read_csv(DATA / "sites_amrsn.csv", dtype=str, keep_default_na=False)
nar_real = nar[nar["site_name"] != NOTE]
annual = lambda s: s[~s["source_id"].str.contains("sop")]  # noqa: E731

props, pairs = [], []
for y in sorted(set(annual(nar_real)["report_year"]) & set(annual(amr)["report_year"])):
    a, b = annual(nar_real), annual(amr)
    a, b = a[a["report_year"] == y], b[b["report_year"] == y]
    props.append(propose_matches(a, b).assign(year=y))
    a, b = a.assign(c=a["city"].map(_city)), b.assign(c=b["city"].map(_city))
    a, b = a[a["c"] != ""], b[b["c"] != ""]
    pairs.append(a.merge(b, on="c", suffixes=("_narsnet", "_amrsn"))[["report_year_narsnet", "c", "site_name_narsnet",
                                                                         "site_name_amrsn"]])
pd.concat(props, ignore_index=True).to_csv(OUT / "site_match_proposals.csv", index=False)
pairs = pd.concat(pairs, ignore_index=True).rename(columns={"report_year_narsnet": "year", "c": "city"})
pairs.to_csv(OUT / "site_city_pairs.csv", index=False)

checked = pd.read_csv(DATA / "site_matches_checked.csv", dtype=str, keep_default_na=False)
n_nar, n_amr = named_sites(nar_real), named_sites(amr)
noted = {int(y) for y in nar.loc[nar["site_name"] == NOTE, "report_year"]}
rows = []
for y in sorted(set(n_nar) | set(n_amr) | noted):
    shared = int((checked["decision"].str.lower() == "same").sum()) if y in n_nar and y in n_amr else None
    rows.append({"year": y, "narsnet_named_sites": n_nar.get(y, 0 if y in noted else None),
                 "narsnet_note": NOTE if y in noted else "", "amrsn_named_sites": n_amr.get(y),
                 "shared_sites": shared})
so = pd.DataFrame(rows)
so.to_csv(OUT / "site_overlap.csv", index=False)
print(so.to_string(index=False))
print("fuzzy proposals:", sum(len(p) for p in props), "| same-city pairs to check:", len(pairs))
