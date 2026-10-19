"""G2-4a: freeze the Sprint 4 institutional-address candidate pool (site/document groups, duplicates, repeat set).

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.82_freeze_candidate_pool                      # writes candidate_pool_20261020_v1
    python -m scripts.82_freeze_candidate_pool --out-dir data/interim/annotation/sprint04/candidate_pool_20261020_v2

Reads (hash-checked against each directory's manifest): TB729 v2 ``candidates.csv``, TB243 v3 ``candidates.csv``,
pilot v2 ``source_review_queue.json``, gazetteer s3_v2 ``edges.csv``/``non_atomic_transitions.csv`` (TP.HCM ward
codes only) and the Sprint 3 corpus (through ``leak_guard.load_corpus_records``, which checks its own manifest).
Writes ``samples.csv``, ``dedupe_decisions.csv``, ``repeat_set.csv``, ``repeat_mapping_round1.csv`` and
``pool_manifest.json``.  CSVs are byte-identical between runs; the manifest differs only by time stamps and out_dir.

No label, no label suggestion, no model.  Exit codes: 0 ok, 1 pool check failed, 2 input error, 3 refuse to overwrite.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.data import sprint4_candidate_pool as pool
from src.evaluation.leak_guard import load_corpus_records

BASE = Path("data/interim/annotation/sprint04")
DEFAULT_TB729 = BASE / "tb729_candidates_20261019_v2" / "candidates.csv"
DEFAULT_TB243 = BASE / "tb243_candidates_20261016_v3" / "candidates.csv"
DEFAULT_PILOT = BASE / "pilot_review_20261008_v2" / "source_review_queue.json"
DEFAULT_GAZETTEER = Path("data/processed/gazetteer/s3_v2")
DEFAULT_CORPUS = Path("data/processed/annotation/sprint03/corpus_v1_release2")
DEFAULT_OUT = BASE / "candidate_pool_20261020_v1"
HCM_PROVINCE = "Thành phố Hồ Chí Minh"

TB729_COLUMNS = (
    "row_id", "document_group", "page", "row_position", "reference_ward_code", "address_block", "new_address_part",
    "old_address_part", "has_old_address", "old_address_split", "old_gazetteer_check", "new_part_names_unit",
    "multi_location", "bbox_normalized", "image_sha256", "matches_pilot_sample_id", "source_text_review",
)
TB243_COLUMNS = (
    "row_id", "document_group", "unit_by_address", "address_no_phone", "has_old_number_note", "text_layer_suspect",
    "ward_mismatch", "restored_from_pdf", "multi_point", "phone_token_inside_address", "text_layer_page",
    "source_line_start", "source_line_end",
)
PILOT_KEYS = ("sample_id", "text", "source_key", "start", "end", "document_group", "site_group")
EDGE_COLUMNS = ("old_province", "old_ward", "new_province", "new_ward", "new_ward_code")
NON_ATOMIC_COLUMNS = ("new_province", "new_ward", "new_ward_code")
OUTPUT_FILES = ("samples.csv", "dedupe_decisions.csv", "repeat_set.csv", "repeat_mapping_round1.csv")


class InputError(Exception):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path, required: tuple[str, ...]) -> list[dict]:
    if not path.exists():
        raise InputError(f"missing file: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            raise InputError(f"{path}: missing columns {missing}")
        return list(reader)


def write_csv(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_hash(path: Path, manifest: Path, key: str, name: str) -> str:
    """Input file must match the hash its producing run recorded (outputs_sha256 / output_sha256)."""
    if not path.exists() or not manifest.exists():
        raise InputError(f"missing file: {path if not path.exists() else manifest}")
    recorded = json.loads(manifest.read_text(encoding="utf-8")).get(key, {}).get(name)
    observed = sha256_file(path)
    if recorded != observed:
        raise InputError(f"HASH_MISMATCH {path}: manifest {recorded} != file {observed}")
    return observed


def load_hcm_reference(gazetteer: Path) -> tuple[dict[str, str], dict[str, set[str]], dict[str, str]]:
    """TP.HCM new ward name -> code (edges + non-atomic special zone) and old ward -> new codes (pilot mentions)."""
    hashes = {name: check_hash(gazetteer / name, gazetteer / "manifest.json", "output_sha256", name)
              for name in ("edges.csv", "non_atomic_transitions.csv")}
    new_codes: dict[str, str] = {}
    old_to_new: dict[str, set[str]] = {}
    for row in read_csv(gazetteer / "edges.csv", EDGE_COLUMNS):
        if row["new_province"] != HCM_PROVINCE:
            continue
        key = pool.tone_key(row["new_ward"])
        if new_codes.setdefault(key, row["new_ward_code"]) != row["new_ward_code"]:
            raise InputError(f"two codes for one TP.HCM ward name: {row['new_ward_code']}")
        old_to_new.setdefault(pool.tone_key(row["old_ward"]), set()).add(row["new_ward_code"])
    for row in read_csv(gazetteer / "non_atomic_transitions.csv", NON_ATOMIC_COLUMNS):
        if row["new_province"] == HCM_PROVINCE:
            new_codes.setdefault(pool.tone_key(row["new_ward"]), row["new_ward_code"])
    return new_codes, old_to_new, hashes


def load_pilot(path: Path) -> tuple[list[dict], str]:
    digest = check_hash(path, path.parent / "manifest.json", "output_sha256", path.name)
    entries = json.loads(path.read_text(encoding="utf-8"))
    for entry in entries:
        missing = [k for k in PILOT_KEYS if k not in entry]
        if missing:
            raise InputError(f"pilot entry without {missing}")
    return entries, digest


def source_hashes() -> dict[str, str]:
    files = ("scripts/82_freeze_candidate_pool.py", "src/data/sprint4_candidate_pool.py", "src/evaluation/leak_guard.py")
    return {name: sha256_file(Path(name)) for name in files}


def run(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        print(f"refuse to overwrite {out_dir}; choose a new --out-dir (_v2)", file=sys.stderr)
        return 3
    declared = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        tb729_hash = check_hash(Path(args.tb729), Path(args.tb729).parent / "transcription_manifest.json",
                                "outputs_sha256", "candidates.csv")
        tb243_hash = check_hash(Path(args.tb243), Path(args.tb243).parent / "run_manifest.json",
                                "outputs_sha256", "candidates.csv")
        tb729 = read_csv(Path(args.tb729), TB729_COLUMNS)
        tb243 = read_csv(Path(args.tb243), TB243_COLUMNS)
        pilot, pilot_hash = load_pilot(Path(args.pilot))
        new_codes, old_to_new, gazetteer_hashes = load_hcm_reference(Path(args.gazetteer))
        corpus, corpus_hashes = load_corpus_records(Path(args.corpus_dir))
    except (InputError, FileNotFoundError, ValueError) as error:
        print(f"input error: {error}", file=sys.stderr)
        return 2
    if {r["document_group"] for r in tb729} != {pool.DOC_TB729} or {r["document_group"] for r in tb243} != {pool.DOC_TB243}:
        print("input error: unexpected document_group in candidates", file=sys.stderr)
        return 2

    try:
        result = pool.freeze(tb729, tb243, pilot, new_codes, old_to_new, corpus)
    except pool.PoolError as error:
        print(f"pool check failed: {error}", file=sys.stderr)
        return 1
    counts = result["counts"]
    problems = []
    if sum(v["samples"] for v in counts["by_role"].values()) != counts["samples_total"]:
        problems.append("roles do not add up")
    if counts["unresolved_s3_overlap"]:
        problems.append(f"{counts['unresolved_s3_overlap']} unresolved Sprint 3 overlaps")
    site_roles: dict[str, set[str]] = {}
    for row in result["sample_rows"]:
        site_roles.setdefault(row["site_group"], set()).add(row["role"])
    if any({pool.ROLE_PILOT, pool.ROLE_REPEAT} <= roles for roles in site_roles.values()):
        problems.append("a site group holds both pilot and repeat samples")
    if len(result["repeat_rows"]) > pool.REPEAT_SIZE:
        problems.append("repeat set larger than 30")
    if problems:
        print("pool check failed: " + "; ".join(problems), file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True)
    write_csv(out_dir / "samples.csv", pool.SAMPLE_COLUMNS, result["sample_rows"])
    write_csv(out_dir / "dedupe_decisions.csv", pool.DEDUPE_COLUMNS, result["dedupe_rows"])
    write_csv(out_dir / "repeat_set.csv", pool.REPEAT_COLUMNS, result["repeat_rows"])
    write_csv(out_dir / "repeat_mapping_round1.csv", pool.MAPPING_COLUMNS, result["mapping_rows"])
    manifest = {
        "script_version": pool.RULE_VERSION,
        "declared_at_utc": declared,
        "out_dir": out_dir.as_posix(),
        "seed": pool.SEED,
        "seed_use": ["repeat stratum shuffle", "repeat display order", "track site-group shuffle"],
        "rules": {
            "sample_unit": "TB729: new part and old part cut by offset in address_block (SINGLE when no explicit "
                           "'(địa chỉ cũ:' marker); TB243: address_no_phone",
            "site_group": "new ward code (site_ward_<code>), joined by union-find on MERGE_GROUP decisions",
            "document_group": [pool.DOC_TB729, pool.DOC_TB243],
            "near_duplicate": f"SequenceMatcher ratio >= {pool.NEAR_DUP_THRESHOLD} on scripts/18 normalize_text",
            "internal_pairs": "same ward -> MERGE (no-op); different province -> KEEP_SEPARATE; else MERGE; "
                              "exact/normalized duplicates exclude the later sample",
            "pilot": "all pilot samples keep PILOT; their site groups and ward groups named by QH-KT pilot text "
                     "are excluded from the repeat set",
            "sprint3": "any match with test -> exclude; exact/normalized with train/dev -> exclude; "
                       "near with train/dev -> FLAG_NOT_HOLDOUT",
            "repeat": f"{pool.REPEAT_SIZE} samples, equal share per document, proportional strata "
                      f"(document|part|hard) with >= 1 per non-empty stratum, <= {pool.MAX_REPEAT_PER_SITE} per site "
                      "group and <= 1 per source row",
            "track": "site groups shuffled per document (seed 42), documents interleaved starting with TB729; "
                     "no size cut",
            "hard_flags": "TB729: multi_location, old_gazetteer_check != MATCH (old/single part); "
                          "TB243: ward_mismatch, has_old_number_note",
        },
        "python": platform.python_version(),
        "inputs_sha256": {
            Path(args.tb729).as_posix(): tb729_hash,
            Path(args.tb243).as_posix(): tb243_hash,
            Path(args.pilot).as_posix(): pilot_hash,
            **{(Path(args.gazetteer) / k).as_posix(): v for k, v in gazetteer_hashes.items()},
            **{(Path(args.corpus_dir) / k).as_posix(): v for k, v in corpus_hashes.items()},
        },
        "source_sha256": source_hashes(),
        "rows_in": {"tb729": len(tb729), "tb243": len(tb243), "pilot": len(pilot),
                    **{f"sprint3_{k}": len(v) for k, v in corpus.items()}},
        "rows_out": {"samples.csv": len(result["sample_rows"]), "dedupe_decisions.csv": len(result["dedupe_rows"]),
                     "repeat_set.csv": len(result["repeat_rows"]),
                     "repeat_mapping_round1.csv": len(result["mapping_rows"])},
        "counts": counts,
        "repeat_selection": result["repeat_info"],
        "pilot_ward_mentions": result["pilot_mentions"],
        "labels": "none; no label suggestion, no model run on candidates",
        "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "outputs_sha256": {name: sha256_file(out_dir / name) for name in OUTPUT_FILES},
    }
    (out_dir / "pool_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    print(json.dumps({"out_dir": out_dir.as_posix(), "by_role": counts["by_role"],
                      "repeat": len(result["repeat_rows"])}, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tb729", default=str(DEFAULT_TB729))
    parser.add_argument("--tb243", default=str(DEFAULT_TB243))
    parser.add_argument("--pilot", default=str(DEFAULT_PILOT))
    parser.add_argument("--gazetteer", default=str(DEFAULT_GAZETTEER))
    parser.add_argument("--corpus-dir", default=str(DEFAULT_CORPUS))
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
