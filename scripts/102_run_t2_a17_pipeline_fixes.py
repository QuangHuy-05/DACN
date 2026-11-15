"""A17: pipeline fixes of report 53 (no new data), rebuilt end to end on Data 07 and TB729 (development set).

One process per configuration (memory), then a summary step:

    python -m scripts.102_run_t2_a17_pipeline_fixes --prepare            # label-free: street-name universe, GADM v4
    python -m scripts.102_run_t2_a17_pipeline_fixes --config none        # must reproduce the stored A13/A14 numbers
    python -m scripts.102_run_t2_a17_pipeline_fixes --config gadm        # P-1
    python -m scripts.102_run_t2_a17_pipeline_fixes --config rewrite     # P-2/P-3
    python -m scripts.102_run_t2_a17_pipeline_fixes --config all         # P-1 + P-2/P-3 + P-5 (lane)
    python -m scripts.102_run_t2_a17_pipeline_fixes --summarise --out-dir data/processed/evaluation/sprint04/t2_a17_pipeline_fixes_20261108_v1

Each configuration rebuilds A2 -> A8 v3 -> A12 -> A13 on Data 07 (out-of-fold K = 5, L2), freezes the A14 parameters
again on its own Data 07 numbers, and scores TB729 (L2-TB) with B1 (name in text) added.  A15 is not used.
Per-row outcomes are kept in data/interim; data/processed gets counts only.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import dataclasses
import importlib
import json
from pathlib import Path
import re
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S95 = importlib.import_module("scripts.95_run_t2_tb729_external")
RR, GS, X, V, G, C, H = S95.RR, S95.GS, S95.X, S95.V, S95.G, S95.C, S95.H

from src.data import osm_boundaries as B  # noqa: E402
from src.evaluation import t2_a17_fixes as F  # noqa: E402
from src.evaluation import t2_parity_side as PS  # noqa: E402
from src.evaluation import t2_transfer_posthoc as P  # noqa: E402
from src.evaluation import t2_lookup as TL  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

WORK = Path("data/interim/evaluation/a17_pipeline_fixes_20261108")
NAMES = Path("data/interim/osm/a17_street_names_v1")
GADM_V4 = Path("data/interim/osm/geo_reverse_s4_v4_a17")
D07_EXTRA = Path("data/interim/osm/a17_data07_streets_extra_v1")
TB_STREETS_REWRITE = Path("data/interim/osm/tb729_streets_a17_v1")
BANK_CANDIDATES = Path("data/interim/annotation/sprint04/bank_branches_s4_v1/candidates.csv")
CONFIGS = {"none": set(), "gadm": {"gadm"}, "rewrite": {"rewrite"}, "all": {"gadm", "rewrite", "lane"}}
CI_SEED = S95.CI_SEED


# ---------------------------------------------------------------------------------------------- prepare (label-free)

def build_name_universe() -> dict:
    """Street keys of OSM highway names (last version <= cutoff, visible) and of the address snapshot."""
    import osmium

    out = REPO / NAMES
    if (out / "street_keys.txt").exists():
        keys = set((out / "street_keys.txt").read_text(encoding="utf-8").split("\n")) - {""}
        return {"keys": len(keys), "cached": True}
    pbf = REPO / GS.OSM_PBF
    hw, cur, best = set(), None, None
    for way in osmium.FileProcessor(str(pbf), osmium.osm.WAY):
        if way.id != cur:
            if best:
                hw.add(best)
            cur, best = way.id, None
        if way.timestamp > B.CUTOFF_TIME:
            continue
        best = None
        if way.visible and way.tags.get("highway") in G.HIGHWAY_VALUES and way.tags.get("name"):
            best = street_key(B.nfc(way.tags.get("name")))
    if best:
        hw.add(best)
    snap = {street_key(r.get("TenDuong", "")) for r in TL.read_csv_rows(REPO / RR.OSM_OLD_SNAPSHOT, ("TenDuong",))}
    keys = (hw | snap) - {""}
    out.mkdir(parents=True, exist_ok=False)
    (out / "street_keys.txt").write_text("\n".join(sorted(keys)), encoding="utf-8")
    report = {"highway_name_keys": len(hw), "snapshot_street_keys": len(snap - {""}), "union": len(keys),
              "view": "highway ways, last version <= 2025-06-30, visible; address snapshot TenDuong",
              "pbf_sha256": RR.sha256_file(pbf)}
    RR.dump_json(out / "build_report.json", report)
    return report


def universe() -> set[str]:
    return set((REPO / NAMES / "street_keys.txt").read_text(encoding="utf-8").split("\n")) - {""}


def build_gadm_v4(table) -> dict:
    out = REPO / GADM_V4
    if (out / "old_wards.csv").exists():
        return json.loads((out / "build_report.json").read_text(encoding="utf-8"))
    rows = G.read_gadm_adm3(REPO / GS.GADM_GPKG)
    v3 = GS.read_rows(REPO / GS.INTERIM_V3 / "old_wards.csv")
    if len(v3) != len(rows) or any(a["relation_id"] != b["GID_3"] for a, b in zip(v3, rows)):
        raise SystemExit("v3 old_wards rows are not aligned with the GADM rows")
    added, counts = F.gadm_type_free_rows({e.old_key for e in table.edges}, rows, G.gadm_key, G.edge_compare_key)
    by_row = {i: k for k, i in added.items()}
    out_rows = []
    for i, (r, g) in enumerate(zip(v3, rows)):
        r = dict(r)
        if i in by_row:
            geom = g["geometry"]
            valid = geom is not None and geom.is_valid and not geom.is_empty and geom.geom_type in ("Polygon", "MultiPolygon")
            r.update({"resolution": G.RESOLVED, "basis": "GADM_TYPE_FREE_UNIQUE", "key": "|".join(by_row[i]),
                      "status": B.STATUS_BUILT if valid else B.STATUS_INVALID,
                      "area_km2": B.area_km2(geom) if valid else "", "wkb_hex": geom.wkb_hex if valid else ""})
        out_rows.append(r)
    out.mkdir(parents=True, exist_ok=False)
    RR.write_csv(out / "old_wards.csv", out_rows, list(out_rows[0]))
    report = {"created_at": RR.now_iso(), "rule": F.RULE_VERSION, "type_free": counts,
              "resolved_v3": sum(r["resolution"] == G.RESOLVED for r in v3),
              "resolved_v4": sum(r["resolution"] == G.RESOLVED for r in out_rows),
              "note": "GADM terms: academic use, no redistribution; polygons only in data/interim (gitignored)"}
    RR.dump_json(out / "build_report.json", report)
    return report


def prepare() -> int:
    names = build_name_universe()
    from src.evaluation import t2_lookup as L
    table = L.T2Table.load(REPO / Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2"))
    gadm = build_gadm_v4(table)
    uni = universe()
    counts = {}
    # label-free rewrite counts on the inputs (new part only)
    for name, streets in (
        ("tb729", [X.parse_new(r["new_address_part"]).street
                   for r in TL.read_csv_rows(REPO / S95.TB729_DIR / "candidates.csv", ("new_address_part",))]),
        ("a15_new_part_only", [__import__("src.evaluation.t2_external_bank", fromlist=["x"]).new_query(r["new_text"])[0].street
                               for r in TL.read_csv_rows(REPO / BANK_CANDIDATES, ("new_text",))]
         if (REPO / BANK_CANDIDATES).exists() else [])):
        counts[name] = dict(Counter(F.resolve_street(s, uni)[1] for s in streets))
    print(json.dumps({"names": names, "gadm_v4": gadm, "rewrite_status": counts}, ensure_ascii=False, indent=1))
    return 0


# ---------------------------------------------------------------------------------------------- one configuration

def lane_aware_parse(orig, uni: set[str], rewrite: bool, lane: bool, log: Counter):
    """Wrapper of X.parse_new: street rewrite (P-2/P-3) and lane geometry (P-5)."""
    def parse(text, province=X.PROVINCE):
        q = orig(text, province)
        if lane and q.kind == X.KIND_LANE:
            ms = list(X.NEW_WARD_RE.finditer(" ".join(str(text).split())))
            head = " ".join(str(text).split())[:ms[-1].start()] if ms else ""
            seg = next((s.strip() for s in head.split(",") if X.LANE_RE.match(s.strip()) or re.search(r"\bngõ\b", s, re.I)), "")
            seg = re.sub(r"^(?:số\s*)?\d+[a-zA-Z]?\s+", "", seg, flags=re.I)
            cands = {street_key(seg), street_key(re.sub(r"\b(?:phố|đường)\s+", "", seg, flags=re.I))} - {""}
            hit = sorted(c for c in cands if c in uni)
            if hit:
                log["lane_own_geometry"] += 1
                return dataclasses.replace(q, kind=X.KIND_STREET, street=hit[0], house="")
            log["lane_blocked"] += 1
            return dataclasses.replace(q, street="")  # no lane geometry: the main street must not answer
        if rewrite and q.street:
            s, status = F.resolve_street(q.street, uni)
            log[f"tb729_street_{status}"] += 1
            return dataclasses.replace(q, street=s)
        return q
    return parse


def rebuild_data07(run, fixes: set, uni: set, log: Counter):
    """A2 -> A8 v3 -> A12 -> A13 on Data 07 under the fixes, then the A14 freeze (reproduction checks recorded only).

    Returns (preflight, A2 reproduction flags, gate, usable-geometry rows on L2, frozen parameter rows, Data 07 ref).
    The caller sets GS.INTERIM_V3 before constructing ``run`` when the GADM fix is on.
    """
    ax, geo = run.ax, run.ax.geo
    base = geo.base
    orig_load = base.load_inputs

    def load_inputs():
        orig_load()
        if "rewrite" in fixes:
            new = []
            for h, s in base.house_street_new:
                s2, status = F.resolve_street(s, uni)
                log[f"data07_street_{status}"] += 1
                new.append((h, s2))
            base.house_street_new = new
    base.load_inputs = load_inputs
    base.load_inputs()
    pre = base.preflight()
    base.indexes = base.build_indexes()
    base.default_main_silent = base.baseline_main_summary["silent_errors"]
    base.run()
    geo.v2.prepare()
    repro_a2 = {k: v["ok"] for k, v in geo.v2.reproduce().items()}
    geo.load_geometry()
    if "rewrite" in fixes:
        add_missing_street_lines(geo, base, log)
    gate = geo.gate()
    geo.build_systems()
    ax.build_layers()
    ax.build_systems()
    ax.a12_systems = ax.systems
    ax.build_axis_layers()
    ax.build_all_systems()
    geo_usable = sum(ge.usable for ge in geo.ges["L2"])
    frozen = run.freeze_parameters()
    ref = run.data07_reference()
    return pre, repro_a2, gate, geo_usable, frozen, ref


def run_config(name: str, resamples: int) -> int:
    fixes = CONFIGS[name]
    out = REPO / WORK / name
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    t0 = time.time()
    uni = universe() if fixes & {"rewrite", "lane"} else set()
    if "gadm" in fixes:
        GS.INTERIM_V3 = GADM_V4  # GeoRun reads the old-ward polygons from here
    if fixes & {"rewrite", "lane"}:
        S95.STREETS_INTERIM = TB_STREETS_REWRITE
    log = Counter()
    run = S95.ExternalRun(argparse.Namespace(out_dir=out / "_unused", resamples=resamples, layers_only=False))
    ax, geo = run.ax, run.ax.geo
    base = geo.base
    run.t0 = ax.t0 = geo.t0 = t0

    pre, repro_a2, gate, geo_usable, frozen, ref = rebuild_data07(run, fixes, uni, log)

    # TB729 (development set)
    if fixes & {"rewrite", "lane"}:
        X.parse_new = lane_aware_parse(X.parse_new, uni, "rewrite" in fixes, "lane" in fixes, log)
    run.load_tb729()
    run.build_streets()
    run.ward_geometry()
    run.build_layers()
    run.score()

    d07 = {}
    for _, _, _, refname in S95.TRANSFER:
        if refname is None:
            continue
        recs = ax.systems[("L2", refname)]["rec"]
        d07[refname] = {base.rows07[r["i"]]["ID_Node"] if "i" in r else base.rows07[k]["ID_Node"]:
                        [int(r["answered"]), int(r["correct"]), r["cluster"]] for k, r in enumerate(recs)}
    tb = {}
    for sysname, _, _, _ in S95.TRANSFER:
        recs = run.results[(S95.MAIN_LEAK, sysname)]
        tb[sysname] = {run.tb[i]["row_id"]: [int(recs[i]["answered"]), int(recs[i]["correct"]), run.clusters[i]]
                       for i in run.scored}
    # B1 on village rows, added to INDEX+GEOM and VOTE-AXIS
    b1 = {}
    for i in run.scored:
        q, cands = run.queries[i], run.cands[i][0]
        if q.kind == X.KIND_NO_STREET and len(cands) >= 2:
            text = run.tb[i]["new_address_part"]
            ms = list(X.NEW_WARD_RE.finditer(text))
            names = {c.key: re.sub(r"^(phường|xã|thị trấn)\s+", "", c.key[2]) for c in cands}
            k = PS.name_in_text(text[:ms[-1].start()] if ms else "", names)
            if k is not None:
                b1[run.tb[i]["row_id"]] = int(k == run.gold[i].key)
    for sysname in (G.SYS_INDEX_GEOM, C.SYS_VOTE + H.AXIS_SUFFIX):
        rows = {rid: list(v) for rid, v in tb[sysname].items()}
        for rid, ok in b1.items():
            if not rows[rid][0]:
                rows[rid][0], rows[rid][1] = 1, ok
        tb[sysname + "+B1"] = rows
    out.mkdir(parents=True)
    RR.dump_json(out / "outcomes.json", {
        "config": name, "fixes": sorted(fixes), "elapsed_s": round(time.time() - t0, 1),
        "label_free": {**log, "data07_rows_geometry_usable_L2": geo_usable,
                       "data07_old_polygons": len(geo.old_poly), "gate_summary": gate.get("summary", {})},
        "preflight_ok": all(v["ok"] for v in pre.values()), "a2_reproduction_ok": repro_a2,
        "data07": d07, "tb729": tb})
    print(json.dumps({"config": name, "elapsed_s": round(time.time() - t0, 1), "label_free": dict(log),
                      "geo_usable": geo_usable}, ensure_ascii=False))
    return 0


def add_missing_street_lines(geo, base, log: Counter) -> None:
    """Street geometry for rewritten Data 07 keys that the A8 cache does not hold (read once, data/interim)."""
    import shapely

    wanted = {street_key(s) for _, s in base.house_street_new} - {""}
    missing = wanted - set(geo.lines)
    log["data07_keys_missing_geometry"] = len(missing)
    d = REPO / D07_EXTRA
    if missing and not (d / "streets.csv").exists():
        pbf = REPO / GS.OSM_PBF
        exclude = G.way_element_ids({r["ID_Node"] for r in base.rows07} | base.diff_ids)
        streets, _, _, _ = G.read_street_and_building_ways(pbf, missing, exclude)
        nodes = B.read_nodes(pbf, {int(x) for _, refs in streets.values() for x in refs})
        rows = []
        for wid, (key, refs) in sorted(streets.items()):
            coords = nodes.coords(refs, "old")
            if coords is not None and len(coords) >= 2:
                rows.append({"way_id": wid, "street_key": key, "wkb_hex": shapely.LineString(coords).wkb_hex})
        d.mkdir(parents=True, exist_ok=True)
        RR.write_csv(d / "streets.csv", rows, ["way_id", "street_key", "wkb_hex"])
    if (d / "streets.csv").exists():
        for r in GS.read_rows(d / "streets.csv"):
            if r["street_key"] in missing:
                geo.lines[r["street_key"]].append(shapely.from_wkb(bytes.fromhex(r["wkb_hex"])))
                log["data07_extra_way_lines"] += 1


# ---------------------------------------------------------------------------------------------- summary

def summarise(out_dir: Path) -> int:
    out = REPO / out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    res = {c: json.loads((REPO / WORK / c / "outcomes.json").read_text(encoding="utf-8"))
           for c in CONFIGS if (REPO / WORK / c / "outcomes.json").exists()}
    if "none" not in res:
        raise SystemExit("config none missing")
    rows, checks = [], []
    # reproduction: config none must equal the stored A13 (Data 07) and A14 (TB729) numbers
    a13 = {r["system"]: r for r in GS.read_rows(REPO / S95.A13_RUN / "tables/a13_main.csv") if r["leak_filter"] == "L2"}
    a14 = {r["system"]: r for r in GS.read_rows(REPO / S95.DEFAULT_OUT / "tables/a14_main.csv") if r["leak_filter"] == "L2-TB"}
    for sysname, v in res["none"]["tb729"].items():
        if sysname in a14:
            got = (sum(x[0] for x in v.values()), sum(x[1] for x in v.values()))
            want = (int(a14[sysname]["answered"]), int(a14[sysname]["correct"]))
            checks.append({"check": f"tb729:{sysname}", "expected": want, "observed": got, "ok": got == want})
    for sysname, v in res["none"]["data07"].items():
        if sysname in a13:
            got = (sum(x[0] for x in v.values()), sum(x[1] for x in v.values()))
            want = (int(a13[sysname]["answered"]), int(a13[sysname]["correct"]))
            checks.append({"check": f"data07:{sysname}", "expected": want, "observed": got, "ok": got == want})
    for cfg, r in res.items():
        for ds in ("data07", "tb729"):
            for sysname, v in r[ds].items():
                base = res["none"][ds].get(sysname)
                ids = sorted(v)
                a = [v[i][0] for i in ids]
                c = [v[i][1] for i in ids]
                cl = [v[i][2] for i in ids]
                row = {"config": cfg, "dataset": ds, "system": sysname, "rows": len(ids), "answered": sum(a),
                       "correct": sum(c), "silent_errors": sum(a) - sum(c), "coverage": round(sum(a) / len(ids), 4),
                       "accuracy_when_answered": round(sum(c) / sum(a), 4) if sum(a) else None,
                       "macro_cluster_accuracy": None if not sum(a) else round(P.macro_accuracy(c, a, cl), 4)}
                if base is not None and cfg != "none":
                    ba = [base[i][0] for i in ids]
                    bc = [base[i][1] for i in ids]
                    bs = [x - y for x, y in zip(ba, bc)]
                    s = [x - y for x, y in zip(a, c)]
                    for metric, new, old in (("answered", a, ba), ("correct", c, bc), ("silent", s, bs)):
                        t = P.cluster_sign_flip(new, old, cl, seed=CI_SEED)
                        row[f"delta_{metric}"] = sum(new) - sum(old)
                        row[f"signflip_p_{metric}"] = round(t["p_value"], 4)
                        row[f"clusters_changed_{metric}"] = t["nonzero_clusters"]
                rows.append(row)
    out.mkdir(parents=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    RR.write_csv(out / "a17_systems.csv", rows, fields)
    RR.write_csv(out / "a17_reproduction.csv", [{**c, "expected": "/".join(map(str, c["expected"])),
                                                  "observed": "/".join(map(str, c["observed"]))} for c in checks],
                 ["check", "expected", "observed", "ok"])
    lf = [{"config": c, "count": k, "value": json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v}
          for c, r in res.items() for k, v in sorted(r["label_free"].items())]
    RR.write_csv(out / "a17_label_free.csv", lf, ["config", "count", "value"])
    RR.dump_json(out / "run_manifest.json", {
        "package": "A17 (report 54)", "status": "DEV_EXPERIMENT", "rule_version": F.RULE_VERSION,
        "configs": {c: sorted(f) for c, f in CONFIGS.items()},
        "data": "Data 07 L2 out-of-fold K = 5 (systems rebuilt per config); TB729 L2-TB development set; A15 not used",
        "reproduction_all_ok": all(c["ok"] for c in checks),
        "outputs": {p.name: RR.sha256_file(p) for p in sorted(out.glob("*.csv"))},
        "source_sha256": {p: RR.sha256_file(REPO / p) for p in ("src/evaluation/t2_a17_fixes.py",
                                                                "scripts/102_run_t2_a17_pipeline_fixes.py")}})
    for r in rows:
        print({k: r[k] for k in ("config", "dataset", "system", "answered", "correct", "silent_errors")},
              {k: v for k, v in r.items() if k.startswith(("delta", "signflip"))})
    print("reproduction ok:", all(c["ok"] for c in checks), [c for c in checks if not c["ok"]])
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--config", choices=sorted(CONFIGS))
    ap.add_argument("--summarise", action="store_true")
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--resamples", type=int, default=10_000)
    args = ap.parse_args(argv)
    if args.prepare:
        return prepare()
    if args.config:
        return run_config(args.config, args.resamples)
    if args.summarise:
        return summarise(args.out_dir)
    ap.error("choose --prepare, --config or --summarise")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
