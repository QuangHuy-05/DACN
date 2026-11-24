"""Pure helpers for Sprint 5 CV1 (PhoBERT-CRF street span in the T2 pipeline; 4-5 ward sets).

Outcomes are dicts {answered, key, set_keys, set_size, source} as frozen in S1 answers (JSON domain).
Gold is only used in `score_rows`, which receives rows already joined to labels after the answers were frozen.
"""
from __future__ import annotations

import math
from collections import Counter

from src.evaluation.s5_cv0_gates import evidence_set, narrows

BOOTSTRAP = 10000
SEED = 20261014
TARGETS = {"C1": 0.90, "C2": 0.95, "C3": 0.95, "C4_delta": 30, "C4_clusters": 10, "C5_drop": 0.01}


def single_key(outcome: dict):
    """Single ward key (answer, or a one-ward set); None otherwise."""
    if outcome["answered"]:
        return list(outcome["key"])
    if outcome["set_size"] == 1:
        return list(outcome["set_keys"][0])
    return None


def informative(outcome: dict) -> bool:
    return bool(outcome["answered"] or outcome["set_size"])


def h2_outcome(evidence: set) -> dict:
    """Set outcome of H2: evidence keys sorted, no single answer."""
    keys = sorted(list(k) for k in evidence)
    return {"answered": 0, "key": None, "set_keys": keys, "set_size": len(keys), "source": "H2_SET45"}


def h2_applies(evidence: set, candidate_count: int) -> bool:
    return narrows(evidence, candidate_count, 4, 5)


def narrowing_gain(candidate_count: int, size: int) -> float:
    """g = log2(K / size) for one row."""
    return math.log2(candidate_count / size)


def _rate(values: list) -> float | None:
    return sum(values) / len(values) if values else None


def _ci(units: list, clusters: list) -> dict | None:
    if not units:
        return None
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    return cluster_bootstrap_ci(lambda a: float(np.mean(a)), units, clusters, n_resamples=BOOTSTRAP, seed=SEED)


def accuracy(rows: list, system: str) -> dict:
    singles = [r for r in rows if single_key(r[system]) is not None]
    correct = sum(single_key(r[system]) == r["gold"] for r in singles)
    return {"single": len(singles), "correct": correct, "accuracy": _rate([single_key(r[system]) == r["gold"] for r in singles])}


def coverage(rows: list, system: str) -> dict:
    n = sum(informative(r[system]) for r in rows)
    return {"informative": n, "scored": len(rows), "coverage": n / len(rows) if rows else None}


def score_rows(rows: list, with_ci: bool = True) -> dict:
    """Row fields: dataset, cluster, gold, base, h1, final, h2 (bool), k.  h1/final are outcomes."""
    gain1 = [r for r in rows if not informative(r["base"]) and informative(r["h1"])]
    gain2 = [r for r in rows if r["h2"]]
    new_single = [r for r in gain1 if single_key(r["h1"]) is not None]
    new_set23 = [r for r in gain1 if r["h1"]["set_size"] >= 2]
    hit1 = [int(single_key(r["h1"]) == r["gold"]) for r in new_single]
    hit2 = [int(r["gold"] in r["h1"]["set_keys"]) for r in new_set23]
    hit3 = [int(r["gold"] in r["final"]["set_keys"]) for r in gain2]
    gs = [narrowing_gain(r["k"], r["final"]["set_size"]) for r in gain2]
    lost = [r for r in rows if informative(r["base"]) and not informative(r["final"])]
    changed = [r for r in rows if informative(r["base"]) and r["base"] != r["final"]]
    out = {
        "rows": len(rows), "clusters": len({r["cluster"] for r in rows}),
        "coverage_before": coverage(rows, "base"), "coverage_after_h1": coverage(rows, "h1"),
        "coverage_after_h1_h2": coverage(rows, "final"),
        "accuracy_before": accuracy(rows, "base"), "accuracy_after": accuracy(rows, "final"),
        "h1": {"gained": len(gain1), "gain_clusters": len({r["cluster"] for r in gain1}),
               "new_single": len(new_single), "new_single_correct": sum(hit1), "new_single_rate": _rate(hit1),
               "new_set23": len(new_set23), "new_set23_hit": sum(hit2), "new_set23_rate": _rate(hit2),
               "set_size_hist": dict(Counter(r["h1"]["set_size"] for r in gain1))},
        "h2": {"gained": len(gain2), "gain_clusters": len({r["cluster"] for r in gain2}),
               "hit": sum(hit3), "hit_rate": _rate(hit3), "g_mean": _rate(gs),
               "size_hist": dict(Counter(r["final"]["set_size"] for r in gain2)),
               "k_hist": dict(Counter(r["k"] for r in gain2))},
        "lost_information": len(lost), "changed_existing": len(changed),
    }
    if with_ci:
        out["h1"]["new_single_ci"] = _ci(hit1, [r["cluster"] for r in new_single])
        out["h1"]["new_set23_ci"] = _ci(hit2, [r["cluster"] for r in new_set23])
        out["h2"]["hit_ci"] = _ci(hit3, [r["cluster"] for r in gain2])
    return out


def criteria(by_source: dict, pooled: dict) -> dict:
    """CV-C1..C5 and the separate H1/H2 conclusions (declaration 33, section 2)."""
    h1, h2 = pooled["h1"], pooled["h2"]
    c1 = h1["new_single_rate"] is not None and h1["new_single_rate"] >= TARGETS["C1"]
    c2 = h1["new_set23_rate"] is not None and h1["new_set23_rate"] >= TARGETS["C2"]
    c3 = h2["hit_rate"] is not None and h2["hit_rate"] >= TARGETS["C3"]
    c4_h1 = h1["gained"] >= TARGETS["C4_delta"] and h1["gain_clusters"] >= TARGETS["C4_clusters"]
    c4_h2 = h2["gained"] >= TARGETS["C4_delta"] and h2["gain_clusters"] >= TARGETS["C4_clusters"]
    drops = {}
    for name, m in by_source.items():
        a, b = m["accuracy_before"]["accuracy"], m["accuracy_after"]["accuracy"]
        drops[name] = None if a is None or b is None else round(a - b, 6)
    c5 = all(d is None or d <= TARGETS["C5_drop"] + 1e-12 for d in drops.values())
    return {"CV-C1": c1, "CV-C2": c2, "CV-C3": c3, "CV-C4_H1": c4_h1, "CV-C4_H2": c4_h2, "CV-C5": c5,
            "C5_drop_by_source": drops,
            "H1": "SUPPORTED_ON_DEV" if (c1 and c2 and c4_h1 and c5) else "NEGATIVE",
            "H2": "SUPPORTED_ON_DEV" if (c3 and c4_h2) else "NEGATIVE"}
