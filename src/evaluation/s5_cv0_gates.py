"""Pure helpers for the Sprint 5 CV0 unlabeled counting gates (PhoBERT-CRF street spans, 4-5 ward sets)."""

from src.evaluation.t2_lookup import street_key

MIN_TOUCH_M = 30.0  # metres of street inside new ward and candidate polygon (as classify_row, buffer 50)


def has_no_information(outcome: dict) -> bool:
    """Frozen PRIMARY+S1 gave neither a single answer nor a set (set_size 0)."""
    return not outcome["answered"] and outcome["set_size"] == 0


def has_information(outcome: dict) -> bool:
    """Answered, or a set of >= 1 ward: the numerator of the reported information coverage."""
    return bool(outcome["answered"]) or outcome["set_size"] >= 1


def street_key_from_spans(text: str, spans: list[dict]) -> str:
    """Normalized key of the first TenDuong span; '' when there is none."""
    for span in sorted(spans, key=lambda s: s["start"]):
        if span["label"] == "TenDuong":
            return street_key(text[span["start"]:span["end"]])
    return ""


def evidence_set(touched: set, indexed: set, without_polygon: set) -> set:
    """Old wards the evidence cannot exclude.

    Needs real evidence (a touched or index-supported ward).  Candidates without an old polygon cannot be
    excluded by geometry, so they stay in the set; the set is a superset of what the evidence supports.
    """
    if not touched and not indexed:
        return set()
    return set(touched) | set(indexed) | set(without_polygon)


def narrows(evidence: set, candidate_count: int, low: int, high: int) -> bool:
    """Set size within [low, high] and strictly smaller than the full candidate list (>= 1 excluded)."""
    return low <= len(evidence) <= high and len(evidence) < candidate_count


def coverage_upper_bound(informative: int, extra_rows: int, scored: int) -> float | None:
    """(informative + extra) / scored; every extra row is assumed to gain information (no accuracy claim)."""
    return round((informative + extra_rows) / scored, 4) if scored else None


def gate_status(count: int, gate: int) -> str:
    return "PASS" if count >= gate else "FAIL"
