"""Word-position extraction of one table (design section 3: the PDF text order scrambles both networks' tables).

Columns come from header anchor words (Blood, PA, OSBF, Urine, OPD, Ward, ICU, Year-2017, ...); each word below the
header is assigned to the nearest anchor by its x-centre. Rows come from the label column (words whose centre lies left of
the first column band); a label ending in "-" continues on the next line ("Piperacillin-" + "tazobactam"). The table's lower
edge is the bounding box PyMuPDF's table finder gives for the table below the caption, so footnotes are excluded.
Every cell is kept, with its raw text, and parsed by hnet.cells.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from hnet.cells import label_has_values, parse_amrsn, parse_narsnet

ANCHOR = re.compile(r"^(Blood|PA|OSBF|Urine|Stool|CSF|Pus|Other|OPD|Ward|ICU|Total|Year-?\d{4}|MSSA|MRSA|CoNS|aureus)$",
                    re.I)
# header words that stand for a longer group name ("Pus Aspirate", "Other Sterile Body Fluids", "S. aureus")
LABEL_MAP = {"pus": "PA", "other": "OSBF", "aureus": "S. aureus"}
VALUE_WORD = re.compile(r"^\*?\d+(?:/\d*)?$|^X$")
COLUMNS = ["source_id", "pdf_page", "table_no", "row_label", "column_label", "cell_raw", "status", "flag"]


def _lines(words: list, tol: float = 3.0) -> list[list]:
    """Group words into lines by vertical centre."""
    out: list[list] = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [sorted(ws, key=lambda w: w[0]) for _, ws in out]


def _caption_y(words: list, table_no: str) -> float:
    for line in _lines(words):
        text = " ".join(w[4] for w in line)
        if re.match(r"^Table\s+" + re.escape(table_no) + r"(?:\s*[:.\-–—]|\s|$)", text):
            return max(w[3] for w in line)
    raise ValueError(f"caption 'Table {table_no}' not found on page")


_GROUP_NAMES = [(r"pus\s+aspirates?", "PA"), (r"other\s+sterile\s+body\s+fluids?", "OSBF"),
                (r"blood\s+cultures?", "Blood")]


def _group_label(words: list) -> str:
    text = " ".join(w[4] for w in sorted(words, key=lambda w: (round(w[1]), w[0])))
    text = re.sub(r"\(\s*N\s*=\s*[\d,]+\s*\)", " ", text, flags=re.I)
    for pat, short in _GROUP_NAMES:
        text = re.sub(pat, short, text, flags=re.I)
    text = re.sub(r"\s*\+\s*", "+", re.sub(r"\s+", " ", text)).strip(" ,")
    return text


def _subheader_groups(head_words: list, head_lines: list):
    """NARS-Net column groups from the repeated sub-header ("Number tested | Number Resistant | %R", or
    "Number Tested | (%R) | 95% CI"): one group per %R word, spanning from the previous group's end to the end of
    this group's last sub-column; its label is the header text above that span. None if fewer than two groups."""
    pr = sorted([w for w in head_words if re.match(r"^\(?%R\)?$", w[4])], key=lambda w: w[0])
    if len(pr) < 2:
        return None
    ci = sorted([w for w in head_words if w[4].upper() == "CI"], key=lambda w: w[0])
    ends = []
    for w in pr:
        after = [c for c in ci if c[0] > w[2] and (not ends or c[0] > ends[-1])]
        nxt = [p for p in pr if p[0] > w[2]]
        end = after[0][2] if after and (not nxt or after[0][0] < nxt[0][0]) else w[2]
        ends.append(end)
    sub_top = min(w[1] for w in head_words if re.match(r"^(Number|\(?%R\)?)$", w[4]))
    numbers = sorted(w[0] for w in head_words if w[4] == "Number")
    groups, lo = [], None
    for i, end in enumerate(ends):
        left = lo if lo is not None else (numbers[0] if numbers else pr[0][0]) - 4
        nxt_start = [x for x in numbers if x > end]
        # data columns are wider than their header words: the boundary sits midway to the next group's first
        # sub-header word; the last group is open to the right
        right = (end + nxt_start[0]) / 2 if nxt_start and i + 1 < len(ends) else float("inf")
        above = [w for w in head_words if w[3] <= sub_top + 1 and left - 2 <= (w[0] + w[2]) / 2 <= min(right, 1e6)
                 and not re.match(r"^(Antibiotic|Antimicrobials?|tested|Tested)$", w[4])]
        groups.append((left, right, _group_label(above)))
        lo = right
    if groups and groups[-1][1] == float("inf"):  # the last group: open to the right, bounded generously
        lo_last = groups[-1][0]
        groups[-1] = (lo_last, lo_last + 2 * (ends[-1] - lo_last) + 1, groups[-1][2])
    return groups


def amrsn_order(raw: str) -> str:
    """AMRSN cells whose percent line sits above the count line in the text layer read "(55) 367/698": put the
    bracketed percent after the counts, as printed on the page."""
    m = re.match(r"^\s*(\([^)]*\))\s+(.+/.+)$", raw)
    return f"{m.group(2).strip()} {m.group(1)}" if m else raw


def extract_table(pdf: Path, pdf_page: int, table_no: str, network: str, source_id: str | None = None,
                  anchors: list[str] | None = None) -> pd.DataFrame:
    import fitz
    with fitz.open(pdf) as doc:
        page = doc[pdf_page - 1]
        words = [w[:5] for w in page.get_text("words")]
        top = _caption_y(words, table_no)
        tables = [t for t in page.find_tables().tables if t.bbox[3] > top]
        table = min(tables, key=lambda t: abs(t.bbox[1] - top)) if tables else None
        bottom = table.bbox[3] + 1 if table else page.rect.y1
        # row bands from the drawn grid when it separates rows (AMRSN); NARS-Net grids collapse rows into one
        bands = [r.bbox for r in table.rows] if table is not None and len(table.rows) >= 3 else []
    region = [w for w in words if top < (w[1] + w[3]) / 2 < bottom]
    pattern = re.compile("^(" + "|".join(map(re.escape, anchors)) + ")$", re.I) if anchors else ANCHOR
    lines = _lines(region)
    # header: lines before the first line that holds a value word to the right of a label
    first_data = next(i for i, ln in enumerate(lines) if any(VALUE_WORD.match(w[4]) for w in ln[1:]))
    head_words = [w for ln in lines[:first_data] for w in ln]
    merged = []  # "Year-" + "2017" split over two words
    for w in sorted(head_words, key=lambda w: (round(w[1]), w[0])):
        if merged and merged[-1][4].endswith("-") and re.match(r"^\d{4}$", w[4]) and abs(merged[-1][1] - w[1]) < 3:
            p = merged.pop()
            w = (p[0], p[1], w[2], w[3], p[4] + w[4])
        merged.append(w)
    groups = _subheader_groups(merged, lines[:first_data]) if network == "narsnet" and not anchors else None
    from_subheader = bool(groups)
    anchor_words = [w for w in merged if pattern.match(w[4])]
    if groups:
        anchor_words = [(lo, 0, hi, 0, lab) for lo, hi, lab in groups]
    if not anchor_words:
        raise ValueError(f"no column anchors found for Table {table_no}")
    # the column-header line is the line with most anchors (a wrapped caption such as "... across OPD, Ward and
    # ICU" also contains anchor words); most distinct anchors first ("Year-2017 ... Year-2023" beats seven
    # "Total" words beneath them), then most anchors, then the lower line
    if not groups:
        anchor_lines = _lines(anchor_words, tol=8.0)  # a two-line label ("Pus Aspirate" / "(N=6434)") sits higher
        anchor_words = max(anchor_lines,
                           key=lambda ln: (len({w[4].lower() for w in ln}), len(ln), min(w[1] for w in ln)))
    # centre each column on its whole header group ("Blood (N=5,278)", "Pus Aspirate (N=11,340)"): the anchor word
    # plus the following words on its line up to the next anchor
    if groups:
        centres = [((lo + hi) / 2, lab) for lo, hi, lab in groups]
    else:
        yc_a = sum((w[1] + w[3]) / 2 for w in anchor_words) / len(anchor_words)
        line_words = sorted([w for w in head_words if abs((w[1] + w[3]) / 2 - yc_a) <= 8], key=lambda w: w[0])
        starts = sorted(w[0] for w in anchor_words)
        centres, edges = [], []
        for w in sorted(anchor_words, key=lambda w: w[0]):
            nxt = min([s for s in starts if s > w[0]], default=float("inf"))
            right = max([v[2] for v in line_words if w[0] <= v[0] < nxt] + [w[2]])
            centres.append(((w[0] + right) / 2, w[4]))
            edges.append((w[0], right))
        if len(edges) > 1:
            # column borders lie midway between neighbouring header labels (labels are centred over their columns)
            cuts = [(edges[i][1] + edges[i + 1][0]) / 2 for i in range(len(edges) - 1)]
            half_first = cuts[0] - centres[0][0]
            bounds = [centres[0][0] - half_first] + cuts + [cuts[-1] + 2 * (centres[-1][0] - cuts[-1])]
            groups = [(bounds[i], bounds[i + 1], centres[i][1]) for i in range(len(centres))]
    labels = [c[1] if from_subheader else LABEL_MAP.get(c[1].lower(), c[1]) for c in centres]
    xs = [c[0] for c in centres]
    half = (xs[1] - xs[0]) / 2 if len(xs) > 1 else 80.0
    left_edge = xs[0] - half
    # rows: grid bands when the table draws row borders, else label lines ("Piperacillin-" + "tazobactam")
    data_top = min((w[1] + w[3]) / 2 for w in lines[first_data]) - 1
    rows: list[dict] = []
    data_words = [w for w in region if (w[1] + w[3]) / 2 > data_top]
    by_band: dict[int, list] = {}
    for w in data_words:  # each word in exactly one band: the band whose span holds its centre, else the nearest
        yc = (w[1] + w[3]) / 2
        if bands:
            k = min(range(len(bands)), key=lambda i: 0 if bands[i][1] <= yc <= bands[i][3]
                    else min(abs(yc - bands[i][1]), abs(yc - bands[i][3])))
            by_band.setdefault(k, []).append(w)
    # a band is a real row only if its values sit on at most 3 text lines (AMRSN: count + percent); NARS-Net grids
    # put a whole column of rows in one band, so they fall back to label lines
    if bands and by_band and max(len(_lines([w for w in ws if (w[0] + w[2]) / 2 >= left_edge]))
                                 for ws in by_band.values()) <= 3:
        for k in sorted(by_band):
            ws = by_band[k]
            lab = sorted([w for w in ws if (w[0] + w[2]) / 2 < left_edge], key=lambda w: (round(w[1]), w[0]))
            rest = [w for w in ws if (w[0] + w[2]) / 2 >= left_edge]
            label = "".join(w[4] if i == 0 or lab[i - 1][4].endswith("-") else " " + w[4] for i, w in enumerate(lab))
            if label.strip() and rest:
                rows.append({"label": label.strip(), "words": rest})
    else:
        for ln in lines[first_data:]:
            lab = [w for w in ln if (w[0] + w[2]) / 2 < left_edge]
            rest = [w for w in ln if (w[0] + w[2]) / 2 >= left_edge]
            lab_text = " ".join(w[4] for w in lab).strip()
            if lab_text and rows and rows[-1]["label"].endswith("-"):
                rows[-1]["label"] += lab_text
            elif lab_text:
                rows.append({"label": lab_text, "words": []})
            if rows:
                rows[-1]["words"].extend(rest)
    parse = parse_amrsn if network == "amrsn" else parse_narsnet
    out = []
    for r in rows:
        cells: dict[str, list] = {lab: [] for lab in labels}
        for w in r["words"]:
            xc = (w[0] + w[2]) / 2
            inside = [i for i, (lo, hi, _) in enumerate(groups or []) if lo <= xc < hi]
            k = inside[0] if inside else min(range(len(xs)), key=lambda i: abs(xs[i] - xc))
            cells[labels[k]].append(w)
        for lab in labels:
            ws = sorted(cells[lab], key=lambda w: (round((w[1] + w[3]) / 2), w[0]))
            raw = " ".join(w[4] for w in ws)
            if network == "amrsn":
                raw = amrsn_order(raw)
            p = parse(raw)
            if label_has_values(r["label"]):
                p["flag"] = "; ".join(x for x in (p["flag"], "extraction: row label holds value tokens") if x)
            out.append({"source_id": source_id or Path(pdf).stem, "pdf_page": pdf_page, "table_no": table_no,
                        "row_label": r["label"], "column_label": lab, "cell_raw": raw, "status": p["status"],
                        "flag": p["flag"], **{k: v for k, v in p.items() if k not in ("status", "flag")}})
    return pd.DataFrame(out) if out else pd.DataFrame(columns=COLUMNS)
