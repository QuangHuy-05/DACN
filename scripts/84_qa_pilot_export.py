"""G2-3b: QA of the Sprint 4 pilot export (19 tasks), minutes per sample, track-size scenarios and hard cases.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.84_qa_pilot_export                      # writes pilot_qa_20261020_v1
    python -m scripts.84_qa_pilot_export --out-dir data/interim/annotation/sprint04/pilot_qa_20261020_v2

Reads (read only, every file hash-checked): the frozen pilot export and timing log (``export_freeze_manifest.json``),
the neutral pilot package (``pilot_manifest.json``: id_mapping.csv, pilot_import.json), the pilot review queue
(``manifest.json``: source_review_queue.json, for original text and groups) and the candidate pool
(``pool_manifest.json``: samples.csv, for the TRACK and REPEAT roles).

Display IDs P01-P19 are mapped back to the original sample_id; the export is converted with ``convert_annotation`` of
script 17 (not rewritten).  QA only REPORTS anomalies: no label is changed, adjudicated or suggested.

Writes pilot_queue.csv, pilot_spans.jsonl, qa_issues.csv, timing_summary.json, track_scenarios.csv, hard_cases.csv and
qa_manifest.json.  Every output is byte-identical between runs (no time stamp, no out_dir inside).
Exit codes: 0 ok; 1 identity check failed (nothing written) or at least one ERROR row in qa_issues.csv (outputs written
for diagnosis, timing/scenarios then cover fewer samples); 2 input error (missing file/column, hash mismatch);
3 refuse to overwrite.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import io
import json
import re
import statistics
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evaluation.schema import CharacterSpan  # noqa: E402
from src.evaluation.span_scorer import validate_span_integrity  # noqa: E402

BASE = Path("data/interim/annotation/sprint04")
DEFAULT_EXPORT_DIR = BASE / "pilot_export_20261020"
DEFAULT_PACKAGE_DIR = BASE / "pilot_package_20261020_neutral_v1"
DEFAULT_REVIEW_DIR = BASE / "pilot_review_20261008_v2"
DEFAULT_POOL_DIR = BASE / "candidate_pool_20261020_v1"
# v2 (review G2-3b): exit 1 on ERROR rows, sensitivity scenario rows, wall-clock gap and text-length facts.
DEFAULT_OUT = BASE / "pilot_qa_20261020_v2"
VERSION = "s4-pilot-qa-20261020-v2"

SCRIPT17 = "scripts/17_convert_span_annotation_batch.py"
SOURCE_FILES = ("scripts/84_qa_pilot_export.py", SCRIPT17, "src/evaluation/span_scorer.py",
                "src/evaluation/schema.py")
TB729_SOURCE = "hanoi_tb729"
TB729_DOCUMENT = "doc_hanoi_tb729"
TB243_DOCUMENT = "doc_hcm_tb243"

# Rules fixed before reading the pilot result (written into qa_manifest.json).
RARE_LABELS = ("Khac", "MocDinhVi", "HuongDi", "GhiChu", "ToaNha/CanHo")
WORD_TOKEN = re.compile(r"\w+", re.UNICODE)
DAILY_BUDGETS_MIN = (30, 60, 90)
SCHEDULE_DAYS = 14  # 3-16/11/2026 (A3 §2)
REPEAT_ROUNDS = 2
BUFFER = 0.20  # protocol §5
ASSUMPTIONS = ("median", "p90")

TIMING_COLUMNS = ("sample_id", "source_review_seconds", "annotation_started_at", "annotation_finished_at",
                  "annotation_seconds", "review_seconds", "valid_sample", "difficulty_note")
ISSUE_COLUMNS = ("sample_id", "display_id", "check", "severity", "region_id", "start", "end", "label", "system",
                 "span_text", "detail")
SCENARIO_COLUMNS = ("assumption", "assumption_role", "daily_budget_min", "days", "budget_total_min", "min_per_sample_tb729",
                    "min_per_sample_tb243", "min_per_sample_lead_only", "repeat_samples", "repeat_rounds",
                    "repeat_min", "hard_case_share", "buffer", "track_pool_n", "track_pool_tb729",
                    "track_pool_tb243", "full_track_total_min", "full_track_fits", "max_track_n",
                    "max_track_tb729", "max_track_tb243", "max_track_site_groups", "max_track_document_groups",
                    "max_track_total_min", "status")
HARD_CASE_COLUMNS = ("case_id", "case_type", "n_samples", "sample_ids", "description", "question_for_owner",
                     "guideline_s3_reference")

# Check -> severity.  ERROR = integrity broken (conversion would be wrong); WARN = contract point to confirm;
# INFO = recorded for the owner, not a defect by itself.
SEVERITY = {
    "CONVERT_ERROR": "ERROR", "OFFSET_OR_SUBSTRING": "ERROR", "OVERLAP": "ERROR", "SPAN_MISSING_SYSTEM": "ERROR",
    "SYSTEM_WITHOUT_SPAN": "ERROR", "NO_SPANS": "ERROR", "SCORER_INTEGRITY": "ERROR",
    "EDGE_WHITESPACE": "WARN", "EDGE_PUNCTUATION": "WARN", "ADDRESS_SYSTEM_EMPTY": "WARN",
    "ADDRESS_SYSTEM_EMPTY_NO_NOTE": "WARN", "SAME_SURFACE_DIFFERENT_LABEL": "WARN",
    "DIGIT_ONLY_LABEL_VARIES": "WARN", "QUANHUYEN_IN_MOI_ADDRESS": "WARN",
    "SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM": "WARN",
    "RARE_LABEL": "INFO", "UNCOVERED_WORD_TOKEN": "INFO", "HOUSE_NUMBER_INTERNAL_PUNCT": "INFO",
    "SOURCE_REVIEW_ON_NON_IMAGE_SOURCE": "INFO",
}

# Check -> hard-case type for the S4 guideline.  Descriptions and questions never propose a label.
HARD_CASE_RULES = {
    "ADDRESS_SYSTEM_EMPTY": (
        "ADDRESS_SYSTEM_EMPTY",
        "address_system để trống; review_flag/review_note không ghi lý do.",
        "Khi nào được để trống address_system, và có bắt buộc ghi lý do (review_note/cờ) như how-to 28 §5 không?",
        "§1 (nhãn T1 toàn chuỗi là trường riêng); how-to 28 §5"),
    "EDGE_WHITESPACE": (
        "EDGE_WHITESPACE",
        "Span bắt đầu hoặc kết thúc bằng khoảng trắng.",
        "Xác nhận quy tắc mép span cho S4; lỗi mép span được sửa bằng version mới hay giữ nguyên trong pilot?",
        "§1 (khoảng trắng ngoài span)"),
    "EDGE_PUNCTUATION": (
        "EDGE_PUNCTUATION",
        "Span kết thúc bằng dấu chấm (cuối chuỗi hoặc sau chữ viết tắt).",
        "Dấu chấm cuối chuỗi và dấu chấm của chữ viết tắt ở cuối span thuộc span hay để ngoài?",
        "§1 (dấu chấm phẩy/phẩy ngoài span; dấu thuộc viết tắt trong span) — chưa nêu dấu chấm cuối chuỗi"),
    "SAME_SURFACE_DIFFERENT_LABEL": (
        "SAME_SURFACE_DIFFERENT_LABEL",
        "Cùng một chuỗi con (so khớp không phân biệt hoa thường, bỏ khoảng trắng mép) nhận nhãn khác nhau giữa các mẫu.",
        "Khác biệt là chủ ý hay thao tác nhầm? Nếu chủ ý, căn cứ nào cần ghi vào guideline S4?",
        "§2 (bảng ví dụ theo nhãn)"),
    "DIGIT_ONLY_LABEL_VARIES": (
        "DIGIT_ONLY_LABEL_VARIES",
        "Span chỉ gồm chữ số (không có từ chỉ loại) nhận nhãn khác nhau giữa các mẫu.",
        "Số đứng đầu chuỗi không có từ chỉ loại được gán theo quy tắc nào, và số với tên đường là một hay hai span?",
        "§3 mục 9 (số nhà cạnh tên công trình)"),
    "RARE_LABEL": (
        "RARE_LABEL",
        "Có nhãn hiếm (nhóm Khac/MocDinhVi/HuongDi/GhiChu/ToaNha/CanHo); trong pilot là đơn vị dưới cấp xã.",
        "Phạm vi của nhãn này cho đơn vị dưới cấp xã trong S4 có giữ như s3-span-v1.1 không?",
        "§1 và §2 (định nghĩa Khac)"),
    "HOUSE_NUMBER_INTERNAL_PUNCT": (
        "HOUSE_NUMBER_INTERNAL_PUNCT",
        "Span SoNha chứa '/' hoặc '-' (dạng số/số hoặc khoảng số).",
        "Giữ quy tắc s3 cho số có dấu '/' và khoảng số '-' (một span, nhãn nào) trong S4?",
        "§3 mục 6 (số nhà và ngõ/hẻm)"),
    "SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM": (
        "SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM",
        "Hệ của span (cu/moi) khác hệ toàn chuỗi.",
        "Khi hệ span khác hệ toàn chuỗi, toàn chuỗi có phải Lai không, hay một trong hai cần rà lại?",
        "§1 (hệ span), §3 mục 2 (địa chỉ lai)"),
    "QUANHUYEN_IN_MOI_ADDRESS": (
        "QUANHUYEN_IN_MOI_ADDRESS",
        "Có span QuanHuyen trong chuỗi gán address_system = moi.",
        "Quy tắc khi chuỗi hệ mới chứa cấp huyện cũ?",
        "§3 mục 2"),
    "UNCOVERED_WORD_TOKEN": (
        "UNCOVERED_WORD_TOKEN",
        "Có từ (\\w+) không nằm trong span nào.",
        "Từ đó là phần nền (O) có chủ ý hay bị sót?",
        "§1 (O là phần nền)"),
}


class InputError(Exception):
    pass


class QAError(Exception):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def require_file(path: Path) -> Path:
    if not path.is_file():
        raise InputError(f"missing file: {path}")
    return path


def load_json(path: Path):
    return json.loads(require_file(path).read_text(encoding="utf-8"))


def check_hashes(directory: Path, manifest_name: str, key: str, names: tuple[str, ...]) -> dict[str, str]:
    """Each named file must match the SHA-256 recorded in the directory's manifest (inputs are frozen)."""
    recorded = load_json(directory / manifest_name).get(key, {})
    observed = {}
    for name in names:
        if name not in recorded:
            raise InputError(f"{directory / manifest_name}: no hash recorded for {name}")
        digest = sha256_file(require_file(directory / name))
        if digest != recorded[name]:
            raise InputError(f"hash mismatch {directory / name}: {digest} != {recorded[name]}")
        observed[(directory / name).as_posix()] = digest
    return observed


def read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with require_file(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = required - set(reader.fieldnames or ())
        if missing:
            raise InputError(f"{path}: missing columns {sorted(missing)}")
        return list(reader)


def csv_bytes(columns: tuple[str, ...], rows: list[dict]) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({column: row.get(column, "") for column in columns})
    return buffer.getvalue().encode("utf-8-sig")


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def parse_seconds(value: str, context: str) -> float | None:
    """Owner wrote estimated seconds with an 's' suffix ("45s"); a plain number is also accepted; empty is None."""
    text = (value or "").strip().lower()
    if not text:
        return None
    if text.endswith("s"):
        text = text[:-1].strip()
    try:
        seconds = float(text)
    except ValueError as error:
        raise InputError(f"{context}: cannot parse seconds {value!r}") from error
    if seconds < 0:
        raise InputError(f"{context}: negative seconds {value!r}")
    return seconds


def quantile(values: list[float], kind: str) -> float:
    """median, or p90 by linear interpolation between order statistics (method='inclusive')."""
    if kind == "median":
        return statistics.median(values)
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=10, method="inclusive")[8]


def describe(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "status": "NOT_EVALUABLE_NO_SUPPORT"}
    return {
        "n": len(values),
        "median_s": round(statistics.median(values), 3),
        "mean_s": round(statistics.fmean(values), 3),
        "p90_s": round(quantile(values, "p90"), 3),
        "min_s": round(min(values), 3),
        "max_s": round(max(values), 3),
        "sum_s": round(sum(values), 3),
        "median_min": round(statistics.median(values) / 60, 3),
        "mean_min": round(statistics.fmean(values) / 60, 3),
        "p90_min": round(quantile(values, "p90") / 60, 3),
    }


def is_edge_punct(char: str) -> bool:
    return unicodedata.category(char).startswith("P")


# ---------------------------------------------------------------- loading and identity


def load_inputs(export_dir: Path, package_dir: Path, review_dir: Path, pool_dir: Path) -> dict:
    freeze = load_json(export_dir / "export_freeze_manifest.json")
    export_names = tuple(sorted(name for name in freeze.get("files", {}) if name.endswith(".json")))
    if len(export_names) != 1:
        raise InputError(f"expected exactly one export JSON in freeze manifest, got {export_names}")
    hashes = {}
    hashes.update(check_hashes(export_dir, "export_freeze_manifest.json", "files",
                               export_names + ("timing_log.csv",)))
    hashes.update(check_hashes(package_dir, "pilot_manifest.json", "outputs", ("id_mapping.csv", "pilot_import.json")))
    hashes.update(check_hashes(review_dir, "manifest.json", "output_sha256", ("source_review_queue.json",)))
    hashes.update(check_hashes(pool_dir, "pool_manifest.json", "outputs_sha256", ("samples.csv",)))
    return {
        "export": load_json(export_dir / export_names[0]),
        "export_name": export_names[0],
        "timing": read_csv(export_dir / "timing_log.csv", set(TIMING_COLUMNS)),
        "mapping": read_csv(package_dir / "id_mapping.csv", {"display_id", "sample_id"}),
        "import": load_json(package_dir / "pilot_import.json"),
        "queue": load_json(review_dir / "source_review_queue.json"),
        "pool": read_csv(pool_dir / "samples.csv", {"sample_id", "document_group", "site_group", "role",
                                                     "priority_rank", "text"}),
        "hashes": hashes,
    }


def resolve_tasks(inputs: dict) -> list[dict]:
    """Map display IDs back to sample_id and check task identity and text against the package and the queue."""
    mapping = {row["display_id"]: row["sample_id"] for row in inputs["mapping"]}
    if len(mapping) != len(inputs["mapping"]) or len(set(mapping.values())) != len(mapping):
        raise QAError("id_mapping.csv is not one-to-one")
    imported = {task["data"]["sample_id"]: task["data"] for task in inputs["import"]}
    queue = {entry["sample_id"]: entry for entry in inputs["queue"]}
    export = inputs["export"]
    if not isinstance(export, list):
        raise QAError("export is not a list of tasks")
    seen = set()
    tasks = []
    for task in export:
        data = task.get("data", {})
        display_id = data.get("sample_id")
        if display_id not in mapping:
            raise QAError(f"export task {task.get('id')}: unknown display id {display_id!r}")
        if display_id in seen:
            raise QAError(f"duplicate display id {display_id}")
        seen.add(display_id)
        if data != imported.get(display_id):
            raise QAError(f"{display_id}: export task data differs from pilot_import.json")
        if task.get("predictions") or task.get("total_predictions"):
            raise QAError(f"{display_id}: export contains predictions (pilot must have none)")
        annotations = [a for a in task.get("annotations", []) if not a.get("was_cancelled")]
        if len(annotations) != 1:
            raise QAError(f"{display_id}: expected exactly one annotation, got {len(annotations)}")
        sample_id = mapping[display_id]
        entry = queue.get(sample_id)
        if entry is None:
            raise QAError(f"{display_id} -> {sample_id}: not in source_review_queue.json")
        if entry["text"] != data["text"]:
            raise QAError(f"{sample_id}: export text differs from the original queue text")
        tasks.append({"display_id": display_id, "sample_id": sample_id, "text": data["text"],
                      "annotation": annotations[0], "task_id": task.get("id"), "entry": entry})
    missing = sorted(set(mapping) - seen)
    if missing:
        raise QAError(f"display ids missing from export: {missing}")
    return sorted(tasks, key=lambda item: item["sample_id"])


# ---------------------------------------------------------------- QA checks


def issue(task: dict, check: str, detail: str = "", span: dict | None = None) -> dict:
    span = span or {}
    return {"sample_id": task["sample_id"], "display_id": task["display_id"], "check": check,
            "severity": SEVERITY[check], "region_id": span.get("region_id", ""), "start": span.get("start", ""),
            "end": span.get("end", ""), "label": span.get("label", ""), "system": span.get("system", ""),
            "span_text": span.get("text", ""), "detail": detail}


def raw_checks(task: dict) -> list[dict]:
    """Integrity checks on the raw result, so every defect is reported even when script 17 would stop at the first."""
    text = task["text"]
    issues = []
    labels, systems = {}, {}
    for result in task["annotation"].get("result", []):
        value = result.get("value") or {}
        if result.get("from_name") == "span_label":
            span = {"region_id": result.get("id", ""), "start": value.get("start"), "end": value.get("end"),
                    "label": (value.get("labels") or [""])[0], "text": value.get("text", "")}
            start, end = span["start"], span["end"]
            if type(start) is not int or type(end) is not int or not (0 <= start < end <= len(text)) \
                    or text[start:end] != span["text"]:
                issues.append(issue(task, "OFFSET_OR_SUBSTRING", "text[start:end] != exported text", span))
            labels[span["region_id"]] = span
        elif result.get("from_name") == "span_system":
            systems[result.get("id", "")] = (value.get("choices") or [""])[0]
    for region_id in sorted(set(labels) - set(systems)):
        issues.append(issue(task, "SPAN_MISSING_SYSTEM", "", labels[region_id]))
    for region_id in sorted(set(systems) - set(labels)):
        issues.append(issue(task, "SYSTEM_WITHOUT_SPAN", f"region {region_id}"))
    ordered = sorted((s for s in labels.values() if type(s["start"]) is int and type(s["end"]) is int),
                     key=lambda s: (s["start"], s["end"]))
    for previous, current in zip(ordered, ordered[1:]):
        if previous["end"] > current["start"]:
            issues.append(issue(task, "OVERLAP", f"overlaps region {previous['region_id']}", current))
    if not labels:
        issues.append(issue(task, "NO_SPANS"))
    return issues


def converted_checks(task: dict, converted: dict) -> list[dict]:
    text = task["text"]
    issues = []
    spans = converted["spans"]
    scorer_issues = validate_span_integrity(
        [CharacterSpan(s["start"], s["end"], s["label"], s["text"], s["system"]) for s in spans], text)
    for message in scorer_issues:
        issues.append(issue(task, "SCORER_INTEGRITY", message))
    whole = converted["address_system"]
    if whole is None:
        issues.append(issue(task, "ADDRESS_SYSTEM_EMPTY"))
        if not converted["review_note"] and not converted["review_flags"]:
            issues.append(issue(task, "ADDRESS_SYSTEM_EMPTY_NO_NOTE", "no review_flag and no review_note"))
    covered = [False] * len(text)
    for span in spans:
        for position in range(span["start"], span["end"]):
            covered[position] = True
        body = span["text"]
        if body[0].isspace() or body[-1].isspace():
            issues.append(issue(task, "EDGE_WHITESPACE", "leading" if body[0].isspace() else "trailing", span))
        for side, char in (("leading", body[0]), ("trailing", body[-1])):
            if is_edge_punct(char):
                issues.append(issue(task, "EDGE_PUNCTUATION", f"{side} {char!r}", span))
        if span["label"] in RARE_LABELS:
            issues.append(issue(task, "RARE_LABEL", "", span))
        if span["label"] == "SoNha" and ("/" in body or "-" in body):
            issues.append(issue(task, "HOUSE_NUMBER_INTERNAL_PUNCT", "", span))
        if span["label"] == "QuanHuyen" and whole == "moi":
            issues.append(issue(task, "QUANHUYEN_IN_MOI_ADDRESS", "", span))
        if whole in ("cu", "moi") and span["system"] in ("cu", "moi") and span["system"] != whole:
            issues.append(issue(task, "SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM", f"address_system={whole}", span))
    for match in WORD_TOKEN.finditer(text):
        if not all(covered[match.start():match.end()]):
            issues.append(issue(task, "UNCOVERED_WORD_TOKEN", "",
                                {"start": match.start(), "end": match.end(), "text": match.group()}))
    return issues


def cross_sample_checks(tasks: list[dict], converted: dict[str, dict]) -> list[dict]:
    """Same surface or digit-only spans labelled differently across samples; every member is reported, none ranked."""
    by_surface = defaultdict(list)
    digit_only = []
    for task in tasks:
        record = converted.get(task["sample_id"])
        if record is None:
            continue
        for span in record["spans"]:
            surface = span["text"].strip().casefold()
            by_surface[surface].append((task, span))
            if surface.isdigit():
                digit_only.append((task, span))
    issues = []
    for surface in sorted(by_surface):
        members = by_surface[surface]
        labels = sorted({span["label"] for _, span in members})
        if len(labels) > 1:
            for task, span in members:
                issues.append(issue(task, "SAME_SURFACE_DIFFERENT_LABEL", "labels seen: " + "|".join(labels), span))
    digit_labels = sorted({span["label"] for _, span in digit_only})
    if len(digit_labels) > 1:
        for task, span in digit_only:
            issues.append(issue(task, "DIGIT_ONLY_LABEL_VARIES", "labels seen: " + "|".join(digit_labels), span))
    return issues


def issue_sort_key(row: dict) -> tuple:
    start = row["start"] if isinstance(row["start"], int) else -1
    return (row["sample_id"], start, row["check"], row["detail"])


# ---------------------------------------------------------------- timing and scenarios


def timing_records(tasks: list[dict], timing_rows: list[dict]) -> list[dict]:
    by_display = {row["sample_id"]: row for row in timing_rows}
    if set(by_display) != {task["display_id"] for task in tasks} or len(by_display) != len(timing_rows):
        raise QAError("timing_log.csv rows do not match the export display ids one-to-one")
    records = []
    for task in tasks:
        row = by_display[task["display_id"]]
        lead = task["annotation"].get("lead_time")
        if not isinstance(lead, (int, float)) or lead <= 0:
            raise QAError(f"{task['sample_id']}: missing or non-positive lead_time")
        review = parse_seconds(row["source_review_seconds"], f"timing {task['display_id']}")
        records.append({
            "sample_id": task["sample_id"], "display_id": task["display_id"],
            "source_key": task["entry"]["source_key"], "lead_time_s": float(lead),
            "source_review_s": review, "total_s": float(lead) + (review or 0.0),
            "valid_sample": row["valid_sample"].strip(), "difficulty_note": row["difficulty_note"].strip(),
            "draft_created_at": task["annotation"].get("draft_created_at"),
            "created_at": task["annotation"].get("created_at"),
        })
    return records


def timing_summary(records: list[dict]) -> dict:
    by_source = defaultdict(list)
    for record in records:
        by_source[record["source_key"]].append(record)
    starts = sorted(r["draft_created_at"] for r in records if r["draft_created_at"])
    ends = sorted(r["created_at"] for r in records if r["created_at"])
    window = None
    if starts and ends:
        from datetime import datetime
        window = (datetime.fromisoformat(ends[-1].replace("Z", "+00:00"))
                  - datetime.fromisoformat(starts[0].replace("Z", "+00:00"))).total_seconds()
    total_sum = sum(r["total_s"] for r in records)
    lead_sum = sum(r["lead_time_s"] for r in records)
    # Gaps between one submit and the next draft (tasks ordered by draft time): time spent outside Label Studio.
    ordered = sorted((r for r in records if r["draft_created_at"] and r["created_at"]),
                     key=lambda r: r["draft_created_at"])
    gaps = []
    for previous, current in zip(ordered, ordered[1:]):
        from datetime import datetime
        gap = (datetime.fromisoformat(current["draft_created_at"].replace("Z", "+00:00"))
               - datetime.fromisoformat(previous["created_at"].replace("Z", "+00:00"))).total_seconds()
        gaps.append(max(gap, 0.0))
    return {
        "definition": "per-sample seconds = Label Studio lead_time + source_review_seconds (owner estimate, 's' suffix parsed)",
        "n_samples": len(records),
        "valid_sample_counts": dict(sorted(Counter(r["valid_sample"] for r in records).items())),
        "difficulty_note_counts": dict(sorted(Counter(r["difficulty_note"] for r in records).items())),
        "total": describe([r["total_s"] for r in records]),
        "lead_time_only": describe([r["lead_time_s"] for r in records]),
        "source_review_only": describe([r["source_review_s"] for r in records if r["source_review_s"] is not None]),
        "by_source": {
            source: {"total": describe([r["total_s"] for r in rows]),
                     "lead_time_only": describe([r["lead_time_s"] for r in rows]),
                     "source_review_only": describe([r["source_review_s"] for r in rows
                                                     if r["source_review_s"] is not None])}
            for source, rows in sorted(by_source.items())
        },
        "wall_clock_check": {
            "first_draft_created_at": starts[0] if starts else None,
            "last_annotation_created_at": ends[-1] if ends else None,
            "window_s": window,
            "sum_total_s": round(total_sum, 3),
            "sum_exceeds_window": (window is not None and total_sum > window),
            "outside_label_studio_s": round(window - lead_sum, 3) if window is not None else None,
            "largest_gap_between_tasks_s": round(max(gaps), 3) if gaps else None,
            "scale_window_over_sum_total": round(window / total_sum, 6) if window else None,
            "note": "window = first draft to last submit in Label Studio; image checking done before the first "
                    "draft is outside it. How-to 28 §4 step 3 has the image check done with the task open, so the "
                    "estimate most likely overlaps lead_time: TB729 totals are an upper bound. Main numbers keep "
                    "the contract definition; sensitivity rows are in track_scenarios.csv.",
        },
        "limits": [
            "source_review_seconds is the owner's estimate (rounded 45s/60s), not a measurement",
            "lead_time may include time a task was open without work",
            "source_review_seconds was also filled for qhkt_current samples, which need no image check",
        ],
        "per_sample": [{k: r[k] for k in ("sample_id", "display_id", "source_key", "lead_time_s", "source_review_s",
                                          "total_s", "valid_sample")} for r in records],
    }


def scenario_assumptions(records: list[dict], wall_clock_scale: float | None) -> list[tuple[str, str, float, float, float]]:
    """(name, role, TB729 s/sample, TB243 s/sample, lead s/sample) for the main rows and the v2 sensitivity rows.

    MAIN rows follow the contract (TB729 = pilot total incl. image check). SENSITIVITY rows (review G2-3b Q1) only
    change the TB729 cost: the image check is probably already inside lead_time (how-to 28 §4 step 3), so the main
    TB729 cost is an upper bound.  wallclock_scaled = TB729 total × (Label Studio window / sum of totals).
    """
    lead = [r["lead_time_s"] for r in records]
    tb729_total = [r["total_s"] for r in records if r["source_key"] == TB729_SOURCE]
    tb729_lead = [r["lead_time_s"] for r in records if r["source_key"] == TB729_SOURCE]
    if not lead or not tb729_total:
        raise QAError("no pilot timing support for scenarios")
    rows = [(kind, "MAIN", quantile(tb729_total, kind), quantile(lead, kind), quantile(lead, kind))
            for kind in ASSUMPTIONS]
    if wall_clock_scale is not None and wall_clock_scale < 1:
        rows.append(("median_wallclock_scaled", "SENSITIVITY", quantile(tb729_total, "median") * wall_clock_scale,
                     quantile(lead, "median"), quantile(lead, "median")))
    for kind in ASSUMPTIONS:
        rows.append((f"{kind}_lead_only", "SENSITIVITY", quantile(tb729_lead, kind), quantile(lead, kind),
                     quantile(lead, kind)))
    return rows


def track_scenarios(records: list[dict], pool: list[dict], hard_share: float,
                    wall_clock_scale: float | None = None) -> list[dict]:
    """ESTIMATE per protocol §5: track × min/sample + repeat 30 × 2 rounds + hard cases + 20% buffer.

    Fixed before computing: TB729 costs lead_time + image check (pilot TB729 total); TB243 is text layer and costs
    lead_time only (pooled pilot lead_time); repeat round 1 costs like a track sample, round 2 is lead_time only
    (image already checked); hard cases cost one extra lead_time pass for the pilot share of hard-case samples.
    Annotation time only: adjudication, S4 guideline writing, track QA and system runs are not included.
    """
    track = sorted((row for row in pool if row["role"] == "TRACK"), key=lambda row: int(row["priority_rank"]))
    repeat = [row for row in pool if row["role"] == "REPEAT_TRAIN_DEV"]
    rows = []
    for kind, role, tb729_s, tb243_s, lead_s in scenario_assumptions(records, wall_clock_scale):
        cost = {TB729_DOCUMENT: tb729_s / 60, TB243_DOCUMENT: tb243_s / 60}
        lead_min = lead_s / 60

        def doc_cost(row: dict) -> float:
            if row["document_group"] not in cost:
                raise QAError(f"{row['sample_id']}: unknown document_group {row['document_group']}")
            return cost[row["document_group"]]

        repeat_min = sum(doc_cost(row) for row in repeat) + (REPEAT_ROUNDS - 1) * len(repeat) * lead_min
        hard_repeat = hard_share * len(repeat) * lead_min

        def total(track_rows: list[dict], track_sum: float) -> float:
            return (1 + BUFFER) * (track_sum + repeat_min + hard_repeat + hard_share * len(track_rows) * lead_min)

        full_total = total(track, sum(doc_cost(row) for row in track))
        for daily in DAILY_BUDGETS_MIN:
            budget = daily * SCHEDULE_DAYS
            chosen, running = [], 0.0
            for row in track:
                candidate = running + doc_cost(row)
                if total(chosen + [row], candidate) > budget:
                    break
                chosen.append(row)
                running = candidate
            docs = Counter(row["document_group"] for row in chosen)
            rows.append({
                "assumption": kind, "assumption_role": role, "daily_budget_min": daily, "days": SCHEDULE_DAYS, "budget_total_min": budget,
                "min_per_sample_tb729": round(cost[TB729_DOCUMENT], 3),
                "min_per_sample_tb243": round(cost[TB243_DOCUMENT], 3), "min_per_sample_lead_only": round(lead_min, 3),
                "repeat_samples": len(repeat), "repeat_rounds": REPEAT_ROUNDS, "repeat_min": round(repeat_min, 3),
                "hard_case_share": round(hard_share, 4), "buffer": BUFFER, "track_pool_n": len(track),
                "track_pool_tb729": sum(row["document_group"] == TB729_DOCUMENT for row in track),
                "track_pool_tb243": sum(row["document_group"] == TB243_DOCUMENT for row in track),
                "full_track_total_min": round(full_total, 3), "full_track_fits": full_total <= budget,
                "max_track_n": len(chosen), "max_track_tb729": docs.get(TB729_DOCUMENT, 0),
                "max_track_tb243": docs.get(TB243_DOCUMENT, 0),
                "max_track_site_groups": len({row["site_group"] for row in chosen}),
                "max_track_document_groups": len(docs),
                "max_track_total_min": round(total(chosen, running), 3) if chosen else round(total([], 0.0), 3),
                "status": "ESTIMATE_FROM_PILOT" if total([], 0.0) <= budget else "ESTIMATE_BUDGET_BELOW_REPEAT",
            })
    return rows


def hard_cases(issues: list[dict]) -> list[dict]:
    members = defaultdict(set)
    for row in issues:
        rule = HARD_CASE_RULES.get(row["check"])
        if rule:
            members[rule[0]].add(row["sample_id"])
    rows = []
    for index, rule in enumerate(sorted({r for r in HARD_CASE_RULES.values() if r[0] in members}), start=1):
        case_type, description, question, reference = rule
        samples = sorted(members[case_type])
        rows.append({"case_id": f"HC{index:02d}", "case_type": case_type, "n_samples": len(samples),
                     "sample_ids": ";".join(samples), "description": description, "question_for_owner": question,
                     "guideline_s3_reference": reference})
    return rows


# ---------------------------------------------------------------- build


def build_outputs(export_dir: Path, package_dir: Path, review_dir: Path, pool_dir: Path) -> dict[str, bytes]:
    inputs = load_inputs(export_dir, package_dir, review_dir, pool_dir)
    tasks = resolve_tasks(inputs)
    script17 = importlib.import_module("scripts.17_convert_span_annotation_batch")

    queue_rows = [{"sample_id": t["sample_id"], "text": t["text"], "group_id": t["entry"]["site_group"]}
                  for t in tasks]
    queue_data = csv_bytes(("sample_id", "text", "group_id"), queue_rows)
    with tempfile.TemporaryDirectory() as scratch:
        queue_path = Path(scratch) / "pilot_queue.csv"
        queue_path.write_bytes(queue_data)
        queue = script17.read_queue(queue_path)  # the converter's own reader must accept the queue
    if set(queue) != {t["sample_id"] for t in tasks}:
        raise QAError("queue read back by script 17 differs from the task set")

    issues, converted = [], {}
    for task in tasks:
        issues.extend(raw_checks(task))
        try:
            converted[task["sample_id"]] = script17.convert_annotation(
                task["annotation"], queue[task["sample_id"]]["text"], task["sample_id"])
        except ValueError as error:
            issues.append(issue(task, "CONVERT_ERROR", str(error)))
            continue
        issues.extend(converted_checks(task, converted[task["sample_id"]]))
    issues.extend(cross_sample_checks(tasks, converted))

    records = timing_records(tasks, inputs["timing"])
    for record, task in zip(records, tasks):
        if record["source_review_s"] is not None and record["source_key"] != TB729_SOURCE:
            issues.append(issue(task, "SOURCE_REVIEW_ON_NON_IMAGE_SOURCE",
                                f"source_review_seconds={record['source_review_s']:g}"))
    issues.sort(key=issue_sort_key)
    cases = hard_cases(issues)
    hard_samples = {sid for case in cases for sid in case["sample_ids"].split(";")}
    hard_share = len(hard_samples) / len(tasks)

    lines = []
    for task in tasks:
        record = converted.get(task["sample_id"])
        lines.append(json.dumps({
            "sample_id": task["sample_id"], "display_id": task["display_id"],
            "source_key": task["entry"]["source_key"], "document_group": task["entry"]["document_group"],
            "site_group": task["entry"]["site_group"], "text": task["text"],
            "status": "PILOT_UNADJUDICATED" if record else "CONVERT_ERROR",
            "annotation_mode": "HUMAN_MANUAL", "task_id": task["task_id"], "annotation_id": task["annotation"].get("id"),
            **({"spans": record["spans"], "address_system": record["address_system"],
                "review_flags": record["review_flags"], "review_note": record["review_note"],
                "lead_time": record["lead_time"]} if record else {}),
        }, ensure_ascii=False, sort_keys=True))
    spans_data = ("\n".join(lines) + "\n").encode("utf-8")

    summary = timing_summary(records)
    # Text length (characters) only to show the direction of the TB243 assumption (review G2-3b N2).
    lengths = defaultdict(list)
    for task in tasks:
        lengths[f"pilot_{task['entry']['source_key']}"].append(len(task["text"]))
        lengths["pilot_all"].append(len(task["text"]))
    for row in inputs["pool"]:
        if row["role"] == "TRACK":
            lengths[f"track_{row['document_group']}"].append(len(row["text"]))
    summary["text_length_chars"] = {key: {"n": len(values), "median": statistics.median(values)}
                                    for key, values in sorted(lengths.items())}
    scenarios = track_scenarios(records, inputs["pool"], hard_share,
                                summary["wall_clock_check"]["scale_window_over_sum_total"])
    outputs = {
        "pilot_queue.csv": queue_data,
        "pilot_spans.jsonl": spans_data,
        "qa_issues.csv": csv_bytes(ISSUE_COLUMNS, issues),
        "timing_summary.json": json_bytes(summary),
        "track_scenarios.csv": csv_bytes(SCENARIO_COLUMNS, scenarios),
        "hard_cases.csv": csv_bytes(HARD_CASE_COLUMNS, cases),
    }
    all_spans = [s for r in converted.values() for s in r["spans"]]
    manifest = {
        "version": VERSION,
        "inputs_sha256": dict(sorted(inputs["hashes"].items())),
        "source_sha256": {name: sha256_file(ROOT / name) for name in SOURCE_FILES},
        "export_file": inputs["export_name"],
        "rules": {
            "rare_labels": list(RARE_LABELS),
            "severity": SEVERITY,
            "edge_punctuation": "first/last character with Unicode category P*",
            "same_surface": "span text stripped and casefolded; >1 label across samples reports every member",
            "p90": "statistics.quantiles(n=10, method='inclusive')[8]",
            "scenario_costs": track_scenarios.__doc__.strip().splitlines()[2:],
            "scenario_sensitivity": scenario_assumptions.__doc__.strip().splitlines()[2:],
            "daily_budgets_min": list(DAILY_BUDGETS_MIN), "days": SCHEDULE_DAYS, "buffer": BUFFER,
            "track_order": "priority_rank ascending (candidate pool G2-4a)",
            "no_label_change": "QA reports only; no label edited, adjudicated or suggested",
        },
        "counts": {
            "tasks": len(tasks), "converted": len(converted),
            "spans_by_label": dict(sorted(Counter(s["label"] for s in all_spans).items())),
            "address_system": dict(sorted(Counter(str(r["address_system"]) for r in converted.values()).items())),
            "issues_by_check": dict(sorted(Counter(row["check"] for row in issues).items())),
            "issues_by_severity": dict(sorted(Counter(row["severity"] for row in issues).items())),
            "hard_case_types": len(cases), "hard_case_samples": len(hard_samples),
        },
        "rows_out": {"pilot_queue.csv": len(queue_rows), "pilot_spans.jsonl": len(lines),
                     "qa_issues.csv": len(issues), "track_scenarios.csv": len(scenarios),
                     "hard_cases.csv": len(cases)},
        "outputs_sha256": {name: sha256_bytes(data) for name, data in sorted(outputs.items())},
    }
    outputs["qa_manifest.json"] = json_bytes(manifest)
    return outputs


def run(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        print(f"refuse to overwrite {out_dir}; choose a new --out-dir (_v2)", file=sys.stderr)
        return 3
    try:
        outputs = build_outputs(Path(args.export_dir), Path(args.package_dir), Path(args.review_dir),
                                Path(args.pool_dir))
    except InputError as error:
        print(f"INPUT_ERROR {error}", file=sys.stderr)
        return 2
    except QAError as error:
        print(f"QA_CHECK_FAILED {error}", file=sys.stderr)
        return 1
    # Built in memory first so a failed check never leaves a half-written directory.
    out_dir.mkdir(parents=True)
    for name, data in outputs.items():
        (out_dir / name).write_bytes(data)
    manifest = json.loads(outputs["qa_manifest.json"].decode("utf-8"))
    print(json.dumps({"out_dir": out_dir.as_posix(), **manifest["counts"]}, ensure_ascii=False))
    # Outputs are still written so qa_issues.csv shows the defects, but an ERROR row must fail the run:
    # timing and scenarios were then computed on fewer converted samples.
    errors = manifest["counts"]["issues_by_severity"].get("ERROR", 0)
    if errors:
        print(f"QA_ERRORS {errors} integrity/conversion issue(s); see qa_issues.csv", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--export-dir", default=str(DEFAULT_EXPORT_DIR))
    parser.add_argument("--package-dir", default=str(DEFAULT_PACKAGE_DIR))
    parser.add_argument("--review-dir", default=str(DEFAULT_REVIEW_DIR))
    parser.add_argument("--pool-dir", default=str(DEFAULT_POOL_DIR))
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
