# Second read, Phase 2 (one page per call; model claude-opus-5-5)

Repository root: `D:/AI Book and Content Writer/One_Health_Nutrition_AMR_Manuscript/nexus_studies/code/india-human-amr-networks-harmonisation`

1. Open `outputs/second_read_manifest.csv` and take ONLY the row number you were given (row 1 = first data row
   after the header). It names `source_id`, `pdf_page`, `tables` (table numbers separated by "|") and `image`.
2. View the image with the Read tool. Do not open the PDF, any text extract, any other CSV, or any other file.
3. Transcribe every listed table on that page into `data_local/second_read/out/<source_id>_p<pdf_page>.csv`
   (pdf_page as written in the manifest), columns exactly:
   `source_id,pdf_page,table_no,row_label,column_label,cell_raw`
4. Rules (as `docs/SECOND_READ_PROMPT.md`): one row per body cell (every antibiotic row x every column group);
   row_label = antibiotic name as printed (join a name broken over two lines); column_label = column group as
   printed, shortened only: "Pus Aspirate" -> PA, "Other Sterile Body Fluids" -> OSBF, combined groups with "+" and no
   spaces (e.g. "Blood+PA+OSBF", "PA+OSBF"), "Staphylococcus aureus"/"S. aureus" -> S. aureus, years -> "Year-2017";
   otherwise the header word (Blood, Urine, OPD, Ward, ICU, Total, MSSA, MRSA, CoNS, organism names as printed).
   cell_raw = everything printed in the cell (for a group with sub-columns, all of them in reading order: e.g.
   "Number tested | Number resistant | %R" -> "3,650 2,319 64"), single spaces, exactly as printed (brackets, %, /,
   *, commas, decimals, dashes). X as printed; empty if blank. No inference, no arithmetic, no correction; "?" for
   an unreadable character. Quote every field.
5. If a listed table continues onto the next page, transcribe only what is on this page.
6. Reply with one line: rows written per table.
