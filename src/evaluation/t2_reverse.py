"""T2 new -> old with street evidence and abstention (package A2).

The reverse direction is structurally ambiguous: a new ward is fed by 3.2 old
wards on average, so any rule that always picks one old ward is mostly a silent
error.  This module adds, on top of ``t2_lookup`` (reused, not rewritten):

* an old-side street index ``street_key -> old units`` built from the OSM
  snapshot of 30/06/2025 (old administrative labels), with the same text-level
  leakage filters as WP1 plus an element-id filter (the snapshot has OSM ids);
* ``resolve_street_reverse``: narrow the old candidates of a new ward with the
  street index, optionally with the nearest same-parity house number, and return
  an answer together with a declared confidence tuple;
* ``risk_coverage``: answer only when the confidence passes a threshold,
  abstain with a warning otherwise.

Administrative caveats kept explicit here:

* Index rows are accepted only when their (province, district, ward) resolves
  at N2 to exactly one old unit of ``edges.csv``; no fuzzy match, no alias other
  than ``administrative_alias.py`` (via ``T2Table.match_old``).
* A street label in OSM is evidence about where neighbours were tagged, not a
  legal boundary; a ward boundary often follows a street, which is why the house
  number step requires the same parity (odd/even side) and never decides ties.

Systems see only new-address text fields (province, ward, house number, street);
gold columns are read by the scorer only.  ``pycrfsuite``/``torch``/numpy are not
imported here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable, Sequence

from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.t2_lookup import (
    REASON_AMBIGUOUS,
    Candidate,
    Resolution,
    T2Table,
    choose_default,
    street_key,
)

RULE_VERSION = "t2-reverse-v1"
STREET_REV_MAIN = "T2-STREET-REV-MAIN"
STREET_REV_ABSTAIN = "T2-STREET-REV-ABSTAIN"
STREET_REV_STRONG = "T2-STREET-REV-STRONG"
STREET_REV_HN = "T2-STREET-REV-HN-ABSTAIN"
STREET_REV_SCORE = "T2-STREET-REV-SCORE"
REASON_LOW_EVIDENCE = "LOW_EVIDENCE"

# Declared before scoring (manifest): STRONG needs at least this many index rows on the answer.
STRONG_MIN_SUPPORT = 3

REQUIRED_SNAPSHOT_COLUMNS = ("OSM_Type", "OSM_ID", "SoNha", "TenDuong", "PhuongXa", "QuanHuyen", "TinhThanh",
                             "ChuoiDiaChi")

_LEADING_INT = re.compile(r"^\s*(?:số\s*)?(\d+)", re.I)

# Evidence classes, from strongest to none.
EVIDENCE_UNIQUE = "unique_candidate"
EVIDENCE_STREET = "street_decisive"
EVIDENCE_HOUSE = "house_nearest"
EVIDENCE_PLURALITY = "street_plurality"
EVIDENCE_NONE = "none"


def house_int(value: object) -> int | None:
    """Leading integer of a house number ('12C' -> 12, '29-30' -> 29); None when absent."""
    match = _LEADING_INT.match(str(value or ""))
    return int(match.group(1)) if match else None


def element_id(row: dict[str, str]) -> str:
    return f"{(row.get('OSM_Type') or '').strip()}:{(row.get('OSM_ID') or '').strip()}"


@dataclass
class ReverseStreetIndex:
    """``street_key -> [(old unit key, house int or None)]`` over kept snapshot rows."""

    by_street: dict[str, list[tuple[tuple, int | None]]] = field(default_factory=dict)
    # What was kept, for leak audits independent of the counters.
    kept_ids: set[str] = field(default_factory=set)
    kept_texts: set[str] = field(default_factory=set)
    kept_pairs: set[tuple[str, str]] = field(default_factory=set)
    report: dict = field(default_factory=dict)

    def support(self, street: object, keys: Iterable[tuple]) -> dict[tuple, int]:
        wanted = set(keys)
        counts: dict[tuple, int] = {}
        for key, _ in self.by_street.get(street_key(street), []):
            if key in wanted:
                counts[key] = counts.get(key, 0) + 1
        return counts

    def has_street(self, street: object) -> bool:
        return bool(self.by_street.get(street_key(street)))


def build_reverse_street_index(
    table: T2Table,
    snapshot_rows: Sequence[dict[str, str]],
    exclude_ids: set[str],
    exclude_texts: set[str],
    exclude_pairs: set[tuple[str, str]] | None,
    level: str = "N2",
) -> ReverseStreetIndex:
    """Old-side street index with leakage filters.

    Filters (applied in this order, each counted):
    (i) element id in ``exclude_ids`` (the Data 07 elements themselves, or the
    whole OSM diff set for the stricter sensitivity variant);
    (ii) normalised ``ChuoiDiaChi`` equal to a Data 07 address;
    (iii) when ``exclude_pairs`` is given, (house number, ``street_key``) equal to a
    pair of any Data 07 address.  Neighbours on the same street remain.
    """
    index = ReverseStreetIndex()
    counters = {
        "rows_in": 0, "no_street": 0, "no_ward": 0, "no_unique_old_unit": 0,
        "dropped_id_overlap": 0, "dropped_text_overlap": 0, "dropped_pair_overlap": 0, "kept": 0,
    }
    for row in snapshot_rows:
        counters["rows_in"] += 1
        street = street_key(row.get("TenDuong", ""))
        if not street:
            counters["no_street"] += 1
            continue
        ward = (row.get("PhuongXa") or "").strip()
        if not ward:
            counters["no_ward"] += 1
            continue
        edges, _ = table.match_old(level, (row.get("TinhThanh") or "").strip(),
                                   (row.get("QuanHuyen") or "").strip(), ward)
        units = {e.old_entity_id for e in edges}
        # Only rows that name exactly one old unit of the official table are evidence.
        if len(units) != 1:
            counters["no_unique_old_unit"] += 1
            continue
        if element_id(row) in exclude_ids:
            counters["dropped_id_overlap"] += 1
            continue
        if normalize_for_overlap(row.get("ChuoiDiaChi", "")) in exclude_texts:
            counters["dropped_text_overlap"] += 1
            continue
        if exclude_pairs is not None:
            pair = (normalize_for_overlap(row.get("SoNha", "")), street)
            if pair in exclude_pairs:
                counters["dropped_pair_overlap"] += 1
                continue
        index.by_street.setdefault(street, []).append((edges[0].old_key, house_int(row.get("SoNha"))))
        index.kept_ids.add(element_id(row))
        index.kept_texts.add(normalize_for_overlap(row.get("ChuoiDiaChi", "")))
        index.kept_pairs.add((normalize_for_overlap(row.get("SoNha", "")), street))
        counters["kept"] += 1
    index.report = {
        **counters,
        "distinct_streets": len(index.by_street),
        "distinct_street_unit_pairs": sum(len({k for k, _ in v}) for v in index.by_street.values()),
        "strict_pair_filter": exclude_pairs is not None,
        "excluded_ids": len(exclude_ids),
    }
    return index


def nearest_house_candidate(index: ReverseStreetIndex, street: object, house: object,
                            keys: Iterable[tuple]) -> tuple | None:
    """Old unit of the nearest same-parity house on the same street; None on ties or no data."""
    query = house_int(house)
    if query is None:
        return None
    wanted = set(keys)
    best: dict[tuple, int] = {}
    for key, number in index.by_street.get(street_key(street), []):
        if key not in wanted or number is None or number % 2 != query % 2:
            continue
        distance = abs(number - query)
        if key not in best or distance < best[key]:
            best[key] = distance
    if not best:
        return None
    nearest = min(best.values())
    winners = [k for k, d in best.items() if d == nearest]
    return winners[0] if len(winners) == 1 else None


@dataclass(frozen=True)
class ReverseDecision:
    """System-side output for one query, before any abstention threshold."""

    candidates: tuple[Candidate, ...]
    reason: str  # '' or NO_MATCH / NON_ATOMIC from the lookup
    answer: Candidate | None
    evidence: str
    purity: float  # share of street support (over candidates) on the answer; 1.0 for unique, 0.0 for none
    support: int  # index rows on the answer's old unit
    total_support: int
    narrowed: int  # candidates with any street support
    house_answer: Candidate | None  # nearest same-parity house winner among narrowed, if any
    supported: tuple = ()  # old unit keys with any street support

    def confidence(self) -> tuple[int, float, int]:
        """Declared ordering: unique > street evidence by (purity, support) > none."""
        if self.evidence == EVIDENCE_UNIQUE:
            return (2, 1.0, 0)
        if self.evidence in (EVIDENCE_STREET, EVIDENCE_PLURALITY):
            return (1, self.purity, self.support)
        return (0, 0.0, 0)


def decide_reverse(table: T2Table, index: ReverseStreetIndex, level: str, fields: dict,
                   house: str, street: str) -> ReverseDecision:
    """Candidates of the new ward, then street support; ties fall back to DEFAULT-MAIN order."""
    cands, reason, _ = table.new_to_old_candidates(level, fields.get("province", ""), fields.get("ward", ""))
    cands = tuple(cands)
    if reason:
        return ReverseDecision(cands, reason, None, EVIDENCE_NONE, 0.0, 0, 0, 0, None)
    if len(cands) == 1:
        return ReverseDecision(cands, "", cands[0], EVIDENCE_UNIQUE, 1.0, 0, 0, 1, None)
    support = index.support(street, (c.key for c in cands))
    total = sum(support.values())
    narrowed = [c for c in cands if support.get(c.key, 0) > 0]
    house_key = nearest_house_candidate(index, street, house, (c.key for c in narrowed)) if len(narrowed) > 1 else None
    house_answer = next((c for c in narrowed if c.key == house_key), None)
    if not narrowed:
        return ReverseDecision(cands, "", choose_default(cands, "main"), EVIDENCE_NONE, 0.0, 0, 0, 0, None)
    top = max(support.get(c.key, 0) for c in narrowed)
    tied = [c for c in narrowed if support.get(c.key, 0) == top]
    answer = tied[0] if len(tied) == 1 else choose_default(tied, "main")
    evidence = EVIDENCE_STREET if len(narrowed) == 1 else EVIDENCE_PLURALITY
    return ReverseDecision(cands, "", answer, evidence, top / total, top, total, len(narrowed), house_answer,
                           tuple(c.key for c in narrowed))


def _abstain(system: str, d: ReverseDecision, reason: str, flags: dict) -> Resolution:
    return Resolution(system, "ABSTAIN", reason, list(d.candidates), None, True, flags)


def _flags(d: ReverseDecision) -> dict:
    return {"evidence": d.evidence, "purity": round(d.purity, 6), "support": d.support,
            "total_support": d.total_support, "narrowed": d.narrowed,
            "house_answer": d.house_answer.cid if d.house_answer else None}


def apply_reverse_system(system: str, d: ReverseDecision, threshold: tuple | None = None) -> Resolution:
    """Turn a decision into a resolution for one declared system.

    * MAIN: street decisive -> answer; otherwise DEFAULT-MAIN over the narrowed
      pool (or all candidates); never abstains (WP1 T2-STREET analogue).
    * ABSTAIN: answer only for a unique candidate or decisive street evidence.
    * STRONG: ABSTAIN with at least ``STRONG_MIN_SUPPORT`` index rows.
    * HN-ABSTAIN: ABSTAIN, plus the nearest same-parity house when the street
      leaves several candidates.
    * SCORE: answer iff ``confidence() >= threshold``.
    Abstentions carry a warning, so they are never silent errors.
    """
    flags = _flags(d)
    if d.reason:
        return _abstain(system, d, d.reason, flags)
    cands = list(d.candidates)
    if d.evidence == EVIDENCE_UNIQUE:
        return Resolution(system, "ANSWER", "OK_UNIQUE", cands, d.answer, False, flags)
    if system == STREET_REV_MAIN:
        if d.evidence == EVIDENCE_STREET:
            return Resolution(system, "ANSWER", "STREET_EVIDENCE", cands, d.answer, False, flags)
        # Same fallback as WP1 T2-STREET: DEFAULT-MAIN over the narrowed pool when the street narrows.
        pool = [c for c in cands if c.key in d.supported] or cands
        return Resolution(system, "ANSWER", "DEFAULT_PICK_MAIN", cands, choose_default(pool, "main"), False,
                          dict(flags, fallback_used=True))
    if system in (STREET_REV_ABSTAIN, STREET_REV_STRONG):
        min_support = STRONG_MIN_SUPPORT if system == STREET_REV_STRONG else 1
        if d.evidence == EVIDENCE_STREET and d.support >= min_support:
            return Resolution(system, "ANSWER", "STREET_EVIDENCE", cands, d.answer, False, flags)
        return _abstain(system, d, REASON_LOW_EVIDENCE if d.evidence != EVIDENCE_NONE else REASON_AMBIGUOUS, flags)
    if system == STREET_REV_HN:
        if d.evidence == EVIDENCE_STREET:
            return Resolution(system, "ANSWER", "STREET_EVIDENCE", cands, d.answer, False, flags)
        if d.house_answer is not None:
            return Resolution(system, "ANSWER", "HOUSE_EVIDENCE", cands, d.house_answer, False,
                              dict(flags, evidence=EVIDENCE_HOUSE))
        return _abstain(system, d, REASON_LOW_EVIDENCE if d.evidence != EVIDENCE_NONE else REASON_AMBIGUOUS, flags)
    if system == STREET_REV_SCORE:
        if threshold is None:
            raise ValueError("SCORE needs a threshold")
        if d.confidence() >= tuple(threshold):
            return Resolution(system, "ANSWER", "SCORE_ABOVE_THRESHOLD", cands, d.answer, False, flags)
        return _abstain(system, d, REASON_LOW_EVIDENCE, flags)
    raise ValueError(f"unknown reverse system {system!r}")
