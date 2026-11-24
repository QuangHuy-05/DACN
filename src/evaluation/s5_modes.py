"""Pure helpers for the Sprint 5 comparison of three T2 operating modes (declaration 35).

Modes fill rows in order and never overwrite an answer that already carries information:
  M1 = base -> H2;  M2 = base -> H1 -> H2;  M3 = M2 -> V-RAG.
Outcomes are dicts {answered, key, set_keys, set_size, source} as frozen in the S1/CV1 answer files.
Gold is only read in `summarize`, which receives rows joined to labels after every SHA was verified.
"""
from __future__ import annotations

import math

import numpy as np

from src.evaluation.s5_cv1 import informative, single_key
from src.evaluation.s5_meta import random_effects

MODES = ("M1", "M2", "M3")
SOURCES = ("tb729", "a15", "a19", "a24", "c1")
BOOTSTRAP = 10000
SEED = 20261014
RULE = {"min_source_accuracy": 0.88, "min_set_hit": 0.95, "min_prediction_lower": 0.85, "tie_coverage": 0.01}
BREAK_EVEN = 9  # U = correct - 9 * wrong (break-even accuracy 0.90)


def fill(previous: dict, candidate: dict | None) -> dict:
    """Keep `previous` when it has information; otherwise take `candidate` if that has information."""
    if informative(previous):
        return previous
    if candidate is not None and informative(candidate):
        return candidate
    return previous


def vrag_outcome(answer_key: list) -> dict:
    return {"answered": 1, "key": list(answer_key), "set_keys": [], "set_size": 0, "source": "V_RAG"}


def build_modes(cv1_row: dict, vrag_answer: list | None) -> dict:
    """Outcomes of M1/M2/M3 for one row.

    M1 keeps H2 only when H1 did not supply the street: H2 on an H1-attempted row used the street span of H1.
    """
    base = cv1_row["base"]
    m1 = fill(base, cv1_row["final"] if cv1_row["h2"] and not cv1_row["h1_attempted"] else None)
    m2 = cv1_row["final"]
    m3 = fill(m2, vrag_outcome(vrag_answer) if vrag_answer is not None else None)
    return {"M1": m1, "M2": m2, "M3": m3}


def unit_rows(rows: list, mode: str) -> dict:
    """Per-row (numerator, denominator) pairs for cluster bootstrap."""
    acc, cov, sets = [], [], []
    for r in rows:
        o = r["modes"][mode]
        s = single_key(o)
        acc.append((float(s == r["gold"]), 1.0) if s is not None else (0.0, 0.0))
        cov.append((float(informative(o)), 1.0))
        is_set = o["set_size"] >= 2 and not o["answered"]
        sets.append((float(r["gold"] in o["set_keys"]), 1.0) if is_set else (0.0, 0.0))
    return {"accuracy": acc, "coverage": cov, "set_hit": sets}


def ratio(units: np.ndarray) -> float:
    den = float(units[:, 1].sum())
    return float(units[:, 0].sum()) / den if den else float("nan")


def _ci(pairs: list, clusters: list) -> list | None:
    from src.evaluation.stats import cluster_bootstrap_ci
    keep = [(p, c) for p, c in zip(pairs, clusters) if p[1] > 0]
    if len(keep) < 2:
        return None
    res = cluster_bootstrap_ci(ratio, np.array([p for p, _ in keep]), [c for _, c in keep],
                               n_resamples=BOOTSTRAP, seed=SEED)
    lo, hi = res.get("ci_low"), res.get("ci_high")
    return None if lo is None else [lo, hi]


def summarize(rows: list, mode: str, with_ci: bool = True) -> dict:
    """Counts and metrics of one mode over `rows` (fields: dataset, cluster, gold, k, modes)."""
    singles = correct = info = sets = set_hits = 0
    gains = []
    for r in rows:
        o = r["modes"][mode]
        info += informative(o)
        s = single_key(o)
        if s is not None:
            singles += 1
            correct += s == r["gold"]
        elif o["set_size"] >= 2:
            sets += 1
            set_hits += r["gold"] in o["set_keys"]
            if r["k"] >= o["set_size"]:
                gains.append(math.log2(r["k"] / o["set_size"]))
    wrong = singles - correct
    out = {"scored": len(rows), "informative": info, "coverage": info / len(rows) if rows else None,
           "single": singles, "correct": correct, "wrong": wrong,
           "accuracy": correct / singles if singles else None,
           "sets": sets, "set_hits": set_hits, "set_hit_rate": set_hits / sets if sets else None,
           "U": correct - BREAK_EVEN * wrong, "g_mean": sum(gains) / len(gains) if gains else None,
           "g_rows": len(gains)}
    if with_ci:
        clusters = [f"{r['dataset']}:{r['cluster']}" for r in rows]
        u = unit_rows(rows, mode)
        out["ci"] = {name: _ci(u[name], clusters) for name in ("accuracy", "coverage", "set_hit")}
    return out


def evaluate_mode(rows: list, mode: str) -> dict:
    by_source = {s: summarize([r for r in rows if r["dataset"] == s], mode) for s in SOURCES}
    pooled = summarize(rows, mode)
    meta = random_effects([(by_source[s]["correct"], by_source[s]["single"]) for s in SOURCES])
    accs = [by_source[s]["accuracy"] for s in SOURCES]
    return {"by_source": by_source, "pooled": pooled, "meta": meta,
            "accuracy_spread": max(accs) - min(accs), "accuracy_min": min(accs)}


def conditions(result: dict, rule: dict = RULE) -> dict:
    """The three eligibility conditions of declaration 35, section 3."""
    c1 = all(result["by_source"][s]["accuracy"] is not None
             and result["by_source"][s]["accuracy"] >= rule["min_source_accuracy"] for s in SOURCES)
    hit = result["pooled"]["set_hit_rate"]
    c2 = hit is not None and hit >= rule["min_set_hit"]
    c3 = result["meta"]["prediction"][0] >= rule["min_prediction_lower"]
    return {"C1_every_source_accuracy": c1, "C2_set_hit_pooled": c2, "C3_prediction_lower": c3,
            "eligible": c1 and c2 and c3}


def select_mode(summary: dict, rule: dict = RULE) -> dict:
    """summary: mode -> {coverage, spread, eligible}.  Highest coverage among eligible modes;
    modes within `tie_coverage` of the best compete on the smaller accuracy spread; none eligible -> M1."""
    eligible = {m: v for m, v in summary.items() if v["eligible"]}
    if not eligible:
        return {"selected": "M1", "reason": "NONE_ELIGIBLE"}
    best = max(v["coverage"] for v in eligible.values())
    close = {m: v for m, v in eligible.items() if best - v["coverage"] < rule["tie_coverage"]}
    if len(close) == 1:
        return {"selected": next(iter(close)), "reason": "HIGHEST_COVERAGE"}
    pick = min(close, key=lambda m: (close[m]["spread"], -close[m]["coverage"]))
    return {"selected": pick, "reason": "COVERAGE_TIE_SMALLER_SPREAD"}
