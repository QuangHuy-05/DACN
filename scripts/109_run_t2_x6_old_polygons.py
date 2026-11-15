"""A22 / X6: rebuild old-ward polygons for 2025 old units missing from GADM, then re-run the A21 evaluation (report 63).

    python -m scripts.109_run_t2_x6_old_polygons --build                 # v5 old_wards.csv (data/interim only)
    python -m scripts.109_run_t2_x6_old_polygons --dump tb729            # A18 `full` pipeline on v5 polygons
    python -m scripts.109_run_t2_x6_old_polygons --dump a15
    python -m scripts.109_run_t2_x6_old_polygons --dump a19
    python -m scripts.109_run_t2_x6_old_polygons --evaluate --out-dir data/processed/evaluation/sprint04/t2_a22_x6_20261110_v1
    # report 64 (v6 / v6s): more resolutions, changed-boundary list, type-free and compound unions, AT_RISK flag
    python -m scripts.109_run_t2_x6_old_polygons --build-v6
    python -m scripts.109_run_t2_x6_old_polygons --polygons v6 --dump a19          # and tb729, a15; also --polygons v6s

Layer 1 (canonical GADM names) is label-free; Layer 2 uses the transcribed whole-merge table
data/interim/x6/merges_x6_v1.csv (UBTVQH resolutions; partial adjustments excluded).  GADM terms forbid
redistribution: polygons stay in data/interim; data/processed gets counts only.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import importlib
import json
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

V5 = Path("data/interim/osm/geo_reverse_s4_v5_x6")
MERGES = Path("data/interim/x6/merges_x6_v1.csv")
WORK = Path("data/interim/evaluation/a22_x6_20261110")
GAZETTEER = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
DECLARATION = "docs/sprints/sprint_04/63_a22_x6_old_polygons.md"


def build() -> int:
    import shapely

    from src.data import osm_boundaries as B
    from src.evaluation import t2_geo_reverse as G
    from src.evaluation import t2_lookup as L
    from src.evaluation import t2_x6_polygons as X

    S102 = importlib.import_module("scripts.102_run_t2_a17_pipeline_fixes")
    RR, GS = S102.RR, S102.GS
    out = REPO / V5
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    table = L.T2Table.load(REPO / GAZETTEER)
    edge_keys = sorted({e.old_key for e in table.edges})
    rows = G.read_gadm_adm3(REPO / GS.GADM_GPKG)
    v4 = GS.read_rows(REPO / S102.GADM_V4 / "old_wards.csv")
    if any(a["relation_id"] != b["GID_3"] for a, b in zip(v4, rows)):
        raise SystemExit("v4 old_wards rows are not aligned with the GADM rows")
    v4_key_row = {tuple(r["key"].split("|")): i for i, r in enumerate(v4)
                  if r["resolution"] == G.RESOLVED and r["status"] == B.STATUS_BUILT and r["key"]}
    index = X.GadmIndex([G.gadm_key(r) for r in rows])
    counts, detail = Counter(), []

    def valid(geom):
        return geom is not None and not geom.is_empty and geom.is_valid and geom.geom_type in ("Polygon", "MultiPolygon")

    # Layer 2 first: whole merges from the transcribed table (overrides a partial v4 polygon of the same key)
    merges = list(csv.DictReader((REPO / MERGES).open(encoding="utf-8-sig")))
    merge_keys = {(m["province"], m["district_2025"], m["ward_2025"]) for m in merges}
    claimed_single = {i for k, i in v4_key_row.items() if k not in merge_keys}
    added, superseded, used = [], set(), set()
    for m in merges:
        key = (m["province"], m["district_2025"], m["ward_2025"])
        if key not in set(edge_keys):
            counts["merge_key_not_in_edges"] += 1
            detail.append({"layer": "MERGE", "key": "|".join(key), "status": "KEY_NOT_IN_EDGES"})
            continue
        status, comp_rows = X.merge_union(m["province"], X.parse_components(m["components"]), index, claimed_single)
        if status == "OK" and used & set(comp_rows):
            status = "COMPONENT_USED_TWICE"
        geom = shapely.union_all([rows[i]["geometry"] for i in comp_rows]) if status == "OK" else None
        if status == "OK" and not valid(geom):
            geom = geom.buffer(0) if geom is not None else None
            status = "OK" if valid(geom) else "INVALID_UNION"
        counts[f"merge_{status.split(':')[0]}"] += 1
        detail.append({"layer": "MERGE", "key": "|".join(key), "status": status, "components": len(comp_rows),
                       "resolution": m["resolution"]})
        if status != "OK":
            continue
        used |= set(comp_rows)
        if key in v4_key_row:
            superseded.add(v4_key_row[key])
        added.append({"key": key, "geom": geom, "basis": f"X6_MERGE:{m['resolution']}",
                      "name": m["ward_2025"]})
    # Layer 1: canonical names for keys still unresolved
    done = set(v4_key_row) | {a["key"] for a in added}
    todo = [k for k in edge_keys if k not in done]
    claimed = set(v4_key_row.values()) | used
    match = X.canonical_match(todo, index, claimed)
    for key, (how, row) in match.items():
        counts[f"canon_{how}"] += 1
        if row is None:
            continue
        geom = rows[row]["geometry"]
        if not valid(geom):
            counts["canon_invalid_geometry"] += 1
            continue
        added.append({"key": key, "geom": geom, "basis": f"X6_CANON_{how}", "name": key[2], "gid": rows[row]["GID_3"]})
    out_rows = []
    for i, r in enumerate(v4):
        r = dict(r)
        if i in superseded:
            r["resolution"] = "SUPERSEDED_X6"
        out_rows.append(r)
    for n, a in enumerate(added):
        out_rows.append({"relation_id": a.get("gid", f"X6:{n}"), "name": a["name"], "timestamp": "GADM 4.1 + X6",
                         "status": B.STATUS_BUILT, "detail": "", "resolution": G.RESOLVED, "basis": a["basis"],
                         "cause": "", "key": "|".join(a["key"]), "area_km2": B.area_km2(a["geom"]),
                         "wkb_hex": a["geom"].wkb_hex})
    out.mkdir(parents=True)
    RR.write_csv(out / "old_wards.csv", out_rows, list(out_rows[0]))
    RR.write_csv(out / "x6_detail.csv", detail, ["layer", "key", "status", "components", "resolution"])
    report = {"created_at": RR.now_iso(), "rule": X.RULE_VERSION, "edge_keys": len(edge_keys),
              "resolved_v4": len(v4_key_row), "added_x6": len(added), "superseded_v4_by_merge": len(superseded),
              "resolved_v5": len(v4_key_row) - len(superseded) + len(added), "counts": dict(sorted(counts.items())),
              "merges_file": str(MERGES), "merges_sha256": RR.sha256_file(REPO / MERGES),
              "note": "GADM terms: no redistribution; polygons only in data/interim (gitignored)"}
    RR.dump_json(out / "build_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


V6 = Path("data/interim/osm/geo_reverse_s4_v6_x6b")
V6S = Path("data/interim/osm/geo_reverse_s4_v6s_x6b")
MERGES_V2 = Path("data/interim/x6/merges_x6_v2.csv")
CHANGED_V2 = Path("data/interim/x6/changed_x6_v2.csv")
POLYGONS = {"v5": (V5, WORK, DECLARATION),
            "v6": (V6, Path("data/interim/evaluation/a23_x6b_v6_20261110"), "docs/sprints/sprint_04/64_a23_x6b_more_resolutions.md"),
            "v6s": (V6S, Path("data/interim/evaluation/a23_x6b_v6s_20261110"), "docs/sprints/sprint_04/64_a23_x6b_more_resolutions.md")}
AT_RISK_TOUCH_DEG = 1e-5  # about 1 m: shares a boundary with a GADM ward no 2025 key uses


def build_v6() -> int:
    """v6 (report 64): merges v2 (TP.HCM + Hà Nội 1286), changed-boundary list, type-free and compound/numeral
    unions, AT_RISK flag.  Writes v6 (AT_RISK kept, flagged) and v6s (AT_RISK excluded)."""
    import shapely

    from src.data import osm_boundaries as B
    from src.evaluation import t2_geo_reverse as G
    from src.evaluation import t2_lookup as L
    from src.evaluation import t2_x6_polygons as X

    S102 = importlib.import_module("scripts.102_run_t2_a17_pipeline_fixes")
    RR, GS = S102.RR, S102.GS
    for d in (V6, V6S):
        if (REPO / d).exists():
            print(f"REFUSED: {d} exists", file=sys.stderr)
            return 3
    table = L.T2Table.load(REPO / GAZETTEER)
    edge_keys = sorted({e.old_key for e in table.edges})
    edge_set = set(edge_keys)
    rows = G.read_gadm_adm3(REPO / GS.GADM_GPKG)
    v4 = GS.read_rows(REPO / S102.GADM_V4 / "old_wards.csv")
    if any(a["relation_id"] != b["GID_3"] for a, b in zip(v4, rows)):
        raise SystemExit("v4 old_wards rows are not aligned with the GADM rows")
    v4_key_row = {tuple(r["key"].split("|")): i for i, r in enumerate(v4)
                  if r["resolution"] == G.RESOLVED and r["status"] == B.STATUS_BUILT and r["key"]}
    index = X.GadmIndex([G.gadm_key(r) for r in rows])
    counts, detail = Counter(), []

    def valid(geom):
        return geom is not None and not geom.is_empty and geom.is_valid and geom.geom_type in ("Polygon", "MultiPolygon")

    changed = set()
    for c in csv.DictReader((REPO / CHANGED_V2).open(encoding="utf-8-sig")):
        key = (c["province"], c["district_2025"], c["ward_2025"])
        counts["changed_in_edges" if key in edge_set else "changed_not_in_edges"] += 1
        if key in edge_set:
            changed.add(key)
    merges = [m for m in csv.DictReader((REPO / MERGES_V2).open(encoding="utf-8-sig"))]
    merge_keys = {(m["province"], m["district_2025"], m["ward_2025"]) for m in merges}
    claimed_single = {i for k, i in v4_key_row.items() if k not in merge_keys and k not in changed}
    added, superseded, used = [], set(), set()
    for k in changed:  # partial adjustments: no polygon at all, not even the v4 one
        if k in v4_key_row:
            superseded.add(v4_key_row[k])
    for m in merges:
        key = (m["province"], m["district_2025"], m["ward_2025"])
        if key not in edge_set or key in changed:
            counts["merge_skipped_" + ("not_in_edges" if key not in edge_set else "changed")] += 1
            detail.append({"layer": "MERGE", "key": "|".join(key), "status": "SKIPPED"})
            continue
        status, comp_rows = X.merge_union(m["province"], X.parse_components(m["components"]), index, claimed_single)
        if status == "OK" and used & set(comp_rows):
            status = "COMPONENT_USED_TWICE"
        geom = shapely.union_all([rows[i]["geometry"] for i in comp_rows]) if status == "OK" else None
        if status == "OK" and not valid(geom):
            geom = geom.buffer(0)
            status = "OK" if valid(geom) else "INVALID_UNION"
        counts[f"merge_{status.split(':')[0]}"] += 1
        detail.append({"layer": "MERGE", "key": "|".join(key), "status": status, "components": len(comp_rows),
                       "resolution": m["resolution"]})
        if status != "OK":
            continue
        used |= set(comp_rows)
        if key in v4_key_row:
            superseded.add(v4_key_row[key])
        added.append({"key": key, "geom": geom, "basis": f"X6_MERGE:{m['resolution']}", "single": False})
    done = {k for k in v4_key_row if k not in changed} | {a["key"] for a in added} | changed
    todo = [k for k in edge_keys if k not in done]
    claimed = {i for k, i in v4_key_row.items() if k not in changed} | used
    match = X.canonical_match(todo, index, claimed)
    taken = set()
    for key, (how, row) in match.items():
        counts[f"canon_{how}"] += 1
        if row is None or not valid(rows[row]["geometry"]):
            continue
        taken.add(row)
        added.append({"key": key, "geom": rows[row]["geometry"], "basis": f"X6_CANON_{how}", "single": True, "row": row})
    rest = [k for k, (how, row) in match.items() if row is None and how in ("NOT_FOUND", "AMBIGUOUS")]
    wanted = {}
    for key in rest:  # type-free fallback (xã -> phường upgrades), unique and unclaimed
        how, row = index.lookup_type_free(*key)
        if row is not None and row not in claimed and row not in taken:
            wanted.setdefault(row, []).append(key)
    for row, ks in wanted.items():
        if len(ks) == 1 and valid(rows[row]["geometry"]):
            taken.add(row)
            counts["typefree_OK"] += 1
            added.append({"key": ks[0], "geom": rows[row]["geometry"], "basis": "X6_TYPEFREE", "single": True, "row": row})
        else:
            counts["typefree_SHARED"] += len(ks)
    got = {a["key"] for a in added}
    for key in rest:  # compound names and numeral suffixes
        if key in got:
            continue
        how, crow = index.compound_rows(*key)
        if not crow:
            counts[f"compound_{how}"] += 1
            continue
        if (set(crow) & (claimed | taken)) or not all(valid(rows[i]["geometry"]) for i in crow):
            counts["compound_CLAIMED"] += 1
            continue
        geom = shapely.union_all([rows[i]["geometry"] for i in crow])
        if not valid(geom):
            geom = geom.buffer(0)
        if not valid(geom):
            continue
        taken |= set(crow)
        counts[f"compound_{how}"] += 1
        added.append({"key": key, "geom": geom, "basis": f"X6_{how}", "single": False})
    # AT_RISK: a single-polygon name match touching a GADM ward of the same district that no 2025 key uses
    all_claimed = claimed | taken
    free = [i for i in range(len(rows)) if i not in all_claimed and valid(rows[i]["geometry"])]
    tree = shapely.STRtree([rows[i]["geometry"] for i in free])
    for a in added:
        a["at_risk"] = False
        if not a.get("single"):
            continue
        own_dist = index.row_dist[a["row"]]
        for j in tree.query(a["geom"].buffer(AT_RISK_TOUCH_DEG), predicate="intersects"):
            if index.row_dist[free[int(j)]] == own_dist:
                a["at_risk"] = True
                break
        counts["at_risk" if a["at_risk"] else "not_at_risk"] += 1
    for out_dir, drop_risk in ((V6, False), (V6S, True)):
        out_rows = []
        for i, r in enumerate(v4):
            r = dict(r)
            if i in superseded:
                key = tuple(r["key"].split("|"))
                r["resolution"] = "CHANGED_X6" if key in changed else "SUPERSEDED_X6"
            out_rows.append(r)
        for n, a in enumerate(added):
            excluded = drop_risk and a["at_risk"]
            out_rows.append({"relation_id": rows[a["row"]]["GID_3"] if a.get("row") is not None else f"X6:{n}",
                             "name": a["key"][2], "timestamp": "GADM 4.1 + X6b", "status": B.STATUS_BUILT, "detail": "",
                             "resolution": "AT_RISK_EXCLUDED" if excluded else G.RESOLVED, "basis": a["basis"],
                             "cause": "AT_RISK" if a["at_risk"] else "", "key": "|".join(a["key"]),
                             "area_km2": B.area_km2(a["geom"]), "wkb_hex": a["geom"].wkb_hex})
        (REPO / out_dir).mkdir(parents=True)
        RR.write_csv(REPO / out_dir / "old_wards.csv", out_rows, list(out_rows[0]))
        RR.write_csv(REPO / out_dir / "x6_detail.csv", detail, ["layer", "key", "status", "components", "resolution"])
        resolved = sum(r["resolution"] == G.RESOLVED for r in out_rows if r.get("key"))
        report = {"created_at": RR.now_iso(), "rule": X.RULE_VERSION, "variant": "v6s" if drop_risk else "v6",
                  "edge_keys": len(edge_keys), "resolved_v4": len(v4_key_row), "added": len(added),
                  "changed_keys": len(changed), "superseded_or_changed_v4": len(superseded),
                  "resolved_rows": resolved, "counts": dict(sorted(counts.items())),
                  "merges_sha256": RR.sha256_file(REPO / MERGES_V2), "changed_sha256": RR.sha256_file(REPO / CHANGED_V2),
                  "note": "GADM terms: no redistribution; polygons only in data/interim (gitignored)"}
        RR.dump_json(REPO / out_dir / "build_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


def _patch_108(polygons: str = "v5"):
    S108 = importlib.import_module("scripts.108_run_t2_a21_dev_pooled")
    S102 = importlib.import_module("scripts.102_run_t2_a17_pipeline_fixes")
    S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")
    gadm_dir, work, declaration = POLYGONS[polygons]
    S102.GADM_V4 = gadm_dir  # every A17-based runner reads the old-ward polygons from here
    S104.A18_FULL_BANK = Path("data/interim/evaluation/_x6_no_frozen_check.json")  # Data 07 params change with v5
    S104.A18_REF_TB729 = Path("data/interim/evaluation/_x6_no_frozen_check.json")
    places = S108.PLACES
    S108.WORK = work
    S108.PLACES = places  # same OSM named features as A21
    S108.DECLARATION = declaration
    return S108


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--build-v6", action="store_true")
    ap.add_argument("--polygons", choices=sorted(POLYGONS), default="v5")
    ap.add_argument("--dump", choices=("tb729", "a15", "a19"))
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--resamples", type=int, default=10_000)
    args = ap.parse_args(argv)
    if args.build:
        return build()
    if args.build_v6:
        return build_v6()
    if args.dump:
        if not (REPO / POLYGONS[args.polygons][0] / "old_wards.csv").exists():
            print("run --build first", file=sys.stderr)
            return 2
        return _patch_108(args.polygons).dump(args.dump)
    if args.evaluate:
        return _patch_108(args.polygons).evaluate(args.out_dir, args.resamples)
    ap.error("choose a stage")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
