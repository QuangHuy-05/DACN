"""Text-only, deterministic conservative T1 evidence strata."""
from src.evaluation.t1_pipeline import FeatureExtractor, split_segments, t1_metrics

DISTINGUISHABLE = "DISTINGUISHABLE"
INDISTINGUISHABLE = "INDISTINGUISHABLE"
UNRESOLVED = "UNRESOLVED"


class StrataTagger:
    def __init__(self, gazetteer):
        self.gaz = gazetteer
        self.extractor = FeatureExtractor(gazetteer)

    def tag(self, text):
        parts = split_segments(text)
        if not parts:
            return UNRESOLVED
        candidates = []
        for pos, levels in enumerate((("province",), ("ward", "district"), ("ward",)), 1):
            entities = []
            if len(parts) >= pos:
                for level in levels:
                    entities.extend(self.extractor._entities(parts[-pos], level))
            candidates.append(entities)
        memberships = [{e.system for e in items} for items in candidates]
        if {"cu"} in memberships and {"moi"} in memberships:
            return DISTINGUISHABLE
        provinces = {e.entity_id for e in candidates[0] if e.level == "province"}
        for ward in (e for e in candidates[1] if e.level == "ward" and e.system == "moi"):
            if ward.parent_id in provinces:
                return INDISTINGUISHABLE
        districts = {e.entity_id: e for e in candidates[1] if e.level == "district" and e.system == "cu"}
        for ward in (e for e in candidates[2] if e.level == "ward" and e.system == "cu"):
            district = districts.get(ward.parent_id)
            if district and district.parent_id in provinces:
                return INDISTINGUISHABLE
        return UNRESOLVED


def metrics(gold, predicted):
    if len(gold) != len(predicted):
        raise ValueError("Mismatched gold and prediction lengths")
    result = t1_metrics(gold, predicted)
    result["silent_errors"] = sum(g != p and p != "khong_ro" for g, p in zip(gold, predicted))
    return result
