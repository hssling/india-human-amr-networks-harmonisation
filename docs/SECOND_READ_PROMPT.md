# Second read: prompt (pinned model Claude Opus, `claude-opus-5-5`; one page per call)

You are transcribing one table from a page image of a published surveillance report. Do not use any other source,
and do not open the PDF or any other file except the image named below.

Image: `{image_path}` (report `{source_id}`, PDF page `{pdf_page}`). Table: `Table {table_no}` on that page.

Write a CSV file to `{out_path}` with exactly these columns:

`source_id,pdf_page,table_no,row_label,column_label,cell_raw`

Rules:
1. One row per cell of the table body: every antibiotic row x every column group.
2. `row_label`: the antibiotic name exactly as printed (join a name broken over two lines, e.g. "Piperacillin-" +
   "tazobactam" -> "Piperacillin-tazobactam").
3. `column_label`: the column group as printed in the header, shortened only as follows: "Pus Aspirate" -> PA,
   "Other Sterile Body Fluids" -> OSBF, "Staphylococcus aureus"/"S. aureus" -> S. aureus; years as "Year-2017";
   otherwise the header word as printed (Blood, Urine, OPD, Ward, ICU, Total, MSSA, MRSA, CoNS).
4. `cell_raw`: everything printed in that cell, in reading order, separated by single spaces, exactly as printed
   (keep brackets, %, /, *, decimals, and dashes in confidence intervals). Write `X` if the cell shows X; leave it
   empty if the cell is blank.
5. No inference, no arithmetic, no correction of apparent errors. If a character is unreadable, write `?` in its
   place.
6. Quote every field.

Reply with one line: the number of rows written.
