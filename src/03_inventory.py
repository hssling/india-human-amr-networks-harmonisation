"""Table inventory of every registered annual report and bulletin (structure only, no values).

Run: python -I src/03_inventory.py   -> data/table_inventory.csv
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.inventory import inventory  # noqa: E402

reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", dtype=str, keep_default_na=False)
reports = reg[reg["source_id"].str.match(r"^(narsnet|amrsn)(20\d\d|_bull_20\d\dh[12])$") & (reg["local_file"] != "")]
frames = []
for r in reports.itertuples():
    year = int(re.search(r"20\d\d", r.source_id).group(0))
    frames.append(inventory(r.source_id, REPO_ROOT / r.local_file, r.side, year))
inv = pd.concat(frames, ignore_index=True)
inv.to_csv(REPO_ROOT / "data" / "table_inventory.csv", index=False)
print(inv.groupby("source_id").size().to_string())
print(len(inv), "captions")
