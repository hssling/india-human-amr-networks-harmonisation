# Adjudication of image-resolved cells (builder re-read, plan section 5; model claude-opus-5-5)

Repository root: `D:/AI Book and Content Writer/One_Health_Nutrition_AMR_Manuscript/nexus_studies/code/india-human-amr-networks-harmonisation`

1. Open `outputs/adjudication_pages.csv` and take ONLY the row number you were given (row 1 = first data row). It
   names `source_id`, `pdf_page` and `image`.
2. Open `outputs/adjudication_cells.csv` and keep only the rows with that `source_id` and `pdf_page`. Each row is one
   table cell (`table_no`, `antibiotic`, `column`) with two candidate readings: `script` and `image_read`.
3. View the image with the Read tool. Do not open the PDF or any other file.
4. For each cell, look at the cell on the page and write what is printed there. Then judge which candidate matches
   the page: `script`, `image_read`, `both` (identical apart from spacing), or `neither`.
5. Write `data_local/second_read/adjudication/<source_id>_p<pdf_page>.csv` with columns exactly:
   `source_id,pdf_page,table_no,antibiotic,column,printed,verdict`
   (`printed` = the cell exactly as printed, single spaces; quote every field). No inference or correction.
6. Reply with one line: counts of each verdict.
