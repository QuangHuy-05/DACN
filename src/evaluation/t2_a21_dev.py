"""A21: pooled development-set selection and five no-download layers for T2 new -> old (report 61, plan of report 60).

Pure functions; nothing here reads gold labels or files.

* ``cluster_folds``: deterministic K-fold assignment by cluster (new ward code), shared by every selection.
* ``geometry_confirms``: X2 guard; a street answer stands only when the street geometry touches the answered old ward.
* ``shrink_set``: X3; keep the touched old wards whose share of the street length is >= tau (conformal-style score
  1 - share), sets of size 1..k_max after shrinking.
* ``choose_tau``: largest tau whose hit rate on the calibration rows is >= the target.
* ``rank_set``: X4; order the members of a set answer (length share, then the DEFAULT-MAIN prior).
* ``bare_place_name`` / ``match_places`` / ``locate_feature``: X1; locate named hamlets, residential areas and
  industrial parks taken from OSM and map them onto the candidate old polygons.
"""

from __future__ import annotations

import random
import re
from typing import Iterable, Sequence

RULE_VERSION = "t2-a21-dev-v1"

K_FOLDS = 5
FOLD_SEED = 20261110
RISK_MAX = 0.10
SET_HIT_TARGET = 0.95
TAU_GRID = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40)
SET_K_INITIAL = 6  # X3b: touched sets up to 6 wards may be shrunk to <= SET_K_MAX
SET_K_MAX = 3

# X1: OSM named features (cutoff view) and the rule mapping them onto old wards
PLACE_NODE_VALUES = ("hamlet", "village", "isolated_dwelling", "neighbourhood", "quarter", "suburb", "locality")
AREA_LANDUSE_VALUES = ("residential", "industrial", "commercial", "retail")
PLACE_TYPE_WORDS = (
    "thôn", "xóm", "ấp", "bản", "buôn", "làng", "sóc", "khóm", "khối", "tổ dân phố", "tdp", "khu phố", "kp",
    "khu đô thị mới", "khu đô thị", "kđt", "khu công nghiệp", "kcn", "cụm công nghiệp", "ccn", "khu chế xuất", "kcx",
    "khu dân cư", "kdc", "khu nhà ở", "khu tái định cư", "khu", "làng nghề",
)
PLACE_MIN_CHARS = 4
NEAR_NEW_WARD_DEG = 0.001  # about 100 m: feature must touch the (buffered) new ward named in the address
SINGLE_AREA_SHARE = 0.90
SET_AREA_SHARE = 0.10

_W = r"[\wÀ-ỹ]"
_TYPE_RE = re.compile(rf"^(?:{'|'.join(re.escape(w) for w in sorted(PLACE_TYPE_WORDS, key=len, reverse=True))})(?!{_W})\s*")


def cluster_folds(clusters: Iterable[str], k: int = K_FOLDS, seed: int = FOLD_SEED) -> dict[str, int]:
    """Cluster -> fold in 0..k-1: clusters sorted, shuffled with a fixed seed, dealt round-robin."""
    uniq = sorted(set(clusters))
    random.Random(seed).shuffle(uniq)
    return {c: i % k for i, c in enumerate(uniq)}


def touched_from_lengths(lengths: dict | None, min_len: float) -> list:
    """Keys whose street length (m) inside the candidate polygon is >= min_len; None when geometry is not measurable."""
    if lengths is None:
        return None
    return sorted(k for k, v in lengths.items() if v >= min_len)


def geometry_confirms(answer_key, lengths: dict | None, min_len: float) -> bool:
    """X2: the answered old ward must be touched by the street (geometry measurable and length >= min_len)."""
    touched = touched_from_lengths(lengths, min_len)
    return bool(touched) and answer_key in touched


def shrink_set(lengths: dict | None, min_len: float, tau: float, k_initial: int, k_max: int = SET_K_MAX):
    """X3: touched wards (<= k_initial of them) whose share of the touched street length is >= tau.

    Returns a sorted tuple of 1..k_max keys, or None (not measurable, nothing touched, too many before or after).
    The share is the length inside the ward over the summed length of the touched wards.
    """
    touched = touched_from_lengths(lengths, min_len)
    if not touched or len(touched) < 2 or len(touched) > k_initial:
        return None
    total = sum(lengths[k] for k in touched)
    if total <= 0:
        return None
    kept = tuple(sorted(k for k in touched if lengths[k] / total >= tau - 1e-12))
    return kept if 1 <= len(kept) <= k_max else None


def choose_tau(rows: Sequence[dict], taus: Sequence[float] = TAU_GRID, target: float = SET_HIT_TARGET,
               min_len: float = 30.0, k_initial: int = SET_K_MAX) -> float:
    """Largest tau with hit rate >= target on ``rows`` (dicts with 'lengths', 'gold'); 0.0 when none qualifies."""
    best = 0.0
    for tau in sorted(taus):
        sets = [(shrink_set(r["lengths"], min_len, tau, k_initial), r["gold"]) for r in rows]
        sets = [(s, g) for s, g in sets if s]
        if not sets:
            continue
        hit = sum(g in s for s, g in sets) / len(sets)
        if hit >= target:
            best = tau
    return best


def rank_set(members: Sequence, lengths: dict | None, main_key=None, mode: str = "length") -> list:
    """X4: members ordered by street length share (mode 'length'), or with the DEFAULT-MAIN ward first ('main')."""
    lengths = lengths or {}
    by_len = sorted(members, key=lambda k: (-lengths.get(k, 0.0), str(k)))
    if mode == "length":
        return by_len
    if mode == "main":
        return ([main_key] if main_key in members else []) + [k for k in by_len if k != main_key]
    raise ValueError(f"unknown mode {mode!r}")


def bare_place_name(name: str) -> str:
    """Lower-cased name with one leading type word dropped ('Thôn Lãng Xuyên' -> 'lãng xuyên', 'KCN Tân Tạo' -> 'tân tạo')."""
    text = " ".join(str(name or "").lower().split())
    return _TYPE_RE.sub("", text, count=1).strip(" -–,.")


def usable_place_name(bare: str) -> bool:
    return len(bare) >= PLACE_MIN_CHARS and not bare.replace(" ", "").isdigit()


def name_in_head(head: str, bare: str) -> bool:
    text = " ".join(str(head or "").lower().split())
    return bool(re.search(rf"(?<!{_W}){re.escape(bare)}(?!{_W})", text))


def match_places(head: str, features: Sequence[dict]) -> list[dict]:
    """Features (dicts with 'bare') whose bare name appears as a whole phrase in the head; longest names first,
    and a name contained in a longer matched name is dropped ('an' inside 'an cựu')."""
    hits = [f for f in features if usable_place_name(f["bare"]) and name_in_head(head, f["bare"])]
    hits.sort(key=lambda f: -len(f["bare"]))
    kept, names = [], []
    for f in hits:
        if any(f["bare"] != n and re.search(rf"(?<!{_W}){re.escape(f['bare'])}(?!{_W})", n) for n in names):
            continue
        kept.append(f)
        names.append(f["bare"])
    return kept


def locate_feature(geom, cand_polys: dict) -> tuple[str, tuple]:
    """Map one feature onto the candidate old polygons.

    Point: the candidate polygons containing it (one -> SINGLE).  Area: share of the feature area inside each
    candidate; one share >= SINGLE_AREA_SHARE -> SINGLE, else the candidates with share >= SET_AREA_SHARE.
    Returns (status, keys) with status SINGLE / SET / NONE / NO_POLYGONS.
    """
    polys = {k: g for k, g in cand_polys.items() if g is not None}
    if not polys:
        return "NO_POLYGONS", ()
    if geom.geom_type == "Point":
        inside = tuple(sorted(k for k, g in polys.items() if g.covers(geom)))
        if len(inside) == 1:
            return "SINGLE", inside
        return ("SET", inside) if inside else ("NONE", ())
    area = geom.area
    if area <= 0:
        return locate_feature(geom.representative_point(), cand_polys)
    shares = {k: g.intersection(geom).area / area for k, g in polys.items()}
    top = max(shares, key=shares.get)
    if shares[top] >= SINGLE_AREA_SHARE:
        return "SINGLE", (top,)
    keys = tuple(sorted(k for k, s in shares.items() if s >= SET_AREA_SHARE))
    return ("SET", keys) if keys else ("NONE", ())


def combine_locations(located: Sequence[tuple[str, tuple]], k_max: int = SET_K_MAX) -> tuple[str, tuple]:
    """Union of the old wards of every matched feature: one ward -> SINGLE, 2..k_max -> SET, else NONE."""
    keys = sorted({k for status, ks in located if status in ("SINGLE", "SET") for k in ks})
    if len(keys) == 1:
        return "SINGLE", tuple(keys)
    if 2 <= len(keys) <= k_max:
        return "SET", tuple(keys)
    return "NONE", ()
