"""Fixed S3 province abbreviations, restricted to the final address segment."""
from __future__ import annotations

import re
import unicodedata


def normalize_province_segment(segment: str) -> str:
    """Expand declared city abbreviations without changing other provinces."""
    value = unicodedata.normalize("NFC", segment).strip()
    compact = re.sub(r"[\s.]", "", value).casefold()
    aliases = {
        "hcm": "Thành phố Hồ Chí Minh",
        "tphcm": "Thành phố Hồ Chí Minh",
        "thànhphốhcm": "Thành phố Hồ Chí Minh",
        "tphồchíminh": "Thành phố Hồ Chí Minh",
        "thànhphốhồchíminh": "Thành phố Hồ Chí Minh",
        "hn": "Thành phố Hà Nội",
        "tphn": "Thành phố Hà Nội",
        "thànhphốhn": "Thành phố Hà Nội",
    }
    return aliases.get(compact, value)


def normalize_address_province(text: str) -> str:
    """Apply aliases only to the last comma-delimited province segment."""
    head, separator, tail = str(text or "").rpartition(",")
    if not separator:
        return normalize_province_segment(tail)
    return head + separator + " " + normalize_province_segment(tail)
