"""T1-PIPE-ABS: T1-PIPE that abstains when the system rests on a cross-system name homonym (package A6).

T1-PIPE (``t1_pipeline.pipe_predict``) gives a span that exists in both systems
the status ``khong_xac_dinh`` and ignores it; the verdict then comes from the
remaining spans.  When that ignored span could flip the verdict, the string is
textually ambiguous (A1 showed the same text form is labelled ``cu`` in the
Sprint 3 test and ``Lai`` in Data 06), so answering is a guess.  The variants
below only add an abstention condition (``khong_ro`` plus a reason code); they
never change how a system is read.

Inference contract: the functions receive the text, the spans of a T0 model and
the loaded resolver.  Gold labels are read only by the metric and selection
helpers.  Only the standard library and numpy (through ``t1_pipeline``) are used.
"""

from __future__ import annotations

from itertools import product
from typing import Sequence

import numpy as np

from src.evaluation import t1_context as C
from src.evaluation import t1_pipeline as P

RULE_VERSION = "t1-abstain-v1"
ABS_WARD, ABS_ANY, ABS_WARD_DIST = "ABS-WARD", "ABS-ANY", "ABS-WARD-DIST"
# Declared before any scoring (prompt A6: at most three variants).
VARIANT_DEFINITIONS = {
    ABS_WARD: "abstain when a PhuongXa span has contenders in both systems and reading it as cu versus moi "
              "would give different T1 verdicts (the verdict depends on the ambiguous ward)",
    ABS_ANY: "abstain when ANY administrative span (ward, district or province) has contenders in both systems",
    ABS_WARD_DIST: "ABS-WARD restricted to strings that also carry a span resolved as an old district: "
                   "with a district visible the cu and Lai readings of the same text are indistinguishable "
                   "(the A1 conflict); without a district the string has the two-level shape of the new system "
                   "and the plain T1-PIPE verdict is kept",
}
VARIANT_REASONS = {
    ABS_WARD: "domain: the T1-PIPE verdict ignores an ambiguous ward; abstain only if the ward decides it",
    ABS_ANY: "upper-coverage-cost bound: any cross-system homonym, whether or not it decides the verdict",
    ABS_WARD_DIST: "domain: the cu/Lai collision is textual only when an old district sits next to the homonym ward",
}
VARIANTS = tuple(VARIANT_DEFINITIONS)
HOMONYM_WARD = "HOMONYM_WARD"
HOMONYM_WARD_DIST = "HOMONYM_WARD_DIST"
HOMONYM_ANY = "HOMONYM_ANY"
BASE_ABSTAIN = "BASE_ABSTAIN"

SELECTION_RULE = (
    "pooled dev = t1_synth_dev (273) + Sprint 3 dev eligible (54), HEUR-JW spans. A variant is admissible only if its "
    "silent errors (wrong answers) do not increase in any gold class and its total silent errors are strictly lower "
    "than T1-PIPE; among admissible variants take the highest accepted accuracy (accuracy when answering), then the "
    "highest coverage, then the variant name; no admissible variant -> NONE (T1-PIPE kept). Abstention variants "
    "never add an answer, so the 'not increased' guard holds by construction; the strict-decrease part is what can fail."
)
IMPROVEMENT_CRITERION = (
    "IMPROVED for a span source iff, for the selected variant against T1-PIPE on the same spans, (a) on synth_eval and on "
    "data06 the cluster-bootstrap CI of the silent-error-rate difference (variant - T1-PIPE) lies below 0 (ci_high < 0), "
    "and (b) on the Sprint 3 test the accepted accuracy is not lower than T1-PIPE's. The verdict is reported per span "
    "source (HEUR-JW, CRF-INDEP; ORACLE is an upper bound and not part of it). Overall accuracy can fall because an "
    "abstention counts as not correct; this is reported, not hidden."
)


def _homonym_levels(items: Sequence[dict]) -> list[str]:
    """Levels of spans whose contenders exist in both systems."""
    return [item["resolved_level"] for item in items
            if item["resolved_level"] and {e.system for e in item["candidates"]} == {"cu", "moi"}]


def _ward_outcomes(items: Sequence[dict]) -> set[str]:
    """T1 verdicts when every homonym ward is read cu or moi (all combinations).

    Non-ward spans keep their T1-PIPE system.  Only wards are varied, so the
    result answers: does the ambiguous ward decide the verdict?
    """
    fixed = [item["system"] for item in items if not _is_homonym_ward(item)]
    wards = [item for item in items if _is_homonym_ward(item)]
    return {P.combine_systems(fixed + list(reading)) for reading in product(("cu", "moi"), repeat=len(wards))}


def _is_homonym_ward(item: dict) -> bool:
    return item["resolved_level"] == "ward" and {e.system for e in item["candidates"]} == {"cu", "moi"}


def abstain_predict(resolver, text: str, spans: Sequence[dict], variant: str | None) -> tuple[str, dict]:
    """T1 label after the abstention variant; ``variant=None`` is plain T1-PIPE. Returns (label, trace)."""
    if variant is not None and variant not in VARIANTS:
        raise ValueError(f"unknown abstention variant {variant!r}")
    items = C.resolve_items(resolver, text, spans)
    base = P.combine_systems(item["system"] for item in items)
    levels = _homonym_levels(items)
    trace = {"base": base, "reason": "", "homonym_levels": sorted(set(levels)),
             "levels": sorted({item["resolved_level"] for item in items if item["resolved_level"]})}
    if base == P.ABSTAIN:
        trace["reason"] = BASE_ABSTAIN  # T1-PIPE already abstains; nothing is added
        return base, trace
    reject = ""
    if variant == ABS_ANY and levels:
        reject = HOMONYM_ANY
    elif variant in (ABS_WARD, ABS_WARD_DIST) and "ward" in levels and len(_ward_outcomes(items)) > 1:
        if variant == ABS_WARD:
            reject = HOMONYM_WARD
        elif any(item["resolved_level"] == "district" and item["system"] == "cu" for item in items):
            reject = HOMONYM_WARD_DIST
    if reject:
        trace["reason"] = reject
        return P.ABSTAIN, trace
    return base, trace


# ---------------------------------------------------------------------------
# Statistics on additive (n, 3, 4) count matrices; column 3 is khong_ro
# ---------------------------------------------------------------------------

def _counts(units: np.ndarray) -> tuple[int, int, int]:
    confusion = P._confusion(units)
    total = int(confusion.sum())
    correct = int(np.trace(confusion[:, :len(P.CLASSES)]))
    abstain = int(confusion[:, P.ABSTAIN_INDEX].sum())
    return total, correct, abstain


def silent_error_rate_stat(units: np.ndarray) -> float:
    """Wrong answers (not abstentions) per sample."""
    total, correct, abstain = _counts(units)
    return float("nan") if total == 0 else (total - correct - abstain) / total


def coverage_stat(units: np.ndarray) -> float:
    total, _, abstain = _counts(units)
    return float("nan") if total == 0 else (total - abstain) / total


def accepted_accuracy_stat(units: np.ndarray) -> float:
    total, correct, abstain = _counts(units)
    return float("nan") if total - abstain == 0 else correct / (total - abstain)


def silent_errors(metrics: dict) -> int:
    return metrics["n"] - metrics["correct"] - metrics["abstain_count"]


def silent_errors_by_class(gold: Sequence[str], predicted: Sequence[str]) -> dict[str, int]:
    out = {label: 0 for label in P.CLASSES}
    for g, p in zip(gold, predicted):
        if p in P.CLASSES and p != g:
            out[g] += 1
    return out


def select_variant(trials_input: dict[str, dict], baseline: dict) -> tuple[str, list[dict]]:
    """Apply ``SELECTION_RULE``. Inputs are {variant: {"metrics", "silent_by_class"}} and the same for the baseline."""
    base_total = silent_errors(baseline["metrics"])
    trials = []
    for name in sorted(trials_input):
        info = trials_input[name]
        metrics, by_class = info["metrics"], info["silent_by_class"]
        no_class_increase = all(by_class[c] <= baseline["silent_by_class"][c] for c in P.CLASSES)
        total = silent_errors(metrics)
        trials.append({"variant": name, "silent_errors": total, "silent_by_class": by_class,
                       "baseline_silent_errors": base_total, "no_class_increase": no_class_increase,
                       "admissible": bool(no_class_increase and total < base_total),
                       "accepted_accuracy": metrics["accepted_accuracy"], "coverage": metrics["coverage"],
                       "accuracy": metrics["accuracy"], "abstain_count": metrics["abstain_count"]})
    admissible = [t for t in trials if t["admissible"]]
    if not admissible:
        return "NONE", trials
    best = sorted(admissible, key=lambda t: (-(t["accepted_accuracy"] if t["accepted_accuracy"] is not None else -1.0),
                                             -t["coverage"], t["variant"]))[0]
    return best["variant"], trials
