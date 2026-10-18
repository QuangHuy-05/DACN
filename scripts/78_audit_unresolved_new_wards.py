"""G2-7a: classify the OSM diff rows rejected because the new ward name is "not a known unit" (298 rows).

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.78_audit_unresolved_new_wards --out-dir data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1

Question answered: of the rows with status NEW_TARGET_UNRESOLVED / sub-reason NEW_WARD_NOT_A_KNOWN_UNIT in the G2-6 audit,
how many are (I) a missing alias that the source table itself can verify, (II) a label that is not a new administrative
unit, (III) a valid unit that the source table lacks, (IV) not classifiable; and does E2 become runnable for each.

Read-only: no alias is applied to ``src/data/administrative_alias.py``, no source file changes and no pair is created.
Proposed aliases are only listed.  The "after alias" scenarios overlay the proposals in memory to *estimate* E2.  The
output directory must not exist (exit 3); a missing input exits 2.

Administrative rules kept explicit (AGENTS.md section 6):

* a bare name may gain a unit-type prefix (Phường/Xã/...) and nothing else; an explicit prefix is never changed, so a
  Xã is never read as a Phường;
* an alias is proposed only when the old unit of the same row has the candidate as a target in the source edge table
  (verification by the source CSV, not by the OSM tag itself);
* a bare numeric label ("10", "6") is never matched against a ward;
* a unique match within the new province is required, an ambiguous name stays unclassified.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import platform
import re
import sys
import unicodedata

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import pandas as pd  # noqa: E402

from src.data.administrative_alias import normalize_diff_record, resolve_ward_alias  # noqa: E402
from src.data.administrative_mapping import (  # noqa: E402
    clean_value, load_administrative_mapping, normalise_text, province_key, unit_key,
)
from src.evaluation.t2_lookup import T2Table  # noqa: E402

# Script 74 owns the Data 07 generator's filter order; reuse it so both audits agree row by row.
FEAS = importlib.import_module("scripts.74_audit_data_feasibility")

SCRIPT_VERSION = "unresolved-new-wards-g2-7a-v1"
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1")

MAPPING_CSV = FEAS.MAPPING_CSV
PAIRS = FEAS.PAIRS
DATA07 = FEAS.DATA07
GAZETTEER_DIR = FEAS.GAZETTEER_DIR
SNAPSHOT_FULL = FEAS.SNAPSHOT_FULL
THIRD_PARTY_NEW_WARDS = Path("third_party/vietnamadminunits/data/processed/2025_34-province-3221-ward_with_location.csv")
THIRD_PARTY_COLUMNS = ("province", "ward")

SOURCE_FILES = (
    "scripts/78_audit_unresolved_new_wards.py", "scripts/74_audit_data_feasibility.py",
    "src/data/administrative_alias.py", "src/data/administrative_mapping.py", "src/evaluation/t2_lookup.py",
)

# Numbers reported by G2-6 (docs/sprints/sprint_04/19_data_feasibility_g2_6.md section 2); a mismatch stops the audit.
EXPECTED = {"pairs_rows": 1631, "unresolved_rows": 298, "excluded_rows": 667, "new_target_unresolved": 414,
            "old_key_not_in_source": 253, "eligible": 773}

CLASS_I = "I_MISSING_ALIAS_VERIFIED"
CLASS_II = "II_NOT_A_NEW_UNIT"
CLASS_III = "III_UNIT_MISSING_FROM_SOURCE"
CLASS_IV = "IV_UNCLASSIFIED"
CLASSES = (CLASS_I, CLASS_II, CLASS_III, CLASS_IV)

# Longest first so "thị trấn" is not read as a bare name starting with "thị".
TYPE_PREFIXES = ("thành phố", "thị trấn", "thị xã", "đặc khu", "phường", "quận", "huyện", "xã")
# Vietnamese tone placement varies between "hoà" and "hòa"; fold to one spelling for comparison only.
TONE_PLACEMENT = {
    "oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa",
    "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe",
    "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy",
}
MATCH_LEVELS = ("EXACT", "PREFIX_ADDED", "TONE_PLACEMENT", "ACCENT_STRIPPED")


# ---------------------------------------------------------------------------
# IO helpers
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> int:
    with Path(path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="raise")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in columns})
    return len(rows)


def dump_json(path: Path, payload) -> None:
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


# ---------------------------------------------------------------------------
# Pure name matching (unit tested)
# ---------------------------------------------------------------------------

def split_type_prefix(name: str) -> tuple[str, str]:
    """Split a normalised name into (unit-type prefix or '', core)."""
    for prefix in TYPE_PREFIXES:
        if name.startswith(prefix + " "):
            return prefix, name[len(prefix) + 1:].strip()
    return "", name


def fold_tone(text: str) -> str:
    for old, new in TONE_PLACEMENT.items():
        text = text.replace(old, new)
    return text


def strip_marks(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.replace("đ", "d"))
    return unicodedata.normalize("NFC", "".join(c for c in decomposed if not unicodedata.combining(c)))


def match_names(value: object, candidates) -> tuple[str, list[str]]:
    """Match an OSM label against normalised unit keys; returns (level, matching keys).

    Levels, tried in this order and stopping at the first level with any match: EXACT, PREFIX_ADDED (a bare name gains
    the candidate's type prefix), TONE_PLACEMENT, ACCENT_STRIPPED.  An explicit prefix on the label must equal the
    candidate's prefix.  A bare numeric label never matches.  No match gives ("NONE", []).
    """
    label = normalise_text(value)
    if not label:
        return "NONE", []
    keys = list(candidates)
    if label in keys:
        return "EXACT", [label]
    label_prefix, label_core = split_type_prefix(label)
    if not label_prefix and label_core.isdigit():
        return "NONE", []
    parsed = [(key, *split_type_prefix(key)) for key in keys]
    # Prefix agreement: a bare label is compatible with any prefix, an explicit one only with itself.
    compatible = [(key, core) for key, prefix, core in parsed if not label_prefix or prefix == label_prefix]
    tests = (
        ("PREFIX_ADDED", lambda core: core == label_core and not label_prefix),
        ("TONE_PLACEMENT", lambda core: fold_tone(core) == fold_tone(label_core)),
        ("ACCENT_STRIPPED", lambda core: strip_marks(fold_tone(core)) == strip_marks(fold_tone(label_core))),
    )
    for level, test in tests:
        found = sorted({key for key, core in compatible if test(core)})
        if found:
            return level, found
    return "NONE", []


def unique_match(value: object, candidates) -> tuple[str, str, int]:
    """(level, the single matching key or '', number of matches); ambiguous names give key ''."""
    level, found = match_names(value, candidates)
    return level, (found[0] if len(found) == 1 else ""), len(found)


# ---------------------------------------------------------------------------
# Reference indexes
# ---------------------------------------------------------------------------

class Reference:
    """Indexes over the source mapping (and the third-party list) used by every row decision."""

    def __init__(self, mapping, third_party: pd.DataFrame):
        self.mapping = mapping
        self.new_by_province: dict[str, dict[str, object]] = defaultdict(dict)
        for (pkey, wkey) in mapping.new_to_old:
            self.new_by_province[pkey][wkey] = mapping.target_for_new_unit(pkey, wkey)
        self.old_provinces = {old[0] for old in mapping.old_to_new}
        self.old_districts: dict[str, set[str]] = defaultdict(set)
        self.old_wards: dict[str, set[str]] = defaultdict(set)
        self.wards_of_district: dict[tuple[str, str], set[str]] = defaultdict(set)
        for pkey, dkey, wkey in mapping.old_to_new:
            self.old_districts[pkey].add(dkey)
            self.old_wards[pkey].add(wkey)
            self.wards_of_district[(pkey, dkey)].add(wkey)
        self.third_party_by_province: dict[str, set[str]] = defaultdict(set)
        for record in third_party.to_dict("records"):
            self.third_party_by_province[province_key(record["province"])].add(unit_key(record["ward"]))

    def new_province_key(self, province: object) -> str:
        resolved = self.mapping.resolve_new_province(province)
        return province_key(resolved) if resolved else ""

    def resolve_old_unit(self, norm: dict) -> tuple[str, tuple[str, str, str] | None]:
        """Old key of one row: EXACT as the audit does, else VARIANT by prefix/tone/accent, else UNRESOLVED."""
        if self.mapping.targets_for_old(norm["TinhThanh_Cu"], norm["QuanHuyen_Cu"], norm["PhuongXa_Cu"]):
            return "EXACT", self.mapping.old_key(norm["TinhThanh_Cu"], norm["QuanHuyen_Cu"], norm["PhuongXa_Cu"])
        pkey = province_key(norm["TinhThanh_Cu"])
        if pkey not in self.old_provinces or not clean_value(norm["QuanHuyen_Cu"]) or not clean_value(norm["PhuongXa_Cu"]):
            return "UNRESOLVED", None  # a blank field is never filled in
        _, district, n_district = unique_match(norm["QuanHuyen_Cu"], self.old_districts[pkey])
        if not district:
            return "UNRESOLVED", None
        _, ward, n_ward = unique_match(norm["PhuongXa_Cu"], self.wards_of_district[(pkey, district)])
        if not ward:
            return "UNRESOLVED", None
        return "VARIANT", (pkey, district, ward)


def classify_row(record: dict, reference: Reference) -> dict:
    """Classify one rejected OSM row.  ``record`` is a raw pairs row; no gold or label column is read."""
    mapping = reference.mapping
    norm = normalize_diff_record(record)
    pkey = reference.new_province_key(norm["TinhThanh_Moi"])
    out = {"Class": CLASS_IV, "SubClass": "NO_MATCH", "Field": "", "Level": "", "Candidate": "", "CandidateKey": "",
           "OldKeyStatus": "", "Verification": "NOT_VERIFIED", "ExistingWardAliasChangesLabel": "",
           "LabelRepeatsOwnOldDistrict": False, "LabelAlsoNamesATargetUnit": False, "SensitivityWard": ""}
    if not pkey:
        out["SubClass"] = "NEW_PROVINCE_UNRESOLVED"
        return out
    old_status, old_key = reference.resolve_old_unit(norm)
    out["OldKeyStatus"] = old_status
    old_targets = mapping.old_to_new.get(old_key, ()) if old_key else ()
    target_keys = {mapping.new_key(t.province, t.ward) for t in old_targets}
    # Raw labels, not alias-normalised ones: the district alias would turn a bare "Tây Hồ" into "Quận Tây Hồ" and hide
    # that the tag may be a ward.  Province and old fields still go through the verified aliases.
    values = [("PhuongXa_Moi", clean_value(record["PhuongXa_Moi"])), ("QuanHuyen_Moi", clean_value(record["QuanHuyen_Moi"]))]
    values = [(field, value) for field, value in values if value]
    new_units = reference.new_by_province[pkey]

    # A QuanHuyen_Moi that only repeats the row's own old district is the district tag, not a ward: the contributor may
    # simply not have updated it, even when a new ward of the same name exists (e.g. Quận Tây Hồ / Phường Tây Hồ).
    old_pkey = province_key(norm["TinhThanh_Cu"])
    own_district = ""
    if old_pkey in reference.old_provinces and clean_value(norm["QuanHuyen_Cu"]):
        _, own_district, _ = unique_match(norm["QuanHuyen_Cu"], reference.old_districts[old_pkey])
    kept = []
    for field, value in values:
        if field == "QuanHuyen_Moi" and own_district and match_names(value, [own_district])[1]:
            out["LabelRepeatsOwnOldDistrict"] = True
            _, repeated_key, _ = unique_match(value, new_units)
            out["LabelAlsoNamesATargetUnit"] = bool(repeated_key) and (pkey, repeated_key) in target_keys
            if out["LabelAlsoNamesATargetUnit"]:
                out["SensitivityWard"] = new_units[repeated_key].ward  # used only by the S3 sensitivity scenario
            continue
        kept.append((field, value))
    if not kept and out.get("LabelRepeatsOwnOldDistrict"):
        out.update({"Class": CLASS_II, "SubClass": "OLD_SYSTEM_DISTRICT_LABEL", "Field": "QuanHuyen_Moi",
                    "Verification": "LABEL_REPEATS_OWN_OLD_DISTRICT"})
        return out
    values = kept

    ambiguous = False
    for field, value in values:  # same field order as the Data 07 generator
        level, key, count = unique_match(value, new_units)
        if count > 1:
            ambiguous = True
        if not key:
            continue
        unit = new_units[key]
        out.update({"Field": field, "Level": level, "Candidate": unit.ward, "CandidateKey": key,
                    "ExistingWardAliasChangesLabel": resolve_ward_alias(value) != clean_value(value)})
        if (pkey, key) in target_keys:
            out.update({"Class": CLASS_I, "SubClass": f"{level}_IN_{field}",
                        "Verification": f"SOURCE_EDGE_{old_status}_OLD_KEY"})
        elif old_key:
            out.update({"Class": CLASS_IV, "SubClass": "CANDIDATE_NOT_A_TARGET_OF_OLD_UNIT",
                        "Verification": "CONTRADICTED_BY_SOURCE_EDGE"})
        else:
            out.update({"Class": CLASS_IV, "SubClass": "CANDIDATE_BUT_OLD_KEY_UNRESOLVED",
                        "Verification": "NOT_VERIFIED_OLD_KEY_UNRESOLVED"})
        return out
    if ambiguous:
        out["SubClass"] = "AMBIGUOUS_NEW_NAME"
        return out

    # An explicit type that disagrees with the only same-named new unit (Phường vs Xã) is reported, never "fixed".
    for field, value in values:
        prefix, core = split_type_prefix(normalise_text(value))
        if prefix:
            _, key, count = unique_match(core, new_units)
            if key and split_type_prefix(key)[0] != prefix:
                out.update({"SubClass": "UNIT_TYPE_MISMATCH", "Field": field, "Candidate": new_units[key].ward,
                            "CandidateKey": key, "Verification": "NOT_APPLIED_TYPE_DIFFERS"})
                return out

    # No new unit in the source table: third-party list, then labels that still belong to the old system.
    for field, value in values:
        level, key, count = unique_match(value, reference.third_party_by_province[pkey])
        if key:
            out.update({"Class": CLASS_III, "SubClass": f"THIRD_PARTY_LIST_{level}_IN_{field}", "Field": field,
                        "Level": level, "Candidate": key, "CandidateKey": key,
                        "Verification": "THIRD_PARTY_LIST_ONLY"})
            return out
    old_provinces = {pkey, province_key(norm["TinhThanh_Cu"])} & reference.old_provinces
    for field, value in values:
        for subclass, index in (("OLD_SYSTEM_DISTRICT_LABEL", reference.old_districts),
                                ("OLD_SYSTEM_WARD_LABEL", reference.old_wards)):
            for old_province in sorted(old_provinces):
                level, found = match_names(value, index[old_province])
                if found:
                    out.update({"Class": CLASS_II, "SubClass": subclass, "Field": field, "Level": level,
                                "Verification": "MATCHES_OLD_UNIT_NOT_NEW_UNIT"})
                    return out
    return out


# ---------------------------------------------------------------------------
# Overlay scenarios (in memory only)
# ---------------------------------------------------------------------------

def overlay_pairs(pairs: pd.DataFrame, decisions: dict[int, dict], include_variant_old_key: bool,
                  district_label_as_ward: bool = False) -> pd.DataFrame:
    """Copy of the pairs table with proposed aliases applied to class I rows (never written to disk).

    ``district_label_as_ward`` is the sensitivity switch: a district tag that repeats the row's own old district AND
    names a target ward (Quận Tây Hồ / Phường Tây Hồ) is read as that ward.  It is not part of the proposal.
    """
    frame = pairs.copy()
    for index, decision in decisions.items():
        ward = decision["Candidate"] if decision["Class"] == CLASS_I else (
            decision["SensitivityWard"] if district_label_as_ward else "")
        if not ward:
            continue
        if decision["OldKeyStatus"] != "EXACT" and not include_variant_old_key:
            continue
        if decision["OldKeyStatus"] == "UNRESOLVED":
            continue
        frame.at[index, "PhuongXa_Moi"] = ward
        if decision["OldKeyStatus"] == "VARIANT":
            province, district, ward = decision["OldKeyTuple"]
            frame.at[index, "TinhThanh_Cu"], frame.at[index, "QuanHuyen_Cu"], frame.at[index, "PhuongXa_Cu"] = (
                province, district, ward)
    return frame


def e2_summary(audit_rows: list[dict], population_units: int) -> dict:
    units = FEAS.unit_table(audit_rows)
    multi = [u for u in units if u["DistinctValidTargets"] >= 2]
    status = Counter(r["Status"] for r in audit_rows)
    rows_multi = sum(u["Rows"] for u in multi)
    return {
        "eligible_rows": status[FEAS.ST_ELIGIBLE], "eligible_old_units": len(units),
        "units_with_ge2_valid_targets": len(multi), "rows_in_those_units": rows_multi,
        "clusters": len({u["AdminGroup"] for u in multi}),
        "verdict": FEAS.classify_support(rows_multi, len(multi), population_units),
        "status_counts": dict(sorted(status.items())),
        "multi_target_units": multi,
    }


def load_inputs(root: Path) -> dict:
    paths = {"pairs": root / PAIRS, "data07": root / DATA07, "snapshot_full": root / SNAPSHOT_FULL,
             "mapping": root / MAPPING_CSV, "third_party_new_wards": root / THIRD_PARTY_NEW_WARDS}
    pairs = FEAS.read_required(paths["pairs"], FEAS.PAIRS_COLUMNS)
    data07 = FEAS.read_required(paths["data07"], FEAS.DATA07_COLUMNS)
    snapshot = FEAS.read_required(paths["snapshot_full"], FEAS.SNAPSHOT_COLUMNS)
    third_party = FEAS.read_required(paths["third_party_new_wards"], THIRD_PARTY_COLUMNS)
    mapping = load_administrative_mapping(paths["mapping"])
    gazetteer = T2Table.load(root / GAZETTEER_DIR)  # verifies the hashed tables against manifest.json
    return {"paths": paths, "pairs": pairs, "data07": data07, "snapshot": snapshot, "third_party": third_party,
            "mapping": mapping, "gazetteer": gazetteer}


def compute(root: Path) -> dict:
    data = load_inputs(root)
    mapping, gazetteer, pairs = data["mapping"], data["gazetteer"], data["pairs"]
    data07_ids = set(data["data07"]["ID_Node"])
    baseline = FEAS.audit_osm_rows(pairs, data["snapshot"], mapping, gazetteer, data07_ids)
    reference = Reference(mapping, data["third_party"])
    target_indexes = [i for i, r in enumerate(baseline) if r["SubReason"] == "NEW_WARD_NOT_A_KNOWN_UNIT"]
    records = pairs.to_dict("records")
    decisions: dict[int, dict] = {}
    for index in target_indexes:
        decision = classify_row(records[index], reference)
        norm = normalize_diff_record(records[index])
        _, old_key = reference.resolve_old_unit(norm)
        decision["OldKeyTuple"] = old_key
        decisions[index] = decision
    population = FEAS.gazetteer_multi_target_units(gazetteer)
    scenarios = {
        "S0_BASELINE": e2_summary(baseline, population),
        "S1_ALIAS_EXACT_OLD_KEY": e2_summary(FEAS.audit_osm_rows(
            overlay_pairs(pairs, decisions, False), data["snapshot"], mapping, gazetteer, data07_ids), population),
        "S2_ALIAS_PLUS_VARIANT_OLD_KEY": e2_summary(FEAS.audit_osm_rows(
            overlay_pairs(pairs, decisions, True), data["snapshot"], mapping, gazetteer, data07_ids), population),
        "S3_SENSITIVITY_DISTRICT_LABEL_AS_WARD": e2_summary(FEAS.audit_osm_rows(
            overlay_pairs(pairs, decisions, True, True), data["snapshot"], mapping, gazetteer, data07_ids), population),
    }
    return {**data, "baseline": baseline, "reference": reference, "target_indexes": target_indexes,
            "decisions": decisions, "scenarios": scenarios, "population": population}


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

RAW_COLUMNS = ("TinhThanh_Cu", "QuanHuyen_Cu", "PhuongXa_Cu", "TinhThanh_Moi", "QuanHuyen_Moi", "PhuongXa_Moi")


def row_table(data: dict) -> list[dict]:
    records = data["pairs"].to_dict("records")
    rows = []
    for index in data["target_indexes"]:
        record, decision, audit = records[index], data["decisions"][index], data["baseline"][index]
        rows.append({
            "ID_Node": audit["ID_Node"], "SoNha": record["SoNha"], "TenDuong": record["TenDuong"],
            **{name: record[name] for name in RAW_COLUMNS},
            "Class": decision["Class"], "SubClass": decision["SubClass"], "Field": decision["Field"],
            "MatchLevel": decision["Level"], "ProposedWard": decision["Candidate"] if decision["Class"] == CLASS_I else "",
            "OldKeyStatus": decision["OldKeyStatus"], "Verification": decision["Verification"],
            "ExistingWardAliasChangesLabel": decision["ExistingWardAliasChangesLabel"],
            "LabelRepeatsOwnOldDistrict": decision["LabelRepeatsOwnOldDistrict"],
            "LabelAlsoNamesATargetUnit": decision["LabelAlsoNamesATargetUnit"],
            "OtherNewUnitSameCore": decision["Candidate"] if decision["SubClass"] == "UNIT_TYPE_MISMATCH" else "",
            "OldKeyNormalized": audit["OldKeyNormalized"], "InData07": audit["InData07"],
            "OldKeyResolved": "|".join(decision["OldKeyTuple"]) if decision["OldKeyTuple"] else "",
        })
    return rows


def group_table(rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[name] for name in RAW_COLUMNS)].append(row)
    table = []
    for key, members in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        first = members[0]
        table.append({**dict(zip(RAW_COLUMNS, key)), "Rows": len(members), "Class": first["Class"],
                      "SubClass": first["SubClass"], "ProposedWard": first["ProposedWard"],
                      "OldKeyStatus": first["OldKeyStatus"], "Verification": first["Verification"]})
    return table


def alias_proposals(data: dict, rows: list[dict]) -> list[dict]:
    """Proposed (not applied) aliases: class I rows grouped by field, label and new province."""
    mapping = data["mapping"]
    groups: dict[tuple, list[dict]] = defaultdict(list)
    records = data["pairs"].to_dict("records")
    for position, index in enumerate(data["target_indexes"]):
        row = rows[position]
        if row["Class"] != CLASS_I:
            continue
        norm = normalize_diff_record(records[index])
        pkey = province_key(mapping.resolve_new_province(norm["TinhThanh_Moi"]))
        label = normalise_text(norm[row["Field"]])
        groups[(row["Field"], label, pkey, row["ProposedWard"])].append(row)
    table = []
    for (field, label, pkey, ward), members in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        table.append({
            "Field": field, "NormalizedLabel": label, "NewProvinceKey": pkey, "ProposedWard": ward,
            "MatchLevel": members[0]["MatchLevel"], "Rows": len(members),
            "OldUnits": len({m["OldKeyResolved"] for m in members if m["OldKeyResolved"]}),
            "RowsWithExactOldKey": sum(1 for m in members if m["OldKeyStatus"] == "EXACT"),
            "RowsWithVariantOldKey": sum(1 for m in members if m["OldKeyStatus"] == "VARIANT"),
            "ExistingWardAliasChangesLabel": members[0]["ExistingWardAliasChangesLabel"],
            "Applied": False,
        })
    return table


def class_table(rows: list[dict], scenarios: dict) -> list[dict]:
    table = []
    for cls in CLASSES:
        members = [r for r in rows if r["Class"] == cls]
        units = {r["OldKeyResolved"] for r in members if r["OldKeyResolved"]}
        subs = Counter(r["SubClass"] for r in members)
        table.append({
            "Class": cls, "Rows": len(members), "RowShare": f"{len(members)}/{len(rows)}",
            "OldUnitsResolved": len(units), "RawTagGroups": len({tuple(r[n] for n in RAW_COLUMNS) for r in members}),
            "SubClasses": json.dumps(dict(sorted(subs.items())), ensure_ascii=False),
            "E2_Runnable": ("ONLY_VIA_ALIAS_SEE_SCENARIOS" if cls == CLASS_I
                            else "NO_NOT_A_NEW_UNIT" if cls == CLASS_II
                            else "NO_NEEDS_SOURCE_EDGES" if cls == CLASS_III else "NOT_EVALUABLE"),
        })
    return table


def reproduction_rows(data: dict) -> list[dict]:
    status = Counter(r["Status"] for r in data["baseline"])
    observed = {
        "pairs_rows": len(data["pairs"]), "unresolved_rows": len(data["target_indexes"]),
        "excluded_rows": status[FEAS.ST_NEW_UNRESOLVED] + status[FEAS.ST_OLD_UNRESOLVED],
        "new_target_unresolved": status[FEAS.ST_NEW_UNRESOLVED], "old_key_not_in_source": status[FEAS.ST_OLD_UNRESOLVED],
        "eligible": status[FEAS.ST_ELIGIBLE],
    }
    return [{"Item": key, "Claimed_G2_6": claimed, "Observed": observed[key],
             "Status": "MATCH" if claimed == observed[key] else "MISMATCH"} for key, claimed in EXPECTED.items()]


def third_party_coverage(data: dict) -> dict:
    """How far the third-party list can be trusted as a second opinion on the source table."""
    mapping_units = {(p, w) for (p, w) in data["mapping"].new_to_old}
    third = {(province_key(r["province"]), unit_key(r["ward"])) for r in data["third_party"].to_dict("records")}
    return {"mapping_new_units": len(mapping_units), "third_party_units": len(third),
            "in_both": len(mapping_units & third), "only_in_mapping": len(mapping_units - third),
            "only_in_third_party": len(third - mapping_units)}


def build_metrics(data: dict, rows: list[dict], proposals: list[dict]) -> dict:
    counts = Counter(r["Class"] for r in rows)
    s1, s2 = (data["scenarios"][k] for k in ("S1_ALIAS_EXACT_OLD_KEY", "S2_ALIAS_PLUS_VARIANT_OLD_KEY"))
    # E2 verdict follows the G2-6 rule: RUNNABLE_AFTER_ALIAS needs >= min_units units and >= min_rows rows with
    # >= 2 valid targets once the proposed aliases are applied; otherwise the source is not enough.
    runnable = s1["verdict"] == "RUNNABLE_NOW"
    upper = s2["verdict"] == "RUNNABLE_NOW"
    verdict = ("RUNNABLE_AFTER_ALIAS" if runnable else "NEEDS_NEW_SOURCE")
    return {
        "script_version": SCRIPT_VERSION, "thresholds": FEAS.THRESHOLDS,
        "rows_classified": len(rows), "class_counts": dict(sorted(counts.items())),
        "subclass_counts": dict(sorted(Counter(f"{r['Class']}/{r['SubClass']}" for r in rows).items())),
        "proposed_aliases": len(proposals), "proposed_alias_rows": sum(p["Rows"] for p in proposals),
        "scenarios": {name: {k: v for k, v in summary.items() if k != "multi_target_units"}
                      for name, summary in data["scenarios"].items()},
        "rows_label_repeats_own_old_district_all_classes": sum(1 for r in rows if r["LabelRepeatsOwnOldDistrict"] is True),
        "rows_district_label_also_names_a_target_unit": sum(
            1 for r in rows if r["LabelAlsoNamesATargetUnit"] is True),
        "class_I_old_units_resolved": len({r["OldKeyResolved"] for r in rows if r["Class"] == CLASS_I}),
        "e2_verdict": verdict, "e2_runnable_in_upper_estimate": upper,
        "e2_runnable_in_sensitivity_s3": data["scenarios"]["S3_SENSITIVITY_DISTRICT_LABEL_AS_WARD"]["verdict"] == "RUNNABLE_NOW",
        "estimate_note": "S1/S2 overlay the proposed aliases in memory; they are ESTIMATES, nothing is applied or written to a corpus",
        "third_party_coverage": third_party_coverage(data),
        "gazetteer_old_units_with_fan_out_ge2": data["population"],
    }


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

def declared_manifest(out: Path, started: str) -> dict:
    return {
        "script_version": SCRIPT_VERSION, "declared_at_utc": started, "seed": "NOT_USED_NO_SAMPLING",
        "thresholds": FEAS.THRESHOLDS,
        "rules": {
            "population": "OSM diff rows with SubReason NEW_WARD_NOT_A_KNOWN_UNIT under script 74's Data 07 filter order",
            "class_I": "label matches ONE new unit of the new province by prefix/tone/accent AND that unit is a target of the "
                       "row's old unit in the source edge table",
            "class_II": "no new unit matches, but the label matches an old district or old ward of the same province",
            "class_III": "no new unit in the source table, but the third-party 3221-ward list has it",
            "class_IV": "everything else, including ambiguous names, candidates contradicted by the source edge and "
                        "candidates whose old key cannot be resolved",
            "guards": "explicit prefix never changed; bare numbers never matched; unique match required; blank old fields "
                      "never filled in",
            "scenarios": "S1 applies class I aliases where the old key already resolves exactly; S2 also canonicalises "
                         "old fields that match by variant (upper estimate of the proposal); S3 is a sensitivity run that "
                         "additionally reads a district tag repeating the row's own old district as a ward when a target "
                         "ward has that name (NOT part of the proposal)",
        },
        "out_dir": out.as_posix(),
    }


def execute(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    out = Path(args.out_dir)
    out = out if out.is_absolute() else root / out
    if out.exists():
        print(f"refuse to overwrite existing output directory: {out}", file=sys.stderr)
        return 3
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        data = compute(root)
    except (FileNotFoundError, ValueError) as error:
        print(f"input error: {error}", file=sys.stderr)
        return 2
    reproduction = reproduction_rows(data)
    mismatch = [r["Item"] for r in reproduction if r["Status"] != "MATCH"]
    if mismatch and not args.allow_mismatch:
        print(f"G2-6 numbers not reproduced ({mismatch}); stop and report", file=sys.stderr)
        return 4
    out.mkdir(parents=True)
    manifest = declared_manifest(out, started)
    dump_json(out / "run_manifest.json", manifest)

    rows = row_table(data)
    proposals = alias_proposals(data, rows)
    metrics = build_metrics(data, rows, proposals)
    outputs = {}
    outputs["reproduction_check.csv"] = write_csv(out / "reproduction_check.csv", reproduction,
                                                   ["Item", "Claimed_G2_6", "Observed", "Status"])
    outputs["row_classification.csv"] = write_csv(out / "row_classification.csv", rows, [
        "ID_Node", "SoNha", "TenDuong", *RAW_COLUMNS, "Class", "SubClass", "Field", "MatchLevel", "ProposedWard",
        "OldKeyStatus", "Verification", "ExistingWardAliasChangesLabel", "LabelRepeatsOwnOldDistrict",
        "LabelAlsoNamesATargetUnit", "OtherNewUnitSameCore", "OldKeyNormalized", "InData07", "OldKeyResolved"])
    outputs["tag_groups.csv"] = write_csv(out / "tag_groups.csv", group_table(rows), [
        *RAW_COLUMNS, "Rows", "Class", "SubClass", "ProposedWard", "OldKeyStatus", "Verification"])
    outputs["class_summary.csv"] = write_csv(out / "class_summary.csv", class_table(rows, data["scenarios"]), [
        "Class", "Rows", "RowShare", "OldUnitsResolved", "RawTagGroups", "SubClasses", "E2_Runnable"])
    outputs["proposed_aliases.csv"] = write_csv(out / "proposed_aliases.csv", proposals, [
        "Field", "NormalizedLabel", "NewProvinceKey", "ProposedWard", "MatchLevel", "Rows", "OldUnits",
        "RowsWithExactOldKey", "RowsWithVariantOldKey", "ExistingWardAliasChangesLabel", "Applied"])
    scenario_rows = [{"Scenario": name, **{k: (json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, dict) else v)
                                           for k, v in summary.items() if k != "multi_target_units"}}
                     for name, summary in data["scenarios"].items()]
    multi_rows = [{"Scenario": name, **unit} for name, summary in data["scenarios"].items()
                  for unit in summary["multi_target_units"]]
    outputs["e2_units_after_alias.csv"] = write_csv(out / "e2_units_after_alias.csv", multi_rows, [
        "Scenario", "OldKeyNormalized", "AdminGroup", "Rows", "RowsInData07", "DistinctValidTargets", "GazetteerFanOut",
        "FanOutObservedShare", "Relations", "DistinctStreets", "StreetDependence"])
    outputs["e2_scenarios.csv"] = write_csv(out / "e2_scenarios.csv", scenario_rows, [
        "Scenario", "eligible_rows", "eligible_old_units", "units_with_ge2_valid_targets", "rows_in_those_units",
        "clusters", "verdict", "status_counts"])
    dump_json(out / "metrics.json", metrics)

    inputs = {name: {"path": path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path),
                     "sha256": sha256_file(path)} for name, path in data["paths"].items()}
    for name in ("edges.csv", "non_atomic_transitions.csv", "manifest.json"):
        inputs[f"gazetteer_{name}"] = {"path": (GAZETTEER_DIR / name).as_posix(), "sha256": sha256_file(root / GAZETTEER_DIR / name)}
    manifest.update({
        "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(), "inputs": inputs,
        "source_sha256": {rel: sha256_file(root / rel) for rel in SOURCE_FILES},
        "rows_in": {"osm_pairs": len(data["pairs"]), "classified": len(rows)},
        "rows_out": outputs,
        "outputs_sha256": {p.name: sha256_file(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != "run_manifest.json"},
    })
    dump_json(out / "run_manifest.json", manifest)
    print(f"done -> {out}")
    print(json.dumps({"classes": metrics["class_counts"], "e2": metrics["e2_verdict"],
                      "scenarios": {k: v["verdict"] for k, v in data["scenarios"].items()}}, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--root", type=Path, default=REPO)
    parser.add_argument("--allow-mismatch", action="store_true", help="debug only: continue if G2-6 numbers differ")
    return execute(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
