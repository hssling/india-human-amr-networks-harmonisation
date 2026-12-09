"""Inventory of the tables and figures each report publishes (structure only: captions, organism, specimen, layout,
counts). Figures matter because NARS-Net 2017-2021 publish much of their resistance data as labelled charts.

No value is read here. The inventory feeds the availability gate, which is evaluated before any comparison.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

CAPTION = re.compile(r"^\s*(Table|Figure|Fig\.)\s+(\d+[a-z]?(?:\.\d+)*)(?:\s*[:.\-–—]\s*|\s+)([A-Za-z%(].+?)\s*$",
                     re.I)
BARE = re.compile(r"^\s*(?:Table|Figure|Fig\.)\s+\d+[a-z]?(?:\.\d+)*\s*[:.\-–—]?\s*$", re.I)
# A sentence that mentions a table is not its caption ("Table 6.8 summarizes ...", "Table 5.3 and Figure 5.1 ...").
NARRATIVE = re.compile(r"^\s*(?:Table|Figure|Fig\.)\s+\d+[a-z]?(?:\.\d+)*\s+(?:and|represents?|summari[sz]es?|"
                       r"illustrates?|provides?|presents?|shows?|describes?|depicts?|gives?|lists?)\b", re.I)
CONTENTS = re.compile(r"List of Tables|List of Figures|Table of Contents", re.I)
_STOP = r"(?=\s+isolated\b|\s+from\b|\s+in\s+(?:blood|urine|stool|faeces|different|various)\b|\s+w\.r\.t\b|\s*\(N\s*=|\s*$)"
ORGANISM = re.compile(r"\bof\s+(.+?)" + _STOP, re.I)
ORGANISM_IN = re.compile(r"\bin\s+(.+?)" + _STOP, re.I)
SPECIMEN = re.compile(r"\b(?:from|in)\s+((?:blood|urine|stool|faeces|pus|all|total|sterile|osbf|csf)\b.*?)"
                      r"\s*(?:\(N\s*=[^)]*\))?\s*$", re.I)
COLUMNS = ["source_id", "network", "report_year", "pdf_page", "kind", "table_no", "caption", "organism_raw",
           "specimen_raw", "layout", "has_counts"]


def _layout(text: str) -> str:
    t = text.lower()
    if re.search(r"year(ly|-wise| wise)|trend", t):
        return "trend"
    if re.search(r"location-wise|location wise|\bopd\b", t):
        return "location"
    if re.search(r"resistance profile|sample-wise|specimen-wise|sample wise", t):
        return "specimen"
    return "single"


def parse_caption(text: str) -> dict | None:
    line = re.sub(r"\s+", " ", text or "").strip()
    m = CAPTION.match(line)
    if not m or re.search(r"\.{4,}", line) or NARRATIVE.search(line):
        return None
    word, number, rest = m.groups()
    kind = "table" if word.lower() == "table" else "figure"
    org = ORGANISM.search(rest) or ORGANISM_IN.search(rest)
    spec = SPECIMEN.search(rest)
    return {"kind": kind, "table_no": number if kind == "table" else "F" + number,
            "organism_raw": org.group(1).strip(" ,") if org else "",
            "specimen_raw": spec.group(1).strip(" ,") if spec else "", "layout": _layout(rest), "caption": line}


def caption_lines(page_text: str) -> list[str]:
    """Caption lines of one page; a bare "Table N" line is joined with the next line; contents pages give none."""
    if CONTENTS.search(page_text):
        return []
    lines = [ln.strip() for ln in page_text.splitlines() if ln.strip()]
    out = []
    for i, ln in enumerate(lines):
        if BARE.match(ln):
            if i + 1 < len(lines) and not re.match(r"^\s*Table\b", lines[i + 1], re.I):
                out.append(re.sub(r"\s+", " ", f"{ln} {lines[i + 1]}").strip())
        elif parse_caption(ln):
            # a caption that ends inside a bracket ("all samples (except") continues on the next line
            if ln.count("(") > ln.count(")") and i + 1 < len(lines) and not re.match(r"^\s*Table\b", lines[i + 1], re.I):
                ln = f"{ln} {lines[i + 1]}"
            out.append(re.sub(r"\s+", " ", ln).strip())
    return [c for c in out if parse_caption(c)]


def _has_counts(page_text: str, network: str) -> bool:
    if network == "amrsn":
        return bool(re.search(r"\d+\s*/\s*\d+", page_text))
    # NARS-Net prints counts in three layouts: "2278 (86) 85.0-87.8" (2024), count / percent / interval on separate
    # lines (2023), and number tested / number resistant / %R with thousands commas (2018-2021, e.g. "3,650 2,319 64").
    # Chart labels have neither an interval nor a "tested" header.
    if re.search(r"\d+\s+\(?\d+(?:\.\d+)?\)?\s+\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?", page_text):
        return True
    num = r"\d{1,3}(?:,\d{3})+|\d+"
    if re.search(r"\bNumber\b", page_text) and len(re.findall(rf"(?:{num})\s+\d{{1,3}}(?:\.\d+)?\s?%", page_text)) >= 3:
        return True  # 2018 layout: number tested and %R with a percent sign
    return bool(re.search(r"\btested\b", page_text, re.I)
                and re.search(rf"(?:{num})\s+(?:{num})\s+\d{{1,3}}(?:\.\d+)?\b", page_text))


def inventory(source_id: str, pdf: Path, network: str, report_year: int) -> pd.DataFrame:
    """One row per table caption printed on a page (contents-list lines are skipped)."""
    import fitz
    rows = []
    with fitz.open(pdf) as doc:
        for i, page in enumerate(doc, start=1):
            text = page.get_text()
            for line in caption_lines(text):
                c = parse_caption(line)
                if c:
                    rows.append({"source_id": source_id, "network": network, "report_year": report_year,
                                 "pdf_page": i, **c, "has_counts": _has_counts(text, network)})
    return pd.DataFrame(rows, columns=COLUMNS)


def resistant_count_layout(caption: str) -> bool:
    """AMRSN 2017 tables print resistant/tested (%R), not susceptible/tested (%S): the AMRSN cell parser must not read
    them. Such tables are recorded but not used in G2 or G5 (different metric)."""
    return bool(re.match(r"^Table\s+[\d.]+\s*[:.]?\s*Resistance\s+(percentages|pattern)", str(caption), re.I))
