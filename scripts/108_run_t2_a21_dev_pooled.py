"""A21: pooled development-set selection (X0) and five no-download layers X1-X5 for T2 new -> old (report 61).

Stages (one process per dump; each dump re-runs the A18 `full` pipeline of its set and pickles per-row layers):

    python -m scripts.108_run_t2_a21_dev_pooled --dump tb729
    python -m scripts.108_run_t2_a21_dev_pooled --dump a15
    python -m scripts.108_run_t2_a21_dev_pooled --dump a19
    python -m scripts.108_run_t2_a21_dev_pooled --extract-places        # X1: named OSM features, cutoff view
    python -m scripts.108_run_t2_a21_dev_pooled --evaluate --out-dir data/processed/evaluation/sprint04/t2_a21_dev_pooled_20261110_v1

TB729, A15 and A19 are DEVELOPMENT sets (each already scored once).  Dumps, place features and per-row outcomes stay in
data/interim (addresses, GADM-derived polygons); data/processed gets counts only.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import importlib
import json
from pathlib import Path
import pickle
import re
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

WORK = Path("data/interim/evaluation/a21_dev_pooled_20261110")
MAIN = "L2-TB"
DECLARATION = "docs/sprints/sprint_04/61_a21_dev_pooled_declaration.md"


def _modules():
    S103 = importlib.import_module("scripts.103_run_t2_a18_coverage")
    return S103


def _collect(run, ds: str, scored: list[int], b1: dict, head_of, S95) -> dict:
    """Per-row layers and per-ward polygons of one development set (gold kept for offline scoring)."""
    G = S95.G
    rows = []
    scored_set = set(scored)
    for i in range(len(run.tb)):
        q = run.queries[i]
        cands, reason = run.cands[i]
        default = run.resolve(MAIN, i, S95.SYS_DEFAULT, None, "default")
        rows.append({
            "dataset": ds, "row_id": run.tb[i]["row_id"], "cluster": run.clusters[i], "code": run.codes[i],
            "kind": q.kind, "house": q.house, "street": q.street, "province": q.province,
            "cands": tuple(cands), "lookup_reason": reason, "gold": run.gold[i].key, "gold_status": run.gold[i].status,
            "scored": i in scored_set, "L": run.layers[MAIN][i], "b1": b1.get(i), "head": head_of(i),
            "default_key": default.answer.key if default.answer is not None else None,
        })
    codes = {r["code"] for r in rows if r["code"] and r["code"] in run.cmap}
    geo = {}
    for code in codes:
        geo[code] = {"new": run.new_poly.get(code), "cands": run.cand_polys(code),
                     "status": run.wq[code].status if code in run.wq else None,
                     "comp_key": run.comp[code][0] if code in run.comp else None}
    streets = {S95.street_key(r["street"]) for r in rows if r["street"]} - {""}
    lines = {k: list(run.lines.get(k, [])) for k in streets}
    return {"dataset": ds, "rows": rows, "geo": geo, "lines": lines, "frozen": copy.deepcopy(run.frozen),
            "buffers": tuple(G.buffers()), "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")}


def dump(ds: str) -> int:
    out = REPO / WORK / f"dump_{ds}.pkl"
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    S103 = _modules()
    S95, S102, V, X, A = S103.S95, S103.S102, S103.V, S103.X, S103.A
    t0 = time.time()
    V.choose_operating_point = A.make_selector(0.10)  # A18 `full`: H3 objective (risk <= 10%) + H2 union polygons
    log = Counter()
    if ds == "tb729":
        uni = S102.universe()
        S103.GS.INTERIM_V3 = S102.GADM_V4
        S95.STREETS_INTERIM = S102.TB_STREETS_REWRITE
        run = S95.ExternalRun(argparse.Namespace(out_dir=REPO / WORK / "_unused", resamples=1000, layers_only=False))
        run.t0 = run.ax.t0 = run.ax.geo.t0 = t0
        S102.rebuild_data07(run, S103.A17_FIXES, uni, log)
        X.parse_new = S102.lane_aware_parse(X.parse_new, uni, True, False, log)
        S103.install_h2(run, log)
        run.load_tb729()
        run.build_streets()
        run.ward_geometry()
        run.build_layers()
        run.score()
        b1 = S103.tb729_b1(run)

        def head_of(i):
            text = run.tb[i]["new_address_part"]
            ms = list(X.NEW_WARD_RE.finditer(text))
            return text[:ms[-1].start()] if ms else ""
        data = _collect(run, ds, list(run.scored), b1, head_of, S95)
    elif ds == "a15":
        S99 = importlib.import_module("scripts.99_run_t2_bank_external")
        run = S99.BankRunA17(argparse.Namespace(out_dir=REPO / WORK / "_unused", resamples=1000, answers_only=True,
                                                layers_only=False, system_set="a17"))
        S103.install_h2(run, log)
        run.prepare()
        run.score()
        b1 = {i: k for i, k in enumerate(run.b1) if k is not None}
        data = _collect(run, ds, list(run.scored), b1, lambda i: run.parsed_new[i].head, S95)
    elif ds == "a19":
        S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")
        args = argparse.Namespace(out_dir=REPO / WORK / "_unused", resamples=1000, answers_only=False,
                                  layers_only=False, system_set="a17")
        run = S104.Bank2RunA19(args)
        run.prepare_both_configs()
        run.score_config("full", set())
        b1 = {i: k for i, k in enumerate(run.b1) if k is not None}
        data = _collect(run, ds, list(run.scored), b1, lambda i: run.parsed_new[i].head, S95)
    else:
        raise ValueError(ds)
    data["log"] = dict(log)
    data["elapsed_s"] = round(time.time() - t0, 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as fh:
        pickle.dump(data, fh, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps({"dataset": ds, "rows": len(data["rows"]), "scored": sum(r["scored"] for r in data["rows"]),
                      "wards": len(data["geo"]), "elapsed_s": data["elapsed_s"]}, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dump", choices=("tb729", "a15", "a19"))
    ap.add_argument("--extract-places", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--resamples", type=int, default=10_000)
    args = ap.parse_args(argv)
    if args.dump:
        return dump(args.dump)
    if args.extract_places:
        return extract_places()
    if args.evaluate:
        return evaluate(args.out_dir, args.resamples)
    ap.error("choose a stage")
    return 2


PBF = Path("data/raw/osm/vietnam-internal.osh.pbf")
PLACES = WORK / "places.pkl"


def extract_places() -> int:
    """X1: named place nodes and named closed landuse/place ways in the cutoff view (last version <= 2025-06-30)."""
    import numpy as np
    import osmium
    import shapely

    from src.data import osm_boundaries as B
    from src.evaluation import t2_a21_dev as D

    out = REPO / PLACES
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    pbf = str(REPO / PBF)
    t0 = time.time()
    # nodes: ids with a place tag in any version, then the true last version <= cutoff of those ids
    cand = {n.id for n in osmium.FileProcessor(pbf, osmium.osm.NODE).with_filter(osmium.filter.KeyFilter("place"))}
    best = {}
    for n in osmium.FileProcessor(pbf, osmium.osm.NODE).with_filter(osmium.filter.IdFilter(sorted(cand))):
        if n.timestamp > B.CUTOFF_TIME:
            continue
        best[n.id] = ((n.tags.get("place"), n.tags.get("name"), n.location.lon, n.location.lat)
                      if n.visible and n.location.valid() else None)
    feats, counts = [], Counter()
    for nid, v in best.items():
        if v and v[0] in D.PLACE_NODE_VALUES and v[1]:
            name = B.nfc(v[1])
            feats.append({"osm": f"node/{nid}", "kind": f"place={v[0]}", "name": name,
                          "bare": D.bare_place_name(name), "geom": shapely.Point(v[2], v[3])})
            counts[f"node place={v[0]}"] += 1
    # ways: last version <= cutoff, visible, named, closed, landuse or place in the declared lists
    ways, cur, rec = {}, None, None
    for way in osmium.FileProcessor(pbf, osmium.osm.WAY):
        if way.id != cur:
            if rec is not None:
                ways[cur] = rec
            cur, rec = way.id, None
        if way.timestamp > B.CUTOFF_TIME:
            continue
        rec = None
        if not way.visible:
            continue
        tags = way.tags
        name, landuse, place = tags.get("name"), tags.get("landuse"), tags.get("place")
        if not name or not (landuse in D.AREA_LANDUSE_VALUES or place in D.PLACE_NODE_VALUES):
            continue
        refs = np.fromiter((n.ref for n in way.nodes), dtype=np.int64)
        if len(refs) >= 4 and refs[0] == refs[-1]:
            rec = (B.nfc(name), f"landuse={landuse}" if landuse in D.AREA_LANDUSE_VALUES else f"place={place}", refs)
    if rec is not None:
        ways[cur] = rec
    nodes = B.read_nodes(REPO / PBF, {int(x) for _, _, refs in ways.values() for x in refs})
    dropped = 0
    for wid, (name, kind, refs) in ways.items():
        coords = nodes.coords(refs, "old")
        if coords is None or len(coords) < 4:
            dropped += 1
            continue
        poly = shapely.Polygon(coords)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if poly.is_empty:
            dropped += 1
            continue
        feats.append({"osm": f"way/{wid}", "kind": kind, "name": name, "bare": D.bare_place_name(name), "geom": poly})
        counts[f"way {kind}"] += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    report = {"created_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "pbf": str(PBF), "view": "last version <= 2025-06-30",
              "features": len(feats), "counts": dict(sorted(counts.items())), "ways_dropped_missing_nodes": dropped,
              "elapsed_s": round(time.time() - t0, 1), "note": "data/interim only; relations (multipolygons) not used"}
    with out.open("wb") as fh:
        pickle.dump({"features": feats, "report": report}, fh, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


# ---------------------------------------------------------------------------
# Evaluation (X0-X5), offline on the dumps
# ---------------------------------------------------------------------------

DATASETS = ("tb729", "a15", "a19")
SYSTEMS = (("T2-GEO-GEOM", "a8"), ("T2-GEO-INDEX+GEOM", "a8"), ("T2-COMBO-CONSENSUS", "a12"),
           ("T2-COMBO-VOTE-AXIS", "a12"))
PRIMARY = "T2-COMBO-VOTE-AXIS"
SET_BUFFER, SET_MIN_LEN = 50, 30.0
B1_PREFIX = re.compile(r"^(phường|xã|thị trấn)\s+")


class Evaluator:
    def __init__(self, resamples: int):
        from src.evaluation import t2_a18_coverage as A
        from src.evaluation import t2_a21_dev as D
        from src.evaluation import t2_b1_guard as BG
        from src.evaluation import t2_geo_combo as C
        from src.evaluation import t2_geo_reverse as G
        from src.evaluation import t2_transfer_posthoc as P
        self.A, self.D, self.BG, self.C, self.G, self.P = A, D, BG, C, G, P
        G.use_profile("gadm")
        self.resamples = resamples
        self.dumps = {}
        for ds in DATASETS:
            with (REPO / WORK / f"dump_{ds}.pkl").open("rb") as fh:
                self.dumps[ds] = pickle.load(fh)
        self.rows = [r for ds in DATASETS for r in self.dumps[ds]["rows"] if r["scored"]]
        self.geo = {(ds, c): g for ds in DATASETS for c, g in self.dumps[ds]["geo"].items()}
        self.folds = D.cluster_folds(r["cluster"] for r in self.rows)
        for r in self.rows:
            r["fold"] = self.folds[r["cluster"]]
        self.grids, self.ans = {}, {}
        for name, kind in SYSTEMS:
            fam = name.replace("-AXIS", "")
            grid = G.param_grid(fam) if kind == "a8" else C.param_grid(fam)
            self.grids[name] = grid
            self.ans[name] = [[self._apply(kind, fam, r["L"], p) for r in self.rows] for p in grid]
        self.frozen_index = {name: {ds: self.grids[name].index(self.dumps[ds]["frozen"][name]) for ds in DATASETS}
                             for name, _ in SYSTEMS}
        self._row_features()

    def _apply(self, kind, fam, L, p):
        ans, _ = (self.G.apply_family(L.ev, L.ge, fam, p) if kind == "a8" else self.C.apply_family(L, fam, p))
        return ans.key if ans is not None else None

    def _row_features(self):
        C, BG = self.C, self.BG
        for r in self.rows:
            L, cands = r["L"], r["cands"]
            measurable = C.geometry_measurable(L.ge, SET_BUFFER)
            r["lengths"] = dict(L.ge.lengths.get(SET_BUFFER, {})) if measurable else None
            keys = C.touched_keys(L.ge, cands, SET_BUFFER, SET_MIN_LEN)
            r["set_default"] = self.A.set_answer(keys)
            r["support"] = L.ev.decision.support
            names = {c.key: B1_PREFIX.sub("", c.key[2]) for c in cands}
            no_street = r["kind"] == "NO_STREET" and len(cands) >= 2 and not r["lookup_reason"]
            r["b1_block"] = BG.guarded_name_in_text(r["head"], names, BG.MODE_BLOCK) if no_street else None
            r["no_street_eligible"] = no_street
            r["place"] = ("NOT_RUN", ())

    # -- X1 place layer --------------------------------------------------------------------------------
    def attach_places(self) -> dict:
        import shapely
        D = self.D
        path = REPO / PLACES
        if not path.exists():
            return {"status": "NO_PLACES_FILE"}
        with path.open("rb") as fh:
            data = pickle.load(fh)
        feats = [f for f in data["features"] if D.usable_place_name(f["bare"])]
        tree = shapely.STRtree([f["geom"] for f in feats])
        gate, status = 0, Counter()
        for r in self.rows:
            if not r["no_street_eligible"]:
                continue
            g = self.geo.get((r["dataset"], r["code"]))
            if not g or g["new"] is None:
                r["place"] = ("NO_NEW_POLYGON", ())
                status["NO_NEW_POLYGON"] += 1
                continue
            zone = g["new"].buffer(D.NEAR_NEW_WARD_DEG)
            near = [feats[i] for i in tree.query(zone, predicate="intersects")]
            hits = D.match_places(r["head"], near)
            if not hits:
                r["place"] = ("NO_MATCH", ())
                status["NO_MATCH"] += 1
                continue
            gate += 1
            cand_keys = {c.key for c in r["cands"]}
            polys = {k: v for k, v in g["cands"].items() if k in cand_keys}
            st, keys = D.combine_locations([D.locate_feature(f["geom"], polys) for f in hits])
            r["place"] = (st, keys)
            r["place_kinds"] = sorted({f["kind"] for f in hits})
            status[st] += 1
        return {"status": "OK", "features_usable": len(feats), "gate_rows_with_match": gate,
                "outcomes": dict(status), "report": data["report"]}

    # -- outcomes ----------------------------------------------------------------------------------------
    def outcome(self, r, key, opts: dict) -> dict:
        D = self.D
        src = "STREET" if key is not None else ""
        if key is not None and opts.get("guard"):
            if opts["guard"] == "all" or (opts["guard"] == "support1" and r["support"] <= 1):
                if not D.geometry_confirms(key, r["lengths"], SET_MIN_LEN):
                    key, src = None, "GUARD_BLOCKED"
        set_ = None
        if key is None and r["no_street_eligible"]:
            b1 = {"B1": r["b1"], "B1-BLOCK": r["b1_block"]}.get(opts.get("b1"))
            if b1 is not None:
                key, src = b1, opts["b1"]
            elif opts.get("place"):
                st, ks = r["place"]
                if st == "SINGLE":
                    key, src = ks[0], "PLACE"
                elif st == "SET":
                    set_, src = ks, "PLACE_SET"
        if key is None and set_ is None:
            if opts.get("tau") is not None:
                set_ = D.shrink_set(r["lengths"], SET_MIN_LEN, opts["tau"], opts.get("k_initial", 3))
            else:
                set_ = r["set_default"]
        gold = r["gold"]
        has_set = key is None and bool(set_)
        return {"answered": int(key is not None), "correct": int(key is not None and key == gold),
                "set_size": len(set_) if has_set else 0, "set_hit": int(has_set and gold in set_), "source": src,
                "cluster": r["cluster"], "dataset": r["dataset"]}

    def oof_indices(self, name: str, guard=None) -> tuple[list, list]:
        """Grid index per row chosen on the other folds (objective: most answers with risk <= 10%)."""
        import numpy as np
        D = self.D
        grid_ans = self.ans[name]
        chosen = {}
        for f in range(D.K_FOLDS):
            train = [i for i, r in enumerate(self.rows) if r["fold"] != f]
            answered, silent = np.zeros(len(grid_ans)), np.zeros(len(grid_ans))
            for g in range(len(grid_ans)):
                for i in train:
                    k = grid_ans[g][i]
                    r = self.rows[i]
                    if k is not None and guard and (guard == "all" or r["support"] <= 1) \
                            and not D.geometry_confirms(k, r["lengths"], SET_MIN_LEN):
                        k = None
                    if k is not None:
                        answered[g] += 1
                        silent[g] += int(k != r["gold"])
            chosen[f] = self.A.coverage_operating_point(answered, silent, len(train), 0.0, D.RISK_MAX)
        return ([chosen[r["fold"]] for r in self.rows],
                [json.dumps(self.grids[name][chosen[f]], sort_keys=True) for f in range(D.K_FOLDS)])

    def frozen_indices(self, name: str) -> list:
        return [self.frozen_index[name][r["dataset"]] for r in self.rows]

    def run_config(self, name: str, gidx: list, opts: dict) -> list[dict]:
        return [self.outcome(r, self.ans[name][gidx[i]][i], opts) for i, r in enumerate(self.rows)]


def metrics(recs: list[dict]) -> dict:
    n = len(recs)
    a = sum(r["answered"] for r in recs)
    c = sum(r["correct"] for r in recs)
    sets = [r for r in recs if r["set_size"]]
    multi = [r for r in sets if r["set_size"] >= 2]
    one = [r for r in sets if r["set_size"] == 1]
    hits_multi = sum(r["set_hit"] for r in multi)
    return {"rows": n, "answered": a, "correct": c, "errors": a - c, "coverage": round(a / n, 4) if n else None,
            "accuracy": round(c / a, 4) if a else None,
            "set_rows": len(multi), "set_hits": hits_multi,
            "set_hit_rate": round(hits_multi / len(multi), 4) if multi else None,
            "mean_set_size": round(sum(r["set_size"] for r in multi) / len(multi), 3) if multi else None,
            "set1_rows": len(one), "set1_hits": sum(r["set_hit"] for r in one),
            "info_coverage": round((a + len(sets)) / n, 4) if n else None,
            "info_correct_rate": (round((c + sum(r["set_hit"] for r in sets)) / (a + len(sets)), 4)
                                  if (a + len(sets)) else None)}


def evaluate(out_dir: Path, resamples: int) -> int:
    if out_dir is None:
        print("--out-dir is required", file=sys.stderr)
        return 2
    out = REPO / out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    t0 = time.time()
    ev = Evaluator(resamples)
    P, D = ev.P, ev.D
    seed = 20261014
    place_info = ev.attach_places()
    table, compare, params_rows, notes = [], [], [], {}

    def add(config: str, system: str, recs: list[dict], ref: list[dict] | None = None):
        for ds in DATASETS + ("pooled",):
            sub = [x for x in recs if ds == "pooled" or x["dataset"] == ds]
            table.append({"config": config, "system": system, "dataset": ds, **metrics(sub)})
        if ref is not None:
            cl = [x["cluster"] for x in recs]
            row = {"config": config, "system": system}
            for m in ("correct", "answered"):
                a, b = [x[m] for x in recs], [x[m] for x in ref]
                row[f"delta_{m}"] = sum(a) - sum(b)
                row[f"p_{m}"] = round(P.cluster_sign_flip(a, b, cl, seed=seed)["p_value"], 4)
            ea = [x["answered"] - x["correct"] for x in recs]
            eb = [x["answered"] - x["correct"] for x in ref]
            row["delta_errors"] = sum(ea) - sum(eb)
            row["p_errors"] = round(P.cluster_sign_flip(ea, eb, cl, seed=seed)["p_value"], 4)
            row["delta_info_rows"] = (sum(int(x["answered"] or x["set_size"] > 0) for x in recs)
                                      - sum(int(x["answered"] or x["set_size"] > 0) for x in ref))
            compare.append(row)

    # X0: Data 07 frozen (A18 `full`, reproduction) and out-of-fold selection on the pooled dev set
    base_d07, base_oof, oof_idx = {}, {}, {}
    for name, _ in SYSTEMS:
        base_d07[name] = ev.run_config(name, ev.frozen_indices(name), {})
        add("D07_FROZEN", name, base_d07[name])
        idx, chosen = ev.oof_indices(name)
        oof_idx[name] = idx
        params_rows += [{"config": "X0", "system": name, "fold": f, "params": p} for f, p in enumerate(chosen)]
        base_oof[name] = ev.run_config(name, idx, {})
        add("X0_OOF", name, base_oof[name], base_d07[name])
    repro = {}
    for name in ("T2-COMBO-VOTE-AXIS", "T2-GEO-INDEX+GEOM"):
        d07b1 = ev.run_config(name, ev.frozen_indices(name), {"b1": "B1"})
        add("D07_FROZEN", name + "+B1", d07b1)
        for ds in DATASETS:
            m = metrics([x for x in d07b1 if x["dataset"] == ds])
            repro[f"{name}+B1/{ds}"] = [m["answered"], m["correct"], m["errors"]]
        for b1 in ("B1", "B1-BLOCK"):
            add("X0_OOF", f"{name}+{b1}", ev.run_config(name, oof_idx[name], {"b1": b1}), d07b1 if b1 == "B1" else None)
    expected = {"T2-COMBO-VOTE-AXIS+B1/tb729": [54, 49, 5], "T2-COMBO-VOTE-AXIS+B1/a15": [111, 101, 10],
                "T2-COMBO-VOTE-AXIS+B1/a19": [138, 127, 11]}
    notes["reproduction"] = {k: {"got": repro[k], "expected": v, "ok": repro[k] == v} for k, v in expected.items()}

    prim_d07, prim_oof = metrics(base_d07[PRIMARY]), metrics(base_oof[PRIMARY])
    oof_risk = prim_oof["errors"] / prim_oof["answered"] if prim_oof["answered"] else 1.0
    use_oof = oof_risk <= D.RISK_MAX and prim_oof["correct"] >= prim_d07["correct"]
    notes["x0_base"] = {"chosen": "X0_OOF" if use_oof else "D07_FROZEN", "oof_risk": round(oof_risk, 4),
                        "oof_correct": prim_oof["correct"], "d07_correct": prim_d07["correct"]}
    base_idx = {name: (oof_idx[name] if use_oof else ev.frozen_indices(name)) for name, _ in SYSTEMS}
    ref_block = ev.run_config(PRIMARY, base_idx[PRIMARY], {"b1": "B1-BLOCK"})
    ref_plain = ev.run_config(PRIMARY, base_idx[PRIMARY], {})

    # X2: guard (selection redone with the guard when the base is OOF)
    for guard in ("all", "support1"):
        for name, _ in SYSTEMS:
            idx = ev.oof_indices(name, guard)[0] if use_oof else base_idx[name]
            add(f"X2_{guard}", name, ev.run_config(name, idx, {"guard": guard}),
                ev.run_config(name, base_idx[name], {}))

    # X1: place layer
    notes["x1"] = place_info
    if place_info.get("status") == "OK":
        notes["x1"]["gate_pass"] = place_info["gate_rows_with_match"] >= 40
        add("X1_PLACE", PRIMARY, ev.run_config(PRIMARY, base_idx[PRIMARY], {"place": True}), ref_plain)
        add("X1_BLOCK+PLACE", PRIMARY + "+B1-BLOCK", ev.run_config(PRIMARY, base_idx[PRIMARY],
                                                                   {"b1": "B1-BLOCK", "place": True}), ref_block)
        add("X1_B1+PLACE", PRIMARY + "+B1", ev.run_config(PRIMARY, base_idx[PRIMARY], {"b1": "B1", "place": True}),
            ev.run_config(PRIMARY, base_idx[PRIMARY], {"b1": "B1"}))
        pl = [r for r in ev.rows if r["place"][0] in ("SINGLE", "SET")]
        notes["x1"]["place_single"] = {"rows": sum(r["place"][0] == "SINGLE" for r in pl),
                                       "correct": sum(r["place"][0] == "SINGLE" and r["place"][1][0] == r["gold"]
                                                      for r in pl)}
        notes["x1"]["place_set"] = {"rows": sum(r["place"][0] == "SET" for r in pl),
                                    "hits": sum(r["place"][0] == "SET" and r["gold"] in r["place"][1] for r in pl)}
        notes["x1"]["by_kind"] = [[list(k), v] for k, v in Counter(
            (",".join(r.get("place_kinds", [])), r["place"][0], r["gold"] in r["place"][1]) for r in pl).most_common(30)]
        notes["x1"]["b1_block_overlap"] = sum(1 for r in pl if r["b1_block"] is not None)

    # X3: set shrinking, tau chosen out of fold on calibration rows (touched 2..k_initial)
    for k_init, label in ((3, "X3a"), (D.SET_K_INITIAL, "X3b")):
        taus = {}
        for f in range(D.K_FOLDS):
            calib = [{"lengths": r["lengths"], "gold": r["gold"]} for r in ev.rows
                     if r["fold"] != f and r["lengths"] is not None]
            taus[f] = D.choose_tau(calib, target=D.SET_HIT_TARGET, min_len=SET_MIN_LEN, k_initial=k_init)
        params_rows += [{"config": label, "system": "tau", "fold": f, "params": json.dumps({"tau": t})}
                        for f, t in taus.items()]
        recs = [ev.outcome(r, ev.ans[PRIMARY][base_idx[PRIMARY][i]][i],
                           {"b1": "B1-BLOCK", "tau": taus[r["fold"]], "k_initial": k_init})
                for i, r in enumerate(ev.rows)]
        add(label, PRIMARY + "+B1-BLOCK", recs, ref_block)

    # X4: ranking inside the default sets of the base primary system (+B1-BLOCK)
    rank = Counter()
    for i, r in enumerate(ev.rows):
        if not ref_block[i]["set_size"]:
            continue
        rank["sets"] += 1
        for mode in ("length", "main"):
            order = D.rank_set(list(r["set_default"]), r["lengths"], r["default_key"], mode)
            rank[f"{mode}_top1"] += int(order[0] == r["gold"])
            rank[f"{mode}_top2"] += int(r["gold"] in order[:2])
        rank[f"size_{len(r['set_default'])}"] += 1
    notes["x4"] = dict(rank)

    # X5: complement diagnosis and relaxed complement for GEOM / INDEX+GEOM
    notes["x5"] = x5(ev, base_idx)

    out.mkdir(parents=True)
    RR = importlib.import_module("scripts.103_run_t2_a18_coverage").RR
    RR.write_csv(out / "a21_systems.csv", table, list(dict.fromkeys(k for r in table for k in r)))
    RR.write_csv(out / "a21_compare.csv", compare, list(dict.fromkeys(k for r in compare for k in r)))
    RR.write_csv(out / "a21_params.csv", params_rows, ["config", "system", "fold", "params"])
    RR.dump_json(out / "a21_notes.json", notes)
    RR.dump_json(out / "run_manifest.json", {
        "package": "A21 (reports 61, 62)", "status": "DEV_EXPERIMENT", "declaration": DECLARATION,
        "rule_version": D.RULE_VERSION, "folds": {"k": D.K_FOLDS, "seed": D.FOLD_SEED, "clusters": len(ev.folds)},
        "rows": {ds: sum(r["dataset"] == ds for r in ev.rows) for ds in DATASETS},
        "elapsed_s": round(time.time() - t0, 1),
        "inputs": {f"dump_{ds}.pkl": RR.sha256_file(REPO / WORK / f"dump_{ds}.pkl") for ds in DATASETS},
        "outputs": {p.name: RR.sha256_file(p) for p in sorted(out.glob("*")) if p.name != "run_manifest.json"},
        "source_sha256": {p: RR.sha256_file(REPO / p) for p in ("src/evaluation/t2_a21_dev.py",
                                                                "scripts/108_run_t2_a21_dev_pooled.py")}})
    print(json.dumps(notes, ensure_ascii=False, indent=1, default=str)[:8000])
    for r in table:
        if r["dataset"] == "pooled":
            print({k: r[k] for k in ("config", "system", "answered", "correct", "errors", "set_rows", "set_hits",
                                     "mean_set_size", "set1_rows", "set1_hits", "info_coverage")})
    for r in compare:
        print(r)
    return 0


def x5(ev, base_idx) -> dict:
    """Rows blocked by a missing old polygon: complement status; relaxed complement (TOO_SMALL / FRAGMENTED kept)."""
    import shapely
    G = ev.G
    stats, summ = Counter(), Counter()
    for i, r in enumerate(ev.rows):
        L = r["L"]
        if L.ge.usable or not (L.ge.unusable_reason or "").startswith("WARD_INCOMPLETE"):
            continue
        g = ev.geo.get((r["dataset"], r["code"]))
        if not g:
            stats["no_geo"] += 1
            continue
        missing = [k for k, v in g["cands"].items() if v is None]
        stats[f"missing_{len(missing) if len(missing) < 3 else '3+'}"] += 1
        if len(missing) != 1 or g["new"] is None:
            continue
        key, comp = G.complement_for(g["new"], g["cands"])
        stats[f"complement_{comp.status}"] += 1
        if comp.status not in ("TOO_SMALL", "FRAGMENTED", G.COMPLEMENT_VALID):
            continue
        rest = g["new"].difference(shapely.union_all([v for v in g["cands"].values() if v is not None]))
        if rest.is_empty:
            continue
        polys = dict(g["cands"])
        polys[key] = rest
        lines = ev.dumps[r["dataset"]]["lines"].get(G.street_key(r["street"]) if r["street"] else "", [])
        lengths, totals, near = G.street_lengths(lines, g["new"], polys, G.buffers())
        ge = G.GeoEvidence(True, "", len(lines), near, lengths, totals, {}, 0, key)
        for name in ("T2-GEO-GEOM", "T2-GEO-INDEX+GEOM"):
            ans, _ = G.apply_family(L.ev, ge, name, ev.grids[name][base_idx[name][i]])
            k = ans.key if ans is not None else None
            tag = f"{name} | {comp.status}"
            summ[f"{tag} | rows"] += 1
            summ[f"{tag} | answered"] += int(k is not None)
            summ[f"{tag} | correct"] += int(k is not None and k == r["gold"])
            summ[f"{tag} | gold_is_complement"] += int(r["gold"] == key)
    return {"blocked_rows": dict(stats), "relaxed": dict(sorted(summ.items()))}


if __name__ == "__main__":
    raise SystemExit(main())
