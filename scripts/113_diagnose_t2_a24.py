"""Post-hoc A24 row diagnosis; writes only identifiers, categories and counts."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
import importlib
import json
from pathlib import Path
import pickle
import re
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
BUILDER = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
PREVIOUS = importlib.import_module("scripts.106_diagnose_t2_new_to_old")
OUT = Path("data/interim/evaluation/a24_diag_20261115")
SETTLEMENT_NAME = re.compile(
    r"(?<!\w)(thôn|xóm|ấp|bản|buôn|làng|khu phố|kp|tổ dân phố|tdp|khóm|khối|khu vực)\s+"
    r"([^,;()]+)", re.IGNORECASE)


def settlement_keys(head: str) -> set[tuple[str, str]]:
    """Keep settlement type; only explicit abbreviations share a canonical type."""
    from src.evaluation.leak_guard import normalize_for_overlap
    result = set()
    for match in SETTLEMENT_NAME.finditer(head or ""):
        marker = match.group(1).casefold()
        marker = {"kp": "khu phố", "tdp": "tổ dân phố"}.get(marker, marker)
        name = match.group(2).strip(" .:-")
        # An explicit village marker can introduce a numeric name; stop at administrative fields.
        name = re.split(r"\s+(?:phường|xã|quận|huyện|tỉnh|thành phố)\s+", name, maxsplit=1, flags=re.IGNORECASE)[0]
        if any(char.isalnum() for char in name):
            result.add((normalize_for_overlap(marker), normalize_for_overlap(name)))
    return result


def settlement_names(head: str) -> set[str]:
    """Legacy name-only key, retained solely for the review sensitivity table."""
    return {name for _, name in settlement_keys(head)}


def settlement_gate(rows: list[dict], query_ids: set[tuple[str, str]]) -> dict:
    """Count N10b on NO_STREET queries; labels qualify anchors only."""
    from src.data.administrative_mapping import province_key
    variants = ("legacy_province", "typed_province", "typed_province_no_numeric",
                "typed_code", "typed_code_no_numeric")
    indexes = {variant: defaultdict(set) for variant in variants}

    def keys(row, variant):
        scope = row["code"] if "code" in variant else province_key(row["province"])
        if not scope:
            return set()
        entries = settlement_keys(row["head"])
        if "no_numeric" in variant:
            entries = {(kind, name) for kind, name in entries if not name.isdecimal()}
        return {(scope, name) if variant == "legacy_province" else (scope, kind, name)
                for kind, name in entries}

    for row in rows:
        if row["scored"] and row["gold_status"] == "RESOLVED" and row["gold"] is not None:
            for variant in variants:
                for key in keys(row, variant):
                    indexes[variant][key].add((row["dataset"], row["row_id"]))
    queries = [r for r in rows if (r["dataset"], r["row_id"]) in query_ids]
    counts = {variant: sum(any(indexes[variant][key] - {(row["dataset"], row["row_id"])}
                               for key in keys(row, variant)) for row in queries)
              for variant in variants}
    return {"no_street_rows": len(queries),
            "readable_name_rows": sum(bool(settlement_keys(r["head"])) for r in queries),
            **counts, "declared_threshold": 30,
            "status": "GATE_PASS" if counts["typed_province"] >= 30 else "GATE_FAIL"}


def classify_row(row: dict, outcome: dict, geometry: dict) -> tuple[str, str, str]:
    """Exclusive ordered diagnosis; system resolution and operating points are unchanged."""
    if outcome["answered"]:
        return ("ANSWER_OK" if outcome["key"] == row["gold"] else "ANSWER_WRONG", outcome["source"], "")
    size = outcome["set_size"]
    if size >= 2:
        return ("SET_HIT" if row["gold"] in outcome["set_keys"] else "SET_MISS", outcome["source"], "")
    if size == 1:
        return "SET_SINGLE", outcome["source"], ""
    if not row["street"]:
        return "NO_STREET", "", PREVIOUS.head_type(row["head"])
    evidence = row["L"].ge
    missing = any(poly is None for poly in geometry.get("cands", {}).values())
    if missing or evidence.unusable_reason.startswith("WARD_INCOMPLETE"):
        return "GEOM_UNUSABLE:WARD_INCOMPLETE", "", ""
    # Unusable ward layers leave line counters at zero; the dumped catalog distinguishes missing streets.
    if geometry.get("line_count", evidence.n_lines_any) == 0:
        return "NO_STREET_GEOMETRY", "", ""
    if evidence.usable and geometry.get("new") is not None and evidence.n_lines_near == 0:
        return "STREET_NOT_IN_NEW_WARD", "", ""
    touched = sum(length >= 30.0 for length in evidence.lengths.get(50, {}).values())
    if touched >= 4:
        return "MULTI_TOUCHED_4+", "", ""
    if geometry.get("new") is None or evidence.unusable_reason in ("NO_NEW_POLYGON", "WARD_NO_NEW_POLYGON"):
        return "GEOM_UNUSABLE:NO_NEW_POLYGON", "", ""
    return "OTHER", "", ""


def summarize(rows: list[dict]) -> dict:
    return {
        "rows": len(rows), "buckets": dict(sorted(Counter(r["bucket"] for r in rows).items())),
        "answers_by_source": {
            source: {bucket: sum(r["answer_source"] == source and r["bucket"] == bucket for r in rows)
                     for bucket in ("ANSWER_OK", "ANSWER_WRONG")}
            for source in ("STREET", "B1-BLOCK", "PLACE")},
        "no_street_head_types": dict(sorted(Counter(r["head_type"] for r in rows if r["bucket"] == "NO_STREET").items())),
        "settlement_anchor_gate": {
            "no_street_rows": sum(r["bucket"] == "NO_STREET" for r in rows),
            "readable_name_rows": sum(r["settlement_readable"] for r in rows),
            "other_labeled_row_same_province": sum(r["settlement_other_labeled"] for r in rows)}}


def main() -> int:
    from src.data.administrative_mapping import province_key
    check = json.loads((REPO / BUILDER.WORK / "check_a24.json").read_text(encoding="utf-8"))
    if check["status"] != "MATCH":
        raise RuntimeError("A24 must reproduce before diagnosis")
    target = REPO / OUT
    if any((target / name).exists() for name in ("rows.csv", "counts.json")):
        raise FileExistsError(target)
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    with (REPO / s110.PLACES_PKL).open("rb") as stream:
        places = pickle.load(stream)
    dumps = {}
    for dataset in ("tb729", "a15", "a19", "a24"):
        folder = BUILDER.WORK / "v6" if dataset == "a24" else s110.DEV_V6_DIR
        with (REPO / folder / f"dump_{dataset}.pkl").open("rb") as stream:
            dumps[dataset] = pickle.load(stream)
    # Only main-set rows with a resolved answer are allowed to act as checked anchors.
    index = defaultdict(set)
    for dataset, data in dumps.items():
        for row in data["rows"]:
            if row["scored"] and row["gold"] is not None and row["gold_status"] == "RESOLVED":
                for name in settlement_keys(row["head"]):
                    index[(province_key(row["province"]), name)].add((dataset, row["row_id"]))
    data = dumps["a24"]
    config = data["frozen"]["systems"]["PRIMARY"]
    outcomes = BUILDER.resolve_dump_without_gold(data, config, places)
    # Source is metadata only; no appendix text is needed for this join.
    with (REPO / s110.CANDIDATES).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"row_id", "source"}.issubset(reader.fieldnames or []):
            raise ValueError("Missing source metadata columns")
        sources = {row["row_id"]: row["source"] for row in reader}
    rows = []
    for row, outcome in zip(data["rows"], outcomes):
        if not row["scored"]:
            continue
        from src.evaluation.t2_lookup import street_key
        geometry = {**data["geo"].get(row["code"], {}),
                    "line_count": len(data["lines"].get(street_key(row["street"]), []))}
        bucket, answer_source, head = classify_row(row, outcome, geometry)
        names = settlement_keys(row["head"]) if bucket == "NO_STREET" else set()
        other = any(index[(province_key(row["province"]), name)] - {("a24", row["row_id"])} for name in names)
        rows.append({"row_id": row["row_id"], "code": row["code"], "bucket": bucket,
                     "answer_source": answer_source, "head_type": head, "province": province_key(row["province"]),
                     "source": sources[row["row_id"]], "settlement_readable": int(bool(names)),
                     "settlement_other_labeled": int(other)})
    if len(rows) != 875 or len({r["row_id"] for r in rows}) != 875:
        raise RuntimeError("A24 main set differs from the declared 875 unique rows")
    counts = summarize(rows)
    counts["by_source"] = {source: summarize([r for r in rows if r["source"] == source]) for source in sorted({r["source"] for r in rows})}
    counts["by_province_ge30"] = {province: summarize([r for r in rows if r["province"] == province])
                                    for province, n in sorted(Counter(r["province"] for r in rows).items()) if n >= 30}
    counts["note"] = "Post-hoc diagnosis on used development data; report 66 is unchanged."
    target.mkdir(parents=True, exist_ok=True)
    fields = ("row_id", "code", "bucket", "answer_source", "head_type", "settlement_readable", "settlement_other_labeled")
    with (target / "rows.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    (target / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
