"""A20: guards for B1 (old unit name in the head of a no-street new address), report 59.

B1 (report 52, ``t2_parity_side.name_in_text``) answers with the only old-ward candidate whose bare name appears as
a whole phrase in the head text.  On bank branches (A19, report 58) it also matched names of urban areas, industrial
parks and building projects ("KĐT Nghĩa Đô", "KCN Tân Tạo", "... City") which sit in a NEIGHBOURING old ward.

* ``MODE_BLOCK``: drop an occurrence when the same comma segment has a project/facility marker BEFORE the name, or an
  English brand word right AFTER it.
* ``MODE_SETTLE``: keep an occurrence only when a settlement or unit word stands IMMEDIATELY before the name.
* ``MODE_PLAIN``: the original B1 (any occurrence).

The answer is the candidate with at least one kept occurrence, when exactly one candidate qualifies.
Word lists are fixed in report 59 before any counting.  Pure functions; nothing here reads gold labels.
"""

from __future__ import annotations

import re

RULE_VERSION = "t2-b1-guard-v1"
MODE_PLAIN, MODE_BLOCK, MODE_SETTLE = "B1", "B1-BLOCK", "B1-SETTLE"

PROJECT_MARKERS = (
    "khu đô thị", "kđt",
    "khu công nghiệp", "kcn", "cụm công nghiệp", "ccn", "khu chế xuất", "kcx", "khu kinh tế", "khu công nghệ cao",
    "khu dân cư", "kdc", "khu nhà ở", "khu tái định cư",
    "tòa nhà", "toà nhà", "chung cư", "cao ốc",
    "trung tâm", "tttm", "ttm", "khu thương mại", "khu văn phòng", "dự án",
)
BRAND_WORDS = ("city", "garden", "gardens", "plaza", "tower", "towers", "park", "residence", "residences", "center",
               "centre", "mall", "complex", "riverside", "home", "homes", "land", "villa", "villas", "building")
SETTLEMENT_WORDS = ("thôn", "xóm", "ấp", "bản", "buôn", "làng", "khu phố", "kp", "tổ dân phố", "tdp", "khóm", "khối",
                    "khu vực", "tổ", "xã", "phường", "thị trấn")

_W = r"[\wÀ-ỹ]"


def _phrase(words) -> str:
    return "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))


_MARKER_RE = re.compile(rf"(?<!{_W})(?:{_phrase(PROJECT_MARKERS)})(?!{_W})")
_BRAND_RE = re.compile(rf"^\s*(?:{_phrase(BRAND_WORDS)})(?!{_W})")
_SETTLE_RE = re.compile(rf"(?<!{_W})(?:{_phrase(SETTLEMENT_WORDS)})\s+$")


def _occurrences(segment: str, name: str):
    return list(re.finditer(rf"(?<!{_W}){re.escape(name)}(?!{_W})", segment))


def occurrence_kept(segment: str, start: int, end: int, mode: str) -> bool:
    """Whether the occurrence segment[start:end] counts as evidence under ``mode`` (segment already lower-cased)."""
    if mode == MODE_PLAIN:
        return True
    before, after = segment[:start], segment[end:]
    if mode == MODE_BLOCK:
        return not (_MARKER_RE.search(before) or _BRAND_RE.match(after))
    if mode == MODE_SETTLE:
        return bool(_SETTLE_RE.search(before))
    raise ValueError(f"unknown mode {mode!r}")


def guarded_name_in_text(head: str, candidate_names: dict, mode: str = MODE_BLOCK) -> tuple | None:
    """B1 with a guard: the only candidate with a kept occurrence of its bare name in ``head``, else None.

    candidate_names: key -> bare lower-case name (as built for ``t2_parity_side.name_in_text``).
    """
    text = " ".join(str(head or "").lower().split())
    segments = [s.strip() for s in text.split(",")]
    hits = []
    for key, name in candidate_names.items():
        if not name or name.isdigit():
            continue
        if any(occurrence_kept(seg, m.start(), m.end(), mode) for seg in segments for m in _occurrences(seg, name)):
            hits.append(key)
    return hits[0] if len(hits) == 1 else None
