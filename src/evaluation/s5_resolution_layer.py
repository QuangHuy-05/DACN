"""Sprint 5 S1: conservative text clauses and a label-free coverage gate.

Extraction, geometry guards and frozen development scoring. Test names are synthetic.
"""
from __future__ import annotations

import re
import unicodedata

VERSION = "s5-s1-resolution-layer-v1"
LAYER_FIELDS = ("province", "district_2025", "ward_2025", "components",
                "resolution", "source", "form")
UNIT = r"(?:phường|xã|thị trấn)"
DISTRICT = r"(?:thành phố|thị xã|quận|huyện)"


def normalize_name(value: str) -> str:
    """NFC, lower case and whitespace only; preserve accents and administrative type."""
    return unicodedata.normalize("NFC", " ".join(value.split())).lower().strip(" .;,")


def classify_clause(text: str) -> str:
    text = normalize_name(text)
    # A whole remainder after a partial adjustment is not a whole original polygon.
    if "một phần" in text or "sau khi điều chỉnh" in text:
        return "PARTIAL_ADJUSTMENT"
    if "nhập toàn bộ" in text:
        return "WHOLE_MERGE"
    if "thành lập" in text and "toàn bộ" in text:
        return "WHOLE_TYPE_CHANGE"
    return "OTHER"


def clean_page(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if (not line or "CÔNG BÁO" in line or line.isdecimal()
                or re.match(r"(?:Người ký:|Email:|Cơ quan:|Thời gian ký:)", line)):
            continue
        lines.append(line)
    return "\n".join(lines) + "\n"


def parse_operation(text: str) -> dict:
    """Read only the operative sentence, not adjacency or district summary lists."""
    text = " ".join(text.split())
    operation = re.split(r"\.\s+(?=[A-ZĐ])", text, maxsplit=1)[0].rstrip(" .;")
    form = classify_clause(operation)
    target = re.search(rf"Thành lập\s+({UNIT}\s+.+?)\s+trên cơ sở", operation, re.I)
    if not target:
        target = re.search(rf"\bvào\s+({UNIT}\s+[^.;,]+)", operation, re.I)
    ward = normalize_name(target[1]) if target else ""
    components = []
    for match in re.finditer(rf"\bcủa\s+({UNIT}\s+.+?)(?=\s+vào\b|\s+để nhập|\s+và\s*toàn bộ|\s+sau khi|[,.;]|$)", operation, re.I):
        components.append(normalize_name(match[1]))
    # An absorption includes the receiving unit's original territory.
    if target and not re.search(rf"Thành lập\s+{UNIT}", operation, re.I):
        components.append(ward)
    components = list(dict.fromkeys(components))
    if form == "WHOLE_MERGE" and (not ward or len(components) < 2):
        form = "UNPARSED_WHOLE"
    target_district = re.search(rf"\bvào\s+{UNIT}\s+[^.;,]+,\s*({DISTRICT}\s+[^.;]+)", operation, re.I)
    return dict(form=form, ward=ward, component_names=components, text=operation,
                explicit_target_district=normalize_name(target_district[1]) if target_district else "")


def extract_clauses(pages: list[str]) -> list[dict]:
    """Preserve article/paragraph/point and 1-based physical PDF page ranges."""
    clean = [clean_page(page) for page in pages]
    offsets, position = [], 0
    for page in clean:
        offsets.append(position)
        position += len(page)
    text = "".join(clean)
    boundaries = list(re.finditer(r"(?m)^(Điều\s+\d+\.|\d+\.|[a-zđ]\))\s+", text))
    article = paragraph = district = article_text = ""
    rows = []
    for i, start in enumerate(boundaries):
        end = boundaries[i + 1].start() if i + 1 < len(boundaries) else len(text)
        chunk = " ".join(text[start.end():end].split())
        marker = start[1]
        if marker.startswith("Điều"):
            article = re.search(r"\d+", marker)[0]
            paragraph = district = ""
            article_text = chunk
            continue
        if marker[0].isdecimal():
            paragraph = marker.rstrip(".")
        header = re.search(rf"thuộc\s*({DISTRICT}\s+.+?)(?:\s+như sau|\s+sau khi)", chunk, re.I)
        if header and chunk.lower().startswith(("sắp xếp", "thành lập")):
            district = normalize_name(header[1])
            # Some paragraphs contain a single unlettered operative sentence.
            chunk = re.split(r"như sau:\s*", chunk, maxsplit=1, flags=re.I)[-1]
        result = parse_operation(chunk)
        if result["form"] in ("OTHER", "WHOLE_TYPE_CHANGE"):
            continue
        # District operations are audited separately, never emitted as ward unions.
        if not re.match(rf"(?:Nhập|Điều chỉnh|Thành lập\s+{UNIT})", chunk, re.I):
            continue
        result_district = result["explicit_target_district"] or district
        # A district upgraded in this article has its new type at the 2025 cutoff.
        upgrade = re.search(rf"thành lập\s+({DISTRICT}\s+.+?)(?:,|\s+thuộc|\s+và)", article_text, re.I)
        if upgrade and district:
            old_bare = re.sub(rf"^{DISTRICT}\s+", "", district)
            new_name = normalize_name(upgrade[1])
            if re.sub(rf"^{DISTRICT}\s+", "", new_name) == old_bare:
                result_district = new_name
        if not result["ward"]:
            result["form"] = "DISTRICT_" + classify_clause(result["text"])
        if result["form"] == "WHOLE_MERGE" and not result_district:
            result["form"] = "UNPARSED_DISTRICT"
        clause = f"Điều {article}, khoản {paragraph}"
        if marker.endswith(")"):
            clause += f", điểm {marker[:-1]}"
        page_start = max(j for j, pos in enumerate(offsets) if pos <= start.start()) + 1
        op_end = text.find("Sau khi", start.end(), end)
        if op_end < 0:
            op_end = end - 1
        page_end = max(j for j, pos in enumerate(offsets) if pos <= op_end) + 1
        rows.append(dict(result, district_2025=result_district, component_district=district,
                         clause=clause, page=page_start, page_end=page_end))
    return rows


def gate_flags(candidate_keys, whole_keys, resolved_keys, risk_keys) -> tuple[bool, bool]:
    """Count a row once per condition, independently of candidate order or labels."""
    relevant = set(candidate_keys) & set(whole_keys)
    return bool(relevant - set(resolved_keys)), bool(relevant & set(risk_keys))


def summarize_gate(rows: list[dict]) -> dict:
    a = sum(r["a_missing"] for r in rows)
    b = sum(r["b_at_risk"] for r in rows)
    both = sum(r["a_missing"] and r["b_at_risk"] for r in rows)
    return dict(rows=len(rows), a_missing=a, b_at_risk=b, both=both,
                affected_unique=a+b-both,
                primary_s1_unanswered=sum(r["primary_s1_unanswered"] for r in rows),
                affected_primary_s1_unanswered=sum((r["a_missing"] or r["b_at_risk"])
                                                   and r["primary_s1_unanswered"] for r in rows))


def answer_signature(answer):
    """Compare the actual answer, ignoring provenance and legacy candidate IDs."""
    single = single_key(answer)
    return ("SINGLE", tuple(single)) if single is not None else (
        "SET", tuple(sorted(tuple(k) for k in answer["set_keys"]))) if answer["set_size"] else ("ABSTAIN",)


def single_key(answer):
    return answer["key"] if answer["answered"] else answer["set_keys"][0] if answer["set_size"] == 1 else None


def informative(answer):
    # PRIMARY+S1 counts singleton sets as singles; all nonempty sets carry information.
    return bool(answer["answered"] or answer["set_size"])


def development_summary(rows, with_ci=True):
    """Fixed declaration 04: new singles include former multi-ward sets."""
    singles = [r for r in rows if single_key(r["v6"]) is None and single_key(r["v7"]) is not None]
    sets = [r for r in rows if r["v7"]["set_size"] >= 2
            and answer_signature(r["v6"]) != answer_signature(r["v7"])]
    gains = [r for r in rows if not informative(r["v6"]) and informative(r["v7"])]
    losses = [r for r in rows if informative(r["v6"]) and not informative(r["v7"])]
    changed = [r for r in rows if informative(r["v6"])
               and answer_signature(r["v6"]) != answer_signature(r["v7"])]
    def error(r, system):
        key = single_key(r[system])
        return int(key is not None and key != r["gold"])
    introduced = sum(error(r, "v7") and not error(r, "v6") for r in changed)
    repaired = sum(error(r, "v6") and not error(r, "v7") for r in changed)
    correct = sum(single_key(r["v7"]) == r["gold"] for r in singles)
    hits = sum(r["gold"] in r["v7"]["set_keys"] for r in sets)
    delta = len(gains) - len(losses)
    clusters = len({r["cluster"] for r in gains})
    criteria = dict(C1=bool(singles) and correct / len(singles) >= .90,
                    C2=bool(sets) and hits / len(sets) >= .95,
                    C3=delta >= 15 and clusters >= 5, C4=introduced <= repaired)
    systems = {}
    for system in ("v6", "v7"):
        ss = [r for r in rows if single_key(r[system]) is not None]
        tt = [r for r in rows if r[system]["set_size"] >= 2]
        cc = sum(single_key(r[system]) == r["gold"] for r in ss)
        systems[system] = dict(single=len(ss), correct=cc, errors=len(ss)-cc,
            sets=len(tt), hits=sum(r["gold"] in r[system]["set_keys"] for r in tt),
            informative=sum(informative(r[system]) for r in rows))
    result = dict(rows=len(rows), clusters=len({r["cluster"] for r in rows}), systems=systems,
        new_single=len(singles), new_correct=correct, new_single_accuracy=correct/len(singles) if singles else None,
        new_sets=len(sets), new_set_hits=hits, new_set_hit_rate=hits/len(sets) if sets else None,
        gained_info=len(gains), lost_info=len(losses), delta_info=delta, gain_clusters=clusters,
        changed_existing=len(changed), introduced_errors=introduced, repaired_errors=repaired,
        changed_single_to_single=sum(single_key(r["v6"]) is not None and single_key(r["v7"]) is not None for r in changed),
        criteria=criteria, conclusion="SUPPORTED_ON_DEV" if all(criteria.values()) else "NEGATIVE")
    if with_ci:
        import numpy as np
        from src.evaluation.stats import cluster_bootstrap_ci
        def ci(selected, values):
            return cluster_bootstrap_ci(lambda a: float(np.mean(a)), values,
                [r["cluster"] for r in selected], n_resamples=10000, seed=20261014)
        result["single_ci"] = ci(singles, [int(single_key(r["v7"]) == r["gold"]) for r in singles])
        result["set_ci"] = ci(sets, [int(r["gold"] in r["v7"]["set_keys"]) for r in sets])
        result["delta_info_fraction_ci"] = ci(rows, [int(informative(r["v7"]))-int(informative(r["v6"])) for r in rows])
        result["changed_error_delta_ci"] = ci(changed, [error(r, "v7")-error(r, "v6") for r in changed])
    return result
