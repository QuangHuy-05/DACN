"""A22 / X6: old-ward polygons for the 2025 old units that GADM 4.1 does not name (report 63).

Two layers, applied only to 2025 old keys still unresolved after A17 (type-free GADM match):

* Layer 1 ``canonical_match`` (label-free): canonical names on both sides (one leading type word, duplicated type
  words such as "Phường Phường 19", tone placement oà/òa, uỷ/ủy, "qui"/"quy", leading zeros), first inside the same
  district, then a province-wide unique match of the same unit type (districts renamed or re-parented: TP Thủ Đức,
  Huế, Hoa Lư ...).  A GADM row already used by another key is never reused.
* Layer 2 ``merge_union`` (transcribed table): a 2025 unit created by a WHOLE merge of 2022 units (UBTVQH
  resolutions, e.g. 1111/NQ-UBTVQH14, 1278/NQ-UBTVQH15) gets the union of the GADM polygons of its components.
  Partial adjustments ("điều chỉnh một phần") are never rebuilt.

A polygon that is only part of the 2025 unit still has to pass the ward quality gates of A8 (coverage of the new
ward, overlap, area) before any system may use it.  Pure functions; nothing here reads gold labels.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from typing import Iterable, Sequence

RULE_VERSION = "t2-x6-polygons-v2"  # v2: province alias, GADM district suffix, type-free, compound/numeral
TYPES = ("thị trấn", "phường", "xã")
DISTRICT_PREFIXES = ("thành phố ", "thị xã ", "quận ", "huyện ")
_TONE = {"oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa", "oè": "òe", "oé": "óe", "oẻ": "ỏe",
         "oẽ": "õe", "oẹ": "ọe", "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy"}
_TONE_RE = re.compile("|".join(_TONE))


def _base(text: str) -> str:
    t = unicodedata.normalize("NFC", " ".join(str(text or "").lower().split()))
    t = _TONE_RE.sub(lambda m: _TONE[m.group(0)], t)
    return re.sub(r"\bqui\b", "quy", t)


def canonical_ward(name: str) -> tuple[str, str]:
    """(type, bare name): 'Phường Phường 05' -> ('phường', '5'); 'Xã Thuỵ Hoà' -> ('xã', 'thụy hòa')."""
    t = _base(name)
    typ = ""
    changed = True
    while changed:  # drop repeated leading type words, remember the first
        changed = False
        for w in TYPES:
            if t.startswith(w + " "):
                typ = typ or w
                t = t[len(w) + 1:]
                changed = True
    t = re.sub(r"^0+(\d)", r"\1", t)
    return typ, t


PROVINCE_ALIASES = {"thừa thiên huế": "huế"}  # v2: renamed 01/01/2025 (centrally governed city)


def canonical_district(name: str) -> str:
    t = _base(name)
    t = re.sub(r"\s*\((?:thành phố|thị xã|quận|huyện)\)\s*$", "", t)  # v2: GADM 'Cao Lãnh (Thành phố)'
    for p in DISTRICT_PREFIXES:
        if t.startswith(p):
            t = t[len(p):]
            break
    return re.sub(r"^0+(\d)", r"\1", t)


def canonical_province(name: str) -> str:
    t = _base(name)
    for p in ("thành phố ", "tỉnh "):
        if t.startswith(p):
            t = t[len(p):]
    return PROVINCE_ALIASES.get(t, t)


class GadmIndex:
    """Canonical index of GADM ADM3 rows given as (province, district, ward-with-type) triples."""

    def __init__(self, gadm_keys: Sequence[tuple]):
        self.by_dist: dict[tuple, list[int]] = defaultdict(list)
        self.by_prov: dict[tuple, list[int]] = defaultdict(list)
        self.by_dist_free: dict[tuple, list[int]] = defaultdict(list)  # v2: type dropped (xã -> phường upgrades)
        self.dist_rows: dict[tuple, list[int]] = defaultdict(list)
        self.row_dist: dict[int, tuple] = {}
        self.row_bare: dict[int, str] = {}
        for i, (p, d, w) in enumerate(gadm_keys):
            typ, bare = canonical_ward(w)
            cp, cd = canonical_province(p), canonical_district(d)
            self.by_dist[(cp, cd, typ, bare)].append(i)
            self.by_prov[(cp, typ, bare)].append(i)
            self.by_dist_free[(cp, cd, bare)].append(i)
            self.dist_rows[(cp, cd)].append(i)
            self.row_dist[i] = (cp, cd)
            self.row_bare[i] = bare

    def lookup_type_free(self, province: str, district: str, ward: str) -> tuple[str, int | None]:
        """v2: same canonical district, unit type ignored, exactly one row."""
        _, bare = canonical_ward(ward)
        hits = self.by_dist_free.get((canonical_province(province), canonical_district(district), bare), [])
        if len(hits) == 1:
            return "SAME_DISTRICT_TYPE_FREE", hits[0]
        return ("AMBIGUOUS" if hits else "NOT_FOUND"), None

    def compound_rows(self, province: str, district: str, ward: str) -> tuple[str, list[int]]:
        """v2: a 2025 name joining two 2022 names ('phương liên trung tự' = 'phương liên' + 'trung tự'), or a name
        whose 2022 parts carry a numeral suffix ('hải châu' = 'hải châu i' + 'hải châu ii').  Same canonical district,
        type ignored, every part unique; exactly one split must work."""
        cp, cd = canonical_province(province), canonical_district(district)
        _, bare = canonical_ward(ward)
        rows = self.dist_rows.get((cp, cd), [])
        if not rows:
            return "NO_DISTRICT", []
        by_bare = defaultdict(list)
        for i in rows:
            by_bare[self.row_bare[i]].append(i)
        if by_bare.get(bare):
            return "NAME_EXISTS", []
        numeral = sorted(i for b, ids in by_bare.items() for i in ids
                         if re.fullmatch(rf"{re.escape(bare)} (?:i{{1,3}}|iv|v|[1-9])", b))
        if len(numeral) >= 2:
            return "NUMERAL_UNION", numeral
        words = bare.split()
        splits = []
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            if len(by_bare.get(a, [])) == 1 and len(by_bare.get(b, [])) == 1:
                splits.append(by_bare[a] + by_bare[b])
        if len(splits) == 1:
            return "COMPOUND_UNION", splits[0]
        return ("AMBIGUOUS_SPLIT" if splits else "NOT_FOUND"), []

    def lookup(self, province: str, district: str, ward: str, province_wide: bool = True) -> tuple[str, int | None]:
        """(how, row): SAME_DISTRICT / PROVINCE_UNIQUE, or (NOT_FOUND / AMBIGUOUS, None)."""
        typ, bare = canonical_ward(ward)
        cp = canonical_province(province)
        hits = self.by_dist.get((cp, canonical_district(district), typ, bare), [])
        if len(hits) == 1:
            return "SAME_DISTRICT", hits[0]
        if len(hits) > 1:
            return "AMBIGUOUS", None
        if not province_wide:
            return "NOT_FOUND", None
        hits = self.by_prov.get((cp, typ, bare), [])
        if len(hits) == 1:
            return "PROVINCE_UNIQUE", hits[0]
        return ("AMBIGUOUS" if hits else "NOT_FOUND"), None


def canonical_match(keys: Iterable[tuple], index: GadmIndex, claimed: set[int]) -> dict[tuple, tuple[str, int | None]]:
    """Layer 1: key -> (status, GADM row).  A row claimed by an earlier match or by ``claimed`` is refused, and a row
    wanted by two keys is refused for both (status SHARED)."""
    first: dict[tuple, tuple[str, int | None]] = {}
    wanted: dict[int, list[tuple]] = defaultdict(list)
    for key in keys:
        how, row = index.lookup(*key)
        if row is not None and row in claimed:
            first[key] = ("CLAIMED_BY_OTHER_KEY", None)
            continue
        first[key] = (how, row)
        if row is not None:
            wanted[row].append(key)
    for row, ks in wanted.items():
        if len(ks) > 1:
            for k in ks:
                first[k] = ("SHARED", None)
    return first


def parse_components(text: str) -> list[tuple[str, str]]:
    """'3|phường 6; 3|phường 7' -> [('3', 'phường 6'), ('3', 'phường 7')]."""
    out = []
    for part in str(text or "").split(";"):
        part = part.strip()
        if not part:
            continue
        district, _, ward = part.partition("|")
        if not ward:
            raise ValueError(f"component without district|ward: {part!r}")
        out.append((district.strip(), ward.strip()))
    return out


def merge_union(province: str, components: Sequence[tuple[str, str]], index: GadmIndex,
                claimed_single: set[int]) -> tuple[str, list[int]]:
    """Layer 2: GADM rows of every component (same district only).  Status OK, or the first failure."""
    rows = []
    for district, ward in components:
        how, row = index.lookup(province, district, ward, province_wide=False)
        if row is None:
            return f"COMPONENT_{how}:{district}|{ward}", []
        if row in claimed_single:
            return f"COMPONENT_CLAIMED:{district}|{ward}", []
        rows.append(row)
    if len(set(rows)) != len(rows):
        return "COMPONENT_REPEATED", []
    return "OK", rows
