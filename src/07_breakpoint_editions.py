"""Breakpoint standard and edition stated by each report (required crosswalk field; design section 6).

First quote stating an edition (e.g. "M100 34th Ed", "CLSI 2019 guidelines", "CLSI guidelines (2020)"); otherwise
the first mention of CLSI/EUCAST with edition "not stated"; otherwise both "not stated". Quotes are verbatim from the
page text (whitespace collapsed) with the 1-based PDF page. `scope` is filled by hand where a quote is limited to
one organism or drug.

Run: python -I src/07_breakpoint_editions.py   -> data/breakpoint_editions.csv
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402

EDITION = re.compile(r"M\s?100[^.]{0,20}?\d{2}(?:st|nd|rd|th)\s*(?:Ed|edition)|CLSI\s+(?:M100\s+)?20\d\d|"
                     r"CLSI\s+guidelines?\s*\(20\d\d\)|EUCAST[^.]{0,30}?(?:v(?:ersion)?\s?\d+|20\d\d)", re.I)
STANDARD = re.compile(r"\b(CLSI|EUCAST)\b")
TEXT = REPO_ROOT / "data_local" / "text"
SCOPE = {"amrsn2019": "statement made for Burkholderia cepacia complex",
         "amrsn2020": "statement made in the Salmonella/enteric section",
         "amrsn_sop_2019": "EUCAST cut-offs cited for colistin only; the SOP otherwise follows CLSI"}


def first(sid: str, pattern: re.Pattern):
    for f in sorted((TEXT / sid).glob("p*.txt")):
        t = re.sub(r"\s+", " ", f.read_text(encoding="utf-8"))
        m = pattern.search(t)
        if m:
            s = max(0, t.rfind(".", 0, m.start()) + 1)
            e = t.find(".", m.end())
            return int(f.stem[1:]), t[s:e if e > 0 else len(t)].strip()[:300], m.group(0)
    return None


rows = []
for d in sorted(p.name for p in TEXT.iterdir() if re.match(r"^(narsnet|amrsn)(20\d\d|_sop_20\d\d)$", p.name)):
    network = "narsnet" if d.startswith("narsnet") else "amrsn"
    year = re.search(r"20\d\d", d).group(0)
    hit = first(d, EDITION)
    if hit:
        page, quote, ed = hit
        std = "EUCAST" if ed.upper().startswith("EUCAST") else "CLSI"
        rows.append({"source_id": d, "network": network, "report_year": year, "standard": std,
                     "edition": re.sub(r"\s+", " ", ed), "quote": quote, "pdf_page": page, "scope": SCOPE.get(d, "")})
        continue
    hit = first(d, STANDARD)
    rows.append({"source_id": d, "network": network, "report_year": year,
                 "standard": f"{hit[2]} (mentioned only)" if hit else "not stated", "edition": "not stated",
                 "quote": hit[1] if hit else "", "pdf_page": hit[0] if hit else "", "scope": ""})
out = pd.DataFrame(rows)
out.to_csv(REPO_ROOT / "data" / "breakpoint_editions.csv", index=False)
print(out[["source_id", "standard", "edition", "pdf_page"]].to_string(index=False))
