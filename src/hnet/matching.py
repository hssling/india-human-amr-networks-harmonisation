"""Organism names and specimen groups: which cells of the two networks may be compared, and how.

An organism name not in data/organism_synonyms.csv raises KeyError (it is never silently dropped). A genus-level
group is never paired `direct` with a species (NARS-Net "Klebsiella species" vs AMRSN "K. pneumoniae").
"""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd

from hnet import REPO_ROOT


def _key(name: str) -> str:
    return re.sub(r"\s+", " ", str(name)).strip().lower()


@lru_cache(maxsize=None)
def _synonyms() -> dict[str, tuple[str, str, str]]:
    df = pd.read_csv(REPO_ROOT / "data" / "organism_synonyms.csv", dtype=str, keep_default_na=False)
    return {_key(r.raw): (r.canonical, r.level, r.genus) for r in df.itertuples()}


@lru_cache(maxsize=None)
def _specimens() -> dict[tuple[str, str], tuple[str, str]]:
    df = pd.read_csv(REPO_ROOT / "data" / "specimen_map.csv", dtype=str, keep_default_na=False)
    return {(_key(r.narsnet_group), _key(r.amrsn_group)): (r.matched_specimen, r.pair_type)
            for r in df.itertuples()}


def normalise_organism(name: str) -> str:
    return _synonyms()[_key(name)][0]


def organism_level(name: str) -> str:
    return _synonyms()[_key(name)][1]


def organism_pair_type(a: str, b: str) -> str | None:
    ca, la, ga = _synonyms()[_key(a)]
    cb, lb, gb = _synonyms()[_key(b)]
    if ca == cb and la == lb:
        return "direct"
    broad = {"genus", "group"}
    if ga == gb and "phenotype" not in (la, lb) and ((la in broad) != (lb in broad)):
        return "constructed"  # a genus-level or group column against a species of that genus
    return None


def pair_type(narsnet_group: str, amrsn_group: str) -> str | None:
    hit = _specimens().get((_key(narsnet_group), _key(amrsn_group)))
    return hit[1] if hit else None


def matched_specimen(narsnet_group: str, amrsn_group: str) -> str | None:
    hit = _specimens().get((_key(narsnet_group), _key(amrsn_group)))
    return hit[0] if hit else None


@lru_cache(maxsize=None)
def _antibiotics() -> dict[str, str]:
    df = pd.read_csv(REPO_ROOT / "data" / "antibiotic_synonyms.csv", dtype=str, keep_default_na=False)
    return {_key(r.raw): r.canonical for r in df.itertuples()}


def normalise_antibiotic(name: str) -> str:
    """Canonical antibiotic name (data/antibiotic_synonyms.csv); a trailing footnote mark is ignored. Ceftriaxone and
    cefotaxime stay separate. An unmapped name raises KeyError."""
    return _antibiotics()[_key(str(name).rstrip("*#† "))]
