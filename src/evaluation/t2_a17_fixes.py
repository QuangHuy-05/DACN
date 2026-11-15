"""A17: pipeline fixes of report 53 that need no new data (T2 new -> old).

* P-1 ``gadm_type_free_rows``: an official old key that has no exact GADM 4.1 row is matched to the GADM row of the
  same (province, district) whose ward name is equal once the ward type word (phường/xã/thị trấn) is dropped, when
  that bare name is unique in the district on both sides and the GADM row is not already used by an exact key
  (wards that became phường from xã after 2022, numbered wards).  Mergers 2019-2024 are NOT reconstructed here.
* P-2/P-3 ``resolve_street``: the query street is mapped to the OSM spelling when its own key is not an OSM street
  name and exactly one variant is: tone placement (Thuỵ/Thụy), the abbreviation "P"/"P." for phố, and road
  numbers written several ways (Tỉnh lộ N / Đường tỉnh N / ĐT N / TL N; Quốc lộ N / QL N).  Never guessed: zero or
  several variants keep the text as written.
* P-5 ``lane_block``: an answer about an address inside a lane (ngõ/ngách/hẻm/kiệt) that comes from the main street's
  index or geometry is withdrawn (the lane may cross the boundary; report 46 section 3).

Pure functions; the run script reads OSM and GADM.  Nothing here reads gold labels.
"""

from __future__ import annotations

from collections import defaultdict
import re

from src.evaluation import t2_external_tb729 as X
from src.evaluation.t2_lookup import street_key

RULE_VERSION = "t2-a17-fixes-v1"

_WARD_TYPE = re.compile(r"^(?:phường|xã|thị trấn)\s+")
_ABBR_P = re.compile(r"^p\s+(?=\S)")
_PROV_ROAD = re.compile(r"^(?:tỉnh lộ|đường tỉnh|tỉnh|đt|dt|tl)\s*(\d+[a-z]?)$")
_NAT_ROAD = re.compile(r"^(?:quốc lộ|ql)\s*(\d+[a-z]?)$")


def street_variants(key: str) -> list[str]:
    """Other keys under which OSM may spell the same street (key space of ``street_key``)."""
    out = set()
    for t in (key, X._swap(key, X._OLD_TO_NEW), X._swap(key, X._NEW_TO_OLD)):
        out.add(t)
        out.add(_ABBR_P.sub("", t))
    for t in list(out):
        m = _PROV_ROAD.match(t)
        if m:
            n = m.group(1)
            out |= {f"tỉnh lộ {n}", f"tỉnh {n}", f"đt {n}", f"đt{n}", f"dt {n}", f"dt{n}", f"tl {n}", f"tl{n}"}
        m = _NAT_ROAD.match(t)
        if m:
            n = m.group(1)
            out |= {f"quốc lộ {n}", f"ql {n}", f"ql{n}"}
    out = {street_key(v) for v in out}
    out.discard(key)
    out.discard("")
    return sorted(out)


def resolve_street(street: str, universe: set[str]) -> tuple[str, str]:
    """(street text to use, status): AS_IS / REWRITE / AMBIGUOUS_VARIANT / NOT_IN_OSM / EMPTY."""
    if not street:
        return street, "EMPTY"
    key = street_key(street)
    if key in universe:
        return street, "AS_IS"
    hits = [v for v in street_variants(key) if v in universe]
    if len(hits) == 1:
        return hits[0], "REWRITE"
    return street, "AMBIGUOUS_VARIANT" if hits else "NOT_IN_OSM"


def gadm_type_free_rows(edge_keys, gadm_rows, gadm_key, edge_compare_key) -> tuple[dict, dict]:
    """{official old key: GADM row index} added by the type-free match, and counts.

    ``gadm_key(row)`` and ``edge_compare_key(key)`` are the A8 key functions (province, district without its type,
    ward with its type).  Exact matches are left to A8; this only fills keys A8 leaves unmatched.
    """
    exact = defaultdict(list)
    bare_gadm = defaultdict(list)
    for i, row in enumerate(gadm_rows):
        k = gadm_key(row)
        exact[k].append(i)
        bare_gadm[(k[0], k[1], _WARD_TYPE.sub("", k[2]))].append(i)
    used = set()
    missing = []
    for key in edge_keys:
        ck = edge_compare_key(key)
        if len(exact.get(ck, [])) == 1:
            used.add(exact[ck][0])
        else:
            missing.append(key)
    bare_edges = defaultdict(list)
    for key in edge_keys:
        ck = edge_compare_key(key)
        bare_edges[(ck[0], ck[1], _WARD_TYPE.sub("", ck[2]))].append(key)
    added, counts = {}, defaultdict(int)
    for key in missing:
        ck = edge_compare_key(key)
        bare = (ck[0], ck[1], _WARD_TYPE.sub("", ck[2]))
        rows = bare_gadm.get(bare, [])
        if len(rows) != 1:
            counts["no_unique_gadm_row"] += 1
        elif rows[0] in used:
            counts["gadm_row_already_used"] += 1
        elif len(bare_edges[bare]) != 1:
            counts["bare_name_not_unique_in_official_table"] += 1
        else:
            added[key] = rows[0]
            used.add(rows[0])
            counts["added"] += 1
    return added, dict(counts)


def lane_block(kind: str, answered: bool) -> bool:
    """True when an answer must be withdrawn because the address is inside a lane of the queried street."""
    return answered and kind == X.KIND_LANE
