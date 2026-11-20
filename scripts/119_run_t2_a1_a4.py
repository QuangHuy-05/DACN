"""Declaration 81, A2/A4: unlabeled gates, frozen answers, verified scoring."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import csv
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import t2_a1_a4 as A2
from src.evaluation.t2_lookup import street_key

OUT = REPO / "data/interim/evaluation/a1_a4_20261116"
DATASETS = ("tb729", "a15", "a19", "a24", "c1")
FIELDS = ("dataset", "row_id", "cluster", "code", "kind", "house", "street", "province",
          "cands", "lookup_reason", "scored", "L", "b1", "head")
BUILDER = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
S24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
C1 = importlib.import_module("scripts.118_run_t2_c1_vcb")
CODE = ("scripts/119_run_t2_a1_a4.py", "src/evaluation/t2_a1_a4.py", "tests/test_t2_a1_a4.py")
LEAK_SOURCES = {"tb729": S24.TB729_CANDIDATES, "a15": S24.A15_CANDIDATES,
                "a19": S24.A19_CANDIDATES, "a24": S24.CANDIDATES,
                "c1": C1.BASE / "candidates.csv"}


def sha(path):
    return BUILDER.sha256(Path(path))


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def load(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("rb") as stream:
        return pickle.load(stream)


def dump_path(ds):
    if ds == "c1":
        return OUT / "c1_dump/dump_c1.pkl"
    folder = BUILDER.WORK / "v6" if ds == "a24" else S24.DEV_V6_DIR
    return REPO / folder / f"dump_{ds}.pkl"


def existing_c1():
    """Validate the supplied receipt; A2 stages must never rebuild C1."""
    target = dump_path("c1")
    receipt = target.parent / "reproduction.json"
    if not target.is_file() or not receipt.is_file():
        raise FileNotFoundError("Existing C1 dump and reproduction receipt required")
    check = json.loads(receipt.read_text(encoding="utf-8"))
    if check["status"] != "MATCH" or check["dump_sha256"] != sha(target):
        raise ValueError("C1 dump reproduction/hash mismatch")
    return check


def build_c1():
    target = dump_path("c1")
    if target.exists():
        check = json.loads((target.parent / "reproduction.json").read_text(encoding="utf-8"))
        if check["status"] != "MATCH" or check["dump_sha256"] != sha(target):
            raise ValueError("C1 dump reproduction/hash mismatch")
        return check
    for name, digest in C1.SCORE_HASHES.items():
        if sha(C1.BASE / name) != digest:
            raise ValueError("C1 immutable input mismatch: " + name)
    manifest = json.loads((C1.SCORE_OUT / "run_manifest.json").read_text(encoding="utf-8"))
    frozen = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]
    if manifest["stage"] != "completed" or frozen != manifest["dev_frozen"]:
        raise ValueError("C1/A24 manifest mismatch")
    captured = {}
    original = S24.Bank3RunA24.step

    def capture(self, name, status, **info):
        original(self, name, status, **info)
        if name == "build_layers_v6":
            captured.update(copy.deepcopy({code: {
                "new": self.new_poly.get(code), "cands": self.cand_polys(code),
                "status": self.wq[code].status, "comp_key": self.comp[code][0] if code in self.comp else None}
                for code in self.cmap}))
    try:
        S24.Bank3RunA24.step = capture
        runner, answers, _, _ = C1.recompute_answers(C1.BASE, frozen)
    finally:
        S24.Bank3RunA24.step = original
    stored = json.loads((C1.BASE / "frozen_outcomes_without_gold.json").read_text(encoding="utf-8"))
    C1.verify_recomputed(stored, answers)
    excluded = C1.validate_score_check(C1.BASE, answers, S24.S99.read_rows)
    # Labels enter only the C1 dump reproduction, never the A2 rule or gate.
    runner.tb = S24.S99.read_rows(C1.BASE / "candidates.csv")
    for row in runner.tb:
        row["unit_type"] = "unknown"
    used = C1.used_sites_c1(S24, runner.ax.base.table)
    runner.overlap_used = {i for i, p in enumerate(runner.parsed_new)
        if runner.codes[i] and (p.house or p.street)
        and (runner.codes[i], C1.K.house_key(p.house), C1.K.street_cmp_key(p.street)) in used}
    outcomes = {name: [r["systems"][name] for r in answers] for name in C1.SYSTEMS}
    old_leaks, old_systems = S24.LEAKS, S24.DECLARED_SYSTEMS
    try:
        S24.LEAKS, S24.DECLARED_SYSTEMS = (S24.MAIN_LEAK,), C1.SYSTEMS
        scored = runner.score_all({S24.MAIN_LEAK: outcomes}, excluded)
    finally:
        S24.LEAKS, S24.DECLARED_SYSTEMS = old_leaks, old_systems
    primary = [scored[S24.MAIN_LEAK, "PRIMARY"][i] for i in runner.scored]
    got = (len(primary), sum(r["answered"] for r in primary), sum(r["correct"] for r in primary),
           sum(r["silent"] for r in primary), sum(r["set_size"] >= 2 for r in primary),
           sum(r["set_hit"] for r in primary if r["set_size"] >= 2),
           sum(r["set_size"] == 1 for r in primary), sum(r["set_hit"] for r in primary if r["set_size"] == 1))
    expected = (546, 187, 170, 17, 103, 96, 11, 10)
    if got != expected or len({r["cluster"] for r in primary}) != 408:
        raise ValueError(f"C1 PRIMARY differs from report 79: {got}")
    rows = []
    for i, record in enumerate(runner.tb):
        q, gold = runner.queries[i], runner.gold[i]
        rows.append(dict(dataset="c1", row_id=record["row_id"], cluster=runner.clusters[i], code=runner.codes[i],
            kind=q.kind, house=q.house, street=q.street, province=q.province, cands=runner.cands[i][0],
            lookup_reason=runner.cands[i][1], gold=gold.key, gold_status=gold.status, scored=i in runner.scored,
            L=runner.poly_variants["v6"]["layers"][S24.MAIN_LEAK][i], b1=runner.b1[i], head=runner.parsed_new[i].head))
    data = dict(dataset="c1", rows=rows, geo=captured, lines=dict(runner.lines), frozen=frozen,
                buffers=tuple(S24.G.buffers()))
    places = load(REPO / S24.PLACES_PKL)
    actual = BUILDER.resolve_dump_without_gold(project(data), frozen["systems"]["PRIMARY"], places)
    for i, result in enumerate(actual):
        previous = outcomes["PRIMARY"][i]
        if any(json.loads(json.dumps(result[k])) != json.loads(json.dumps(previous[k]))
               for k in ("key", "set_keys", "source", "answered", "set_size")):
            raise ValueError("C1 projected dump differs from frozen PRIMARY")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        pickle.dump(data, stream, protocol=pickle.HIGHEST_PROTOCOL)
    report = dict(status="MATCH", primary_counts=got, clusters=408, frozen_row_differences=0,
        dump_sha256=sha(target), source_manifest_sha256=sha(C1.SCORE_OUT / "run_manifest.json"),
        source_hashes={name: sha(C1.BASE / name) for name in C1.SCORE_HASHES}, time_utc=now())
    write_json(target.parent / "reproduction.json", report)
    return report


def project(data):
    return {"rows": [{k: r[k] for k in FIELDS} for r in data["rows"]],
            "geo": data["geo"], "lines": data["lines"],
            "buffers": tuple(data.get("buffers", S24.G.BUFFERS_M_GADM))}


def inputs():
    paths = [dump_path(ds) for ds in DATASETS] + [REPO / S24.PLACES_PKL, C1.A24_MANIFEST,
        REPO / S24.S102.NAMES / "street_keys.txt", REPO / S24.GS.OSM_PBF,
        REPO / S24.RR.OSM_OLD_SNAPSHOT, REPO / S24.GS.P1_INTERIM / "element_points.csv"]
    paths += [REPO / p for p in LEAK_SOURCES.values()]
    paths += sorted((REPO / "data/processed/gazetteer/s3_v2").glob("*.csv"))
    return {str(p.relative_to(REPO)): sha(p) for p in paths}


def code_hashes():
    paths = set(CODE) | set(S24.SOURCE_FILES) | {
        "scripts/111_build_t2_dev_pooled_v2.py", "scripts/113_diagnose_t2_a24.py",
        "scripts/118_run_t2_c1_vcb.py"}
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(REPO) and path.suffix == ".py":
                paths.add(path.relative_to(REPO).as_posix())
    return {p: sha(REPO / p) for p in sorted(paths)}


def verify_hashes(hashes):
    for path, digest in hashes.items():
        if sha(REPO / path) != digest:
            raise ValueError("SHA-256 mismatch before gold: " + path)


def scoped_match(row, geometry, catalog):
    import shapely
    from src.data.osm_boundaries import local_metric_geometry
    new = geometry.get("new")
    if new is not None:
        match = A2.unique_match(row["street"], catalog, lambda key: any(g.intersects(new) for g in catalog[key]))
        if match["status"] != "NO_MATCH":
            return {**match, "scope": "NEW", "polygon": new}
    polys = geometry.get("cands", {})
    if not polys or any(polys.get(c.key) is None for c in row["cands"]):
        return dict(status="INCOMPLETE_UNION", name=None, tier="", scope="", polygon=None)
    union = shapely.union_all([polys[c.key] for c in row["cands"]])
    point = union.representative_point()
    project_m = lambda g: local_metric_geometry(g, point.y, point.x)
    buffered = project_m(union).buffer(50)
    match = A2.unique_match(row["street"], catalog,
        lambda key: any(project_m(g).intersects(buffered) for g in catalog[key]))
    return {**match, "scope": "OLD_UNION_50M", "polygon": union}


def extract_catalog(wanted):
    """Only existing OSM history; use legacy cutoff/deletion/node semantics."""
    from shapely.geometry import LineString
    from src.data import osm_boundaries as B
    pbf = REPO / S24.GS.OSM_PBF
    ways, _, _, report = S24.G.read_street_and_building_ways(pbf, wanted, set())
    print(json.dumps(dict(stage="catalog_ways", wanted=len(wanted), ways=len(ways))), flush=True)
    nodes = B.read_nodes(pbf, {int(n) for _, refs in ways.values() for n in refs})
    catalog = defaultdict(list)
    missing = 0
    for key, refs in ways.values():
        coords = nodes.coords(refs, "old")
        if coords is None or len(coords) < 2:
            missing += 1
        else:
            catalog[key].append(LineString(coords))
    return dict(catalog), dict(report, missing_geometry=missing, wanted=len(wanted), keys=len(catalog))


def gate():
    target = OUT / "a2/gate.json"
    if target.exists():
        raise FileExistsError(target)
    repro = existing_c1()
    data = {ds: project(load(dump_path(ds))) for ds in DATASETS}
    config = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    places = load(REPO / S24.PLACES_PKL)
    primary = {ds: BUILDER.resolve_dump_without_gold(d, config, places) for ds, d in data.items()}
    eligible = []
    for ds in DATASETS:
        for row, answer in zip(data[ds]["rows"], primary[ds]):
            if not row["scored"]:
                continue
            geo = data[ds]["geo"].get(row["code"], {})
            bucket = A2.target_bucket(row, answer, geo, len(data[ds]["lines"].get(street_key(row["street"]), [])))
            if bucket in A2.TARGETS:
                eligible.append((ds, row, bucket))
    print(json.dumps(dict(stage="eligible_without_gold", rows=len(eligible), by_dataset=dict(Counter(ds for ds, _, _ in eligible)))), flush=True)
    # The legacy universe includes address tags; highway extraction below removes keys without ways.
    universe = (REPO / S24.S102.NAMES / "street_keys.txt").read_text(encoding="utf-8").splitlines()
    query_keys = [set(A2.street_keys(r["street"])[i] for _, r, _ in eligible) for i in range(3)]
    wanted = {name for name in universe if name and any(k in query_keys[i] for i, k in enumerate(A2.street_keys(name)))}
    catalog, catalog_report = extract_catalog(wanted)
    recovered = []
    for ds, row, bucket in eligible:
        match = scoped_match(row, data[ds]["geo"].get(row["code"], {}), catalog)
        recovered.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"], bucket=bucket, **match))
    counts = {}
    for ds in (*DATASETS, "pooled"):
        subset = [r for r in recovered if ds == "pooled" or r["dataset"] == ds]
        unique = [r for r in subset if r["status"] == "UNIQUE"]
        counts[ds] = dict(eligible=len(subset), unique=len(unique),
            buckets=dict(Counter(r["bucket"] for r in subset)),
            tiers={tier: sum(r["tier"] == tier for r in unique) for tier in A2.TIERS},
            second_scope=sum(r["scope"] == "OLD_UNION_50M" for r in unique),
            ambiguous=sum(r["status"] == "AMBIGUOUS" for r in subset))
    target.parent.mkdir(parents=True, exist_ok=True)
    cache = OUT / "a2/gate_features.pkl"
    with cache.open("xb") as stream:
        pickle.dump(dict(data=data, primary=primary, recovered=recovered, catalog=catalog, config=config), stream)
    report = dict(stage="GATE_NO_LABELS", time_utc=now(), status="GATE_PASS" if counts["pooled"]["unique"] >= 30 else "GATE_FAIL",
        threshold=30, counts=counts, catalog=catalog_report, c1_reproduction=repro,
        input_sha256=inputs(), code_sha256=code_hashes(), features_sha256=sha(cache),
        test_log_sha256=sha(REPO / "data/interim/agent_logs/a2_pure_tests_current.log"))
    write_json(target, report)
    print(json.dumps({k: report[k] for k in ("stage", "status", "counts")}), flush=True)
    return report


def rebuild_layers(row, match, catalog, context):
    """Run unchanged PRIMARY layers with the recovered street and lookup polygon."""
    C, G, H, V, R = S24.C, S24.G, S24.H, S24.V, S24.S95.R
    name, polygon = match["name"], match["polygon"]
    candidates = row["cands"]
    polys = context["geo"].get("cands", {})
    fields = {"province": row["province"], "ward": context["ward"]}
    decision = R.decide_reverse(context["table"], context["index"], "N2", fields, row["house"], name)
    ev = V.build_evidence(context["index"], decision, row["house"], name)
    old_ge = row["L"].ge
    if not old_ge.usable:
        return row["L"]
    lines = catalog[name]
    lengths, totals, near = G.street_lengths(lines, polygon, polys, context["buffers"])
    ge = G.GeoEvidence(True, "", len(lines), near, lengths, totals, {}, 0, old_ge.complement_key)
    if C.is_terminal(ev):
        pe, he = C.PointEvidence("NOT_NEEDED"), C.HNEvidence("NOT_NEEDED")
    else:
        ctx = C.WardContext.build(polygon, polys)
        located = C.locate_points(context["points"].get(name, []), ctx)
        status, line = H.merge_street_line_axis(lines, ctx)
        pe, he = C.point_evidence(located, ev.query), C.hn_evidence(ctx, status, line, located, ev.query)
    return C.RowLayers(ev, ge, pe, he, None)


def inference_context(ds, data, recovered, extra_names=()):
    # Reuse dataset-specific frozen leakage exclusions; never index old-side labels.
    from src.evaluation import t2_reverse as R
    from src.evaluation.t2_lookup import T2Table
    from src.evaluation.leak_guard import normalize_for_overlap
    table = T2Table.load(REPO / "data/processed/gazetteer/s3_v2")
    from src.evaluation.t2_lookup import read_csv_rows
    snapshot = read_csv_rows(REPO / S24.RR.OSM_OLD_SNAPSHOT,
        ("TenDuong", "SoNha", "TinhThanh", "QuanHuyen", "PhuongXa", "ChuoiDiaChi"))
    source = LEAK_SOURCES[ds]
    # The legacy leak filter uses old-side text solely to remove observations;
    # no old administrative unit is matched to the table or supplied to A2.
    with (REPO / source).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"new_address_part", "old_address_part"} if ds == "tb729" else {"new_text", "old_text"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing leakage text columns")
        raw = [{key: r[key] for key in required} for r in reader]
    if ds == "tb729":
        queries = [S24.X.parse_new(r["new_address_part"]) for r in raw]
        texts, pairs = S24.X.leak_sets([r["new_address_part"] for r in raw],
                                     [r["old_address_part"] for r in raw], queries)
    else:
        parsed = [S24.K.new_query(r["new_text"])[1] for r in raw]
        old = [] if ds == "c1" else [S24.K.parse_address(r["old_text"], old=True) for r in raw]
        texts, pairs = S24.K.leak_sets([r["new_text"] for r in raw],
                                     [] if ds == "c1" else [r["old_text"] for r in raw], parsed + old)
    for row in data["rows"]:
        if row["house"] and row["street"]:
            pairs.add((normalize_for_overlap(row["house"]), street_key(row["street"])))
    # Add recovered forms to prevent same-site evidence re-entering after rewriting.
    for match in recovered:
        row = next(r for r in data["rows"] if r["row_id"] == match["row_id"])
        if row["house"] and match["name"]:
            pairs.add((normalize_for_overlap(row["house"]), street_key(match["name"])))
    index = R.build_reverse_street_index(table, snapshot, set(), texts, pairs)
    coords = {r["element_id"]: (float(r["lon"]), float(r["lat"])) for r in S24.GS.read_rows(
        REPO / S24.GS.P1_INTERIM / "element_points.csv") if r["source"] == "snapshot" and r["lon"]}
    points, _ = S24.C.filter_snapshot_points(snapshot, coords, {r["name"] for r in recovered if r["name"]} | set(extra_names), set(), texts, pairs)
    by_street = defaultdict(list)
    for p in points:
        by_street[p.street].append(p)
    return table, index, by_street


def selfcheck():
    """Label-free fidelity check: rebuilding layers with a row's own street must reproduce frozen PRIMARY."""
    target = OUT / "a2/selfcheck.json"
    if target.exists():
        raise FileExistsError(target)
    repro = existing_c1()
    data = {ds: project(load(dump_path(ds))) for ds in DATASETS}
    config = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    places = load(REPO / S24.PLACES_PKL)
    report = {}
    for ds, d in data.items():
        primary = BUILDER.resolve_dump_without_gold(d, config, places)
        names = {street_key(r["street"]) for r in d["rows"] if r["street"]} - {""}
        table, index, points = inference_context(ds, d, [], names)
        checked, bad = 0, []
        for row, old in zip(d["rows"], primary):
            geo = d["geo"].get(row["code"], {})
            key = street_key(row["street"]) if row["street"] else ""
            if not (row["scored"] and key and geo.get("new") is not None and row["L"].ge.usable and d["lines"].get(key)):
                continue
            edge = next(e for e in table.edges if e.new_ward_code == row["code"])
            context = dict(table=table, index=index, points=points, ward=edge.new_key[1], geo=geo, buffers=d["buffers"])
            layers = rebuild_layers(row, dict(name=key, polygon=geo["new"]), d["lines"], context)
            new = S24.resolve_row_without_gold(layers, row["cands"], False, None, None, ("NOT_RUN", ()), config)
            checked += 1
            if any(json.loads(json.dumps(new[k])) != json.loads(json.dumps(old[k]))
                   for k in ("key", "set_keys", "source", "answered", "set_size")):
                bad.append(row["row_id"])
        report[ds] = dict(checked=checked, mismatched=len(bad), mismatched_row_ids=bad[:50])
        print(json.dumps({ds: report[ds]}), flush=True)
    write_json(target, dict(stage="SELFCHECK_NO_LABELS", time_utc=now(), results=report, c1_reproduction=repro))


def answers():
    gate_report = json.loads((OUT / "a2/gate.json").read_text(encoding="utf-8"))
    if gate_report["status"] != "GATE_PASS":
        raise ValueError("GATE_FAIL: declaration forbids answers and score")
    fidelity_path = OUT / "a2/selfcheck.json"
    fidelity = json.loads(fidelity_path.read_text(encoding="utf-8"))
    if any(r["mismatched"] for r in fidelity["results"].values()) or set(fidelity["results"]) != set(DATASETS):
        raise ValueError("PRIMARY layer selfcheck failed")
    verify_hashes({**gate_report["input_sha256"], **gate_report["code_sha256"]})
    if sha(OUT / "a2/gate_features.pkl") != gate_report["features_sha256"]:
        raise ValueError("Gate features digest mismatch")
    cache = load(OUT / "a2/gate_features.pkl")
    results = []
    for ds in DATASETS:
        data = cache["data"][ds]
        recovered = [r for r in cache["recovered"] if r["dataset"] == ds and r["status"] == "UNIQUE"]
        matches = {r["row_id"]: r for r in recovered}
        table, index, points = inference_context(ds, data, recovered)
        for row, primary in zip(data["rows"], cache["primary"][ds]):
            if not row["scored"]:
                continue
            match = matches.get(row["row_id"])
            outcome = primary
            if match:
                # The authoritative code determines the new ward, never a gold key.
                edge = next(e for e in table.edges if e.new_ward_code == row["code"])
                context = dict(table=table, index=index, points=points, ward=edge.new_key[1],
                               geo=data["geo"].get(row["code"], {}), buffers=data["buffers"])
                layers = rebuild_layers(row, match, cache["catalog"], context)
                recovered_outcome = S24.resolve_row_without_gold(layers, row["cands"], False, None, None,
                                                               ("NOT_RUN", ()), cache["config"])
                outcome = A2.preserve_existing(primary, recovered_outcome)
            results.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"],
                tier=match["tier"] if match else "", scope=match["scope"] if match else "",
                primary=primary, a2=outcome))
    path = OUT / "a2/answers_without_gold.json"
    write_json(path, dict(stage="ANSWERS_FROZEN_NO_GOLD", rows=results, config=cache["config"]))
    manifest = dict(stage="ANSWERS_FROZEN_NO_GOLD", time_utc=now(), answer_sha256=sha(path),
        gate_sha256=sha(OUT / "a2/gate.json"), selfcheck_sha256=sha(fidelity_path),
        input_sha256=gate_report["input_sha256"], code_sha256=code_hashes())
    write_json(OUT / "a2/answers_manifest.json", manifest)
    print(json.dumps(manifest), flush=True)


def score():
    manifest = json.loads((OUT / "a2/answers_manifest.json").read_text(encoding="utf-8"))
    path = OUT / "a2/answers_without_gold.json"
    verify_hashes({**manifest["input_sha256"], **manifest["code_sha256"]})
    if sha(path) != manifest["answer_sha256"] or sha(OUT / "a2/gate.json") != manifest["gate_sha256"]:
        raise ValueError("Frozen answer/gate SHA-256 mismatch before gold")
    frozen = json.loads(path.read_text(encoding="utf-8"))["rows"]
    labels = {(ds, r["row_id"]): json.loads(json.dumps(r["gold"]))
              for ds in DATASETS for r in load(dump_path(ds))["rows"] if r["scored"]}
    if len(frozen) != len(labels) or {(r["dataset"], r["row_id"]) for r in frozen} != set(labels):
        raise ValueError("Answer and gold universes differ")
    joined = [{**r, "gold": labels[r["dataset"], r["row_id"]]} for r in frozen]
    metrics = {ds: summarize([r for r in joined if ds == "pooled" or r["dataset"] == ds]) for ds in (*DATASETS, "pooled")}
    report = dict(stage="SCORED", time_utc=now(), answer_sha256=manifest["answer_sha256"], results=metrics)
    write_json(OUT / "a2/metrics.json", report)
    print(json.dumps(report), flush=True)


def summarize(rows):
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    from src.evaluation.t2_transfer_posthoc import cluster_sign_flip
    new = [r for r in rows if not r["primary"]["answered"] and not r["primary"]["set_size"]
           and (r["a2"]["answered"] or r["a2"]["set_size"])]
    singles = [r for r in new if A2.single_key(r["a2"]) is not None]
    sets = [r for r in new if r["a2"]["set_size"] >= 2]
    correct = sum(A2.single_key(r["a2"]) == r["gold"] for r in singles)
    hits = sum(r["gold"] in r["a2"]["set_keys"] for r in sets)
    changed = sum(r["primary"] != r["a2"] for r in rows if r["primary"]["answered"] or r["primary"]["set_size"])
    old = [int(bool(r["primary"]["answered"] or r["primary"]["set_size"])) for r in rows]
    final = [int(bool(r["a2"]["answered"] or r["a2"]["set_size"])) for r in rows]
    delta = sum(final) - sum(old)
    p = cluster_sign_flip(final, old, [r["cluster"] for r in rows], n_resamples=10000, seed=20261014)["p_value"]
    def ci(selected, check):
        return cluster_bootstrap_ci(lambda x: float(np.mean(x)), [int(check(r)) for r in selected],
            [r["cluster"] for r in selected], n_resamples=10000, seed=20261014) if selected else None
    system_counts = {}
    for system in ("primary", "a2"):
        ss = [r for r in rows if A2.single_key(r[system]) is not None]
        tt = [r for r in rows if r[system]["set_size"] >= 2]
        cc = sum(A2.single_key(r[system]) == r["gold"] for r in ss)
        system_counts[system] = dict(single=len(ss), correct=cc, errors=len(ss)-cc, utility=cc-9*(len(ss)-cc),
            sets=len(tt), hits=sum(r["gold"] in r[system]["set_keys"] for r in tt), informative=len(ss)+len(tt))
    passes = A2.criteria(len(singles), correct, len(sets), hits, delta, p, changed)
    return dict(rows=len(rows), new_single=len(singles), new_correct=correct, new_errors=len(singles)-correct,
        new_sets=len(sets), new_set_hits=hits, delta_info=delta, p_info=p, changed_existing=changed,
        new_clusters=len({r["cluster"] for r in new}),
        clusters=len({r["cluster"] for r in rows}),
        delta_info_fraction_ci=cluster_bootstrap_ci(lambda x: float(np.mean(x)),
            [a-b for a, b in zip(final, old)], [r["cluster"] for r in rows],
            n_resamples=10000, seed=20261014),
        single_ci=ci(singles, lambda r: A2.single_key(r["a2"]) == r["gold"]),
        set_ci=ci(sets, lambda r: r["gold"] in r["a2"]["set_keys"]),
        tiers={t: sum(r["tier"] == t for r in new) for t in A2.TIERS},
        second_scope=sum(r["scope"] == "OLD_UNION_50M" for r in new), systems=system_counts,
        criteria=passes, conclusion="SUPPORTED_ON_DEV" if all(passes.values()) else "NEGATIVE")


def a4_dependencies():
    return importlib.import_module("scripts.116_run_t2_b3_lane_bracket")


def a4_input_hashes():
    b3 = a4_dependencies()
    paths = [dump_path(ds) for ds in DATASETS] + [REPO / b3.GATE.PLACES,
        REPO / b3.GATE.PBF, REPO / b3.GATE.SNAPSHOT, REPO / b3.GATE.POINTS,
        C1.A24_MANIFEST, dump_path("c1").parent / "reproduction.json",
        REPO / "docs/sprints/sprint_04/81_a1_a4_declaration.md"]
    return {p.relative_to(REPO).as_posix(): sha(p) for p in paths}


def a4_gate():
    b3 = a4_dependencies()
    from src.evaluation import t2_lane_bracket as B
    target = OUT / "a4/gate.json"
    if target.exists():
        raise FileExistsError(target)
    reproduction = existing_c1()
    data = {ds: project(load(dump_path(ds))) for ds in DATASETS}
    config = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    places = load(REPO / b3.GATE.PLACES)
    primary = {ds: [A2.a4_outcome(p) for p in BUILDER.resolve_dump_without_gold(data[ds], config, places)]
               for ds in DATASETS}
    print(json.dumps(dict(stage="a4_primary_without_gold", time_utc=now())), flush=True)
    keys = {street_key(r["street"]) for ds in DATASETS for r, p in zip(data[ds]["rows"], primary[ds])
            if r["scored"] and r["street"] and A2.single_key(p) is None}
    roads = defaultdict(list)
    for ds in DATASETS:
        for key, lines in data[ds]["lines"].items():
            if key in keys:
                roads[key].extend(lines)
    roads = {key: list({line.wkb: line for line in lines}.values()) for key, lines in roads.items()}
    lanes, anchor_counts = b3.lane_anchors(keys, roads)
    houses = b3.GATE._snapshot_anchors(keys)
    anchors = {key: lanes.get(key, []) + houses.get(key, []) for key in keys}
    counts, details = {}, []
    for ds in DATASETS:
        counts[ds] = Counter(dict(rows=0, primary_set_ge3=0, narrow_bracket=0, narrow_gap_le100=0,
                                  strict_bracket=0, strict_gap_le100=0))
        for row, old in zip(data[ds]["rows"], primary[ds]):
            if not row["scored"]:
                continue
            counts[ds]["rows"] += 1
            is_narrow = not old["answered"] and old["set_size"] >= 3
            counts[ds]["primary_set_ge3"] += int(is_narrow)
            geometry = data[ds]["geo"].get(row["code"], {})
            kept = [a for a in anchors.get(street_key(row["street"]), [])
                    if b3.GATE._within_new_ward(a, geometry.get("new"))]
            number = B.extract_query_number(row["house"], row["head"], row["kind"])
            lo, hi, reason = A2.a4_pair(old, number, bool(row["street"]), kept)
            bracket = not reason
            gap_ok = bracket and B.gap_is_valid(lo, hi)
            strict = bracket and A2.a4_has_house_anchor(lo, hi)
            counts[ds]["narrow_bracket"] += int(is_narrow and bracket)
            counts[ds]["narrow_gap_le100"] += int(is_narrow and gap_ok)
            counts[ds]["strict_bracket"] += int(strict)
            counts[ds]["strict_gap_le100"] += int(strict and gap_ok)
            details.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"],
                narrow_bracket=bool(is_narrow and bracket), strict_bracket=bool(strict),
                gap_ok=bool(gap_ok), pair_sources=[lo["source"], hi["source"]] if bracket else [],
                step_failed=reason))
    counts["pooled"] = sum((counts[ds] for ds in DATASETS), Counter())
    statuses = A2.a4_gates(counts["pooled"]["narrow_bracket"], counts["pooled"]["strict_bracket"],
                           counts["c1"]["strict_bracket"])
    cache = OUT / "a4/gate_features.pkl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.open("xb") as stream:
        pickle.dump(dict(data=data, primary=primary, roads=roads, anchors=anchors, config=config), stream)
    write_json(OUT / "a4/gate_rows_without_gold.json", dict(rows=details))
    report = dict(stage="GATE_NO_LABELS", time_utc=now(), branches=statuses, threshold=15,
        counts=counts, anchor_counts=anchor_counts, c1_reproduction=reproduction,
        gate_definition="Nearest same-parity pair, before gap/geometry; S1 excluded. STRICT requires pooled AND C1 >=15.",
        features_sha256=sha(cache), input_sha256=a4_input_hashes(), code_sha256=code_hashes(),
        test_log_sha256=sha(REPO / "data/interim/agent_logs/a4_pure_tests.log"))
    write_json(target, report)
    print(json.dumps({k: report[k] for k in ("stage", "branches", "counts", "anchor_counts")}), flush=True)


def a4_verified_gate():
    report = json.loads((OUT / "a4/gate.json").read_text(encoding="utf-8"))
    a4_dependencies()  # Include the reused B3 implementation in code integrity checks.
    verify_hashes({**report["input_sha256"], **report["code_sha256"]})
    if sha(OUT / "a4/gate_features.pkl") != report["features_sha256"]:
        raise ValueError("A4 feature SHA-256 mismatch before gold")
    return report


def a4_answers():
    gate_report = a4_verified_gate()
    enabled = [name for name, status in gate_report["branches"].items() if status == "GATE_PASS"]
    manifest_path = OUT / "a4/answers_manifest.json"
    if manifest_path.exists():
        raise FileExistsError(manifest_path)
    manifest = dict(time_utc=now(), branches=gate_report["branches"],
        gate_sha256=sha(OUT / "a4/gate.json"), input_sha256=gate_report["input_sha256"],
        code_sha256=gate_report["code_sha256"])
    if not enabled:
        write_json(manifest_path, dict(manifest, stage="ANSWERS_SKIPPED_GATE_FAIL", answer_sha256=None))
        print(json.dumps(dict(stage="ANSWERS_SKIPPED_GATE_FAIL", branches=gate_report["branches"])), flush=True)
        return
    b3 = a4_dependencies()
    from src.evaluation import t2_lane_bracket as B
    cache = load(OUT / "a4/gate_features.pkl")
    results = []
    for ds in DATASETS:
        data = cache["data"][ds]
        for row, old in zip(data["rows"], cache["primary"][ds]):
            if not row["scored"]:
                continue
            geometry = data["geo"].get(row["code"], {})
            key = street_key(row["street"])
            anchors, roads = cache["anchors"].get(key, []), cache["roads"].get(key, [])
            kept = [a for a in anchors if b3.GATE._within_new_ward(a, geometry.get("new"))]
            number = B.extract_query_number(row["house"], row["head"], row["kind"])
            lo, hi, pair_stop = A2.a4_pair(old, number, bool(row["street"]), kept)
            # Infer only branches that passed their unlabeled gate.
            needs_narrow = "narrow" in enabled and not old["answered"] and old["set_size"] >= 3
            needs_strict = "strict" in enabled and not pair_stop and A2.a4_has_house_anchor(lo, hi)
            b3_result = b3.run_row(row, old, geometry, roads, anchors) if needs_narrow or needs_strict else None
            item = dict(dataset=ds, row_id=row["row_id"], cluster=row["code"], primary=old)
            for branch in enabled:
                if branch == "narrow":
                    if needs_narrow:
                        answer, stop = A2.a4_narrow(old, b3_result["lane_answer"], roads, geometry.get("cands", {}))
                        if b3_result["lane_answer"] is None:
                            stop = b3_result["step_failed"]
                    else:
                        answer, stop = old, "NOT_SET_GE3"
                elif pair_stop:
                    answer, stop = old, pair_stop
                elif not needs_strict:
                    answer, stop = old, "NO_TYPE_B_IN_NEAREST_PAIR"
                else:
                    answer, stop = A2.a4_strict(old, b3_result, lo, hi)
                if A2.single_key(old) is not None and answer != old:
                    raise ValueError("A4 changed an existing PRIMARY+S1 single")
                item[branch], item[branch + "_stop"] = answer, stop
            results.append(item)
    if len({(r["dataset"], r["row_id"]) for r in results}) != len(results):
        raise ValueError("Duplicate A4 main-set row IDs")
    path = OUT / "a4/answers_without_gold.json"
    write_json(path, dict(stage="ANSWERS_FROZEN_NO_GOLD", rows=results, config=cache["config"]))
    write_json(manifest_path, dict(manifest, stage="ANSWERS_FROZEN_NO_GOLD", answer_sha256=sha(path)))
    print(json.dumps(dict(stage="ANSWERS_FROZEN_NO_GOLD", rows=len(results), answer_sha256=sha(path))), flush=True)


def a4_summarize(rows, branch):
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    changed = [r for r in rows if r[branch] != r["primary"]]
    singles = [r for r in changed if A2.single_key(r[branch]) is not None]
    sets = [r for r in changed if r[branch]["set_size"] >= 2]
    correct = sum(A2.single_key(r[branch]) == r["gold"] for r in singles)
    hits = sum(r["gold"] in r[branch]["set_keys"] for r in sets)
    def ci(selected, check):
        return cluster_bootstrap_ci(lambda x: float(np.mean(x)), [int(check(r)) for r in selected],
            [r["cluster"] for r in selected], n_resamples=10000, seed=20261014) if selected else None
    systems = {}
    for name in ("primary", branch):
        ss = [r for r in rows if A2.single_key(r[name]) is not None]
        ts = [r for r in rows if r[name]["set_size"] >= 2]
        cc = sum(A2.single_key(r[name]) == r["gold"] for r in ss)
        systems[name] = dict(single=len(ss), correct=cc, errors=len(ss)-cc, utility=cc-9*(len(ss)-cc),
            sets=len(ts), hits=sum(r["gold"] in r[name]["set_keys"] for r in ts),
            informative=len(ss)+len(ts), set_size_sum=sum(r[name]["set_size"] for r in ts))
    criteria = (dict(set_hit_ge95=bool(sets) and hits/len(sets) >= .95,
                     mean_size_decreased=bool(sets) and sum(r[branch]["set_size"] for r in sets) <
                     sum(r["primary"]["set_size"] for r in sets), never_single=not singles)
                if branch == "narrow" else
                dict(new_single_ge10=len(singles) >= 10, accuracy_ge90=bool(singles) and correct/len(singles) >= .90))
    criteria["preserve_existing_single"] = all(r[branch] == r["primary"] for r in rows
                                                if A2.single_key(r["primary"]) is not None)
    return dict(rows=len(rows), changed=len(changed), changed_clusters=len({r["cluster"] for r in changed}),
        new_single=len(singles), new_correct=correct, new_errors=len(singles)-correct,
        new_sets=len(sets), new_set_hits=hits,
        before_size_sum=sum(r["primary"]["set_size"] for r in sets),
        after_size_sum=sum(r[branch]["set_size"] for r in sets),
        single_ci=ci(singles, lambda r: A2.single_key(r[branch]) == r["gold"]),
        set_ci=ci(sets, lambda r: r["gold"] in r[branch]["set_keys"]), systems=systems,
        stops=dict(Counter(r[branch + "_stop"] or "APPLIED" for r in rows)), criteria=criteria)


def a4_score():
    manifest = json.loads((OUT / "a4/answers_manifest.json").read_text(encoding="utf-8"))
    gate_report = a4_verified_gate()
    if sha(OUT / "a4/gate.json") != manifest["gate_sha256"]:
        raise ValueError("A4 gate SHA-256 mismatch before gold")
    verify_hashes({**manifest["input_sha256"], **manifest["code_sha256"]})
    enabled = [name for name, status in gate_report["branches"].items() if status == "GATE_PASS"]
    if not enabled:
        if manifest["stage"] != "ANSWERS_SKIPPED_GATE_FAIL" or manifest["answer_sha256"] is not None:
            raise ValueError("A4 failed gate must not produce answers")
        report = dict(stage="SCORE_SKIPPED_GATE_FAIL", time_utc=now(), answer_sha256=None,
            branches={name: dict(conclusion="GATE_FAIL", scored=False) for name in ("narrow", "strict")})
    else:
        path = OUT / "a4/answers_without_gold.json"
        if manifest["stage"] != "ANSWERS_FROZEN_NO_GOLD" or sha(path) != manifest["answer_sha256"]:
            raise ValueError("A4 answer SHA-256 mismatch before gold")
        frozen = json.loads(path.read_text(encoding="utf-8"))["rows"]
        # The first label access is after all input/code/gate/cache/answer hashes pass.
        labels = {(ds, r["row_id"]): json.loads(json.dumps(r["gold"]))
                  for ds in DATASETS for r in load(dump_path(ds))["rows"] if r["scored"]}
        if len(frozen) != len(labels) or {(r["dataset"], r["row_id"]) for r in frozen} != set(labels):
            raise ValueError("A4 frozen and gold universes differ")
        joined = [{**r, "gold": labels[r["dataset"], r["row_id"]]} for r in frozen]
        branches = {}
        for branch in ("narrow", "strict"):
            if branch not in enabled:
                branches[branch] = dict(conclusion="GATE_FAIL", scored=False)
                continue
            results = {ds: a4_summarize([r for r in joined if ds == "pooled" or r["dataset"] == ds], branch)
                       for ds in (*DATASETS, "pooled")}
            scope = "c1" if branch == "strict" else "pooled"
            branches[branch] = dict(scored=True, decision_dataset=scope, results=results,
                conclusion="SUPPORTED_ON_DEV" if all(results[scope]["criteria"].values()) else "NEGATIVE")
        report = dict(stage="SCORED", time_utc=now(), answer_sha256=manifest["answer_sha256"], branches=branches)
    write_json(OUT / "a4/metrics.json", report)
    print(json.dumps(report), flush=True)


A3_CATALOG = REPO / "data/interim/osm/a3_poi_20261116_v1"


def a3_extract_pois():
    """Full-history POIs; checkpoint metadata and preserve full footprint geometry."""
    import osmium
    from shapely.geometry import Point, Polygon, LineString
    from src.data import osm_boundaries as B
    pbf = REPO / S24.GS.OSM_PBF
    if not pbf.is_file():
        raise FileNotFoundError(pbf)
    output = A3_CATALOG / "catalog.pkl"
    if output.exists():
        raise FileExistsError(output)
    A3_CATALOG.mkdir(parents=True, exist_ok=True)
    def progress(stage, **details):
        state = dict(stage=stage, time_utc=now(), **details)
        (A3_CATALOG / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
        print(json.dumps(state), flush=True)
    source_hashes = {p.relative_to(REPO).as_posix(): sha(p) for p in (pbf, REPO / S24.PLACES_PKL)}
    x1 = {f["osm"] for f in load(REPO / S24.PLACES_PKL)["features"]}
    candidates_path = A3_CATALOG / "candidate_ids.pkl"
    if candidates_path.exists():
        candidates = load(candidates_path)
    else:
        progress("POI_DISCOVERY_STARTED")
        candidates = {"n": set(), "w": set(), "r": set()}
        for obj in osmium.FileProcessor(str(pbf)).with_filter(osmium.filter.KeyFilter(*A2.POI_TAGS)):
            typ = "n" if obj.is_node() else "w" if obj.is_way() else "r"
            if obj.timestamp <= B.CUTOFF_TIME and obj.visible and obj.tags.get("name"):
                candidates[typ].add(obj.id)
        with candidates_path.open("xb") as stream:
            pickle.dump(candidates, stream)
    progress("POI_CANDIDATE_IDS_CACHED", counts={k: len(v) for k, v in candidates.items()})
    snapshot_path = A3_CATALOG / "snapshot_records.pkl"
    if snapshot_path.exists():
        records = load(snapshot_path)
    else:
        records = {"n": {}, "w": {}, "r": {}}
        ids = sorted(set().union(*candidates.values()))
        for obj in osmium.FileProcessor(str(pbf)).with_filter(osmium.filter.IdFilter(ids)):
            typ = "n" if obj.is_node() else "w" if obj.is_way() else "r"
            if obj.id not in candidates[typ] or obj.timestamp > B.CUTOFF_TIME:
                continue
            tags = dict(obj.tags)
            osm_id = {"n": "node", "w": "way", "r": "relation"}[typ] + f"/{obj.id}"
            valid = obj.visible and tags.get("name") and any(tags.get(k) for k in A2.POI_TAGS) and osm_id not in x1
            records[typ].pop(obj.id, None)  # Last pre-cutoff deletion or retag removes the object.
            if not valid:
                continue
            item = dict(osm=osm_id, name=B.nfc(tags["name"]),
                        tags={k: tags[k] for k in A2.POI_TAGS if k in tags})
            if typ == "n":
                if not obj.location.valid():
                    continue
                item["geom"] = Point(obj.location.lon, obj.location.lat)
            elif typ == "w":
                item["refs"] = [n.ref for n in obj.nodes]
            else:
                item["members"] = [(m.type, m.ref, m.role) for m in obj.members]
                item["relation_type"] = tags.get("type", "")
            records[typ][obj.id] = item
        with snapshot_path.open("xb") as stream:
            pickle.dump(records, stream)
    progress("POI_SNAPSHOT_CACHED", counts={k: len(v) for k, v in records.items()})
    relation_way_ids = {ref for r in records["r"].values() for typ, ref, role in r["members"]
                        if typ == "w" and role in ("outer", "inner", "")}
    ways_path = A3_CATALOG / "relation_ways.pkl"
    if ways_path.exists():
        ways = load(ways_path)
    else:
        ways = B.read_ways(pbf, relation_way_ids)
        with ways_path.open("xb") as stream:
            pickle.dump(ways, stream)
    refs = {ref for r in records["w"].values() for ref in r["refs"]}
    refs.update(int(ref) for way in ways.values() if way.old is not None for ref in way.old)
    progress("POI_NODE_GEOMETRY_STARTED", wanted_nodes=len(refs))
    nodes_path = A3_CATALOG / "geometry_nodes.pkl"
    if nodes_path.exists():
        nodes = load(nodes_path)
    else:
        nodes = B.read_nodes(pbf, refs)
        with nodes_path.open("xb") as stream:
            pickle.dump(nodes, stream)
    features = list(records["n"].values())
    dropped = Counter()
    for r in records["w"].values():
        coords = nodes.coords(r["refs"], "old")
        if coords is None or len(coords) < 2:
            dropped["way_missing_nodes"] += 1
            continue
        closed = len(coords) >= 4 and r["refs"][0] == r["refs"][-1]
        geom = Polygon(coords) if closed else LineString(coords)
        if not geom.is_valid or geom.is_empty:
            dropped["way_invalid_geometry"] += 1
            continue
        features.append({k: v for k, v in r.items() if k != "refs"} | dict(geom=geom))
    for r in records["r"].values():
        if r["relation_type"] not in ("multipolygon", "boundary") or any(t != "w" for t, _, _ in r["members"]):
            dropped["relation_unsupported_type_or_nested"] += 1
            continue
        assembly = B.build_relation_polygon(r["members"], ways, nodes, "old")
        if assembly.geometry is None:
            dropped["relation_" + assembly.status] += 1
            continue
        features.append(dict(osm=r["osm"], name=r["name"], tags=r["tags"], geom=assembly.geometry))
    verify_hashes(source_hashes)
    report = dict(stage="POI_CATALOG_COMPLETE", time_utc=now(), cutoff=B.CUTOFF_TIME.isoformat(),
        features=len(features), counts=dict(Counter(f["osm"].split("/")[0] for f in features)),
        dropped=dict(dropped), x1_excluded=True, input_sha256=source_hashes)
    with output.open("xb") as stream:
        pickle.dump(dict(features=features, report=report), stream)
    write_json(A3_CATALOG / "manifest.json", {**report, "catalog_sha256": sha(output), "code_sha256": code_hashes()})
    progress("POI_CATALOG_COMPLETE", features=len(features), catalog_sha256=sha(output))


def a3_new_texts(ds):
    path = REPO / LEAK_SOURCES[ds]
    if not path.is_file():
        raise FileNotFoundError(path)
    field = "new_address_part" if ds == "tb729" else "new_text"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"row_id", field}.issubset(reader.fieldnames or []):
            raise ValueError("Missing new-side A3 columns")
        return {r["row_id"]: r[field] for r in reader}


def a3_gate():
    import shapely
    target = OUT / "a3/gate.json"
    if target.exists():
        raise FileExistsError(target)
    repro = existing_c1()
    cat_manifest = json.loads((A3_CATALOG / "manifest.json").read_text(encoding="utf-8"))
    verify_hashes(cat_manifest["input_sha256"])
    if sha(A3_CATALOG / "catalog.pkl") != cat_manifest["catalog_sha256"]:
        raise ValueError("A3 POI catalog digest mismatch")
    features = load(A3_CATALOG / "catalog.pkl")["features"]
    tree = shapely.STRtree([f["geom"] for f in features])
    data = {ds: project(load(dump_path(ds))) for ds in DATASETS}
    config = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    places = load(REPO / S24.PLACES_PKL)
    primary = {ds: [A2.a4_outcome(p) for p in BUILDER.resolve_dump_without_gold(d, config, places)] for ds, d in data.items()}
    details, phrases = [], set()
    for ds in DATASETS:
        new_texts = a3_new_texts(ds)
        for row, old in zip(data[ds]["rows"], primary[ds]):
            if not A2.a3_target(row, old):
                continue
            text = new_texts[row["row_id"]]
            hidden = A2.hidden_streets(text)
            phrases.update(hidden)
            geometry = data[ds]["geo"].get(row["code"], {})
            new = geometry.get("new")
            nearby = [] if new is None else [features[i] for i in tree.query(new, predicate="intersects")]
            poi = A2.match_poi(text, nearby, new)
            details.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"], hidden=hidden, poi=poi))
    universe = (REPO / S24.S102.NAMES / "street_keys.txt").read_text(encoding="utf-8").splitlines()
    query_keys = [set(A2.street_keys(p)[i] for p in phrases) for i in range(3)]
    wanted = {n for n in universe if n and any(k in query_keys[i] for i, k in enumerate(A2.street_keys(n)))}
    road_cache = OUT / "a3/road_catalog.pkl"
    if road_cache.exists():
        roads = load(road_cache)
    else:
        catalog, extraction = extract_catalog(wanted) if wanted else ({}, dict(wanted=0, keys=0))
        roads = dict(catalog=catalog, extraction=extraction, wanted=wanted)
        road_cache.parent.mkdir(parents=True, exist_ok=True)
        with road_cache.open("xb") as stream:
            pickle.dump(roads, stream)
    if roads["wanted"] != wanted:
        raise ValueError("A3 road cache query mismatch")
    by_row = {(ds, r["row_id"]): r for ds, d in data.items() for r in d["rows"]}
    for item in details:
        row = by_row[item["dataset"], item["row_id"]]
        matches = [scoped_match({**row, "street": phrase}, data[item["dataset"]]["geo"].get(row["code"], {}), roads["catalog"])
                   for phrase in item["hidden"]]
        unique = [m for m in matches if m["status"] == "UNIQUE"]
        item["road_match"] = unique[0] if len(unique) == 1 and len(item["hidden"]) == 1 else None
    counts = {}
    for ds in (*DATASETS, "pooled"):
        rows = [r for r in details if ds == "pooled" or r["dataset"] == ds]
        counts[ds] = dict(eligible=len(rows), hidden_phrase=sum(bool(r["hidden"]) for r in rows),
            hidden_unique_geometry=sum(r["road_match"] is not None for r in rows),
            poi_unique=sum(r["poi"]["status"] == "UNIQUE" for r in rows),
            poi_ambiguous=sum(r["poi"]["status"] == "AMBIGUOUS" for r in rows),
            gate_rows=sum(bool(r["hidden"]) or r["poi"]["status"] == "UNIQUE" for r in rows))
    cache = OUT / "a3/gate_features.pkl"
    with cache.open("xb") as stream:
        pickle.dump(dict(data=data, primary=primary, details=details, features=features, config=config, roads=roads), stream)
    hashes = inputs()
    for path in (A3_CATALOG / "catalog.pkl", A3_CATALOG / "manifest.json", road_cache,
                 REPO / "docs/sprints/sprint_04/81_a1_a4_declaration.md", dump_path("c1").parent / "reproduction.json"):
        hashes[path.relative_to(REPO).as_posix()] = sha(path)
    report = dict(stage="GATE_NO_LABELS", time_utc=now(), threshold=30, counts=counts,
        status="GATE_PASS" if counts["pooled"]["gate_rows"] >= 30 else "GATE_FAIL", c1_reproduction=repro,
        input_sha256=hashes, code_sha256=code_hashes(), features_sha256=sha(cache),
        test_log_sha256=sha(REPO / "data/interim/agent_logs/a3_pure_tests.log"))
    write_json(target, report)
    print(json.dumps({k: report[k] for k in ("stage", "status", "counts")}), flush=True)


def a3_verified_gate():
    report = json.loads((OUT / "a3/gate.json").read_text(encoding="utf-8"))
    verify_hashes({**report["input_sha256"], **report["code_sha256"]})
    if sha(OUT / "a3/gate_features.pkl") != report["features_sha256"]:
        raise ValueError("A3 features SHA-256 mismatch before gold")
    return report


def a3_answers():
    gate_report = a3_verified_gate()
    manifest = dict(time_utc=now(), gate_sha256=sha(OUT / "a3/gate.json"),
                    input_sha256=gate_report["input_sha256"], code_sha256=gate_report["code_sha256"])
    if gate_report["status"] != "GATE_PASS":
        write_json(OUT / "a3/answers_manifest.json", dict(manifest, stage="ANSWERS_SKIPPED_GATE_FAIL", answer_sha256=None))
        print("ANSWERS_SKIPPED_GATE_FAIL", flush=True)
        return
    cache = load(OUT / "a3/gate_features.pkl")
    by_osm = {f["osm"]: f for f in cache["features"]}
    details = {(r["dataset"], r["row_id"]): r for r in cache["details"]}
    results = []
    for ds in DATASETS:
        data = cache["data"][ds]
        recovered = [{**r["road_match"], "row_id": r["row_id"]} for r in cache["details"]
                     if r["dataset"] == ds and r["road_match"] is not None]
        context = inference_context(ds, data, recovered) if recovered else None
        for row, old in zip(data["rows"], cache["primary"][ds]):
            if not row["scored"]:
                continue
            item = details.get((ds, row["row_id"]))
            answer, source, stop = old, "", "NOT_TARGET"
            if item:
                geometry = data["geo"].get(row["code"], {})
                stop = "NO_LOCATION"
                if item["road_match"] is not None:
                    table, index, points = context
                    edge = next(e for e in table.edges if e.new_ward_code == row["code"])
                    layers = a3_road_layers(row, item["road_match"], cache["roads"]["catalog"],
                        dict(table=table, index=index, points=points, ward=edge.new_key[1], geo=geometry, buffers=data["buffers"]))
                    answer = S24.resolve_row_without_gold(layers, row["cands"], False, None, None, ("NOT_RUN", ()), cache["config"])
                    source, stop = "HIDDEN_ROAD", ""
                if not answer["answered"] and not answer["set_size"] and item["poi"]["status"] == "UNIQUE":
                    polys = {c.key: geometry.get("cands", {}).get(c.key) for c in row["cands"]}
                    status, keys = A2.locate_poi(by_osm[item["poi"]["osm"]]["geom"], polys)
                    if status in ("SINGLE", "SET"):
                        answer = dict(answered=int(status == "SINGLE"), key=keys[0] if status == "SINGLE" else None,
                            set_keys=() if status == "SINGLE" else keys, set_size=0 if status == "SINGLE" else len(keys), source="A3-POI")
                        source, stop = "POI", ""
                    else:
                        stop = status
                answer = A2.a4_outcome(answer)
            answer = A2.preserve_existing(old, answer)
            results.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"], primary=old,
                                a3=answer, source=source, stop=stop))
    path = OUT / "a3/answers_without_gold.json"
    write_json(path, dict(stage="ANSWERS_FROZEN_NO_GOLD", config=cache["config"], rows=results))
    write_json(OUT / "a3/answers_manifest.json", dict(manifest, stage="ANSWERS_FROZEN_NO_GOLD", answer_sha256=sha(path)))
    print(json.dumps(dict(rows=len(results), answer_sha256=sha(path))), flush=True)


def a3_road_layers(row, match, catalog, context):
    """Initialize no-street geometry using PRIMARY's completeness gates, then reuse A2."""
    G, C = S24.G, S24.C
    geometry = context["geo"]
    polys = {c.key: geometry.get("cands", {}).get(c.key) for c in row["cands"]}
    missing = any(p is None for p in polys.values())
    usable = geometry.get("new") is not None and not missing and geometry.get("status") in S24.GS.USABLE_STATUSES
    # Same ward-quality status vocabulary as the frozen layer builder.
    if not usable:
        return row["L"]
    original = row["L"]
    ge = G.GeoEvidence(True, "", complement_key=original.ge.complement_key)
    fresh = C.RowLayers(original.ev, ge, original.pe, original.he, original.density_min)
    return rebuild_layers({**row, "L": fresh}, match, catalog, context)


def a3_score():
    gate_report = a3_verified_gate()
    manifest = json.loads((OUT / "a3/answers_manifest.json").read_text(encoding="utf-8"))
    if sha(OUT / "a3/gate.json") != manifest["gate_sha256"]:
        raise ValueError("A3 gate SHA-256 mismatch before gold")
    verify_hashes({**manifest["input_sha256"], **manifest["code_sha256"]})
    if gate_report["status"] != "GATE_PASS":
        if manifest["stage"] != "ANSWERS_SKIPPED_GATE_FAIL" or manifest["answer_sha256"] is not None:
            raise ValueError("A3 failed gate must not produce answers")
        report = dict(stage="SCORE_SKIPPED_GATE_FAIL", time_utc=now(), conclusion="GATE_FAIL", answer_sha256=None, scored=False)
    else:
        path = OUT / "a3/answers_without_gold.json"
        if sha(path) != manifest["answer_sha256"] or manifest["stage"] != "ANSWERS_FROZEN_NO_GOLD":
            raise ValueError("A3 answer SHA-256 mismatch before gold")
        frozen = json.loads(path.read_text(encoding="utf-8"))["rows"]
        labels = {(ds, r["row_id"]): json.loads(json.dumps(r["gold"])) for ds in DATASETS
                  for r in load(dump_path(ds))["rows"] if r["scored"]}
        if len(frozen) != len(labels) or {(r["dataset"], r["row_id"]) for r in frozen} != set(labels):
            raise ValueError("A3 answer/gold universes differ")
        joined = [{**r, "gold": labels[r["dataset"], r["row_id"]]} for r in frozen]
        results = {}
        for ds in (*DATASETS, "pooled"):
            rows = [r for r in joined if ds == "pooled" or r["dataset"] == ds]
            # Reuse the same CI and U arithmetic, replace only A3's declared acceptance criteria.
            metric = summarize([{**r, "a2": r["a3"], "tier": "", "scope": ""} for r in rows])
            metric["criteria"] = A2.a3_criteria(metric["new_single"], metric["new_correct"], metric["new_sets"],
                metric["new_set_hits"], metric["delta_info"], metric["new_clusters"], metric["changed_existing"])
            metric["systems"]["a3"] = metric["systems"].pop("a2")
            metric["conclusion"] = "SUPPORTED_ON_DEV" if all(metric["criteria"].values()) else "NEGATIVE"
            metric["new_by_source"] = dict(Counter(r["source"] for r in rows if r["a3"] != r["primary"]
                and (r["a3"]["answered"] or r["a3"]["set_size"])))
            results[ds] = metric
        report = dict(stage="SCORED", time_utc=now(), conclusion=results["pooled"]["conclusion"], results=results,
                      answer_sha256=manifest["answer_sha256"], scored=True)
    write_json(OUT / "a3/metrics.json", report)
    print(json.dumps(report), flush=True)


def a1_input_hashes():
    paths = [dump_path(ds) for ds in DATASETS] + [REPO / S24.PLACES_PKL, C1.A24_MANIFEST,
        dump_path("c1").parent / "reproduction.json", REPO / "docs/sprints/sprint_04/81_a1_a4_declaration.md"]
    return {str(p.relative_to(REPO)): sha(p) for p in paths}


def a1_gate():
    import numpy as np
    n1 = importlib.import_module("scripts.117_gate_t2_n1")
    if (OUT / "a1/gate.json").exists() or (OUT / "a1/gate_features.pkl").exists():
        raise FileExistsError("A1 gate already exists")
    reproduction = existing_c1()
    before = a1_input_hashes()
    config = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    config = {k: v for k, v in config.items() if k != "vote_axis_selection"}
    places = load(REPO / S24.PLACES_PKL)
    rows, counts = [], {}
    for ds in DATASETS:
        # Pickles carry old score fields; only this explicit projection reaches feature builders.
        original = load(dump_path(ds))
        reconstructed = sum("default_key" not in r for r in original["rows"] if r["scored"])
        safe = dict(rows=[{k: (A2.a1_default_key(r) if k == "default_key" else r[k]) for k in n1.FIELDS}
                          for r in original["rows"]], geo=original["geo"])
        del original
        features, _, _ = n1.collect(safe, config, places, {})
        by_id = {r["id"]: r for r in features}
        outcomes = BUILDER.resolve_dump_without_gold(safe, config, places)
        for row, outcome in zip(safe["rows"], outcomes):
            if not row["scored"]:
                continue
            cluster = A2.a1_cluster(row)
            primary = A2.a4_outcome(outcome)
            if primary["set_size"] == 1:
                primary.update(answered=1, key=primary["set_keys"][0], set_keys=(), set_size=0)
            keys = tuple(c.key for c in row["cands"])
            key = A2.single_key(primary)
            item = dict(id=(ds, row["row_id"]), dataset=ds, row_id=row["row_id"], cluster=cluster,
                keys=keys, primary=primary, primary_index=keys.index(key) if key is not None else None)
            feature = by_id.get(item["id"])
            if feature is None:
                item.update(X=np.zeros((len(keys), 8)), stratum="no_street", evidence=False)
            else:
                geometry = safe["geo"].get(row["code"], {})
                if feature["measurable"] and any(geometry.get("cands", {}).get(k) is None for k in keys):
                    raise ValueError("A1 measurable geometry with a missing candidate polygon")
                item.update(X=A2.a1_features({**feature, "default_key": row["default_key"]}),
                    stratum=feature["stratum"], evidence=bool(row["street"] or any(feature["support"].values())
                        or any(feature["vectors"][v].get(k, 0) for v in ("b1", "b1_project", "place") for k in keys)))
            rows.append(item)
        subset = [r for r in rows if r["dataset"] == ds]
        counts[ds] = dict(rows=len(subset), primary_singles=sum(r["primary_index"] is not None for r in subset),
            cluster_document_fallback=sum(not r["code"] for r in safe["rows"] if r["scored"]),
            default_key_reconstructed=reconstructed,
            s1=sum(p["set_size"] == 1 for r, p in zip(safe["rows"], outcomes) if r["scored"]),
            evidence_rows=sum(r["evidence"] for r in subset),
            eligible_single=sum(r["evidence"] and r["primary_index"] is not None for r in subset),
            candidate_ge3_single=sum(r["evidence"] and r["primary_index"] is not None and len(r["keys"]) >= 3 for r in subset),
            no_evidence=sum(not r["evidence"] for r in subset))
        print(json.dumps(dict(stage="a1_gate_dataset", dataset=ds, counts=counts[ds])), flush=True)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("A1 duplicate row identifier")
    counts["pooled"] = {k: sum(counts[ds][k] for ds in DATASETS) for k in counts[DATASETS[0]]}
    verify_hashes(before)
    cache = OUT / "a1/gate_features.pkl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.open("xb") as stream:
        pickle.dump(dict(rows=rows, config=config), stream)
    report = dict(stage="GATE_NO_LABELS", time_utc=now(), status="RECEIPT_ONLY_NO_NUMERIC_GATE",
        gate_definition="không có cổng số, chỉ receipt", counts=counts, features_sha256=sha(cache),
        index_split="73a_row_fixed_from_77_6_of_236", c1_reproduction=reproduction,
        input_sha256=before, code_sha256=code_hashes(),
        test_log_sha256=sha(REPO / "data/interim/agent_logs/a1_pure_tests.log"))
    write_json(OUT / "a1/gate.json", report)
    print(json.dumps(report), flush=True)


def a1_verified_gate():
    importlib.import_module("scripts.117_gate_t2_n1")
    report = json.loads((OUT / "a1/gate.json").read_text(encoding="utf-8"))
    verify_hashes({**report["input_sha256"], **report["code_sha256"]})
    if sha(OUT / "a1/gate_features.pkl") != report["features_sha256"]:
        raise ValueError("A1 feature SHA-256 mismatch before gold")
    return report


def a1_labels():
    return {(ds, r["row_id"]): r["gold"] for ds in DATASETS for r in load(dump_path(ds))["rows"] if r["scored"]}


def a1_answers():
    from src.evaluation.t2_a21_dev import cluster_folds
    a1_verified_gate()
    if (OUT / "a1/answers_manifest.json").exists() or (OUT / "a1/answers_oof.json").exists():
        raise FileExistsError("A1 answers already exist")
    rows = load(OUT / "a1/gate_features.pkl")["rows"]
    # A1 is supervised: labels are permitted ONLY inside training/calibration, never test-fold selection.
    labels = a1_labels()
    if set(labels) != {r["id"] for r in rows}:
        raise ValueError("A1 feature/gold universes differ")
    folds = cluster_folds([r["cluster"] for r in rows], k=5, seed=20261110)
    predictions, receipts = {}, []
    eligible = [i for i, r in enumerate(rows) if r["evidence"] and len(r["keys"]) >= 2]
    for fold in range(5):
        train = [i for i in eligible if folds[rows[i]["cluster"]] != fold]
        test = [i for i in eligible if folds[rows[i]["cluster"]] == fold]
        values, receipt = A2.a1_nested_predict(rows, labels, train, test)
        predictions.update(values)
        receipts.append(dict(outer_fold=fold, **receipt))
        print(json.dumps(dict(stage="a1_outer_fold", fold=fold, temperature=receipt["temperature"],
                             policy=receipt["policy"])), flush=True)
    # Descriptive leave-source-out: remove shared new-ward clusters from training as well.
    source_groups = {"tb729": {"tb729"}, "a15": {"a15"}, "a19_a24": {"a19", "a24"}, "c1": {"c1"}}
    source_predictions, source_receipts = {}, {}
    for group, datasets in source_groups.items():
        held_clusters = {r["cluster"] for r in rows if r["dataset"] in datasets}
        train = [i for i in eligible if rows[i]["cluster"] not in held_clusters]
        test = [i for i in eligible if rows[i]["dataset"] in datasets]
        values, receipt = A2.a1_nested_predict(rows, labels, train, test)
        source_predictions[group] = {i: v for i, v in values.items()}
        source_receipts[group] = receipt
        print(json.dumps(dict(stage="a1_leave_source", group=group, train_rows=len(train), test_rows=len(test))), flush=True)
    def freeze(i, prediction=None):
        row = rows[i]
        return dict(dataset=row["dataset"], row_id=row["row_id"], cluster=row["cluster"],
            primary=row["primary"], keys=row["keys"], evidence=row["evidence"], stratum=row["stratum"],
            outer_fold=folds[row["cluster"]], **(prediction if prediction is not None else
                dict(probabilities=None, p_top=None, top_index=None, a1=row["primary"], stop="NO_EVIDENCE_OR_C1",
                     m0_probability=None, m0_index=None)))
    frozen = [freeze(i, predictions.get(i)) for i in range(len(rows))]
    source_frozen = {g: [freeze(i, vals.get(i)) for i, r in enumerate(rows) if r["dataset"] in source_groups[g]]
                     for g, vals in source_predictions.items()}
    path = OUT / "a1/answers_oof.json"
    write_json(path, dict(stage="OOF_SUPERVISED_DECISIONS", rows=frozen, leave_source_out=source_frozen))
    write_json(OUT / "a1/fold_receipts.json", dict(outer=receipts, source=source_receipts, cluster_folds=folds))
    gate = a1_verified_gate()
    manifest = dict(stage="ANSWERS_FROZEN_SUPERVISED_OOF", time_utc=now(), rows=len(frozen),
        answer_sha256=sha(path), folds_sha256=sha(OUT / "a1/fold_receipts.json"),
        gate_sha256=sha(OUT / "a1/gate.json"), features_sha256=gate["features_sha256"],
        input_sha256=gate["input_sha256"], code_sha256=gate["code_sha256"],
        protocol="Development cross-validation only; 5 outer x 4 inner cluster folds; no aggregate scoring before this freeze.")
    write_json(OUT / "a1/answers_manifest.json", manifest)
    print(json.dumps(manifest), flush=True)


def a1_system_counts(rows, system):
    singles = [r for r in rows if A2.single_key(r[system]) is not None]
    sets = [r for r in rows if r[system]["set_size"] >= 2]
    correct = sum(A2.single_key(r[system]) == r["gold"] for r in singles)
    return dict(single=len(singles), correct=correct, errors=len(singles)-correct, utility=correct-9*(len(singles)-correct),
        sets=len(sets), hits=sum(r["gold"] in r[system]["set_keys"] for r in sets), informative=len(singles)+len(sets))


def a1_summarize(rows):
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    systems = {s: a1_system_counts(rows, s) for s in ("primary", "a1")}
    old, new = systems["primary"], systems["a1"]
    changed = [r for r in rows if r["stop"] == "DOWNGRADED"]
    hits = sum(r["gold"] in r["a1"]["set_keys"] for r in changed)
    removed_errors = [r for r in changed if A2.single_key(r["primary"]) != r["gold"]]
    error_clusters = len({r["cluster"] for r in removed_errors})
    def ci(values, selected=rows):
        return cluster_bootstrap_ci(lambda a: float(np.mean(a)), values, [r["cluster"] for r in selected],
            n_resamples=10000, seed=20261014) if selected else None
    units_error, units_utility, units_info = [], [], []
    for r in rows:
        a, b = A2.single_key(r["primary"]), A2.single_key(r["a1"])
        ae, be = int(a is not None and a != r["gold"]), int(b is not None and b != r["gold"])
        units_error.append(be-ae)
        units_utility.append(int(b == r["gold"])-9*be-int(a == r["gold"])+9*ae)
        units_info.append(int(b is not None or r["a1"]["set_size"] >= 2)-int(a is not None or r["primary"]["set_size"] >= 2))
    calibrated = [r for r in rows if r["probabilities"] is not None]
    calibration = A2.a1_ece([r["p_top"] for r in calibrated],
        [r["keys"][r["top_index"]] == r["gold"] for r in calibrated], [r["cluster"] for r in calibrated])
    m0 = A2.a1_ece([r["m0_probability"] for r in calibrated],
        [r["keys"][r["m0_index"]] == r["gold"] for r in calibrated], [r["cluster"] for r in calibrated])
    # Actual retained rule answers can disagree with the logit argmax; use their own probability here.
    retained = [r for r in calibrated if A2.single_key(r["a1"]) is not None]
    single_calibration = A2.a1_ece([r["probabilities"][r["keys"].index(A2.single_key(r["a1"]))] for r in retained],
        [A2.single_key(r["a1"]) == r["gold"] for r in retained], [r["cluster"] for r in retained])
    overconfidence = max((b["confidence"]-b["accuracy"] for b in single_calibration["bins"]), default=None)
    delta_errors, delta_u, delta_info = new["errors"]-old["errors"], new["utility"]-old["utility"], new["informative"]-old["informative"]
    criteria = A2.a1_criteria(delta_errors, error_clusters, delta_u, len(changed), hits, delta_info,
        calibration["estimate"], overconfidence, m0["estimate"])
    return dict(rows=len(rows), systems=systems, downgraded=len(changed), downgraded_hits=hits,
        removed_errors=len(removed_errors), removed_correct=len(changed)-len(removed_errors), error_clusters=error_clusters,
        delta_errors=delta_errors, delta_utility=delta_u, delta_info=delta_info,
        delta_errors_fraction_ci=ci(units_error), delta_utility_per_row_ci=ci(units_utility),
        delta_info_fraction_ci=ci(units_info), downgraded_hit_ci=ci([int(r["gold"] in r["a1"]["set_keys"]) for r in changed], changed),
        calibration=calibration, m0_calibration=m0, retained_single_calibration=single_calibration,
        max_single_bin_overconfidence=overconfidence,
        model_rule_disagreements=sum(r["keys"][r["top_index"]] != A2.single_key(r["primary"]) for r in calibrated
                                     if A2.single_key(r["primary"]) is not None),
        stops=dict(Counter(r["stop"] for r in rows)), criteria=criteria,
        conclusion="SUPPORTED_ON_DEV" if all(criteria.values()) else "NEGATIVE")


def a1_score():
    a1_verified_gate()
    manifest = json.loads((OUT / "a1/answers_manifest.json").read_text(encoding="utf-8"))
    verify_hashes({**manifest["input_sha256"], **manifest["code_sha256"]})
    for name, field in (("answers_oof.json", "answer_sha256"), ("fold_receipts.json", "folds_sha256"), ("gate.json", "gate_sha256")):
        if sha(OUT / "a1" / name) != manifest[field]:
            raise ValueError("A1 SHA-256 mismatch before gold: " + name)
    if manifest["stage"] != "ANSWERS_FROZEN_SUPERVISED_OOF":
        raise ValueError("A1 wrong answer stage before gold")
    frozen = json.loads((OUT / "a1/answers_oof.json").read_text(encoding="utf-8"))
    # First scoring label access: supervised training already took place in separate answers stage.
    labels = {k: json.loads(json.dumps(v)) for k, v in a1_labels().items()}
    if len(frozen["rows"]) != len(labels) or {(r["dataset"], r["row_id"]) for r in frozen["rows"]} != set(labels):
        raise ValueError("A1 frozen answer/gold universes differ")
    def join(rows):
        return [{**r, "gold": labels[r["dataset"], r["row_id"]]} for r in rows]
    rows = join(frozen["rows"])
    results = {}
    for ds in (*DATASETS, "pooled"):
        results[ds] = a1_summarize([r for r in rows if ds == "pooled" or r["dataset"] == ds])
        print(json.dumps(dict(stage="a1_scored_dataset", dataset=ds, conclusion=results[ds]["conclusion"])), flush=True)
    descriptive = {}
    for source, values in frozen["leave_source_out"].items():
        counts = a1_system_counts(join(values), "a1")
        descriptive[source] = dict(**counts, single_risk=counts["errors"]/counts["single"] if counts["single"] else None,
            set_hit_rate=counts["hits"]/counts["sets"] if counts["sets"] else None, descriptive_only=True)
    report = dict(stage="SCORED", time_utc=now(), answer_sha256=manifest["answer_sha256"], results=results,
        leave_source_out=descriptive, conclusion=results["pooled"]["conclusion"],
        protocol="Supervised nested cross-validation on reused development data, not external validation.")
    write_json(OUT / "a1/metrics.json", report)
    print(json.dumps(dict(stage="SCORED", conclusion=report["conclusion"], answer_sha256=report["answer_sha256"])), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=("a2", "a4", "a3", "a1"), required=True)
    parser.add_argument("--stage", choices=("selfcheck", "gate", "answers", "score"), required=True)
    parser.add_argument("--build-c1-only", action="store_true")
    parser.add_argument("--extract-pois", action="store_true")
    args = parser.parse_args()
    if args.part == "a1":
        if args.build_c1_only or args.extract_pois or args.stage == "selfcheck":
            parser.error("A1 uses existing C1; stages gate|answers|score")
        {"gate": a1_gate, "answers": a1_answers, "score": a1_score}[args.stage]()
    elif args.part == "a3":
        if args.build_c1_only or args.stage == "selfcheck":
            parser.error("A3 uses existing C1; stages gate|answers|score")
        if args.extract_pois:
            a3_extract_pois()
        else:
            {"gate": a3_gate, "answers": a3_answers, "score": a3_score}[args.stage]()
    elif args.part == "a4":
        if args.build_c1_only or args.stage == "selfcheck":
            parser.error("A4 uses the existing C1 receipt; stages are gate|answers|score")
        {"gate": a4_gate, "answers": a4_answers, "score": a4_score}[args.stage]()
    elif args.build_c1_only:
        print(json.dumps(build_c1()), flush=True)
    else:
        {"selfcheck": selfcheck, "gate": gate, "answers": answers, "score": score}[args.stage]()


if __name__ == "__main__":
    main()
