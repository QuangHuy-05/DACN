"""G2-2: extract address candidates from Appendix II of Notice 243/TB-UBND (HCMC) for the institutional-address track.

Run from the repository root in the main runtime (``~/.venv_dacn``; standard library only):

    python -m scripts.76_extract_tb243_candidates --out-dir data/interim/annotation/sprint04/tb243_candidates_20261016_v1

Text extraction only.  No span label, no gold, nothing is added to a corpus, no site/split grouping (that is G2-4).  The
output directory must not exist (exit code 3); a missing input or a gazetteer/source hash problem exits 2.

Rules kept explicit:

* The unit of a record is the ward written INSIDE the address (the last ``phường|xã|đặc khu <name>`` that closes it), never
  the first column: the text layer shifts column 1 against the address in many places.  Column 1 is read only to audit
  (flag ``ward_mismatch``, order check with ``difflib``) and to find units that have no address.
* Wards are matched against the reference list: 167 new HCMC wards of gazetteer s3_v2 ``edges.csv`` plus Đặc khu Côn Đảo
  from ``non_atomic_transitions.csv`` (= 168).  The list only checks names; it never generates or completes an address.
* Phone numbers never reach an output file: they are masked as ``<SDT>`` in ``address_raw`` and dropped in
  ``address_no_phone``.  Nothing else is edited (no spelling fix, no completion from another source).
* The only repair is an allow-listed, PDF-verified restoration of one damaged word (``PDF_VERIFIED_RESTORATIONS``); the raw text is kept
  in ``address_raw`` and the row is flagged ``restored_from_pdf``.
* A record is rejected, not repaired, when its text is suspect (garbled character, ward not in the reference list or of the
  wrong type, order check failed, unclosed fragment) or when a unit has no address.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path
import platform
import random
import re
import sys
import unicodedata

REPO = Path(__file__).resolve().parents[1]

SCRIPT_VERSION = "tb243-extract-g2-2-v1"
DEFAULT_OUT = Path("data/interim/annotation/sprint04/tb243_candidates_20261016_v3")

SOURCE_DIR = Path("data/interim/annotation/sprint04/source_tb243_20261013_v1")
TEXT_FILE = SOURCE_DIR / "pl2_utf8.txt"
SOURCE_MANIFEST = SOURCE_DIR / "source_manifest.json"
SOURCE_FILES = (TEXT_FILE, SOURCE_MANIFEST, SOURCE_DIR / "TB-243-2025-phu-luc-II.pdf", SOURCE_DIR / "TB-243-2025-main.pdf")
GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v2")
DECISION_LOG = Path("data/interim/annotation/sprint04/decision_log_20261013_v2/source_use_decisions.csv")
HCM_PROVINCE = "Thành phố Hồ Chí Minh"
DOCUMENT_GROUP = "doc_hcm_tb243"
EXPECTED_TEXT_BYTES = 23009  # measured by the coordinator on 15/10/2026
EXPECTED_UNITS = 168

CANDIDATE_COLUMNS = (
    "row_id", "document_group", "unit_by_address", "address_raw", "address_no_phone", "has_old_number_note",
    "text_layer_suspect", "missing_address", "ward_mismatch", "phone_removed", "phone_token_inside_address", "restored_from_pdf", "multi_point",
    "col1_same_line", "text_layer_page", "source_line_start", "source_line_end",
)
REJECTED_COLUMNS = (
    "row_id", "document_group", "unit_by_address", "address_raw", "address_no_phone", "reason_code", "reason_detail",
    "has_old_number_note", "text_layer_suspect", "missing_address", "ward_mismatch", "phone_removed", "phone_token_inside_address",
    "restored_from_pdf", "multi_point", "col1_same_line", "text_layer_page", "source_line_start", "source_line_end",
)
UNIT_COLUMNS = (
    "unit", "in_reference", "col1_mentions", "address_records", "valid_candidates", "rejected_records", "status",
)
MASK = "<SDT>"

# Rows whose text layer is damaged but whose PDF page reads correctly (owner decision relayed 15/10/2026).  The only repair
# is the known damaged word of the ward suffix; the raw text stays in address_raw.  Nothing else is ever repaired.
PDF_VERIFIED_RESTORATIONS = {
    "tb243_r006": {
        "damage": "'phường' split as 'phươǹ g' (U+01F9) in the ward suffix",
        "evidence": "PDF page 1 rendered and read by eye (session of 15/10/2026): the ward suffix reads 'phường'; "
                    "pdftotext shares the same damaged text layer, so it is not an independent check",
    },
}

# Phone numbers: 0 + 2-4 digits (area/mobile prefix) or 1900, then 6-9 digits with single separators; optional ';' glued
# to the number.  House numbers such as "01," "036," "611/20" or "45 - 47" do not match.
PHONE_RE = re.compile(r"(?<![\w/-])(?:0\d{2,4}|1900)(?:[ .,]?\d){6,9}(?![\w/])\s*;?")
PAGE_NUMBER_RE = re.compile(r"(?:(?<=\S)\s{3,}|^\s+)(\d{1,2})\s*$")
OLD_NUMBER_RE = re.compile(r"\(\s*s[ốo]\s*c[ũu]", re.IGNORECASE)
GARBLED_WARD_WORD_RE = re.compile(r"ph[ưu]ơ(?:ǹ|ǹ)\s*g")  # text-layer damage of "phường" (page 1)
TYPE_PATTERN = r"(?:phường|xã|đặc\s+khu)"
TAIL_PUNCT = " \t.;,:"

# Old-style tone placement (oà, uý) -> modern (òa, úy), so a name typed either way compares equal.
TONE_FIX = {
    "oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa",
    "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe",
    "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy",
}
# Only an open syllable (no final consonant) is re-placed: "Đoàn" and "Huỳnh" keep the tone where it is.
TONE_FIX_RE = re.compile("(?:" + "|".join(map(re.escape, sorted(TONE_FIX, key=len, reverse=True))) + r")(?!\w)", re.IGNORECASE)
VIETNAMESE_LATIN_EXT = set("ƠơƯư")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def canon(text: str) -> str:
    """NFC + modern tone placement of open syllables (hoà -> hòa), for comparison keys only; never written to output."""
    text = unicodedata.normalize("NFC", text)
    return TONE_FIX_RE.sub(lambda m: _match_case(TONE_FIX[m.group(0).lower()], m.group(0)), text)


def _match_case(replacement: str, original: str) -> str:
    return replacement.upper() if original.isupper() else (replacement.capitalize() if original[0].isupper() else replacement)


def key(text: str) -> str:
    """Comparison key: canonical, lower case, single spaces.  Tones are kept (Thới and Thời stay different)."""
    return re.sub(r"\s+", " ", canon(text)).strip().lower()


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def has_letters(text: str) -> bool:
    return any(char.isalpha() for char in text)


def restore_from_pdf(row_id: str, text: str, restorations: dict | None = None) -> tuple[str, bool]:
    """Apply the PDF-verified repair of the damaged ward word to an allow-listed row; otherwise return the text unchanged."""
    allowed = PDF_VERIFIED_RESTORATIONS if restorations is None else restorations
    if row_id not in allowed or not GARBLED_WARD_WORD_RE.search(text):
        return text, False
    repaired = GARBLED_WARD_WORD_RE.sub("phường", text)
    return (repaired, True) if not garbled_characters(repaired) else (text, False)


def garbled_characters(text: str) -> list[str]:
    """Characters that cannot occur in Vietnamese text: Latin Extended-B letters other than Ơ ơ Ư ư (e.g. ǹ)."""
    return sorted({char for char in text if 0x180 <= ord(char) <= 0x24F and char not in VIETNAMESE_LATIN_EXT})


# ---------------------------------------------------------------------------------------------------------------------
# Reference list
# ---------------------------------------------------------------------------------------------------------------------

class Reference:
    """The 168 target units: ``Phường|Xã X`` of gazetteer s3_v2 (HCMC) and the special zone Côn Đảo."""

    def __init__(self, units: list[str]) -> None:
        self.units = sorted(set(units))
        self.by_name_key: dict[str, str] = {}  # key(name without type) -> canonical unit
        self.type_of: dict[str, str] = {}      # canonical unit -> type word key
        for unit in self.units:
            type_word, name = split_unit_type(unit)
            self.by_name_key[key(name)] = unit
            self.type_of[unit] = type_word
        self.names_by_length = sorted(self.by_name_key, key=len, reverse=True)
        # First words of multi-word names that are not a name themselves: a line ending there continues on the next line.
        self.wrap_prefixes = {name.split(" ")[0] for name in self.by_name_key if " " in name} - set(self.by_name_key)

    @classmethod
    def load(cls, root: Path) -> "Reference":
        units: list[str] = []
        edges = read_csv(root / GAZETTEER_DIR / "edges.csv", ("new_province", "new_ward"))
        units += [row["new_ward"] for row in edges if row["new_province"] == HCM_PROVINCE]
        transitions = read_csv(root / GAZETTEER_DIR / "non_atomic_transitions.csv", ("new_province", "new_ward"))
        units += [row["new_ward"] for row in transitions if row["new_province"] == HCM_PROVINCE]
        return cls(units)


def split_unit_type(unit: str) -> tuple[str, str]:
    match = re.match(rf"^({TYPE_PATTERN})\s+(.+)$", canon(unit), re.IGNORECASE)
    if not match:
        raise ValueError(f"unit without a type word: {unit!r}")
    return re.sub(r"\s+", " ", match.group(1).lower()), match.group(2)


def read_csv(path: Path, columns: tuple[str, ...]) -> list[dict]:
    if not Path(path).exists():
        raise FileNotFoundError(path)
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = [column for column in columns if column not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns {missing}")
        return list(reader)


# ---------------------------------------------------------------------------------------------------------------------
# Line level parsing
# ---------------------------------------------------------------------------------------------------------------------

def mask_phones(line: str) -> tuple[str, bool]:
    """Replace each phone number by the mask; return the new line and whether one was found."""
    masked, count = PHONE_RE.subn(f" {MASK} ", line)
    return masked, count > 0


def strip_page_number(line: str, expected_page: int | None) -> tuple[str, bool]:
    """Drop the printed page number of a page-start line (it sits in the column gap, value must be the next page)."""
    if expected_page is None:
        return line, False
    probe = line.replace(MASK, " " * len(MASK))
    match = PAGE_NUMBER_RE.search(probe)
    if match and int(match.group(1)) == expected_page:
        start, end = match.span(1)
        return line[:start] + " " * (end - start) + line[end:], True
    return line, False


def split_col1(line: str, reference: Reference) -> tuple[str | None, str, bool]:
    """Split a masked line into (column-1 unit key or None, remaining text, column-1 unit resolved).

    Column 1 only exists when the line starts (<= 6 spaces) with a unit type word; the unit name is matched against the
    reference by longest name, which handles "Phường Cầu Ông Lãnh 105 Trần Đình Xu" (one space between columns).
    """
    text = nfc(line)  # display text keeps its own tone placement; only comparison keys are canonicalised
    lead = re.match(r"^[ \t]{0,6}(?=\S)", text)
    if not lead:
        return None, text, True
    type_match = re.match(rf"({TYPE_PATTERN})\s+", text[lead.end():], re.IGNORECASE)
    if not type_match:
        return None, text, True
    start = lead.end() + type_match.end()
    for name in reference.names_by_length:
        if key(text[start:start + len(name)]) == name and not re.match(r"[\w]", text[start + len(name):start + len(name) + 1]):
            return reference.by_name_key[name], text[start + len(name):], True
    # Unknown column-1 name: split at the first run of two spaces; kept as an unresolved audit key.
    parts = re.split(r"\s{2,}", text[start:].strip(), maxsplit=1)
    return "UNRESOLVED:" + key(parts[0]), parts[1] if len(parts) > 1 else "", False


def tail_ward(text: str, reference: Reference) -> tuple[str, str | None, str | None]:
    """Classify the end of a text buffer.

    Returns (state, unit, detail): ``resolved`` (unit set; detail = ``type_mismatch`` or None), ``wait`` (a ward name was
    cut by a line wrap), ``unresolved`` (ward suffix whose name is not in the reference) or ``open`` (no ward suffix).
    """
    cleaned = GARBLED_WARD_WORD_RE.sub("phường", text.replace(MASK, " "))
    cleaned = key(cleaned).rstrip(TAIL_PUNCT)
    for name in reference.names_by_length:
        match = re.search(rf"(?<![\w])({TYPE_PATTERN})\s+{re.escape(name)}$", cleaned)
        if match:
            unit = reference.by_name_key[name]
            written_type = re.sub(r"\s+", " ", match.group(1))
            return "resolved", unit, None if written_type == reference.type_of[unit] else "type_mismatch"
    wrap = re.search(rf"(?<![\w])({TYPE_PATTERN})\s+(\S+)$", cleaned)
    if wrap and wrap.group(2) in reference.wrap_prefixes:
        return "wait", None, None
    generic = re.search(rf"(?<![\w])({TYPE_PATTERN})\s+(\S+(?:\s+\S+){{0,3}})$", cleaned)
    if generic:
        return "unresolved", None, generic.group(0)
    return "open", None, None


def parse_text(text: str, reference: Reference) -> dict:
    """Turn the text layer into address records plus the column-1 audit sequence."""
    lines = text.split("\n")
    page = 1
    expected_page = 2
    records: list[dict] = []
    col1_events: list[dict] = []   # {line, unit_key}
    fragments: list[dict] = []     # unclosed leftovers
    buffer_parts: list[str] = []
    buffer_lines: list[int] = []
    buffer_phone = False
    buffer_col1: list[str] = []
    page_numbers_removed: list[int] = []
    phone_lines = 0

    def flush_buffer(state: str) -> None:
        nonlocal buffer_parts, buffer_lines, buffer_phone, buffer_col1
        if buffer_parts:
            fragments.append({"text": squash(" ".join(buffer_parts)), "lines": list(buffer_lines), "state": state,
                              "page": page_of(lines, buffer_lines[0])})
        buffer_parts, buffer_lines, buffer_phone, buffer_col1 = [], [], False, []

    header_end = first_col1_line(lines, reference)  # title and column captions precede the first unit row
    for index, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r")
        if "\x0c" in line:
            line = line.replace("\x0c", "")
            if index != len(lines):
                page += 1
        masked, had_phone = mask_phones(line)
        phone_lines += had_phone
        starts_page = "\x0c" in raw_line and index != len(lines)
        if starts_page:
            masked, removed = strip_page_number(masked, expected_page)
            if removed:
                page_numbers_removed.append(expected_page)
                expected_page += 1
        if index < header_end:
            continue
        col1_key, rest, _resolved = split_col1(masked, reference)
        if col1_key:
            col1_events.append({"line": index, "unit_key": col1_key})
        chunk = squash(rest)
        if not has_letters(chunk.replace(MASK, "")):
            if had_phone and buffer_parts:
                buffer_phone = True
            if col1_key and buffer_parts:
                buffer_col1.append(col1_key)
            continue
        buffer_parts.append(chunk)
        buffer_lines.append(index)
        buffer_phone = buffer_phone or had_phone
        if col1_key:
            buffer_col1.append(col1_key)
        state, unit, detail = tail_ward(" ".join(buffer_parts), reference)
        if state == "wait" or state == "open":
            continue
        address_raw = squash(" ".join(buffer_parts))
        records.append({
            "unit": unit,
            "ward_state": state,
            "ward_detail": detail,
            "address_raw": address_raw,
            "lines": list(buffer_lines),
            "page": page_of(lines, buffer_lines[0]),
            "phone_removed": buffer_phone or MASK in address_raw,
            "col1_same_line": sorted(set(buffer_col1)),
        })
        buffer_parts, buffer_lines, buffer_phone, buffer_col1 = [], [], False, []
    flush_buffer("unclosed_at_end")
    return {
        "records": records, "col1_events": col1_events, "fragments": fragments,
        "page_numbers_removed": page_numbers_removed, "pages": page, "phone_lines": phone_lines,
        "line_count": len(lines),
    }


def first_col1_line(lines: list[str], reference: Reference) -> int:
    for index, raw_line in enumerate(lines, start=1):
        masked, _ = mask_phones(raw_line.replace("\x0c", "").rstrip("\r"))
        col1_key, _rest, resolved = split_col1(masked, reference)
        if col1_key and resolved:
            return index
    raise ValueError("no column-1 unit row found in the text layer")


def page_of(lines: list[str], line_no: int) -> int:
    """Text-layer page (form feed counted) of a 1-based line number; the last form feed closes the file."""
    feeds = sum(1 for text in lines[:line_no] if "\x0c" in text)
    return 1 + feeds


# ---------------------------------------------------------------------------------------------------------------------
# Record decisions
# ---------------------------------------------------------------------------------------------------------------------

def sequence_check(col1_keys: list[str], address_keys: list[str]) -> tuple[list[bool], list[dict]]:
    """Order check between column 1 and the in-address wards (consecutive duplicates collapsed).

    Returns, for each collapsed address unit, whether it sits in an ``equal`` block, and the non-equal blocks (for the
    report).  Layout shifts keep the order of each column, so a shifted block still aligns; a typo or a missing unit does not.
    """
    collapsed_col1 = [k for i, k in enumerate(col1_keys) if i == 0 or k != col1_keys[i - 1]]
    collapsed_addr = [k for i, k in enumerate(address_keys) if i == 0 or k != address_keys[i - 1]]
    matcher = difflib.SequenceMatcher(None, collapsed_col1, collapsed_addr, autojunk=False)
    aligned = [False] * len(collapsed_addr)
    differences: list[dict] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for j in range(j1, j2):
                aligned[j] = True
        else:
            differences.append({"tag": tag, "column1": collapsed_col1[i1:i2], "address": collapsed_addr[j1:j2]})
    return aligned, differences


def build_outputs(parsed: dict, reference: Reference) -> dict:
    records = parsed["records"]
    col1_keys = [event["unit_key"] for event in parsed["col1_events"]]
    address_keys = [r["unit"] if r["unit"] else "UNRESOLVED:" + key(r["ward_detail"] or "") for r in records]
    aligned_flags, differences = sequence_check(col1_keys, address_keys)

    # Map each record to its collapsed-sequence position.
    positions: list[int] = []
    position = -1
    for i, k in enumerate(address_keys):
        if i == 0 or k != address_keys[i - 1]:
            position += 1
        positions.append(position)

    candidates: list[dict] = []
    rejected: list[dict] = []
    for number, (record, k, pos) in enumerate(zip(records, address_keys, positions), start=1):
        address_raw = record["address_raw"]
        address_no_phone = squash(address_raw.replace(MASK, " "))
        multi_point = bool(re.match(r"^\s*-\s", address_raw.replace(MASK, "").strip()))
        reasons: list[tuple[str, str]] = []
        garbled = garbled_characters(address_raw)
        if garbled:
            reasons.append(("TEXT_LAYER_GARBLED", "non-Vietnamese character(s) " + " ".join(f"U+{ord(c):04X}" for c in garbled)))
        if record["ward_state"] == "unresolved":
            reasons.append(("WARD_NOT_IN_REFERENCE", f"ward suffix '{record['ward_detail']}' is not one of the 168 reference units"))
        elif record["ward_detail"] == "type_mismatch":
            reasons.append(("WARD_TYPE_MISMATCH", "unit type word in the address differs from the reference type"))
        if not aligned_flags[pos]:
            reasons.append(("ORDER_MISMATCH", "unit order of the address column does not match column 1 at this position"))
        row_id = f"tb243_r{number:03d}"
        restored = False
        if reasons and {code for code, _ in reasons} == {"TEXT_LAYER_GARBLED"}:
            repaired, restored = restore_from_pdf(row_id, address_no_phone)
            if restored:
                address_no_phone, reasons = repaired, []
        unit = record["unit"]
        col1_same_line = record["col1_same_line"]
        ward_mismatch = bool(unit and col1_same_line and unit not in col1_same_line)
        base = {
            "document_group": DOCUMENT_GROUP,
            "unit_by_address": unit or "",
            "address_raw": address_raw,
            "address_no_phone": address_no_phone,
            "has_old_number_note": bool(OLD_NUMBER_RE.search(address_raw)),
            "text_layer_suspect": bool(reasons) or restored,  # a restored row keeps its damaged raw text
            "missing_address": False,
            "ward_mismatch": ward_mismatch,
            "phone_removed": record["phone_removed"],
            "phone_token_inside_address": bool(re.search(re.escape(MASK) + r"\s*\S", address_raw)),  # next row's phone spliced in: use address_no_phone
            "restored_from_pdf": restored,
            "multi_point": multi_point,
            "col1_same_line": "|".join(c.replace("UNRESOLVED:", "?") for c in col1_same_line),
            "text_layer_page": record["page"],
            "source_line_start": record["lines"][0],
            "source_line_end": record["lines"][-1],
        }
        if reasons:
            for code, detail in reasons:
                rejected.append({"row_id": row_id, "reason_code": code, "reason_detail": detail, **base})
            continue
        candidates.append({"row_id": row_id, **base})

    # A unit closed by two records is legitimate only for a multi-point entry (labelled "- ..."); otherwise keep the first
    # record and reject the later ones as duplicates (never choose between them by guessing).
    seen: dict[str, int] = {}
    kept: list[dict] = []
    for row in candidates:
        seen[row["unit_by_address"]] = seen.get(row["unit_by_address"], 0) + 1
        if seen[row["unit_by_address"]] > 1 and not row["multi_point"]:
            rejected.append({"reason_code": "DUPLICATE_UNIT", "reason_detail": "same ward closes a second single-point record",
                             **dict(row, text_layer_suspect=True)})
            continue
        kept.append(row)
    candidates = kept

    # Fragments never closed by a ward suffix.
    for number, fragment in enumerate(parsed["fragments"], start=1):
        rejected.append({
            "row_id": f"tb243_f{number:02d}", "document_group": DOCUMENT_GROUP, "unit_by_address": "",
            "address_raw": fragment["text"], "address_no_phone": squash(fragment["text"].replace(MASK, " ")),
            "reason_code": "UNCLOSED_FRAGMENT", "reason_detail": "text never ends with a ward suffix",
            "has_old_number_note": bool(OLD_NUMBER_RE.search(fragment["text"])), "text_layer_suspect": True,
            "missing_address": False, "ward_mismatch": False, "phone_removed": MASK in fragment["text"], "phone_token_inside_address": False, "restored_from_pdf": False,
            "multi_point": False, "col1_same_line": "", "text_layer_page": fragment["page"],
            "source_line_start": fragment["lines"][0], "source_line_end": fragment["lines"][-1],
        })

    # Units named in column 1 that no record closes with (missing address) and reference units absent everywhere.
    address_units = {r["unit"] for r in records if r["unit"]}
    col1_unit_names = {k: k for k in col1_keys if k in reference.type_of}
    missing_number = 0
    unresolved_ids = [f"tb243_r{n:03d}" for n, r in enumerate(records, start=1) if r["ward_state"] == "unresolved"]
    for unit, col1_key in sorted(col1_unit_names.items()):
        if unit not in address_units:
            missing_number += 1
            first_line = next(e["line"] for e in parsed["col1_events"] if e["unit_key"] == col1_key)
            rejected.append({
                "row_id": f"tb243_m{missing_number:02d}", "document_group": DOCUMENT_GROUP, "unit_by_address": unit,
                "address_raw": "", "address_no_phone": "", "reason_code": "MISSING_ADDRESS",
                "reason_detail": "synthetic row: unit appears in column 1 but no address record resolves to this ward"
                                 + (f"; records whose ward is not in the reference (possible misspelling, not attributed): {', '.join(unresolved_ids)}"
                                    if unresolved_ids else ""),
                "has_old_number_note": False, "text_layer_suspect": False, "missing_address": True, "ward_mismatch": False,
                "phone_removed": False, "phone_token_inside_address": False, "restored_from_pdf": False, "multi_point": False, "col1_same_line": col1_key, "text_layer_page": 0,
                "source_line_start": first_line, "source_line_end": first_line,
            })
    return {"candidates": candidates, "rejected": rejected, "differences": differences, "address_keys": address_keys,
            "col1_keys": col1_keys}


def crosscheck_sample(candidates: list[dict], size: int = 20, seed: int = 42) -> list[str]:
    """Row ids to compare by eye with the PDF page (seed fixed so the sample is reproducible)."""
    ids = sorted(row["row_id"] for row in candidates)
    return sorted(random.Random(seed).sample(ids, min(size, len(ids))))


def reconcile(reference: Reference, parsed: dict, outputs: dict) -> list[dict]:
    col1_count: dict[str, int] = {}
    for event in parsed["col1_events"]:
        unit = event["unit_key"]
        if unit in reference.type_of:
            col1_count[unit] = col1_count.get(unit, 0) + 1
    address_count: dict[str, int] = {}
    for record in parsed["records"]:
        if record["unit"]:
            address_count[record["unit"]] = address_count.get(record["unit"], 0) + 1
    valid_count: dict[str, int] = {}
    for row in outputs["candidates"]:
        valid_count[row["unit_by_address"]] = valid_count.get(row["unit_by_address"], 0) + 1
    rejected_count: dict[str, int] = {}
    for row in outputs["rejected"]:
        if row["unit_by_address"]:
            rejected_count[row["unit_by_address"]] = rejected_count.get(row["unit_by_address"], 0) + 1
    rows = []
    for unit in reference.units:
        valid = valid_count.get(unit, 0)
        records = address_count.get(unit, 0)
        if valid:
            status = "COVERED"
        elif records:
            status = "ONLY_REJECTED"
        elif col1_count.get(unit, 0):
            status = "MISSING_ADDRESS"
        else:
            status = "ABSENT_FROM_TEXT"
        rows.append({"unit": unit, "in_reference": True, "col1_mentions": col1_count.get(unit, 0),
                     "address_records": records, "valid_candidates": valid, "rejected_records": rejected_count.get(unit, 0),
                     "status": status})
    return rows


# ---------------------------------------------------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------------------------------------------------

def write_csv(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(columns), extrasaction="raise", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: ("True" if row[column] is True else "False" if row[column] is False else row[column])
                             for column in columns})


def dump_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_source_rights(root: Path) -> dict:
    """TB243 may be used for local research and annotation only; cloud upload and redistribution stay PENDING."""
    manifest = json.loads((root / SOURCE_MANIFEST).read_text(encoding="utf-8"))
    decisions = manifest.get("decisions", {})
    for use in ("local_research", "annotation"):
        if decisions.get(use) != "APPROVED":
            raise ValueError(f"source manifest does not approve {use}: {decisions.get(use)!r}")
    return decisions


def declared_manifest(out_label: str, started: str) -> dict:
    return {
        "script_version": SCRIPT_VERSION, "declared_at_utc": started, "seed": 42, "seed_use": "only the 20-row sample listed for the by-eye PDF cross-check; extraction itself is deterministic",
        "out_dir": out_label,
        "rules": {
            "unit_of_record": "ward written inside the address (closing phường|xã|đặc khu <name>), not column 1",
            "reference_units": "167 HCMC wards of s3_v2 edges.csv + Đặc khu Côn Đảo of non_atomic_transitions.csv = 168",
            "phone": "masked as <SDT> in address_raw, removed in address_no_phone; digits never written",
            "reject_not_repair": "garbled character, ward not in reference or of wrong type, order mismatch, unclosed fragment, "
                                 "missing address -> rejected.csv with a reason; no address is corrected or completed",
            "ward_mismatch": "informational: the column-1 unit on the record's own lines differs from the in-address ward",
        },
    }


def execute(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    out = Path(args.out_dir)
    out = out if out.is_absolute() else root / out
    if out.exists():
        print(f"refuse to overwrite existing output directory: {out}", file=sys.stderr)
        return 3
    out_label = out.relative_to(root).as_posix() if out.is_relative_to(root) else out.name
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        for path in SOURCE_FILES:
            if not (root / path).exists():
                raise FileNotFoundError(root / path)
        rights = check_source_rights(root)
        reference = Reference.load(root)
        raw_bytes = (root / TEXT_FILE).read_bytes()
        text = raw_bytes.decode("utf-8")
    except (FileNotFoundError, ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
        print(f"input error: {error}", file=sys.stderr)
        return 2
    if len(reference.units) != EXPECTED_UNITS:
        print(f"input error: reference has {len(reference.units)} units, expected {EXPECTED_UNITS}", file=sys.stderr)
        return 2

    out.mkdir(parents=True)
    dump_json(out / "run_manifest.json", declared_manifest(out_label, started))  # declared before any output is computed

    parsed = parse_text(text, reference)
    outputs = build_outputs(parsed, reference)
    units = reconcile(reference, parsed, outputs)

    write_csv(out / "candidates.csv", CANDIDATE_COLUMNS, outputs["candidates"])
    write_csv(out / "rejected.csv", REJECTED_COLUMNS, outputs["rejected"])
    write_csv(out / "unit_reconciliation.csv", UNIT_COLUMNS, units)

    status_counts: dict[str, int] = {}
    for row in units:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    reason_counts: dict[str, int] = {}
    for row in outputs["rejected"]:
        reason_counts[row["reason_code"]] = reason_counts.get(row["reason_code"], 0) + 1
    candidate_units = {row["unit_by_address"] for row in outputs["candidates"]}
    manifest = declared_manifest(out_label, started)
    manifest.update({
        "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "document_group": DOCUMENT_GROUP,
        "source_use_decisions_from_source_manifest": rights,
        "decision_log_v2_has_tb243_row": False,
        "inputs": {
            **{path.as_posix(): {"sha256": sha256_file(root / path), "bytes": (root / path).stat().st_size} for path in SOURCE_FILES},
            **{(GAZETTEER_DIR / name).as_posix(): {"sha256": sha256_file(root / GAZETTEER_DIR / name)}
               for name in ("edges.csv", "non_atomic_transitions.csv")},
            DECISION_LOG.as_posix(): {"sha256": sha256_file(root / DECISION_LOG)},
        },
        "source_sha256": {"scripts/76_extract_tb243_candidates.py": sha256_file(Path(__file__).resolve())},
        "text_layer_bytes": len(raw_bytes), "text_layer_bytes_expected": EXPECTED_TEXT_BYTES,
        "counts": {
            "text_lines": parsed["line_count"], "text_layer_pages": parsed["pages"],
            "page_numbers_removed": len(parsed["page_numbers_removed"]),
            "lines_with_phone_masked": parsed["phone_lines"],
            "col1_events": len(parsed["col1_events"]),
            "address_records": len(parsed["records"]),
            "candidates_rows": len(outputs["candidates"]),
            "candidate_units": len(candidate_units),
            "rejected_rows": len(outputs["rejected"]), "rejected_distinct_row_ids": len({r["row_id"] for r in outputs["rejected"]}),
            "rejected_by_reason": dict(sorted(reason_counts.items())),
            "reference_units": len(reference.units), "unit_status": dict(sorted(status_counts.items())),
        },
        "order_check_differences": outputs["differences"],
        "pdf_verified_restorations": {key_: dict(value, applied=key_ in {r["row_id"] for r in outputs["candidates"] if r["restored_from_pdf"] is True})
                                      for key_, value in PDF_VERIFIED_RESTORATIONS.items()},
        "pdf_crosscheck_sample_seed42": crosscheck_sample(outputs["candidates"]),
        "pdf_crosscheck": {
            "status": "NOT_DONE_IN_SCRIPT",
            "reason": "no PDF reader in the main runtime (~/.venv_dacn: no pypdf/fitz/pdfminer) and the script does not shell out "
                      "to system tools; the 20-row (seed 42) check against the PDF pages was done by eye, see docs 21",
        },
        "outputs_sha256": {p.name: sha256_file(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != "run_manifest.json"},
    })
    dump_json(out / "run_manifest.json", manifest)
    print(json.dumps(manifest["counts"], ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--root", type=Path, default=REPO)
    return execute(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
