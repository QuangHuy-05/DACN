"""G2-2b: package and check the hand (visual) transcription of the TB729 appendix table (Hanoi, 126 wards/communes).

Run from the repository root in the main runtime (``~/.venv_dacn``; standard library only):

    # build a new candidate directory from a transcription file (the directory must not exist: exit code 3)
    python -m scripts.80_check_tb729_transcription build \
        --transcript data/interim/annotation/sprint04/tb729_candidates_20261019_v1/transcription_raw.csv \
        --out-dir data/interim/annotation/sprint04/tb729_candidates_20261019_v2
    # re-check an existing candidate directory (read only)
    python -m scripts.80_check_tb729_transcription check --dir data/interim/annotation/sprint04/tb729_candidates_20261019_v1

This script does NOT read the page images as text (there is no OCR on the machine and the PDF has no text layer).  The
transcription itself was done by an agent reading the PNG pages (``AI_VISUAL_TRANSCRIPTION``) and every row keeps
``source_text_review=HUMAN_REVIEW_REQUIRED``.  The script only checks and derives:

* required columns, legal page/row positions, legibility flags consistent with ``[?]`` markers, no phone-like numbers;
* SHA-256 of each page image (recorded per row and in the manifest), the PDF hash against the fetch manifest and the
  decision log row of ``hanoi_tb729`` (the fetch manifest has no per-image hash; the page-2 image hash is also compared
  with the locator of the 14 pilot samples);
* the split new/old address: only at an explicit ``(địa chỉ cũ:`` marker, by position, never rewritten;
* the unit of each row (column 1, carried forward when the cell is empty on a continuation row) reconciled against the
  126 Hanoi wards of gazetteer s3_v2 ``edges.csv`` (names only; tone placement oà/òa, uỳ/ùy only folded for matching);
* a cross-check against the 14 pilot samples (differences are reported; the pilot file is never edited).

No span label, no gold, no spelling fix, no completion from another source, no site/split grouping (that is G2-4).
Exit codes: 0 ok, 1 check failed, 2 input error, 3 refuse to overwrite.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import sys
import unicodedata

REPO = Path(__file__).resolve().parents[1]

SCRIPT_VERSION = "tb729-transcription-check-g2-2b-v2"
DOCUMENT_GROUP = "doc_hanoi_tb729"
SOURCE_KEY = "hanoi_tb729"
EXTRACTION_METHOD = "AI_VISUAL_TRANSCRIPTION"
SOURCE_TEXT_REVIEW = "HUMAN_REVIEW_REQUIRED"
LEGIBILITY = ("CLEAR", "PARTIAL", "ILLEGIBLE")
UNKNOWN_MARK = "[?]"


@dataclass(frozen=True)
class Layout:
    """Relative input paths; tests rebuild the same layout under a temporary root."""

    readiness_dir: Path = Path("data/interim/annotation/sprint04/readiness_20261007_v1")
    pilot_queue: Path = Path("data/interim/annotation/sprint04/pilot_review_20261008_v2/source_review_queue.json")
    edges: Path = Path("data/processed/gazetteer/s3_v2/edges.csv")
    decision_log: Path = Path("data/interim/annotation/sprint04/decision_log_20261013_v2/source_use_decisions.csv")
    province: str = "Thành phố Hà Nội"
    expected_units: int = 126  # 126 new Hanoi ward codes in edges.csv (measured 18/10/2026)
    page_count: int = 19       # page 1 is the notice; pages 2..19 hold the appendix table
    first_table_page: int = 2

    @property
    def extracted_dir(self) -> Path:
        return self.readiness_dir / "extracted"

    @property
    def pdf(self) -> Path:
        return self.readiness_dir / "sources" / "hanoi_tb729.pdf"

    @property
    def fetch_manifest(self) -> Path:
        return self.readiness_dir / "fetch_manifest_additional.json"

    def image(self, page: int) -> Path:
        return self.extracted_dir / f"hanoi_tb729_page{page:03d}.png"


DEFAULT_LAYOUT = Layout()

TRANSCRIPT_COLUMNS = (
    "page", "row_position", "stt", "unit_col", "office_label", "address_block", "legibility",
    "y0", "y1", "x0", "x1", "note",
)
CANDIDATE_COLUMNS = (
    "row_id", "document_group", "page", "row_position", "stt", "stt_cell_empty", "unit_col", "unit_resolved",
    "unit_type", "reference_ward_name", "reference_ward_code", "reference_match", "office_label", "address_block",
    "new_address_part", "old_address_part", "has_old_address", "old_address_split", "old_gazetteer_check", "new_part_names_unit",
    "multi_location", "location_index", "legibility", "has_unknown_mark", "bbox_normalized", "image_path",
    "image_sha256", "matches_pilot_sample_id", "extraction_method", "source_text_review", "transcriber_note",
)
UNIT_COLUMNS = (
    "reference_ward_code", "reference_ward_name", "status", "reference_match", "stt", "rows", "row_ids",
)
PILOT_COLUMNS = (
    "sample_id", "row_id", "page", "row_position", "pilot_part", "pilot_offsets_consistent", "block_identical",
    "part_identical", "block_diff", "part_diff",
)

OLD_MARKER_RE = re.compile(r"\(\s*địa chỉ cũ\s*:\s*", re.IGNORECASE)
# Old ward and district inside an old part; "thị xã" is a district level, not a commune.
OLD_WARD_RE = re.compile(r"(?<!thị )\b(phường|xã|thị trấn)\s+([^,().]+?)\s*(?=,|\)|\.|$)", re.IGNORECASE)
OLD_DISTRICT_RE = re.compile(r"\b(quận|huyện|thị xã)\s+([^,().]+?)\s*(?=,|\)|\.|$)", re.IGNORECASE)
UNIT_TYPE_RE = re.compile(r"\b(phường|xã)\s+", re.IGNORECASE)
# Phone-like numbers: Vietnamese prefixes 0xx/0xxx with separators, or any run of 9+ digits (house numbers are shorter).
PHONE_RE = re.compile(r"(?<!\d)0\d{2,3}[ .\-]?\d{3,4}[ .\-]?\d{3,4}(?!\d)|(?:\d[ .,]?){9,}")
# Tone placement differs inside the document (hoà vs hòa, thuỵ vs thụy); folded for name matching only, never written.
_TONE_FOLD = {"oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa", "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy",
              "uỵ": "ụy", "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe"}


class InputError(Exception):
    pass


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def tone_key(text: str) -> str:
    """Case-insensitive key with old/new tone placement folded; used for matching only."""
    out = re.sub(r"\s+", " ", nfc(text).strip().lower())
    for old, new in _TONE_FOLD.items():
        out = out.replace(old, new)
    return out


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise InputError(f"not a PNG file: {path}")
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def split_old_address(block: str) -> dict:
    """Cut a block at an explicit '(địa chỉ cũ:' marker; positions only, nothing rewritten.

    SPLIT: marker and closing ')' at the end; SPLIT_UNCLOSED: marker without the closing ')' (kept as in the source);
    NO_MARKER_PAREN: a parenthesis without the marker (not split: the old address is not stated explicitly);
    NONE: no parenthesis.
    """
    match = OLD_MARKER_RE.search(block)
    if match:
        new_part = block[:match.start()].rstrip()
        rest = block[match.end():]
        if rest.rstrip().endswith(")"):
            return {"new": new_part, "old": rest.rstrip()[:-1].rstrip(), "status": "SPLIT", "has_old": True}
        return {"new": new_part, "old": rest.rstrip(), "status": "SPLIT_UNCLOSED", "has_old": True}
    status = "NO_MARKER_PAREN" if "(" in block else "NONE"
    return {"new": block.strip(), "old": "", "status": status, "has_old": False}


def unit_type_from_office(office_label: str) -> str:
    found = UNIT_TYPE_RE.findall(office_label)
    return found[-1].capitalize() if found else ""


def find_phone_like(text: str) -> list[str]:
    return [m.group(0) for m in PHONE_RE.finditer(text)]


def char_diff(left: str, right: str) -> str:
    """Compact description of the differences between two strings (positions and characters)."""
    if left == right:
        return ""
    parts = []
    matcher = difflib.SequenceMatcher(a=left, b=right, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag != "equal":
            parts.append(f"{tag}@{i1}:{left[i1:i2]!r}->{right[j1:j2]!r}")
    return "; ".join(parts)


def read_csv(path: Path, required: tuple[str, ...]) -> list[dict]:
    if not path.exists():
        raise InputError(f"missing file: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = [column for column in required if column not in (reader.fieldnames or [])]
        if missing:
            raise InputError(f"{path.name}: missing columns {missing}")
        return [dict(row) for row in reader]


def write_csv(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(columns), extrasaction="raise", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({c: ("True" if row[c] is True else "False" if row[c] is False else row[c]) for c in columns})


def dump_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Reference:
    """New wards of one province from edges.csv (names only)."""

    def __init__(self, wards: dict[str, str], old_pairs: set[tuple[str, str]] | None = None) -> None:
        self.wards = wards  # code -> name
        # Old side of the same province, tone-folded: (district key, ward key); used only to flag source conflicts.
        self.old_pairs = old_pairs or set()
        self.old_wards = {ward for _, ward in self.old_pairs}
        self.by_exact = {name: code for code, name in wards.items()}
        self.by_key: dict[str, list[str]] = {}
        for code, name in wards.items():
            self.by_key.setdefault(tone_key(name), []).append(code)

    @classmethod
    def load(cls, root: Path, layout: Layout) -> "Reference":
        rows = read_csv(root / layout.edges, ("new_province", "new_ward", "new_ward_code", "old_province", "old_district", "old_ward"))
        wards: dict[str, str] = {}
        old_pairs = {(tone_key(r["old_district"]), tone_key(r["old_ward"])) for r in rows if r["old_province"] == layout.province}
        for row in rows:
            if row["new_province"] == layout.province:
                previous = wards.setdefault(row["new_ward_code"], row["new_ward"])
                if previous != row["new_ward"]:
                    raise InputError(f"edges.csv: ward code {row['new_ward_code']} has two names")
        return cls(wards, old_pairs)

    def check_old(self, old_part: str) -> str:
        """Compare the old ward/district written in the source with the old side of edges.csv (flag only, no fix).

        MATCH: the (district, ward) pair exists; DISTRICT_MISMATCH: the ward exists but not under that district;
        WARD_NOT_FOUND: the ward name is unknown (e.g. hyphen spelling); NOT_PARSED: ward or district keyword missing
        or abbreviated; NO_OLD_ADDRESS: no explicit old part.
        """
        if not old_part:
            return "NO_OLD_ADDRESS"
        wards = OLD_WARD_RE.findall(old_part)
        districts = OLD_DISTRICT_RE.findall(old_part)
        if not wards or not districts:
            return "NOT_PARSED"
        ward = tone_key(" ".join(wards[-1]))
        district = tone_key(" ".join(districts[-1]))
        if (district, ward) in self.old_pairs:
            return "MATCH"
        return "DISTRICT_MISMATCH" if ward in self.old_wards else "WARD_NOT_FOUND"

    def match(self, unit_type: str, name: str) -> tuple[str, str, str]:
        """Return (code, reference name, EXACT|TONE_VARIANT|TYPE_FROM_REFERENCE|NOT_FOUND)."""
        full = f"{unit_type} {name}".strip()
        if full in self.by_exact:
            return self.by_exact[full], full, "EXACT"
        codes = self.by_key.get(tone_key(full), [])
        if len(codes) == 1:
            return codes[0], self.wards[codes[0]], "TONE_VARIANT"
        # Office label without 'phường|xã': accept the name only if exactly one reference unit carries it.
        if not unit_type:
            hits = [c for c, n in self.wards.items() if tone_key(n.split(" ", 1)[1]) == tone_key(name)]
            if len(hits) == 1:
                return hits[0], self.wards[hits[0]], "TYPE_FROM_REFERENCE"
        return "", "", "NOT_FOUND"


def load_pilot(root: Path, layout: Layout) -> list[dict]:
    path = root / layout.pilot_queue
    if not path.exists():
        raise InputError(f"missing file: {path}")
    queue = json.loads(path.read_text(encoding="utf-8"))
    samples = [item for item in queue if item.get("source_key") == SOURCE_KEY]
    for item in samples:
        for key_ in ("sample_id", "text", "source_block", "start", "end", "locator"):
            if key_ not in item:
                raise InputError(f"pilot sample without {key_}: {item.get('sample_id')}")
    return samples


def check_source(root: Path, layout: Layout) -> dict:
    """PDF hash against the fetch manifest and the decision log; rights for local research and annotation."""
    for path in (layout.pdf, layout.fetch_manifest, layout.decision_log):
        if not (root / path).exists():
            raise InputError(f"missing file: {root / path}")
    pdf_hash = sha256_file(root / layout.pdf)
    fetched = json.loads((root / layout.fetch_manifest).read_text(encoding="utf-8"))
    entries = [e for e in fetched if e.get("source_key") == SOURCE_KEY]
    if len(entries) != 1 or entries[0].get("sha256") != pdf_hash:
        raise InputError("PDF hash does not match fetch_manifest_additional.json")
    rows = read_csv(root / layout.decision_log, ("source_key", "local_research", "annotation", "evidence_sha256"))
    decision = [r for r in rows if r["source_key"] == SOURCE_KEY]
    if len(decision) != 1:
        raise InputError("decision log has no single row for hanoi_tb729")
    for use in ("local_research", "annotation"):
        if decision[0][use] != "APPROVED":
            raise InputError(f"decision log does not approve {use} for hanoi_tb729")
    if decision[0]["evidence_sha256"] != pdf_hash:
        raise InputError("PDF hash does not match the decision log evidence")
    return {"pdf_sha256": pdf_hash, "fetch_manifest_sha256_match": True, "decision_log_sha256_match": True,
            "local_research": decision[0]["local_research"], "annotation": decision[0]["annotation"]}


def image_hashes(root: Path, layout: Layout) -> dict[int, dict]:
    out = {}
    for page in range(1, layout.page_count + 1):
        path = root / layout.image(page)
        if not path.exists():
            raise InputError(f"missing page image: {path}")
        width, height = png_size(path)
        out[page] = {"path": layout.image(page).as_posix(), "sha256": sha256_file(path), "width": width, "height": height}
    return out


def validate_transcript(rows: list[dict], layout: Layout) -> list[str]:
    """Structural errors of the hand transcription (empty list when valid)."""
    errors: list[str] = []
    seen: set[tuple[int, int]] = set()
    per_page: dict[int, list[int]] = {}
    for index, row in enumerate(rows, start=2):
        where = f"line {index}"
        try:
            page, position = int(row["page"]), int(row["row_position"])
        except ValueError:
            errors.append(f"{where}: page/row_position not an integer")
            continue
        if not layout.first_table_page <= page <= layout.page_count:
            errors.append(f"{where}: page {page} outside {layout.first_table_page}..{layout.page_count}")
        if (page, position) in seen:
            errors.append(f"{where}: duplicate page/row {page}/{position}")
        seen.add((page, position))
        per_page.setdefault(page, []).append(position)
        if row["legibility"] not in LEGIBILITY:
            errors.append(f"{where}: legibility {row['legibility']!r}")
        has_mark = UNKNOWN_MARK in row["address_block"] or UNKNOWN_MARK in row["office_label"] or UNKNOWN_MARK in row["unit_col"]
        if row["legibility"] == "CLEAR" and has_mark:
            errors.append(f"{where}: CLEAR row contains {UNKNOWN_MARK}")
        if row["legibility"] == "PARTIAL" and not has_mark:
            errors.append(f"{where}: PARTIAL row without {UNKNOWN_MARK}")
        if row["legibility"] != "ILLEGIBLE" and not row["address_block"].strip():
            errors.append(f"{where}: empty address_block")
        if row["address_block"] != nfc(row["address_block"]) or row["address_block"] != row["address_block"].strip():
            errors.append(f"{where}: address_block not NFC or has outer whitespace")
        if "\n" in row["address_block"] or "  " in row["address_block"]:
            errors.append(f"{where}: address_block lines must be joined with a single space")
        for column in ("address_block", "office_label", "note"):
            if find_phone_like(row[column]):
                errors.append(f"{where}: phone-like number in {column}")
        try:
            x0, y0, x1, y1 = (int(row[c]) for c in ("x0", "y0", "x1", "y1"))
            if not (x0 < x1 and y0 < y1):
                errors.append(f"{where}: empty bbox")
        except ValueError:
            errors.append(f"{where}: bbox not integer pixels")
        if row["stt"] and not row["unit_col"]:
            errors.append(f"{where}: stt without unit name")
    for page, positions in per_page.items():
        if sorted(positions) != list(range(1, len(positions) + 1)):
            errors.append(f"page {page}: row positions are not 1..{len(positions)}")
    return errors


def derive_candidates(rows: list[dict], images: dict[int, dict], reference: Reference, layout: Layout) -> list[dict]:
    rows = sorted(rows, key=lambda r: (int(r["page"]), int(r["row_position"])))
    out: list[dict] = []
    current_stt, current_unit = "", ""
    for row in rows:
        page, position = int(row["page"]), int(row["row_position"])
        # A continuation row at the top of a page leaves STT and column 1 empty: carry the previous unit forward.
        stt_empty = not row["stt"]
        if not stt_empty:
            current_stt, current_unit = row["stt"], row["unit_col"]
        unit_type = unit_type_from_office(row["office_label"])
        code, ref_name, match = reference.match(unit_type, current_unit)
        split = split_old_address(row["address_block"])
        image = images[page]
        x0, y0, x1, y1 = (int(row[c]) for c in ("x0", "y0", "x1", "y1"))
        bbox = [round(x0 / image["width"], 3), round(y0 / image["height"], 3),
                round(x1 / image["width"], 3), round(y1 / image["height"], 3)]
        unit_name_key = tone_key(current_unit)
        out.append({
            "row_id": f"tb729_p{page:02d}_r{position:02d}", "document_group": DOCUMENT_GROUP, "page": page,
            "row_position": position, "stt": current_stt, "stt_cell_empty": stt_empty, "unit_col": row["unit_col"],
            "unit_resolved": current_unit, "unit_type": unit_type, "reference_ward_name": ref_name,
            "reference_ward_code": code, "reference_match": match, "office_label": row["office_label"],
            "address_block": row["address_block"], "new_address_part": split["new"], "old_address_part": split["old"],
            "has_old_address": split["has_old"], "old_address_split": split["status"],
            "old_gazetteer_check": reference.check_old(split["old"]),
            "new_part_names_unit": bool(unit_name_key) and re.search(
                rf"\b(phường|xã)\s+{re.escape(unit_name_key)}\b", tone_key(split["new"])) is not None,
            "multi_location": False, "location_index": 0, "legibility": row["legibility"],
            "has_unknown_mark": UNKNOWN_MARK in row["address_block"], "bbox_normalized": json.dumps(bbox),
            "image_path": image["path"], "image_sha256": image["sha256"], "matches_pilot_sample_id": "",
            "extraction_method": EXTRACTION_METHOD, "source_text_review": SOURCE_TEXT_REVIEW,
            "transcriber_note": row["note"],
        })
    by_stt: dict[str, list[dict]] = {}
    for candidate in out:
        by_stt.setdefault(candidate["stt"], []).append(candidate)
    for group in by_stt.values():
        for index, candidate in enumerate(group, start=1):
            candidate["multi_location"] = len(group) > 1
            candidate["location_index"] = index
    return out


def office_role(office_label: str) -> str:
    has_party, has_committee = "đảng ủy" in office_label.lower(), "ubnd" in office_label.lower()
    return "JOINT" if has_party and has_committee else "PARTY" if has_party else "COMMITTEE" if has_committee else "OTHER"


def office_pair_errors(candidates: list[dict]) -> list[str]:
    """Each unit has one joint 'Đảng ủy – UBND' office or exactly one party office plus one committee office.

    Catches a dropped row even when the transcriber renumbered row positions contiguously.
    """
    roles: dict[str, list[str]] = {}
    for candidate in candidates:
        roles.setdefault(candidate["stt"], []).append(office_role(candidate["office_label"]))
    return [f"unit STT {stt}: office rows {sorted(found)} are not one JOINT or one PARTY + one COMMITTEE"
            for stt, found in roles.items() if sorted(found) not in (["JOINT"], ["COMMITTEE", "PARTY"])]


def crosscheck_pilot(candidates: list[dict], samples: list[dict]) -> list[dict]:
    """Compare each pilot sample with the new transcription of the same page/row (pilot 'a' = new part, 'b' = old part)."""
    by_locator = {(c["page"], c["row_position"]): c for c in candidates}
    out = []
    for sample in sorted(samples, key=lambda s: s["sample_id"]):
        locator = sample["locator"]
        candidate = by_locator.get((int(locator["page"]), int(locator["row_position"])))
        offsets_ok = sample["source_block"][sample["start"]:sample["end"]] == sample["text"]
        part = "new" if sample["start"] == 0 else "old"
        if candidate is None:
            out.append({"sample_id": sample["sample_id"], "row_id": "", "page": locator["page"],
                        "row_position": locator["row_position"], "pilot_part": part, "pilot_offsets_consistent": offsets_ok,
                        "block_identical": False, "part_identical": False, "block_diff": "NO_ROW", "part_diff": "NO_ROW"})
            continue
        mine = candidate["new_address_part"] if part == "new" else candidate["old_address_part"]
        out.append({
            "sample_id": sample["sample_id"], "row_id": candidate["row_id"], "page": candidate["page"],
            "row_position": candidate["row_position"], "pilot_part": part, "pilot_offsets_consistent": offsets_ok,
            "block_identical": sample["source_block"] == candidate["address_block"],
            "part_identical": sample["text"] == mine,
            "block_diff": char_diff(sample["source_block"], candidate["address_block"]),
            "part_diff": char_diff(sample["text"], mine),
        })
        ids = [x for x in candidate["matches_pilot_sample_id"].split(";") if x] + [sample["sample_id"]]
        candidate["matches_pilot_sample_id"] = ";".join(sorted(ids))
    return out


def reconcile(candidates: list[dict], reference: Reference) -> tuple[list[dict], dict]:
    by_code: dict[str, list[dict]] = {}
    for candidate in candidates:
        by_code.setdefault(candidate["reference_ward_code"], []).append(candidate)
    rows = []
    for code, name in sorted(reference.wards.items(), key=lambda item: item[1]):
        found = by_code.get(code, [])
        stts = sorted({c["stt"] for c in found}, key=lambda s: int(s) if s.isdigit() else 0)
        status = "MISSING" if not found else "DUPLICATE_STT" if len(stts) > 1 else "FOUND"
        rows.append({"reference_ward_code": code, "reference_ward_name": name, "status": status,
                     "reference_match": ";".join(sorted({c["reference_match"] for c in found})), "stt": ";".join(stts),
                     "rows": len(found), "row_ids": ";".join(c["row_id"] for c in found)})
    for candidate in by_code.get("", []):
        rows.append({"reference_ward_code": "", "reference_ward_name": "", "status": "NOT_IN_REFERENCE",
                     "reference_match": "NOT_FOUND", "stt": candidate["stt"], "rows": 1, "row_ids": candidate["row_id"]})
    stts = [int(c["stt"]) for c in candidates if c["stt"].isdigit()]
    distinct_stt = sorted(set(stts))
    summary = {
        "reference_units": len(reference.wards),
        "units_found": sum(1 for r in rows if r["status"] == "FOUND"),
        "units_missing": sum(1 for r in rows if r["status"] == "MISSING"),
        "units_duplicate_stt": sum(1 for r in rows if r["status"] == "DUPLICATE_STT"),
        "rows_not_in_reference": sum(1 for r in rows if r["status"] == "NOT_IN_REFERENCE"),
        "stt_distinct": len(distinct_stt),
        "stt_contiguous_from_1": distinct_stt == list(range(1, len(distinct_stt) + 1)),
        "stt_with_two_units": sorted({c["stt"] for c in candidates
                                      if len({x["unit_resolved"] for x in candidates if x["stt"] == c["stt"]}) > 1}),
    }
    return rows, summary


def count_table(candidates: list[dict], pilot_rows: list[dict], summary: dict) -> dict:
    def tally(column: str) -> dict:
        out: dict[str, int] = {}
        for c in candidates:
            value = c[column]
            value = "True" if value is True else "False" if value is False else str(value)
            out[value] = out.get(value, 0) + 1
        return dict(sorted(out.items(), key=lambda item: (not item[0].isdigit(), int(item[0]) if item[0].isdigit() else 0, item[0])))

    units = {c["stt"] for c in candidates}
    return {
        "rows": len(candidates),
        "units_with_rows": len(units),
        "rows_by_page": tally("page"),
        "legibility": {level: sum(1 for c in candidates if c["legibility"] == level) for level in LEGIBILITY},
        "has_old_address": sum(1 for c in candidates if c["has_old_address"]),
        "old_address_split": tally("old_address_split"),
        "old_gazetteer_check": tally("old_gazetteer_check"),
        "office_rows": {"JOINT": sum(1 for c in candidates if office_role(c["office_label"]) == "JOINT"),
                        "PARTY": sum(1 for c in candidates if office_role(c["office_label"]) == "PARTY"),
                        "COMMITTEE": sum(1 for c in candidates if office_role(c["office_label"]) == "COMMITTEE")},
        "new_part_names_unit_false": sum(1 for c in candidates if not c["new_part_names_unit"]),
        "multi_location_rows": sum(1 for c in candidates if c["multi_location"]),
        "multi_location_units": len({c["stt"] for c in candidates if c["multi_location"]}),
        "stt_cell_empty_rows": sum(1 for c in candidates if c["stt_cell_empty"]),
        "reference_match": tally("reference_match"),
        "rows_matching_pilot": sum(1 for c in candidates if c["matches_pilot_sample_id"]),
        "pilot_samples": len(pilot_rows),
        "pilot_block_identical": sum(1 for p in pilot_rows if p["block_identical"]),
        "pilot_part_identical": sum(1 for p in pilot_rows if p["part_identical"]),
        "pilot_offsets_consistent": sum(1 for p in pilot_rows if p["pilot_offsets_consistent"]),
        "reconciliation": summary,
        "transcriber_notes": sum(1 for c in candidates if c["transcriber_note"]),
    }


def load_inputs(root: Path, layout: Layout) -> tuple[dict, dict[int, dict], Reference, list[dict]]:
    source = check_source(root, layout)
    images = image_hashes(root, layout)
    reference = Reference.load(root, layout)
    if len(reference.wards) != layout.expected_units:
        raise InputError(f"reference has {len(reference.wards)} wards, expected {layout.expected_units}")
    samples = load_pilot(root, layout)
    for sample in samples:
        locator = sample["locator"]
        if locator.get("image_sha256") != images[int(locator["page"])]["sha256"]:
            raise InputError(f"pilot locator image hash differs for {sample['sample_id']}")
    return source, images, reference, samples


def process(transcript: list[dict], root: Path, layout: Layout) -> dict:
    source, images, reference, samples = load_inputs(root, layout)
    errors = validate_transcript(transcript, layout)
    if errors:
        return {"errors": errors}
    candidates = derive_candidates(transcript, images, reference, layout)
    pair_errors = office_pair_errors(candidates)
    if pair_errors:
        return {"errors": pair_errors}
    pilot_rows = crosscheck_pilot(candidates, samples)
    units, summary = reconcile(candidates, reference)
    return {"errors": [], "source": source, "images": images, "candidates": candidates, "pilot": pilot_rows,
            "units": units, "counts": count_table(candidates, pilot_rows, summary)}


def input_hashes(root: Path, layout: Layout, transcript_path: Path) -> dict:
    paths = (layout.pdf, layout.fetch_manifest, layout.decision_log, layout.edges, layout.pilot_queue)
    out = {p.as_posix(): sha256_file(root / p) for p in paths}
    out["transcript"] = sha256_file(transcript_path)
    return out


def build(args: argparse.Namespace, layout: Layout = DEFAULT_LAYOUT) -> int:
    root = Path(args.root).resolve()
    out = Path(args.out_dir)
    out = out if out.is_absolute() else root / out
    transcript_path = Path(args.transcript)
    transcript_path = transcript_path if transcript_path.is_absolute() else root / transcript_path
    if out.exists():
        print(f"refuse to overwrite existing output directory: {out}", file=sys.stderr)
        return 3
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        transcript = read_csv(transcript_path, TRANSCRIPT_COLUMNS)
        result = process(transcript, root, layout)
    except (InputError, json.JSONDecodeError, UnicodeDecodeError) as error:
        print(f"input error: {error}", file=sys.stderr)
        return 2
    if result["errors"]:
        print("transcript check failed:\n" + "\n".join(result["errors"]), file=sys.stderr)
        return 1
    out.mkdir(parents=True)
    out_label = out.relative_to(root).as_posix() if out.is_relative_to(root) else out.name
    manifest = {
        "script_version": SCRIPT_VERSION, "declared_at_utc": started, "out_dir": out_label,
        "document_group": DOCUMENT_GROUP, "extraction_method": EXTRACTION_METHOD, "source_text_review": SOURCE_TEXT_REVIEW,
        "seed": None, "seed_use": "no sampling; the build is deterministic",
        "rules": {
            "transcription": "agent read the PNG pages by eye; lines of a cell joined with one space; NFC; no spelling fix",
            "illegible": "unreadable characters written [?] with legibility PARTIAL; nothing guessed",
            "old_address": "cut only at an explicit '(địa chỉ cũ:' marker, by position; missing ')' kept and flagged",
            "unit": "column 1 (carried forward on continuation rows); type phường/xã from the office label",
            "reference": "126 Hanoi wards of s3_v2 edges.csv; tone placement folded for matching only",
            "old_gazetteer_check": "old ward/district of the source vs old side of edges.csv; flag only, text never changed",
            "office_pairs": "each unit: one 'Đảng ủy – UBND' office or one 'Đảng ủy' + one 'UBND' office, else build fails",
        },
    }
    dump_json(out / "transcription_manifest.json", manifest)  # declared before any output is written
    shutil.copyfile(transcript_path, out / "transcription_raw.csv")
    write_csv(out / "candidates.csv", CANDIDATE_COLUMNS, result["candidates"])
    write_csv(out / "unit_reconciliation.csv", UNIT_COLUMNS, result["units"])
    write_csv(out / "pilot_crosscheck.csv", PILOT_COLUMNS, result["pilot"])
    manifest.update({
        "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "transcribed_on": args.transcribed_on,
        "python": platform.python_version(),
        "source": result["source"],
        "page_images": {str(page): info for page, info in result["images"].items()},
        "page_image_hash_reference": "fetch manifest records only the PDF hash; page images are hashed here and the "
                                     "page-2 hash is compared with the 14 pilot locators",
        "inputs_sha256": input_hashes(root, layout, transcript_path),
        "source_sha256": {"scripts/80_check_tb729_transcription.py": sha256_file(Path(__file__).resolve())},
        "counts": result["counts"],
        "outputs_sha256": {p.name: sha256_file(p) for p in sorted(out.iterdir())
                           if p.is_file() and p.name != "transcription_manifest.json"},
    })
    dump_json(out / "transcription_manifest.json", manifest)
    print(json.dumps(result["counts"], ensure_ascii=False, indent=2))
    return 0


def check(args: argparse.Namespace, layout: Layout = DEFAULT_LAYOUT) -> int:
    """Re-derive everything from transcription_raw.csv and compare with the files of an existing directory (read only)."""
    root = Path(args.root).resolve()
    folder = Path(args.dir)
    folder = folder if folder.is_absolute() else root / folder
    try:
        manifest_path = folder / "transcription_manifest.json"
        if not manifest_path.exists():
            raise InputError(f"missing file: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        transcript = read_csv(folder / "transcription_raw.csv", TRANSCRIPT_COLUMNS)
        stored = read_csv(folder / "candidates.csv", CANDIDATE_COLUMNS)
        result = process(transcript, root, layout)
    except (InputError, json.JSONDecodeError, UnicodeDecodeError) as error:
        print(f"input error: {error}", file=sys.stderr)
        return 2
    problems = list(result["errors"])
    if not problems:
        expected = [{c: ("True" if r[c] is True else "False" if r[c] is False else str(r[c])) for c in CANDIDATE_COLUMNS}
                    for r in result["candidates"]]
        if expected != stored:
            problems.append("candidates.csv differs from the rows re-derived from transcription_raw.csv")
        for page, info in result["images"].items():
            if manifest.get("page_images", {}).get(str(page), {}).get("sha256") != info["sha256"]:
                problems.append(f"page {page}: image hash differs from the manifest")
        for name, digest in manifest.get("outputs_sha256", {}).items():
            if not (folder / name).exists() or sha256_file(folder / name) != digest:
                problems.append(f"{name}: hash differs from the manifest")
        # Text columns only: hex hashes may contain long digit runs by chance.
        for row in stored:
            for column in ("address_block", "new_address_part", "old_address_part", "office_label", "transcriber_note"):
                if find_phone_like(row[column]):
                    problems.append(f"{row['row_id']}: phone-like number in {column}")
        if manifest.get("counts") != json.loads(json.dumps(result["counts"])):
            problems.append("manifest counts differ from re-derived counts")
    if problems:
        print("check failed:\n" + "\n".join(problems), file=sys.stderr)
        return 1
    print(json.dumps(result["counts"], ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=REPO)
    sub = parser.add_subparsers(dest="command", required=True)
    build_parser = sub.add_parser("build", help="check a transcription file and write a new candidate directory")
    build_parser.add_argument("--transcript", type=Path, required=True)
    build_parser.add_argument("--out-dir", type=Path, required=True)
    build_parser.add_argument("--transcribed-on", default="2026-10-18",
                              help="date of the visual transcription session (recorded, not checked)")
    check_parser = sub.add_parser("check", help="re-check an existing candidate directory (read only)")
    check_parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args(argv)
    return build(args) if args.command == "build" else check(args)


if __name__ == "__main__":
    raise SystemExit(main())
