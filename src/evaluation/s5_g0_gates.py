"""Pure helpers for the Sprint 5 G0 unlabeled feasibility gates."""

import math
import re
import unicodedata

import shapely
from shapely.ops import unary_union

from src.evaluation.t2_x6_polygons import canonical_district, canonical_province, canonical_ward


def normalize_name(value: str) -> str:
    """Normalize case, spelling and punctuation while preserving accents and numbers."""
    text = unicodedata.normalize("NFC", value or "").casefold()
    for old, new in (("oà", "òa"), ("oá", "óa"), ("oả", "ỏa"),
                     ("oã", "õa"), ("oạ", "ọa"), ("uỳ", "ùy"),
                     ("uý", "úy"), ("uỷ", "ủy"), ("uỹ", "ũy"),
                     ("uỵ", "ụy"), ("qui", "quy")):
        text = text.replace(old, new)
    text = re.sub(r"[^\w]+", " ", text, flags=re.UNICODE)
    return " ".join(text.split())


def exact_name_match(left: str, right: str) -> bool:
    """Only accept identical normalized names; digit sequences cannot be fuzzy."""
    a, b = normalize_name(left), normalize_name(right)
    return bool(a and b and a == b)


def parse_house_number(value: str) -> int | None:
    """Return the leading frontage number, or the alley entrance if specified."""
    text = unicodedata.normalize("NFC", value or "").casefold().strip()
    alley = re.search(r"\b(?:ngõ|ngách|hẻm|kiệt)\s*(\d+)", text)
    if alley:
        return int(alley.group(1))
    match = re.match(r"^(?:số\s*)?(\d+)", text)
    return int(match.group(1)) if match else None


def discordance_rate(outside: int, total: int) -> float | None:
    """Return outside / total; None means no observations, not zero risk."""
    if not isinstance(outside, int) or not isinstance(total, int) or outside < 0 or total < 0 or outside > total:
        raise ValueError("invalid point counts")
    return outside / total if total else None


def discordance_flag(outside: int, total: int) -> bool:
    rate = discordance_rate(outside, total)
    return total >= 10 and rate is not None and rate > 0.15


_ALLEY = re.compile(r"\b(?:ngõ|ngách|hẻm|kiệt|hẽm)\b")


def frontage_number(value: str) -> int | None:
    """Leading house number; None when absent or when an alley marker makes the frontage unknown.

    '12A' -> 12, '12/3/5' -> 12, '184-186' -> 184, 'số 5 ngõ 120' -> None.
    """
    text = unicodedata.normalize("NFC", value or "").casefold().strip()
    if not text or _ALLEY.search(text):
        return None
    match = re.match(r"^(?:số\s*)?(\d+)", text)
    return int(match.group(1)) if match else None


def same_parity(left: int | None, right: int | None) -> bool:
    return left is not None and right is not None and left % 2 == right % 2


def typefree_ward_key(province: str, district: str, ward: str) -> tuple[str, str, str]:
    """Type-free (province, district, ward) key; numbers stay exact, so 'Phường 1' != 'Phường 11'."""
    return canonical_province(province), canonical_district(district), canonical_ward(ward)[1]


def key_to_typefree(key: str) -> tuple[str, str, str]:
    """Typefree key of an old-ward key written as 'province|district|ward'."""
    province, district, ward = key.split("|")
    return typefree_ward_key(province, district, ward)


def parse_point(value: str) -> tuple[float, float] | None:
    """Parse 'node:lat,lon' into (lon, lat); None when malformed or out of range."""
    match = re.search(r":\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", value or "")
    if not match:
        return None
    lat, lon = float(match.group(1)), float(match.group(2))
    return (lon, lat) if -90 <= lat <= 90 and -180 <= lon <= 180 else None


def outside_counts(polygon, lons, lats) -> tuple[int, int]:
    """(points outside the polygon, total points); boundary points count as inside."""
    inside = shapely.covers(polygon, shapely.points(list(lons), list(lats)))
    return int((~inside).sum()), len(inside)


def to_local_metres(geometry, lat0: float):
    """Equirectangular projection around lat0; error is negligible at a 120 m scale."""
    kx = 111320.0 * math.cos(math.radians(lat0))
    return shapely.transform(geometry, lambda xy: xy * [kx, 110574.0])


def buffered_line_components(lines_local, polygon_local, radius: float = 120.0, join: float = 10.0) -> tuple[int, int]:
    """(lines touching the buffered polygon, connected components among them)."""
    zone = polygon_local.buffer(radius)
    hits = [line for line in lines_local if line.intersects(zone)]
    if not hits:
        return 0, 0
    merged = unary_union([line.buffer(join) for line in hits])
    return len(hits), len(getattr(merged, "geoms", [merged]))
