"""A3: QA of the Label Studio export of the Sprint 4 track (516 tasks, guideline s4-span-v3).

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.89_qa_track_export --export data/interim/annotation/sprint04/track_export_20261020/<file>.json \
        --out-dir data/interim/annotation/sprint04/track_qa_<export date>_v1 \
        [--session-log data/interim/annotation/sprint04/track_export_20261020/session_log.csv]

Reads (read only; every frozen input is hash-checked): the track package (``track_manifest.json``: track_import.json,
id_mapping.csv, label_config.xml, tb729_image_check.csv) and the candidate pool (``pool_manifest.json``: samples.csv,
for priority_rank / document_group).  Display IDs t001..t516 are mapped back to sample_id.

Script 17 refuses the ``khac_type`` control, so the ``khac_type`` results are split off here and parsed strictly
BEFORE ``convert_annotation`` of script 17 is called (script 17 and script 84 are imported, not edited or copied).
QA only REPORTS anomalies by the rules written in the guideline; no label is changed, adjudicated or suggested, and
nothing is compared with a model, a gazetteer or a reference label.

Writes qa_issues.csv, qa_summary.json, track_spans.jsonl, timing_summary.json and qa_manifest.json.  Every output is
byte-identical between runs on the same inputs (no time stamp, no out_dir inside).
Exit codes: 0 ok; 1 identity check failed (nothing written) or at least one ERROR row in qa_issues.csv (outputs
written for diagnosis); 2 input error (missing file/column, hash mismatch, bad session log); 3 refuse to overwrite.
"""

from __future__ import annotations

import argparse
import csv
import importlib
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Script 84 provides the inherited checks and helpers; script 17 the converter.  Imported, never copied.
S84 = importlib.import_module("scripts.84_qa_pilot_export")
S17 = importlib.import_module("scripts.17_convert_span_annotation_batch")

BASE = Path("data/interim/annotation/sprint04")
DEFAULT_PACKAGE_DIR = BASE / "track_package_20261020_v1"
DEFAULT_POOL_DIR = BASE / "candidate_pool_20261020_v1"
VERSION = "s4-track-qa-20261103-v1"
GUIDELINE = "s4-span-v3"
STATUS = "TRACK_CANDIDATE_NOT_GOLD"

PACKAGE_FILES = ("track_import.json", "id_mapping.csv", "label_config.xml", "tb729_image_check.csv")
POOL_FILES = ("samples.csv",)
SOURCE_FILES = ("scripts/89_qa_track_export.py", "scripts/84_qa_pilot_export.py",
                "scripts/17_convert_span_annotation_batch.py")
TEST_FILE = "tests/test_track_qa.py"

KHAC_TYPES = ("duoi_cap_xa", "khu_chuc_nang", "khac")
DISPLAY_ID = re.compile(r"^t(\d{3})$")
LEAD_OUTLIER_S = 600.0
DEADLINE = date(2026, 11, 16)
FORECAST_MIN_PER_DAY = 180  # 3 hours/day (owner guide 37 §3)
STREET_PREFIX = re.compile(r"^(phố|đường|đại\s+lộ)\b")

ISSUE_COLUMNS = ("sample_id", "display_id", "priority_rank", "check", "severity", "region_id", "start", "end",
                 "label", "system", "khac_type", "span_text", "detail")
SESSION_COLUMNS = ("date", "start", "end", "break_minutes", "first_id", "last_id")

# New checks of this script; the inherited ones keep the severity table of script 84.
SEVERITY_A3 = {
    "ANNOTATION_MULTIPLE": "ERROR",
    "KHAC_MISSING_TYPE": "ERROR", "KHAC_TYPE_ON_NON_KHAC": "ERROR", "KHAC_TYPE_WITHOUT_SPAN": "ERROR",
    "KHAC_TYPE_OFFSET_MISMATCH": "ERROR", "KHAC_TYPE_INVALID": "ERROR", "KHAC_TYPE_FORMAT": "ERROR",
    "ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON": "ERROR",
    "ORDER_GAP_IN_PREFIX": "WARN", "ORDER_ASSIGNED_OUTSIDE_PREFIX": "WARN", "TASK_SKIPPED": "WARN",
    "DRAFT_NOT_SUBMITTED": "WARN",
    "STREET_PREFIX_AS_PHUONGXA": "WARN", "DAC_KHU_LABEL": "WARN",
    "CHEP_SAI": "INFO",
}
SEVERITY = {**S84.SEVERITY, **SEVERITY_A3}

InputError = S84.InputError
QAError = S84.QAError


def issue(task: dict, check: str, detail: str = "", span: dict | None = None) -> dict:
    span = span or {}
    return {"sample_id": task["sample_id"], "display_id": task["display_id"], "check": check,
            "severity": SEVERITY[check], "region_id": span.get("region_id", ""), "start": span.get("start", ""),
            "end": span.get("end", ""), "label": span.get("label", ""), "system": span.get("system", ""),
            "span_text": span.get("text", ""), "detail": detail}


def display_index(display_id: str) -> int:
    match = DISPLAY_ID.match(display_id)
    if not match:
        raise InputError(f"bad display id {display_id!r} (expected tNNN)")
    return int(match.group(1))


def norm(text: str) -> str:
    """NFC, casefolded, single-spaced: the string form used by the text-based guideline checks (R7, R9)."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().casefold()


# ---------------------------------------------------------------- khac_type (script 17 does not know this control)


def raw_span_index(results: list) -> dict[str, dict]:
    """region id -> {start, end, label} from the span_label results that are well formed (first one wins)."""
    spans: dict[str, dict] = {}
    for result in results:
        if not isinstance(result, dict) or result.get("from_name") != "span_label":
            continue
        region_id, value = result.get("id"), result.get("value")
        if not isinstance(region_id, str) or not region_id or region_id in spans or not isinstance(value, dict):
            continue
        labels = value.get("labels")
        spans[region_id] = {"start": value.get("start"), "end": value.get("end"),
                            "label": labels[0] if isinstance(labels, list) and labels else ""}
    return spans


def split_khac_type(results: list) -> tuple[list, list]:
    """(results without khac_type, khac_type results).  Only the control name is used to separate them."""
    kept, khac = [], []
    for result in results:
        (khac if isinstance(result, dict) and result.get("from_name") == "khac_type" else kept).append(result)
    return kept, khac


def parse_khac_types(task: dict, khac_results: list) -> tuple[dict[str, dict], list[dict]]:
    """Strict parser for the expected perRegion shape (same as span_system): id + value{start,end,text,choices}.

    Any other shape is a KHAC_TYPE_FORMAT error with a description; nothing is skipped silently.  The expected shape
    is inferred from label_config.xml; no real export with khac_type existed when this was written.
    """
    text = task["text"]
    parsed: dict[str, dict] = {}
    issues = []
    for index, result in enumerate(khac_results):
        where = f"khac_type result #{index}"
        region_id = result.get("id")
        value = result.get("value")
        problem = None
        if not isinstance(region_id, str) or not region_id:
            problem = "missing or non-string region id"
        elif region_id in parsed:
            problem = f"duplicate khac_type for region {region_id}"
        elif result.get("type", "choices") != "choices":
            problem = f"unexpected result type {result.get('type')!r} (expected 'choices')"
        elif not isinstance(value, dict):
            problem = "value is not an object"
        elif type(value.get("start")) is not int or type(value.get("end")) is not int \
                or not (0 <= value["start"] < value["end"] <= len(text)):
            problem = "start/end are not valid integer offsets (perRegion shape expected)"
        elif value.get("text") != text[value["start"]:value["end"]]:
            problem = "value.text differs from text[start:end]"
        elif not isinstance(value.get("choices"), list):
            problem = "value.choices is not a list"
        if problem:
            issues.append(issue(task, "KHAC_TYPE_FORMAT", f"{where}: {problem}",
                                {"region_id": region_id if isinstance(region_id, str) else ""}))
            continue
        parsed[region_id] = {"start": value["start"], "end": value["end"], "text": value["text"],
                             "choices": list(value["choices"])}
    return parsed, issues


def khac_checks(task: dict, spans: dict[str, dict], parsed: dict[str, dict]) -> list[dict]:
    """R8 and review B5 Q1/N1.  ``spans`` is the raw span_label index; ``parsed`` the strictly parsed khac_type."""
    issues = []
    for region_id, entry in sorted(parsed.items()):
        span = spans.get(region_id)
        view = {"region_id": region_id, "start": entry["start"], "end": entry["end"], "text": entry["text"]}
        choices = entry["choices"]
        if len(choices) != 1 or choices[0] not in KHAC_TYPES:
            issues.append(issue(task, "KHAC_TYPE_INVALID", f"choices={choices!r}; expected exactly one of "
                                + "|".join(KHAC_TYPES), view))
        if span is None:
            issues.append(issue(task, "KHAC_TYPE_WITHOUT_SPAN", f"region {region_id} has no span_label", view))
            continue
        view["label"] = span["label"]
        if (span["start"], span["end"]) != (entry["start"], entry["end"]):
            issues.append(issue(task, "KHAC_TYPE_OFFSET_MISMATCH",
                                f"span [{span['start']},{span['end']}) vs khac_type [{entry['start']},{entry['end']})",
                                view))
        if span["label"] != "Khac":
            issues.append(issue(task, "KHAC_TYPE_ON_NON_KHAC", f"span label is {span['label']!r}", view))
    for region_id, span in sorted(spans.items()):
        if span["label"] == "Khac" and region_id not in parsed:
            issues.append(issue(task, "KHAC_MISSING_TYPE", "",
                                {"region_id": region_id, "start": span["start"], "end": span["end"],
                                 "label": "Khac"}))
    return issues


def khac_value(entry: dict | None) -> str | None:
    """The single valid khac_type value, else None (missing or invalid are reported by the checks)."""
    if entry and len(entry["choices"]) == 1 and entry["choices"][0] in KHAC_TYPES:
        return entry["choices"][0]
    return None


# ---------------------------------------------------------------- guideline v3 checks on converted tasks


def v3_checks(task: dict, converted: dict) -> list[dict]:
    issues = []
    flags, note = converted["review_flags"], converted["review_note"]
    # R1 of v3: an empty address_system needs BOTH the temporal_ambiguity flag AND a non-empty reason.
    if converted["address_system"] is None and not ("temporal_ambiguity" in flags and note.strip()):
        issues.append(issue(task, "ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON",
                            f"temporal_ambiguity={'temporal_ambiguity' in flags}; review_note_empty={not note.strip()}"))
    if note.lstrip().startswith("CHEP_SAI:"):
        issues.append(issue(task, "CHEP_SAI", "transcription flagged by the annotator"))
    for span in converted["spans"]:
        body = norm(span["text"])
        # R7: a name with a street-type prefix is TenDuong, not PhuongXa (string rule, may over-report).
        if span["label"] == "PhuongXa" and STREET_PREFIX.match(body):
            issues.append(issue(task, "STREET_PREFIX_AS_PHUONGXA", "", span))
        # R9: dac khu = PhuongXa (moi); the former island district = QuanHuyen (cu).
        if "đặc khu" in body and not (span["label"] == "PhuongXa" and span["system"] == "moi"):
            issues.append(issue(task, "DAC_KHU_LABEL", "contains 'đặc khu'; guideline R9 expects PhuongXa + moi", span))
        if "huyện côn đảo" in body and not (span["label"] == "QuanHuyen" and span["system"] == "cu"):
            issues.append(issue(task, "DAC_KHU_LABEL", "contains 'huyện Côn Đảo'; guideline R9 expects QuanHuyen + cu",
                                span))
    return issues


# ---------------------------------------------------------------- loading and identity


def load_session_log(path: Path | None) -> list[dict]:
    if path is None:
        return []
    rows = S84.read_csv(path, set(SESSION_COLUMNS))
    sessions = []
    for number, row in enumerate(rows, start=2):
        context = f"{path} line {number}"
        try:
            day = date.fromisoformat(row["date"].strip())
            start = datetime.strptime(row["start"].strip(), "%H:%M")
            end = datetime.strptime(row["end"].strip(), "%H:%M")
            pause = float(row["break_minutes"].strip() or 0)
        except ValueError as error:
            raise InputError(f"{context}: {error}") from error
        first, last = display_index(row["first_id"].strip()), display_index(row["last_id"].strip())
        minutes = (end - start).total_seconds() / 60 - pause
        if minutes <= 0 or pause < 0 or last < first:
            raise InputError(f"{context}: end must follow start (after the break) and last_id must not precede first_id")
        sessions.append({"date": day.isoformat(), "minutes": minutes, "samples": last - first + 1,
                         "first_id": row["first_id"].strip(), "last_id": row["last_id"].strip()})
    return sessions


def load_inputs(export_path: Path, package_dir: Path, pool_dir: Path) -> dict:
    hashes = {}
    hashes.update(S84.check_hashes(package_dir, "track_manifest.json", "outputs", PACKAGE_FILES))
    hashes.update(S84.check_hashes(pool_dir, "pool_manifest.json", "outputs_sha256", POOL_FILES))
    export = S84.load_json(export_path)
    mapping = S84.read_csv(package_dir / "id_mapping.csv", {"display_id", "sample_id", "document_group", "site_group",
                                                            "priority_rank"})
    pool = S84.read_csv(pool_dir / "samples.csv", {"sample_id", "document_group", "role", "priority_rank", "text"})
    imported = S84.load_json(package_dir / "track_import.json")
    pool_by_id = {row["sample_id"]: row for row in pool}
    for row in mapping:
        display_index(row["display_id"])
        entry = pool_by_id.get(row["sample_id"])
        if entry is None or entry["role"] != "TRACK" or entry["priority_rank"] != row["priority_rank"] \
                or entry["document_group"] != row["document_group"]:
            raise InputError(f"id_mapping.csv row {row['display_id']} disagrees with the candidate pool")
    return {"export": export, "mapping": mapping, "imported": imported, "pool": pool_by_id, "hashes": hashes,
            "export_sha256": S84.sha256_file(export_path)}


def resolve_tasks(inputs: dict) -> tuple[list[dict], dict[str, dict]]:
    """Identity gate (any failure -> exit 1, nothing written).  Returns the export tasks and the full mapping."""
    mapping = {row["display_id"]: row for row in inputs["mapping"]}
    if len(mapping) != len(inputs["mapping"]) or len({r["sample_id"] for r in mapping.values()}) != len(mapping):
        raise QAError("id_mapping.csv is not one-to-one")
    imported = {}
    for task in inputs["imported"]:
        data = task.get("data") if isinstance(task, dict) else None
        if not isinstance(data, dict) or set(data) != {"sample_id", "text"}:
            raise InputError("track_import.json: every task must have data with only sample_id and text")
        imported[data["sample_id"]] = data
    if set(imported) != set(mapping):
        raise InputError("track_import.json and id_mapping.csv disagree on display ids")
    export = inputs["export"]
    if not isinstance(export, list):
        raise QAError("export is not a list of tasks")
    seen, tasks = set(), []
    for task in export:
        if not isinstance(task, dict):
            raise QAError("export item is not an object")
        data = task.get("data", {})
        display_id = data.get("sample_id") if isinstance(data, dict) else None
        if display_id not in mapping:
            raise QAError(f"export task {task.get('id')}: unknown display id {display_id!r}")
        if display_id in seen:
            raise QAError(f"duplicate display id {display_id}")
        seen.add(display_id)
        if data != imported[display_id]:
            raise QAError(f"{display_id}: export task data differs from track_import.json")
        if task.get("predictions") or task.get("total_predictions"):
            raise QAError(f"{display_id}: export contains predictions (track must have none)")
        annotations = task.get("annotations", [])
        if not isinstance(annotations, list) or any(not isinstance(a, dict) for a in annotations):
            raise QAError(f"{display_id}: annotations is not a list of objects")
        live = [a for a in annotations if not a.get("was_cancelled")]
        row = mapping[display_id]
        tasks.append({"display_id": display_id, "sample_id": row["sample_id"], "text": data["text"],
                      "priority_rank": int(row["priority_rank"]), "task_id": task.get("id"),
                      "live": live, "cancelled": len(annotations) - len(live),
                      "has_draft": bool(task.get("drafts"))})  # presence only; draft content is never read
    tasks.sort(key=lambda item: display_index(item["display_id"]))
    return tasks, mapping


# ---------------------------------------------------------------- per-task QA


def qa_task(task: dict) -> tuple[list[dict], dict | None, dict]:
    """(issues, converted or None, {region id -> parsed khac_type entry}) for one assigned task."""
    annotation = task["live"][0]
    task["annotation"] = annotation
    issues = []
    results = annotation.get("result")
    if not isinstance(results, list) or any(not isinstance(item, dict) for item in results):
        return [issue(task, "CONVERT_ERROR", "annotation.result is not a list of objects")], None, {}
    kept, khac_results = split_khac_type(results)
    spans = raw_span_index(results)
    parsed, format_issues = parse_khac_types(task, khac_results)
    issues.extend(format_issues)
    issues.extend(khac_checks(task, spans, parsed))
    try:
        issues.extend(S84.raw_checks(task))
    except (AttributeError, TypeError) as error:
        issues.append(issue(task, "CONVERT_ERROR", f"malformed result structure: {error}"))
        return issues, None, parsed
    stripped = {**annotation, "result": kept}  # script 17 must not see khac_type
    try:
        converted = S17.convert_annotation(stripped, task["text"], task["sample_id"])
    except (ValueError, TypeError, AttributeError) as error:
        issues.append(issue(task, "CONVERT_ERROR", str(error)))
        return issues, None, parsed
    issues.extend(S84.converted_checks(task, converted))
    issues.extend(v3_checks(task, converted))
    return issues, converted, parsed


def order_report(tasks: list[dict], mapping: dict[str, dict]) -> dict:
    """Prefix t001..tK of assigned tasks; assigned outside it and gaps inside the assigned range (WARN rows)."""
    assigned = {display_index(t["display_id"]) for t in tasks if t["live"]}
    prefix = 0
    while prefix + 1 in assigned:
        prefix += 1
    top = max(assigned, default=0)
    by_index = {display_index(d): d for d in mapping}
    return {"assigned": sorted(assigned), "prefix_k": prefix,
            "gaps": [i for i in range(prefix + 1, top) if i not in assigned],
            "outside": [i for i in sorted(assigned) if i > prefix], "by_index": by_index}


def timing_summary(tasks: list[dict], sessions: list[dict], assigned_count: int) -> dict:
    leads = [float(t["annotation"]["lead_time"]) for t in tasks
             if t.get("annotation") and isinstance(t["annotation"].get("lead_time"), (int, float))
             and not isinstance(t["annotation"].get("lead_time"), bool) and t["annotation"]["lead_time"] > 0]
    kept = [value for value in leads if value <= LEAD_OUTLIER_S]
    result = {"definition": "Label Studio lead_time in seconds per assigned task; values above "
                            f"{LEAD_OUTLIER_S:g} s are dropped as outliers (counted)",
              "tasks_with_lead_time": len(leads), "outliers_dropped": len(leads) - len(kept)}
    if kept:
        quartiles = statistics.quantiles(kept, n=4, method="inclusive") if len(kept) > 1 else [kept[0]] * 3
        result.update({"n": len(kept), "median_s": round(statistics.median(kept), 3),
                       "q1_s": round(quartiles[0], 3), "q3_s": round(quartiles[2], 3)})
    else:
        result.update({"n": 0, "status": "NOT_EVALUABLE_NO_SUPPORT"})
    if not sessions:
        result["sessions"] = {"status": "NOT_PROVIDED", "note": "no --session-log; no per-session rate or forecast"}
        return result
    per_session = [{"date": s["date"], "first_id": s["first_id"], "last_id": s["last_id"], "samples": s["samples"],
                    "minutes": round(s["minutes"], 3), "min_per_sample": round(s["minutes"] / s["samples"], 3)}
                   for s in sessions]
    total_minutes, total_samples = sum(s["minutes"] for s in sessions), sum(s["samples"] for s in sessions)
    rate = total_minutes / total_samples
    last_day = max(date.fromisoformat(s["date"]) for s in sessions)
    days_left = max((DEADLINE - last_day).days, 0)
    extra = int(days_left * FORECAST_MIN_PER_DAY / rate)
    result["sessions"] = {
        "per_session": per_session, "pooled_min_per_sample": round(rate, 3),
        "forecast": {"kind": "FORECAST_NOT_MEASUREMENT",
                     "assumption": f"{FORECAST_MIN_PER_DAY} min/day on each day after the last logged session through "
                                   f"{DEADLINE.isoformat()}, at the pooled rate of the log",
                     "last_session_date": last_day.isoformat(), "days_left": days_left,
                     "assigned_now": assigned_count,
                     "expected_done_by_deadline": min(assigned_count + extra, 516)}}
    return result


# ---------------------------------------------------------------- build


def build_outputs(export_path: Path, package_dir: Path, pool_dir: Path, session_path: Path | None) -> dict[str, bytes]:
    inputs = load_inputs(export_path, package_dir, pool_dir)
    sessions = load_session_log(session_path)
    tasks, mapping = resolve_tasks(inputs)
    session_hash = S84.sha256_file(session_path) if session_path else None

    issues, converted, khac_by_task = [], {}, {}
    assigned_tasks = []
    for task in tasks:
        if not task["live"]:
            if task["cancelled"]:
                issues.append(issue(task, "TASK_SKIPPED", f"{task['cancelled']} cancelled annotation(s), none live"))
            if task["has_draft"]:
                issues.append(issue(task, "DRAFT_NOT_SUBMITTED", "draft present in export, no submitted annotation"))
            continue
        assigned_tasks.append(task)
        if len(task["live"]) > 1:
            issues.append(issue(task, "ANNOTATION_MULTIPLE", f"{len(task['live'])} live annotations"))
            continue
        found, record, parsed = qa_task(task)
        issues.extend(found)
        khac_by_task[task["sample_id"]] = parsed
        if record is not None:
            converted[task["sample_id"]] = record
    issues.extend(S84.cross_sample_checks(assigned_tasks, converted))

    order = order_report(tasks, mapping)
    for index in order["gaps"]:
        display = order["by_index"][index]
        issues.append(issue({"display_id": display, "sample_id": mapping[display]["sample_id"]},
                            "ORDER_GAP_IN_PREFIX", "unassigned although later tasks are assigned"))
    for index in order["outside"]:
        display = order["by_index"][index]
        issues.append(issue({"display_id": display, "sample_id": mapping[display]["sample_id"]},
                            "ORDER_ASSIGNED_OUTSIDE_PREFIX", f"assigned beyond the continuous prefix t001..t{order['prefix_k']:03d}"))

    rank = {row["sample_id"]: int(row["priority_rank"]) for row in inputs["mapping"]}
    for row in issues:
        row["priority_rank"] = rank[row["sample_id"]]
        entry = khac_by_task.get(row["sample_id"], {}).get(row["region_id"])
        row["khac_type"] = khac_value(entry) or ""
    issues.sort(key=lambda r: (r["priority_rank"], r["start"] if isinstance(r["start"], int) else -1, r["check"],
                               r["detail"], str(r["region_id"])))

    lines, khac_distribution, with_error = [], Counter(), 0
    error_checks: dict[str, set[str]] = {}
    for row in issues:
        if row["severity"] == "ERROR":
            error_checks.setdefault(row["sample_id"], set()).add(row["check"])
    for task in assigned_tasks:
        record = converted.get(task["sample_id"])
        parsed = khac_by_task.get(task["sample_id"], {})
        if record is None:
            continue
        spans = []
        for item in record["spans"]:
            value = khac_value(parsed.get(item["region_id"])) if item["label"] == "Khac" else None
            if item["label"] == "Khac":
                khac_distribution[value or ("MISSING" if item["region_id"] not in parsed else "INVALID")] += 1
            spans.append({"start": item["start"], "end": item["end"], "label": item["label"],
                          "system": item["system"], "khac_type": value, "text": item["text"]})
        failed = sorted(error_checks.get(task["sample_id"], ()))
        with_error += bool(failed)
        lines.append(json.dumps({
            "sample_id": task["sample_id"], "display_id": task["display_id"], "priority_rank": task["priority_rank"],
            "text": task["text"], "spans": spans, "address_system": record["address_system"],
            "review_flags": record["review_flags"], "review_note": record["review_note"], "status": STATUS,
            "qa_status": "HAS_ERROR" if failed else "CLEAN", "qa_error_checks": failed,
        }, ensure_ascii=False, sort_keys=True))
    spans_data = (("\n".join(lines) + "\n") if lines else "").encode("utf-8")

    all_spans = [s for r in converted.values() for s in r["spans"]]
    counts_check = dict(sorted(Counter(row["check"] for row in issues).items()))
    summary = {
        "version": VERSION, "guideline": GUIDELINE, "status": STATUS,
        "tasks_in_export": len(tasks), "tasks_assigned": len(assigned_tasks), "prefix_k": order["prefix_k"],
        "assigned_outside_prefix": len(order["outside"]), "gaps_in_prefix": len(order["gaps"]),
        "tasks_skipped": sum(1 for t in tasks if not t["live"] and t["cancelled"]),
        "tasks_converted": len(converted), "tasks_in_track_spans": len(lines),
        "tasks_in_track_spans_with_error": with_error,
        "issues_by_check": counts_check,
        "issues_by_severity": dict(sorted(Counter(row["severity"] for row in issues).items())),
        "spans_by_label": dict(sorted(Counter(s["label"] for s in all_spans).items())),
        "khac_type_distribution": dict(sorted(khac_distribution.items())),
        "address_system_distribution": dict(sorted(Counter(str(r["address_system"]) for r in converted.values()).items())),
        "tasks_with_review_flags": sum(1 for r in converted.values() if r["review_flags"]),
        "chep_sai_tasks": counts_check.get("CHEP_SAI", 0),
    }
    timing = timing_summary(assigned_tasks, sessions, len(assigned_tasks))
    outputs = {
        "qa_issues.csv": S84.csv_bytes(ISSUE_COLUMNS, issues),
        "qa_summary.json": S84.json_bytes(summary),
        "track_spans.jsonl": spans_data,
        "timing_summary.json": S84.json_bytes(timing),
    }
    test_path = ROOT / TEST_FILE
    manifest = {
        "version": VERSION,
        "inputs_sha256": {**dict(sorted(inputs["hashes"].items())), "export": inputs["export_sha256"],
                          **({"session_log": session_hash} if session_hash else {})},
        "source_sha256": {name: S84.sha256_file(ROOT / name) for name in SOURCE_FILES},
        "tests": {"file": TEST_FILE, "sha256": S84.sha256_file(test_path) if test_path.is_file() else None,
                  "test_functions": len(re.findall(r"^\s+def test_", test_path.read_text(encoding="utf-8"), re.M))
                  if test_path.is_file() else None},
        "rules": {"severity": SEVERITY, "khac_types": list(KHAC_TYPES),
                  "lead_outlier_s": LEAD_OUTLIER_S, "deadline": DEADLINE.isoformat(),
                  "forecast_min_per_day": FORECAST_MIN_PER_DAY,
                  "no_label_change": "QA reports only; no label edited, adjudicated or suggested"},
        "counts": {"tasks_in_export": len(tasks), "tasks_assigned": len(assigned_tasks),
                   "issues_by_severity": summary["issues_by_severity"]},
        "rows_out": {"qa_issues.csv": len(issues), "track_spans.jsonl": len(lines)},
        "outputs_sha256": {name: S84.sha256_bytes(data) for name, data in sorted(outputs.items())},
    }
    outputs["qa_manifest.json"] = S84.json_bytes(manifest)
    return outputs


def run(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        print(f"refuse to overwrite {out_dir}; choose a new --out-dir (_v2)", file=sys.stderr)
        return 3
    try:
        outputs = build_outputs(Path(args.export), Path(args.package_dir), Path(args.pool_dir),
                                Path(args.session_log) if args.session_log else None)
    except InputError as error:
        print(f"INPUT_ERROR {error}", file=sys.stderr)
        return 2
    except QAError as error:
        print(f"QA_CHECK_FAILED {error}", file=sys.stderr)
        return 1
    # Built in memory first so a failed identity check never leaves a half-written directory.
    out_dir.mkdir(parents=True)
    for name, data in outputs.items():
        (out_dir / name).write_bytes(data)
    manifest = json.loads(outputs["qa_manifest.json"].decode("utf-8"))
    print(json.dumps({"out_dir": out_dir.as_posix(), **manifest["counts"]}, ensure_ascii=False))
    errors = manifest["counts"]["issues_by_severity"].get("ERROR", 0)
    if errors:
        print(f"QA_ERRORS {errors} ERROR row(s); see qa_issues.csv", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--export", required=True, help="Label Studio JSON export of the track project")
    parser.add_argument("--package-dir", default=str(DEFAULT_PACKAGE_DIR))
    parser.add_argument("--pool-dir", default=str(DEFAULT_POOL_DIR))
    parser.add_argument("--session-log", default=None, help="optional CSV date,start,end,break_minutes,first_id,last_id")
    parser.add_argument("--out-dir", required=True)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
