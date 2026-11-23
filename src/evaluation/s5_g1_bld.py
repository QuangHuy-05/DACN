"""Pure logic for Sprint 5 G1-BLD: lift 2+ ward sets to a single answer by building share.

Declaration: docs/sprints/sprint_05/27_g1_bld_declaration.md (sections 1-5).
Feature rows hold per-candidate building counts and piece lengths; no labels.
Labels enter only through functions that take an explicit label dict.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict

THETAS = (0.70, 0.75, 0.80, 0.85, 0.90)
MIN_TOTAL = 20
MIN_PRECISION = 0.91
MIN_LIFTED = 10
FIXED_THETA = 0.80
WILSON_Z = 1.6449
SEED = 20261014
BOOTSTRAP_B = 10_000
SOURCES = ("tb729", "a15", "a19", "a24", "c1")
CRITERIA = {"C1_precision": 0.90, "C2_min_lifted": 30, "C3_error_ratio": 0.10, "C4_max_drop": 0.01}


def top_candidate(values: list[float]) -> tuple[int | None, float | None]:
    """(index of the unique maximum, its share of the sum); (None, share) on ties or an empty sum."""
    total = sum(values)
    if total <= 0 or not values:
        return None, None
    best = max(values)
    if sum(v == best for v in values) > 1:
        return None, best / total
    return values.index(best), best / total


def decide_row(feature: dict, theta: float, mode: str = "count") -> int | None:
    """Index into feature['set_keys'] of the lifted candidate, or None to keep the set.

    mode 'count': share of raw building counts. mode 'norm': share of buildings per 100 m of piece
    (the gate still uses the raw total).  Candidates without a piece have count 0 and length 0.
    """
    counts = feature["counts"]
    if sum(counts) < MIN_TOTAL:
        return None
    if mode == "count":
        values = [float(c) for c in counts]
    elif mode == "norm":
        values = [c / (length / 100.0) if length > 0 else 0.0 for c, length in zip(counts, feature["lengths"])]
    else:
        raise ValueError(mode)
    index, share = top_candidate(values)
    if index is None or share is None or share + 1e-12 < theta:
        return None
    return index


def lifted_rows(features: list[dict], theta: float | None, mode: str = "count") -> list[dict]:
    if theta is None:
        return []
    out = []
    for feature in features:
        index = decide_row(feature, theta, mode)
        if index is not None:
            out.append({"dataset": feature["dataset"], "row_id": feature["row_id"], "cluster": feature["cluster"],
                        "top_key": feature["set_keys"][index]})
    return out


def row_label(labels: dict, row: dict):
    return labels[(row["dataset"], row["row_id"])]


def select_theta(train_features: list[dict], train_labels: dict, thetas=THETAS) -> tuple[float | None, list[dict]]:
    """Smallest theta with precision >= 0.91 and >= 10 lifted rows on the training sources, else None.

    train_labels must hold only training-source labels; any row outside it raises KeyError.
    """
    trace = []
    chosen = None
    for theta in sorted(thetas):
        lifted = lifted_rows(train_features, theta)
        correct = sum(list(row_label(train_labels, r)) == list(r["top_key"]) for r in lifted)
        precision = correct / len(lifted) if lifted else None
        ok = len(lifted) >= MIN_LIFTED and precision is not None and precision >= MIN_PRECISION
        trace.append({"theta": theta, "lifted": len(lifted), "correct": correct,
                      "precision": None if precision is None else round(precision, 4), "ok": ok})
        if ok and chosen is None:
            chosen = theta
    return chosen, trace


def wilson_lower(correct: int, n: int, z: float = WILSON_Z) -> float | None:
    if n == 0:
        return None
    p = correct / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / denom


def cluster_bootstrap_accuracy(rows: list[dict], correct: list[bool], b: int = BOOTSTRAP_B, seed: int = SEED):
    """Percentile 95% CI of accuracy, resampling (dataset, cluster) groups."""
    if not rows:
        return None
    groups = defaultdict(lambda: [0, 0])
    for row, ok in zip(rows, correct):
        entry = groups[(row["dataset"], row["cluster"])]
        entry[0] += int(ok)
        entry[1] += 1
    values = list(groups.values())
    rng = random.Random(seed)
    stats = []
    for _ in range(b):
        picked = [values[rng.randrange(len(values))] for _ in values]
        n = sum(p[1] for p in picked)
        stats.append(sum(p[0] for p in picked) / n)
    stats.sort()
    return [round(stats[int(0.025 * (b - 1))], 4), round(stats[int(0.975 * (b - 1))], 4)]


def score_source(rows: list[dict], base: dict, labels: dict, lifted: list[dict]) -> dict:
    """Counts for one source. base: (dataset,row_id) -> v6 answer; rows: answers (this source)."""
    answered = [r for r in rows if base[(r["dataset"], r["row_id"])]["answered"]]
    base_correct = sum(list(base[(r["dataset"], r["row_id"])]["key"]) == list(labels[(r["dataset"], r["row_id"])])
                       for r in answered)
    lifted_correct = sum(list(r["top_key"]) == list(labels[(r["dataset"], r["row_id"])]) for r in lifted)
    n_new = len(answered) + len(lifted)
    acc_base = base_correct / len(answered) if answered else None
    acc_new = (base_correct + lifted_correct) / n_new if n_new else None
    return {"base_single": len(answered), "base_correct": base_correct, "lifted": len(lifted),
            "lifted_correct": lifted_correct, "lifted_wrong": len(lifted) - lifted_correct,
            "acc_base": None if acc_base is None else round(acc_base, 4),
            "acc_new": None if acc_new is None else round(acc_new, 4),
            "drop": None if acc_base is None or acc_new is None else round(acc_base - acc_new, 4)}


def evaluate_criteria(pooled: dict, per_source: dict) -> dict:
    """BLD-C1..C4 from pooled LOSO counts and per-source results."""
    n, ok = pooled["lifted"], pooled["lifted_correct"]
    accuracy = ok / n if n else None
    wrong = n - ok
    c1 = accuracy is not None and accuracy >= CRITERIA["C1_precision"]
    c2 = n >= CRITERIA["C2_min_lifted"]
    c3 = n > 0 and wrong <= CRITERIA["C3_error_ratio"] * ok
    drops = {s: v["drop"] for s, v in per_source.items()}
    c4 = all(d is None or d <= CRITERIA["C4_max_drop"] + 1e-9 for d in drops.values())
    status = "SUPPORTED_ON_DEV" if (c1 and c2 and c3 and c4) else "NEGATIVE"
    return {"BLD-C1": c1, "BLD-C2": c2, "BLD-C3": c3, "BLD-C4": c4, "status": status}
