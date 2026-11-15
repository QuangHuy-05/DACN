"""Post-hoc addendum A14b: how Data 07 and TB729 differ, with the uncertainty of BOTH sets (report 47, P0).

The declared A14 verdict compares the Data 07 point estimate with the TB729 cluster CI and so ignores the Data 07
uncertainty (23 clusters, one holds 58% of the rows).  This module adds, without replacing the declared verdict:

* a two-sample cluster bootstrap of delta = accuracy-when-answered(Data 07) - accuracy-when-answered(TB729): each
  resample draws the Data 07 clusters and the TB729 clusters independently, with replacement;
* a naive two-sided Fisher exact test on (errors, answered) of the two sets, for reference only (ignores clusters);
* the overlap of the answered and wrong rows of the systems, which shows how many independent observations the
  seven systems really give.

Pure functions on counts and outcomes; nothing here reads addresses.
"""

from __future__ import annotations

from itertools import combinations
from math import comb, isfinite
from typing import Mapping, Sequence

import numpy as np

RULE_VERSION = "t2-transfer-posthoc-v1"

RIGHT, WRONG, ABSTAIN = "RIGHT", "WRONG", "ABSTAIN"

VERDICT_D07_HIGHER = "DATA07_HIGHER"
VERDICT_TB_HIGHER = "TB729_HIGHER"
VERDICT_NOT_DIST = "NOT_DISTINGUISHABLE"
VERDICT_NOT_EVALUABLE = "NOT_EVALUABLE"


def accepted_accuracy(units: np.ndarray) -> float:
    """units: rows of (correct, answered); NaN when nothing is answered."""
    answered = float(units[:, 1].sum())
    return float(units[:, 0].sum()) / answered if answered else float("nan")


def _members(cluster_ids: Sequence) -> list[np.ndarray]:
    groups: dict = {}
    for i, c in enumerate(cluster_ids):
        groups.setdefault(c, []).append(i)
    return [np.asarray(v, dtype=int) for _, v in sorted(groups.items(), key=lambda kv: str(kv[0]))]


def two_sample_cluster_delta(units_a, clusters_a: Sequence, units_b, clusters_b: Sequence,
                             n_resamples: int = 10_000, alpha: float = 0.05, *, seed: int) -> dict:
    """Percentile CI of accuracy(a) - accuracy(b), clusters of a and of b resampled independently.

    Resamples where one side has no answered row give NaN; they are counted and dropped (as in stats.py).
    """
    a = np.asarray(units_a, dtype=float).reshape(-1, 2)
    b = np.asarray(units_b, dtype=float).reshape(-1, 2)
    if len(a) != len(clusters_a) or len(b) != len(clusters_b):
        raise ValueError("units and cluster ids differ in length")
    est = accepted_accuracy(a) - accepted_accuracy(b)
    base = {"method": "two_sample_cluster_bootstrap_percentile", "n_resamples": n_resamples, "alpha": alpha,
            "seed": seed, "n_clusters_a": len(set(clusters_a)), "n_clusters_b": len(set(clusters_b))}
    if not isfinite(est):
        return {**base, "status": VERDICT_NOT_EVALUABLE, "estimate": None, "ci_low": None, "ci_high": None,
                "n_nonfinite_resamples": n_resamples}
    ma, mb = _members(clusters_a), _members(clusters_b)
    rng = np.random.default_rng(seed)
    draws = np.empty(n_resamples)
    for r in range(n_resamples):
        sa = a[np.concatenate([ma[c] for c in rng.integers(0, len(ma), size=len(ma))])]
        sb = b[np.concatenate([mb[c] for c in rng.integers(0, len(mb), size=len(mb))])]
        draws[r] = accepted_accuracy(sa) - accepted_accuracy(sb)
    finite = draws[np.isfinite(draws)]
    low, high = (float(np.quantile(finite, alpha / 2)), float(np.quantile(finite, 1 - alpha / 2))) if len(finite) \
        else (None, None)
    return {**base, "status": "OK" if len(finite) else VERDICT_NOT_EVALUABLE, "estimate": float(est),
            "ci_low": low, "ci_high": high, "n_nonfinite_resamples": int(n_resamples - len(finite))}


def two_sided_verdict(ci_low: float | None, ci_high: float | None) -> str:
    if ci_low is None or ci_high is None:
        return VERDICT_NOT_EVALUABLE
    if ci_low > 0:
        return VERDICT_D07_HIGHER
    if ci_high < 0:
        return VERDICT_TB_HIGHER
    return VERDICT_NOT_DIST


def fisher_exact_two_sided(errors_a: int, answered_a: int, errors_b: int, answered_b: int) -> float:
    """Two-sided Fisher exact p on the 2x2 table (errors, correct) x (a, b); sums tables no more likely than observed."""
    if min(errors_a, answered_a, errors_b, answered_b) < 0 or errors_a > answered_a or errors_b > answered_b:
        raise ValueError("invalid counts")
    k, n = errors_a + errors_b, answered_a + answered_b
    total = comb(n, answered_a)

    def prob(x: int) -> float:
        return comb(k, x) * comb(n - k, answered_a - x) / total

    p_obs = prob(errors_a)
    lo, hi = max(0, k - answered_b), min(k, answered_a)
    return float(min(1.0, sum(p for p in (prob(x) for x in range(lo, hi + 1)) if p <= p_obs * (1 + 1e-9))))


def cluster_sign_flip(values_a, values_b, clusters: Sequence, n_resamples: int = 100_000, *, seed: int) -> dict:
    """Paired sign-flip randomisation test over clusters (Cameron, Gelbach & Miller 2008 style; report 50, PA5).

    d_g = sum over the cluster of (a - b).  Under H0 each d_g is symmetric around 0: flip signs at random and compare
    |sum d_g|.  Two-sided p with the +1 correction; exact enumeration when 2^G <= n_resamples.
    """
    a, b = np.asarray(values_a, dtype=float), np.asarray(values_b, dtype=float)
    if len(a) != len(b) or len(a) != len(clusters):
        raise ValueError("lengths differ")
    groups: dict = {}
    for v, c in zip(a - b, clusters):
        groups[c] = groups.get(c, 0.0) + v
    d = np.array([v for v in groups.values() if v != 0.0])
    obs = float(d.sum())
    if len(d) == 0:
        return {"method": "cluster_sign_flip", "delta_sum": 0.0, "nonzero_clusters": 0, "p_value": 1.0}
    if 2 ** len(d) <= n_resamples:
        signs = ((np.arange(2 ** len(d))[:, None] >> np.arange(len(d))) & 1) * 2 - 1
        stats = (signs * d).sum(axis=1)
        p = float(np.mean(np.abs(stats) >= abs(obs) - 1e-12))
        method = "cluster_sign_flip_exact"
    else:
        rng = np.random.default_rng(seed)
        stats = (rng.choice([-1.0, 1.0], size=(n_resamples, len(d))) * d).sum(axis=1)
        p = float((np.sum(np.abs(stats) >= abs(obs) - 1e-12) + 1) / (n_resamples + 1))
        method = "cluster_sign_flip_mc"
    return {"method": method, "delta_sum": obs, "nonzero_clusters": int(len(d)), "p_value": p}


def macro_accuracy(correct: Sequence, answered: Sequence, clusters: Sequence) -> float | None:
    """Mean over clusters with >= 1 answer of the cluster's accuracy when answered (each cluster weight 1)."""
    per: dict = {}
    for c, a, g in zip(correct, answered, clusters):
        if a:
            k, n = per.get(g, (0, 0))
            per[g] = (k + int(c), n + 1)
    return float(np.mean([k / n for k, n in per.values()])) if per else None


def answer_overlap(outcomes: Mapping[str, Mapping[str, str]]) -> dict:
    """outcomes[system][row] in RIGHT / WRONG / ABSTAIN.  Union and pairwise overlap of answered and wrong rows."""
    answered = {s: {r for r, o in rows.items() if o in (RIGHT, WRONG)} for s, rows in outcomes.items()}
    wrong = {s: {r for r, o in rows.items() if o == WRONG} for s, rows in outcomes.items()}
    union_answered = set().union(*answered.values()) if answered else set()
    union_wrong = set().union(*wrong.values()) if wrong else set()
    pairs = []
    for s, t in combinations(sorted(outcomes), 2):
        ua, uw = answered[s] | answered[t], wrong[s] | wrong[t]
        pairs.append({"system_a": s, "system_b": t,
                      "answered_a": len(answered[s]), "answered_b": len(answered[t]),
                      "answered_both": len(answered[s] & answered[t]),
                      "answered_jaccard": len(answered[s] & answered[t]) / len(ua) if ua else None,
                      "wrong_a": len(wrong[s]), "wrong_b": len(wrong[t]), "wrong_both": len(wrong[s] & wrong[t]),
                      "wrong_jaccard": len(wrong[s] & wrong[t]) / len(uw) if uw else None})
    wrong_by = {r: sorted(s for s in wrong if r in wrong[s]) for r in sorted(union_wrong)}
    return {"union_answered": sorted(union_answered), "union_wrong": sorted(union_wrong),
            "wrong_rows_by_system": wrong_by, "pairs": pairs}
