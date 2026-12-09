"""The author's check (plan section 5): a seeded random 10% of analysed cells, capped at 300, plus every unresolved
disagreement between the two reads."""
from __future__ import annotations

import pandas as pd

SEED = 20261209


def author_sample(cells: pd.DataFrame, seed: int = SEED, frac: float = 0.10, cap: int = 300) -> pd.DataFrame:
    """cells: columns cell_id (unique) and unresolved (bool). Returns the selected rows with a `reason` column."""
    unresolved = cells[cells["unresolved"].astype(bool)].assign(reason="unresolved disagreement")
    pool = cells[~cells["unresolved"].astype(bool)]
    k = min(cap, round(frac * len(cells)))
    k = min(k, len(pool))
    rnd = pool.sample(n=k, random_state=seed).assign(reason="random 10%")
    return pd.concat([unresolved, rnd], ignore_index=True)
