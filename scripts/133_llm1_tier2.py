"""LLM1: local LLM second tier with abstention for T2 new -> old (Sprint 5, declaration 31).

Stages (run in order):
  --build-context  WSL venv. Label-free context for baseline no-information rows (reads no gold).
  --run            Plain Python (stdlib only) with llama-server on 127.0.0.1:8085. Resumable. Raw outputs.
  --decide         Stdlib only. Label-free decisions + SHA manifest, written before any label is joined.
  --score          WSL venv. Joins labels AFTER decisions are hashed; LOSO theta; criteria; counts only.

Addresses live only in data/interim/sprint05/llm1 (gitignored). data/processed gets counts only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_llm1 as L  # noqa: E402

OUT = REPO / "data/interim/sprint05/llm1"
PROCESSED = REPO / "data/processed/evaluation/sprint05/llm1_20261124_v1"
CONTEXT = OUT / "context_v1.jsonl"
PROMPTS = OUT / "prompts_v1.json"
DECISIONS = OUT / "decisions_v1.jsonl"
DECISION_MANIFEST = OUT / "decisions_manifest_v1.json"
SERVER = "http://127.0.0.1:8085"
VARIANTS = ("rag", "know")
SOURCES = ("tb729", "a15", "a19", "a24", "c1", "s3")
SEED = 20261014


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ====================================================================== build-context
def build_context() -> int:
    import importlib
    import pickle
    import csv
    import pandas as pd
    import shapely
    from src.evaluation import s5_o1_gates as O
    from src.evaluation import s5_cv0_gates as CV
    from src.evaluation.t2_lookup import T2Table, street_key

    g0 = importlib.import_module("scripts.129_g0_gates")
    diag = importlib.import_module("scripts.113_diagnose_t2_a24")
    s3mod = importlib.import_module("scripts.121_run_t2_s3")
    OUT.mkdir(parents=True, exist_ok=True)
    if CONTEXT.exists():
        raise SystemExit("context_v1.jsonl exists; refusing to overwrite")

    # Frozen answers must match their recorded SHA before use.
    for name, path, manifest in (("s1", g0.S1_ANSWERS, g0.S1_MANIFEST), ("s3", g0.S3_ANSWERS, g0.S3_SHA)):
        if g0.sha256(path) not in json.dumps(g0.load_json(manifest)):
            raise SystemExit(f"{name}: frozen answer SHA not in manifest")
        print(name, "SHA_OK", flush=True)
    s1 = g0.load_json(g0.S1_ANSWERS)
    s3 = g0.load_json(g0.S3_ANSWERS)
    outcome = {(r["dataset"], r["row_id"]): r["v6"] for r in s1["rows"]}
    for r in s3["rows"]:
        outcome[("s3", r["row_id"])] = r["systems"]["PRIMARY+S1"]

    polygons, _, _ = g0.load_old_wards()
    sets = {}
    for name, rel in g0.DUMPS.items():
        with (REPO / rel).open("rb") as stream:
            sets[name] = pickle.load(stream)

    # OSM named features (<= 30/06/2025) and street line catalogue (dump lines + S3 streets).
    with (REPO / "data/interim/evaluation/a21_dev_pooled_20261110/places.pkl").open("rb") as stream:
        features = pickle.load(stream)["features"]
    features = [f for f in features if f.get("name")]
    place_tree = shapely.STRtree([f["geom"] for f in features])
    line_keys, line_geoms, seen = [], [], set()
    for data in sets.values():
        for key, lines in data["lines"].items():
            for ln in lines:
                sig = (key, ln.wkb_hex[:200], ln.length)
                if sig not in seen:
                    seen.add(sig)
                    line_keys.append(key)
                    line_geoms.append(ln)
    streets = pd.read_csv(REPO / "data/interim/osm/s3_streets_s5_v1/streets.csv", dtype=str, encoding="utf-8-sig")
    for k, wkb in zip(streets["street_key"], streets["wkb_hex"]):
        ln = shapely.from_wkb(bytes.fromhex(wkb))
        sig = (k, ln.wkb_hex[:200], ln.length)
        if sig not in seen:
            seen.add(sig)
            line_keys.append(k)
            line_geoms.append(ln)
    line_tree = shapely.STRtree(line_geoms)
    print("places", len(features), "lines", len(line_geoms), flush=True)

    new_polygons = {}
    for data in sets.values():
        for code, geo in data["geo"].items():
            if geo.get("new") is not None:
                new_polygons.setdefault(code, geo["new"])

    kind_label = {"place=hamlet": "thôn/ấp", "place=village": "làng/thôn", "place=suburb": "khu vực",
                  "place=neighbourhood": "khu phố", "place=quarter": "khu phố", "place=locality": "địa danh",
                  "place=isolated_dwelling": "địa danh", "place=town": "thị trấn", "place=city_block": "khu phố"}

    def entities_for(new_poly, cand_polys: dict, address_tokens):
        lat0 = new_poly.centroid.y
        ents = []
        for i in place_tree.query(new_poly, predicate="intersects"):
            f = features[i]
            hit = [k for k, p in cand_polys.items() if p is not None and p.intersects(f["geom"])]
            ents.append({"name": f["name"], "kind": kind_label.get(f["kind"], "địa danh"),
                         "ward_key": list(hit[0]) if len(hit) == 1 else None})
        by_street = defaultdict(list)
        for i in line_tree.query(new_poly, predicate="intersects"):
            by_street[line_keys[i]].append(line_geoms[i])
        for key, lines in by_street.items():
            if not L.overlap_score("đường " + key, address_tokens):
                continue
            inside = shapely.union_all([ln.intersection(new_poly) for ln in lines])
            long_in = [k for k, p in cand_polys.items() if p is not None and
                       O.project_geometry(inside.intersection(p), lat0).length >= CV.MIN_TOUCH_M]
            ents.append({"name": key, "kind": "đường", "ward_key": list(long_in[0]) if len(long_in) == 1 else None})
        return ents

    def make_record(source, row_id, code, address, cands, new_poly, cand_polys, group, extra):
        cands = sorted(cands, key=lambda c: tuple(c.key))
        names = [c.display() for c in cands]
        keys = [list(c.key) for c in cands]
        flags = {"n_cands": len(cands), "cands_without_polygon": sum(cand_polys.get(tuple(c.key)) is None for c in cands),
                 "has_new_polygon": new_poly is not None}
        if new_poly is None:
            usable = [p for p in cand_polys.values() if p is not None]
            new_poly = shapely.union_all(usable) if usable else None
            flags["new_polygon_from_candidates"] = new_poly is not None
        entities = []
        if new_poly is not None:
            tokens = L.content_tokens(address, exclude=L.content_tokens(extra["new_ward"] + " " + extra["province"]))
            entities = L.rank_entities(entities_for(new_poly, cand_polys, tokens), tokens)
        know = L.know_request(address, names)
        rag = L.rag_request(address, names, keys, entities) if entities else None
        return {"source": source, "row_id": row_id, "cluster": code, "address": address, "cand_names": names,
                "cand_keys": keys, "entities": entities, "group": group, "flags": flags,
                "know_request": know, "rag_request": rag}

    records, skipped = [], Counter()
    for name, data in sets.items():
        for row in data["rows"]:
            if not row["scored"]:
                continue
            out = outcome[(name, row["row_id"])]
            if not CV.has_no_information(out):
                continue
            if len(row["cands"]) < 2 or not row["cands"][0].edges:
                skipped[f"{name}:fewer_than_2_candidates"] += 1  # no candidate list to offer the model
                continue
            edge = row["cands"][0].edges[0]
            address = ", ".join(p for p in (row["head"].strip(" ,"), edge.new_ward, edge.new_province) if p)
            geo = data["geo"].get(row["code"], {})
            geometry = {**geo, "line_count": len(data["lines"].get(street_key(row["street"]), []))}
            group, _, _ = diag.classify_row(row, out, geometry)  # set_size 0: gold not consulted
            cand_polys = {tuple(c.key): geo.get("cands", {}).get(tuple(c.key), polygons.get("|".join(c.key)))
                          for c in row["cands"]}
            records.append(make_record(name, row["row_id"], row["code"], address, list(row["cands"]),
                                       geo.get("new"), cand_polys, group,
                                       {"new_ward": edge.new_ward, "province": edge.new_province}))
    table = T2Table.load(s3mod.C1.GAZETTEER)
    with g0.S3_ROWS.open(encoding="utf-8-sig", newline="") as stream:
        s3_rows = list(csv.DictReader(stream))
    for row in s3_rows:
        if row["main"] != "True" or not CV.has_no_information(outcome[("s3", row["row_id"])]):
            continue
        _, _, cands, reason, code, _ = s3mod.new_site(table, row["new_text"])
        if reason or len(cands) < 2:
            raise SystemExit(f"S3 row without candidates: {row['row_id']}")
        cand_polys = {tuple(c.key): polygons.get("|".join(c.key)) for c in cands}
        group = "S3_STREET" if row["new_street"] else "S3_NO_STREET"
        records.append(make_record("s3", row["row_id"], code, row["new_text"], cands, new_polygons.get(code),
                                   cand_polys, group, {"new_ward": row["new_ward"], "province": row["new_province"]}))
    with CONTEXT.open("w", encoding="utf-8", newline="\n") as stream:
        for rec in records:
            stream.write(json.dumps(rec, ensure_ascii=False) + "\n")
    PROMPTS.write_text(json.dumps({"templates_sha256": L.prompt_templates_sha(), "system": L.SYSTEM_PROMPT,
                                   "know": L.KNOW_USER_TEMPLATE, "rag": L.RAG_USER_TEMPLATE}, ensure_ascii=False,
                                  indent=2), encoding="utf-8")
    (OUT / "context_v1.jsonl.sha256").write_text(sha256(CONTEXT) + "\n", encoding="utf-8")
    c = Counter(r["source"] for r in records)
    print("skipped", dict(skipped))
    (OUT / "context_skipped_v1.json").write_text(json.dumps(dict(skipped)), encoding="utf-8")
    print("rows", len(records), dict(c), "with entities", sum(bool(r["entities"]) for r in records))
    print("context sha", sha256(CONTEXT), "prompt sha", L.prompt_templates_sha())
    return 0


# ====================================================================== run (stdlib only)
def post(body: dict) -> dict:
    req = urllib.request.Request(SERVER + "/v1/chat/completions", json.dumps(body).encode("utf-8"),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))


def run(variant: str, source: str, max_minutes: float) -> int:
    if variant not in VARIANTS:
        raise SystemExit("variant must be rag or know")
    raw_path = OUT / f"raw_{variant}_{source}.jsonl"
    done = {r["row_id"] for r in read_jsonl(raw_path)}
    todo = [r for r in read_jsonl(CONTEXT) if r["source"] == source and r["row_id"] not in done]
    deadline = time.time() + max_minutes * 60
    count = 0
    with raw_path.open("a", encoding="utf-8", newline="\n") as stream:
        for rec in todo:
            if time.time() > deadline:
                break
            req = rec[f"{variant}_request"]
            base = {"source": source, "row_id": rec["row_id"], "variant": variant}
            if req is None:
                row = {**base, "status": "SKIPPED_NO_ENTITY"}
            else:
                body = {"messages": req["messages"], "temperature": 0, "seed": 1, "max_tokens": 80,
                        "cache_prompt": True, "logprobs": True, "top_logprobs": 5,
                        "response_format": {"type": "json_schema", "json_schema": {
                            "name": "a", "strict": True, "schema": req["schema"]}}}
                t0 = time.time()
                try:
                    resp = post(body)
                    choice = resp["choices"][0]
                    row = {**base, "status": "CALLED", "wall_s": round(time.time() - t0, 3),
                           "finish_reason": choice.get("finish_reason"), "content": choice["message"]["content"],
                           "prompt_tokens": resp["usage"]["prompt_tokens"],
                           "completion_tokens": resp["usage"]["completion_tokens"],
                           "logprob_tokens": choice.get("logprobs", {}).get("content", [])
                           if variant == "know" else None}
                except Exception as exc:  # noqa: BLE001  record and keep going; retried on next resume
                    row = {**base, "status": "HTTP_ERROR", "wall_s": round(time.time() - t0, 3), "error": repr(exc)[:200]}
                    if "HTTP_ERROR" == row["status"]:
                        print("error", row["row_id"], row["error"], flush=True)
                        time.sleep(5)
                        continue  # not appended: resume will retry
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            count += 1
    print(f"{variant} {source}: wrote {count}, remaining {len(todo) - count}", flush=True)
    return 0


# ====================================================================== decide (label-free)
def decide() -> int:
    if DECISIONS.exists():
        raise SystemExit("decisions_v1.jsonl exists; refusing to overwrite")
    ctx = {(r["source"], r["row_id"]): r for r in read_jsonl(CONTEXT)}
    raw_files = sorted(OUT.glob("raw_*.jsonl"))
    out_rows = []
    raw_by = {}
    for path in raw_files:
        for r in read_jsonl(path):
            raw_by[(r["source"], r["row_id"], r["variant"])] = r
    missing = [(k, v) for k in ctx for v in VARIANTS if (*k, v) not in raw_by]
    if missing:
        raise SystemExit(f"raw outputs missing for {len(missing)} (row, variant) pairs")
    for (source, row_id), rec in ctx.items():
        labels = L.candidate_labels(len(rec["cand_names"]))
        keys = rec["cand_keys"]
        for variant in VARIANTS:
            raw = raw_by[(source, row_id, variant)]
            base = {"source": source, "row_id": row_id, "cluster": rec["cluster"], "variant": variant,
                    "group": rec["group"], "status": raw["status"]}
            if raw["status"] == "SKIPPED_NO_ENTITY":
                out_rows.append({**base, "answer": None, "reason": "NO_ENTITY", "conf": None})
                continue
            output = L.parse_json_output(raw["content"]) if raw.get("finish_reason") == "stop" else None
            if variant == "rag":
                d = L.decide_rag(output, rec["entities"], labels, keys)
                out_rows.append({**base, "answer": d["answer"], "reason": d["reason"], "conf": None,
                                 "raw_abstain": bool(output and output.get("abstain") is True)})
            else:
                lp = L.parse_label_logprob(raw["logprob_tokens"] or [], "choice")
                d = L.decide_know(output, labels, keys, lp["prob"] if lp else None)
                out_rows.append({**base, "answer": d["choice_key"], "reason": d["reason"], "conf": d["conf"]})
    with DECISIONS.open("w", encoding="utf-8", newline="\n") as stream:
        for r in out_rows:
            stream.write(json.dumps(r, ensure_ascii=False) + "\n")
    raw_walls = defaultdict(float)
    for (source, _, variant), r in raw_by.items():
        raw_walls[f"{variant}:{source}"] += r.get("wall_s", 0.0)
    manifest = {"stage": "DECISIONS_LABEL_FREE", "decisions_sha256": sha256(DECISIONS),
                "context_sha256": sha256(CONTEXT), "prompts_templates_sha256": L.prompt_templates_sha(),
                "raw_sha256": {p.name: sha256(p) for p in raw_files},
                "wall_seconds": {k: round(v, 1) for k, v in sorted(raw_walls.items())},
                "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    DECISION_MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("decisions_sha256", "context_sha256")}))
    return 0


# ====================================================================== score
def score() -> int:
    import importlib
    import numpy as np
    from src.evaluation import stats
    from src.evaluation.t2_transfer_posthoc import accepted_accuracy

    manifest = json.loads(DECISION_MANIFEST.read_text(encoding="utf-8"))
    if sha256(DECISIONS) != manifest["decisions_sha256"] or sha256(CONTEXT) != manifest["context_sha256"]:
        raise SystemExit("decision/context SHA mismatch: refusing to join labels")
    for name, digest in manifest["raw_sha256"].items():
        if sha256(OUT / name) != digest:
            raise SystemExit(f"raw SHA mismatch {name}")
    if L.prompt_templates_sha() != manifest["prompts_templates_sha256"]:
        raise SystemExit("prompt template SHA mismatch")

    ctx = {(r["source"], r["row_id"]): r for r in read_jsonl(CONTEXT)}
    decisions = {(d["source"], d["row_id"], d["variant"]): d for d in read_jsonl(DECISIONS)}
    raw = {}
    for path in OUT.glob("raw_*.jsonl"):
        for r in read_jsonl(path):
            raw[(r["source"], r["row_id"], r["variant"])] = r

    # ---- labels and baseline (joined only now) ----
    scored = json.loads((REPO / "data/interim/sprint05/s1/development_v7/scored_rows.json").read_text(encoding="utf-8"))
    gold, base = {}, {s: Counter() for s in SOURCES}
    base_clusters = {s: [] for s in SOURCES}
    for r in scored:
        s, v = r["dataset"], r["v6"]
        key = tuple(r["gold"]) if r.get("gold") else None
        gold[(s, r["row_id"])] = key
        base[s]["scored"] += 1
        info = bool(v["answered"]) or v["set_size"] >= 1
        base[s]["info"] += info
        if v["answered"]:
            base[s]["answered"] += 1
            base[s]["correct"] += tuple(v["key"]) == key
    s3mod = importlib.import_module("scripts.121_run_t2_s3")
    s3_scored = json.loads((REPO / "data/interim/sprint05/s3/scored_rows_v1.json").read_text(encoding="utf-8"))["PRIMARY+S1"]
    for r in s3_scored:
        b = base["s3"]
        b["scored"] += 1
        b["info"] += bool(r["answered"]) or r["set_size"] >= 1
        b["answered"] += r["answered"]
        b["correct"] += r["correct"]
    table = s3mod.T2Table.load(s3mod.C1.GAZETTEER)
    import csv
    with (REPO / "data/interim/sprint05/s3/prepared_v1/candidates_parsed.csv").open(encoding="utf-8-sig", newline="") as st:
        for row in csv.DictReader(st):
            if ("s3", row["row_id"]) in ctx:
                g, _, _ = s3mod.old_site(table, row["old_text"])
                if g.status != "RESOLVED":
                    raise SystemExit("S3 gold unresolved " + row["row_id"])
                gold[("s3", row["row_id"])] = tuple(g.key)
    missing_gold = [k for k in ctx if gold.get(k) is None]
    if missing_gold:
        raise SystemExit(f"rows without gold: {len(missing_gold)}")

    # ---- V-KNOW raw picks with correctness, theta by LOSO ----
    know_records = []
    for (s, rid), rec in ctx.items():
        d = decisions[(s, rid, "know")]
        know_records.append({"source": s, "row_id": rid,
                             "conf": d["conf"] if d["answer"] is not None else None,
                             "correct": d["answer"] is not None and tuple(d["answer"]) == gold[(s, rid)]})
    theta = {s: L.choose_theta(know_records, s) for s in SOURCES}

    def final(s, rid, variant):
        d = decisions[(s, rid, variant)]
        if variant == "rag":
            return d["answer"]
        if d["answer"] is None or theta[s] is None or d["conf"] is None or d["conf"] < theta[s]:
            return None
        return d["answer"]

    def summarize(rows):
        """rows: list of (source, row_id, answer_key_or_None). Pooled and per-source metrics vs baseline."""
        per = {}
        for s in SOURCES:
            mine = [r for r in rows if r[0] == s]
            ans = [r for r in mine if r[2] is not None]
            cor = sum(tuple(r[2]) == gold[(s, r[1])] for r in ans)
            b = base[s]
            acc_b = b["correct"] / b["answered"] if b["answered"] else None
            acc_c = (b["correct"] + cor) / (b["answered"] + len(ans)) if b["answered"] + len(ans) else None
            per[s] = {"rows": len(mine), "new_answered": len(ans), "new_correct": cor,
                      "new_accuracy": round(cor / len(ans), 4) if ans else None,
                      "wilson_lower": round(L.wilson_lower(cor, len(ans)), 4) if ans else None,
                      "baseline_answered": b["answered"], "baseline_accuracy": round(acc_b, 4) if acc_b is not None else None,
                      "combined_accuracy": round(acc_c, 4) if acc_c is not None else None,
                      "drop": round(acc_b - acc_c, 4) if acc_b is not None and acc_c is not None else None,
                      "info_rows_baseline": b["info"], "scored": b["scored"],
                      "clusters": len({ctx[(r[0], r[1])]["cluster"] for r in ans})}
        ans = [r for r in rows if r[2] is not None]
        cor = sum(tuple(r[2]) == gold[(r[0], r[1])] for r in ans)
        pooled = {"new_answered": len(ans), "new_correct": cor,
                  "new_accuracy": round(cor / len(ans), 4) if ans else None,
                  "wilson_lower": round(L.wilson_lower(cor, len(ans)), 4) if ans else None,
                  "clusters": len({(r[0], ctx[(r[0], r[1])]["cluster"]) for r in ans})}
        if ans:
            units = np.array([[float(tuple(r[2]) == gold[(r[0], r[1])]), 1.0] for r in ans])
            clusters = [f"{r[0]}:{ctx[(r[0], r[1])]['cluster']}" for r in ans]
            ci = stats.cluster_bootstrap_ci(accepted_accuracy, units, clusters, 10000, seed=SEED)
            pooled["ci_low"], pooled["ci_high"] = ci.get("ci_low"), ci.get("ci_high")
        worst = max((v["drop"] for v in per.values() if v["drop"] is not None), default=None)
        pooled["max_drop"] = worst
        pooled["criteria"] = {
            "LLM-C1": bool(pooled["new_accuracy"] is not None and pooled["new_accuracy"] >= 0.90),
            "LLM-C2": bool(len(ans) >= 30 and pooled["clusters"] >= 10),
            "LLM-C3": bool(worst is None or worst <= 0.01)}
        pooled["verdict"] = "SUPPORTED_ON_DEV" if all(pooled["criteria"].values()) else "NEGATIVE"
        return {"per_source": per, "pooled": pooled}

    keys_all = list(ctx)
    results = {}
    rows_by_variant = {v: [(s, rid, final(s, rid, v)) for s, rid in keys_all] for v in VARIANTS}
    rows_by_variant["combined"] = [
        (s, rid, rag if (rag := final(s, rid, "rag")) is not None else final(s, rid, "know")) for s, rid in keys_all]
    for name, rows in rows_by_variant.items():
        results[name] = summarize(rows)

    # ---- operational statistics and group errors ----
    ops = {}
    for variant in VARIANTS:
        calls = [r for k, r in raw.items() if k[2] == variant and r["status"] == "CALLED"]
        decs = [d for k, d in decisions.items() if k[2] == variant]
        ops[variant] = {"rows": len(decs), "calls": len(calls), "skipped_no_entity": sum(d["reason"] == "NO_ENTITY" for d in decs),
                        "wall_seconds": round(sum(r["wall_s"] for r in calls), 1),
                        "mean_seconds_per_call": round(sum(r["wall_s"] for r in calls) / len(calls), 2) if calls else None,
                        "bad_json": sum(d["reason"] == "BAD_JSON" for d in decs),
                        "reasons": dict(Counter(d["reason"] for d in decs)),
                        "refusal_rate_final": round(sum(final(s, rid, variant) is None for s, rid in keys_all) / len(keys_all), 4)}
    groups = {}
    for name, rows in rows_by_variant.items():
        g = defaultdict(Counter)
        for s, rid, ans in rows:
            grp = ctx[(s, rid)]["group"]
            g[grp]["rows"] += 1
            if ans is not None:
                g[grp]["answered"] += 1
                g[grp]["correct"] += tuple(ans) == gold[(s, rid)]
        groups[name] = {k: dict(v) for k, v in sorted(g.items())}
    flag_counts = Counter()
    for rec in ctx.values():
        flag_counts["rows"] += 1
        flag_counts["with_entities"] += bool(rec["entities"])
        flag_counts["entities_with_ward"] += any(e["ward_key"] for e in rec["entities"])
        flag_counts["no_new_polygon"] += not rec["flags"]["has_new_polygon"]
        flag_counts["cands_without_polygon"] += rec["flags"]["cands_without_polygon"] > 0
    know_picks = [r for r in know_records if r["conf"] is not None]
    grid_table = {str(t): {"picked": sum(r["conf"] >= t for r in know_picks),
                           "correct": sum(r["correct"] for r in know_picks if r["conf"] >= t)} for t in L.THETA_GRID}
    result = {"stage": "LLM1_SCORED", "seed": SEED, "bootstrap": 10000, "theta_loso": theta,
              "context_rows_by_source": dict(Counter(k[0] for k in ctx)), "baseline": {s: dict(v) for s, v in base.items()},
              "variants": results, "operational": ops, "groups": groups, "context_flags": dict(flag_counts),
              "know_theta_grid_all_sources": grid_table,
              "input_manifest": manifest}
    PROCESSED.mkdir(parents=True, exist_ok=True)
    target = PROCESSED / "llm1_counts.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROCESSED / "llm1_counts.json.sha256").write_text(sha256(target) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("theta_loso", "operational")}, ensure_ascii=False, indent=1))
    for name in results:
        print(name, json.dumps(results[name]["pooled"], ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    for flag in ("--build-context", "--run", "--decide", "--score"):
        g.add_argument(flag, action="store_true")
    ap.add_argument("--variant", choices=VARIANTS)
    ap.add_argument("--source", choices=SOURCES)
    ap.add_argument("--max-minutes", type=float, default=50.0)
    a = ap.parse_args()
    if a.build_context:
        return build_context()
    if a.run:
        if not (a.variant and a.source):
            raise SystemExit("--run needs --variant and --source")
        return run(a.variant, a.source, a.max_minutes)
    return decide() if a.decide else score()


if __name__ == "__main__":
    raise SystemExit(main())
