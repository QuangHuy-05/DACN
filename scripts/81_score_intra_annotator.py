"""Score intra-annotator stability from two Label Studio exports (s4-protocol-v1 §6).

Round 1 is the reference, round 2 the prediction. Tasks carry a shuffled display
ID; the mapping CSV turns it back into the original sample_id and the script
stops if any display ID is unmapped. One annotator only: a task with more than
one non-cancelled annotation is rejected instead of being treated as a second
person or an adjudication. No pass/fail threshold is applied.

Usage (WSL, ~/.venv_dacn):
    python -m scripts.81_score_intra_annotator \
        --round1-export R1.json --round2-export R2.json --mapping display_id_mapping.csv \
        [--timestamps timestamps.csv] [--t1-mask t1_mask.csv] --out-dir OUT_DIR_v1
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.evaluation.intra_annotator import MIN_GAP_HOURS, parse_timestamp, score_intra_annotator

ROOT = Path(__file__).resolve().parents[1]
MAPPING_COLUMNS = ("round", "display_id", "sample_id")
TIMESTAMP_COLUMNS = ("sample_id", "round1_at", "round2_at")
PER_SAMPLE_COLUMNS = (
    "sample_id", "display_id_round1", "display_id_round2", "status", "gap_hours",
    "tp", "fp", "fn", "token_alignment_errors",
    "address_system_round1", "address_system_round2", "t1_status",
)
CODE_FILES = (
    "src/evaluation/intra_annotator.py",
    "src/evaluation/span_scorer.py",
    "src/evaluation/schema.py",
    "scripts/17_convert_span_annotation_batch.py",
    "scripts/81_score_intra_annotator.py",
)


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path, required: tuple[str, ...]) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(required) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path.name} missing columns: {sorted(missing)}")
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def read_mapping(path: Path) -> dict[int, dict[str, str]]:
    """Return {round: {display_id: sample_id}}; both sides must be unique per round."""
    mapping: dict[int, dict[str, str]] = {1: {}, 2: {}}
    for row in read_csv(path, MAPPING_COLUMNS):
        if row["round"] not in ("1", "2") or not row["display_id"] or not row["sample_id"]:
            raise ValueError(f"Invalid mapping row: {row}")
        current = mapping[int(row["round"])]
        if row["display_id"] in current:
            raise ValueError(f"Duplicate display_id in round {row['round']}: {row['display_id']}")
        if row["sample_id"] in current.values():
            raise ValueError(f"sample_id mapped twice in round {row['round']}: {row['sample_id']}")
        current[row["display_id"]] = row["sample_id"]
    return mapping


def _annotation_times(annotation: dict, round_number: int) -> str | None:
    """Conservative per-round time: round 1 = last edit, round 2 = estimated start."""
    stamps = []
    for key in ("created_at", "updated_at"):
        if annotation.get(key):
            stamps.append(parse_timestamp(annotation[key]))
    if not stamps:
        return None
    if round_number == 1:
        return max(stamps).isoformat()
    start = min(stamps)
    lead = annotation.get("lead_time")
    # Subtract time spent in the task so the gap is not overstated.
    if isinstance(lead, (int, float)) and not isinstance(lead, bool) and lead > 0:
        start -= timedelta(seconds=float(lead))
    return start.isoformat()


def read_round(path: Path, round_number: int, mapping: dict[str, str]) -> tuple[dict, dict, dict]:
    """Return (records by sample_id, export time by sample_id, display_id by sample_id)."""
    if not path.is_file():
        raise FileNotFoundError(path)
    tasks = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(tasks, list):
        raise ValueError(f"{path.name}: export must be a JSON list of tasks")
    convert_annotation = importlib.import_module("scripts.17_convert_span_annotation_batch").convert_annotation
    records: dict[str, dict] = {}
    times: dict[str, str | None] = {}
    display: dict[str, str] = {}
    for task in tasks:
        data = task.get("data") if isinstance(task, dict) else None
        display_id = data.get("sample_id") if isinstance(data, dict) else None
        if not display_id:
            raise ValueError(f"{path.name}: task without data.sample_id")
        if display_id not in mapping:
            raise SystemExit(f"STOP: round {round_number} display ID {display_id!r} has no mapping")
        # Repeat rounds must show text only: no extra fields, no predictions or prior labels.
        if set(data) != {"sample_id", "text"}:
            raise ValueError(f"{display_id}: task.data must contain only sample_id and text")
        if task.get("predictions") or task.get("total_predictions"):
            raise ValueError(f"{display_id}: repeat-round task contains predictions")
        annotations = [a for a in task.get("annotations") or [] if not a.get("was_cancelled")]
        if len(annotations) > 1:
            raise ValueError(f"{display_id}: {len(annotations)} annotations; single-annotator rounds allow one")
        sample_id = mapping[display_id]
        if sample_id in records or sample_id in display:
            raise ValueError(f"{sample_id}: appears twice in round {round_number}")
        display[sample_id] = display_id
        if not annotations:
            continue
        converted = convert_annotation(annotations[0], data["text"], display_id)
        records[sample_id] = {"text": data["text"], "spans": converted["spans"],
                              "address_system": converted["address_system"]}
        times[sample_id] = _annotation_times(annotations[0], round_number)
    return records, times, display


def read_mask(path: Path | None) -> list[str]:
    if path is None:
        return []
    return [row["sample_id"] for row in read_csv(path, ("sample_id",))]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--round1-export", type=Path, required=True)
    parser.add_argument("--round2-export", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True, help="CSV: round,display_id,sample_id")
    parser.add_argument("--timestamps", type=Path, help="CSV: sample_id,round1_at,round2_at (overrides export times)")
    parser.add_argument("--t1-mask", type=Path, help="CSV with sample_id column: T1 masked, T0 kept")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.out_dir.exists():
        raise SystemExit(f"STOP: output directory exists, refusing to overwrite: {args.out_dir} (use a new _vN)")
    mapping = read_mapping(args.mapping)
    round1, times1, display1 = read_round(args.round1_export, 1, mapping[1])
    round2, times2, display2 = read_round(args.round2_export, 2, mapping[2])

    if args.timestamps:
        rows = read_csv(args.timestamps, TIMESTAMP_COLUMNS)
        if len({r["sample_id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate sample_id in timestamps CSV")
        timestamps = {r["sample_id"]: (r["round1_at"], r["round2_at"]) for r in rows}
        timestamp_source = "timestamps_csv"
    else:
        timestamps = {sid: (times1.get(sid), times2.get(sid)) for sid in set(round1) | set(round2)}
        timestamp_source = "export: round1 = max(created_at, updated_at); round2 = min(created_at, updated_at) - lead_time"

    report, per_sample = score_intra_annotator(round1, round2, timestamps, read_mask(args.t1_mask))
    report["timestamp_source"] = timestamp_source

    args.out_dir.mkdir(parents=True)
    (args.out_dir / "intra_annotator_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with (args.out_dir / "per_sample.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=PER_SAMPLE_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in per_sample:
            writer.writerow({**row, "display_id_round1": display1.get(row["sample_id"], ""),
                             "display_id_round2": display2.get(row["sample_id"], "")})

    inputs = {"round1_export": args.round1_export, "round2_export": args.round2_export,
              "mapping": args.mapping, "timestamps": args.timestamps, "t1_mask": args.t1_mask}
    manifest = {
        "run_type": "intra_annotator",
        "metric_version": report["metric_version"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "min_gap_hours": MIN_GAP_HOURS,
        "seed": None,
        "inputs": {k: {"path": str(v), "sha256": file_hash(v)} for k, v in inputs.items() if v is not None},
        "code_sha256": {name: file_hash(ROOT / name) for name in CODE_FILES},
        "rows": {"round1_annotated": len(round1), "round2_annotated": len(round2),
                 "per_sample_rows": len(per_sample), "valid": report["sample_coverage"]["valid"]},
        "outputs": ["intra_annotator_report.json", "per_sample.csv"],
    }
    (args.out_dir / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    coverage = report["sample_coverage"]
    print(f"valid={coverage['valid']} status={coverage['status_counts']} "
          f"micro_f1={report['t0_exact_span'].get('micro', {}).get('f1')} "
          f"token_kappa={report['t0_token_kappa']['kappa']} ({report['t0_token_kappa']['reason']}) "
          f"t1_agreement={report['t1_agreement']['agreement']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
