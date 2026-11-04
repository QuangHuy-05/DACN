"""T2 new -> old on bank-branch address notices (package A15, declaration: docs/sprints/sprint_04/48).

Each row of the Techcombank (QĐ 0418/2025) and VIB (25 provinces, from 01/07/2025) appendices gives the address of
one branch before the reform ("địa chỉ hiện tại", old system) and after it ("địa chỉ mới", new system) for the SAME
site ("không phát sinh thay đổi địa điểm").  The old address is written by the bank, not taken from OSM, so its old
ward is a gold label independent of the OSM loop of Data 07.  This module parses text only (rules declared in
report 48, section 4):

* abbreviations are expanded by a fixed table (TP./Tp. -> thành phố, TX. -> thị xã, TT -> thị trấn, Q. -> quận,
  P. -> phường; Q. and P. only before a space, so "Q.Mobile" stays a name); text in parentheses is dropped;
* the last comma segment is the province (with or without "tỉnh"/"thành phố"); the old district is the single
  district-level unit (quận, huyện, thị xã, thành phố) between the ward and the province; the ward is the last
  "phường|xã|thị trấn|đặc khu <name>" before them; a ward name joined with "và" names two units and is ambiguous;
* numbered wards and districts drop leading zeros (phường 05 -> Phường 5) to match the official table;
* house number and street come from the head before the ward: the last "số <n>" not preceded by a word that makes it
  a lot or street number (đường số, lô số, tờ bản đồ số ...), else a head segment starting with a digit; the street is
  the first following text that starts with đường/phố/đại lộ/quốc lộ, else the first that is not a locality marker
  (khu phố, ấp, tổ, khóm, KDC ...); leading numbers left over from a house range are stripped.

Nothing here reads OSM or polygons.  Addresses stay in data/interim; outputs keep row ids, codes and counts.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

from src.evaluation import t2_external_tb729 as X
from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.t2_lookup import T2Table, street_key

RULE_VERSION = "t2-external-bank-v1"

WARD_TYPES = {"phường": "Phường", "xã": "Xã", "thị trấn": "Thị trấn", "đặc khu": "Đặc khu"}
DISTRICT_TYPES = {"quận": "Quận", "huyện": "Huyện", "thị xã": "Thị xã", "thành phố": "Thành phố"}
PROVINCE_TYPES = {"tỉnh": "Tỉnh", "thành phố": "Thành phố"}

# Fixed abbreviation table (declared in report 48).  Order matters: "TP." before "P.".
_ABBREV = (
    (re.compile(r"\b(?:TP|Tp|tp)\s*\.\s*"), "thành phố "),
    (re.compile(r"\b(?:TP|Tp)\s+(?=[A-ZĐÀ-Ỹ])"), "thành phố "),
    (re.compile(r"\b(?:TX|Tx)\s*\.?\s*(?=[A-ZĐÀ-Ỹ])"), "thị xã "),
    (re.compile(r"\bTT\.?\s+(?=[A-ZĐÀ-Ỹ])"), "thị trấn "),
    (re.compile(r"\bQ\.\s+(?=[A-ZĐÀ-Ỹ0-9])"), "quận "),
    (re.compile(r"\bP\.\s+(?=[A-ZĐÀ-Ỹ0-9])"), "phường "),
)
# Typing slips of the notices, fixed as formatting only: "phườngCái Khế", "Số125", "thành phố. Mỹ Tho".
_GLUE = (
    (re.compile(r"(?<![\wÀ-ỹ])(phường|quận|huyện|xã)(?=[A-ZĐÀ-Ỹ])"), r"\1 "),
    (re.compile(r"(?<![\wÀ-ỹ])([Ss]ố)(?=\d)"), r"\1 "),
    (re.compile(r"(?<![\wÀ-ỹ])(thành phố|tỉnh)\.\s*", re.IGNORECASE), r"\1 "),
)
_PAREN_HOUSE_RE = re.compile(r"^[Ss]ố\s*\d")
_UNIT_WORDS = "phường|xã|thị trấn|đặc khu|quận|huyện|thị xã|thành phố|tỉnh"
_UNIT_RE = re.compile(rf"(?<![\wÀ-ỹ])({_UNIT_WORDS})\s+(?=\S)", re.IGNORECASE)
_PAREN_RE = re.compile(r"\([^()]*\)")
_HOUSE_KW_RE = re.compile(
    r"(?<![\wÀ-ỹ])(?<!đường )(?<!Đường )(?<!lô )(?<!Lô )(?<!khu )(?<!đồ )(?<!đất )(?<!mại )(?<!tầng )(?<!căn )"
    r"[Ss]ố\s+(?:nhà\s+)?(?:số\s+)?(?P<h>\d[\w/.]*(?:\s[A-Z](?=[\s,]|$))?(?:\s*[-–&]\s*\d[\w/.]*)*)(?P<rest>.*)$")
_HOUSE_LEAD_RE = re.compile(r"^(?P<h>\d[\w/.]*(?:\s[A-Z](?=[\s,]|$))?(?:\s*[-–&]\s*\d[\w/.]*)*)(?=[\s,]|$)(?P<rest>.*)$")
_STREET_WORD_RE = re.compile(r"^(?:đường|phố|đại lộ|quốc lộ)\b", re.IGNORECASE)
# A street word inside a candidate ("và số 101 đường Trần Hưng Đạo"), but not "khu phố X".
_STREET_INSIDE_RE = re.compile(r"(?<![\wÀ-ỹ])(?<!khu )(?<!Khu )(?:đường|phố|đại lộ|quốc lộ)\s+\S.*$", re.IGNORECASE)
_LOCALITY_RE = re.compile(r"^(?:kp\s*\d+|khu phố|khu dân cư|kdc|khu|ấp|tổ|khóm|tiểu khu|thôn|xóm|lô|ngã)\b",
                          re.IGNORECASE)
# Leading tokens holding a digit (rest of a house range "2A, 2B, 2D Lê Hồng Phong") or a bare dash are not the street.
_LEADING_NUM_RE = re.compile(r"^(?:(?:\S*\d\S*|[-&])\s+)+")
_ZERO_NUM_RE = re.compile(r"^(phường|quận)\s+0+(\d+)$", re.IGNORECASE)

KIND_STREET = X.KIND_STREET
KIND_LANE = X.KIND_LANE
KIND_NO_STREET = X.KIND_NO_STREET
KIND_NO_WARD = X.KIND_NO_WARD


def _paren(m: re.Match) -> str:
    """A parenthesis holding a house number '(Số 124)' becomes a segment; any other parenthesis is dropped."""
    inner = m.group(0)[1:-1].strip()
    return f", {inner}, " if _PAREN_HOUSE_RE.match(inner) else " "


def normalise(text: object) -> str:
    """NFC, parentheses dropped, abbreviations expanded, glued words split, dashes unified, spaces collapsed."""
    t = unicodedata.normalize("NFC", str(text or ""))
    while _PAREN_RE.search(t):
        t = _PAREN_RE.sub(_paren, t)
    for rx, rep in _ABBREV:
        t = rx.sub(rep, t)
    for rx, rep in _GLUE:
        t = rx.sub(rep, t)
    t = t.replace("–", "-").replace("—", "-")
    t = re.sub(r"\s+-\s+(?=(?:tỉnh|thành phố)\s)", ", ", t, flags=re.IGNORECASE)  # "Tp. Hội An - tỉnh Quảng Nam"
    return " ".join(t.split()).strip(" .;,")


def _segments(text: str) -> list[str]:
    return [s.strip(" .;") for s in text.split(",") if s.strip(" .;")]


@dataclass(frozen=True)
class Unit:
    kind: str  # lower-case type word
    name: str
    seg: int  # segment index

    def label(self, types: dict[str, str]) -> str:
        value = f"{types[self.kind]} {self.name}"
        m = _ZERO_NUM_RE.match(value)
        return f"{m.group(1)} {int(m.group(2))}" if m else value


def _units(segments: list[str]) -> list[Unit]:
    """Every '<type> <name>' in the segments; a name runs to the next type word of the same segment or its end."""
    out = []
    for si, seg in enumerate(segments):
        ms = list(_UNIT_RE.finditer(seg))
        for k, m in enumerate(ms):
            end = ms[k + 1].start() if k + 1 < len(ms) else len(seg)
            name = " ".join(seg[m.end():end].split()).strip(" .;-")
            if name:
                out.append(Unit(m.group(1).lower(), name, si))
    return out


@dataclass(frozen=True)
class Parsed:
    status: str  # OK / NO_WARD / NO_PROVINCE / NOT_PARSED / AMBIGUOUS
    ward: str = ""
    district: str = ""
    province: str = ""
    house: str = ""
    street: str = ""
    kind: str = KIND_NO_WARD
    head: str = ""


def _province(segments: list[str], units: list[Unit]) -> tuple[str, int]:
    """(province, its segment index) from the last segment; '' when the last segment is a ward-level unit."""
    if not segments:
        return "", -1
    last = len(segments) - 1
    on_last = [u for u in units if u.seg == last]
    if on_last:
        u = on_last[-1]
        if u.kind in PROVINCE_TYPES:
            return re.sub(r"\s*-\s*", " - ", u.label(PROVINCE_TYPES)), last  # "Bà Rịa-Vũng Tàu" as in the table
        if u.kind in WARD_TYPES or u.kind in ("quận", "huyện", "thị xã"):
            return "", -1
    return segments[last], last  # bare province name ("Bình Dương", "Thái Nguyên")


def _house_street(head: str) -> tuple[str, str]:
    segs = _segments(head)
    hit = None
    for si in range(len(segs) - 1, -1, -1):
        m = _HOUSE_KW_RE.search(segs[si])
        if m:
            hit = (si, m.group("h"), m.group("rest"))
            break
    if hit is None:
        for si, seg in enumerate(segs):
            m = _HOUSE_LEAD_RE.match(seg)
            if m:
                hit = (si, m.group("h"), m.group("rest"))
                break
    if hit is None:
        return "", ""
    si, house, rest = hit
    candidates = [_LEADING_NUM_RE.sub("", c.strip(" ,")).strip(" ,") for c in [rest] + segs[si + 1:]]
    candidates = [c for c in candidates if c and not re.fullmatch(r"[\d\s\-&,/.]*[A-Za-z]?", c)]
    # Lane candidates ("ngõ 6 phố X") stay whole: the lane rule of A14 keeps the street after the lane token.
    candidates = [c if _STREET_WORD_RE.match(c) or X.LANE_RE.match(c) or not _STREET_INSIDE_RE.search(c)
                  else _STREET_INSIDE_RE.search(c).group(0) for c in candidates]
    street = next((c for c in candidates if _STREET_WORD_RE.match(c)), "")
    if not street:
        street = next((c for c in candidates if not _LOCALITY_RE.match(c)), "")
    return house.strip(), street


def house_key(house: str) -> str:
    return re.sub(r"[\s.]", "", (house or "").replace("–", "-")).upper()


def street_cmp_key(street: str) -> str:
    """street_key with one tone placement (Lũy / Luỹ), for the SAME_SITE comparison only."""
    return street_key(X._swap(street or "", X._OLD_TO_NEW))


def parse_address(text: object, *, old: bool) -> Parsed:
    """Old part: ward, district, province, house, street.  New part: ward, province, house, street (district ignored)."""
    t = normalise(text)
    segs = _segments(t)
    units = _units(segs)
    province, pseg = _province(segs, units)
    if not province:
        return Parsed("NO_PROVINCE")
    before = [u for u in units if u.seg < pseg or (u.seg == pseg and u.kind not in PROVINCE_TYPES)]
    wards = [u for u in before if u.kind in WARD_TYPES]
    if not wards:
        return Parsed("NO_WARD", province=province)
    w = wards[-1]
    after_ward = [u for u in before if (u.seg, units.index(u)) > (w.seg, units.index(w))]
    district = ""
    if old:
        dist = [u for u in after_ward if u.kind in DISTRICT_TYPES]
        if len(dist) != 1 or any(u.kind in WARD_TYPES for u in after_ward):
            return Parsed("NOT_PARSED", province=province)
        district = dist[0].label(DISTRICT_TYPES)
    if re.search(r"\svà\s", f" {w.name} ") or sum(u.kind in WARD_TYPES and u.seg == w.seg for u in units) > 1:
        return Parsed("AMBIGUOUS", province=province)
    ward = w.label(WARD_TYPES)
    seg_text = segs[w.seg]
    m = _UNIT_RE.search(seg_text)
    head_parts = segs[:w.seg] + ([seg_text[:m.start()].strip()] if m and m.start() > 0 else [])
    head = ", ".join(p for p in head_parts if p)
    house, street = _house_street(head)
    if street and X.LANE_RE.match(street):
        parts = X.STREET_WORD_RE.split(street)
        lane_street = parts[-1].strip() if len(parts) > 1 else X.LANE_PREFIX_RE.sub("", street).strip()
        kind, house, street = (KIND_LANE, "", lane_street) if lane_street else (KIND_NO_STREET, "", "")
    else:
        kind = KIND_STREET if street else KIND_NO_STREET
    return Parsed("OK", ward, district, province, house, street, kind, head)


def new_query(text: object) -> tuple[X.NewQuery, Parsed]:
    """System input of one row (new part only)."""
    p = parse_address(text, old=False)
    if p.status != "OK":
        return X.NewQuery(KIND_NO_WARD, "", p.province, "", ""), p
    return X.NewQuery(p.kind, p.ward, p.province, p.house, p.street), p


@dataclass(frozen=True)
class OldGold:
    status: str  # RESOLVED / NOT_PARSED / NOT_IN_TABLE / AMBIGUOUS / NO_WARD / NO_PROVINCE
    key: tuple | None = None
    ward: str = ""
    district: str = ""
    province: str = ""


def parse_old_gold(table: T2Table, old_text: object, level: str = "N2") -> tuple[OldGold, Parsed]:
    """Gold old unit: ward, district and province of the old part, exactly one old unit of the official table."""
    p = parse_address(old_text, old=True)
    if p.status != "OK":
        return OldGold(p.status if p.status != "OK" else "NOT_PARSED", None, p.ward, p.district, p.province), p
    edges = []
    for w in X.tone_variants(p.ward):
        for d in X.tone_variants(p.district):
            for pr in X.tone_variants(p.province):
                edges, _ = table.match_old(level, pr, d, w)
                if edges:
                    break
            if edges:
                break
        if edges:
            break
    units = {e.old_entity_id for e in edges}
    if not units:
        return OldGold("NOT_IN_TABLE", None, p.ward, p.district, p.province), p
    if len(units) > 1:
        return OldGold("AMBIGUOUS", None, p.ward, p.district, p.province), p
    return OldGold("RESOLVED", edges[0].old_key, p.ward, p.district, p.province), p


def same_site(old: Parsed, new: Parsed) -> bool:
    """Declared filter SAME_SITE: house number and street equal after normalisation (both empty counts as equal)."""
    return house_key(old.house) == house_key(new.house) and street_cmp_key(old.street) == street_cmp_key(new.street)


def leak_sets(new_texts: list[str], old_texts: list[str], parsed: list[Parsed]) -> tuple[set[str], set[tuple[str, str]]]:
    """Texts and (house, street_key) pairs of the branch rows (new and old parts), as A14 builds them for TB729."""
    texts = {normalize_for_overlap(t) for t in [*new_texts, *old_texts] if t}
    pairs = {(normalize_for_overlap(p.house), street_key(p.street)) for p in parsed if p.house and p.street}
    return texts - {""}, pairs
