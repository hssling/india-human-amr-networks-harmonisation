"""Write data/sdg_values.csv (India, SDG 3.d.2: AMR_INFECT_ECOLI and AMR_INFECT_MRSA) from the archived GHO JSON.

Run: python -I src/02_gho_values.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402
from hnet.gho import parse_gho  # noqa: E402

SRC = {"AMR_INFECT_ECOLI": "gho_amr_infect_ecoli", "AMR_INFECT_MRSA": "gho_amr_infect_mrsa"}

frames = []
for ind, sid in SRC.items():
    payload = json.loads((REPO_ROOT / "data_raw" / "sources" / f"{sid}.json").read_text(encoding="utf-8"))
    frames.append(parse_gho(payload, ind).assign(source_id=sid))
out = pd.concat(frames, ignore_index=True)
out.to_csv(REPO_ROOT / "data" / "sdg_values.csv", index=False)
print(out[["indicator", "year", "value_text", "numeric_value"]].to_string(index=False))
