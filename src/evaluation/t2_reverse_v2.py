"""T2 new -> old, package A7: house-number range, margin and a continuous score, selected out of fold.

Built on ``t2_reverse`` (imported, not changed).  A7 adds three kinds of evidence/abstention on top
of the v1 street index and decision, and a leak-free way to pick their thresholds:

* ``RANGE``: for every candidate old ward with street support, the interval [min, max] of the
  house numbers of the *same parity* as the query, taken from the index rows of that street;
  answer only when the query lies (within ``delta``) in exactly one interval.
* ``MARGIN``: answer only when the top candidate beats the runner-up by a relative margin
  ``(s1 - s2) / total_support`` and has at least ``tau_s`` index rows.
* ``RANGE+MARGIN``: margin first, interval as rescue.
* ``SCORE-OOF``: a regularised logistic score of "the plurality answer is right", fitted and
  thresholded on training clusters only.

Anti-leak rules kept explicit here:

* Systems see new-address text and the old-side street index only; gold keys are used only by the
  selection/scoring helpers and, in selection, only for rows of the *training* clusters.
* Clusters (new ward code) are never split between selection and reporting
  (``assign_cluster_folds``); the grid choice and the logistic fit never see the held-out fold.
* The street index rows are OSM labels of neighbours, not legal boundaries: an interval says
  "neighbours with this label were tagged in this range", nothing more.

``pycrfsuite``/``torch`` are not imported; numpy only.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Sequence

import numpy as np

from src.evaluation import t2_reverse as R
from src.evaluation.t2_lookup import Candidate, Resolution, street_key

RULE_VERSION = "t2-reverse-v2"

SYS_ABSTAIN = "T2-REV2-ABSTAIN"
SYS_RANGE = "T2-REV2-RANGE"
SYS_MARGIN = "T2-REV2-MARGIN"
SYS_RANGE_MARGIN = "T2-REV2-RANGE+MARGIN"
SYS_SCORE = "T2-REV2-SCORE-OOF"
FAMILIES = (SYS_RANGE, SYS_MARGIN, SYS_RANGE_MARGIN)

# Declared before scoring (manifest).
DELTAS = (0, 2, 5, 10, 25, 100)
GATES = (False, True)
TAU_M = (0.4, 0.6, 0.8, 0.9, 1.0)
TAU_S = (1, 2, 3)
COVERAGE_FLOOR = 0.40
LOGISTIC_L2 = 1.0
FIXED_POINTS = {
    SYS_RANGE: {"delta": 2, "gate": True},
    SYS_MARGIN: {"tau_m": 0.6, "tau_s": 2},
    SYS_RANGE_MARGIN: {"tau_m": 0.6, "tau_s": 2, "delta": 2},
}
NEVER = -1e9  # score of rows that can never be answered (failed lookup)
FEATURE_NAMES = ("purity", "log1p_top_support", "margin_rel", "is_unique", "is_no_evidence", "answer_in_range",
                 "log1p_dist_answer", "has_range_answer", "n_candidates_in_range0", "other_in_range0",
                 "log1p_narrowed")


def param_grid(family: str) -> list[dict]:
    """Declared grids, in tie-break order (earlier wins on equal objective)."""
    if family == SYS_RANGE:
        return [{"delta": d, "gate": g} for g in GATES for d in DELTAS]
    if family == SYS_MARGIN:
        return [{"tau_m": m, "tau_s": s} for m in TAU_M for s in TAU_S]
    if family == SYS_RANGE_MARGIN:
        return [{"tau_m": m, "tau_s": s, "delta": d} for m in TAU_M for s in TAU_S for d in DELTAS]
    raise ValueError(f"unknown family {family!r}")


# ---------------------------------------------------------------------------
# Per-row evidence
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RowEvidence:
    decision: R.ReverseDecision
    query: int | None
    support: dict  # old unit key -> index rows on the street, supported candidates only
    ranges: dict  # old unit key -> (lo, hi) of same-parity house numbers on the street
    s1: int
    s2: int
    total: int

    @property
    def margin_rel(self) -> float:
        return (self.s1 - self.s2) / self.total if self.total else 0.0

    @property
    def narrowed(self) -> int:
        return len(self.support)

    def distance(self, key: tuple) -> int | None:
        """0 inside the interval, else gap to the nearest end; None without a same-parity interval."""
        if self.query is None or key not in self.ranges:
            return None
        lo, hi = self.ranges[key]
        return 0 if lo <= self.query <= hi else min(abs(self.query - lo), abs(self.query - hi))

    def in_set(self, delta: int) -> list[Candidate]:
        out = []
        for cand in self.decision.candidates:
            dist = self.distance(cand.key)
            if dist is not None and dist <= delta:
                out.append(cand)
        return out


def build_evidence(index: R.ReverseStreetIndex, decision: R.ReverseDecision, house: object,
                   street: object) -> RowEvidence:
    query = R.house_int(house)
    if decision.reason or decision.evidence == R.EVIDENCE_UNIQUE:
        return RowEvidence(decision, query, {}, {}, 0, 0, 0)
    support = {k: v for k, v in index.support(street, [c.key for c in decision.candidates]).items() if v > 0}
    ranges: dict[tuple, tuple[int, int]] = {}
    if query is not None:
        for key, number in index.by_street.get(street_key(street), []):
            # Same parity only: a ward boundary often follows the street axis (as in t2_reverse).
            if key in support and number is not None and number % 2 == query % 2:
                lo, hi = ranges.get(key, (number, number))
                ranges[key] = (min(lo, number), max(hi, number))
    counts = sorted(support.values(), reverse=True)
    s1 = counts[0] if counts else 0
    s2 = counts[1] if len(counts) > 1 else 0
    return RowEvidence(decision, query, support, ranges, s1, s2, sum(counts))


# ---------------------------------------------------------------------------
# Rules (each returns (answer or None, reason))
# ---------------------------------------------------------------------------

def _head(ev: RowEvidence):
    """Shared first steps: failed lookup / unique candidate / no street evidence."""
    d = ev.decision
    if d.reason:
        return None, d.reason, True
    if d.evidence == R.EVIDENCE_UNIQUE:
        return d.answer, "OK_UNIQUE", True
    if d.evidence == R.EVIDENCE_NONE:
        return None, "NO_EVIDENCE", True
    return None, "", False


def margin_pass(ev: RowEvidence, tau_m: float, tau_s: int) -> bool:
    return ev.s1 >= tau_s and ev.s1 > ev.s2 and ev.margin_rel >= tau_m - 1e-12


def rule_abstain(ev: RowEvidence):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    if ev.decision.evidence == R.EVIDENCE_STREET:
        return ev.decision.answer, "STREET_EVIDENCE"
    return None, "AMBIGUOUS_STREET"


def rule_range(ev: RowEvidence, delta: int, gate: bool):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    picks = ev.in_set(delta)
    # Candidates in the interval set are always supported ones (ranges are built from support).
    if ev.decision.evidence == R.EVIDENCE_STREET and not gate:
        return ev.decision.answer, "STREET_EVIDENCE"
    if len(picks) == 1:
        return picks[0], "RANGE_UNIQUE_INTERVAL"
    return None, ("NO_HOUSE_RANGE" if not picks and not ev.ranges else
                  "RANGE_OUTSIDE" if not picks else "RANGE_AMBIGUOUS")


def rule_margin(ev: RowEvidence, tau_m: float, tau_s: int):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    if margin_pass(ev, tau_m, tau_s):
        return ev.decision.answer, "MARGIN_PASS"
    return None, "LOW_MARGIN"


def rule_range_margin(ev: RowEvidence, tau_m: float, tau_s: int, delta: int):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    if margin_pass(ev, tau_m, tau_s):
        return ev.decision.answer, "MARGIN_PASS"
    picks = ev.in_set(delta)
    if len(picks) == 1:
        return picks[0], "RANGE_RESCUE"
    return None, "LOW_MARGIN_NO_RANGE"


def apply_family(ev: RowEvidence, family: str, params: dict):
    if family == SYS_ABSTAIN:
        return rule_abstain(ev)
    if family == SYS_RANGE:
        return rule_range(ev, params["delta"], params["gate"])
    if family == SYS_MARGIN:
        return rule_margin(ev, params["tau_m"], params["tau_s"])
    if family == SYS_RANGE_MARGIN:
        return rule_range_margin(ev, params["tau_m"], params["tau_s"], params["delta"])
    raise ValueError(f"unknown family {family!r}")


def to_resolution(system: str, ev: RowEvidence, answer: Candidate | None, reason: str) -> Resolution:
    """Abstentions carry a warning (never silent); answers do not."""
    flags = {"evidence": ev.decision.evidence, "support": ev.s1, "second_support": ev.s2, "total_support": ev.total,
             "margin_rel": round(ev.margin_rel, 6), "narrowed": ev.narrowed, "query_house": ev.query}
    if answer is None:
        return Resolution(system, "ABSTAIN", reason, list(ev.decision.candidates), None, True, flags)
    return Resolution(system, "ANSWER", reason, list(ev.decision.candidates), answer, False, flags)


# ---------------------------------------------------------------------------
# Continuous score
# ---------------------------------------------------------------------------

def score_features(ev: RowEvidence) -> np.ndarray:
    d = ev.decision
    unique = d.evidence == R.EVIDENCE_UNIQUE
    none = d.evidence == R.EVIDENCE_NONE or bool(d.reason)
    answer_key = d.answer.key if d.answer is not None else None
    dist_ans = ev.distance(answer_key) if answer_key is not None else None
    in0 = [c for c in d.candidates if ev.distance(c.key) == 0]
    other_in0 = any(c.key != answer_key for c in in0)
    return np.array([
        d.purity,
        math.log1p(ev.s1),
        ev.margin_rel if not unique else 1.0,
        1.0 if unique else 0.0,
        1.0 if none else 0.0,
        1.0 if dist_ans == 0 else 0.0,
        math.log1p(dist_ans) if dist_ans is not None else 0.0,
        1.0 if dist_ans is not None else 0.0,
        float(len(in0)),
        1.0 if other_in0 else 0.0,
        math.log1p(ev.narrowed),
    ], dtype=float)


def fit_logistic(features: np.ndarray, labels: np.ndarray, l2: float = LOGISTIC_L2, iters: int = 60) -> dict:
    """L2-regularised logistic regression by Newton steps on standardised features (no bias penalty)."""
    x = np.asarray(features, dtype=float)
    y = np.asarray(labels, dtype=float)
    mean = x.mean(axis=0) if len(x) else np.zeros(x.shape[1])
    std = x.std(axis=0) if len(x) else np.ones(x.shape[1])
    std = np.where(std < 1e-9, 1.0, std)
    z = np.hstack([np.ones((len(x), 1)), (x - mean) / std])
    penalty = np.eye(z.shape[1]) * l2
    penalty[0, 0] = 0.0
    w = np.zeros(z.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-np.clip(z @ w, -30, 30)))
        grad = z.T @ (p - y) + penalty @ w
        hess = (z.T * (p * (1 - p))) @ z + penalty + 1e-6 * np.eye(z.shape[1])
        step = np.linalg.solve(hess, grad)
        w -= step
        if float(np.abs(step).max()) < 1e-9:
            break
    return {"w": w, "mean": mean, "std": std}


def predict_logistic(model: dict, features: np.ndarray) -> np.ndarray:
    z = np.hstack([np.ones((len(features), 1)), (np.asarray(features, dtype=float) - model["mean"]) / model["std"]])
    return 1.0 / (1.0 + np.exp(-np.clip(z @ model["w"], -30, 30)))


# ---------------------------------------------------------------------------
# Cluster folds and selection objective
# ---------------------------------------------------------------------------

def assign_cluster_folds(cluster_sizes: dict[str, int], k: int, seed: int) -> dict[str, int]:
    """Largest-first greedy balancing of whole clusters into ``k`` folds (seeded tie-break).

    A cluster is never split, so the largest ward sits alone in the first fold.  ``k`` equal to the
    number of clusters gives leave-one-cluster-out.
    """
    if k < 2 or k > len(cluster_sizes):
        raise ValueError("k must be between 2 and the number of clusters")
    rng = random.Random(seed)
    tie = {c: rng.random() for c in sorted(cluster_sizes)}
    order = sorted(cluster_sizes, key=lambda c: (-cluster_sizes[c], tie[c]))
    load = [0] * k
    folds: dict[str, int] = {}
    for cluster in order:
        target = min(range(k), key=lambda i: (load[i], i))
        folds[cluster] = target
        load[target] += cluster_sizes[cluster]
    return folds


def choose_operating_point(answered: np.ndarray, silent: np.ndarray, n: int, floor: float) -> int:
    """Index of the combo with fewest silent errors at coverage >= floor (tie: more answers, then earlier)."""
    cov = answered / n
    ok = np.flatnonzero(cov >= floor - 1e-12)
    if len(ok) == 0:
        best = int(np.max(answered))
        return int(np.flatnonzero(answered == best)[0])
    order = sorted(ok, key=lambda i: (silent[i], -answered[i], i))
    return int(order[0])


# ---------------------------------------------------------------------------
# Risk-coverage and AURC
# ---------------------------------------------------------------------------

def risk_coverage(scores: Sequence[float], wrong: Sequence[bool], n_total: int) -> tuple[list[dict], float]:
    """Curve over distinct thresholds (answer iff score >= t); rows with -inf are never answered.

    risk = wrong answers / answered.  AURC = sum over steps of (coverage gain) x (risk at the step),
    i.e. the area under risk as a function of coverage from 0 to the maximum coverage.
    """
    s = np.asarray(scores, dtype=float)
    w = np.asarray(wrong, dtype=bool)
    keep = s > NEVER / 2
    s, w = s[keep], w[keep]
    if len(s) == 0:
        return [], 0.0
    order = np.argsort(-s, kind="stable")
    s, w = s[order], w[order]
    cum_answered = np.arange(1, len(s) + 1)
    cum_wrong = np.cumsum(w)
    ends = np.flatnonzero(np.append(s[1:] != s[:-1], True))  # last row of each tie group = one threshold
    answered = cum_answered[ends]
    silent = cum_wrong[ends]
    cov = answered / n_total
    risk = silent / answered
    area = float(np.sum(np.diff(np.concatenate([[0.0], cov])) * risk))
    rows = [{"threshold": float(s[e]), "answered": int(a), "coverage": float(c), "silent_errors": int(m),
             "correct": int(a - m), "risk": float(r), "accuracy_answered": float(1 - r)}
            for e, a, c, m, r in zip(ends, answered, cov, silent, risk)]
    return rows, area
