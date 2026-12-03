"""Demo pipeline: raw address text -> T0 spans -> T1 system -> T2 candidate list.

Minimal demo of the proposal (CPU only, no neural model).  Design rules:

* Inference input is the address string only; no gold or benchmark metadata.
* T2 never picks silently.  A key with several targets is returned as a
  candidate list flagged ``AMBIGUOUS``; a default pick is shown only when the
  caller asks for it and is labelled as an unverified suggestion.  Group 1
  measured 554/600 silent errors for the default rule in the new -> old
  direction (report 09), so this is the reason the demo exists in this shape.
* ``torch`` / ``pycrfsuite`` / ``numpy`` / ``pandas`` are never imported at
  module level, so the module also loads in the CRF runtime (which has neither
  numpy nor pandas).  Heavy modules are imported inside the functions that
  need the main runtime.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Callable, Sequence

RULE_VERSION = "demo-pipeline-v1"
T0_HEUR = "heur"
T0_CRF = "crf"
T0_PCRF = "pcrf"  # PhoBERT-CRF (demo web; span do tiến trình neural cung cấp, không có chế độ CLI)
T0_LABELS = {T0_HEUR: "HEUR-JW", T0_CRF: "CRF-INDEP", T0_PCRF: "PhoBERT-CRF"}
T0_MODES = (T0_HEUR, T0_CRF)
MAX_INPUT_CHARS = 400

# Same locked resources as scripts/66_run_t2_baseline.py (T2 table) and the Sprint 3 locked light-test configs.
T2_GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
LOCKED_CONFIG_DIR = Path("data/interim/modeling/sprint03/final_completion_20261005_v1/light_test_runs_v2")
CRF_CONFIG = LOCKED_CONFIG_DIR / "crf-indep" / "model_config.json"
CRF_RUNTIME = Path("data/interim/evaluation/sprint03/runtime_py311/bin/python")
MATCH_LEVEL = "N2"

# Process exit codes of scripts/77_demo_address.py.
EXIT_OK = 0
EXIT_BAD_INPUT = 2
EXIT_CRF_RUNTIME_MISSING = 3
EXIT_CRF_CHECKPOINT_MISSING = 4
EXIT_CRF_WORKER_FAILED = 5
EXIT_RESOURCE_MISSING = 6

LIMITS = (
    "Demo tối thiểu, không phải sản phẩm: tra bảng theo TÊN đơn vị (không dùng hình học/tọa độ).",
    "Gazetteer chỉ là hai bản chụp 30/06 và 01/07/2025, chưa phải khoảng hiệu lực pháp lý; mã phường/xã cũ chưa xác minh nên không xuất.",
    "Chiều mới→cũ phần lớn mơ hồ (95,3% khóa cũ giải tất định so với 4,1% khóa mới); kết quả là DANH SÁCH ứng viên, không phải một đáp án.",
    "Không dùng tên đường/số nhà để chọn ứng viên (E2 chưa kết luận được); không xử lý T3.",
)

# Group 1, report 09 (DEFAULT-MAIN on Data 07, 600 pairs): silent errors per direction.
DEFAULT_SILENT_ERRORS = {"cu_to_moi": "21/600 ở chiều cũ→mới", "moi_to_cu": "554/600 ở chiều mới→cũ"}

DEFAULT_NOTE = (
    "GỢI Ý MẶC ĐỊNH (T2-LOOKUP-DEFAULT-MAIN), CHƯA XÁC MINH: luật chọn một ứng viên theo thứ tự hình thức sáp nhập; "
    "trên Data 07 luật này sai im lặng 21/600 (cũ→mới) và 554/600 (mới→cũ)."
)


class DemoError(Exception):
    """A refusal with a process exit code and a message for the user."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_input(text: object) -> str:
    """Return the stripped address, or refuse an empty / oversized input."""
    if not isinstance(text, str) or not text.strip():
        raise DemoError(EXIT_BAD_INPUT, "Chuỗi địa chỉ rỗng.")
    value = text.strip()
    if len(value) > MAX_INPUT_CHARS:
        raise DemoError(EXIT_BAD_INPUT, f"Chuỗi địa chỉ dài {len(value)} ký tự, quá giới hạn {MAX_INPUT_CHARS}.")
    return value


# ---------------------------------------------------------------------------
# T0: spans
# ---------------------------------------------------------------------------

def span_to_dict(span) -> dict:
    return {"start": int(span.start), "end": int(span.end), "label": span.label, "text": span.text}


def heur_spans(heur, text: str) -> list[dict]:
    return [span_to_dict(span) for span in heur.parse_spans(text).spans]


def check_crf_resources(repo: Path) -> dict:
    """Verify the CRF runtime and the locked checkpoint exist and match their locked hashes.

    Raises ``DemoError``; never falls back to another T0 model.
    """
    repo = Path(repo)
    runtime = repo / CRF_RUNTIME
    if not runtime.exists():
        raise DemoError(EXIT_CRF_RUNTIME_MISSING,
                        f"Thiếu runtime CRF ({CRF_RUNTIME.as_posix()}); không tự đổi sang heur. Dùng --t0 heur hoặc dựng lại runtime.")
    config_path = repo / CRF_CONFIG
    if not config_path.exists():
        raise DemoError(EXIT_CRF_CHECKPOINT_MISSING, f"Thiếu cấu hình CRF đã khóa ({CRF_CONFIG.as_posix()}).")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for name in ("checkpoint", "metadata"):
        resource = config["resources"][name]
        path = repo / resource["path"]
        if not path.exists():
            raise DemoError(EXIT_CRF_CHECKPOINT_MISSING,
                            f"Thiếu {name} CRF ({resource['path']}); không tự đổi sang heur.")
        if sha256_file(path) != resource["sha256"]:
            raise DemoError(EXIT_CRF_CHECKPOINT_MISSING,
                            f"{name} CRF không khớp SHA-256 đã khóa ({resource['path']}); từ chối chạy.")
    return config


def crf_spans(repo: Path, text: str, runner: Callable = subprocess.run) -> list[dict]:
    """Run CRF-INDEP in its own runtime (child process) and return its spans.

    ``runner`` is injectable so tests can check the refusal paths without the runtime.
    """
    repo = Path(repo)
    check_crf_resources(repo)
    command = [str(repo / CRF_RUNTIME), str(repo / "scripts" / "77_demo_address.py"), "--crf-worker", "--repo", str(repo)]
    try:
        completed = runner(command, input=json.dumps({"text": text}, ensure_ascii=False), capture_output=True,
                           text=True, encoding="utf-8", cwd=str(repo), env=_worker_env(), timeout=120)
    except (OSError, subprocess.SubprocessError) as error:
        raise DemoError(EXIT_CRF_WORKER_FAILED, f"Không chạy được tiến trình CRF: {error}") from error
    if completed.returncode != 0:
        tail = (completed.stderr or "").strip().splitlines()[-3:]
        raise DemoError(EXIT_CRF_WORKER_FAILED, "Tiến trình CRF thất bại: " + " | ".join(tail))
    try:
        return json.loads(completed.stdout)["spans"]
    except (ValueError, KeyError) as error:
        raise DemoError(EXIT_CRF_WORKER_FAILED, "Đầu ra tiến trình CRF không hợp lệ.") from error


def _worker_env() -> dict:
    import os

    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


# ---------------------------------------------------------------------------
# Resources (main runtime only)
# ---------------------------------------------------------------------------

class DemoResources:
    """HEUR-JW (locked config), the T2 edge table and the A-D situation tagger."""

    def __init__(self, heur, table, tagger) -> None:
        self.heur, self.table, self.tagger = heur, table, tagger


def load_resources(repo: Path) -> DemoResources:
    from src.evaluation import t1_pipeline as P
    from src.evaluation import t2_lookup as L
    from src.evaluation.t1_situations import SituationTagger

    repo = Path(repo)
    gazetteer = repo / T2_GAZETTEER_DIR
    for name in ("manifest.json", "edges.csv"):
        if not (gazetteer / name).exists():
            raise DemoError(EXIT_RESOURCE_MISSING, f"Thiếu gazetteer T2: {(T2_GAZETTEER_DIR / name).as_posix()}")
    try:
        heur = P.load_locked_heur(repo)
    except FileNotFoundError as error:
        raise DemoError(EXIT_RESOURCE_MISSING, f"Thiếu cấu hình HEUR-JW đã khóa: {error}") from error
    table = L.T2Table.load(gazetteer)
    tagger = SituationTagger(table, L.load_single_version_index(gazetteer, table))
    return DemoResources(heur, table, tagger)


# ---------------------------------------------------------------------------
# T1 and the situation tags
# ---------------------------------------------------------------------------

def predict_t1(heur, text: str, spans: Sequence[dict]) -> tuple[str, list[dict]]:
    """T1-PIPE: administrative spans of the chosen T0 model + the HEUR-JW gazetteer rule."""
    from src.evaluation import t1_pipeline as P

    return P.pipe_predict(heur, text, spans)


def situation(tagger, system: str, fields: dict) -> dict:
    """Situation tags A-D from the *predicted* system (the benchmark tagger uses gold; the demo has none)."""
    from src.evaluation import t1_pipeline as P

    if system not in P.CLASSES:
        return {"tags": [], "basis": "T1 không xác định được hệ nên không gán tình huống A–D"}
    tags = tagger.tags(system, fields["province"], fields["district"], fields["ward"])
    return {"tags": list(tags), "basis": f"suy từ hệ T1 dự đoán '{system}' và tên đơn vị; không dùng nhãn vàng"}


# ---------------------------------------------------------------------------
# T2
# ---------------------------------------------------------------------------

def candidate_to_dict(candidate, table) -> dict:
    return {
        "display": candidate.display(),
        "side": candidate.side,
        "ward": candidate.ward,
        "district": candidate.district,
        "province": candidate.province,
        # New ward codes come from the source table; old codes are unverified and never exported.
        "new_ward_code": candidate.code if candidate.side == "new" else "",
        "relations": sorted({table.relations.get(edge.source_row, edge.relation) for edge in candidate.edges}),
        "merge_forms": sorted({edge.merge_form for edge in candidate.edges if edge.merge_form}),
    }


def _reading(table, direction: str, assumption: str, fields: dict, default: bool, identity: bool = False) -> dict:
    """One T2 lookup.  Status: UNIQUE / AMBIGUOUS / NO_MATCH / NON_ATOMIC; never a silent pick."""
    from src.evaluation import t2_lookup as L

    if identity:
        res = L.resolve_identity_new(table, L.STRICT, MATCH_LEVEL, fields)
    else:
        res = L.resolve_lookup(table, L.STRICT, direction, MATCH_LEVEL, fields)
    count = len(res.candidates)
    if res.reason in (L.REASON_NO_MATCH, L.REASON_NON_ATOMIC):
        status = res.reason
    else:
        status = "UNIQUE" if count == 1 else "AMBIGUOUS"
    out = {
        "assumption": assumption,
        "direction": direction,
        "lookup_fields": {key: fields.get(key, "") for key in ("province", "district", "ward")},
        "status": status,
        "reason_code": "OK_UNIQUE" if status == "UNIQUE" else status,
        "candidate_count": count,
        "ambiguous": status == "AMBIGUOUS",
        "candidates": [candidate_to_dict(c, table) for c in res.candidates],
        "missing_fields": list(res.flags.get("missing", [])),
        "default_suggestion": None,
    }
    if default and status == "AMBIGUOUS" and not identity:
        pick = L.resolve_lookup(table, L.DEFAULT_MAIN, direction, MATCH_LEVEL, fields).answer
        if pick is not None:
            out["default_suggestion"] = {"candidate": candidate_to_dict(pick, table), "note": DEFAULT_NOTE}
    return out


def run_t2(table, system: str, fields: dict, default: bool = False) -> dict:
    """T2 by T1 system: cu -> cu_to_moi; moi -> moi_to_cu; Lai -> both readings (no direction chosen)."""
    from src.evaluation import t2_lookup as L

    if system == "cu":
        readings = [_reading(table, L.OLD_TO_NEW, "hệ cũ", fields, default)]
    elif system == "moi":
        readings = [_reading(table, L.NEW_TO_OLD, "hệ mới", fields, default)]
    elif system == "Lai":
        # Hybrid string: neither direction is known.  Report both readings like situation C of report 09;
        # a default pick would hide the missing direction, so it is not offered here.
        readings = [
            _reading(table, L.OLD_TO_NEW, "giả định phần hành chính là hệ cũ", fields, False),
            _reading(table, "kiem_tra_hop_le_he_moi", "giả định phần hành chính là hệ mới (kiểm tra đơn vị mới)", fields, False,
                     identity=True),
        ]
    else:
        return {"status": "NO_DIRECTION", "reason_code": "NO_DIRECTION", "readings": []}
    return {"status": "OK", "reason_code": "", "readings": readings}


# ---------------------------------------------------------------------------
# Warnings
# ---------------------------------------------------------------------------

def build_warnings(system: str, fields: dict, tags: Sequence[str], t2: dict, default: bool) -> list[dict]:
    warnings: list[dict] = []

    def add(code: str, message: str) -> None:
        warnings.append({"code": code, "message": message})

    if system == "khong_ro":
        add("T1_UNDETERMINED", "Không xác định được hệ quy chiếu; không chạy T2.")
    if system == "Lai":
        add("MIXED_SYSTEM", "Địa chỉ trộn hệ cũ và hệ mới: không có chiều T2 xác định, trả cả hai cách đọc.")
        if default:
            add("DEFAULT_NOT_APPLIED", "--default không áp dụng cho địa chỉ lai (không rõ chiều).")
    if "D" in tags:
        add("HOMONYM", "Tên phường/xã trùng giữa hai hệ trong cùng tỉnh (tình huống D): hệ quy chiếu và ứng viên có thể bị nhầm.")
    for reading in t2.get("readings", []):
        label = reading["assumption"]
        if reading["status"] == "AMBIGUOUS":
            measured = DEFAULT_SILENT_ERRORS.get(reading["direction"])
            evidence = f" Luật mặc định sai im lặng {measured} (Data 07)." if measured else ""
            add("AMBIGUOUS", f"[{label}] {reading['candidate_count']} ứng viên; không chọn im lặng.{evidence}")
        elif reading["status"] == "NO_MATCH":
            add("NO_MATCH", f"[{label}] không có đơn vị khớp trong bảng ánh xạ (có thể sai chính tả, thiếu cấp hoặc sai hệ).")
        elif reading["status"] == "NON_ATOMIC":
            add("NON_ATOMIC", f"[{label}] chuyển đổi không nguyên tử (quận/huyện → đặc khu): không dựng cạnh phường/xã.")
        if "ward" in reading["missing_fields"]:
            add("MISSING_WARD", f"[{label}] thiếu phường/xã: không tra được.")
        # A new address has no district level, so only the old direction reports a missing district.
        for missing, name in (("province", "tỉnh/thành"), ("district", "quận/huyện")):
            if missing in reading["missing_fields"]:
                add(f"MISSING_{missing.upper()}", f"[{label}] thiếu {name}: trường trống được coi là ký tự đại diện "
                                                 "nên số ứng viên có thể nhiều hơn.")
    return warnings


# ---------------------------------------------------------------------------
# Whole pipeline and formatting
# ---------------------------------------------------------------------------

def analyze(resources: DemoResources, text: str, t0_model: str, spans: Sequence[dict], default: bool = False) -> dict:
    """Pure assembly of the report from spans already produced by a T0 model."""
    from src.evaluation import t2_lookup as L

    fields = L.fields_from_spans(spans)
    system, detail = predict_t1(resources.heur, text, spans)
    situ = situation(resources.tagger, system, fields)
    t2 = run_t2(resources.table, system, fields, default)
    return {
        "rule_version": RULE_VERSION,
        "input": text,
        "t0": {"model": T0_LABELS[t0_model], "spans": [dict(s) for s in spans]},
        "t1": {"method": "T1-PIPE", "system": system, "per_span": detail},
        "situation": situ,
        "t2_fields": fields,
        "t2": t2,
        "warnings": build_warnings(system, fields, situ["tags"], t2, default),
        "limits": list(LIMITS),
        "default_requested": bool(default),
    }


def run(repo: Path, text: str, t0_model: str = T0_HEUR, default: bool = False,
        runner: Callable = subprocess.run) -> dict:
    """Validate, run T0 (heur in-process, crf in its runtime), then T1/T2."""
    if t0_model not in T0_MODES:
        raise DemoError(EXIT_BAD_INPUT, f"--t0 phải là một trong {T0_MODES}")
    value = validate_input(text)
    if t0_model == T0_CRF:
        check_crf_resources(repo)  # refuse before loading anything else; no silent fallback
    resources = load_resources(repo)
    spans = heur_spans(resources.heur, value) if t0_model == T0_HEUR else crf_spans(repo, value, runner)
    return analyze(resources, value, t0_model, spans, default)


def _candidate_line(candidate: dict) -> str:
    extra = []
    if candidate.get("new_ward_code"):
        extra.append(f"mã {candidate['new_ward_code']}")
    if candidate.get("relations"):
        extra.append("quan hệ " + "/".join(candidate["relations"]))
    if candidate.get("merge_forms"):
        extra.append("; ".join(candidate["merge_forms"]))
    return candidate["display"] + (f"  ({', '.join(extra)})" if extra else "")


def format_text(report: dict) -> str:
    lines = [f"Địa chỉ: {report['input']}", f"T0 ({report['t0']['model']}) — span:"]
    if report["t0"]["spans"]:
        for span in report["t0"]["spans"]:
            lines.append(f"  {span['label']:<10} {span['text']!r} [{span['start']}:{span['end']}]")
    else:
        lines.append("  (không có span)")
    lines.append(f"T1 ({report['t1']['method']}): hệ = {report['t1']['system']}")
    for item in report["t1"]["per_span"]:
        lines.append(f"  {item['label']:<10} → {item['system']} (cấp {item['resolved_level'] or '-'})")
    situ = report["situation"]
    lines.append("Tình huống: " + ("/".join(situ["tags"]) if situ["tags"] else "không xác định") + f"  ({situ['basis']})")
    t2 = report["t2"]
    fields = report["t2_fields"]
    lines.append(f"T2: khóa tra = tỉnh {fields['province']!r}, quận/huyện {fields['district']!r}, phường/xã {fields['ward']!r}")
    if t2["status"] == "NO_DIRECTION":
        lines.append("  Không chạy T2 (T1 không xác định được hệ).")
    for reading in t2["readings"]:
        arrow = {"cu_to_moi": "cũ→mới", "moi_to_cu": "mới→cũ"}.get(reading["direction"], "kiểm tra đơn vị mới")
        flag = " [AMBIGUOUS]" if reading["ambiguous"] else ""
        lines.append(f"  [{reading['assumption']}] {arrow}: {reading['candidate_count']} ứng viên, mã lý do {reading['reason_code']}{flag}")
        for index, candidate in enumerate(reading["candidates"], 1):
            lines.append(f"    {index}. {_candidate_line(candidate)}")
        suggestion = reading["default_suggestion"]
        if suggestion:
            lines.append(f"    >> {suggestion['note']}")
            lines.append(f"    >> gợi ý: {suggestion['candidate']['display']}")
    for warning in report["warnings"]:
        lines.append(f"CẢNH BÁO [{warning['code']}]: {warning['message']}")
    lines.append("GIỚI HẠN: " + " ".join(report["limits"]))
    return "\n".join(lines)


def format_json(report: dict) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
