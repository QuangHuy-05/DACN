"""A18: coverage-priority variants of the T2 new -> old systems (report 55, directions H3, H4, H2).

* H3 ``coverage_operating_point``: drop-in for ``t2_reverse_v2.choose_operating_point`` that picks the grid point with
  the MOST answers among those whose risk (silent errors / answers) on the training rows is <= ``risk_max``; when no
  point qualifies, the point with the lowest risk (tie: more answers, then earlier).  The coverage floor is unused.
* H4 ``set_answer``: when a system abstains, the old wards the street really touches (length >= min_len inside each
  candidate polygon buffered by ``buffer`` m) form a set answer of size 2..k_max; one ward is never returned here
  (a singleton is a GEOM answer, already decided by the system), more than k_max is an abstention.
* H2 ``union_new_polygon``: a new ward without a usable P1 polygon gets the union of its old wards' polygons, only
  when every official edge into it is a whole merge ("Hợp nhất toàn bộ"), every old ward goes ONLY to this new ward,
  and every old ward has a polygon.  Split wards are never rebuilt this way.

Pure functions; nothing here reads gold labels.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

RULE_VERSION = "t2-a18-coverage-v1"

RISK_MAX = 0.10
SET_BUFFER_M = 50  # declared: A8 fixed point (absorbs GADM-OSM boundary offsets of a few tens of metres)
SET_MIN_LEN_M = 30.0
SET_K_MAX = 3
PURE_MERGE_FORM = "Hợp nhất toàn bộ"


def coverage_operating_point(answered: np.ndarray, silent: np.ndarray, n: int, floor: float,
                             risk_max: float = RISK_MAX) -> int:
    answered = np.asarray(answered, dtype=float)
    silent = np.asarray(silent, dtype=float)
    risk = np.where(answered > 0, silent / np.maximum(answered, 1), np.inf)
    ok = np.flatnonzero((answered > 0) & (risk <= risk_max + 1e-12))
    if len(ok):
        order = sorted(ok, key=lambda i: (-answered[i], silent[i], i))
        return int(order[0])
    order = sorted(range(len(answered)), key=lambda i: (risk[i], -answered[i], i))
    return int(order[0])


def make_selector(risk_max: float):
    def select(answered, silent, n, floor):
        return coverage_operating_point(answered, silent, n, floor, risk_max)
    select.risk_max = risk_max
    return select


def set_answer(touched_keys, k_max: int = SET_K_MAX) -> tuple | None:
    """Sorted tuple of 2..k_max touched old-ward keys, else None."""
    if not touched_keys:
        return None
    keys = tuple(sorted(touched_keys))
    return keys if 2 <= len(keys) <= k_max else None


def union_new_polygon(code: str, cand_keys, cand_polys: dict, edges) -> tuple[object | None, str]:
    """(polygon, reason): union of the old polygons of a pure-merge new ward, or (None, why not)."""
    of_code = [e for e in edges if e.new_ward_code == code]
    if not of_code:
        return None, "NO_EDGES"
    if any(e.merge_form != PURE_MERGE_FORM for e in of_code):
        return None, "NOT_PURE_MERGE"
    targets = defaultdict(set)
    for e in edges:
        targets[e.old_key].add(e.new_ward_code)
    if any(targets[k] != {code} for k in cand_keys):
        return None, "OLD_WARD_SPLIT_ACROSS_NEW_WARDS"
    if any(cand_polys.get(k) is None for k in cand_keys):
        return None, "OLD_POLYGON_MISSING"
    import shapely

    return shapely.union_all([cand_polys[k] for k in cand_keys]), "UNION_OK"


def set_metrics(rows) -> dict:
    """rows: dicts with answered, correct, set_size (0 = no set), set_hit (bool)."""
    n = len(rows)
    single = sum(r["answered"] for r in rows)
    correct = sum(r["correct"] for r in rows)
    sets = [r for r in rows if not r["answered"] and r["set_size"]]
    hits = sum(r["set_hit"] for r in sets)
    return {"rows": n, "single": single, "single_correct": correct, "set_rows": len(sets), "set_hits": hits,
            "mean_set_size": round(float(np.mean([r["set_size"] for r in sets])), 3) if sets else None,
            "informative_coverage": round((single + len(sets)) / n, 4) if n else None,
            "informative_correct_rate": round((correct + hits) / (single + len(sets)), 4) if single + len(sets) else None}
