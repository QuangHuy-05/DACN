"""CV1: PhoBERT-CRF street span in the T2 street flow (H1) and 4-5 ward sets (H2); Sprint 5, declaration 33.

WSL:  python -B scripts/134_cv1.py --answers   (no gold; freezes answers + SHA-256)
      python -B scripts/134_cv1.py --score     (joins labels only after the answer SHA is verified)
Row-level files stay in data/interim/sprint05/cv1 (gitignored); the processed folder holds counts only.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import shapely

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_cv0_gates as C0  # noqa: E402
from src.evaluation import s5_cv1 as C1  # noqa: E402
from src.evaluation.s5_geom_cache import GeometryCache  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OUT = REPO / "data/interim/sprint05/cv1"
PROCESSED = REPO / "data/processed/evaluation/sprint05/cv1_20261124_v1"
CV0 = REPO / "data/interim/sprint05/cv0"
FROZEN_SHA = "8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893"
SCORED_ROWS = REPO / "data/interim/sprint05/s1/development_v7/scored_rows.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jround(value):
    return json.loads(json.dumps(value))


def build_answers() -> None:
    cv0 = importlib.import_module("scripts.132_cv0_gates")
    s1 = importlib.import_module("scripts.120_s1_resolution_layer")
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    from src.evaluation import t2_geo_reverse as G
    if (OUT / "answers_without_gold.json").exists():
        raise FileExistsError(OUT / "answers_without_gold.json")
    if sha(s1.RUN / "answers_without_gold.json") != FROZEN_SHA:
        raise ValueError("Frozen S1 answers SHA mismatch")
    frozen = {(r["dataset"], r["row_id"]): r["v6"] for r in json.loads((s1.RUN / "answers_without_gold.json").read_text(encoding="utf-8"))["rows"]}
    legacy.existing_c1()
    config = json.loads(legacy.C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    if config["tau"] != .15:
        raise ValueError("PRIMARY tau must stay 0.15")
    places = legacy.load(REPO / legacy.S24.PLACES_PKL)
    spans = cv0.read_spans()
    # Street catalog: five dumps (as CV0) plus the extra OSM pass read at CV0.
    dumps = {ds: legacy.load(legacy.dump_path(ds)) for ds in legacy.DATASETS}
    catalog = cv0.existing_catalog(dumps)
    extra = 0
    for rec in pd.read_csv(CV0 / "streets_new/streets.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False).itertuples():
        catalog[rec.street_key].append(shapely.from_wkb(bytes.fromhex(rec.wkb_hex)))
        extra += 1
    cache = GeometryCache()
    G.street_lengths = cache.street_lengths  # same function object the S1 flow resolves (script 122 equivalence)
    legacy.S24.G.street_lengths = cache.street_lengths
    rows_out, report = [], {}
    for ds in legacy.DATASETS:
        data = legacy.project(dumps[ds])
        base = legacy.BUILDER.resolve_dump_without_gold(data, config, places)
        base_json = [jround(legacy.A2.a4_outcome(o)) for o in base]
        bad = [r["row_id"] for r, o in zip(data["rows"], base_json) if r["scored"] and o != frozen[(ds, r["row_id"])]]
        if bad:
            raise ValueError(f"{ds}: baseline differs from frozen v6 on {len(bad)} rows")
        # H1 candidates: no information, no pipeline street, PhoBERT TenDuong span with OSM geometry.
        pick = []
        for i, row in enumerate(data["rows"]):
            if not row["scored"] or row["street"] or not C0.has_no_information(base_json[i]):
                continue
            key = cv0.phobert_street(spans, ds, row["row_id"])
            if key and catalog.get(key):
                if street_key(key) != key:
                    raise ValueError("street key not idempotent: " + key)
                pick.append((i, key))
        sub_rows = [dict(data["rows"][i], street=key) for i, key in pick]
        sub = dict(data, rows=sub_rows, lines={**data["lines"], **{k: catalog[k] for _, k in pick}})
        names = {street_key(r["street"]) for r in data["rows"] if r["street"]} - {""}
        _, _, points = legacy.inference_context(ds, data, [], names | {k for _, k in pick})
        rebuilt = s1.rebuild_row_layers(legacy, sub, data["geo"], points)
        h1_out = {i: jround(legacy.A2.a4_outcome(o)) for (i, _), o in
                  zip(pick, legacy.BUILDER.resolve_dump_without_gold(rebuilt, config, places))}
        h1_rows = {i: r for (i, _), r in zip(pick, rebuilt["rows"])}
        h1_data = dict(data, lines=sub["lines"])
        info = {"h1_attempted": len(pick), "h1_gained": 0, "h2_gained": 0}
        for i, row in enumerate(data["rows"]):
            if not row["scored"]:
                continue
            b = base_json[i]
            h1 = h1_out.get(i, b) if C1.informative(h1_out.get(i, b)) else b
            final, h2, k = h1, False, len(row["cands"])
            info["h1_gained"] += (not C1.informative(b)) and C1.informative(h1)
            if not C1.informative(h1) and (row["street"] or i in h1_rows):
                target, tdata = (h1_rows[i], h1_data) if i in h1_rows else (row, data)
                touched, indexed, missing, all_keys = cv0.evidence_for_row(target, tdata, G)
                ev = C0.evidence_set(touched, indexed, missing)
                if C1.h2_applies(ev, len(all_keys)):
                    final, h2, k = C1.h2_outcome(ev), True, len(all_keys)
                    info["h2_gained"] += 1
            rows_out.append({"dataset": ds, "row_id": row["row_id"], "cluster": row["cluster"], "k": k,
                             "h1_attempted": i in h1_rows, "base": b, "h1": h1, "final": final, "h2": h2})
        report[ds] = info
        print(json.dumps({"dataset": ds, **info}), flush=True)
    if len(rows_out) != 2476:
        raise ValueError("Development universe changed")
    path = OUT / "answers_without_gold.json"
    write_json(path, {"stage": "CV1_ANSWERS_NO_GOLD", "config": config, "rows": rows_out})
    (OUT / "answers_without_gold.json.sha256").write_text(sha(path) + "\n", encoding="utf-8")
    write_json(OUT / "answers_manifest.json", {
        "stage": "CV1_ANSWERS_FROZEN_NO_GOLD", "created_utc": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows_out), "answer_sha256": sha(path), "frozen_s1_sha256": FROZEN_SHA, "by_dataset": report,
        "extra_osm_ways": extra, "geometry_cache": {"hits": cache.hits, "misses": cache.misses},
        "input_sha256": {str(p.relative_to(REPO)): sha(p) for p in (
            CV0 / "pcrf_spans.jsonl", CV0 / "streets_new/streets.csv", CV0 / "gate.json",
            REPO / "docs/sprints/sprint_05/33_cv1_declaration.md")},
        "code_sha256": {str(p.relative_to(REPO)): sha(p) for p in (
            Path(__file__), REPO / "src/evaluation/s5_cv1.py", REPO / "src/evaluation/s5_cv0_gates.py",
            REPO / "scripts/132_cv0_gates.py")},
        "protocol": "PRIMARY+S1 v6 baseline; H1 street flow via rebuild_row_layers; H2 evidence sets 4-5; tau 0.15; no tuning"})
    print(json.dumps({"stage": "ANSWERS_FROZEN", "sha256": sha(path)}), flush=True)


def score() -> None:
    manifest = json.loads((OUT / "answers_manifest.json").read_text(encoding="utf-8"))
    path = OUT / "answers_without_gold.json"
    if sha(path) != manifest["answer_sha256"] or sha(path) != (OUT / "answers_without_gold.json.sha256").read_text().strip():
        raise ValueError("Answer SHA mismatch before labels")
    if (OUT / "metrics.json").exists():
        raise FileExistsError(OUT / "metrics.json")
    answers = json.loads(path.read_text(encoding="utf-8"))["rows"]
    gold = {(r["dataset"], r["row_id"]): r["gold"] for r in json.loads(SCORED_ROWS.read_text(encoding="utf-8"))}
    if {(r["dataset"], r["row_id"]) for r in answers} != set(gold):
        raise ValueError("Answer and label universes differ")
    rows = [dict(r, gold=gold[r["dataset"], r["row_id"]]) for r in answers]
    by_source = {ds: C1.score_rows([r for r in rows if r["dataset"] == ds], with_ci=False)
                 for ds in ("tb729", "a15", "a19", "a24", "c1")}
    pooled = C1.score_rows(rows)
    verdict = C1.criteria(by_source, pooled)
    result = {"stage": "CV1_SCORED", "answer_sha256": manifest["answer_sha256"], "by_source": by_source,
              "pooled": pooled, "criteria": verdict,
              "ci": {"resamples": C1.BOOTSTRAP, "seed": C1.SEED, "cluster": "new ward code"},
              "interpretation": "Development data reused; not external validation"}
    write_json(OUT / "metrics.json", result)
    (OUT / "metrics.json.sha256").write_text(sha(OUT / "metrics.json") + "\n", encoding="utf-8")
    write_json(PROCESSED / "metrics_counts.json", result)  # counts only: no row ids, addresses or keys
    print(json.dumps({"criteria": verdict, "h1": pooled["h1"], "h2": pooled["h2"],
                      "coverage": [pooled["coverage_before"], pooled["coverage_after_h1"], pooled["coverage_after_h1_h2"]]},
                     ensure_ascii=False, indent=1))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--answers", action="store_true")
    mode.add_argument("--score", action="store_true")
    args = parser.parse_args()
    build_answers() if args.answers else score()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
