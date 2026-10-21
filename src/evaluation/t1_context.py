"""T1-PIPE-CTX: context rules on top of T1-PIPE for cross-system ward homonyms (package A1).

T1-PIPE (``t1_pipeline.pipe_predict``) resolves each administrative span with
HEUR-JW's ``_resolve`` and combines span systems (cu + moi -> Lai).  When a
ward name exists in both systems (situation D), the ward span gets cu and moi
contenders, its system is unknown, and the sample falls back to the system of
the district/province.  The rules below decide such cases from context found
in the string itself, using only the locked gazetteer (entities + edges):

* ``R_PROV`` - an old district written next to a province name that is *not*
  its old province but *is* the new province that received its territory:
  the province is read as moi and the district as cu (-> Lai).
* ``R_SHAPE`` - a homonym ward with no district anywhere in the string (the
  two-level shape of the new system): the ward is read as moi.
* ``R_HOMONYM`` - a homonym ward next to a resolved old district, when an
  edge links some old ward of that district to the new namesake ward: the
  ward is read as moi (-> Lai).  The fully-old reading is also coherent in
  this case; the rule is a declared preference, not evidence.

Inference contract: functions here receive the text, the spans of a T0 model
(or of HEUR-JW) and the loaded resolver.  Gold fields are used only by
``oracle_spans`` (upper bound, reported apart) and the selection helper,
which reads dev metrics.  Only the standard library is imported.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Sequence

from src.evaluation import t1_pipeline as P

RULE_VERSION = "t1-context-v1"
R_PROV, R_SHAPE, R_HOMONYM = "R_PROV", "R_SHAPE", "R_HOMONYM"
RULES = (R_PROV, R_SHAPE, R_HOMONYM)
# Candidate variants, fixed before any scoring (at most four; prompt A1).
VARIANTS = {
    "CTX-V1": (R_PROV,),
    "CTX-V2": (R_PROV, R_SHAPE),
    "CTX-V3": (R_PROV, R_SHAPE, R_HOMONYM),
    "CTX-V4": (R_HOMONYM,),
}
DISTRICT_SEGMENT_KINDS = ("quận", "huyện", "thị xã", "thành phố")
EDGE_COLUMNS = ("old_entity_id", "new_entity_id")


class ContextIndex:
    """Territorial links of the locked gazetteer, keyed by entity id.

    ``district_new_provinces``: old district -> new provinces that received
    any of its old wards.  ``ward_old_districts``: new ward -> old districts of
    the old wards merged into it.  Built from ``edges.csv`` of the resolver's
    own gazetteer directory (its hash is checked when the resolver loads).
    """

    def __init__(self, resolver, edges_path: Path | None = None) -> None:
        self.resolver = resolver
        path = Path(edges_path) if edges_path else Path(resolver.gazetteer_dir) / "edges.csv"
        if not path.exists():
            raise FileNotFoundError(path)
        self.district_new_provinces: dict[str, set[str]] = {}
        self.ward_old_districts: dict[str, set[str]] = {}
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            missing = [c for c in EDGE_COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                raise ValueError(f"{path}: missing columns {missing}")
            for row in reader:
                old, new = row["old_entity_id"], row["new_entity_id"]
                if old not in resolver.entities or new not in resolver.entities:
                    continue  # edge to an entity outside the loaded snapshot
                district = self.ancestor_id(old, "district")
                province = self.ancestor_id(new, "province")
                if district is None or province is None:
                    continue
                self.district_new_provinces.setdefault(district, set()).add(province)
                self.ward_old_districts.setdefault(new, set()).add(district)

    def ancestor_id(self, entity_id: str, level: str) -> str | None:
        entities = self.resolver.entities
        entity, visited = entities[entity_id], set()
        while entity.parent_id:
            if entity.parent_id in visited:
                raise ValueError("Cyclic gazetteer parent chain")
            visited.add(entity.parent_id)
            entity = entities[entity.parent_id]
            if entity.level == level:
                return entity.entity_id
        return None


# ---------------------------------------------------------------------------
# Resolution helpers (HEUR-JW ranking, no province/district context)
# ---------------------------------------------------------------------------

def level_candidates(resolver, surface: str, level: str) -> list:
    """Contenders of one level with HEUR-JW's locked threshold and margin, no context filter."""
    ranked = resolver._rank(surface, level)
    if not ranked:
        return []
    best = ranked[0][1]
    return [resolver.entities[entity_id] for entity_id, score in ranked
            if score >= resolver.threshold and best - score <= resolver.margin]


def resolve_items(resolver, text: str, spans: Sequence[dict]) -> list[dict]:
    """Same walk as ``t1_pipeline.pipe_predict`` but keeping the contenders of every span."""
    context: dict = {}
    items = []
    admin = [s for s in spans if s.get("label") in P.ADMIN_LABELS]
    for span in sorted(admin, key=lambda s: (s["start"], s["end"]), reverse=True):
        surface = text[span["start"]:span["end"]]
        candidates, info = resolver._resolve(surface, context)
        system, level = P.UNKNOWN_SPAN_SYSTEM, None
        if candidates:
            level = candidates[0].level
            systems = {entity.system for entity in candidates}
            system = next(iter(systems)) if len(systems) == 1 else P.UNKNOWN_SPAN_SYSTEM
            if level in {"province", "district"}:
                context[level] = {resolver._core(entity.canonical_name) for entity in candidates}
        items.append({"start": span["start"], "end": span["end"], "label": span["label"], "surface": surface,
                      "resolved_level": level, "system": system, "decision": info.get("decision"),
                      "candidates": list(candidates)})
    return items


def free_district_segments(resolver, text: str, spans: Sequence[dict]) -> list[str]:
    """Text segments not covered by any span that carry a district-level prefix.

    HEUR-JW drops a district segment it cannot place under the written
    province, so it never becomes a span; the prefix keeps street names out.
    """
    out = []
    for start, end in resolver._segments(text):
        if any(max(start, s["start"]) < min(end, s["end"]) for s in spans):
            continue
        surface = text[start:end]
        if resolver._unit_kind(surface) in DISTRICT_SEGMENT_KINDS:
            out.append(surface)
    return out


def _is_homonym_ward(item: dict) -> bool:
    return (item["resolved_level"] == "ward"
            and {entity.system for entity in item["candidates"]} == {"cu", "moi"})


# ---------------------------------------------------------------------------
# T1-PIPE-CTX
# ---------------------------------------------------------------------------

def ctx_predict(resolver, index: ContextIndex, text: str, spans: Sequence[dict],
                rules: Iterable[str]) -> tuple[str, dict]:
    """T1 of T1-PIPE after the selected context rules; returns (label, trace)."""
    rules = tuple(rules)
    unknown = [r for r in rules if r not in RULES]
    if unknown:
        raise ValueError(f"unknown context rules {unknown}")
    items = resolve_items(resolver, text, spans)
    base = P.combine_systems(item["system"] for item in items)
    systems = [item["system"] for item in items]
    fired = []

    district_items = [i for i, item in enumerate(items)
                      if item["label"] == "QuanHuyen" or item["resolved_level"] == "district"]
    district_surfaces = [items[i]["surface"] for i in district_items] + free_district_segments(resolver, text, spans)
    old_districts = [[e for e in level_candidates(resolver, s, "district") if e.system == "cu"]
                     for s in district_surfaces]
    has_district = any(old_districts)

    if R_PROV in rules:
        province_items = [i for i, item in enumerate(items)
                          if item["label"] == "TinhThanh" or item["resolved_level"] == "province"]
        if province_items:
            # Items are stored right to left: the first one is the rightmost province.
            p_index = province_items[0]
            provinces = level_candidates(resolver, items[p_index]["surface"], "province")
            old_ids = {e.entity_id for e in provinces if e.system == "cu"}
            new_ids = {e.entity_id for e in provinces if e.system == "moi"}
            for candidates in old_districts:
                # Every reading of the district must lie outside the written old
                # province and inside the written new province.
                if new_ids and candidates and all(
                        index.ancestor_id(d.entity_id, "province") not in old_ids
                        and index.district_new_provinces.get(d.entity_id, set()) & new_ids
                        for d in candidates):
                    systems[p_index] = "moi"
                    fired.append(R_PROV)
                    break
            if R_PROV in fired:
                systems.append("cu")  # the old district itself, span or free segment

    for i, item in enumerate(items):
        if not _is_homonym_ward(item):
            continue
        if R_SHAPE in rules and not has_district:
            systems[i] = "moi"
            fired.append(R_SHAPE)
        elif R_HOMONYM in rules:
            district_ids = {e.entity_id for j in district_items for e in items[j]["candidates"]
                            if items[j]["resolved_level"] == "district" and e.system == "cu"}
            new_wards = [e for e in item["candidates"] if e.system == "moi"]
            if district_ids and any(index.ward_old_districts.get(w.entity_id, set()) & district_ids
                                    for w in new_wards):
                systems[i] = "moi"
                fired.append(R_HOMONYM)

    label = P.combine_systems(systems)
    return label, {"base": base, "fired": sorted(set(fired)), "changed": label != base}


def pipe_items_check(resolver, text: str, spans: Sequence[dict]) -> bool:
    """``resolve_items`` must reproduce ``pipe_predict`` exactly (reuse check)."""
    items = resolve_items(resolver, text, spans)
    return P.combine_systems(item["system"] for item in items) == P.pipe_predict(resolver, text, spans)[0]


# ---------------------------------------------------------------------------
# Oracle spans (scoring side only) and dev selection
# ---------------------------------------------------------------------------

def oracle_spans(text: str, province: str, district: str, ward: str) -> list[dict]:
    """Gold ward/district/province located right to left in the text (upper bound only)."""
    spans, limit = [], len(text)
    for label, value in (("TinhThanh", province), ("QuanHuyen", district), ("PhuongXa", ward)):
        value = (value or "").strip()
        if not value:
            continue
        start = text.rfind(value, 0, limit)
        if start < 0:
            continue
        spans.append({"start": start, "end": start + len(value), "label": label})
        limit = start
    return sorted(spans, key=lambda s: (s["start"], s["end"]))


SELECTION_RULE = (
    "on t1_synth_dev with HEUR-JW spans: a variant is admissible only if its cu recall and moi recall are both "
    ">= those of T1-PIPE on the same spans; among admissible variants take the highest Lai recall, then the "
    "highest macro-F1, then the fewest rules, then the variant name; no admissible variant -> NONE (T1-PIPE kept)"
)


def _recall(metrics: dict, label: str) -> float:
    value = metrics["per_class"][label]["recall"]
    return -1.0 if value is None else float(value)


def select_variant(variant_metrics: dict[str, dict], baseline_metrics: dict) -> tuple[str, list[dict]]:
    """Apply ``SELECTION_RULE`` to ``t1_metrics`` outputs; returns (chosen name or 'NONE', trials)."""
    trials = []
    for name in sorted(variant_metrics):
        metrics = variant_metrics[name]
        admissible = all(_recall(metrics, c) >= _recall(baseline_metrics, c) for c in ("cu", "moi"))
        macro = metrics["macro_f1"] if isinstance(metrics["macro_f1"], float) else -1.0
        trials.append({"variant": name, "rules": list(VARIANTS.get(name, ())), "admissible": admissible,
                       "dev_accuracy": metrics["accuracy"], "dev_macro_f1": macro,
                       "dev_recall_cu": _recall(metrics, "cu"), "dev_recall_moi": _recall(metrics, "moi"),
                       "dev_recall_lai": _recall(metrics, "Lai")})
    admissible = [t for t in trials if t["admissible"]]
    if not admissible:
        return "NONE", trials
    best = sorted(admissible, key=lambda t: (-t["dev_recall_lai"], -t["dev_macro_f1"], len(t["rules"]),
                                             t["variant"]))[0]
    return best["variant"], trials
