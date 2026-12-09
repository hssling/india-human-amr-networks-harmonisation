"""The author's check workbook (plan section 5): seeded random 10% of analysed cells, capped at 300, plus every
unresolved disagreement (none after adjudication). Refuses to overwrite a workbook the author has started.

Run: python -I src/14_author_workbook.py        -> data_local/author/author_check.xlsx
     python -I src/14_author_workbook.py --add  -> data_local/author/author_check_add.xlsx: the same check (seed
     20261210) on the pages first analysed after release v1.0.0 (DEV-11), leaving the completed first check untouched.
"""
import io
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402
from openpyxl import load_workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.author import author_sample  # noqa: E402
from hnet.xlsafe import guard_author_file, safe_frame  # noqa: E402

ADD = "--add" in sys.argv
OUT = REPO_ROOT / "data_local" / "author" / ("author_check_add.xlsx" if ADD else "author_check.xlsx")
SEED = 20261210 if ADD else 20261209
AUTHOR_COLS = ["VALUE_ON_PAGE", "MATCH_Y_N", "NOTE"]

STEPS = [
    "HOW TO CHECK (about 70 cells; roughly 20-30 minutes)" if ADD else "HOW TO CHECK (about 300 cells; roughly 1-2 hours)",
    "",
    "1. Go to the sheet 'Cells'. Each row is one table cell that the study extracted from a published report.",
    "2. Open the page: click the link in column 'page_image' (a picture of the exact PDF page, 200 dpi) or the link "
    "in 'pdf_file' and go to the page number in 'pdf_page' (the PDF viewer's page box, not the number printed on "
    "the page).",
    "3. On that page find the table in 'table_no', then the row in 'row_label' (antibiotic) and the column in "
    "'column_label' (specimen, location such as OPD/Ward/ICU/Total, or year).",
    "4. Compare what is printed in that cell with 'value_extracted'.",
    "   - AMRSN cells look like 'susceptible / tested (percent)', e.g. '599 / 1146 (52.3)'.",
    "   - NARS-Net cells look like 'tested (percent resistant) CI', e.g. '2278 (86) 85.0-87.8', or "
    "'tested resistant %R', e.g. '3,650 2,319 64', or 'tested %R%', e.g. '3962 69%'.",
    "   - 'X', 'x' or a blank cell means not tested.",
    "   - AMRSN 2018 pages are pictures inside the PDF (no selectable text): compare by eye.",
    "5. In 'MATCH_Y_N' type Y if every number matches (spacing does not matter), N if anything differs.",
    "6. If N, type in 'VALUE_ON_PAGE' exactly what is printed in the cell. Leave it empty when Y.",
    "7. 'NOTE' is optional (e.g. 'cell is shaded', 'page prints a typo').",
    "8. Do not edit any other column, add rows or re-sort. Save the file in the same place with the same name.",
    "9. Reply in the chat 'workbook done'. The agreement statistics and any corrections are applied by script.",
    "",
    "Columns you fill: VALUE_ON_PAGE, MATCH_Y_N, NOTE (yellow). Everything else is read-only.",
]


def main() -> int:
    guard_author_file(OUT, "Cells", AUTHOR_COLS)
    out = REPO_ROOT / "outputs"
    v = pd.read_csv(out / "values_final.csv", dtype=str, keep_default_na=False)
    pages = pd.read_csv(out / "analysed_pages.csv", dtype=str)
    key = set(zip(pages["source_id"], pages["pdf_page"]))
    if ADD:
        v1 = pd.read_csv(io.StringIO(subprocess.check_output(["git", "show", "v1.0.0:outputs/analysed_pages.csv"],
                                                             cwd=REPO_ROOT, text=True)), dtype=str)
        key -= set(zip(v1["source_id"], v1["pdf_page"]))
    pool = v[[(s, p) in key for s, p in zip(v["source_id"], v["pdf_page"])]]
    pool = pool[(pool["status"] == "value") & (pool["organism"] != "") & (pool["antibiotic"] != "")].copy()
    pool = pool.reset_index(drop=True)
    pool["cell_id"] = [f"C{i:05d}" for i in range(len(pool))]
    pool["unresolved"] = False
    pick = author_sample(pool[["cell_id", "unresolved"]], seed=SEED)
    s = pool.merge(pick[["cell_id", "reason"]], on="cell_id").sort_values(["source_id", "pdf_page", "table_no"])
    reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", dtype=str, keep_default_na=False).set_index("source_id")
    s["pdf_file"] = [str((REPO_ROOT / reg.loc[x, "local_file"]).resolve()) for x in s["source_id"]]
    s["page_image"] = [str((REPO_ROOT / "data_local" / "second_read" / "pages" / f"{x}_p{int(p):03d}.png").resolve())
                       for x, p in zip(s["source_id"], s["pdf_page"])]
    cols = ["cell_id", "reason", "network", "source_id", "pdf_page", "table_no", "row_label", "column_label",
            "value_extracted", "page_image", "pdf_file"]
    s = s.rename(columns={"cell_raw": "value_extracted"})[cols]
    for c in AUTHOR_COLS:
        s[c] = ""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
        pd.DataFrame({"Instructions": STEPS}).to_excel(xw, sheet_name="Instructions", index=False)
        safe_frame(s).to_excel(xw, sheet_name="Cells", index=False)
    wb = load_workbook(OUT)
    ws = wb["Cells"]
    head = [c.value for c in ws[1]]
    yellow = PatternFill("solid", fgColor="FFF2CC")
    for name in ("page_image", "pdf_file"):
        j = head.index(name) + 1
        for r in range(2, ws.max_row + 1):
            c = ws.cell(row=r, column=j)
            c.hyperlink = "file:///" + str(c.value).replace("\\", "/")
            c.font = Font(color="0563C1", underline="single")
    for name in AUTHOR_COLS:
        j = head.index(name) + 1
        for r in range(1, ws.max_row + 1):
            ws.cell(row=r, column=j).fill = yellow
    widths = {"cell_id": 9, "reason": 12, "network": 9, "source_id": 13, "pdf_page": 8, "table_no": 8,
              "row_label": 26, "column_label": 14, "value_extracted": 24, "page_image": 18, "pdf_file": 18,
              "VALUE_ON_PAGE": 24, "MATCH_Y_N": 11, "NOTE": 30}
    for j, name in enumerate(head, start=1):
        ws.column_dimensions[ws.cell(row=1, column=j).column_letter].width = widths.get(name, 12)
    ws.freeze_panes = "B2"
    wi = wb["Instructions"]
    wi.column_dimensions["A"].width = 130
    for row in wi.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True)
    wb.save(OUT)
    print(f"{OUT}: {len(s)} cells from {s[['source_id', 'pdf_page']].drop_duplicates().shape[0]} pages; pool {len(pool)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
