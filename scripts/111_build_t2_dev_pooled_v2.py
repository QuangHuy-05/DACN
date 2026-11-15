"""Build and audit the A24 addition to the pooled T2 development dumps."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
WORK = Path("data/interim/evaluation/b0_dev_pooled_v2_20261112")
DECLARED = ("PRIMARY", "REF-A18", "REF-A21", "SAFE")
RUN_MANIFEST = Path("data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2/run_manifest.json")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_dump(polygons: str) -> int:
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    out = REPO / WORK / polygons / "dump_a24.pkl"
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    manifest = json.loads((REPO / RUN_MANIFEST).read_text(encoding="utf-8"))
    frozen_hash = manifest.get("input_sha256", {}).get(str(s110.FROZEN_OUTCOMES))
    if not frozen_hash or frozen_hash != sha256(REPO / s110.FROZEN_OUTCOMES):
        raise RuntimeError("A24 frozen outcome hash does not match run_manifest.json")
    if manifest.get("stage") != "completed":
        raise RuntimeError("A24 run_manifest is not a completed run")
    stored = json.loads((REPO / s110.FROZEN_OUTCOMES).read_text(encoding="utf-8"))
    # Reuse the declared operating points; this audit must never select new parameters.
    original_freeze = s110.freeze_dev_parameters
    def frozen_parameters():
        config = copy.deepcopy(stored["dev_frozen_systems"])
        if config != manifest["dev_frozen"]["systems"]:
            raise RuntimeError("Frozen parameters differ from completed A24 manifest")
        return copy.deepcopy(manifest["dev_frozen"])
    s110.freeze_dev_parameters = frozen_parameters

    class DumpRun(s110.Bank3RunA24):
        def step(self, name, status, **info):
            super().step(name, status, **info)
            if name.startswith("build_layers_"):
                variant_name = name.removeprefix("build_layers_")
                codes = {c for c in self.codes if c and c in self.cmap}
                self.poly_variants[variant_name]["dump_geo"] = copy.deepcopy({
                    code: {"new": self.new_poly.get(code), "cands": self.cand_polys(code),
                           "status": self.wq[code].status if code in self.wq else None,
                           "comp_key": self.comp[code][0] if code in self.comp else None}
                    for code in codes})
    args = argparse.Namespace(out_dir=REPO / WORK / "_unused", answers_only=True, layers_only=False,
                              system_set="a17", resamples=1000)
    run = DumpRun(args)
    # The catalog is read-only here; do not let the legacy runner create it elsewhere.
    for filename in ("streets.csv", "build_report.json"):
        if not (REPO / s110.STREETS_INTERIM / filename).is_file():
            raise FileNotFoundError(REPO / s110.STREETS_INTERIM / filename)
    try:
        run.prepare_reserve()
    finally:
        s110.freeze_dev_parameters = original_freeze
    label_free = run.resolve_declared_without_gold()
    current_rows = run.serializable_outcomes(label_free[s110.MAIN_LEAK])["rows"]
    frozen_rows = stored.get("rows", [])
    if frozen_rows != current_rows:
        old_by_id = {r["row_id"]: r for r in frozen_rows}
        new_by_id = {r["row_id"]: r for r in current_rows}
        changed = sorted(k for k in set(old_by_id) | set(new_by_id) if old_by_id.get(k) != new_by_id.get(k))
        raise RuntimeError("frozen A24 outcome mismatch row_ids=" + ",".join(changed))
    checks = s110.S99.read_rows(REPO / s110.CHECK_RESULT)
    unclear = {r["row_id"] for r in checks if r["ket_qua"] == "KHONG_RO"}
    scored = run.score_all(label_free, unclear)
    variant = run.poly_variants[polygons]
    rows = []
    for i, record in enumerate(run.tb):
        q = run.queries[i]
        cands, reason = run.cands[i]
        default = run.resolve("L2-TB", i, s110.S95.SYS_DEFAULT, None, "default")
        gold = run.gold[i]
        rows.append({
            "dataset": "a24", "row_id": record["row_id"], "cluster": run.clusters[i], "code": run.codes[i],
            "kind": q.kind, "house": q.house, "street": q.street, "province": q.province,
            "cands": tuple(cands), "lookup_reason": reason, "gold": gold.key, "gold_status": gold.status,
            "scored": i in run.scored, "L": variant["layers"]["L2-TB"][i],
            "b1": run.b1[i], "head": run.parsed_new[i].head,
            "default_key": default.answer.key if default.answer is not None else None,
        })
    codes = {r["code"] for r in rows if r["code"] and r["code"] in run.cmap}
    geo = variant["dump_geo"]
    streets = {s110.street_key(r["street"]) for r in rows if r["street"]} - {""}
    data = {"dataset": "a24", "rows": rows, "geo": geo,
            "lines": {k: list(run.lines.get(k, [])) for k in streets},
            "frozen": run.dev_frozen, "buffers": tuple(s110.G.buffers()),
            "outcomes": {system: scored[(s110.MAIN_LEAK, system)] for system in DECLARED}}
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as stream:
        pickle.dump(data, stream, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps({"polygons": polygons, "rows": len(rows), "scored": sum(r["scored"] for r in rows),
                      "dump": str(out), "sha256": sha256(out)}, ensure_ascii=False))
    return 0


def pooled_summary() -> int:
    sources = {
        "tb729": REPO / "data/interim/evaluation/a23_x6b_v6_20261110/dump_tb729.pkl",
        "a15": REPO / "data/interim/evaluation/a23_x6b_v6_20261110/dump_a15.pkl",
        "a19": REPO / "data/interim/evaluation/a23_x6b_v6_20261110/dump_a19.pkl",
        "a24": REPO / WORK / "v6/dump_a24.pkl",
    }
    groups, stored_groups = {}, {}
    report = {}
    for name, path in sources.items():
        if not path.is_file():
            raise FileNotFoundError(path)
        with path.open("rb") as stream:
            data = pickle.load(stream)
        rows = [r for r in data["rows"] if r["scored"]]
        groups[name] = {r["code"] for r in rows if r["code"]}
        stored_groups[name] = {r["cluster"] for r in rows}
        report[name] = {"rows": len(rows), "clusters": len(groups[name]), "stored_clusters": len(stored_groups[name]),
                        "missing_code_rows": sum(not r["code"] for r in rows), "sha256": sha256(path)}
    all_codes = set().union(*groups.values())
    overlap = {f"{a}:{b}": len(groups[a] & groups[b]) for i, a in enumerate(groups)
               for b in list(groups)[i + 1:]}
    report["pooled"] = {"rows": sum(x["rows"] for x in report.values()), "clusters": len(all_codes),
                        "overlap_clusters": overlap,
                        "stored_clusters": len(set().union(*stored_groups.values())),
                        "missing_code_rows": sum(x["missing_code_rows"] for x in report.values()),
                        "clusters_in_multiple_datasets": sum(sum(code in group for group in groups.values()) >= 2 for code in all_codes)}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    target = REPO / WORK / "pooled_summary.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def resolve_dump_without_gold(data: dict, config: dict, place_data: dict) -> list[dict]:
    """Resolve dumped layers using only explicitly selected non-label fields."""
    import shapely
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    dmodule, bguard, bank = s110.D, s110.BG, s110.K
    features = [f for f in place_data["features"] if dmodule.usable_place_name(f["bare"])]
    tree = shapely.STRtree([f["geom"] for f in features])
    outcomes = []
    for row in data["rows"]:
        candidates = tuple(row["cands"])
        eligible = row["kind"] == bank.KIND_NO_STREET and not row["lookup_reason"] and len(candidates) >= 2
        blocked, place = None, ("NOT_RUN", ())
        if eligible:
            names = {c.key: s110.B1_PREFIX.sub("", c.key[2]) for c in candidates}
            blocked = bguard.guarded_name_in_text(row["head"], names, bguard.MODE_BLOCK)
            geometry = data["geo"].get(row["code"], {})
            polygon = geometry.get("new")
            if config.get("place") and polygon is not None:
                nearby = [features[j] for j in tree.query(polygon.buffer(dmodule.NEAR_NEW_WARD_DEG), predicate="intersects")]
                matches = dmodule.match_places(row["head"], nearby)
                polys = {k: v for k, v in geometry.get("cands", {}).items()
                         if v is not None and k in names}
                if matches:
                    place = dmodule.combine_locations([dmodule.locate_feature(f["geom"], polys) for f in matches])
        outcomes.append(s110.resolve_row_without_gold(row["L"], candidates, eligible, row["b1"], blocked, place, config))
    return outcomes


def check_a24() -> int:
    path = REPO / WORK / "v6/dump_a24.pkl"
    if not path.is_file():
        raise FileNotFoundError(path)
    dumps = {}
    for variant in ("v6", "v4"):
        with (REPO / WORK / variant / "dump_a24.pkl").open("rb") as stream:
            dumps[variant] = pickle.load(stream)
    data = dumps["v6"]
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    manifest = json.loads((REPO / RUN_MANIFEST).read_text(encoding="utf-8"))
    stored = json.loads((REPO / s110.FROZEN_OUTCOMES).read_text(encoding="utf-8"))
    if sha256(REPO / s110.FROZEN_OUTCOMES) != manifest["input_sha256"][str(s110.FROZEN_OUTCOMES)]:
        raise RuntimeError("Frozen outcome hash mismatch")
    with (REPO / s110.PLACES_PKL).open("rb") as stream:
        places = pickle.load(stream)
    expected = {
        "PRIMARY": (292, 264, 28, 181, 175, 25, 23),
        "REF-A18": (240, 216, 24, None, None, None, None),
        "REF-A21": (250, 224, 26, None, None, None, None),
        "SAFE": (282, 256, 26, None, None, None, None),
    }
    rows = [r for r in data["rows"] if r["scored"]]
    diffs, counts, row_diffs = {}, {}, set()
    if len(rows) != 875:
        diffs["scored_rows"] = len(rows)
    for system, want in expected.items():
        config = manifest["dev_frozen"]["systems"][system]
        source_data = dumps[config["polygons"]]
        resolved = resolve_dump_without_gold(source_data, config, places)
        outcomes = []
        frozen_by_id = {r["row_id"]: r["systems"][system] for r in stored["rows"]}
        for row, result, previous in zip(source_data["rows"], resolved, source_data["outcomes"][system]):
            serial = {k: result[k] for k in ("answered", "answer_cid", "set_size", "source")}
            serial["set_cids"] = list(result["set_cids"])
            if serial != frozen_by_id.get(row["row_id"]):
                row_diffs.add(row["row_id"])
            correct = int(bool(result["answered"]) and result["key"] == row["gold"])
            scored_result = {**result, "correct": correct, "silent": int(bool(result["answered"]) and not correct),
                             "set_hit": int(bool(result["set_size"]) and row["gold"] in result["set_keys"])}
            if any(scored_result[k] != previous[k] for k in ("answered", "correct", "silent", "set_size", "set_hit", "source")):
                row_diffs.add(row["row_id"])
            outcomes.append(scored_result)
        by_id = {r["row_id"]: outcomes[i] for i, r in enumerate(source_data["rows"])}
        answer = [by_id[r["row_id"]] for r in rows if by_id[r["row_id"]]["answered"]]
        sets = [by_id[r["row_id"]] for r in rows if by_id[r["row_id"]]["set_size"] >= 2]
        set1 = [by_id[r["row_id"]] for r in rows if by_id[r["row_id"]]["set_size"] == 1]
        got = (len(answer), sum(x["correct"] for x in answer), sum(x["silent"] for x in answer),
               len(sets), sum(x["set_hit"] for x in sets), len(set1), sum(x["set_hit"] for x in set1))
        if system != "PRIMARY":
            want = want[:3] + (None,) * 4
        mismatch = {str(i): {"expected": a, "actual": b} for i, (a, b) in enumerate(zip(want, got))
                    if a is not None and a != b}
        if mismatch:
            diffs[system] = mismatch
        counts[system] = got
    result = {"status": "MISMATCH" if diffs or row_diffs else "MATCH", "scored": len(rows),
              "counts": counts, "differences": diffs, "row_ids": sorted(row_diffs),
              "dump_sha256": {v: sha256(REPO / WORK / v / "dump_a24.pkl") for v in dumps}}
    (REPO / WORK / "check_a24.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    if diffs or row_diffs:
        return 2
    return 0


def extra_metrics() -> int:
    from src.evaluation.t2_extra_metrics import summarize_ambiguity, value_added_vs_default, stratified
    from src.data.administrative_mapping import province_key
    check = json.loads((REPO / WORK / "check_a24.json").read_text(encoding="utf-8"))
    if check["status"] != "MATCH":
        raise RuntimeError("A24 reproduction must match before descriptive scoring")
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    manifest = json.loads((REPO / RUN_MANIFEST).read_text(encoding="utf-8"))
    config = manifest["dev_frozen"]["systems"]["PRIMARY"]
    with (REPO / s110.PLACES_PKL).open("rb") as stream:
        places = pickle.load(stream)
    pooled, a24 = [], []
    for dataset in ("tb729", "a15", "a19", "a24"):
        folder = WORK / "v6" if dataset == "a24" else s110.DEV_V6_DIR
        with (REPO / folder / f"dump_{dataset}.pkl").open("rb") as stream:
            data = pickle.load(stream)
        for row, result in zip(data["rows"], resolve_dump_without_gold(data, config, places)):
            if not row["scored"]:
                continue
            answer = {result["key"]} if result["answered"] else set(result["set_keys"])
            item = {"cands": {c.key for c in row["cands"]}, "answer": answer, "gold": {row["gold"]},
                    "answered": bool(result["answered"]), "set_size": result["set_size"],
                    "correct": bool(result["answered"] and result["key"] == row["gold"]),
                    "default_correct": row["default_key"] == row["gold"],
                    "kind": row["kind"], "province": province_key(row["province"]), "code": row["code"]}
            pooled.append(item)
            if dataset == "a24":
                a24.append(item)
    result = {}
    for name, rows in (("a24", a24), ("pooled", pooled)):
        result[name] = {"ambiguity": summarize_ambiguity(rows), "value_added": value_added_vs_default(rows),
                        "input_limits": {"empty_candidate_rows": sum(not r["cands"] for r in rows),
                                         "single_candidate_rows": sum(len(r["cands"]) == 1 for r in rows)},
                        "by_kind": stratified(rows, "kind"), "by_province": stratified(rows, "province"),
                        "province_representative_ward": {province: min(r["code"] for r in rows if r["province"] == province and r["code"])
                                                         for province in sorted({r["province"] for r in rows})}}
    (REPO / WORK / "extra_metrics.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({name: {k: v for k, v in values.items() if k != "by_province"}
                      for name, values in result.items()}, ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump-a24", action="store_true")
    parser.add_argument("--polygons", choices=("v6", "v4"), default="v6")
    parser.add_argument("--check-a24", action="store_true")
    parser.add_argument("--pooled-summary", action="store_true")
    parser.add_argument("--extra-metrics", action="store_true")
    args = parser.parse_args(argv)
    if args.dump_a24:
        return build_dump(args.polygons)
    if args.pooled_summary:
        return pooled_summary()
    if args.check_a24:
        return check_a24()
    if args.extra_metrics:
        return extra_metrics()
    parser.error("select a stage")


if __name__ == "__main__":
    raise SystemExit(main())
