"""C1 Vietcombank: label-free preparation, frozen answers, and one-time scoring."""
from __future__ import annotations

import argparse
import dataclasses
import importlib
import random
import time
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from src.evaluation import t2_external_bank as K
from src.evaluation import t2_external_tb729 as X
from src.evaluation.t2_lookup import T2Table

BASE = REPO / "data/interim/annotation/sprint04/c1_rural_s4_v1"
GAZETTEER = REPO / "data/processed/gazetteer/s3_v2"
TRANSCRIPTION_SHA_PREFIX = "315260c9"
COLUMNS = ["row_id", "source", "page", "stt", "unit_name", "old_text", "new_text", "extraction_method"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(value: str) -> str:
    return " ".join(value.split())


def prepare_candidates(base: Path = BASE) -> dict:
    target = base / "candidates.csv"
    if target.exists():
        raise FileExistsError(f"REFUSED: {target} already exists")
    transcription = base / "vcb_transcription.csv"
    digest = sha256(transcription)
    if not digest.startswith(TRANSCRIPTION_SHA_PREFIX):
        raise ValueError("transcription SHA-256 prefix mismatch")
    with transcription.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = set(COLUMNS) - {"row_id", "extraction_method"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("missing transcription columns")
        rows = []
        for index, row in enumerate(reader, 1):
            page = int(row["page"])
            if not 1 <= page <= 28:
                raise ValueError("page outside declared 28 pages")
            rows.append({
                "row_id": f"vcb_p{page:02d}_r{index:03d}",
                "source": "VCB_VIETCOMBANK", "page": page,
                **{key: clean(row[key]) for key in ("stt", "unit_name", "old_text", "new_text")},
                "extraction_method": "AI_VISUAL_TRANSCRIPTION",
            })
    # Exclusive creation protects the frozen transcription-derived artifact.
    with target.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return {"total_rows": len(rows), "transcription_sha256": digest,
            "candidates_sha256": sha256(target)}


def read_new_texts(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(path)
    # Project at the CSV reader: no old-side values enter the counting stage.
    return pd.read_csv(path, encoding="utf-8-sig", usecols=["new_text"],
                       dtype=str, keep_default_na=False)["new_text"].tolist()


def match_edges(table: T2Table, parsed: K.Parsed) -> list:
    if parsed.status != "OK":
        return []
    # Same new-side N2/tone matching as A19/A24, without inference or gold parsing.
    for province in X.tone_variants(parsed.province):
        for ward in X.tone_variants(parsed.ward):
            edges, _ = table.match_new("N2", province, ward)
            if edges:
                return edges
    return []


def count_new_texts(texts: list[str], table: T2Table) -> dict:
    counts = Counter(total_rows=len(texts))
    statuses, kinds, estimate_kinds = Counter(), Counter(), Counter()
    provinces, clusters, matched_clusters, estimate_clusters = set(), set(), set(), set()
    for index, text in enumerate(texts):
        parsed = K.parse_address(text, old=False)
        statuses[parsed.status] += 1
        edges = match_edges(table, parsed)
        candidate_count = len({edge.old_entity_id for edge in edges})
        ward_type = next((kind for kind in ("xã", "phường", "đặc khu")
                          if parsed.ward.lower().startswith(kind + " ")), "unknown")
        kinds[ward_type] += 1
        has_street = bool(parsed.street)
        counts["with_street" if has_street else "without_street"] += 1
        counts["parsed_new_ward"] += int(bool(parsed.ward))
        counts["new_ward_not_in_table"] += int(bool(parsed.ward) and not edges)
        counts["single_candidate"] += int(candidate_count == 1)
        counts["matched_new_ward"] += int(bool(edges))
        # New ward code defines clusters, as in A24; unmatched rows stay singleton.
        codes = {edge.new_ward_code for edge in edges}
        cluster = next(iter(codes)) if len(codes) == 1 and "" not in codes else f"NO_CODE:{index}"
        clusters.add(cluster)
        if edges:
            matched_clusters.add(cluster)
            provinces.update(edge.new_key[0] for edge in edges)
        # Upper estimate only: gold, SAME_SITE and overlap filters remain pending.
        if candidate_count >= 2:
            counts["estimated_main_upper_bound"] += 1
            estimate_kinds[ward_type] += 1
            estimate_clusters.add(cluster)
            counts["estimated_main_with_street" if has_street else "estimated_main_without_street"] += 1
    keys = ("total_rows", "parsed_new_ward", "new_ward_not_in_table", "single_candidate",
            "matched_new_ward", "with_street", "without_street", "estimated_main_upper_bound",
            "estimated_main_with_street", "estimated_main_without_street")
    return {**{key: counts[key] for key in keys},
            "new_unit_types": {kind: kinds[kind] for kind in ("xã", "phường", "đặc khu", "unknown")},
            "estimated_main_unit_types": {kind: estimate_kinds[kind] for kind in ("xã", "phường", "đặc khu", "unknown")},
            "parse_status_counts": dict(sorted(statuses.items())),
            "new_provinces_matched": len(provinces), "clusters_all_rows": len(clusters),
            "clusters_matched": len(matched_clusters), "estimated_main_clusters": len(estimate_clusters)}


def label_free_counts(base: Path = BASE, gazetteer: Path = GAZETTEER) -> dict:
    target = base / "label_free_counts.json"
    if target.exists():
        raise FileExistsError(f"REFUSED: {target} already exists")
    texts = read_new_texts(base / "candidates.csv")
    table = T2Table.load(gazetteer)
    report = count_new_texts(texts, table)
    report["administrative_source_sha256"] = table.source_hashes
    report["estimate_note"] = "Upper bound before gold, SAME_SITE and overlap filters; new_text only; no T2 systems run."
    with target.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return report



CANDIDATES_SHA = "20958714cc50bcd69e2cd5c888f6368d42ad7f912737f32db03f654e72301e9f"
A24_MANIFEST = REPO / "data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2/run_manifest.json"
C1_STREETS = Path("data/interim/osm/c1_vcb_streets_s4_v1")
SYSTEMS = ("PRIMARY", "REF-A18", "DEFAULT-MAIN")


def require_new(paths: list[Path]) -> None:
    for path in paths:
        if path.exists():
            raise FileExistsError(f"REFUSED: {path} already exists")


def write_json_new(path: Path, value: dict) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def read_inference_rows(path: Path) -> list[dict]:
    # Projection excludes old_text before any C1 inference operation.
    rows = pd.read_csv(path, usecols=["row_id", "new_text"], dtype=str,
                       encoding="utf-8-sig", keep_default_na=False).to_dict("records")
    if len({r["row_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate row_id")
    return rows


def select_check_rows(rows: list[dict]) -> list[dict]:
    hit = {r["row_id"] for r in rows if any(
        o["answered"] or o["set_size"] for o in r["systems"].values())}
    rest = sorted(r["row_id"] for r in rows if r["row_id"] not in hit)
    extra = set(random.Random(20261116).sample(rest, min(20, len(rest))))
    return [{"row_id": rid, "why": "SINGLE_OR_SET_ANSWER_BY_DECLARED_SYSTEM" if rid in hit else "RANDOM_OTHER"}
            for rid in sorted(hit | extra)]


def outcome_counts(rows: list[dict]) -> dict:
    result = {}
    for name in SYSTEMS:
        values = [r["systems"][name] for r in rows]
        result[name] = {
            "single": sum(o["answered"] for o in values),
            "single_by_source": dict(Counter(o["source"] for o in values if o["answered"])),
            "set_ge2": sum(o["set_size"] >= 2 for o in values),
            "set1": sum(o["set_size"] == 1 for o in values),
            "abstain": sum(not o["answered"] and not o["set_size"] for o in values),
        }
    return result


def recompute_answers(base: Path, frozen: dict, resamples: int = 10_000):
    """Rebuild the exact label-free stage without reading or writing C1 gold."""
    s24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    if frozen["systems"]["PRIMARY"]["tau"] != 0.15:
        raise ValueError("unexpected A24 tau")

    class C1Run(s24.Bank3RunA24):
        def load_tb729(self):
            load_c1_inputs(self, s24, base)

    args = argparse.Namespace(out_dir=base / "unused_no_scoring", resamples=resamples,
                              answers_only=True, layers_only=False, system_set="a17")
    runner = C1Run(args)
    # Reuse the A24 preparation unchanged, replacing only frozen config and output location.
    original_freeze, original_streets = s24.freeze_dev_parameters, s24.STREETS_INTERIM
    old_s95_streets = s24.S95.STREETS_INTERIM
    try:
        s24.freeze_dev_parameters = lambda: frozen
        s24.STREETS_INTERIM = C1_STREETS
        streets, places = runner.prepare_reserve()
    finally:
        s24.freeze_dev_parameters = original_freeze
        s24.STREETS_INTERIM = original_streets
        s24.S95.STREETS_INTERIM = old_s95_streets
    rows = []
    for i, row in enumerate(runner.tb):
        outcomes = {}
        for name in SYSTEMS[:2]:
            cfg = frozen["systems"][name]
            variant = runner.poly_variants[cfg["polygons"]]
            o = s24.resolve_row_without_gold(
                variant["layers"][s24.MAIN_LEAK][i], runner.cands[i][0],
                runner.no_street_eligible[i], runner.b1[i], runner.b1_block[i],
                variant["places"][i], cfg)
            outcomes[name] = {k: o[k] for k in ("answered", "answer_cid", "set_cids", "set_size", "source")}
            outcomes[name].update(key=o["key"], set_keys=o["set_keys"])
        cands, reason = runner.cands[i]
        lookup = runner.ax.base.L.apply_selection_rule(
            runner.ax.base.L.DEFAULT_MAIN, list(cands), reason, {})
        ans = lookup.answer
        outcomes["DEFAULT-MAIN"] = dict(answered=int(ans is not None),
            answer_cid=ans.cid if ans else "", set_cids=[], set_size=0,
            source="DEFAULT-MAIN" if ans else lookup.reason,
            key=ans.key if ans else None, set_keys=[])
        for o in outcomes.values():
            o["kind"] = "SINGLE" if o["answered"] else "SET" if o["set_size"] else "ABSTAIN"
        rows.append({"row_id": row["row_id"], "systems": outcomes})
    return runner, rows, streets, places


def answers_only(base: Path = BASE) -> dict:
    outcomes_path = base / "frozen_outcomes_without_gold.json"
    counts_path = base / "label_free_counts_systems.json"
    require_new([outcomes_path, counts_path])
    if sha256(base / "candidates.csv") != CANDIDATES_SHA:
        raise ValueError("candidates SHA-256 mismatch")
    frozen = json.loads(A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]
    runner, rows, streets, places = recompute_answers(base, frozen)
    s24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    report = dict(rows=len(rows), systems=outcome_counts(rows),
        candidates_sha256=sha256(base / "candidates.csv"),
        a24_manifest_sha256=sha256(A24_MANIFEST), streets=streets,
        new_ward_count=len({c for c in runner.codes if c}),
        elapsed_seconds=round(time.time()-runner.t0, 2), stage="ANSWERS_FROZEN_NO_GOLD")
    write_json_new(outcomes_path, dict(rows=rows, dev_frozen=frozen,
        candidates_sha256=report["candidates_sha256"],
        a24_manifest_sha256=report["a24_manifest_sha256"], leak_filter=s24.MAIN_LEAK))
    report["frozen_outcomes_sha256"] = sha256(outcomes_path)
    write_json_new(counts_path, report)
    return report


def load_c1_inputs(self, s24, base):
    table = self.ax.base.table
    rows = read_inference_rows(base / "candidates.csv")
    self.tb = rows
    self.queries, self.parsed_new = [], []
    rewritten = []
    for r in rows:
        q, p = K.new_query(r["new_text"])
        if q.street:
            street, status = s24.F.resolve_street(q.street, self.uni)
            self.a17_log[f"c1_street_{status}"] += 1
            if status == "REWRITE":
                rewritten.append((q.house, street))
                q = dataclasses.replace(q, street=street)
        self.queries.append(q)
        self.parsed_new.append(p)
    self.cands, self.ward_used, self.codes = [], [], []
    for i, q in enumerate(self.queries):
        cands, reason, ward, province, code = s24.S104.match_new_a19(table, q)
        if not reason and province != q.province:
            self.queries[i] = dataclasses.replace(q, province=province)
        self.cands.append((tuple(cands), reason))
        self.ward_used.append(ward)
        self.codes.append(code)
    self.clusters = [c or f"NO_CODE:{r['row_id']}" for c, r in zip(self.codes, rows)]
    # No old-side leak keys are available at this stage; A24's new-side exclusion is retained.
    texts, pairs = K.leak_sets([r["new_text"] for r in rows], [], self.parsed_new)
    pairs = set(pairs) | {(s24.normalize_for_overlap(h), s24.street_key(st)) for h, st in rewritten if h}
    self.leak_texts, self.leak_pairs = texts, pairs
    self.indexes = {
        "L1-TB": s24.S95.R.build_reverse_street_index(table, self.ax.base.snapshot, set(), texts, None),
        "L2-TB": s24.S95.R.build_reverse_street_index(table, self.ax.base.snapshot, set(), texts, pairs)}
    self.b1, self.b1_block, self.no_street_eligible = [], [], []
    for q, p, (cands, reason) in zip(self.queries, self.parsed_new, self.cands):
        eligible = q.kind == K.KIND_NO_STREET and not reason and len(cands) >= 2
        self.no_street_eligible.append(eligible)
        names = {c.key: s24.B1_PREFIX.sub("", c.key[2]) for c in cands} if eligible else {}
        self.b1.append(s24.PS.name_in_text(p.head, names) if eligible else None)
        self.b1_block.append(s24.BG.guarded_name_in_text(p.head, names, s24.BG.MODE_BLOCK) if eligible else None)


PDF_PATH = REPO / "data/raw/c1_rural_s4_v1/C1-BANK/VCB-QD2221/source.pdf"



def gold_check_template():
    # Windows has an unrelated installed package named scripts; load the repo file explicitly.
    import importlib.util
    spec = importlib.util.spec_from_file_location("dacn_bank_gold_check", REPO / "scripts/100_prepare_bank_gold_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def blind_html(cards: list[str], count: int, key: str) -> str:
    s100 = gold_check_template()
    template = s100.PAGE.replace("A15", "C1")
    template = template.replace('function rot(id,d)',
        'function setc(id,t){{st[id]=st[id]||{{}};st[id].c=t;save();}} function rot(id,d)')
    template = template.replace('[["row_id","ket_qua","ghi_chu"]]',
                                '[["row_id","verdict","corrected_text","note"]]')
    template = template.replace('rows.push([e.id,r.v||"",(r.n||"").replace(/"/g,\'""\')]);',
        'rows.push([e.id,r.v||"",(r.c||"").replace(/"/g,\'""\'),(r.n||"").replace(/"/g,\'""\')]);')
    template = template.replace('if(r.n){{const t=',
        'if(r.c){{const t=document.getElementById("c_"+id);if(t)t.value=r.c;}}if(r.n){{const t=')
    return template.format(n=count, cards="\n".join(cards), key=key,
                           fname="c1_gold_check_result.csv")


def render_blind_card(row: dict, gold: str, image: str, index: int) -> str:
    import html
    s100 = gold_check_template()
    rid = row["row_id"]
    card = s100.CARD.format(rid=rid, i=index, src=row["source"], page=row["page"],
        stt=html.escape(row["stt"]), unit=html.escape(row["unit_name"]), rot="", img=image,
        old=html.escape(row["old_text"]), new=html.escape(row["new_text"]),
        gold=html.escape(gold), neww="?")
    card = card.replace('<textarea id="n_',
        '<textarea id="c_' + rid + '" placeholder="B?n s?a (ghi r? c?t c?/m?i ho?c ??n v? c?)" '
        'oninput="setc(\'' + rid + '\',this.value)"></textarea><textarea id="n_', 1)
    return card


def deskew_row_bounds(page, expected: int):
    import fitz
    import numpy as np
    from PIL import Image
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
    image = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    best = None
    for angle_step in range(-20, 21):
        angle = angle_step / 20
        rotated = image.rotate(angle, fillcolor=255)
        pixels = np.asarray(rotated)
        score = (pixels[:, int(pix.width * .38):int(pix.width * .94)] < 150).mean(axis=1)
        ys = np.flatnonzero(score > .7)
        bands = []
        for y in ys:
            if not bands or y > bands[-1][-1] + 3:
                bands.append([int(y)])
            else:
                bands[-1].append(int(y))
        metric = float(sum(score[ys]))
        if best is None or metric > best[0]:
            best = (metric, angle, rotated, [sum(b)/len(b) for b in bands])
    _, angle, rotated, bounds = best
    # Each page has a header row. Refuse uncertain segmentation instead of guessing.
    if len(bounds) != expected + 2:
        raise ValueError(f"crop rule count {len(bounds)} differs from rows+2 {expected+2}")
    return rotated, bounds[1:], angle


def prepare_gold_check(base: Path = BASE) -> dict:
    s100 = gold_check_template()
    out = base / "gold_check_v1"
    check_path = base / "check_rows.csv"
    require_new([out, check_path])
    import fitz
    counts = json.loads((base / "label_free_counts_systems.json").read_text(encoding="utf-8"))
    frozen_path = base / "frozen_outcomes_without_gold.json"
    if sha256(frozen_path) != counts["frozen_outcomes_sha256"]:
        raise ValueError("frozen outcomes SHA mismatch")
    if sha256(base / "candidates.csv") != CANDIDATES_SHA:
        raise ValueError("candidates SHA mismatch")
    frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    check = select_check_rows(frozen["rows"])
    with check_path.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["row_id", "why"])
        writer.writeheader()
        writer.writerows(check)
    # Old text is first admitted here, after outcomes have been frozen and verified.
    candidates = s100.read_rows(base / "candidates.csv")
    table = T2Table.load(REPO / s100.GAZETTEER_DIR)
    rows_by_page = {}
    for row in candidates:
        rows_by_page.setdefault(int(row["page"]), []).append(row)
    check_ids = {r["row_id"] for r in check}
    (out / "img").mkdir(parents=True)
    cards, crops = [], []
    with fitz.open(PDF_PATH) as pdf:
        for page_no, page_rows in sorted(rows_by_page.items()):
            image, bounds, angle = deskew_row_bounds(pdf[page_no-1], len(page_rows))
            for index, row in enumerate(page_rows):
                if row["row_id"] not in check_ids:
                    continue
                name = f"img/{row['row_id']}.png"
                y0, y1 = max(0, int(bounds[index])-4), min(image.height, int(bounds[index+1])+5)
                image.crop((int(image.width*.055), y0, int(image.width*.96), y1)).save(out/name)
                gold, _ = K.parse_old_gold(table, row["old_text"])
                text = ", ".join(v for v in (gold.ward, gold.district, gold.province) if v)
                if gold.status != "RESOLVED":
                    text += f" ({gold.status})"
                cards.append(render_blind_card(row, text or "?", name, len(cards)+1))
                crops.append(dict(row_id=row["row_id"], page=page_no, angle=angle,
                                  y0=y0, y1=y1, sha256=sha256(out/name)))
    html_path = out / "review.html"
    html_path.write_text(blind_html(cards, len(check), f"c1_{sha256(check_path)[:16]}"), encoding="utf-8")
    manifest = dict(purpose="blind gold check; no system answers in HTML", rows=len(check),
        check_rows_by_reason=dict(Counter(r["why"] for r in check)),
        candidates_sha256=CANDIDATES_SHA, frozen_outcomes_sha256=sha256(frozen_path),
        check_rows_sha256=sha256(check_path), pdf_sha256=sha256(PDF_PATH),
        review_html_sha256=sha256(html_path), crops=crops,
        result_columns=["row_id", "verdict", "corrected_text", "note"])
    write_json_new(out/"manifest.json", manifest)
    return {k:v for k,v in manifest.items() if k != "crops"}

SCORE_OUT = REPO / "data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1"
SCORE_HASHES = {
    "candidates.csv": CANDIDATES_SHA,
    "frozen_outcomes_without_gold.json": "7b4bdaecb8d7031ad0d187a4eecafac7ef800133ddca61d9b5c603ad64052493",
    "check_rows.csv": "191e39170fbe73681192fdb01eaa5f6ee6ab08a8e3aafa5778e3eb0b7582ba75",
    "c1_gold_check_result.csv": "5987626171a3329af3ecd7de19cd2a13ee54af9632eeb10dee97e514be04dc35",
}
CI_SEED = 20261014
CI_RESAMPLES = 10_000


def verify_score_inputs(base: Path, out: Path) -> dict:
    # Check every immutable artifact before admitting old_text or the check result.
    require_new([out])
    hashes = {name: sha256(base / name) for name in SCORE_HASHES}
    for name, expected in SCORE_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"SHA-256 mismatch: {name}; stop before gold")
    return hashes


def verify_recomputed(stored: dict, rows: list[dict]) -> None:
    # JSON roundtrip treats tuple/list representations equally, but preserves order and all values.
    if stored["rows"] != json.loads(json.dumps(rows)):
        raise ValueError("RECOMPUTED LABEL-FREE OUTCOMES DIFFER FROM FROZEN: stop before gold")


def validate_score_check(base: Path, rows: list[dict], read_rows) -> set[str]:
    listed = read_rows(base / "check_rows.csv")
    if listed != select_check_rows(rows):
        raise ValueError("check list differs from frozen selection")
    results = read_rows(base / "c1_gold_check_result.csv")
    if len({r["row_id"] for r in results}) != len(results):
        raise ValueError("duplicate check result row_id")
    if {r["row_id"] for r in results} != {r["row_id"] for r in listed}:
        raise ValueError("check result does not cover the check list")
    if any(r["verdict"] not in ("DUNG", "KHONG_RO") or r["corrected_text"] for r in results):
        raise ValueError("pending/SAI/corrected check result: no corrections authorized for this run")
    return {r["row_id"] for r in results if r["verdict"] == "KHONG_RO"}


def used_sites_c1(s24, table) -> set:
    # Keep A24's exact site key and include every previously used external set.
    required = (s24.A15_CANDIDATES, s24.TB729_CANDIDATES, s24.A19_CANDIDATES, s24.CANDIDATES)
    for path in required:
        if not (REPO / path).is_file():
            raise FileNotFoundError(path)
    sites = s24.used_external_sites_a24(table)
    for row in read_inference_rows(REPO / s24.CANDIDATES):
        query, parsed = K.new_query(row["new_text"])
        _, reason, _, _, code = s24.S104.match_new_a19(table, query)
        if not reason and code and (parsed.house or parsed.street):
            sites.add((code, K.house_key(parsed.house), K.street_cmp_key(parsed.street)))
    return sites


def summarize_score(s24, runner, records: list[dict], system: str, subset: str) -> dict:
    metrics = s24.S108.metrics(records)
    single_ci = runner.ax.base.accepted_ci(records)
    set_ci = runner.ax.base.accepted_ci(s24.multi_set_ci_units(records)) if metrics["set_rows"] else {}
    return dict(system=system, subset=subset, rows=metrics["rows"],
        clusters=len({r["cluster"] for r in records}), answered=metrics["answered"],
        correct=metrics["correct"], silent_errors=metrics["errors"], coverage=metrics["coverage"],
        accepted_accuracy=metrics["accuracy"],
        accepted_ci_low=single_ci.get("accepted_accuracy_ci_low"),
        accepted_ci_high=single_ci.get("accepted_accuracy_ci_high"),
        clusters_with_answers=single_ci.get("clusters_with_answers"),
        set_rows=metrics["set_rows"], set_hits=metrics["set_hits"], set_hit_rate=metrics["set_hit_rate"],
        set_hit_ci_low=set_ci.get("accepted_accuracy_ci_low"),
        set_hit_ci_high=set_ci.get("accepted_accuracy_ci_high"), mean_set_size=metrics["mean_set_size"],
        set1_rows=metrics["set1_rows"], set1_hits=metrics["set1_hits"],
        informative_coverage=metrics["info_coverage"],
        informative_coverage_excl_set1=round((metrics["answered"] + metrics["set_rows"]) / len(records), 4) if records else None,
        informative_correct_rate=metrics["info_correct_rate"],
        power_flag="ADEQUATE" if metrics["answered"] >= 150 else "UNDERPOWERED")


def primary_plus_s1(records: list[dict]) -> list[dict]:
    result = []
    for record in records:
        row = dict(record)
        if row["set_size"] == 1:
            row.update(answered=1, correct=row["set_hit"], silent=1-row["set_hit"],
                       set_size=0, set_hit=0, set_cids=[])
        result.append(row)
    return result


def compare_score(s24, primary: list[dict], reference: list[dict], name: str) -> dict:
    if [r["row_id"] for r in primary] != [r["row_id"] for r in reference]:
        raise ValueError("paired comparison row mismatch")
    result = dict(system="PRIMARY", reference=name, rows=len(primary))
    fields = {"info_rows": lambda r: int(bool(r["answered"] or r["set_size"])),
              "answered": lambda r: r["answered"], "correct": lambda r: r["correct"],
              "errors": lambda r: r["silent"]}
    for field, get in fields.items():
        a, b = [get(r) for r in primary], [get(r) for r in reference]
        test = s24.P.cluster_sign_flip(a, b, [r["cluster"] for r in primary], seed=CI_SEED)
        result[f"delta_{field}"] = sum(a) - sum(b)
        result[f"p_{field}"] = test["p_value"]
    return result


def score_criteria(primary: dict, comparison: dict) -> list[dict]:
    adequate = primary["answered"] >= 150
    suffix = "" if adequate else " (UNDERPOWERED)"
    checks = [
        ("C1", primary["accepted_ci_low"] is not None and primary["accepted_ci_low"] >= .80,
         primary["accepted_accuracy"], primary["accepted_ci_low"], primary["accepted_ci_high"]),
        ("C2", primary["set_hit_rate"] is not None and primary["set_hit_rate"] >= .95
         and primary["set_hit_ci_low"] is not None and primary["set_hit_ci_low"] >= .90,
         primary["set_hit_rate"], primary["set_hit_ci_low"], primary["set_hit_ci_high"]),
        ("C3", primary["informative_coverage"] is not None and primary["informative_coverage"] >= .45,
         primary["informative_coverage"], None, None),
        ("C4", comparison["delta_info_rows"] > 0 and comparison["p_info_rows"] < .05
         and comparison["delta_correct"] >= 0
         and comparison["delta_errors"] <= .10 * comparison["delta_correct"],
         comparison["delta_info_rows"], None, None),
        ("C5", adequate, primary["answered"], None, None),
    ]
    rows = [dict(criterion=name, estimate=value, ci_low=low, ci_high=high,
                 verdict=("PASS" if passed else "FAIL") + (suffix if name in ("C1", "C4") else ""))
            for name, passed, value, low, high in checks]
    if not adequate:
        rows[-1]["verdict"] = "UNDERPOWERED"
    rows.append(dict(criterion="C3-S1", estimate=primary["informative_coverage_excl_set1"],
                     set1_rows=primary["set1_rows"], set1_hits=primary["set1_hits"], verdict="DESCRIPTIVE"))
    return rows


def score(base: Path = BASE, out: Path = SCORE_OUT) -> dict:
    from src.evaluation import t2_extra_metrics as extra
    s24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    hashes = verify_score_inputs(base, out)
    stored = json.loads((base / "frozen_outcomes_without_gold.json").read_text(encoding="utf-8"))
    frozen = json.loads(A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]
    if stored["dev_frozen"] != frozen or stored["a24_manifest_sha256"] != sha256(A24_MANIFEST):
        raise ValueError("A24 frozen parameters/manifest differ")
    # Scoring may read existing caches only; never rebuild outside the allowed output paths.
    for filename in ("streets.csv", "build_report.json"):
        if not (REPO / C1_STREETS / filename).is_file():
            raise FileNotFoundError(REPO / C1_STREETS / filename)
    runner, rows, streets, places = recompute_answers(base, frozen)
    verify_recomputed(stored, rows)
    excluded = validate_score_check(base, rows, s24.S99.read_rows)
    # Only after SHA and answer equality gates may old_text enter the A24 scorer.
    runner.tb = s24.S99.read_rows(base / "candidates.csv")
    for row, parsed in zip(runner.tb, runner.parsed_new):
        row["unit_type"] = next((kind for kind in ("xã", "phường", "đặc khu")
                                  if parsed.ward.lower().startswith(kind + " ")), "unknown")
    used = used_sites_c1(s24, runner.ax.base.table)
    runner.overlap_used = {i for i, parsed in enumerate(runner.parsed_new)
        if runner.codes[i] and (parsed.house or parsed.street)
        and (runner.codes[i], K.house_key(parsed.house), K.street_cmp_key(parsed.street)) in used}
    outcomes = {name: [row["systems"][name] for row in rows] for name in SYSTEMS}
    # The inherited scorer contains the unchanged A24 gold/filter/dedupe contract.
    original_leaks, original_systems = s24.LEAKS, s24.DECLARED_SYSTEMS
    try:
        s24.LEAKS, s24.DECLARED_SYSTEMS = (s24.MAIN_LEAK,), SYSTEMS
        scored = runner.score_all({s24.MAIN_LEAK: outcomes}, excluded)
    finally:
        s24.LEAKS, s24.DECLARED_SYSTEMS = original_leaks, original_systems
    records = {name: [scored[(s24.MAIN_LEAK, name)][i] for i in runner.scored] for name in SYSTEMS}
    records["PRIMARY+S1"] = primary_plus_s1(records["PRIMARY"])
    provinces = sorted({runner.queries[i].province for i in runner.scored})
    # Province names stay local. A representative new ward code identifies each province group publicly.
    province_codes = {province: min(runner.codes[i] for i in runner.scored
                                  if runner.queries[i].province == province) for province in provinces}
    subsets, source_rows, ambiguity, added, strata = [], [], [], [], []
    for name, recs in records.items():
        groups = {"main": recs}
        for kind in ("xã", "phường", "đặc khu", "unknown"):
            group = [r for r in recs if r["unit_type"] == kind]
            if group:
                groups[f"unit:{kind}"] = group
        for has_street in (True, False):
            groups["with_street" if has_street else "without_street"] = [r for r in recs
                if bool(runner.parsed_new[r["i"]].street) == has_street]
        for province, code in province_codes.items():
            group = [r for r in recs if runner.queries[r["i"]].province == province]
            if len(group) >= 30:
                groups[f"province_representative_ward:{code}"] = group
        for label, group in groups.items():
            if group:
                subsets.append(summarize_score(s24, runner, group, name, label))
        for source in sorted({r["source"] for r in recs if r["answered"] or r["set_size"]}):
            source_rows.append(summarize_score(s24, runner, [r for r in recs if r["source"] == source], name, source))
        extra_rows = []
        for r in recs:
            i = r["i"]
            outcome = outcomes["PRIMARY" if name == "PRIMARY+S1" else name][i]
            answer = {outcome["key"]} if outcome["answered"] else set(outcome["set_keys"])
            extra_rows.append(dict(cands={c.key for c in runner.cands[i][0]}, answer=answer,
                gold={runner.gold[i].key}, answered=r["answered"], correct=r["correct"],
                set_size=r["set_size"], default_correct=bool(scored[(s24.MAIN_LEAK, "DEFAULT-MAIN")][i]["correct"]),
                unit_type=r["unit_type"], street="with_street" if runner.parsed_new[i].street else "without_street",
                province_representative_ward=province_codes[runner.queries[i].province],
                candidate_count=len(runner.cands[i][0])))
        ambiguity.append(dict(system=name, **extra.summarize_ambiguity(extra_rows)))
        added.append(dict(system=name, **extra.value_added_vs_default(extra_rows)))
        for field in ("unit_type", "street", "province_representative_ward", "candidate_count"):
            strata.extend(dict(system=name, dimension=field, stratum=label, **values)
                          for label, values in extra.stratified(extra_rows, field).items())
    main_rows = [r for r in subsets if r["subset"] == "main"]
    compare = [compare_score(s24, records["PRIMARY"], records[name], name) for name in SYSTEMS[1:]]
    criteria = score_criteria(next(r for r in main_rows if r["system"] == "PRIMARY"), compare[0])
    filters = [dict(stage="raw", status="TOTAL", rows=len(rows))]
    filters += [dict(stage="gold", status=status, rows=count) for status, count in sorted(Counter(g.status for g in runner.gold).items())]
    filters += [dict(stage="filter", status=status, rows=count) for status, count in sorted(Counter(runner.filter_status).items())]
    filters += [dict(stage="post_filter", status=status, rows=count) for status, count in (
        ("KHONG_RO", len(excluded)), ("MAIN_BEFORE_DEDUPE", len(runner.pool_dup)),
        ("DUPLICATE_SITE_REMOVED", len(runner.pool_dup)-len(runner.scored)),
        ("MAIN", len(runner.scored)), ("CLUSTERS", len({runner.clusters[i] for i in runner.scored})),
        ("OVERLAP_ALL_RAW", len(runner.overlap_used)))]
    tables = dict(c1_main=main_rows, c1_criteria=criteria, c1_compare=compare,
                  c1_subsets=subsets, c1_by_source=source_rows, c1_gold_and_filters=filters,
                  c1_ambiguity=ambiguity, c1_value_added=added, c1_stratified=strata)
    inputs = {str((base / name).relative_to(REPO)): digest for name, digest in hashes.items()}
    dependencies = [A24_MANIFEST, REPO / s24.CANDIDATES, REPO / s24.A15_CANDIDATES,
        REPO / s24.TB729_CANDIDATES, REPO / s24.A19_CANDIDATES,
        REPO / C1_STREETS / "streets.csv", REPO / C1_STREETS / "build_report.json",
        REPO / s24.PLACES_PKL, REPO / s24.GADM_V6 / "old_wards.csv",
        REPO / s24.GADM_V4 / "old_wards.csv", REPO / s24.GS.P1_RUN / "tables/polygon_quality_units.csv"]
    base_module = importlib.import_module(runner.ax.base.__class__.__module__)
    dependencies += [REPO / base_module.OSM_OLD_SNAPSHOT]
    dependencies += [REPO / base_module.GAZETTEER_DIR / filename for filename in runner.ax.base.table.source_hashes]
    inputs.update({str(path.relative_to(REPO)): s24.RR.sha256_file(path) for path in dependencies})
    sources = set(s24.SOURCE_FILES) | {"scripts/118_run_t2_c1_vcb.py", "src/evaluation/t2_extra_metrics.py",
        "src/evaluation/t2_transfer_posthoc.py", "tests/test_t2_c1_vcb.py"}
    # Include transitive local Python modules used by the frozen inference/scoring stack.
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(REPO) and path.suffix == ".py":
                sources.add(path.relative_to(REPO).as_posix())
    manifest = dict(stage="completed", package="C1 Vietcombank, one-time external evaluation",
        created_at=s24.RR.now_iso(), input_sha256=inputs,
        source_sha256={path: sha256(REPO / path) for path in sorted(sources)},
        dev_frozen=frozen, systems_declared=list(SYSTEMS), descriptive_system="PRIMARY+S1",
        parameters=dict(bootstrap_resamples=CI_RESAMPLES, ci_seed=CI_SEED,
            cluster="new_ward_code", leak_filter=s24.MAIN_LEAK,
            sign_flip_resamples=100_000, sign_flip_seed=CI_SEED,
            C2="A24 v1.2: >=2-ward sets in numerator and denominator",
            overlap_sets=["TB729", "A15", "A19", "A24"]),
        gold_check=dict(rows=len(rows), DUNG=len(rows)-len(excluded), KHONG_RO=len(excluded), SAI=0,
            method="Owner preliminarily reviewed all files and confirmed correct; coordinator filled DUNG; no per-row ticking"),
        frozen_outcome_differences=0, scored_rows=len(runner.scored),
        province_representative_wards=sorted(province_codes.values()),
        elapsed_seconds=round(time.time()-runner.t0, 2))
    out.mkdir(parents=True, exist_ok=False)
    for name, values in tables.items():
        s24.RR.write_csv(out / "tables" / f"{name}.csv", values,
                        list(dict.fromkeys(key for row in values for key in row)) or ["empty"])
    metrics = dict(criteria=criteria, declared_systems=main_rows, compare_vs_primary=compare,
                   by_source=source_rows, filters=filters, ambiguity=ambiguity, value_added=added)
    write_json_new(out / "metrics.json", metrics)
    manifest["output_sha256"] = {path.relative_to(out).as_posix(): sha256(path)
                                for path in sorted(out.rglob("*")) if path.is_file()}
    write_json_new(out / "run_manifest.json", manifest)
    return metrics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare-candidates", action="store_true")
    mode.add_argument("--label-free-counts", action="store_true")
    mode.add_argument("--answers-only", action="store_true")
    mode.add_argument("--prepare-gold-check", action="store_true")
    mode.add_argument("--score", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=SCORE_OUT)
    args = parser.parse_args()
    try:
        if args.score:
            out = args.out_dir if args.out_dir.is_absolute() else REPO / args.out_dir
            report = score(out=out)
        elif args.answers_only:
            report = answers_only()
        elif args.prepare_gold_check:
            report = prepare_gold_check()
        else:
            report = prepare_candidates() if args.prepare_candidates else label_free_counts()
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
