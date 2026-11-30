"""S4-BIDV: seventh external test set for T2 new -> old, mode M2 (declaration 45, results 46).

WSL, in this order (each stage refuses to overwrite its output):
  python -B scripts/141_s4_bidv.py --extract     parse 9 HTML notices -> pairs_raw.csv (interim)
  python -B scripts/141_s4_bidv.py --prepare     candidates, answer key, filters, label-free counts, gate
  python -B scripts/141_s4_bidv.py --pcrf-input  new-side text of main rows for PhoBERT-CRF
  (neural runtime)  scripts/141a_s4_bidv_pcrf_spans.py
  python -B scripts/141_s4_bidv.py --streets-h1  one OSM pass for street names PhoBERT found
  python -B scripts/141_s4_bidv.py --answers     frozen M2 answers on the new address only + SHA-256
  python -B scripts/141_s4_bidv.py --score       ONE-TIME scoring (after docs/.../45 declaration exists)

M2 = PRIMARY+S1 v6 -> H1 (PhoBERT-CRF street span in the street flow) -> H2 (set of 4-5 wards), exactly as
scripts/134_cv1.py; nothing is tuned. Row-level files stay in data/interim (public repo: no addresses).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_s4_bidv as B  # noqa: E402
from src.evaluation.s5_province_alias import normalize_address_province  # noqa: E402

RAW = REPO / "data/raw/sprint05_bidv_manual"
BASE = REPO / "data/interim/sprint05/s4_bidv"
PREP = BASE / "prepared_v1"
STREETS = REPO / "data/interim/osm/s4_bidv_streets_v1"
H1_STREETS = BASE / "streets_h1"
ANSWERS = BASE / "answers_v1"
SCORE_OUT = REPO / "data/processed/evaluation/sprint05/s4_bidv_20261130_v1"
DECLARATION = REPO / "docs/sprints/sprint_05/45_s4_bidv_declaration.md"
S3_CANDIDATES = REPO / "data/interim/sprint05/s3/candidates.csv"
PAIR_FIELDS = ["doc_id", "row_no", "ten_diem", "dia_chi_cu", "dia_chi_moi", "verbatim", "status"]
CAND_FIELDS = ["row_id", "source", "page", "stt", "unit_name", "old_text", "new_text", "extraction_method", "note"]
EXPECTED_PAIRS = 199
UNIT_KINDS = ("xã", "phường", "đặc khu", "thị trấn")


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv_rows(path: Path, required) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(required) <= set(reader.fieldnames or []):
            raise ValueError(f"missing columns in {path.name}")
        return list(reader)


def write_csv_new(path: Path, rows, fields) -> None:
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def s3mod():
    return importlib.import_module("scripts.121_run_t2_s3")


def unit_kind(text: str) -> str:
    return next((k for k in UNIT_KINDS if text.lower().startswith(k + " ")), "unknown")


# ------------------------------------------------------------------ 1. extract
def extract() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    target = BASE / "pairs_raw.csv"
    if target.exists():
        raise FileExistsError(target)
    sums = {}
    for line in (RAW / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = digest
    pairs, per_doc = [], {}
    for name in sorted(sums):
        if sha(RAW / name) != sums[name]:
            raise ValueError("raw SHA-256 mismatch: " + name)
        doc = Path(name).stem
        got = B.extract_pairs((RAW / name).read_text(encoding="utf-8"), doc)
        per_doc[doc] = len(got)
        pairs.extend(got)
    unclear = [p for p in pairs if p["status"] != "OK"]
    not_verbatim = [p for p in pairs if not B.old_text_in_verbatim(p)]
    write_csv_new(target, pairs, PAIR_FIELDS)
    report = {"rows": len(pairs), "expected": EXPECTED_PAIRS, "count_matches": len(pairs) == EXPECTED_PAIRS,
              "per_doc": per_doc, "unclear": len(unclear), "old_or_new_not_in_verbatim": len(not_verbatim),
              "raw_sha256": sums, "pairs_raw_sha256": sha(target)}
    write_json(BASE / "extract_check.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ 2. prepare (answer key and filters)
def load_used(S3, table):
    """Same overlap sets as S3 plus S3 itself (both sides are compared)."""
    used, hashes = S3.load_used(table)
    rows = read_csv_rows(S3_CANDIDATES, ("new_text", "old_text"))
    hashes["S3"] = sha(S3_CANDIDATES)
    for row in rows:
        for side, col in (("new", "new_text"), ("old", "old_text")):
            text = row[col].strip()
            if text:
                used[side + "_texts"].add(S3.normalize_for_overlap(normalize_address_province(text)))
        if row["new_text"].strip():
            *_, site = S3.new_site(table, row["new_text"])
            if site is not None:
                used["new_sites"].add(site)
        if row["old_text"].strip():
            *_, site = S3.old_site(table, row["old_text"])
            if site is not None:
                used["old_sites"].add(site)
    return used, hashes


def prepare() -> None:
    S3 = s3mod()
    K, C1, S24, T2Table = S3.K, S3.C1, S3.S24, S3.T2Table
    C1.require_new([PREP, STREETS, BASE / "candidates.csv"])
    pairs = read_csv_rows(BASE / "pairs_raw.csv", PAIR_FIELDS)
    if len(pairs) != EXPECTED_PAIRS:
        raise ValueError("pair count differs from the 199 counted by grep")
    rows = []
    for i, p in enumerate(pairs, 1):
        rows.append({"row_id": f"bidv_{i:04d}", "source": p["doc_id"], "page": "0", "stt": p["row_no"],
                     "unit_name": p["ten_diem"], "old_text": p["dia_chi_cu"], "new_text": p["dia_chi_moi"],
                     "extraction_method": "HTML_PARSE", "note": p["status"]})
    write_csv_new(BASE / "candidates.csv", rows, CAND_FIELDS)
    verbatim = {r["row_id"]: " ".join(p["verbatim"].split()).casefold() for r, p in zip(rows, pairs)}
    table = T2Table.load(C1.GAZETTEER)
    used, hashes = load_used(S3, table)
    parsed = []
    for row in rows:
        q, pn, cands, reason, code, ns = S3.new_site(table, row["new_text"])
        gold, po, os_ = S3.old_site(table, row["old_text"])
        n_over, o_over = S3.overlap_flags(row["new_text"], row["old_text"], ns, os_, used)
        status = S3.filter_status(gold, po, pn, cands, reason, n_over, o_over)
        # Automatic 100% source check: the old ward string of the answer occurs verbatim in the stored text.
        if status == "MAIN" and " ".join(po.ward.split()).casefold() not in verbatim[row["row_id"]]:
            status = "GOLD_NOT_VERBATIM"
        if row["note"] != "OK":
            status = "UNCLEAR_EXTRACT"
        cluster = code or "NO_CODE:" + row["row_id"]
        key = (cluster, K.house_key(pn.house), K.street_cmp_key(pn.street),
               "" if pn.street else S3.normalize_for_overlap(row["new_text"]))
        parsed.append(dict(row=row, q=q, pn=pn, po=po, gold=gold, status=status, cluster=cluster, key=key,
                           new_overlap=n_over, old_overlap=o_over, candidates=len(cands)))
    seen = set()
    for item in sorted(parsed, key=lambda x: x["row"]["row_id"]):  # one row per site, as S3
        item["duplicate"] = item["key"] in seen
        seen.add(item["key"])
    main = [x for x in parsed if x["status"] == "MAIN" and not x["duplicate"]]
    PREP.mkdir(parents=True)
    fields = CAND_FIELDS + ["old_ward", "old_district", "old_province", "old_house", "old_street", "new_ward",
                            "new_province", "new_house", "new_street", "gold_status", "candidate_count", "cluster",
                            "overlap_new", "overlap_old", "filter_status", "duplicate_site", "main"]
    target = PREP / "candidates_parsed.csv"
    with target.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for x in parsed:
            po, pn = x["po"], x["pn"]
            w.writerow({**x["row"], "old_ward": po.ward, "old_district": po.district, "old_province": po.province,
                        "old_house": po.house, "old_street": po.street, "new_ward": pn.ward,
                        "new_province": pn.province, "new_house": pn.house, "new_street": pn.street,
                        "gold_status": x["gold"].status, "candidate_count": x["candidates"],
                        "cluster": x["cluster"], "overlap_new": x["new_overlap"], "overlap_old": x["old_overlap"],
                        "filter_status": x["status"], "duplicate_site": x["duplicate"], "main": x in main})
    print("Building street geometry", flush=True)
    runner = S24.S95.ExternalRun.__new__(S24.S95.ExternalRun)
    runner.queries = [x["q"] for x in parsed]
    runner.step = lambda name, status, **kw: print(json.dumps({"step": name, "status": status, **kw}), flush=True)
    S24.S95.STREETS_INTERIM = STREETS.relative_to(REPO)
    geometry = runner.build_streets()
    gate = B.gate_status(len(main))
    report = {"rows": len(rows), "filter_status": dict(sorted(Counter(x["status"] for x in parsed).items())),
              "main_before_dedupe": sum(x["status"] == "MAIN" for x in parsed),
              "duplicate_main": sum(x["status"] == "MAIN" and x["duplicate"] for x in parsed),
              "main": len(main), "main_clusters": len({x["cluster"] for x in main}), "gate_30": gate,
              "overlap_all_raw": {"new": sum(x["new_overlap"] for x in parsed),
                                  "old": sum(x["old_overlap"] for x in parsed),
                                  "both": sum(x["new_overlap"] and x["old_overlap"] for x in parsed)},
              "doc_all": dict(sorted(Counter(x["row"]["source"] for x in parsed).items())),
              "doc_main": dict(sorted(Counter(x["row"]["source"] for x in main).items())),
              "old_unit_type_main": dict(Counter(unit_kind(x["po"].ward) for x in main)),
              "new_unit_type_main": dict(Counter(unit_kind(x["pn"].ward) for x in main)),
              "street_main": dict(Counter("with_street" if x["pn"].street else "without_street" for x in main)),
              "old_province_main": dict(sorted(Counter(x["po"].province for x in main).items())),
              "candidate_sha256": sha(BASE / "candidates.csv"), "used_input_sha256": hashes,
              "gazetteer_source_sha256": table.source_hashes, "parsed_sha256": sha(target), "geometry": geometry,
              "note": "Answer key built automatically from HTML; no blind check by the project owner."}
    write_json(PREP / "label_free_counts.json", report)
    files = [target, PREP / "label_free_counts.json", STREETS / "streets.csv", STREETS / "build_report.json",
             BASE / "candidates.csv", BASE / "pairs_raw.csv"]
    write_json(PREP / "sha256.json", {str(p.relative_to(REPO)): sha(p) for p in files})
    print(json.dumps({k: v for k, v in report.items() if k not in ("geometry", "used_input_sha256",
                                                                   "gazetteer_source_sha256")},
                     ensure_ascii=False, indent=2), flush=True)


def main_ids_and_texts():
    rows = read_csv_rows(PREP / "candidates_parsed.csv", ("row_id", "main", "new_text", "cluster"))
    return [r for r in rows if r["main"] == "True"], rows


def pcrf_input() -> None:
    target = BASE / "pcrf_input.jsonl"
    if target.exists():
        raise FileExistsError(target)
    main, _ = main_ids_and_texts()
    lines = [json.dumps({"key": "bidv|" + r["row_id"],
                         "text": " ".join(normalize_address_province(r["new_text"]).split())},
                        ensure_ascii=False) for r in main]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("pcrf input rows", len(lines))


def read_spans() -> dict:
    path = BASE / "pcrf_spans.jsonl"
    return {r["key"]: r for r in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip())}


def street_catalog(extra_csv: Path | None = None) -> dict:
    import shapely
    catalog = defaultdict(list)
    for p in [STREETS / "streets.csv"] + ([extra_csv] if extra_csv else []):
        for r in read_csv_rows(p, ("street_key", "wkb_hex")):
            catalog[r["street_key"]].append(shapely.from_wkb(bytes.fromhex(r["wkb_hex"])))
    return catalog


def streets_h1() -> None:
    import shapely
    from src.data import osm_boundaries as OB
    from src.evaluation import s5_cv0_gates as C0
    from src.evaluation import t2_geo_reverse as G
    gs = s3mod().S24.GS
    if (H1_STREETS / "streets.csv").exists():
        raise FileExistsError(H1_STREETS)
    spans, main, catalog = read_spans(), main_ids_and_texts()[0], street_catalog()
    wanted = set()
    for r in main:
        rec = spans.get("bidv|" + r["row_id"])
        key = C0.street_key_from_spans(rec["text"], rec["spans"]) if rec else ""
        if key and key not in catalog:
            wanted.add(key)
    pbf = REPO / gs.OSM_PBF
    streets, _, _, report = G.read_street_and_building_ways(pbf, wanted, set())
    node_ids = {int(x) for _, refs in streets.values() for x in refs}
    nodes = OB.read_nodes(pbf, node_ids)
    rows, dropped = [], 0
    for wid, (key, refs) in sorted(streets.items()):
        coords = nodes.coords(refs, "old")
        if coords is None or len(coords) < 2:
            dropped += 1
            continue
        rows.append({"way_id": wid, "street_key": key, "wkb_hex": shapely.LineString(coords).wkb_hex})
    H1_STREETS.mkdir(parents=True)
    write_csv_new(H1_STREETS / "streets.csv", rows, ["way_id", "street_key", "wkb_hex"])
    write_json(H1_STREETS / "build_report.json", {"wanted_keys": len(wanted), "street_ways": len(rows),
               "dropped_missing_node": dropped, "pbf_sha256": sha(pbf), "way_pass": report,
               "view": "last version <= 2025-06-30 cutoff"})
    print("wanted", len(wanted), "ways", len(rows))


# ------------------------------------------------------------------ 3. frozen answers (no gold)
def jround(value):
    return json.loads(json.dumps(value))


def answers() -> None:
    import pandas as pd
    S3 = s3mod()
    C1, S24 = S3.C1, S3.S24
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    s1 = importlib.import_module("scripts.120_s1_resolution_layer")
    cv0 = importlib.import_module("scripts.132_cv0_gates")
    from src.evaluation import s5_cv0_gates as C0
    from src.evaluation import s5_cv1 as V1
    from src.evaluation import t2_geo_reverse as G
    from src.evaluation.t2_lookup import street_key
    C1.require_new([ANSWERS])
    for name, digest in json.loads((PREP / "sha256.json").read_text(encoding="utf-8")).items():
        if sha(REPO / name) != digest:
            raise ValueError("prepared SHA mismatch: " + name)
    flags = pd.read_csv(PREP / "candidates_parsed.csv", usecols=["row_id", "main"], dtype=str,
                        encoding="utf-8-sig", keep_default_na=False)
    main_ids = set(flags.loc[flags["main"] == "True", "row_id"])
    if len(flags) != EXPECTED_PAIRS or flags.row_id.nunique() != EXPECTED_PAIRS or not main_ids:
        raise ValueError("prepared universe mismatch")
    spans = read_spans()
    if {"bidv|" + i for i in main_ids} - set(spans):
        raise ValueError("PhoBERT spans missing for main rows")
    frozen = json.loads(C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]
    cfg = frozen["systems"]["PRIMARY"]
    if cfg["tau"] != .15:
        raise ValueError("frozen tau mismatch")
    build = s1.load_json(s1.V7 / "build_report.json")
    s1.verify({**s1.build_inputs(build), **build["output_sha256"]})
    repro = s1.load_json(s1.RUN / "reproduction.json")
    if repro["stage"] != "MATCH_NO_GOLD" or any(v["mismatches"] for v in repro["results"].values()):
        raise ValueError("development v6 reproduction gate failed")
    original_reader, original_streets = C1.read_inference_rows, C1.C1_STREETS
    def projected(path):  # new-side text only; old text never enters inference
        return [dict(row_id=r["row_id"], new_text=normalize_address_province(r["new_text"]))
                for r in original_reader(path)]
    try:
        C1.read_inference_rows = projected
        C1.C1_STREETS = STREETS.relative_to(REPO)
        print("STAGE inference v6", flush=True)
        runner, prior, streets, _ = C1.recompute_answers(BASE, frozen)
    finally:
        C1.read_inference_rows, C1.C1_STREETS = original_reader, original_streets
    rows = []
    for i, record in enumerate(runner.tb):
        q = runner.queries[i]
        rows.append(dict(dataset="s4_bidv", row_id=record["row_id"], cluster=runner.clusters[i], code=runner.codes[i],
                         kind=q.kind, house=q.house, street=q.street, province=q.province, cands=runner.cands[i][0],
                         lookup_reason=runner.cands[i][1], scored=record["row_id"] in main_ids,
                         L=runner.poly_variants["v6"]["layers"][S24.MAIN_LEAK][i], b1=runner.b1[i],
                         head=runner.parsed_new[i].head))
    data = dict(rows=rows, lines=dict(runner.lines), buffers=tuple(S24.G.buffers()))
    coords = {r["element_id"]: (float(r["lon"]), float(r["lat"]))
              for r in S24.GS.read_rows(REPO / S24.GS.P1_INTERIM / "element_points.csv")
              if r["source"] == "snapshot" and r["lon"]}
    def points_for(names):
        pts, _ = S24.C.filter_snapshot_points(runner.ax.base.snapshot, coords, names, set(),
                                              runner.leak_texts, runner.leak_pairs)
        out = defaultdict(list)
        for point in pts:
            out[point.street].append(point)
        return out
    pipe_names = {street_key(q.street) for q in runner.queries if q.street} - {""}
    places = legacy.load(REPO / S24.PLACES_PKL)
    catalog_v6 = s1.geometry_catalog(legacy, s1.V6, runner.ax.base.table)
    geometry = s1.rebuild_geometry(legacy, data, catalog_v6, runner.ax.base.table)
    base_data = s1.rebuild_row_layers(legacy, data, geometry, points_for(pipe_names))
    base = legacy.BUILDER.resolve_dump_without_gold(base_data, cfg, places)
    base_json = [jround(legacy.A2.a4_outcome(o)) for o in base]
    diff = [rows[i]["row_id"] for i, o in enumerate(base_json)
            if o != jround(legacy.A2.a4_outcome(prior[i]["systems"]["PRIMARY"]))]
    if diff:
        raise ValueError("v6 reproduction differs from the C1 inference path: %d rows" % len(diff))
    # H1 (PhoBERT-CRF street span) and H2 (4-5 ward sets): same code path as scripts/134_cv1.py.
    catalog = street_catalog(H1_STREETS / "streets.csv")
    pick = []
    for i, row in enumerate(base_data["rows"]):
        if not row["scored"] or row["street"] or not C0.has_no_information(base_json[i]):
            continue
        rec = spans["bidv|" + row["row_id"]]
        key = C0.street_key_from_spans(rec["text"], rec["spans"])
        if key and catalog.get(key):
            if street_key(key) != key:
                raise ValueError("street key not idempotent")
            pick.append((i, key))
    sub_rows = [dict(base_data["rows"][i], street=key) for i, key in pick]
    sub = dict(base_data, rows=sub_rows, lines={**base_data["lines"], **{k: catalog[k] for _, k in pick}})
    points = points_for(pipe_names | {k for _, k in pick})
    rebuilt = s1.rebuild_row_layers(legacy, sub, base_data["geo"], points)
    h1_out = {i: jround(legacy.A2.a4_outcome(o)) for (i, _), o in
              zip(pick, legacy.BUILDER.resolve_dump_without_gold(rebuilt, cfg, places))}
    h1_rows = {i: r for (i, _), r in zip(pick, rebuilt["rows"])}
    h1_data = dict(base_data, lines=sub["lines"])
    out_rows, info = [], {"h1_attempted": len(pick), "h1_gained": 0, "h2_gained": 0}
    for i, row in enumerate(base_data["rows"]):
        if not row["scored"]:
            continue
        b = base_json[i]
        h1 = h1_out.get(i, b) if V1.informative(h1_out.get(i, b)) else b
        final, h2, k = h1, False, len(row["cands"])
        info["h1_gained"] += (not V1.informative(b)) and V1.informative(h1)
        if not V1.informative(h1) and (row["street"] or i in h1_rows):
            target, tdata = (h1_rows[i], h1_data) if i in h1_rows else (row, base_data)
            touched, indexed, missing, all_keys = cv0.evidence_for_row(target, tdata, G)
            ev = C0.evidence_set(touched, indexed, missing)
            if V1.h2_applies(ev, len(all_keys)):
                final, h2, k = V1.h2_outcome(ev), True, len(all_keys)
                info["h2_gained"] += 1
        prior_default = prior[i]["systems"]["DEFAULT-MAIN"]
        out_rows.append({"dataset": "s4_bidv", "row_id": row["row_id"], "cluster": row["cluster"], "k": k,
                         "h1_attempted": i in h1_rows, "base": b, "h1": h1, "final": final, "h2": h2,
                         "default_main": jround({x: prior_default[x] for x in
                                                 ("answered", "key", "set_keys", "set_size", "source")})})
    ANSWERS.mkdir(parents=True)
    path = ANSWERS / "answers_without_gold.json"
    write_json(path, {"stage": "S4_BIDV_ANSWERS_NO_GOLD", "system": "M2 = v6 -> H1 -> H2", "config": cfg,
                      "rows": out_rows})
    (ANSWERS / "answers_without_gold.json.sha256").write_text(sha(path) + "\n", encoding="utf-8")
    sources = {Path(m.__file__).resolve() for m in sys.modules.values()
               if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(REPO)
               and Path(m.__file__).suffix == ".py"} | {Path(__file__).resolve()}
    write_json(ANSWERS / "manifest.json", {
        "stage": "ANSWERS_FROZEN_NO_GOLD", "rows_scored": len(out_rows), "answer_sha256": sha(path),
        "counts": info, "street_log": {k: v for k, v in runner.a17_log.items() if str(k).startswith("c1_street_")},
        "v6_reproduction_differences": 0, "input_sha256": {
            str(p.relative_to(REPO)): sha(p) for p in (BASE / "pcrf_spans.jsonl", BASE / "pcrf_input.jsonl",
            H1_STREETS / "streets.csv", H1_STREETS / "build_report.json", PREP / "candidates_parsed.csv",
            PREP / "label_free_counts.json", BASE / "candidates.csv", STREETS / "streets.csv", C1.A24_MANIFEST)},
        "code_sha256": {str(p.relative_to(REPO)): sha(p) for p in sorted(sources)},
        "protocol": "M2 = PRIMARY+S1 v6 -> H1 PhoBERT-CRF (pcrf_seed42) -> H2 sets 4-5; tau 0.15; no tuning"})
    print(json.dumps({"counts": info, "rows": len(out_rows), "sha256": sha(path)}), flush=True)


# ------------------------------------------------------------------ 4. one-time scoring
def score() -> None:
    S3 = s3mod()
    C1, T2Table = S3.C1, S3.T2Table
    C1.require_new([SCORE_OUT, BASE / "scored_rows_v1.json"])
    path = ANSWERS / "answers_without_gold.json"
    manifest = json.loads((ANSWERS / "manifest.json").read_text(encoding="utf-8"))
    if sha(path) != manifest["answer_sha256"] or sha(path) != (ANSWERS / "answers_without_gold.json.sha256").read_text().strip():
        raise ValueError("answer SHA mismatch before gold")
    if not DECLARATION.is_file() or manifest["answer_sha256"] not in DECLARATION.read_text(encoding="utf-8"):
        raise ValueError("declaration 45 must exist and record the answer SHA-256 before scoring")
    for name, digest in json.loads((PREP / "sha256.json").read_text(encoding="utf-8")).items():
        if sha(REPO / name) != digest:
            raise ValueError("prepared SHA mismatch: " + name)
    answers = json.loads(path.read_text(encoding="utf-8"))["rows"]
    parsed = {r["row_id"]: r for r in read_csv_rows(PREP / "candidates_parsed.csv", ("row_id", "main", "old_text"))}
    main = {k for k, r in parsed.items() if r["main"] == "True"}
    if {a["row_id"] for a in answers} != main:
        raise ValueError("answer universe differs from main set")
    table = T2Table.load(C1.GAZETTEER)
    if table.source_hashes != json.loads((PREP / "label_free_counts.json").read_text(encoding="utf-8"))["gazetteer_source_sha256"]:
        raise ValueError("gazetteer SHA mismatch")
    rows = []
    for a in answers:
        p = parsed[a["row_id"]]
        gold, _, _ = S3.old_site(table, p["old_text"])
        if gold.status != "RESOLVED":
            raise ValueError("gold not resolved for a main row")
        rows.append(dict(row_id=a["row_id"], cluster=a["cluster"], doc=p["source"], k=a["k"], gold=list(gold.key),
                         new_unit=unit_kind(p["new_ward"]), old_unit=unit_kind(p["old_ward"]),
                         street="with_street" if p["new_street"] else "without_street",
                         outcomes={"M2": a["final"], "V6": a["base"], "DEFAULT-MAIN": a["default_main"]},
                         h1=bool(a["h1_attempted"] and not B.informative(a["base"]) and B.informative(a["h1"])),
                         h2=bool(a["h2"])))
    result = {"main": {s: B.summarize(rows, s) for s in ("M2", "V6", "DEFAULT-MAIN")},
              "main_by_doc_cluster": {s: B.summarize(rows, s, "doc") for s in ("M2",)}}
    result["criterion_M2"] = B.criterion(result["main"]["M2"])
    strata = {}
    for field in ("doc", "new_unit", "old_unit", "street"):
        for value in sorted({r[field] for r in rows}):
            sub = [r for r in rows if r[field] == value]
            strata[f"{field}:{value}"] = {s: B.summarize(sub, s, with_ci=False) for s in ("M2", "V6")}
    result["strata"] = strata
    result["added"] = {"h1_gained_rows": sum(r["h1"] for r in rows), "h2_gained_rows": sum(r["h2"] for r in rows),
                       "h1_new_single": sum(r["h1"] and B.single_key(r["outcomes"]["M2"]) is not None for r in rows),
                       "h1_new_single_correct": sum(r["h1"] and B.single_key(r["outcomes"]["M2"]) == r["gold"] for r in rows),
                       "h2_hit": sum(r["h2"] and r["gold"] in r["outcomes"]["M2"]["set_keys"] for r in rows)}
    result["reference_not_a_test"] = {
        "S3 PRIMARY-v3 (08)": {"single": 199, "correct": 173, "wrong": 26, "accuracy": 0.8693, "coverage": 0.6774, "rows": 468},
        "C1 PRIMARY (79)": {"single": 187, "correct": 170, "wrong": 17, "accuracy": 0.9091, "coverage": 0.551, "rows": 546},
        "dev five sources M2 (36)": {"accuracy": 0.914, "coverage": 0.633, "set_hit": 0.962}}
    result["answer_sha256"] = manifest["answer_sha256"]
    B_DIR = SCORE_OUT
    write_json(BASE / "scored_rows_v1.json", [{k: v for k, v in r.items()} for r in rows])
    write_json(B_DIR / "metrics.json", result)
    flat = [{"system": s, "stratum": "main", **{k: v for k, v in m.items() if not k.endswith("_ci")}}
            for s, m in result["main"].items()]
    flat += [{"system": s, "stratum": name, **{k: v for k, v in m.items() if not k.endswith("_ci")}}
             for name, d in strata.items() for s, m in d.items()]
    fields = list(dict.fromkeys(k for r in flat for k in r))
    (B_DIR / "tables").mkdir()
    write_csv_new(B_DIR / "tables" / "s4_bidv_systems.csv", flat, fields)
    write_json(B_DIR / "run_manifest.json", {
        "stage": "completed", "package": "S4-BIDV one-time external evaluation", "answer_sha256": manifest["answer_sha256"],
        "declaration_sha256": sha(DECLARATION), "scored_rows": len(rows),
        "parameters": {"cluster": "new ward code (and document as sensitivity)", "bootstrap_resamples": B.BOOTSTRAP,
                       "seed": B.SEED, "accuracy_target": B.ACCURACY_TARGET},
        "source_sha256": {"scripts/141_s4_bidv.py": sha(Path(__file__)),
                          "src/evaluation/s5_s4_bidv.py": sha(REPO / "src/evaluation/s5_s4_bidv.py"),
                          "tests/test_s5_s4_bidv.py": sha(REPO / "tests/test_s5_s4_bidv.py")},
        "output_sha256": {p.relative_to(B_DIR).as_posix(): sha(p) for p in sorted(B_DIR.rglob("*")) if p.is_file()}})
    print(json.dumps(result["main"], ensure_ascii=False, indent=1), flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    g = parser.add_mutually_exclusive_group(required=True)
    for name in ("extract", "prepare", "pcrf-input", "streets-h1", "answers", "score"):
        g.add_argument("--" + name, action="store_true")
    a = parser.parse_args()
    {"extract": extract, "prepare": prepare, "pcrf_input": pcrf_input, "streets_h1": streets_h1,
     "answers": answers, "score": score}[next(k for k, v in vars(a).items() if v)]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
