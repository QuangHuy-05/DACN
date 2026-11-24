"""CV0 label-free counting gates for two coverage directions (Sprint 5, owner decision 34).

Direction 1: PhoBERT-CRF finds a TenDuong span on the new address string where the current pipeline has
             no street, and that street has OSM geometry meeting the new ward polygon.
Direction 2: sets of 4-5 (or <= 6) old wards that the geometry / index evidence touches, smaller than the
             full candidate list, on rows where PRIMARY+S1 gave no information.

Reads only frozen answers and label-free dump fields (street, code, geometry, candidate polygons) plus the
new-side address text.  Gold is never read: classify_row is called only for rows with an empty answer set
(that branch never touches row['gold']), and old_text columns are never loaded.
Stages:  prepare  -> writes pcrf_input.jsonl (new-side text of no-information scored rows)
         (run scripts/132a_cv0_pcrf_spans.py with the neural runtime)
         streets  -> one OSM pass for street keys PhoBERT found that no existing catalog holds
         gate     -> counts, gate.json (+ SHA-256) and per-row detail (interim only)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import shapely

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_cv0_gates as C  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OUT = REPO / "data/interim/sprint05/cv0"
OSM_PBF = Path("data/raw/osm/vietnam-internal.osh.pbf")
NEW_STREETS = OUT / "streets_new"
GATES = {"DIR1_rows_with_geometry": 30, "DIR2_rows_size_4_5": 30}
TEXT_SOURCES = {  # dataset -> (candidates.csv, new-side column)
    "tb729": ("data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv", "new_address_part"),
    "a15": ("data/interim/annotation/sprint04/bank_branches_s4_v1/candidates.csv", "new_text"),
    "a19": ("data/interim/annotation/sprint04/bank2_branches_s4_v1/candidates.csv", "new_text"),
    "a24": ("data/interim/annotation/sprint04/bank3_reserve_s4_v1/candidates.csv", "new_text"),
    "c1": ("data/interim/annotation/sprint04/c1_rural_s4_v1/candidates.csv", "new_text"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_new_text(path: Path, column: str) -> dict:
    """row_id -> new-side text; only these two columns are loaded (old_text is never read)."""
    frame = pd.read_csv(path, usecols=["row_id", column], dtype=str, encoding="utf-8-sig", keep_default_na=False)
    return dict(zip(frame["row_id"], frame[column]))


def load_world():
    g0 = importlib.import_module("scripts.129_g0_gates")
    s1 = json.loads(g0.S1_ANSWERS.read_text(encoding="utf-8"))
    s3 = json.loads(g0.S3_ANSWERS.read_text(encoding="utf-8"))
    outcome = {(r["dataset"], r["row_id"]): r["v6"] for r in s1["rows"]}
    for r in s3["rows"]:
        outcome[("s3", r["row_id"])] = r["systems"]["PRIMARY+S1"]
    sets = {}
    for name, rel in g0.DUMPS.items():
        with (REPO / rel).open("rb") as stream:
            sets[name] = pickle.load(stream)
    s3_rows = []
    with g0.S3_ROWS.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):  # new-side columns only are kept
            s3_rows.append({"row_id": row["row_id"], "text": row["new_text"], "street": row["new_street"],
                            "scored": row["main"] == "True"})
    return g0, outcome, sets, s3_rows


def no_info_rows(outcome, sets, s3_rows):
    """(dataset, row_id, pipeline street, row object or None) for scored rows without information."""
    out = []
    for name, data in sets.items():
        for row in data["rows"]:
            if row["scored"] and C.has_no_information(outcome[(name, row["row_id"])]):
                out.append((name, row["row_id"], row["street"], row))
    for row in s3_rows:
        out_s3 = outcome.get(("s3", row["row_id"]))
        if row["scored"] and out_s3 is not None and C.has_no_information(out_s3):
            out.append(("s3", row["row_id"], row["street"], None))
    return out


def stage_prepare() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    _, outcome, sets, s3_rows = load_world()
    texts = {name: read_new_text(REPO / path, col) for name, (path, col) in TEXT_SOURCES.items()}
    texts["s3"] = {r["row_id"]: r["text"] for r in s3_rows}
    rows, missing = [], Counter()
    for name, rid, _, _ in no_info_rows(outcome, sets, s3_rows):
        text = " ".join((texts[name].get(rid) or "").split())
        if not text:
            missing[name] += 1
            continue
        rows.append({"key": f"{name}|{rid}", "text": text})
    target = OUT / "pcrf_input.jsonl"
    target.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    print("input rows", len(rows), "missing text", dict(missing), flush=True)
    return 0


def read_spans() -> dict:
    path = OUT / "pcrf_spans.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"{path}: run scripts/132a_cv0_pcrf_spans.py first")
    return {r["key"]: r for r in (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())}


def phobert_street(spans: dict, name: str, rid: str) -> str:
    rec = spans.get(f"{name}|{rid}")
    return C.street_key_from_spans(rec["text"], rec["spans"]) if rec else ""


def existing_catalog(sets) -> dict:
    catalog = defaultdict(list)
    seen = set()
    for data in sets.values():
        for key, lines in data["lines"].items():
            for ln in lines:
                sig = (key, ln.wkb_hex[:200], ln.length)
                if sig not in seen:
                    seen.add(sig)
                    catalog[key].append(ln)
    return catalog


def stage_streets() -> int:
    from src.data import osm_boundaries as B
    from src.evaluation import t2_geo_reverse as G
    _, outcome, sets, s3_rows = load_world()
    spans = read_spans()
    catalog = existing_catalog(sets)
    wanted = set()
    for name, rid, street, row in no_info_rows(outcome, sets, s3_rows):
        if row is None or street:
            continue
        key = phobert_street(spans, name, rid)
        if key and key not in catalog:
            wanted.add(key)
    NEW_STREETS.mkdir(parents=True, exist_ok=True)
    if (NEW_STREETS / "streets.csv").exists():
        print("streets_new exists; refusing to overwrite")
        return 1
    pbf = REPO / OSM_PBF
    streets, _, _, report = G.read_street_and_building_ways(pbf, wanted, set())
    node_ids = {int(x) for _, refs in streets.values() for x in refs}
    nodes = B.read_nodes(pbf, node_ids)
    rows, dropped = [], 0
    for wid, (key, refs) in sorted(streets.items()):
        coords = nodes.coords(refs, "old")
        if coords is None or len(coords) < 2:
            dropped += 1
            continue
        rows.append({"way_id": wid, "street_key": key, "wkb_hex": shapely.LineString(coords).wkb_hex})
    with (NEW_STREETS / "streets.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["way_id", "street_key", "wkb_hex"])
        writer.writeheader()
        writer.writerows(rows)
    (NEW_STREETS / "build_report.json").write_text(json.dumps({
        "wanted_keys": len(wanted), "street_ways": len(rows), "dropped_missing_node": dropped,
        "pbf_sha256": sha256(pbf), "view": "last version <= 2025-06-30 cutoff", "way_pass": report}, indent=2),
        encoding="utf-8")
    print("wanted", len(wanted), "ways", len(rows), flush=True)
    return 0


def evidence_for_row(row: dict, data: dict, G):
    """(touched set, index-supported set, no-polygon set, all candidate keys) for one no-information row."""
    geo = data["geo"].get(row["code"], {})
    cand_polys = geo.get("cands", {}) or {}
    all_keys = {c.key for c in row["cands"]}
    missing = {k for k in all_keys if cand_polys.get(k) is None}
    touched = set()
    lines = data["lines"].get(street_key(row["street"]), []) if row["street"] else []
    ge = row["L"].ge
    if ge.lengths.get(50):
        touched = {k for k, v in ge.lengths[50].items() if v >= C.MIN_TOUCH_M}
    elif geo.get("new") is not None and lines:
        usable = {k: p for k, p in cand_polys.items() if p is not None}
        if usable:
            lengths, _, _ = G.street_lengths(lines, geo["new"], usable, [50])
            touched = {k for k, v in lengths[50].items() if v >= C.MIN_TOUCH_M}
    indexed = set(row["L"].ev.support)
    return touched, indexed, missing, all_keys


def stage_gate() -> int:
    from src.evaluation import t2_geo_reverse as G
    g0, outcome, sets, s3_rows = load_world()
    diag = importlib.import_module("scripts.113_diagnose_t2_a24")
    spans = read_spans()
    catalog = existing_catalog(sets)
    new_csv = NEW_STREETS / "streets.csv"
    new_ways = 0
    if new_csv.exists():
        for rec in pd.read_csv(new_csv, dtype=str, encoding="utf-8-sig", keep_default_na=False).itertuples():
            catalog[rec.street_key].append(shapely.from_wkb(bytes.fromhex(rec.wkb_hex)))
            new_ways += 1

    # ---- coverage baseline per source ----
    base = {}
    for name, data in sets.items():
        scored = [r for r in data["rows"] if r["scored"]]
        info = sum(C.has_information(outcome[(name, r["row_id"])]) for r in scored)
        base[name] = {"scored": len(scored), "informative": info, "no_information": len(scored) - info}
    s3_scored = [r for r in s3_rows if r["scored"] and ("s3", r["row_id"]) in outcome]
    info3 = sum(C.has_information(outcome[("s3", r["row_id"])]) for r in s3_scored)
    base["s3"] = {"scored": len(s3_scored), "informative": info3, "no_information": len(s3_scored) - info3}

    # ---- direction 1 ----
    d1 = defaultdict(Counter)
    d1_rows = []
    for name, rid, street, row in no_info_rows(outcome, sets, s3_rows):
        c = d1[name]
        c["no_info_rows"] += 1
        if street:
            c["pipeline_has_street"] += 1
            c["pipeline_street_and_phobert_same"] += phobert_street(spans, name, rid) == street_key(street)
            continue
        c["no_street_rows"] += 1
        key = phobert_street(spans, name, rid)
        if not key:
            continue
        c["phobert_tenduong_span"] += 1
        if row is None:
            continue  # S3 has no geometry dump
        geo = sets[name]["geo"].get(row["code"], {})
        new = geo.get("new")
        lines = catalog.get(key, [])
        if not lines:
            c["no_osm_line_for_name"] += 1
            continue
        c["name_has_osm_line"] += 1
        if new is None:
            c["no_new_polygon"] += 1
            continue
        near = [ln for ln in lines if ln.intersects(new)]
        if not near:
            c["line_not_in_new_ward"] += 1
            continue
        c["geometry_meets_new_ward"] += 1
        polys = {k: p for k, p in (geo.get("cands") or {}).items() if p is not None}
        touched = 0
        if polys:
            lengths, _, _ = G.street_lengths(near, new, polys, [50])
            touched = sum(v >= C.MIN_TOUCH_M for v in lengths[50].values())
        c["geometry_touches_candidate_ge30m"] += touched >= 1
        c["touched_1"] += touched == 1
        c["touched_2_3"] += touched in (2, 3)
        c["touched_4plus"] += touched >= 4
        d1_rows.append({"dataset": name, "row_id": rid, "code": row["code"], "street_key": key, "touched": touched})
    d1_total = sum(v["geometry_meets_new_ward"] for v in d1.values())
    d1_ge30 = sum(v["geometry_touches_candidate_ge30m"] for v in d1.values())

    # ---- direction 2 ----
    d2 = defaultdict(Counter)
    d2_rows = []
    for name, rid, street, row in no_info_rows(outcome, sets, s3_rows):
        if row is None or not street:
            continue
        data = sets[name]
        geometry = {**data["geo"].get(row["code"], {}), "line_count": len(data["lines"].get(street_key(street), []))}
        bucket, _, _ = diag.classify_row(row, outcome[(name, rid)], geometry)  # set_size 0: gold never read
        c = d2[name]
        c["no_info_with_street"] += 1
        touched, indexed, missing, all_keys = evidence_for_row(row, data, G)
        k = len(all_keys)
        for label, ev in (("geo", C.evidence_set(touched, set(), missing)),
                          ("index", C.evidence_set(set(), indexed, missing)),
                          ("union", C.evidence_set(touched, indexed, missing))):
            if not ev:
                continue
            c[f"{label}_has_evidence"] += 1
            c[f"{label}_size_4_5_narrowing"] += C.narrows(ev, k, 4, 5)
            c[f"{label}_size_4_6_narrowing"] += C.narrows(ev, k, 4, 6)
            c[f"{label}_size_2_3_narrowing"] += C.narrows(ev, k, 2, 3)
            c[f"{label}_size_eq_all_candidates"] += len(ev) == k
        ev = C.evidence_set(touched, indexed, missing)
        d2_rows.append({"dataset": name, "row_id": rid, "bucket": bucket, "k": k, "size": len(ev),
                        "n_touched": len(touched), "n_indexed": len(indexed), "n_missing_poly": len(missing),
                        "n45": C.narrows(ev, k, 4, 5), "n46": C.narrows(ev, k, 4, 6)})
    d2_45 = sum(v["union_size_4_5_narrowing"] for v in d2.values())
    d2_46 = sum(v["union_size_4_6_narrowing"] for v in d2.values())
    d2_geo45 = sum(v["geo_size_4_5_narrowing"] for v in d2.values())
    d2_geo46 = sum(v["geo_size_4_6_narrowing"] for v in d2.values())
    size_hist = Counter(min(r["size"], 8) for r in d2_rows if r["size"])
    bucket_45 = Counter(r["bucket"] for r in d2_rows if r["n45"])

    # ---- coverage upper bound (dump sources; S3 has no geometry) ----
    d1_by = {n: sum(1 for r in d1_rows if r["dataset"] == n and r["touched"] >= 1) for n in sets}
    d2_by = {n: sum(1 for r in d2_rows if r["dataset"] == n and r["n45"]) for n in sets}
    d2_by6 = {n: sum(1 for r in d2_rows if r["dataset"] == n and r["n46"]) for n in sets}

    def bounds(info, scored, a, b, b6):
        return {"current": C.coverage_upper_bound(info, 0, scored),
                "plus_dir1": C.coverage_upper_bound(info, a, scored),
                "plus_dir2_4_5": C.coverage_upper_bound(info, b, scored),
                "plus_both_4_5": C.coverage_upper_bound(info, a + b, scored),
                "plus_both_4_6": C.coverage_upper_bound(info, a + b6, scored)}

    bound = {n: bounds(base[n]["informative"], base[n]["scored"], d1_by[n], d2_by[n], d2_by6[n]) for n in sets}
    bound["pooled_dump_sources"] = bounds(sum(base[n]["informative"] for n in sets), sum(base[n]["scored"] for n in sets),
                                          sum(d1_by.values()), sum(d2_by.values()), sum(d2_by6.values()))

    result = {
        "stage": "CV0_LABEL_FREE_COUNTS", "gates": GATES,
        "model": "PHOBERT-CRF multiseed pcrf_seed42 (frozen checkpoint), new-side text only",
        "inputs_sha256": {str(p.relative_to(REPO)): sha256(p) for p in
                          (g0.S1_ANSWERS, g0.S3_ANSWERS, OUT / "pcrf_input.jsonl", OUT / "pcrf_spans.jsonl")},
        "coverage_baseline": base,
        "DIR1": {"by_dataset": {k: dict(v) for k, v in d1.items()},
                 "rows_geometry_meets_new_ward": d1_total,
                 "rows_geometry_touches_candidate_ge30m": d1_ge30,
                 "unique_code_street_meets_new_ward": len({(r["code"], r["street_key"]) for r in d1_rows}),
                 "extra_osm_pass_ways": new_ways,
                 "s3_geometry": "NOT_COMPUTED_NO_DUMP",
                 "gate": GATES["DIR1_rows_with_geometry"],
                 "status": C.gate_status(d1_total, GATES["DIR1_rows_with_geometry"])},
        "DIR2": {"by_dataset": {k: dict(v) for k, v in d2.items()},
                 "union_rows_size_4_5": d2_45, "union_rows_size_4_6": d2_46,
                 "geo_only_rows_size_4_5": d2_geo45, "geo_only_rows_size_4_6": d2_geo46,
                 "evidence_set_size_histogram_8_is_8plus": dict(sorted(size_hist.items())),
                 "bucket_of_union_4_5_rows": dict(bucket_45),
                 "s3": "NOT_COMPUTED_NO_DUMP",
                 "gate": GATES["DIR2_rows_size_4_5"],
                 "status": C.gate_status(d2_45, GATES["DIR2_rows_size_4_5"])},
        "coverage_upper_bound": bound,
    }
    target = OUT / "gate.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "gate.json.sha256").write_text(sha256(target) + "\n", encoding="utf-8")
    (OUT / "dir1_rows.json").write_text(json.dumps(d1_rows, ensure_ascii=False), encoding="utf-8")
    (OUT / "dir2_rows.json").write_text(json.dumps(d2_rows, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "streets", "gate"))
    stage = parser.parse_args().stage
    return {"prepare": stage_prepare, "streets": stage_streets, "gate": stage_gate}[stage]()


if __name__ == "__main__":
    raise SystemExit(main())
