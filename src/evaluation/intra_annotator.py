"""Intra-annotator stability scorer (s4-protocol-v1 §6, point 4).

One annotator labels the same samples twice. Round 1 is the reference and
round 2 the prediction. This module only scores already-converted records;
reading Label Studio exports, ID mapping and timestamps lives in
``scripts/81_score_intra_annotator.py``.

There is deliberately no pass/fail threshold (protocol §6 point 6): the
report gives numbers, denominators and sample size only.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from datetime import datetime
from statistics import median
from typing import Any, Mapping, Sequence

from src.evaluation.schema import ADDRESS_SYSTEMS, CharacterSpan, SpanModelOutput
from src.evaluation.span_scorer import (
    compute_exact_span_metrics,
    evaluate_single_sample_spans,
    validate_span_integrity,
)

METRIC_VERSION = "s4-intra-annotator-v1"
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]", re.UNICODE)
OUTSIDE_LABEL = "O"
# Protocol §6 point 3: at least 7×24 hours between the two rounds of the same sample.
MIN_GAP_HOURS = 168.0
SMALL_SAMPLE_THRESHOLD = 30

KAPPA_NOT_MEASURED_ALIGNMENT = "NOT_MEASURED_TOKEN_ALIGNMENT"
KAPPA_NULL_NO_TOKENS = "NO_TOKENS"
KAPPA_NULL_NO_VALID_SAMPLES = "NO_VALID_SAMPLES"
KAPPA_NULL_NO_ELIGIBLE = "NO_ELIGIBLE_SAMPLES"
KAPPA_NULL_EXPECTED_ONE = "EXPECTED_AGREEMENT_EQUALS_1"
NO_SUPPORT = "NOT_EVALUABLE_NO_SUPPORT"


def parse_timestamp(value: Any) -> datetime:
    """Parse an ISO-8601 timestamp; naive timestamps are rejected as ambiguous."""
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    else:
        raise ValueError(f"Missing or invalid timestamp: {value!r}")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"Timestamp without timezone is ambiguous: {value!r}")
    return parsed


def to_character_spans(spans: Sequence[Mapping[str, Any]], text: str) -> list[CharacterSpan]:
    return [
        CharacterSpan(
            start=s["start"], end=s["end"], label=s["label"],
            text=s.get("text") or text[s["start"]:s["end"]],
            system=s.get("system", "khong_xac_dinh"),
        )
        for s in spans
    ]


def token_labels(text: str, spans: Sequence[CharacterSpan]) -> tuple[list[str], list[dict[str, Any]]]:
    """Label each regex token: span label if fully inside a span, else ``O``.

    A token that partly overlaps a span cannot be labelled without editing
    the annotation, so it is reported as an alignment error (protocol: do not
    change gold to force tokens).
    """
    labels: list[str] = []
    errors: list[dict[str, Any]] = []
    for index, match in enumerate(TOKEN_PATTERN.finditer(text)):
        start, end = match.span()
        label = OUTSIDE_LABEL
        for span in spans:
            if span.start <= start and end <= span.end:
                label = span.label
                break
            if max(start, span.start) < min(end, span.end):
                errors.append({
                    "token_index": index, "token_range": [start, end],
                    "span_range": [span.start, span.end], "span_label": span.label,
                })
                label = None
                break
        labels.append(label)
    return labels, errors


def cohen_kappa(pairs: Sequence[tuple[str, str]], empty_reason: str = KAPPA_NULL_NO_TOKENS) -> dict[str, Any]:
    """Cohen's kappa for two ratings of the same items (round 1, round 2)."""
    n = len(pairs)
    if n == 0:
        return {"kappa": None, "reason": empty_reason, "n_items": 0,
                "observed_agreement": None, "expected_agreement": None}
    first = Counter(a for a, _ in pairs)
    second = Counter(b for _, b in pairs)
    observed = sum(a == b for a, b in pairs) / n
    expected = sum(first[c] * second[c] for c in set(first) | set(second)) / (n * n)
    result = {"n_items": n, "observed_agreement": round(observed, 6),
              "expected_agreement": round(expected, 6)}
    # p_e == 1 means both rounds used one identical category for everything: kappa is 0/0.
    if abs(1.0 - expected) < 1e-12:
        return {"kappa": None, "reason": KAPPA_NULL_EXPECTED_ONE, **result}
    return {"kappa": round((observed - expected) / (1.0 - expected), 6), "reason": None, **result}


def _validate_record(record: Mapping[str, Any], context: str) -> list[CharacterSpan]:
    text = record.get("text")
    if not isinstance(text, str):
        raise ValueError(f"{context}: missing text")
    system = record.get("address_system")
    if system is not None and system not in ADDRESS_SYSTEMS:
        raise ValueError(f"{context}: invalid address_system {system!r}")
    spans = to_character_spans(record.get("spans", []), text)
    issues = validate_span_integrity(spans, text)
    if issues:
        raise ValueError(f"{context}: span integrity issues: {issues}")
    return spans


def _t1_block(t1_pairs: list[tuple[str, str, str]], counts: Counter) -> dict[str, Any]:
    confusion = {g: {p: 0 for p in ADDRESS_SYSTEMS} for g in ADDRESS_SYSTEMS}
    for _, first, second in t1_pairs:
        confusion[first][second] += 1
    eligible = len(t1_pairs)
    agree = sum(first == second for _, first, second in t1_pairs)
    kappa = cohen_kappa([(a, b) for _, a, b in t1_pairs], empty_reason=KAPPA_NULL_NO_ELIGIBLE)
    return {
        "eligible": eligible,
        "agree": agree,
        "disagree": eligible - agree,
        "agreement": round(agree / eligible, 6) if eligible else None,
        "agreement_status": None if eligible else NO_SUPPORT,
        "kappa": kappa,
        "null_round1_only": counts["null_round1_only"],
        "null_round2_only": counts["null_round2_only"],
        "null_both": counts["null_both"],
        "masked": counts["masked"],
        "support_round1": {s: sum(r[1] == s for r in t1_pairs) for s in ADDRESS_SYSTEMS},
        "support_round2": {s: sum(r[2] == s for r in t1_pairs) for s in ADDRESS_SYSTEMS},
        "confusion_round1_rows_round2_cols": confusion,
        "disagreement_sample_ids": sorted(sid for sid, a, b in t1_pairs if a != b),
        "definition": "Eligible = address_system non-null in both rounds and not masked; masks never remove T0 spans",
    }


def score_intra_annotator(
    round1: Mapping[str, Mapping[str, Any]],
    round2: Mapping[str, Mapping[str, Any]],
    timestamps: Mapping[str, tuple[Any, Any]],
    t1_masked_ids: Sequence[str] = (),
    min_gap_hours: float = MIN_GAP_HOURS,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Score round 2 against round 1 for samples keyed by original sample_id.

    ``timestamps[sample_id] = (round1_time, round2_time)``. A sample whose
    rounds are closer than ``min_gap_hours`` is excluded from every metric and
    listed with its reason.
    """
    masked = set(t1_masked_ids)
    if len(masked) != len(t1_masked_ids):
        raise ValueError("Duplicate IDs in T1 mask")
    all_ids = sorted(set(round1) | set(round2))
    unknown_mask = sorted(masked - set(all_ids))
    if unknown_mask:
        raise ValueError(f"T1 mask IDs absent from both rounds: {unknown_mask}")

    per_sample: list[dict[str, Any]] = []
    valid: list[tuple[str, str, list[CharacterSpan], list[CharacterSpan]]] = []
    gaps: list[float] = []
    for sample_id in all_ids:
        row: dict[str, Any] = {"sample_id": sample_id, "status": "valid", "gap_hours": None}
        per_sample.append(row)
        if sample_id not in round1 or sample_id not in round2:
            row["status"] = "missing_round1" if sample_id not in round1 else "missing_round2"
            continue
        first, second = round1[sample_id], round2[sample_id]
        spans1 = _validate_record(first, f"{sample_id}/round1")
        spans2 = _validate_record(second, f"{sample_id}/round2")
        if first["text"] != second["text"]:
            row["status"] = "text_mismatch"
            continue
        # Offsets index the exported string; NFC-normalising here would shift them, so
        # a non-NFC text (combining diacritics) is excluded and listed instead.
        if not unicodedata.is_normalized("NFC", first["text"]):
            row["status"] = "text_not_nfc"
            continue
        stamp = timestamps.get(sample_id)
        try:
            if stamp is None:
                raise ValueError("no timestamp")
            gap = (parse_timestamp(stamp[1]) - parse_timestamp(stamp[0])).total_seconds() / 3600
        except ValueError as exc:
            row["status"] = "missing_or_invalid_timestamp"
            row["detail"] = str(exc)
            continue
        row["gap_hours"] = round(gap, 3)
        if gap < 0:
            row["status"] = "round2_before_round1"
            continue
        # Isolation gate: a short gap measures memory of round 1, not stability.
        if gap < min_gap_hours:
            row["status"] = "gap_below_min_hours"
            continue
        gaps.append(gap)
        valid.append((sample_id, first["text"], spans1, spans2))
        row["address_system_round1"] = first.get("address_system")
        row["address_system_round2"] = second.get("address_system")

    by_id = {row["sample_id"]: row for row in per_sample}

    # Exact span: round 1 = gold, round 2 = prediction; T1 left to the block below.
    golds = [{"sample_id": sid, "text": text, "spans": [s.to_dict() for s in s1], "address_system": None}
             for sid, text, s1, _ in valid]
    predictions = [SpanModelOutput(sample_id=sid, raw_text=text, spans=s2) for sid, text, _, s2 in valid]
    span_metrics = compute_exact_span_metrics(predictions, golds) if valid else None
    if span_metrics is not None:
        for sid, text, s1, s2 in valid:
            sample_eval = evaluate_single_sample_spans(s2, s1, raw_text=text)
            by_id[sid].update(tp=sample_eval["tp_count"], fp=sample_eval["fp_count"], fn=sample_eval["fn_count"])

    # Token-level kappa over the pooled tokens of all valid samples.
    token_pairs: list[tuple[str, str]] = []
    alignment_errors: list[dict[str, Any]] = []
    for sid, text, s1, s2 in valid:
        labels1, errors1 = token_labels(text, s1)
        labels2, errors2 = token_labels(text, s2)
        alignment_errors += [{"sample_id": sid, "round": 1, **e} for e in errors1]
        alignment_errors += [{"sample_id": sid, "round": 2, **e} for e in errors2]
        by_id[sid]["token_alignment_errors"] = len(errors1) + len(errors2)
        token_pairs += list(zip(labels1, labels2))
    if alignment_errors:
        token_kappa = {"kappa": None, "reason": KAPPA_NOT_MEASURED_ALIGNMENT,
                       "n_items": len(token_pairs), "alignment_errors": alignment_errors}
    elif not valid:
        token_kappa = cohen_kappa([], empty_reason=KAPPA_NULL_NO_VALID_SAMPLES)
    else:
        token_kappa = cohen_kappa(token_pairs)
        token_kappa["label_support_round1"] = dict(sorted(Counter(a for a, _ in token_pairs).items()))
        token_kappa["label_support_round2"] = dict(sorted(Counter(b for _, b in token_pairs).items()))

    # T1 agreement only where both rounds are eligible.
    t1_counts: Counter = Counter()
    t1_pairs: list[tuple[str, str, str]] = []
    for sid, _, _, _ in valid:
        a, b = by_id[sid]["address_system_round1"], by_id[sid]["address_system_round2"]
        if sid in masked:
            t1_counts["masked"] += 1
            by_id[sid]["t1_status"] = "masked"
        elif a is None or b is None:
            key = "null_both" if a is None and b is None else ("null_round1_only" if a is None else "null_round2_only")
            t1_counts[key] += 1
            by_id[sid]["t1_status"] = key
        else:
            t1_pairs.append((sid, a, b))
            by_id[sid]["t1_status"] = "agree" if a == b else "disagree"

    status_counts = Counter(row["status"] for row in per_sample)
    n_valid = len(valid)
    report = {
        "metric_version": METRIC_VERSION,
        "pass_fail_threshold": None,
        "sample_coverage": {
            "samples_seen": len(all_ids),
            "valid": n_valid,
            "status_counts": dict(sorted(status_counts.items())),
            "excluded": [{k: row.get(k) for k in ("sample_id", "status", "gap_hours", "detail") if k in row}
                         for row in per_sample if row["status"] != "valid"],
            "min_gap_hours": min_gap_hours,
            "gap_hours_valid": {
                "min": round(min(gaps), 3) if gaps else None,
                "median": round(median(gaps), 3) if gaps else None,
                "max": round(max(gaps), 3) if gaps else None,
            },
            "small_sample": n_valid < SMALL_SAMPLE_THRESHOLD,
            "small_sample_note": (f"Only {n_valid} valid samples (< {SMALL_SAMPLE_THRESHOLD}); report as small sample"
                                  if n_valid < SMALL_SAMPLE_THRESHOLD else None),
        },
        "t0_exact_span": (
            {"reference": "round1", "prediction": "round2",
             "micro": span_metrics["t0_exact_span"]["micro"],
             "per_label": span_metrics["t0_exact_span"]["per_label"],
             "macro_gold_supported_labels": span_metrics["t0_exact_span"]["macro_gold_supported_labels"],
             "diagnostics": span_metrics["t0_exact_span"]["diagnostics"]}
            if span_metrics else {"status": NO_SUPPORT}
        ),
        "t0_token_kappa": token_kappa,
        "t1_agreement": _t1_block(t1_pairs, t1_counts),
        "interpretation_limits": [
            "Stratified repeat set is purposive, not representative of the corpus",
            "Agreement may be inflated by memory of round 1; see gap_hours_valid",
            "Pre-adjudication rounds only; adjudicated labels are never read",
        ],
    }
    return report, per_sample
