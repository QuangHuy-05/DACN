"""G2-4a: group, de-duplicate and freeze the Sprint 4 institutional-address candidate pool.

Pure functions only (standard library); file reading, hash checks and writing live in
``scripts/82_freeze_candidate_pool.py``.  Nothing here labels a sample, suggests a label or runs a model.

Design decisions fixed by the orchestrator (docs/sprints/sprint_04/17e_agent_prompts_batch3.md, block G2-4a):

1. Sample unit: a TB729 row gives at most two strings, its new part and its old part, cut verbatim by offset
   inside ``address_block``; a row without an explicit "(địa chỉ cũ:" marker gives the whole block (part SINGLE).
   A TB243 row gives one string, ``address_no_phone``.
2. Conservative site group = the NEW administrative unit (ward code), so every office, new part and old part of
   one unit share a group.  Groups are then joined (union-find) by duplicate/near-duplicate decisions.
3. Duplicates: exact, normalized (``leak_guard.normalize_for_overlap``) and near duplicates
   (SequenceMatcher ratio >= 0.9 on the diacritic-free text of scripts/18) inside the pool, against the pilot and
   against the Sprint 3 corpus.  Every pair gets a decision decided by the rules below, written before any count.
4. Pilot samples keep role PILOT; their site groups never enter the repeat set.
5. Repeat set: 30 samples, at most 2 per site group and 1 per source row, stratified by document group, part and
   hard-case flag; inclusion probability per stratum is recorded.
6. Track order: site groups shuffled with seed 42 inside each document group, document groups interleaved.
"""

from __future__ import annotations

import math
import random
import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher

from src.evaluation.leak_guard import normalize_for_overlap

SEED = 42
NEAR_DUP_THRESHOLD = 0.9
REPEAT_SIZE = 30
MAX_REPEAT_PER_SITE = 2
RULE_VERSION = "g2-4a-candidate-pool-v1"

DOC_TB729 = "doc_hanoi_tb729"
DOC_TB243 = "doc_hcm_tb243"
DOCUMENT_ORDER = (DOC_TB729, DOC_TB243)

PART_NEW, PART_OLD, PART_SINGLE = "NEW", "OLD", "SINGLE"

ROLE_PILOT = "PILOT"
ROLE_REPEAT = "REPEAT_TRAIN_DEV"
ROLE_TRACK = "TRACK"
ROLE_EXCLUDED_S3_TEST = "EXCLUDED_S3_TEST"
ROLE_EXCLUDED_S3_TRAIN_DEV = "EXCLUDED_S3_TRAIN_DEV_DUPLICATE"
ROLE_EXCLUDED_INTERNAL = "EXCLUDED_INTERNAL_DUPLICATE"
ROLES = (ROLE_PILOT, ROLE_REPEAT, ROLE_TRACK, ROLE_EXCLUDED_S3_TEST, ROLE_EXCLUDED_S3_TRAIN_DEV, ROLE_EXCLUDED_INTERNAL)

DECISION_MERGE = "MERGE_GROUP"
DECISION_KEEP = "KEEP_SEPARATE"
DECISION_EXCLUDE = "EXCLUDE_SAMPLE"
DECISION_FLAG = "FLAG_NOT_HOLDOUT"

MATCH_EXACT, MATCH_NORMALIZED, MATCH_NEAR = "EXACT", "NORMALIZED", "NEAR"

FLAG_PILOT_SITE = "PILOT_SITE"
FLAG_REPEAT_SITE = "REPEAT_SITE_TRAIN_DEV"
FLAG_S3_NEAR_TRAIN_DEV = "S3_NEAR_TRAIN_DEV"
FLAG_QUANHUYEN_SURFACE = "QUANHUYEN_SURFACE"
REVIEWER = "RULE_PREDECLARED (owner review pending)"

SAMPLE_COLUMNS = (
    "sample_id", "document_group", "site_group", "building_key", "source_row_id", "part", "text", "start", "end",
    "flags", "role", "priority_rank", "ward_group", "pilot_sample_id", "trace", "source_text_review",
)
DEDUPE_COLUMNS = (
    "pair_id", "scope", "left_id", "right_id", "match_type", "similarity", "left_site_group", "right_site_group",
    "decision", "reason", "reviewed_by",
)
REPEAT_COLUMNS = ("display_order", "display_id", "text")
MAPPING_COLUMNS = (
    "display_id", "sample_id", "document_group", "site_group", "part", "stratum", "stratum_eligible",
    "stratum_allocated", "stratum_selected", "inclusion_probability",
)

OLD_MARKER_RE = re.compile(r"\(\s*địa chỉ cũ\s*:\s*", re.IGNORECASE)
# Surface feature only (an old part naming a district level); it is NOT a T1 label and NOT a span label.
QUANHUYEN_SURFACE_RE = re.compile(r"\b(quận|huyện|thị xã)\b", re.IGNORECASE)
WARD_MENTION_RE = re.compile(r"\b(phường|xã|đặc khu)\s+([^,().;]+)", re.IGNORECASE)
# Same tone fold as scripts/80 (hoà/hòa, thuỵ/thụy differ inside the sources); used for matching only, never written.
_TONE_FOLD = {"oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa", "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy",
              "uỵ": "ụy", "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe"}


class PoolError(ValueError):
    pass


def tone_key(text: str) -> str:
    out = " ".join(unicodedata.normalize("NFC", text).strip().lower().split())
    for old, new in _TONE_FOLD.items():
        out = out.replace(old, new)
    return out


def near_dup_key(text: str) -> str:
    """Normalization of scripts/18 ``normalize_text``: casefold, đ->d, diacritics removed, spaces collapsed."""
    value = unicodedata.normalize("NFKD", text.casefold()).replace("đ", "d")
    value = "".join(char for char in value if unicodedata.category(char) != "Mn")
    return " ".join(value.split())


def is_true(value: object) -> bool:
    return str(value).strip() == "True"


# ---------------------------------------------------------------------------
# Sample units
# ---------------------------------------------------------------------------

def split_offsets(block: str) -> dict:
    """Offsets of the new and old part inside a TB729 block (same cut as scripts/80 ``split_old_address``)."""
    match = OLD_MARKER_RE.search(block)
    if not match:
        start = len(block) - len(block.lstrip())
        return {"new": (start, len(block.rstrip())), "old": None}
    new_end = len(block[:match.start()].rstrip())
    rest = block[match.end():].rstrip()
    old_start = match.end()
    old_end = match.end() + len(rest)
    if rest.endswith(")"):
        old_end = match.end() + len(rest[:-1].rstrip())
    return {"new": (0, new_end), "old": (old_start, old_end)}


@dataclass
class Sample:
    sample_id: str
    document_group: str
    ward_group: str
    source_row_id: str
    part: str
    text: str
    start: int
    end: int
    flags: list[str] = field(default_factory=list)
    hard: bool = False
    pilot_sample_id: str = ""
    trace: str = ""
    source_text_review: str = ""
    site_group: str = ""
    role: str = ROLE_TRACK
    priority_rank: str = ""

    def row(self) -> dict:
        return {
            "sample_id": self.sample_id, "document_group": self.document_group, "site_group": self.site_group,
            "building_key": normalize_for_overlap(self.text), "source_row_id": self.source_row_id, "part": self.part,
            "text": self.text, "start": self.start, "end": self.end, "flags": ";".join(sorted(set(self.flags))),
            "role": self.role, "priority_rank": self.priority_rank, "ward_group": self.ward_group,
            "pilot_sample_id": self.pilot_sample_id, "trace": self.trace,
            "source_text_review": self.source_text_review,
        }


def ward_group_id(code: str) -> str:
    if not str(code).strip():
        raise PoolError("empty ward code")
    return f"site_ward_{str(code).strip()}"


def build_tb729_samples(rows: list[dict]) -> list[Sample]:
    """New/old parts of each TB729 row, cut by offset and checked against the derived columns of scripts/80."""
    samples: list[Sample] = []
    for row in rows:
        block = row["address_block"]
        cut = split_offsets(block)
        new_start, new_end = cut["new"]
        if block[new_start:new_end] != row["new_address_part"]:
            raise PoolError(f"{row['row_id']}: new part offset does not reproduce new_address_part")
        has_old = is_true(row["has_old_address"])
        if has_old != (cut["old"] is not None):
            raise PoolError(f"{row['row_id']}: has_old_address disagrees with the marker")
        if has_old and block[cut["old"][0]:cut["old"][1]] != row["old_address_part"]:
            raise PoolError(f"{row['row_id']}: old part offset does not reproduce old_address_part")

        common = []
        if is_true(row["multi_location"]):
            common.append("MULTI_LOCATION")
        status = row["old_address_split"]
        if status in ("SPLIT_UNCLOSED", "NO_MARKER_PAREN"):
            common.append(status)
        trace = (f"page={row['page']};row_position={row['row_position']};image_sha256={row['image_sha256']};"
                 f"bbox={row['bbox_normalized']}")
        pilot_ids = [item for item in row.get("matches_pilot_sample_id", "").split(";") if item]
        pilot_by_part = {}
        for pid in pilot_ids:
            # Pilot ids end in "a" (new part) or "b" (old part), as in pilot_review_20261008_v2.
            pilot_by_part[PART_NEW if pid.endswith("a") else PART_OLD] = pid
        group = ward_group_id(row["reference_ward_code"])
        gazetteer_flag = f"OLD_GAZ_{row['old_gazetteer_check']}"

        parts = [(PART_NEW if has_old else PART_SINGLE, cut["new"])]
        if has_old:
            parts.append((PART_OLD, cut["old"]))
        for part, (start, end) in parts:
            flags = list(common)
            if part in (PART_NEW, PART_SINGLE) and not is_true(row["new_part_names_unit"]):
                flags.append("NEW_PART_NO_UNIT")
            if part in (PART_OLD, PART_SINGLE) and row["old_gazetteer_check"] != "MATCH":
                flags.append(gazetteer_flag)
            text = block[start:end]
            if part == PART_OLD and QUANHUYEN_SURFACE_RE.search(text):
                flags.append(FLAG_QUANHUYEN_SURFACE)
            # Hard-case flags of the G2-4a prompt: multi_location, old_gazetteer_check != MATCH.
            hard = "MULTI_LOCATION" in flags or gazetteer_flag in flags
            suffix = {PART_NEW: "n", PART_OLD: "o", PART_SINGLE: "s"}[part]
            pilot_id = pilot_by_part.get(PART_NEW if part == PART_SINGLE else part, "")
            samples.append(Sample(
                sample_id=f"s4c_{row['row_id']}_{suffix}", document_group=DOC_TB729, ward_group=group,
                source_row_id=row["row_id"], part=part, text=text, start=start, end=end, flags=flags, hard=hard,
                pilot_sample_id=pilot_id, trace=trace, source_text_review=row.get("source_text_review", ""),
            ))
    return samples


def build_tb243_samples(rows: list[dict], ward_codes: dict[str, str]) -> list[Sample]:
    """One sample per TB243 row (address_no_phone, never address_raw); group by the unit named in the address."""
    samples: list[Sample] = []
    for row in rows:
        unit = row["unit_by_address"]
        code = ward_codes.get(tone_key(unit))
        if code is None:
            raise PoolError(f"{row['row_id']}: unit not found in the TP.HCM reference")
        flags = []
        for column, flag in (("ward_mismatch", "WARD_MISMATCH"), ("has_old_number_note", "HAS_OLD_NUMBER_NOTE"),
                             ("text_layer_suspect", "TEXT_LAYER_SUSPECT"), ("restored_from_pdf", "RESTORED_FROM_PDF"),
                             ("multi_point", "MULTI_POINT"), ("phone_token_inside_address", "PHONE_TOKEN_REJOINED")):
            if is_true(row[column]):
                flags.append(flag)
        text = row["address_no_phone"]
        samples.append(Sample(
            sample_id=f"s4c_{row['row_id']}", document_group=DOC_TB243, ward_group=ward_group_id(code),
            source_row_id=row["row_id"], part=PART_SINGLE, text=text, start=0, end=len(text), flags=flags,
            # Hard-case flags of the G2-4a prompt: ward_mismatch, has_old_number_note.
            hard="WARD_MISMATCH" in flags or "HAS_OLD_NUMBER_NOTE" in flags,
            trace=(f"text_layer_page={row['text_layer_page']};source_lines={row['source_line_start']}-"
                   f"{row['source_line_end']}"),
            source_text_review="TEXT_LAYER" if not is_true(row["restored_from_pdf"]) else "PDF_VISUAL_RESTORED",
        ))
    return samples


def check_pilot_alignment(samples: list[Sample], pilot: list[dict]) -> list[str]:
    """Every TB729 pilot sample must be reproduced exactly (text and offsets) by one pool sample."""
    by_pilot = {s.pilot_sample_id: s for s in samples if s.pilot_sample_id}
    errors = []
    for entry in pilot:
        if entry.get("source_key") != "hanoi_tb729":
            continue
        sample = by_pilot.get(entry["sample_id"])
        if sample is None:
            errors.append(f"{entry['sample_id']}: no pool sample")
        elif (sample.text, sample.start, sample.end) != (entry["text"], int(entry["start"]), int(entry["end"])):
            errors.append(f"{entry['sample_id']}: text/offset differs from {sample.sample_id}")
    return errors


def pilot_ward_groups(pilot: list[dict], new_codes: dict[str, str], old_to_new: dict[str, set[str]]) -> dict[str, set[str]]:
    """Ward groups named by the non-TB729 pilot samples (QH-KT, TP.HCM documents).

    A mention is matched to a new TP.HCM ward first, else to an old ward and every new ward it maps to
    (conservative: more groups excluded from the repeat set, never fewer).
    """
    out: dict[str, set[str]] = {}
    for entry in pilot:
        if entry.get("source_key") == "hanoi_tb729":
            continue
        groups: set[str] = set()
        for kind, name in WARD_MENTION_RE.findall(entry["text"]):
            key = tone_key(f"{kind} {name}")
            if key in new_codes:
                groups.add(ward_group_id(new_codes[key]))
            else:
                groups.update(ward_group_id(code) for code in old_to_new.get(key, ()))
        out[entry["sample_id"]] = groups
    return out


# ---------------------------------------------------------------------------
# Duplicates and site groups
# ---------------------------------------------------------------------------

class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, item: str) -> str:
        self.parent.setdefault(item, item)
        root = item
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[item] != root:
            self.parent[item], item = root, self.parent[item]
        return root

    def union(self, left: str, right: str) -> None:
        a, b = self.find(left), self.find(right)
        if a != b:
            # Smallest id becomes the root so the final group name is deterministic.
            self.parent[max(a, b)] = min(a, b)


def match_type(left: str, right: str, threshold: float = NEAR_DUP_THRESHOLD) -> tuple[str, float] | None:
    if left == right:
        return MATCH_EXACT, 1.0
    if normalize_for_overlap(left) == normalize_for_overlap(right):
        return MATCH_NORMALIZED, 1.0
    a, b = near_dup_key(left), near_dup_key(right)
    # A large length gap cannot meet the threshold (same pruning as scripts/18).
    if abs(len(a) - len(b)) > max(len(a), len(b)) * (1.0 - threshold):
        return None
    matcher = SequenceMatcher(None, a, b)
    if matcher.real_quick_ratio() < threshold or matcher.quick_ratio() < threshold:
        return None
    ratio = matcher.ratio()
    return (MATCH_NEAR, round(ratio, 4)) if ratio >= threshold else None


@dataclass
class ExternalText:
    """A text outside the pool: a non-TB729 pilot sample or a Sprint 3 corpus sample."""
    sample_id: str
    scope: str            # PILOT_EXTERNAL, S3_TRAIN, S3_DEV, S3_TEST
    text: str
    ward_groups: frozenset = frozenset()


def dedupe(samples: list[Sample], externals: list[ExternalText]) -> tuple[list[dict], UnionFind]:
    """Find every duplicate pair and decide it with the predeclared rules; mutate roles/flags in place.

    Inside the pool:   same ward group -> MERGE_GROUP (no-op); different document (Hanoi vs TP.HCM) -> KEEP_SEPARATE
                       (two provinces cannot share a building); otherwise MERGE_GROUP (conservative).
                       Exact/normalized duplicates also exclude the later sample (pilot first, then source order).
    Against pilot:     MERGE_GROUP into the pilot site (flag PILOT_SITE); exact/normalized also exclude the sample.
    Against Sprint 3:  any match with test -> EXCLUDE_SAMPLE (role EXCLUDED_S3_TEST);
                       exact/normalized with train/dev -> EXCLUDE_SAMPLE (duplicate training text);
                       near with train/dev -> FLAG_NOT_HOLDOUT (kept, never holdout, never repeat).
    """
    union = UnionFind()
    for sample in samples:
        union.find(sample.ward_group)
    decisions: list[dict] = []

    def record(scope, left, right, kind, ratio, left_group, right_group, decision, reason):
        decisions.append({
            "pair_id": f"d{len(decisions) + 1:05d}", "scope": scope, "left_id": left, "right_id": right,
            "match_type": kind, "similarity": f"{ratio:.4f}", "left_site_group": left_group,
            "right_site_group": right_group, "decision": decision, "reason": reason, "reviewed_by": REVIEWER,
        })

    # Canonical order for duplicate exclusion: pilot samples first, then source order.
    ordered = sorted(range(len(samples)), key=lambda i: (samples[i].role != ROLE_PILOT, i))
    for pos, i in enumerate(ordered):
        for j in ordered[pos + 1:]:
            left, right = samples[i], samples[j]
            found = match_type(left.text, right.text)
            if found is None:
                continue
            kind, ratio = found
            if left.ward_group == right.ward_group:
                decision, reason = DECISION_MERGE, "SAME_WARD_GROUP"
            elif left.document_group != right.document_group:
                decision, reason = DECISION_KEEP, "DIFFERENT_DOCUMENT_PROVINCE"
            else:
                decision, reason = DECISION_MERGE, f"CONSERVATIVE_SAME_PROVINCE_{kind}"
                union.union(left.ward_group, right.ward_group)
            if kind in (MATCH_EXACT, MATCH_NORMALIZED) and right.role == ROLE_TRACK:
                right.role = ROLE_EXCLUDED_INTERNAL
                right.flags.append(f"DUP_OF={left.sample_id}")
                reason += ";LATER_DUPLICATE_EXCLUDED"
            record("INTERNAL", left.sample_id, right.sample_id, kind, ratio, left.ward_group, right.ward_group,
                   decision, reason)

    for ext in externals:
        for sample in samples:
            found = match_type(sample.text, ext.text)
            if found is None:
                continue
            kind, ratio = found
            if ext.scope == "PILOT_EXTERNAL":
                sample.flags.append(FLAG_PILOT_SITE)
                for group in ext.ward_groups:
                    union.union(sample.ward_group, group)
                reason = f"PILOT_{kind}"
                if kind in (MATCH_EXACT, MATCH_NORMALIZED) and sample.role == ROLE_TRACK:
                    sample.role = ROLE_EXCLUDED_INTERNAL
                    sample.flags.append(f"DUP_OF={ext.sample_id}")
                    reason += ";DUPLICATE_OF_PILOT_EXCLUDED"
                record(ext.scope, sample.sample_id, ext.sample_id, kind, ratio, sample.ward_group,
                       "|".join(sorted(ext.ward_groups)), DECISION_MERGE, reason)
            elif ext.scope == "S3_TEST":
                if sample.role != ROLE_PILOT:
                    sample.role = ROLE_EXCLUDED_S3_TEST
                record(ext.scope, sample.sample_id, ext.sample_id, kind, ratio, sample.ward_group, "",
                       DECISION_EXCLUDE, f"S3_TEST_{kind}")
            elif kind in (MATCH_EXACT, MATCH_NORMALIZED):
                if sample.role == ROLE_TRACK:
                    sample.role = ROLE_EXCLUDED_S3_TRAIN_DEV
                record(ext.scope, sample.sample_id, ext.sample_id, kind, ratio, sample.ward_group, "",
                       DECISION_EXCLUDE, f"{ext.scope}_{kind}")
            else:
                sample.flags.append(FLAG_S3_NEAR_TRAIN_DEV)
                record(ext.scope, sample.sample_id, ext.sample_id, kind, ratio, sample.ward_group, "",
                       DECISION_FLAG, f"{ext.scope}_NEAR")
    return decisions, union


def assign_site_groups(samples: list[Sample], union: UnionFind, pilot_groups: set[str]) -> None:
    """Final site group = union-find root of the ward group; every sample of a pilot site gets PILOT_SITE."""
    pilot_roots = {union.find(group) for group in pilot_groups}
    pilot_roots.update(union.find(s.ward_group) for s in samples if s.role == ROLE_PILOT or FLAG_PILOT_SITE in s.flags)
    for sample in samples:
        sample.site_group = union.find(sample.ward_group)
        if sample.site_group in pilot_roots and sample.role != ROLE_PILOT:
            sample.flags.append(FLAG_PILOT_SITE)


# ---------------------------------------------------------------------------
# Repeat set and track order
# ---------------------------------------------------------------------------

def stratum_of(sample: Sample) -> str:
    return f"{sample.document_group}|{sample.part}|{'HARD' if sample.hard else 'PLAIN'}"


def repeat_eligible(sample: Sample, blocked_sites: set[str]) -> bool:
    return (sample.role == ROLE_TRACK and sample.site_group not in blocked_sites
            and FLAG_PILOT_SITE not in sample.flags and FLAG_S3_NEAR_TRAIN_DEV not in sample.flags)


def allocate(sizes: dict[str, int], total: int) -> dict[str, int]:
    """Largest remainder, proportional to stratum size, at least one per non-empty stratum (no easy-only set)."""
    strata = sorted(k for k, v in sizes.items() if v > 0)
    if not strata or total <= 0:
        return {k: 0 for k in sizes}
    base = {k: 1 for k in strata} if total >= len(strata) else {k: 0 for k in strata}
    left = total - sum(base.values())
    pool = sum(sizes[k] - base[k] for k in strata)
    quotas = {k: (sizes[k] - base[k]) * left / pool if pool else 0.0 for k in strata}
    alloc = {k: base[k] + min(sizes[k] - base[k], math.floor(quotas[k])) for k in strata}
    order = sorted(strata, key=lambda k: (-(quotas[k] - math.floor(quotas[k])), k))
    while sum(alloc.values()) < min(total, sum(sizes[k] for k in strata)):
        progressed = False
        for k in order:
            if sum(alloc.values()) >= total:
                break
            if alloc[k] < sizes[k]:
                alloc[k] += 1
                progressed = True
        if not progressed:
            break
    return {k: alloc.get(k, 0) for k in sizes}


def select_repeat(samples: list[Sample], size: int = REPEAT_SIZE, seed: int = SEED) -> tuple[list[Sample], dict]:
    """Stratified repeat set; documents get an equal share, strata inside a document are proportional."""
    pilot_sites = {s.site_group for s in samples if s.role == ROLE_PILOT or FLAG_PILOT_SITE in s.flags}
    eligible = [s for s in samples if repeat_eligible(s, pilot_sites)]
    by_stratum: dict[str, list[Sample]] = {}
    for sample in eligible:
        by_stratum.setdefault(stratum_of(sample), []).append(sample)
    docs = [d for d in DOCUMENT_ORDER if any(s.document_group == d for s in eligible)]
    shares: dict[str, int] = {}
    if docs:
        # Equal share per document group (two documents), capped by what each document can offer.
        even = {d: size // len(docs) + (1 if i < size % len(docs) else 0) for i, d in enumerate(docs)}
        shares = {d: min(even[d], sum(1 for s in eligible if s.document_group == d)) for d in docs}
    allocation: dict[str, int] = {}
    for doc in docs:
        sizes = {k: len(v) for k, v in by_stratum.items() if k.startswith(doc + "|")}
        allocation.update(allocate(sizes, shares[doc]))

    rng = random.Random(seed)
    site_count: dict[str, int] = {}
    used_rows: set[str] = set()
    chosen: list[Sample] = []
    selected: dict[str, int] = {k: 0 for k in by_stratum}
    shuffled: dict[str, list[Sample]] = {}
    for key in sorted(by_stratum):
        items = sorted(by_stratum[key], key=lambda s: s.sample_id)
        rng.shuffle(items)
        shuffled[key] = items

    def admissible(sample: Sample) -> bool:
        return (site_count.get(sample.site_group, 0) < MAX_REPEAT_PER_SITE and sample.source_row_id not in used_rows
                and sample not in chosen)

    def take(sample: Sample, key: str) -> None:
        chosen.append(sample)
        site_count[sample.site_group] = site_count.get(sample.site_group, 0) + 1
        used_rows.add(sample.source_row_id)
        selected[key] += 1

    for key in sorted(shuffled):
        for sample in shuffled[key]:
            if selected[key] >= allocation.get(key, 0):
                break
            if admissible(sample):
                take(sample, key)
    # Second pass only if a stratum could not be filled under the site/row caps: fill inside the same document.
    for doc in docs:
        want = shares[doc] - sum(selected[k] for k in selected if k.startswith(doc + "|"))
        for key in sorted(k for k in shuffled if k.startswith(doc + "|")):
            for sample in shuffled[key]:
                if want <= 0:
                    break
                if admissible(sample):
                    take(sample, key)
                    want -= 1
    for sample in chosen:
        sample.role = ROLE_REPEAT
    repeat_sites = {s.site_group for s in chosen}
    for sample in samples:
        if sample.site_group in repeat_sites and sample.role == ROLE_TRACK:
            sample.flags.append(FLAG_REPEAT_SITE)
    strata = {key: {"eligible": len(by_stratum[key]), "allocated": allocation.get(key, 0), "selected": selected[key],
                    "inclusion_probability": round(selected[key] / len(by_stratum[key]), 4)}
              for key in sorted(by_stratum)}
    return chosen, {"eligible_samples": len(eligible), "document_shares": shares, "strata": strata}


def display_order(chosen: list[Sample], seed: int = SEED) -> list[tuple[str, Sample]]:
    """Round-1 display ids: positions after a seed-42 shuffle, so the id says nothing about stratum or source."""
    items = sorted(chosen, key=lambda s: s.sample_id)
    random.Random(seed).shuffle(items)
    return [(f"r1_{i + 1:02d}", sample) for i, sample in enumerate(items)]


def order_track(samples: list[Sample], seed: int = SEED) -> None:
    """priority_rank for every TRACK sample: site groups shuffled (seed 42) per document, documents interleaved."""
    rng = random.Random(seed)
    queues = []
    for doc in DOCUMENT_ORDER:
        groups: dict[str, list[Sample]] = {}
        for sample in samples:
            if sample.role == ROLE_TRACK and sample.document_group == doc:
                groups.setdefault(sample.site_group, []).append(sample)
        keys = sorted(groups)
        rng.shuffle(keys)
        queues.append([sorted(groups[k], key=lambda s: s.sample_id) for k in keys])
    rank = 0
    for position in range(max((len(q) for q in queues), default=0)):
        for queue in queues:
            if position < len(queue):
                for sample in queue[position]:
                    rank += 1
                    sample.priority_rank = str(rank)


def freeze(tb729_rows: list[dict], tb243_rows: list[dict], pilot: list[dict], hcm_new_codes: dict[str, str],
           hcm_old_to_new: dict[str, set[str]], corpus: dict[str, list[dict]]) -> dict:
    """Whole G2-4a pipeline on in-memory inputs; returns the output tables and counts."""
    samples = build_tb729_samples(tb729_rows) + build_tb243_samples(tb243_rows, hcm_new_codes)
    errors = check_pilot_alignment(samples, pilot)
    if errors:
        raise PoolError("; ".join(errors))
    for sample in samples:
        if sample.pilot_sample_id:
            sample.role = ROLE_PILOT
    ids = [s.sample_id for s in samples]
    if len(ids) != len(set(ids)):
        raise PoolError("duplicate sample_id")

    pilot_mentions = pilot_ward_groups(pilot, hcm_new_codes, hcm_old_to_new)
    externals = [ExternalText(sid, "PILOT_EXTERNAL", next(e["text"] for e in pilot if e["sample_id"] == sid),
                              frozenset(groups)) for sid, groups in sorted(pilot_mentions.items())]
    for split in ("train", "dev", "test"):
        externals += [ExternalText(str(r["sample_id"]), f"S3_{split.upper()}", str(r["text"]))
                      for r in corpus.get(split, [])]
    decisions, union = dedupe(samples, externals)
    pilot_groups = set().union(*pilot_mentions.values()) if pilot_mentions else set()
    assign_site_groups(samples, union, pilot_groups)

    chosen, repeat_info = select_repeat(samples)
    shown = display_order(chosen)
    order_track(samples)

    strata = repeat_info["strata"]
    mapping = [{
        "display_id": did, "sample_id": s.sample_id, "document_group": s.document_group, "site_group": s.site_group,
        "part": s.part, "stratum": stratum_of(s), "stratum_eligible": strata[stratum_of(s)]["eligible"],
        "stratum_allocated": strata[stratum_of(s)]["allocated"], "stratum_selected": strata[stratum_of(s)]["selected"],
        "inclusion_probability": f"{strata[stratum_of(s)]['inclusion_probability']:.4f}",
    } for did, s in shown]
    repeat_rows = [{"display_order": i + 1, "display_id": did, "text": s.text} for i, (did, s) in enumerate(shown)]
    return {
        "samples": samples, "sample_rows": [s.row() for s in samples], "dedupe_rows": decisions,
        "repeat_rows": repeat_rows, "mapping_rows": mapping, "repeat_info": repeat_info,
        "pilot_mentions": {k: sorted(v) for k, v in pilot_mentions.items()},
        "counts": count_pool(samples, decisions),
    }


def count_pool(samples: list[Sample], decisions: list[dict]) -> dict:
    def tally(items: list[Sample]) -> dict:
        return {"samples": len(items), "site_groups": len({s.site_group for s in items}),
                "document_groups": len({s.document_group for s in items})}

    by_role = {role: tally([s for s in samples if s.role == role]) for role in ROLES}
    by_doc_role = {f"{doc}|{role}": len([s for s in samples if s.document_group == doc and s.role == role])
                   for doc in DOCUMENT_ORDER for role in ROLES}
    by_part = {f"{doc}|{part}": len([s for s in samples if s.document_group == doc and s.part == part])
               for doc in DOCUMENT_ORDER for part in (PART_NEW, PART_OLD, PART_SINGLE)}
    quanhuyen = {role: len([s for s in samples if s.role == role and FLAG_QUANHUYEN_SURFACE in s.flags])
                 for role in ROLES}
    decision_counts: dict[str, int] = {}
    for row in decisions:
        key = f"{row['scope']}|{row['match_type']}|{row['decision']}"
        decision_counts[key] = decision_counts.get(key, 0) + 1
    ward_groups = len({s.ward_group for s in samples})
    site_groups = len({s.site_group for s in samples})
    return {
        "samples_total": len(samples), "by_role": by_role, "by_document_and_role": by_doc_role,
        "by_document_and_part": by_part, "ward_groups_before_merge": ward_groups,
        "site_groups_after_merge": site_groups, "document_groups": len({s.document_group for s in samples}),
        "quanhuyen_surface_old_parts_by_role": quanhuyen,
        "quanhuyen_surface_note": "surface feature of TB729 old parts (regex quận|huyện|thị xã), NOT a T1 label",
        "pilot_site_samples_non_pilot": len([s for s in samples if FLAG_PILOT_SITE in s.flags and s.role != ROLE_PILOT]),
        "repeat_site_track_samples": len([s for s in samples if FLAG_REPEAT_SITE in s.flags]),
        "dedupe_decisions": dict(sorted(decision_counts.items())),
        "unresolved_s3_overlap": unresolved_s3_overlap(samples, decisions),
    }


def unresolved_s3_overlap(samples: list[Sample], decisions: list[dict]) -> int:
    """Sprint 3 pairs whose sample still sits in an annotatable role against its decision (must be 0)."""
    by_id = {s.sample_id: s for s in samples}
    bad = 0
    for row in decisions:
        if not row["scope"].startswith("S3_"):
            continue
        sample = by_id[row["left_id"]]
        if row["decision"] == DECISION_EXCLUDE and sample.role in (ROLE_TRACK, ROLE_REPEAT):
            bad += 1
        elif row["decision"] == DECISION_FLAG and (sample.role == ROLE_REPEAT
                                                   or FLAG_S3_NEAR_TRAIN_DEV not in sample.flags):
            bad += 1
    return bad
