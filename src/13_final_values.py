"""Apply the resolved second read to the extraction: outputs/values_final.csv (input to G2 and G3).

Run: python -I src/13_final_values.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.final import build_final, table_templates  # noqa: E402

out = REPO_ROOT / "outputs"
vals = pd.read_csv(out / "values_all.csv", dtype=str, keep_default_na=False)
res = pd.read_csv(out / "reads_resolved.csv", dtype=str, keep_default_na=False).replace({"": None})
inv = pd.read_csv(REPO_ROOT / "data" / "table_inventory.csv", dtype=str, keep_default_na=False)
tmpl = table_templates(vals, res, inv)   # image-only tables (AMRSN 2018)
final = build_final(pd.concat([vals, tmpl], ignore_index=True) if len(tmpl) else vals, res)
final = final[final["status"] != "template"]
final.to_csv(out / "values_final.csv", index=False)
print(final["read_resolution"].value_counts().to_string())
print(len(vals), "->", len(final), "rows")
