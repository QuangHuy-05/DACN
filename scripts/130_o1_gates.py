"""O1 label-free counting gates for Overture roads and Google Open Buildings (Sprint 5).

Reads only frozen answers and label-free dump fields (street, code, geometry, candidate polygons).
Gold is never read: classify_row is called only for rows with an empty answer set, and for those it
never touches row['gold'].  Writes counts only to data/interim/sprint05/o1.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import pickle
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq
import shapely

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_o1_gates as O  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OUT = REPO / "data/interim/sprint05/o1"
OVERTURE = REPO / "data/raw/sprint05_overture/transportation_segments_vn.parquet"
BUILDINGS = REPO / "data/raw/sprint05_openbuildings"
GATES = {"ROAD_rows": 30, "BLD_rows": 30}
MIN_PIECE_M = 30.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- Overture
def load_overture():
    """Named road segments only (names.primary or names.common.vi). Returns geoms, key sets, flags, global counts."""
    parquet = pq.ParquetFile(OVERTURE)
    geoms, keysets, nonosm_flags = [], [], []
    total = nonosm_total = 0
    for batch in parquet.iter_batches(batch_size=200_000, columns=["names", "sources", "geometry"]):
        total += batch.num_rows
        sources = batch.column("sources")
        flat = pc.list_flatten(sources)
        parent = pc.list_parent_indices(sources).to_numpy()
        is_other = pc.fill_null(pc.not_equal(pc.struct_field(flat, "dataset"), "OpenStreetMap"), False).to_numpy(zero_copy_only=False)
        other = np.zeros(batch.num_rows, dtype=bool)
        other[parent[is_other]] = True
        nonosm_total += int(other.sum())
        names = batch.column("names")
        primary = pc.struct_field(names, "primary")
        vi = pc.map_lookup(pc.struct_field(names, "common"), pa.scalar("vi"), "first")
        primary_py, vi_py = primary.to_pylist(), vi.to_pylist()
        keep = []
        for i, (p, v) in enumerate(zip(primary_py, vi_py)):
            keys = O.overture_street_keys(p, v)
            if keys:
                keep.append(i)
                keysets.append(frozenset(keys))
        if keep:
            idx = pa.array(keep)
            geoms.extend(shapely.from_wkb(batch.column("geometry").take(idx).to_pylist()))
            nonosm_flags.extend(other[keep].tolist())
    return (np.array(geoms, dtype=object), keysets, np.array(nonosm_flags, dtype=bool),
            {"all_segments": total, "all_segments_with_non_osm_source": nonosm_total})


# ---------------------------------------------------------------- Open Buildings
def scan_tile(args):
    path, wanted = args
    wanted = np.asarray(wanted, dtype="int64")
    reader = pacsv.open_csv(
        str(path), read_options=pacsv.ReadOptions(block_size=1 << 26),
        convert_options=pacsv.ConvertOptions(include_columns=["latitude", "longitude", "area_in_meters", "confidence"]))
    lons, lats, seen, kept = [], [], 0, 0
    for batch in reader:
        lat = batch.column("latitude").to_numpy()
        lon = batch.column("longitude").to_numpy()
        seen += len(lat)
        ok = O.building_mask(batch.column("confidence").to_numpy(), batch.column("area_in_meters").to_numpy())
        ok &= np.isin(O.cell_ids(lon, lat), wanted)
        lons.append(lon[ok])
        lats.append(lat[ok])
        kept += int(ok.sum())
    return path.name, seen, np.concatenate(lons), np.concatenate(lats)


def scan_buildings(wanted: set[int]):
    cache = OUT / "buildings_filtered.npz"
    meta = OUT / "buildings_scan.json"
    if cache.exists() and meta.exists():
        info = json.loads(meta.read_text(encoding="utf-8"))
        if info["cells_hash"] == hashlib.sha256(str(sorted(wanted)).encode()).hexdigest():
            data = np.load(cache)
            return data["lon"], data["lat"], info
    files = sorted(BUILDINGS.glob("*_buildings.csv.gz"))
    wanted_arr = np.array(sorted(wanted), dtype="int64")
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(scan_tile, [(f, wanted_arr) for f in files]))
    lon = np.concatenate([r[2] for r in results])
    lat = np.concatenate([r[3] for r in results])
    info = {"tiles": {r[0]: {"rows_seen": r[1], "kept": int(len(r[2]))} for r in results},
            "rows_seen": int(sum(r[1] for r in results)), "kept": int(len(lon)),
            "cells": len(wanted), "cells_hash": hashlib.sha256(str(sorted(wanted)).encode()).hexdigest()}
    np.savez_compressed(cache, lon=lon, lat=lat)
    meta.write_text(json.dumps(info, indent=2), encoding="utf-8")
    return lon, lat, info


# ---------------------------------------------------------------- main
def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    g0 = importlib.import_module("scripts.129_g0_gates")
    diag = importlib.import_module("scripts.113_diagnose_t2_a24")
    s1 = json.loads(g0.S1_ANSWERS.read_text(encoding="utf-8"))
    s3 = json.loads(g0.S3_ANSWERS.read_text(encoding="utf-8"))
    outcome = {(r["dataset"], r["row_id"]): r["v6"] for r in s1["rows"]}
    for r in s3["rows"]:
        outcome[("s3", r["row_id"])] = r["systems"]["PRIMARY+S1"]
    sets = {}
    for name, rel in g0.DUMPS.items():
        with (REPO / rel).open("rb") as stream:
            sets[name] = pickle.load(stream)

    # ---- row groups (no gold) ----
    road_rows, bld_rows = [], []  # (dataset, row, group/outcome, geometry)
    for name, data in sets.items():
        for row in data["rows"]:
            if not row["scored"]:
                continue
            out = outcome[(name, row["row_id"])]
            if out["answered"]:
                continue
            geo = data["geo"].get(row["code"], {})
            if out["set_size"] >= 2:
                bld_rows.append((name, row, out, geo, data))
            elif out["set_size"] == 0:
                geometry = {**geo, "line_count": len(data["lines"].get(street_key(row["street"]), []))}
                bucket, _, _ = diag.classify_row(row, out, geometry)  # size 0: gold never read
                if bucket in ("STREET_NOT_IN_NEW_WARD", "NO_STREET_GEOMETRY"):
                    road_rows.append((name, row, bucket, geo, data))
    print("road rows", Counter(r[2] for r in road_rows), "bld rows", len(bld_rows), flush=True)

    # ---- O1-BLD pieces (OSM line portions per candidate, inside the new ward) ----
    bld_info = Counter()
    bld_work = []  # (dataset, code, street, lat0, {cand: projected piece})
    wanted: set[int] = set()
    for name, row, out, geo, data in bld_rows:
        bld_info[f"set_ge2:{name}"] += 1
        new = geo.get("new")
        lines = data["lines"].get(street_key(row["street"]), []) if row["street"] else []
        if new is None or not lines:
            bld_info["no_new_polygon_or_no_osm_line"] += 1
            continue
        lat0 = new.centroid.y
        cand_polys = {tuple(k): geo.get("cands", {}).get(tuple(k)) for k in out["set_keys"]}
        pieces = {}
        for key, poly in cand_polys.items():
            if poly is None:
                continue
            parts = []
            for line in lines:
                parts.extend(O.line_parts(line.intersection(new).intersection(poly)))
            if parts:
                piece = shapely.union_all(parts)
                pieces[key] = piece
                wanted |= O.cells_along(piece)
        if len(pieces) == 0:
            bld_info["no_piece_in_any_candidate"] += 1
            continue
        bld_work.append((name, row["code"], street_key(row["street"]), lat0, pieces, len(cand_polys)))
    print("bld rows with pieces", len(bld_work), "cells", len(wanted), flush=True)
    lon, lat, scan_info = scan_buildings(wanted)
    print("buildings kept", len(lon), flush=True)
    tree = shapely.STRtree(shapely.points(lon, lat))

    bld_records = []
    for name, code, street, lat0, pieces, n_cands in bld_work:
        projected = {k: O.project_geometry(p, lat0) for k, p in pieces.items()}
        zone = shapely.union_all([p.buffer(O.BUFFER_M) for p in projected.values()])
        # Query in degrees with a loose box (0.001 deg > 40 m), then refine in metres.
        minx, miny, maxx, maxy = shapely.union_all(list(pieces.values())).bounds
        idx = tree.query(shapely.box(minx - 0.001, miny - 0.001, maxx + 0.001, maxy + 0.001))
        x, y = O.local_xy(lon[idx], lat[idx], lat0)
        xy = np.column_stack([x, y])
        counts = O.assign_buildings(projected, xy)
        total, share = O.top_share(counts)
        bld_records.append({"dataset": name, "code": code, "street": street, "cands_in_set": n_cands,
                            "cands_with_piece": len(pieces), "buildings": total, "top_share": share,
                            "contested": sum(v > 0 for v in counts.values()) >= 2})
    enough = [r for r in bld_records if r["buildings"] >= O.MIN_BUILDINGS]
    pass_rows = [r for r in enough if r["top_share"] >= O.TOP_SHARE_GATE]
    contested = [r for r in enough if r["contested"]]
    uniq = lambda rs: len({(r["code"], r["street"]) for r in rs})  # noqa: E731
    bld_result = {
        "set_ge2_rows_by_dataset": {k.split(":")[1]: v for k, v in bld_info.items() if k.startswith("set_ge2:")},
        "set_ge2_rows_with_dump": len(bld_rows),
        "rows_without_osm_geometry": bld_info["no_new_polygon_or_no_osm_line"] + bld_info["no_piece_in_any_candidate"],
        "s3_rows_without_dump_not_computed": 107,
        "rows_with_pieces": len(bld_records),
        "rows_ge20_buildings": len(enough), "rows_ge20_unique_code_street": uniq(enough),
        "share_distribution_rows_ge20": O.share_distribution([r["top_share"] for r in enough]),
        "contested_rows_ge20_two_or_more_candidates_with_buildings": len(contested),
        "share_distribution_contested": O.share_distribution([r["top_share"] for r in contested]),
        "gate_rows_ge20_and_share_ge0.8": len(pass_rows), "gate_unique_code_street": uniq(pass_rows),
        "gate": GATES["BLD_rows"],
        "status": "PASS" if len(pass_rows) >= GATES["BLD_rows"] else "FAIL",
        "by_dataset_pass": dict(Counter(r["dataset"] for r in pass_rows)),
        "scan": {k: v for k, v in scan_info.items() if k != "cells_hash"},
    }

    # ---- Overture ----
    geoms, keysets, nonosm, overall = load_overture()
    print("overture named", len(geoms), overall, flush=True)
    ov_tree = shapely.STRtree(geoms)

    road_stats = defaultdict(Counter)
    found_rows = []
    for name, row, bucket, geo, data in road_rows:
        c = road_stats[bucket]
        c["rows"] += 1
        c[f"rows:{name}"] += 1
        new = geo.get("new")
        if new is None:
            c["no_new_polygon"] += 1
            continue
        key = street_key(row["street"])
        hits = [i for i in ov_tree.query(new, predicate="intersects") if key in keysets[i]]
        if not hits:
            c["not_in_overture_new_ward"] += 1
            continue
        c["found_in_new_ward"] += 1
        c[f"found:{name}"] += 1
        c["found_with_non_osm_source"] += bool(nonosm[hits].any())
        lat0 = new.centroid.y
        in_cand = False
        for i in hits:
            part = geoms[i].intersection(new)
            for poly in geo.get("cands", {}).values():
                if poly is None or not part.intersects(poly):
                    continue
                in_cand = True
                if O.project_geometry(part.intersection(poly), lat0).length >= MIN_PIECE_M:
                    in_cand = "strong"
                    break
            if in_cand == "strong":
                break
        c["found_and_hits_candidate_polygon"] += bool(in_cand)
        c["found_and_hits_candidate_ge30m"] += in_cand == "strong"
        found_rows.append((bucket, name, row["code"], key, bool(in_cand), in_cand == "strong"))
    total_found = sum(v["found_in_new_ward"] for v in road_stats.values())
    total_cand = sum(v["found_and_hits_candidate_polygon"] for v in road_stats.values())
    road_result = {
        "rows": {k: dict(v) for k, v in road_stats.items()},
        "found_in_new_ward_total": total_found,
        "found_and_hits_candidate_total": total_cand,
        "found_and_hits_candidate_ge30m_total": sum(v["found_and_hits_candidate_ge30m"] for v in road_stats.values()),
        "found_unique_code_street": len({(r[2], r[3]) for r in found_rows}),
        "found_hit_unique_code_street": len({(r[2], r[3]) for r in found_rows if r[4]}),
        "gate": GATES["ROAD_rows"],
        "status": "PASS" if total_found >= GATES["ROAD_rows"] else "FAIL",
        "s3_rows_without_dump_not_computed": True,
    }

    # ---- Overture quality vs OSM catalog ----
    osm_keys, osm_lines, seen = [], [], set()
    for data in sets.values():
        for key, lines in data["lines"].items():
            for ln in lines:
                sig = (key, ln.wkb_hex[:200], ln.length)
                if sig in seen:
                    continue
                seen.add(sig)
                osm_keys.append(key)
                osm_lines.append(ln)
    osm_tree = shapely.STRtree(osm_lines)
    wards = {}
    for data in sets.values():
        for code, geo in data["geo"].items():
            if geo.get("new") is not None:
                wards.setdefault(code, geo["new"])
    ward_with_osm = osm_pairs = osm_found = ov_pairs = ov_only = ov_segments = ov_segments_nonosm = 0
    wards_with_ov_only = 0
    for code, poly in wards.items():
        osm_names = {osm_keys[i] for i in osm_tree.query(poly, predicate="intersects")}
        if not osm_names:
            continue
        ward_with_osm += 1
        ov_idx = ov_tree.query(poly, predicate="intersects")
        ov_names = set().union(*[keysets[i] for i in ov_idx]) if len(ov_idx) else set()
        osm_pairs += len(osm_names)
        osm_found += len(osm_names & ov_names)
        ov_pairs += len(ov_names)
        extra = len(ov_names - osm_names)
        ov_only += extra
        wards_with_ov_only += extra > 0
        ov_segments += len(ov_idx)
        ov_segments_nonosm += int(nonosm[ov_idx].sum()) if len(ov_idx) else 0
    quality = {
        "overture_global": overall,
        "overture_named_segments": int(len(geoms)),
        "overture_named_segments_non_osm_source": int(nonosm.sum()),
        "osm_catalog_lines": len(osm_lines), "osm_catalog_street_keys": len(set(osm_keys)),
        "new_wards_in_dumps": len(wards), "new_wards_with_osm_named_line": ward_with_osm,
        "osm_ward_name_pairs": osm_pairs,
        "osm_pairs_found_in_overture": osm_found,
        "osm_pair_recall_in_overture": round(osm_found / osm_pairs, 4) if osm_pairs else None,
        "overture_ward_name_pairs": ov_pairs,
        "overture_pairs_not_in_osm_catalog": ov_only,
        "wards_with_overture_only_name": wards_with_ov_only,
        "named_segments_in_these_wards": ov_segments,
        "named_segments_in_these_wards_non_osm_source": ov_segments_nonosm,
        "caveat": "OSM catalog is the dump line catalog (street names used by the rows), not all OSM roads.",
    }

    result = {
        "stage": "O1_LABEL_FREE_COUNTS", "gates": GATES,
        "declared": {"building_confidence_min": O.MIN_CONFIDENCE, "area_m2": [O.MIN_AREA, O.MAX_AREA],
                     "buffer_m": O.BUFFER_M, "min_buildings": O.MIN_BUILDINGS, "top_share_gate": O.TOP_SHARE_GATE,
                     "road_piece_strong_m": MIN_PIECE_M},
        "inputs_sha256": {str(p.relative_to(REPO)): sha256(p) for p in
                          (g0.S1_ANSWERS, g0.S3_ANSWERS)},
        "O1_ROAD": road_result, "O1_BLD": bld_result, "O1_QUALITY": quality,
    }
    target = OUT / "gate.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "gate.json.sha256").write_text(sha256(target) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
