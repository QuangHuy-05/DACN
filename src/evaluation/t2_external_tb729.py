"""T2 new -> old on an address source independent of OSM: the TB729 office table of Hà Nội (package A14).

Every TB729 row (Sprint 4 transcription ``tb729_candidates_20261019_v2``, data/interim only) gives the address of a
ward or commune office in the NEW system, followed by "(địa chỉ cũ: ...)" with the old ward and old district.  The
old part is written by the city, not taken from OSM tags, so it is a gold label independent of the OSM loop of Data 07
(labels, neighbour points and streets from OSM).  This module only parses text, declared before scoring:

* system input = the NEW part only (text), province = Thành phố Hà Nội (the document is the city's);
* the new ward is the last "phường|xã|thị trấn <name>" of the new part; the head before it gives house number and
  street; lane addresses ("ngõ 6 phố X") keep the street X but drop the house number (it numbers the lane);
  village / lot addresses (thôn, xóm, tổ dân phố, khu, lô ...) have no street;
* gold = the last old ward and the last district of the old part, matched in the official table at N2 to exactly one
  old unit; anything else is unresolved and left out of the scored rows (counted).

Nothing here reads OSM or polygons.  Addresses stay in data/interim; outputs keep row ids, codes and counts.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.t2_lookup import T2Table, street_key

RULE_VERSION = "t2-external-tb729-v1"

PROVINCE = "Thành phố Hà Nội"

KIND_STREET = "STREET"
KIND_LANE = "STREET_LANE"  # house number numbers the lane, not the street: not used
KIND_NO_STREET = "NO_STREET"  # village, residential group, lot, urban area
KIND_NO_WARD = "NO_WARD"  # the new part does not name its ward: the system has no new ward to start from

_TYPES = {"phường": "Phường", "xã": "Xã", "thị trấn": "Thị trấn"}
# Ward of the NEW part: the last match.  "thị xã" is a district type of the old system and never a ward.
NEW_WARD_RE = re.compile(r"(?<!thị )\b(phường|xã|thị trấn)\s+([^,().]+?)\s*(?=,|\(|\)|\.|;|$)", re.IGNORECASE)
# Old part (same patterns as scripts/80 split check): last ward and last district.
OLD_WARD_RE = re.compile(r"(?<!thị )\b(phường|xã|thị trấn)\s+([^,().]+?)\s*(?=,|\)|\.|$)", re.IGNORECASE)
OLD_DISTRICT_RE = re.compile(r"\b(quận|huyện|thị xã)\s+([^,().]+?)\s*(?=,|\)|\.|$)", re.IGNORECASE)
HOUSE_RE = re.compile(r"^(?:số\s*)?(\d+[a-zA-Z]?(?:[/\-]\d+[a-zA-Z]?)*)(?=[\s,]|$)\s*,?\s*(.*)$", re.IGNORECASE)
LANE_RE = re.compile(r"^(?:ngõ|ngách|hẻm|kiệt)\b", re.IGNORECASE)
LANE_PREFIX_RE = re.compile(r"^(?:(?:ngõ|ngách|hẻm|kiệt)\s+\S+\s*)+", re.IGNORECASE)
STREET_WORD_RE = re.compile(r"\b(?:phố|đường)\s+", re.IGNORECASE)
NO_STREET_RE = re.compile(r"^(?:thôn|xóm|đội|tổ dân phố|tổ|tdp|tiểu khu|khu|lô|cụm|ấp|bản|làng|kđt)\b", re.IGNORECASE)


@dataclass(frozen=True)
class NewQuery:
    kind: str
    ward: str  # "Phường X" / "Xã X" ('' when NO_WARD)
    province: str
    house: str  # '' when absent or a lane number
    street: str  # '' when no street

    def fields(self) -> dict:
        return {"province": self.province, "district": "", "ward": self.ward}


def _unit(kind: str, name: str) -> str:
    return f"{_TYPES[kind.lower()]} {' '.join(name.split())}"


# Tone placement in open syllables differs between the old and the new spelling convention (hoà / hòa, thuỵ / thụy);
# the official table mixes both.  Lookups try the text as written first, then the other placements (as script 80
# does when it compares); nothing is rewritten in the outputs.
_OLD_TO_NEW = {"oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa", "oè": "òe", "oé": "óe", "oẻ": "ỏe",
               "oẽ": "õe", "oẹ": "ọe", "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy"}
_NEW_TO_OLD = {v: k for k, v in _OLD_TO_NEW.items()}
_LETTER = "a-zA-Zà-ỹÀ-Ỹđ"


def _swap(text: str, table: dict) -> str:
    pattern = re.compile(rf"(?<![qQ])({'|'.join(map(re.escape, table))})(?![{_LETTER}])", re.IGNORECASE)

    def repl(m):
        src = m.group(1)
        out = table[src.lower()]
        return out[0].upper() + out[1:] if src[0].isupper() else out

    return pattern.sub(repl, text)


def tone_variants(text: str) -> list[str]:
    """[as written, new placement, old placement], without duplicates."""
    return list(dict.fromkeys([text, _swap(text, _OLD_TO_NEW), _swap(text, _NEW_TO_OLD)]))


def parse_new(text: str, province: str = PROVINCE) -> NewQuery:
    """System input of one row: new ward, house number and street from the new part only."""
    text = " ".join(str(text).split())
    matches = list(NEW_WARD_RE.finditer(text))
    if not matches:
        return NewQuery(KIND_NO_WARD, "", province, "", "")
    m = matches[-1]
    ward = _unit(m.group(1), m.group(2))
    head = text[:m.start()].strip(" ,;")
    segments = [s.strip() for s in head.split(",") if s.strip()]
    if not segments:
        return NewQuery(KIND_NO_STREET, ward, province, "", "")
    house, rest = "", segments[0]
    hm = HOUSE_RE.match(segments[0])
    if hm:
        house, rest = hm.group(1), hm.group(2).strip(" ,")
        if not rest and len(segments) > 1:
            rest = segments[1]
    if not rest or NO_STREET_RE.match(rest):
        return NewQuery(KIND_NO_STREET, ward, province, house, "")
    if LANE_RE.match(rest):
        parts = STREET_WORD_RE.split(rest)
        street = parts[-1].strip() if len(parts) > 1 else LANE_PREFIX_RE.sub("", rest).strip()
        if not street:
            return NewQuery(KIND_NO_STREET, ward, province, "", "")
        return NewQuery(KIND_LANE, ward, province, "", street)
    return NewQuery(KIND_STREET, ward, province, house, rest)


@dataclass(frozen=True)
class OldGold:
    status: str  # RESOLVED / NO_OLD_PART / NOT_PARSED / NOT_IN_TABLE / AMBIGUOUS
    key: tuple | None = None
    ward: str = ""
    district: str = ""


def parse_old_gold(table: T2Table, old_text: str, province: str = PROVINCE, level: str = "N2") -> OldGold:
    """Gold old unit: last ward and last district of the old part, exactly one old unit of the official table."""
    old_text = " ".join(str(old_text or "").split())
    if not old_text:
        return OldGold("NO_OLD_PART")
    wards = OLD_WARD_RE.findall(old_text)
    dists = OLD_DISTRICT_RE.findall(old_text)
    if not wards or not dists:
        return OldGold("NOT_PARSED")
    ward = _unit(*wards[-1])
    dtype, dname = dists[-1]
    district = f"{dtype[0].upper()}{dtype[1:].lower()} {' '.join(dname.split())}"
    edges = []
    for w in tone_variants(ward):
        for d in tone_variants(district):
            edges, _ = table.match_old(level, province, d, w)
            if edges:
                break
        if edges:
            break
    units = {e.old_entity_id for e in edges}
    if not units:
        return OldGold("NOT_IN_TABLE", None, ward, district)
    if len(units) > 1:
        return OldGold("AMBIGUOUS", None, ward, district)
    return OldGold("RESOLVED", edges[0].old_key, ward, district)


def old_house_street(old_text: str) -> tuple[str, str]:
    """(house, street) of the old part, for the pair leak filter only."""
    old_text = " ".join(str(old_text or "").split())
    m = list(OLD_WARD_RE.finditer(old_text))
    head = old_text[:m[-1].start()] if m else old_text
    q = parse_new(f"{head.strip(' ,')}, phường X")
    return q.house, q.street


def leak_sets(new_texts: list[str], old_texts: list[str], queries: list[NewQuery]) -> tuple[set[str], set[tuple[str, str]]]:
    """Normalised texts and (house, street_key) pairs of the TB729 rows (new and old parts).

    An OSM snapshot element with one of these texts or pairs may be the office itself: the index and the POINT layer
    drop it (L1-TB: texts; L2-TB: texts and pairs, the main filter), as A2 drops the Data 07 elements.
    """
    texts = {normalize_for_overlap(t) for t in [*new_texts, *old_texts] if t}
    pairs = set()
    for q in queries:
        if q.house and q.street:
            pairs.add((normalize_for_overlap(q.house), street_key(q.street)))
    for t in old_texts:
        h, s = old_house_street(t)
        if h and s:
            pairs.add((normalize_for_overlap(h), street_key(s)))
    return texts - {""}, pairs


def transfer_verdict(data07_accuracy: float | None, ci_low: float | None, ci_high: float | None) -> str:
    """Declared: is the Data 07 out-of-fold accuracy-when-answered inside the TB729 cluster CI?"""
    if data07_accuracy is None or ci_low is None or ci_high is None:
        return "NOT_EVALUABLE"
    if ci_high < data07_accuracy:
        return "LOWER_ON_TB729"
    if ci_low > data07_accuracy:
        return "HIGHER_ON_TB729"
    return "CONSISTENT"


def new_candidates(table: T2Table, query: NewQuery, level: str = "N2"):
    """(candidates, reason, ward as matched): the new ward as written, then the other tone placements."""
    cands, reason = [], "NO_MATCH"
    for w in tone_variants(query.ward) if query.ward else [""]:
        cands, reason, _ = table.new_to_old_candidates(level, query.province, w)
        if not reason:
            return cands, reason, w
    return cands, reason, query.ward
