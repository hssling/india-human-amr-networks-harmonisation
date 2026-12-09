"""Whether a design-crosswalk value is a statement (Table 1 'reports stating it').

A value counts only if the report states the item itself: hedged values ("rule not stated", "system not named",
"general rule not stated") record what the report mentions around a missing statement. The breakpoint row counts a
whole-report standard *and edition*; an edition cited for one organism group only does not count.
"""
from __future__ import annotations

HEDGES = ("not stated", "not named")


def is_stated(dimension: str, value: str) -> bool:
    # "(method not stated)" hedges a detail of intervals that are published, not the item itself
    v = str(value).strip().lower().replace("(method not stated)", "").strip()
    if not v or any(h in v for h in HEDGES):
        return False
    if dimension == "breakpoint_standard":
        return "edition" in v and " only" not in v
    return True
