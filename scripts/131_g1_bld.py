"""G1-BLD (Sprint 5): lift 2+ ward sets with Open Buildings share; leave-one-source-out.

Steps (declaration docs/sprints/sprint_05/27_g1_bld_declaration.md, order fixed):
  --features  label-free per-candidate building counts and piece lengths (+ SHA)
  --decide    per held-out source choose theta on the other four sources' labels; save decisions (+ SHA)
  --score     verify SHAs, join held-out labels, compute BLD-C1..C4, write metrics

Interim files hold addresses and ward keys (gitignored). The processed output holds counts only.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import shapely

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_g1_bld as G  # noqa: E402
from src.evaluation import s5_o1_gates as O  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OUT = REPO / "data/interim/sprint05/g1_bld"
PROCESSED = REPO / "data/processed/evaluation/sprint05/g1_bld_20261123_v1"
SCORED_ROWS = REPO / "data/interim/sprint05/s1/development_v7/scored_rows.json"
FEATURES, DECISIONS, METRICS = OUT / "features.json", OUT / "decisions.json", OUT / "metrics.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_with_sha(path: Path, payload) -> str:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    digest = sha256(path)
    Path(str(path) + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def check_sha(path: Path) -> str:
    recorded = Path(str(path) + ".sha256").read_text(encoding="utf-8").strip()
    actual = sha256(path)
    if recorded != actual:
        raise SystemExit(f"SHA mismatch for {path}")
    return actual


def load_frozen(g0):
    """Frozen v6 answers (no gold); abort if file or dump SHA differs from the manifest."""
    manifest = json.loads(g0.S1_MANIFEST.read_text(encoding="utf-8"))
    if sha256(g0.S1_ANSWERS) != manifest["answer_sha256"]:
        raise SystemExit("frozen answers SHA mismatch")
    for rel, digest in manifest["input_sha256"].items():
        if rel in g0.DUMPS.values() and sha256(REPO / rel) != digest:
            raise SystemExit(f"dump SHA mismatch: {rel}")
    answers = json.loads(g0.S1_ANSWERS.read_text(encoding="utf-8"))
    return manifest, answers["rows"]


def load_labels(datasets) -> dict:
    """Gold ward key per (dataset, row_id) for the named datasets only."""
    wanted = set(datasets)
    rows = json.loads(SCORED_ROWS.read_text(encoding="utf-8"))
    return {(r["dataset"], r["row_id"]): r["gold"] for r in rows if r["dataset"] in wanted}


# ------------------------------------------------------------------ features
def build_features() -> int:
    o1 = importlib.import_module("scripts.130_o1_gates")
    g0 = importlib.import_module("scripts.129_g0_gates")
    manifest, answers = load_frozen(g0)
    info = {(r["dataset"], r["row_id"]): r for r in answers}
    sets = {}
    for name, rel in g0.DUMPS.items():
        with (REPO / rel).open("rb") as stream:
            sets[name] = pickle.load(stream)

    work, excluded, wanted = [], Counter(), set()
    for name, data in sets.items():
        for row in data["rows"]:
            if not row["scored"]:
                continue
            ans = info[(name, row["row_id"])]
            out = ans["v6"]
            if out["answered"] or out["set_size"] < 2:
                continue
            geo = data["geo"].get(row["code"], {})
            new = geo.get("new")
            lines = data["lines"].get(street_key(row["street"]), []) if row["street"] else []
            if new is None or not lines:
                excluded["no_new_polygon_or_no_osm_line"] += 1
                continue
            keys = [tuple(k) for k in out["set_keys"]]
            pieces = {}
            for key in keys:
                poly = geo.get("cands", {}).get(key)
                if poly is None:
                    continue
                parts = []
                for line in lines:
                    parts.extend(O.line_parts(line.intersection(new).intersection(poly)))
                if parts:
                    pieces[key] = shapely.union_all(parts)
                    wanted |= O.cells_along(pieces[key])
            if not pieces:
                excluded["no_piece_in_any_candidate"] += 1
                continue
            work.append((name, row, ans, keys, pieces, new.centroid.y))
    lon, lat, scan_info = o1.scan_buildings(wanted)
    tree = shapely.STRtree(shapely.points(lon, lat))

    features = []
    for name, row, ans, keys, pieces, lat0 in work:
        projected = {k: O.project_geometry(p, lat0) for k, p in pieces.items()}
        minx, miny, maxx, maxy = shapely.union_all(list(pieces.values())).bounds
        idx = tree.query(shapely.box(minx - 0.001, miny - 0.001, maxx + 0.001, maxy + 0.001))
        x, y = O.local_xy(lon[idx], lat[idx], lat0)
        counts = O.assign_buildings(projected, np.column_stack([x, y]))
        features.append({
            "dataset": name, "row_id": row["row_id"], "cluster": ans["cluster"],
            "code": row["code"], "street": street_key(row["street"]), "set_keys": [list(k) for k in keys],
            "counts": [int(counts.get(k, 0)) for k in keys],
            "lengths": [round(float(projected[k].length), 2) if k in projected else 0.0 for k in keys]})
    payload = {"stage": "G1_BLD_FEATURES_NO_LABELS",
               "answers_sha256": manifest["answer_sha256"],
               "buildings_cache_cells_hash": scan_info.get("cells_hash"),
               "set_ge2_rows": len(work) + sum(excluded.values()), "excluded": dict(excluded),
               "declared": {"min_total": G.MIN_TOTAL, "buffer_m": O.BUFFER_M},
               "rows": features}
    OUT.mkdir(parents=True, exist_ok=True)
    digest = write_with_sha(FEATURES, payload)
    print("features", len(features), "excluded", dict(excluded), "sha", digest)
    return 0


# ------------------------------------------------------------------ decide
def decide() -> int:
    check_sha(FEATURES)
    feats = json.loads(FEATURES.read_text(encoding="utf-8"))
    rows = feats["rows"]
    folds = {}
    for held in G.SOURCES:
        train_sources = [s for s in G.SOURCES if s != held]
        labels = load_labels(train_sources)  # held-out labels are never loaded here
        train = [r for r in rows if r["dataset"] in train_sources]
        theta, trace = G.select_theta(train, labels)
        held_rows = [r for r in rows if r["dataset"] == held]
        folds[held] = {"theta": theta, "trace": trace, "train_rows_with_features": len(train),
                       "lifted": G.lifted_rows(held_rows, theta),
                       "fixed_080_count": G.lifted_rows(held_rows, G.FIXED_THETA, "count"),
                       "fixed_080_norm": G.lifted_rows(held_rows, G.FIXED_THETA, "norm")}
        print(held, "theta", theta, "lifted", len(folds[held]["lifted"]))
    payload = {"stage": "G1_BLD_DECISIONS_BEFORE_HELDOUT_LABELS", "features_sha256": sha256(FEATURES),
               "answers_sha256": feats["answers_sha256"], "folds": folds}
    print("decisions sha", write_with_sha(DECISIONS, payload))
    return 0


# ------------------------------------------------------------------ score
def score() -> int:
    check_sha(DECISIONS)
    decisions = json.loads(DECISIONS.read_text(encoding="utf-8"))
    if decisions["features_sha256"] != check_sha(FEATURES):
        raise SystemExit("decisions were made on different features")
    g0 = importlib.import_module("scripts.129_g0_gates")
    manifest, answers = load_frozen(g0)
    if decisions["answers_sha256"] != manifest["answer_sha256"]:
        raise SystemExit("decisions were made on different answers")
    labels = load_labels(G.SOURCES)
    base = {(r["dataset"], r["row_id"]): r["v6"] for r in answers}
    rows_by_source = {s: [r for r in answers if r["dataset"] == s] for s in G.SOURCES}
    feats = json.loads(FEATURES.read_text(encoding="utf-8"))["rows"]
    feat_by_id = {(f["dataset"], f["row_id"]): f for f in feats}

    def run(kind: str):
        per, lifted_all = {}, []
        for s in G.SOURCES:
            lifted = decisions["folds"][s][kind]
            per[s] = G.score_source(rows_by_source[s], base, labels, lifted)
            per[s]["theta"] = decisions["folds"][s]["theta"] if kind == "lifted" else G.FIXED_THETA
            lifted_all += lifted
        correct = [list(r["top_key"]) == list(labels[(r["dataset"], r["row_id"])]) for r in lifted_all]
        ok = sum(correct)
        pooled = {"lifted": len(lifted_all), "lifted_correct": ok, "lifted_wrong": len(lifted_all) - ok,
                  "accuracy": round(ok / len(lifted_all), 4) if lifted_all else None,
                  "wilson_lower_95_onesided": None,
                  "ci95_cluster_bootstrap": G.cluster_bootstrap_accuracy(lifted_all, correct)}
        low = G.wilson_lower(ok, len(lifted_all))
        pooled["wilson_lower_95_onesided"] = None if low is None else round(low, 4)
        return per, pooled, lifted_all, correct

    result = {"stage": "G1_BLD_SCORED", "features_sha256": decisions["features_sha256"],
              "decisions_sha256": sha256(DECISIONS), "answers_sha256": decisions["answers_sha256"],
              "thresholds_criteria": G.CRITERIA}
    per, pooled, lifted_all, correct = run("lifted")
    result["loso"] = {"per_source": per, "pooled": pooled, "criteria": G.evaluate_criteria(pooled, per),
                      "theta_by_fold": {s: decisions["folds"][s]["theta"] for s in G.SOURCES},
                      "selection_trace": {s: decisions["folds"][s]["trace"] for s in G.SOURCES}}
    # How many lifted rows share (code, street) with a training-source row that meets the same rule.
    overlap = {}
    for s in G.SOURCES:
        theta = decisions["folds"][s]["theta"]
        train_lift = G.lifted_rows([f for f in feats if f["dataset"] != s], theta)
        train_pairs = {(feat_by_id[(r["dataset"], r["row_id"])]["code"],
                        feat_by_id[(r["dataset"], r["row_id"])]["street"]) for r in train_lift}
        overlap[s] = sum((feat_by_id[(r["dataset"], r["row_id"])]["code"],
                          feat_by_id[(r["dataset"], r["row_id"])]["street"]) in train_pairs
                         for r in decisions["folds"][s]["lifted"])
    result["loso"]["lifted_pair_also_in_training_sources"] = overlap
    for kind in ("fixed_080_count", "fixed_080_norm"):
        per_d, pooled_d, _, _ = run(kind)
        result[kind] = {"per_source": per_d, "pooled": pooled_d}
    # Wrong-by-source for the LOSO pooled lift (counts only).
    result["loso"]["lifted_by_source"] = dict(Counter(r["dataset"] for r in lifted_all))
    OUT.mkdir(parents=True, exist_ok=True)
    METRICS.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    (PROCESSED / "metrics_counts.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    (PROCESSED / "run_manifest.json").write_text(json.dumps({
        "features_sha256": result["features_sha256"], "decisions_sha256": result["decisions_sha256"],
        "answers_sha256": result["answers_sha256"], "metrics_counts_sha256": sha256(PROCESSED / "metrics_counts.json"),
        "note": "counts only; no addresses, keys, or coordinates"}, indent=1), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("loso", "fixed_080_count", "fixed_080_norm")}, ensure_ascii=False, indent=1))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--features", action="store_true")
    parser.add_argument("--decide", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.features:
        return build_features()
    if args.decide:
        return decide()
    if args.score:
        return score()
    parser.error("choose --features, --decide or --score")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
