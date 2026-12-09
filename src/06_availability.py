"""Availability gate from table and figure structure only (no value is read).

For each resistance/susceptibility table or figure in data/table_inventory.csv: specimen columns (NARS-Net specimen
tables: header words on the page; otherwise the caption), years covered (trend tables: "Year-YYYY" headers or a
"(YYYY-YYYY)" caption range), and whether it is AMRSN's ICU hospital-acquired BSI subset. Writes
outputs/availability.csv, outputs/gate.json and outputs/unmapped_captions.csv (organism names to review).

Run: python -I src/06_availability.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.gate import availability, evaluate_gate  # noqa: E402

RELEVANT = re.compile(r"suscept|resist|\bAMS\b|profile", re.I)
SKIP = re.compile(r"RC[- ]wise|across (the )?regions|regional cent|Candida|Aspergillus|yeast|carbapenem-resistant and",
                  re.I)
ICU = re.compile(r"BSI|bloodstream", re.I)
HAI = re.compile(r"HAI|hospital[- ]acquired|ICU", re.I)
SPEC_WORDS = [("blood", r"\bBlood\b"), ("PA", r"\bPA\b|Pus\s+Aspirate"), ("OSBF", r"\bOSBF\b|Other\s+Sterile"),
              ("urine", r"\bUrine\b"), ("stool", r"\bStool\b")]
ORG_TOKENS = ["E. coli", "K. pneumoniae", "A. baumannii", "P. aeruginosa", "S. aureus"]


def page_text(source_id: str, page: int) -> str:
    f = REPO_ROOT / "data_local" / "text" / source_id / f"p{int(page):03d}.txt"
    return f.read_text(encoding="utf-8") if f.exists() else ""


def main() -> int:
    inv = pd.read_csv(REPO_ROOT / "data" / "table_inventory.csv", dtype=str, keep_default_na=False)
    inv = inv[inv["caption"].str.contains(RELEVANT) & ~inv["caption"].str.contains(SKIP)
              & inv["source_id"].str.match(r"^(narsnet|amrsn)20\d\d$")].copy()
    specs, years, icus, orgs = [], [], [], []
    for r in inv.itertuples():
        text = page_text(r.source_id, r.pdf_page)
        cap = r.caption
        icu = bool(ICU.search(cap) and HAI.search(cap)) and r.network == "amrsn"
        if r.network == "narsnet" and r.kind == "table" and r.layout == "specimen":
            head = text[:1500]
            spec = "|".join(k for k, pat in SPEC_WORDS if re.search(pat, head, re.I))
        else:
            spec = r.specimen_raw or ("blood" if icu else "")
            if r.network == "narsnet":
                spec = "|".join(k for k, pat in SPEC_WORDS if re.search(pat, spec, re.I)) or spec
        ys = sorted({int(y) for y in re.findall(r"Year-?\s*(20\d\d)", text)}) if r.layout == "trend" else []
        m = re.search(r"\((20\d\d)\s*[-–]\s*(20\d\d)\)", cap)
        if r.layout == "trend" and not ys and m:
            ys = list(range(int(m.group(1)), int(m.group(2)) + 1))
        org = r.organism_raw
        if icu:
            org = ", ".join(t for t in ORG_TOKENS if t in text) or org
        specs.append(spec)
        years.append("|".join(map(str, ys)))
        icus.append(icu)
        orgs.append(org)
    inv["specimens"], inv["years"], inv["icu_bsi"], inv["organism_raw"] = specs, years, icus, orgs
    avail = availability(inv)
    out = REPO_ROOT / "outputs"
    out.mkdir(exist_ok=True)
    avail.to_csv(out / "availability.csv", index=False)
    pd.DataFrame({"organism_raw": avail.attrs["unmapped"]}).to_csv(out / "unmapped_captions.csv", index=False)
    gate = evaluate_gate(avail)
    (out / "gate.json").write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(gate, indent=1))
    print(len(avail), "availability rows;", len(avail.attrs["unmapped"]), "unmapped caption organisms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
