"""Pure helpers for the Sprint 5 LLM1 package (local LLM second tier with abstention).

Standard library only, so the model-calling stage can run in a plain Windows Python.
No function here reads gold labels except those whose arguments are explicitly labelled records.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import string
import unicodedata

NONE_LABEL = "0"          # "Không xác định" choice
NO_EVIDENCE = "none"      # evidence_id meaning "no entity"
MAX_ENTITIES = 10
THETA_GRID = (0.50, 0.60, 0.70, 0.80, 0.90, 0.95)
THETA_MIN_ACC, THETA_MIN_N = 0.91, 20
LETTERS = string.ascii_uppercase  # candidate labels A.. (never contains NONE_LABEL)

# Generic address words that never count as evidence overlap (declared in 31, section Sửa đổi).
STOP_TOKENS = frozenset(
    "đường phố ngõ ngách hẻm số xã phường thị trấn khu vực tổ dân ấp thôn xóm khóm tỉnh thành quận huyện tp "
    "nhà tầng căn hộ lô khối cụm quốc lộ ql tỉnh lộ đt của và".split())

SYSTEM_PROMPT = (
    "Bạn là chuyên gia về đơn vị hành chính Việt Nam. Nhiệm vụ: cho địa chỉ theo đơn vị hành chính mới "
    "(từ 01/07/2025), xác định địa chỉ đó trước ngày 01/07/2025 thuộc phường/xã cũ nào. "
    "Chỉ được chọn trong danh sách ứng viên. Nếu không đủ căn cứ thì chọn không xác định. "
    "Trả lời bằng JSON đúng định dạng yêu cầu.")

KNOW_USER_TEMPLATE = (
    "Địa chỉ mới: {address}\n"
    "Trước ngày 01/07/2025, địa chỉ này thuộc phường/xã cũ nào trong danh sách sau?\n"
    "{candidates}\n"
    "{none_label}. Không xác định\n"
    'Trả lời JSON dạng {{"choice": "<nhãn>"}}.')

RAG_USER_TEMPLATE = (
    "Địa chỉ mới: {address}\n"
    "Danh sách phường/xã cũ ứng viên:\n"
    "{candidates}\n"
    "{none_label}. Không xác định\n"
    "Thực thể có tên trong phường mới, khớp một phần với địa chỉ (kèm phường cũ chứa thực thể):\n"
    "{entities}\n"
    "Chỉ chọn khi có một thực thể khớp với địa chỉ và thực thể đó nằm trong phường cũ đã xác định. "
    "Khi chọn, ghi evidence_id của thực thể và nhãn phường cũ của thực thể đó, abstain=false. "
    "Nếu không có thực thể nào đủ căn cứ, ghi evidence_id=\"none\", ward=\"0\", abstain=true.\n"
    'Trả lời JSON dạng {{"evidence_id": "...", "ward": "...", "abstain": true|false}}.')


def prompt_templates_sha() -> str:
    blob = json.dumps({"system": SYSTEM_PROMPT, "know": KNOW_USER_TEMPLATE, "rag": RAG_USER_TEMPLATE,
                       "max_entities": MAX_ENTITIES}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ text / retrieval
def normalize_tokens(text: str) -> list[str]:
    """Lower-case NFC tokens (letters/digits), diacritics kept."""
    text = unicodedata.normalize("NFC", str(text or "")).lower()
    return re.findall(r"[0-9a-zà-ỹđ]+", text)


def content_tokens(text: str, exclude: frozenset = frozenset()) -> set[str]:
    return {t for t in normalize_tokens(text) if t not in STOP_TOKENS and t not in exclude}


def overlap_score(entity_name: str, address_tokens: set[str]) -> tuple[float, int] | None:
    """(coverage, matched) or None when the entity does not qualify.

    Qualifies when >= 50% of its content tokens occur in the address and the match is not digits-only
    unless every content token matched.
    """
    ent = content_tokens(entity_name)
    if not ent:
        return None
    matched = ent & address_tokens
    if not matched:
        return None
    coverage = len(matched) / len(ent)
    if coverage < 0.5:
        return None
    if not any(not t.isdigit() for t in matched) and matched != ent:
        return None
    return coverage, len(matched)


def rank_entities(entities: list[dict], address_tokens: set[str], limit: int = MAX_ENTITIES) -> list[dict]:
    """Rank by (coverage, matched tokens, ward determinate, name); dedupe (name, ward); keep <= limit."""
    scored = []
    seen = set()
    for ent in entities:
        score = overlap_score(ent["name"], address_tokens)
        if score is None:
            continue
        dedupe = (ent["name"].lower(), tuple(ent["ward_key"]) if ent.get("ward_key") else None)
        if dedupe in seen:
            continue
        seen.add(dedupe)
        scored.append((-score[0], -score[1], 0 if ent.get("ward_key") else 1, ent["name"], ent))
    scored.sort(key=lambda x: x[:4])
    out = []
    for i, item in enumerate(scored[:limit], start=1):
        out.append({**item[4], "id": f"E{i}", "coverage": -item[0], "matched": -item[1]})
    return out


# ------------------------------------------------------------------ prompts
def candidate_labels(n: int) -> list[str]:
    if n > len(LETTERS):
        raise ValueError("too many candidates")
    return list(LETTERS[:n])


def render_candidates(names: list[str]) -> str:
    return "\n".join(f"{lab}. {name}" for lab, name in zip(candidate_labels(len(names)), names))


def render_entities(entities: list[dict], label_of: dict) -> str:
    lines = []
    for e in entities:
        where = (f"nằm trong phường cũ {label_of[e['ward_key']]}" if e.get("ward_key") in label_of
                 else "chưa xác định phường cũ")
        lines.append(f"{e['id']}. {e['name']} ({e['kind']}) - {where}")
    return "\n".join(lines)


def know_request(address: str, names: list[str]) -> dict:
    labels = candidate_labels(len(names))
    user = KNOW_USER_TEMPLATE.format(address=address, candidates=render_candidates(names), none_label=NONE_LABEL)
    schema = {"type": "object", "properties": {"choice": {"type": "string", "enum": labels + [NONE_LABEL]}},
              "required": ["choice"], "additionalProperties": False}
    return {"messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}],
            "schema": schema}


def rag_request(address: str, names: list[str], keys: list, entities: list[dict]) -> dict:
    labels = candidate_labels(len(names))
    label_of = {tuple(k): lab for k, lab in zip(keys, labels)}
    ents = [{**e, "ward_key": tuple(e["ward_key"]) if e.get("ward_key") else None} for e in entities]
    user = RAG_USER_TEMPLATE.format(address=address, candidates=render_candidates(names), none_label=NONE_LABEL,
                                    entities=render_entities(ents, label_of))
    schema = {"type": "object",
              "properties": {"evidence_id": {"type": "string", "enum": [e["id"] for e in ents] + [NO_EVIDENCE]},
                             "ward": {"type": "string", "enum": labels + [NONE_LABEL]},
                             "abstain": {"type": "boolean"}},
              "required": ["evidence_id", "ward", "abstain"], "additionalProperties": False}
    return {"messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}],
            "schema": schema}


# ------------------------------------------------------------------ output parsing / decisions
def parse_json_output(text: str) -> dict | None:
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def parse_label_logprob(tokens: list[dict], key: str = "choice") -> dict | None:
    """Log-prob of the generated value token of `key`; tokens follow the llama.cpp logprobs.content format."""
    marker = f'"{key}": "'
    prefix = ""
    for tok in tokens:
        if prefix.endswith(marker):
            top = [(t["token"], t["logprob"]) for t in tok.get("top_logprobs", [])]
            return {"token": tok["token"], "logprob": tok["logprob"], "prob": math.exp(tok["logprob"]), "top": top}
        prefix += tok["token"]
    return None


def decide_rag(output: dict | None, entities: list[dict], labels: list[str], keys: list) -> dict:
    """Valid single answer needs a listed evidence_id whose ward label equals the chosen ward label."""
    if output is None:
        return {"answer": None, "reason": "BAD_JSON"}
    if output.get("abstain") is not False:
        return {"answer": None, "reason": "ABSTAIN"}
    ent = next((e for e in entities if e["id"] == output.get("evidence_id")), None)
    if ent is None:
        return {"answer": None, "reason": "INVALID_EVIDENCE_ID"}
    if not ent.get("ward_key"):
        return {"answer": None, "reason": "EVIDENCE_WITHOUT_WARD"}
    label_of = {tuple(k): lab for k, lab in zip(keys, labels)}
    expected = label_of.get(tuple(ent["ward_key"]))
    if output.get("ward") != expected or expected is None:
        return {"answer": None, "reason": "WARD_MISMATCH"}
    return {"answer": list(keys[labels.index(expected)]), "reason": "OK", "evidence_id": ent["id"]}


def decide_know(output: dict | None, labels: list[str], keys: list, prob: float | None) -> dict:
    """Raw V-KNOW choice (no threshold yet): answer key and confidence."""
    if output is None:
        return {"choice_key": None, "conf": None, "reason": "BAD_JSON"}
    choice = output.get("choice")
    if choice == NONE_LABEL:
        return {"choice_key": None, "conf": prob, "reason": "NONE"}
    if choice not in labels:
        return {"choice_key": None, "conf": None, "reason": "INVALID_LABEL"}
    if prob is None:
        return {"choice_key": None, "conf": None, "reason": "NO_LOGPROB"}
    return {"choice_key": list(keys[labels.index(choice)]), "conf": prob, "reason": "OK"}


# ------------------------------------------------------------------ theta (LOSO)
def wilson_lower(correct: int, n: int, z: float = 1.645) -> float | None:
    """One-sided 95% Wilson lower bound."""
    if n == 0:
        return None
    p = correct / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / denom


def choose_theta(records: list[dict], held_out: str, grid=THETA_GRID,
                 min_acc: float = THETA_MIN_ACC, min_n: int = THETA_MIN_N) -> float | None:
    """Smallest theta whose accuracy on all sources except `held_out` is >= min_acc with >= min_n answers.

    records: dicts with source, conf (float or None, None = no pick), correct (bool).
    Records of the held-out source are never read.
    """
    pool = [r for r in records if r["source"] != held_out and r["conf"] is not None]
    for theta in sorted(grid):
        picked = [r for r in pool if r["conf"] >= theta]
        if len(picked) >= min_n and sum(bool(r["correct"]) for r in picked) / len(picked) >= min_acc:
            return theta
    return None
