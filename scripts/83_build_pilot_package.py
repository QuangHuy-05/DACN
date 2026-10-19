"""G2-3a: build the Label Studio package for the Sprint 4 pilot (19 effective samples, no model hints).

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.83_build_pilot_package                      # writes pilot_package_20261020_v1
    python -m scripts.83_build_pilot_package --out-dir data/interim/annotation/sprint04/pilot_package_20261020_v2

Reads the pilot review package v2 (every file hash-checked against its ``manifest.json``): ``source_review_queue.json``
(20 entries), ``label_config.xml`` and the ``timing_log.csv`` template.  Writes ``pilot_import.json`` (19 tasks,
``data`` = ``{sample_id, text}`` only), ``label_config.xml`` (verbatim copy), ``timing_log.csv`` (19 empty rows in
import order), ``tb729_image_check.csv`` (image locator of the 14 TB729 samples) and ``pilot_manifest.json``.
Every output, the manifest included, is byte-identical between runs (no time stamp, no out_dir inside).

No label, no prediction, no annotation, no gold, no model.
Exit codes: 0 ok, 1 package check failed, 2 input error, 3 refuse to overwrite.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import sys
from pathlib import Path

BASE = Path("data/interim/annotation/sprint04")
DEFAULT_SOURCE = BASE / "pilot_review_20261008_v2"
DEFAULT_OUT = BASE / "pilot_package_20261020_v1"
VERSION = "s4-pilot-package-20261020-v1"
SEED = 42

# Decision log v2 (04 §3): qhkt_notice_2024 is BLOCKED for annotation, so s4_pilot_qh06 leaves the pilot.
BLOCKED_SOURCES = {"qhkt_notice_2024": "annotation BLOCKED (decision log v2, 04 §3)"}
EXPECTED_BY_SOURCE = {"hanoi_tb729": 14, "qhkt_current": 5}
EXPECTED_EXCLUDED = ("s4_pilot_qh06",)
EXPECTED_QUEUE_SIZE = 20
TB729_SOURCE = "hanoi_tb729"

QUEUE_KEYS = ("sample_id", "source_key", "text", "source_block", "start", "end", "extraction_method", "locator",
              "source_text_review")
TIMING_COLUMNS = ("sample_id", "source_review_seconds", "annotation_started_at", "annotation_finished_at",
                  "annotation_seconds", "review_seconds", "valid_sample", "difficulty_note")
IMAGE_CHECK_COLUMNS = ("import_position", "sample_id", "page", "row_position", "bbox_normalized", "image_path",
                       "image_sha256", "start", "end")
# label_config.xml controls the Sprint 3 converter (script 17) reads from the export.
REQUIRED_CONTROLS = ('name="span_label"', 'name="span_system"', 'name="address_system"', 'name="review_flag"',
                     'name="review_note"', 'value="$sample_id"', 'value="$text"')
SOURCE_FILES = ("source_review_queue.json", "label_config.xml", "timing_log.csv")


class InputError(Exception):
    pass


class PackageError(Exception):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def check_source_package(source_dir: Path) -> dict[str, str]:
    """Every file listed in the old package manifest must still match its recorded hash (old package is frozen)."""
    manifest = source_dir / "manifest.json"
    if not manifest.exists():
        raise InputError(f"missing file: {manifest}")
    recorded = json.loads(manifest.read_text(encoding="utf-8")).get("output_sha256", {})
    for name in SOURCE_FILES:
        if name not in recorded:
            raise InputError(f"{manifest}: no hash recorded for {name}")
    observed = {}
    for name, digest in sorted(recorded.items()):
        path = source_dir / name
        if not path.exists():
            raise InputError(f"missing file: {path}")
        observed[name] = sha256_file(path)
        if observed[name] != digest:
            raise InputError(f"HASH_MISMATCH {path}: manifest {digest} != file {observed[name]}")
    return observed


def load_queue(path: Path) -> list[dict]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise InputError(f"{path}: expected a JSON list")
    for entry in entries:
        missing = [k for k in QUEUE_KEYS if k not in entry]
        if missing:
            raise InputError(f"{path}: entry {entry.get('sample_id')} without {missing}")
    ids = [e["sample_id"] for e in entries]
    if len(set(ids)) != len(ids):
        raise InputError(f"{path}: duplicate sample_id")
    return entries


def load_timing_template(path: Path) -> list[str]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != TIMING_COLUMNS:
            raise InputError(f"{path}: columns {reader.fieldnames} != {list(TIMING_COLUMNS)}")
        return [row["sample_id"] for row in reader]


def select_effective(entries: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split the queue into effective pilot samples and samples excluded by source rights; check the 19/14/5 counts."""
    kept = [e for e in entries if e["source_key"] not in BLOCKED_SOURCES]
    excluded = [e for e in entries if e["source_key"] in BLOCKED_SOURCES]
    by_source: dict[str, int] = {}
    for entry in kept:
        by_source[entry["source_key"]] = by_source.get(entry["source_key"], 0) + 1
    problems = []
    if len(entries) != EXPECTED_QUEUE_SIZE:
        problems.append(f"queue has {len(entries)} entries, expected {EXPECTED_QUEUE_SIZE}")
    if by_source != EXPECTED_BY_SOURCE:
        problems.append(f"effective samples by source {by_source} != {EXPECTED_BY_SOURCE}")
    if tuple(sorted(e["sample_id"] for e in excluded)) != EXPECTED_EXCLUDED:
        problems.append(f"excluded {[e['sample_id'] for e in excluded]} != {list(EXPECTED_EXCLUDED)}")
    for entry in kept:
        # Text must be the literal source substring so Label Studio offsets stay valid against the source block.
        if entry["source_block"][entry["start"]:entry["end"]] != entry["text"]:
            problems.append(f"{entry['sample_id']}: text != source_block[start:end]")
        if not entry["text"] or entry["text"] != entry["text"].strip():
            problems.append(f"{entry['sample_id']}: empty text or surrounding whitespace")
        if entry.get("spans") is not None or entry.get("address_system") is not None:
            problems.append(f"{entry['sample_id']}: queue already carries labels")
    if problems:
        raise PackageError("; ".join(problems))
    return kept, excluded


def shuffled_ids(entries: list[dict]) -> list[str]:
    ids = sorted(e["sample_id"] for e in entries)
    random.Random(SEED).shuffle(ids)
    return ids


def check_images(entries: list[dict]) -> None:
    for entry in entries:
        if entry["source_key"] != TB729_SOURCE:
            continue
        locator = entry["locator"]
        missing = [k for k in ("page", "row_position", "bbox_normalized", "image_path", "image_sha256")
                   if k not in locator]
        if missing:
            raise InputError(f"{entry['sample_id']}: locator without {missing}")
        image = Path(locator["image_path"])
        if not image.exists():
            raise InputError(f"missing image for {entry['sample_id']}: {image}")
        if sha256_file(image) != locator["image_sha256"]:
            raise InputError(f"HASH_MISMATCH image of {entry['sample_id']}: {image}")


def csv_bytes(columns: tuple[str, ...], rows: list[dict]) -> bytes:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8-sig")


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_outputs(source_dir: Path, source_hashes: dict[str, str]) -> dict[str, bytes]:
    entries = load_queue(source_dir / "source_review_queue.json")
    template_ids = load_timing_template(source_dir / "timing_log.csv")
    if sorted(template_ids) != sorted(e["sample_id"] for e in entries):
        raise PackageError("timing_log.csv template ids differ from source_review_queue.json")
    label_config = (source_dir / "label_config.xml").read_bytes()
    missing_controls = [c for c in REQUIRED_CONTROLS if c.encode("utf-8") not in label_config]
    if missing_controls:
        raise PackageError(f"label_config.xml without {missing_controls}")

    kept, excluded = select_effective(entries)
    check_images(kept)
    by_id = {e["sample_id"]: e for e in kept}
    order = shuffled_ids(kept)

    # Import tasks carry only id and literal text: no predictions, annotations, meta or locator (no model hints).
    tasks = [{"data": {"sample_id": sid, "text": by_id[sid]["text"]}} for sid in order]
    timing_rows = [{c: (sid if c == "sample_id" else "") for c in TIMING_COLUMNS} for sid in order]
    image_rows = []
    for position, sid in enumerate(order, start=1):
        entry = by_id[sid]
        if entry["source_key"] != TB729_SOURCE:
            continue
        locator = entry["locator"]
        image_rows.append({
            "import_position": position, "sample_id": sid, "page": locator["page"],
            "row_position": locator["row_position"], "bbox_normalized": json.dumps(locator["bbox_normalized"]),
            "image_path": Path(locator["image_path"]).as_posix(), "image_sha256": locator["image_sha256"],
            "start": entry["start"], "end": entry["end"],
        })

    outputs = {
        "pilot_import.json": json_bytes(tasks),
        "label_config.xml": label_config,
        "timing_log.csv": csv_bytes(TIMING_COLUMNS, timing_rows),
        "tb729_image_check.csv": csv_bytes(IMAGE_CHECK_COLUMNS, image_rows),
    }
    by_source = {key: sum(1 for e in kept if e["source_key"] == key) for key in sorted(EXPECTED_BY_SOURCE)}
    manifest = {
        "version": VERSION,
        "status": "PILOT_PACKAGE_READY_NOT_ANNOTATED",
        "seed": SEED,
        "order": "sorted(sample_id) then random.Random(seed).shuffle",
        "source_dir": source_dir.as_posix(),
        "input_sha256": {name: source_hashes[name] for name in SOURCE_FILES},
        "source_queue_entries": len(entries),
        "tasks": len(tasks),
        "tasks_by_source": by_source,
        "excluded": [{"sample_id": e["sample_id"], "source_key": e["source_key"],
                      "reason": BLOCKED_SOURCES[e["source_key"]]} for e in excluded],
        "task_order": order,
        "task_data_keys": ["sample_id", "text"],
        "predictions": 0,
        "annotations": 0,
        "gold_samples": 0,
        "annotation_mode": "HUMAN_MANUAL_NO_PREDICTIONS",
        "guideline": "s3-span-v1.1 (docs/sprints/sprint_03/span_11_annotation_guideline.md)",
        "label_config_identical_to_source": True,
        "tb729_text_review": "HUMAN_REVIEW_REQUIRED: compare text with image before annotating",
        "howto": "docs/sprints/sprint_04/28_pilot_package_and_howto.md",
        "code_sha256": {"scripts/83_build_pilot_package.py": sha256_file(Path(__file__))},
        "output_sha256": {name: sha256_bytes(data) for name, data in sorted(outputs.items())},
    }
    outputs["pilot_manifest.json"] = json_bytes(manifest)
    return outputs


def run(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        print(f"refuse to overwrite {out_dir}; choose a new --out-dir (_v2)", file=sys.stderr)
        return 3
    source_dir = Path(args.source_dir)
    try:
        source_hashes = check_source_package(source_dir)
        outputs = build_outputs(source_dir, source_hashes)
    except InputError as error:
        print(f"INPUT_ERROR {error}", file=sys.stderr)
        return 2
    except PackageError as error:
        print(f"PACKAGE_CHECK_FAILED {error}", file=sys.stderr)
        return 1
    # Everything is built in memory first so a failed check never leaves a half-written package.
    out_dir.mkdir(parents=True)
    for name, data in outputs.items():
        (out_dir / name).write_bytes(data)
    manifest = json.loads(outputs["pilot_manifest.json"].decode("utf-8"))
    print(json.dumps({"out_dir": out_dir.as_posix(), "tasks": manifest["tasks"],
                      "tasks_by_source": manifest["tasks_by_source"]}, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source-dir", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
