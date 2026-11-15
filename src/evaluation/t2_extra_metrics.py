"""Descriptive metrics for T2 systems that return single or set answers."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence


def _keys(value) -> set:
    if value is None or value == "":
        return set()
    if isinstance(value, Mapping):
        if "keys" in value:
            value = value["keys"]
        elif "answer" in value:
            value = value["answer"]
        else:
            return set()
    if isinstance(value, str):
        return {value}
    return set(value)


def ambiguity_removed(cands: Iterable, answer, gold=None) -> dict:
    """Measure candidate ambiguity removed by an answer; `answer` may include `keys` and `gold`.

    Refusals and wrong answers contribute zero. Wrong answers are counted separately.
    """
    if isinstance(answer, Mapping) and gold is None:
        gold = answer.get("gold")
    candidates = set(cands)
    answer_keys = _keys(answer)
    gold_keys = _keys(gold)
    correct = gold is None or (bool(answer_keys) and bool(gold_keys) and gold_keys.issubset(answer_keys))
    wrong = bool(answer_keys) and not correct
    gain = 0.0
    normalized = []
    if answer_keys and correct and candidates:
        gain = math.log2(len(candidates) / len(answer_keys)) if len(answer_keys) <= len(candidates) else 0.0
    if len(candidates) > 1:
        normalized.append(gain / math.log2(len(candidates)))
    return {
        "g": gain,
        "normalized_g": normalized[0] if normalized else None,
        "wrong": int(wrong),
        "refused": int(not answer_keys),
    }


def summarize_ambiguity(rows: Sequence[Mapping]) -> dict:
    """Aggregate `ambiguity_removed` over rows with cands, answer, and optional gold."""
    values = [ambiguity_removed(r["cands"], r.get("answer"), r.get("gold")) for r in rows]
    normalized = [r["normalized_g"] for r in values if r["normalized_g"] is not None]
    return {
        "rows": len(values),
        "mean_g": sum(r["g"] for r in values) / len(values) if values else 0.0,
        "mean_normalized_g": sum(normalized) / len(normalized) if normalized else 0.0,
        "normalized_rows": len(normalized),
        "wrong_answers": sum(r["wrong"] for r in values),
        "refusals": sum(r["refused"] for r in values),
    }


def value_added_vs_default(rows: Sequence[Mapping]) -> dict:
    """Return a 2x2 table over rows with a single system answer."""
    cells = Counter()
    for row in rows:
        answered = row.get("answered", row.get("answer") is not None)
        if not answered or row.get("set_size", 0):
            continue
        cells[(bool(row.get("correct")), bool(row.get("default_correct")))] += 1
    return {
        "system_correct_default_correct": cells[(True, True)],
        "system_correct_default_wrong": cells[(True, False)],
        "system_wrong_default_correct": cells[(False, True)],
        "system_wrong_default_wrong": cells[(False, False)],
        "single_answer_rows": sum(cells.values()),
    }


def stratified(rows: Sequence[Mapping], key: str) -> dict:
    """Count rows and informative coverage by a row attribute."""
    grouped = {}
    buckets = {}
    for row in rows:
        value = row.get(key)
        label = "<missing>" if value is None else str(value)
        buckets.setdefault(label, []).append(row)
    for label, bucket in sorted(buckets.items()):
        n = len(bucket)
        answered = sum(bool(r.get("answered")) for r in bucket)
        set_rows = sum(int(r.get("set_size", 0) or 0) > 0 for r in bucket)
        informative = sum(bool(r.get("answered")) or int(r.get("set_size", 0) or 0) > 0 for r in bucket)
        grouped[label] = {
            "rows": n,
            "answered": answered,
            "set_rows": set_rows,
            "informative_rows": informative,
            "informative_coverage": informative / n if n else 0.0,
        }
    return grouped
