"""G0 label-free counting gates for PA2a, PA2b and PA3 (Sprint 5).

Reads only frozen answers (no gold, no scored rows) and label-free dumps. The gold
fields in the dumps are never touched. Writes counts only to data/interim/sprint05/g0.
"""
from __future__ import annotations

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
from src.evaluation import s5_g0_gates as G  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OUT = REPO / "data/interim/sprint05/g0"
SNAPSHOT = REPO / "data/interim/osm/osm_old_snapshot_full.csv"
OLD_WARDS = REPO / "data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv"
S1_ANSWERS = REPO / "data/interim/sprint05/s1/development_v7/answers_without_gold.json"
S1_MANIFEST = REPO / "data/interim/sprint05/s1/development_v7/answers_manifest.json"
S3_ANSWERS = REPO / "data/interim/sprint05/s3/answers_v1/frozen_outcomes_without_gold.json"
S3_SHA = REPO / "data/interim/sprint05/s3/answers_v1/sha256.json"
S3_ROWS = REPO / "data/interim/sprint05/s3/prepared_v1/candidates_parsed.csv"
DUMPS = {
    "tb729": "data/interim/evaluation/a23_x6b_v6_20261110/dump_tb729.pkl",
    "a15": "data/interim/evaluation/a23_x6b_v6_20261110/dump_a15.pkl",
    "a19": "data/interim/evaluation/a23_x6b_v6_20261110/dump_a19.pkl",
    "a24": "data/interim/evaluation/b0_dev_pooled_v2_20261112/v6/dump_a24.pkl",
    "c1": "data/interim/evaluation/a1_a4_20261116/c1_dump/dump_c1.pkl",
}
FLAG_RATE, MIN_POINTS = 0.15, 10
GATES = {"PA2a": 30, "PA2b": 30, "PA3_rows": 30, "PA3_points": 300}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_points() -> pd.DataFrame:
    need = ["OSM_Type", "OSM_ID", "SoNha", "TenDuong", "PhuongXa", "QuanHuyen", "TinhThanh", "HinhHoc", "VungMien"]
    frame = pd.read_csv(SNAPSHOT, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    if not set(need) <= set(frame.columns):
        raise ValueError("snapshot lacks required columns")
    frame = frame[(frame.VungMien != "Khac") & (frame.PhuongXa != "") & (frame.TinhThanh != "")].copy()
    coords = frame.HinhHoc.map(G.parse_point)
    # Ways carry a node-chain fingerprint, not coordinates: kept for PA3 (label only), skipped for PA2a.
    frame["lon"] = [c[0] if c else float("nan") for c in coords]
    frame["lat"] = [c[1] if c else float("nan") for c in coords]
    return frame


def load_old_wards():
    frame = pd.read_csv(OLD_WARDS, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    polygons, index = {}, defaultdict(list)
    for key, wkb in zip(frame["key"], frame["wkb_hex"]):
        if key.count("|") != 2:  # unresolved rows carry no full old key
            continue
        index[G.key_to_typefree(key)].append(key)
        if wkb:
            polygons[key] = shapely.from_wkb(bytes.fromhex(wkb))
    return polygons, index, set(frame["key"])


def read_s3_rows():
    with S3_ROWS.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    # Frozen answer files must match their recorded hashes before use.
    for name, path, manifest in (("s1", S1_ANSWERS, S1_MANIFEST), ("s3", S3_ANSWERS, S3_SHA)):
        recorded = json.dumps(load_json(manifest))
        status = "SHA_IN_MANIFEST" if sha256(path) in recorded else "SHA_NOT_FOUND_IN_MANIFEST"
        print(name, status, flush=True)
    s1 = load_json(S1_ANSWERS)
    s3 = load_json(S3_ANSWERS)
    outcome = {(r["dataset"], r["row_id"]): r["v6"] for r in s1["rows"]}
    for r in s3["rows"]:
        outcome[("s3", r["row_id"])] = r["systems"]["PRIMARY+S1"]

    polygons, ward_index, all_keys = load_old_wards()
    points = load_points()
    print("points with ward and coordinates", len(points), "polygons", len(polygons), flush=True)

    # Match each point to exactly one old-ward key (type-free, exact numbers); ambiguous means skipped.
    matched, ambiguous, unmatched = [], 0, 0
    keys_of = {}
    for rec in points.itertuples():
        t = G.typefree_ward_key(rec.TinhThanh, rec.QuanHuyen, rec.PhuongXa)
        if t not in keys_of:
            keys_of[t] = ward_index.get(t, [])
        cands = keys_of[t]
        if len(cands) == 1:
            matched.append(cands[0])
        else:
            matched.append(None)
            ambiguous += len(cands) > 1
            unmatched += not cands
    points["ward_key"] = matched
    points = points[points.ward_key.notna()].copy()
    points["has_poly"] = points.ward_key.isin(polygons)

    # ---- PA2a ----
    per_ward = points.groupby("ward_key")
    ge10 = [k for k, g in per_ward if len(g) >= MIN_POINTS]
    ge10_coords = [k for k, g in per_ward if g.lon.notna().sum() >= MIN_POINTS]
    ge10_poly = [k for k in ge10 if k in polygons]
    flagged, rates = set(), {}
    for key in ge10_poly:
        g = per_ward.get_group(key)
        g = g[g.lon.notna()]
        outside, total = G.outside_counts(polygons[key], g.lon, g.lat)
        rates[key] = (outside, total)
        if G.discordance_flag(outside, total):
            flagged.add(key)

    # ---- load dumps, build row universe ----
    sets = {}
    for name, rel in DUMPS.items():
        with (REPO / rel).open("rb") as stream:
            sets[name] = pickle.load(stream)
    diag = importlib.import_module("scripts.113_diagnose_t2_a24")
    rows_all = []  # (dataset, row_id, house, street, scored, outcome)
    for name, data in sets.items():
        for row in data["rows"]:
            rows_all.append((name, row["row_id"], row.get("house", ""), row.get("street", ""),
                             bool(row["scored"]), outcome.get((name, row["row_id"]))))
    for row in read_s3_rows():
        rows_all.append(("s3", row["row_id"], row["new_house"], row["new_street"],
                         row["main"] == "True", outcome.get(("s3", row["row_id"]))))
    missing = [r[:2] for r in rows_all if r[5] is None and r[4]]
    if missing:
        raise ValueError(f"scored rows without frozen answer: {len(missing)}")
    skipped_unscored = sum(r[5] is None for r in rows_all)
    rows_all = [r for r in rows_all if r[5] is not None]

    def key_str(key):
        return "|".join(key)

    pa2a_rows, pa2a_unmatched = Counter(), Counter()
    for dataset, _, _, _, scored, out in rows_all:
        if scored and out["answered"] and out["key"]:
            ks = key_str(out["key"])
            if ks not in all_keys:
                pa2a_unmatched[dataset] += 1
            if ks in flagged:
                pa2a_rows[dataset] += 1

    # ---- PA2b ----
    pa2b = {}
    for name, data in sets.items():
        counts = Counter()
        for row in data["rows"]:
            if not row["scored"]:
                continue
            out = outcome[(name, row["row_id"])]
            if out["answered"]:  # classify_row would compare with gold; skip answered rows
                counts["ANSWERED"] += 1
                continue
            geometry = {**data["geo"].get(row["code"], {}),
                        "line_count": len(data["lines"].get(street_key(row["street"]), []))}
            bucket, _, _ = diag.classify_row(row, out, geometry)
            counts[bucket] += 1
            if bucket != "STREET_NOT_IN_NEW_WARD":
                continue
            new = geometry.get("new")
            lines = data["lines"].get(street_key(row["street"]), [])
            if new is None or not lines:
                counts["NOT_IN_NEW_WARD_NO_GEOMETRY"] += 1
                continue
            lat0 = new.centroid.y
            hits, comps = G.buffered_line_components(
                [G.to_local_metres(ln, lat0) for ln in lines], G.to_local_metres(new, lat0))
            counts["BUFFER_ANY_LINE"] += hits >= 1
            counts["BUFFER_ONE_STREET"] += comps == 1
            counts["BUFFER_MULTI_COMPONENT"] += comps >= 2
        pa2b[name] = dict(sorted(counts.items()))

    # ---- PA3 ----
    leaked = set()
    for _, _, house, street, _, _ in rows_all:
        n = G.frontage_number(house)
        if n is not None and street:
            leaked.add((street_key(street), n))
    pts = points[points.has_poly & (points.SoNha != "") & (points.TenDuong != "")].copy()
    pts["street"] = pts.TenDuong.map(street_key)
    pts["num"] = pts.SoNha.map(G.frontage_number)
    pts = pts[pts.num.notna() & (pts.street != "")].copy()
    pts["num"] = pts.num.astype(int)
    pts["leak"] = [(s, n) in leaked for s, n in zip(pts.street, pts.num)]
    clean = pts[~pts.leak]
    by_street_ward = defaultdict(list)
    for s, k, n in zip(clean.street, clean.ward_key, clean.num):
        by_street_ward[(s, k)].append(n)
    pa3 = Counter()
    pa3_by_set = defaultdict(Counter)
    for dataset, _, house, street, scored, out in rows_all:
        if not scored or out["answered"] or out["set_size"] < 2:
            continue
        pa3_by_set[dataset]["set_ge2"] += 1
        n, s = G.frontage_number(house), street_key(street)
        if n is None or not s:
            pa3_by_set[dataset]["no_frontage_number"] += 1
            continue
        found = sum(G.same_parity(n, m) for k in out["set_keys"] for m in by_street_ward.get((s, key_str(k)), []))
        if found >= 2:
            pa3_by_set[dataset]["rows_ge2_points"] += 1
    # Weak labels: a street seen in 2-5 old wards of one district (lower bound of wards crossed).
    street_wards = defaultdict(set)
    for s, k in zip(clean.street, clean.ward_key):
        street_wards[(tuple(k.split("|")[:2]), s)].add(k)
    multi = {sk for sk, wards in street_wards.items() if 2 <= len(wards) <= 5}
    weak = sum((tuple(k.split("|")[:2]), s) in multi for s, k in zip(clean.street, clean.ward_key))
    rows_ge2 = sum(v["rows_ge2_points"] for v in pa3_by_set.values())
    set_rows = sum(v["set_ge2"] for v in pa3_by_set.values())

    result = {
        "stage": "G0_LABEL_FREE_COUNTS",
        "rows_without_answer_skipped_unscored": skipped_unscored,
        "gates": GATES,
        "inputs_sha256": {str(p.relative_to(REPO)): sha256(p) for p in
                          (SNAPSHOT, OLD_WARDS, S1_ANSWERS, S3_ANSWERS, S3_ROWS)},
        "points": {"vn_with_ward_and_province": int(len(points) + unmatched + ambiguous),
                   "matched_unique_old_key": int(len(points)), "no_key": int(unmatched),
                   "ambiguous_key": int(ambiguous), "matched_with_polygon": int(points.has_poly.sum())},
        "PA2a": {"wards_ge10_matched": len(ge10), "wards_ge10_with_coordinates": len(ge10_coords), "wards_ge10_with_polygon": len(ge10_poly),
                 "flagged_wards": len(flagged), "single_answers_on_flagged_by_set": dict(pa2a_rows),
                 "single_answers_on_flagged": sum(pa2a_rows.values()),
                 "answer_key_not_in_old_wards": dict(pa2a_unmatched),
                 "gate": GATES["PA2a"],
                 "status": "PASS" if sum(pa2a_rows.values()) >= GATES["PA2a"] else "FAIL"},
        "PA2b": {"by_set": pa2b,
                 "rows_one_street_in_buffer": sum(v.get("BUFFER_ONE_STREET", 0) for v in pa2b.values()),
                 "rows_any_line_in_buffer": sum(v.get("BUFFER_ANY_LINE", 0) for v in pa2b.values()),
                 "rows_not_in_new_ward": sum(v.get("STREET_NOT_IN_NEW_WARD", 0) for v in pa2b.values()),
                 "s3": "NOT_COMPUTED_NO_DUMP", "gate": GATES["PA2b"]},
        "PA3": {"by_set": {k: dict(v) for k, v in pa3_by_set.items()},
                "set_rows": set_rows, "rows_ge2_same_parity_points": rows_ge2,
                "clean_points_with_house_street_ward_polygon": int(len(clean)),
                "points_excluded_as_leak": int(pts.leak.sum()),
                "weak_label_points": int(weak), "weak_label_streets": len(multi),
                "gate_rows": GATES["PA3_rows"], "gate_points": GATES["PA3_points"]},
    }
    result["PA2b"]["status"] = "PASS" if result["PA2b"]["rows_one_street_in_buffer"] >= GATES["PA2b"] else "FAIL"
    result["PA3"]["status"] = ("PASS" if rows_ge2 >= GATES["PA3_rows"] and weak >= GATES["PA3_points"] else "FAIL")
    target = OUT / "gate.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "gate.json.sha256").write_text(sha256(target) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
