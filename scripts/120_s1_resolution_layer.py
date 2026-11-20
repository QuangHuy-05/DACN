"""S1: local resolution extraction, v7 polygons and frozen development evaluation.

Windows: python -I scripts/120_s1_resolution_layer.py --extract
WSL: python scripts/120_s1_resolution_layer.py --gate
WSL: python -B scripts/120_s1_resolution_layer.py --build-v7 / --answers / --score
No downloads or S3 access. Geometry and row-level artifacts stay in data/interim.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import random
import re
import sys
import unicodedata
from types import SimpleNamespace, MethodType

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_resolution_layer as S

BASE = REPO / "data/interim/sprint05/s1"
RAW = REPO / "data/raw/sprint05_s1_resolutions"
PRIORITY = {
    "Hải Phòng": (1232, 1250), "Đà Nẵng": (1251, 1241),
    "Bắc Ninh": (1255, 1191), "Gia Lai": (1195, 1257), "Quảng Ninh": (1199,),
    "Vĩnh Long": (1203, 1237, 1277), "Thanh Hóa": (1238,), "Nghệ An": (1243,),
    "Phú Thọ": (1282, 1287), "Cà Mau": (1252, 1254),
}
SEED = 20261120
TRACE_FIELDS = ("priority_province", "clause", "page", "page_end", "pdf_file", "pdf_sha256")
V6 = REPO / "data/interim/osm/geo_reverse_s4_v6_x6b"
V7 = BASE / "v7"
RUN = BASE / "development_v7"
DECLARATION = REPO / "docs/sprints/sprint_05/04_s1_declaration.md"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path, required) -> list[dict]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(required).issubset(reader.fieldnames or ()):
            raise ValueError("Missing columns: " + str(path))
        return list(reader)


def write_csv(path: Path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def extract():
    import fitz  # Available only in the Windows runtime; never needed by --gate.
    catalog_path = BASE / "resolution_catalog.csv"
    catalog = read_csv(catalog_path, ("province", "resolution_no", "period"))
    by_number = {int(r["resolution_no"].split("/")[0]): r for r in catalog
                 if r["period"] == "2023-2025"}
    log_path = RAW / "download_log.csv"
    log = {r["file"]: r for r in read_csv(log_path, ("file", "sha256", "url"))}
    inventory, pages_by_file = [], {}
    for filename, record in sorted(log.items()):
        path = RAW / filename
        if sha(path) != record["sha256"]:
            raise ValueError("Raw PDF hash mismatch: " + filename)
        with fitz.open(path) as pdf:
            pages = [unicodedata.normalize("NFC", page.get_text()) for page in pdf]
        # Digital signature text does not count as a readable legal text layer.
        readable = any("Điều 1" in page for page in pages)
        inventory.append(dict(file=filename, pages=len(pages), chars=sum(map(len, pages)),
                              readable=readable, sha256=record["sha256"], url=record["url"]))
        pages_by_file[filename] = pages
    all_clauses, layer, sources, reconciliations = [], [], [], []
    for priority, numbers in PRIORITY.items():
        for number in numbers:
            entry = by_number[number]
            filenames = [f"{number}-NQ-UBTVQH15_congbao.pdf", f"{number}-NQ-UBTVQH15.pdf"]
            filename = next((f for f in filenames if f in pages_by_file
                             and any("Điều 1" in p for p in pages_by_file[f])), None)
            if filename is None:
                raise ValueError("No readable priority resolution: " + str(number))
            sources.append(filename)
            clauses = S.extract_clauses(pages_by_file[filename])
            raw_count = len(re.findall("nhập toàn bộ", " ".join(" ".join(pages_by_file[filename]).split()), re.I))
            audited_count = sum(len(re.findall("nhập toàn bộ", c["text"], re.I)) for c in clauses)
            reconciliations.append(dict(resolution=entry["resolution_no"], pdf_file=filename,
                                        whole_phrases_pdf=raw_count, whole_phrases_audit=audited_count))
            if raw_count != audited_count:
                raise ValueError("Whole-phrase audit is incomplete: " + filename)
            for clause in clauses:
                common = dict(province=S.normalize_name(entry["province"]),
                              priority_province=priority, resolution=entry["resolution_no"],
                              source=log[filename]["url"], pdf_file=filename,
                              pdf_sha256=log[filename]["sha256"])
                item = dict(common, **clause)
                all_clauses.append(item)
                if clause["form"] == "WHOLE_MERGE":
                    layer.append(dict(common, district_2025=clause["district_2025"],
                                      ward_2025=clause["ward"],
                                      components="; ".join(clause["component_district"] + "|" + w
                                                            for w in clause["component_names"]),
                                      form="WHOLE_MERGE", clause=clause["clause"],
                                      page=clause["page"], page_end=clause["page_end"]))
    ledger_path = BASE / "clause_audit_v1.json"
    write_json(ledger_path, all_clauses)
    layer_path = BASE / "layer2_provinces_v1.csv"
    write_csv(layer_path, layer, (*S.LAYER_FIELDS, *TRACE_FIELDS))
    (BASE / "layer2_provinces_v1.csv.sha256").write_text(sha(layer_path) + "  " + layer_path.name + "\n", encoding="ascii")
    excluded = [r for r in all_clauses if r["form"] != "WHOLE_MERGE"]
    write_json(BASE / "excluded_clauses_v1.json", excluded)
    write_csv(BASE / "partial_adjustments_v1.csv", [dict(r, ward_2025=r["ward"],
        components="; ".join(r["component_district"] + "|" + w for w in r["component_names"]))
        for r in all_clauses if r["form"] == "PARTIAL_ADJUSTMENT"],
        (*S.LAYER_FIELDS, *TRACE_FIELDS, "text"))
    # Stable order before sampling; review statuses are filled by a separate manual pass.
    rng = random.Random(SEED)
    sample = []
    for priority in PRIORITY:
        population = sorted([r for r in all_clauses if r["priority_province"] == priority
                             and not r["form"].startswith("DISTRICT_")],
                            key=lambda r: (r["resolution"], r["clause"]))
        for row in rng.sample(population, min(3, len(population))):
            sample.append(dict(row, review_status="PENDING"))
    write_json(BASE / "manual_sample_v1.json", dict(seed=SEED, rows=sample))
    report = dict(version=S.VERSION, created_utc=datetime.now(timezone.utc).isoformat(),
                  scope="UBTVQH15 2023-2025 only; UBTVQH14 not extracted", seed=SEED,
                  layer_rows=len(layer), duplicate_keys=len(layer)-len({(r["province"], r["district_2025"], r["ward_2025"]) for r in layer}),
                  by_priority={p: dict(whole=sum(r["priority_province"] == p for r in layer),
                      forms=dict(Counter(r["form"] for r in all_clauses if r["priority_province"] == p))) for p in PRIORITY},
                  by_source_province={p: dict(Counter(r["form"] for r in all_clauses if r["province"] == p))
                                      for p in sorted({r["province"] for r in all_clauses})},
                  phrase_reconciliation=reconciliations,
                  whole_phrases_pdf=sum(r["whole_phrases_pdf"] for r in reconciliations),
                  whole_phrases_audit=sum(r["whole_phrases_audit"] for r in reconciliations),
                  inventory=inventory, selected_sources=sources,
                  output_sha256={p.name: sha(p) for p in (layer_path, ledger_path)},
                  input_sha256={"resolution_catalog.csv": sha(catalog_path), "download_log.csv": sha(log_path)})
    write_json(BASE / "extraction_v1.json", report)
    print(json.dumps({k: report[k] for k in ("layer_rows", "duplicate_keys", "by_priority")}, ensure_ascii=False))


def gate():
    # The existing dumps contain legacy scoring fields. Discard them immediately;
    # only script 119's explicit non-label projection reaches this gate.
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    from src.evaluation.t2_lookup import T2Table
    from src.data.administrative_mapping import province_key
    target = BASE / "gate_v1/gate.json"
    if target.exists():
        raise FileExistsError(target)
    legacy.existing_c1()  # Verify the receipt; never build or score a dump.
    layer_path = BASE / "layer2_provinces_v1.csv"
    receipt = (BASE / "layer2_provinces_v1.csv.sha256").read_text(encoding="ascii").split()[0]
    if sha(layer_path) != receipt:
        raise ValueError("Layer hash mismatch")
    layer = read_csv(layer_path, S.LAYER_FIELDS)
    whole = {(r["province"], r["district_2025"], r["ward_2025"]) for r in layer if r["form"] == "WHOLE_MERGE"}
    poly_path = REPO / "data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv"
    polygons = read_csv(poly_path, ("key", "status", "resolution", "basis", "cause", "wkb_hex"))
    resolved = {tuple(r["key"].split("|")) for r in polygons
                if r["resolution"] == "RESOLVED" and r["status"] == "BUILT_VALID" and r["wkb_hex"]}
    risk = {tuple(r["key"].split("|")) for r in polygons
            if r["resolution"] == "RESOLVED" and r["status"] == "BUILT_VALID"
            and r["wkb_hex"] and "AT_RISK" in r["cause"]}
    table = T2Table.load(REPO / "data/processed/gazetteer/s3_v2")
    candidates_by_code = defaultdict(set)
    province_by_code, province_names = {}, {}
    for edge in table.edges:
        candidates_by_code[edge.new_ward_code].add(edge.old_key)
        province_by_code[edge.new_ward_code] = edge.new_province
        province_names[province_key(edge.new_province)] = edge.new_province
    config = json.loads(legacy.C1.A24_MANIFEST.read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    places_path = REPO / legacy.S24.PLACES_PKL
    with places_path.open("rb") as stream:
        places = pickle.load(stream)
    hashes = {str(p.relative_to(REPO)): sha(p) for p in (layer_path, poly_path, places_path, legacy.C1.A24_MANIFEST)}
    hashes.update({str(p.relative_to(REPO)): sha(p) for p in sorted((REPO / "data/processed/gazetteer/s3_v2").glob("*.csv"))})
    details, candidate_mismatches = [], []
    for dataset in legacy.DATASETS:
        path = legacy.dump_path(dataset)
        hashes[str(path.relative_to(REPO))] = sha(path)
        with path.open("rb") as stream:
            safe = legacy.project(pickle.load(stream))
        outcomes = legacy.BUILDER.resolve_dump_without_gold(safe, config, places)
        for row, outcome in zip(safe["rows"], outcomes):
            if not row["scored"]:
                continue  # Frozen main-set eligibility mask, not an answer label.
            keys = candidates_by_code.get(row["code"], set())
            dumped = {c.key for c in row["cands"]}
            if keys != dumped:
                candidate_mismatches.append(dict(dataset=dataset, row_id=row["row_id"],
                                                 graph_candidates=len(keys), dumped_candidates=len(dumped)))
            a, b = S.gate_flags(keys, whole, resolved, risk)
            province = province_by_code.get(row["code"], province_names.get(province_key(row["province"]), row["province"]))
            details.append(dict(dataset=dataset, row_id=row["row_id"], province=province,
                                a_missing=a, b_at_risk=b,
                                primary_s1_unanswered=not bool(outcome["answered"] or outcome["set_size"])))
        print(json.dumps(dict(dataset=dataset, **S.summarize_gate([r for r in details if r["dataset"] == dataset])), ensure_ascii=False), flush=True)
    if len(details) != 2476 or len({(r["dataset"], r["row_id"]) for r in details}) != 2476:
        raise ValueError("Frozen development universe is not 2476 unique rows")
    if candidate_mismatches:
        write_json(BASE / "gate_v1/candidate_mismatches.json", candidate_mismatches)
        raise ValueError("New-code graph candidates differ from the label-free dump")
    total = S.summarize_gate(details)
    for name, digest in hashes.items():
        if sha(REPO / name) != digest:
            raise ValueError("Read-only input changed during the gate: " + name)
    write_csv(BASE / "gate_v1/rows.csv", details,
              ("dataset", "row_id", "province", "a_missing", "b_at_risk", "primary_s1_unanswered"))
    code_paths = [Path(__file__), REPO / "src/evaluation/s5_resolution_layer.py", REPO / "tests/test_s5_resolution_layer.py"]
    report = dict(version=S.VERSION, stage="GATE_NO_LABELS", created_utc=datetime.now(timezone.utc).isoformat(),
                  status="GATE_PASS" if total["affected_unique"] >= 30 else "GATE_FAIL", threshold=30,
                  gate_count=total["affected_unique"], total=total,
                  count_rule="unique rows in (a) union (b); also report a+b and overlap",
                  a_plus_b=total["a_missing"]+total["b_at_risk"],
                  by_dataset={d: S.summarize_gate([r for r in details if r["dataset"] == d]) for d in legacy.DATASETS},
                  by_province={p: S.summarize_gate([r for r in details if r["province"] == p])
                               for p in sorted({r["province"] for r in details})},
                  by_dataset_province={d: {p: S.summarize_gate([r for r in details if r["dataset"] == d and r["province"] == p])
                                           for p in sorted({r["province"] for r in details if r["dataset"] == d})}
                                       for d in legacy.DATASETS},
                  candidate_reconstruction="new-address-derived code -> all atomic old keys in official edges; exact match to projected candidates",
                  candidate_mismatches=0, whole_keys=len(whole), whole_keys_in_edges=len(whole & {e.old_key for e in table.edges}),
                  input_sha256=hashes, code_sha256={str(p.relative_to(REPO)): sha(p) for p in code_paths},
                  rows_sha256=sha(BASE / "gate_v1/rows.csv"),
                  labels_used=False, polygons_built=False, scoring_run=False)
    write_json(target, report)
    print(json.dumps(dict(status=report["status"], **total), ensure_ascii=False))


def verify(hashes):
    for name, digest in hashes.items():
        if sha(REPO / name) != digest:
            raise ValueError("SHA-256 mismatch: " + name)


def build_inputs(build):
    """Build inputs minus the declaration: 04 gained its section 5 amendment after the build.

    The amended declaration SHA is recorded separately in development_inputs.
    """
    rel = DECLARATION.relative_to(REPO).as_posix()
    return {k: v for k, v in build["input_sha256"].items() if k != rel}


def hash_paths(paths):
    return {p.relative_to(REPO).as_posix(): sha(p) for p in paths}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def resolved_rows(rows):
    return {tuple(r["key"].split("|")): r for r in rows if r["resolution"] == "RESOLVED"
            and r["status"] == "BUILT_VALID" and r["wkb_hex"]}


def build_v7():
    """Extend v6 only by complete, unique GADM component unions, as X6b."""
    import shapely
    from src.data import osm_boundaries as B
    from src.evaluation import t2_geo_reverse as G, t2_x6_polygons as X
    from src.evaluation.t2_lookup import T2Table
    old = importlib.import_module("scripts.109_run_t2_x6_old_polygons")
    s102 = importlib.import_module("scripts.102_run_t2_a17_pipeline_fixes")
    if V7.exists():
        raise FileExistsError(V7)
    layer_path = BASE / "layer2_provinces_v1.csv"
    if sha(layer_path) != (BASE / "layer2_provinces_v1.csv.sha256").read_text(encoding="ascii").split()[0]:
        raise ValueError("Layer table SHA mismatch")
    if load_json(BASE / "gate_v1/gate.json")["status"] != "GATE_PASS":
        raise ValueError("Extraction gate did not pass")
    layer = read_csv(layer_path, S.LAYER_FIELDS)
    if len(layer) != 187 or any(r["form"] != "WHOLE_MERGE" for r in layer):
        raise ValueError("Unexpected declared whole-merge table")
    partial_path = BASE / "partial_adjustments_v1.csv"
    partial = {(r["province"], r["district_2025"], r["ward_2025"])
               for r in read_csv(partial_path, S.LAYER_FIELDS)}
    target_keys = {(r["province"], r["district_2025"], r["ward_2025"]) for r in layer}
    if len(target_keys) != len(layer):
        raise ValueError("Duplicate layer target")
    gadm_path = REPO / s102.GS.GADM_GPKG
    gaz = REPO / old.GAZETTEER
    inputs = hash_paths([layer_path, partial_path, V6 / "old_wards.csv", gadm_path,
                         BASE / "gate_v1/gate.json", DECLARATION] + sorted(gaz.glob("*.csv")))
    rows = read_csv(V6 / "old_wards.csv", ("key", "status", "resolution", "basis", "cause", "wkb_hex"))
    current = resolved_rows(rows)
    edge_keys = {e.old_key for e in T2Table.load(gaz).edges}
    gadm = G.read_gadm_adm3(gadm_path)
    index = X.GadmIndex([G.gadm_key(r) for r in gadm])
    gid_index = {r["GID_3"]: i for i, r in enumerate(gadm)}
    # As layer 1, a GADM row assigned to another retained unit is unavailable.
    claimed = {gid_index[r["relation_id"]] for key, r in current.items()
               if key not in target_keys and r["relation_id"] in gid_index}
    used, changes, audit, counts = set(), {}, [], Counter()
    def valid(g):
        return g is not None and not g.is_empty and g.is_valid and g.geom_type in ("Polygon", "MultiPolygon")
    for item in layer:
        key = (item["province"], item["district_2025"], item["ward_2025"])
        previous = current.get(key)
        components = X.parse_components(item["components"])
        status, indices = X.merge_union(item["province"], components, index, claimed)
        if key in partial:
            status = "PARTIAL_KEEP_V6"
        elif key not in edge_keys:
            status = "KEY_NOT_IN_EDGES"
        elif previous and "MERGE" in previous["basis"]:
            status = "LAYER2_KEEP_V6"
        elif status == "OK" and used & set(indices):
            status = "COMPONENT_USED_TWICE"
        if status == "OK" and not all(valid(gadm[i]["geometry"]) for i in indices):
            status = "INVALID_COMPONENT"
        geom = shapely.union_all([gadm[i]["geometry"] for i in indices]) if status == "OK" else None
        if status == "OK" and not valid(geom):
            geom = geom.buffer(0)
            if not valid(geom):
                status = "INVALID_UNION"
        branch = "b_replaced_name" if previous else "a_missing"
        audit.append(dict(key="|".join(key), status=status, branch=branch,
            resolution=item["resolution"], clause=item["clause"], requested_components=len(components),
            matched_components=len(indices), gadm_ids=";".join(gadm[i]["GID_3"] for i in indices),
            previous_basis=previous["basis"] if previous else "", previous_cause=previous["cause"] if previous else ""))
        counts[status.split(":")[0]] += 1
        if status != "OK":
            continue
        used.update(indices)
        changes[key] = dict(relation_id=f"S5S1:{len(changes)}", name=key[2],
            timestamp="GADM 4.1 + S5 S1 whole resolution", status="BUILT_VALID", detail=item["clause"],
            resolution="RESOLVED", basis="S5_S1_MERGE:"+item["resolution"], cause="",
            key="|".join(key), area_km2=B.area_km2(geom), wkb_hex=geom.wkb_hex)
    out = []
    for row in rows:
        record = dict(row)
        if tuple(row["key"].split("|")) in changes and row["resolution"] == "RESOLVED":
            record["resolution"] = "SUPERSEDED_S5_S1"
        out.append(record)
    out.extend(changes.values())
    updated = resolved_rows(out)
    if len(updated) != sum(r["resolution"] == "RESOLVED" and r["status"] == "BUILT_VALID" and bool(r["wkb_hex"]) for r in out):
        raise ValueError("Duplicate resolved polygon key")
    if any(updated.get(k) != current.get(k) for k in partial):
        raise ValueError("Partial adjustment was changed")
    verify(inputs)
    write_csv(V7 / "old_wards.csv", out, list(rows[0]))
    write_csv(V7 / "build_audit.csv", audit, list(audit[0]))
    report = dict(stage="V7_BUILT_NO_LABELS", created_utc=datetime.now(timezone.utc).isoformat(),
        requested=len(layer), built=len(changes), added_missing=sum(k not in current for k in changes),
        replaced_name=sum(k in current for k in changes), replaced_at_risk=sum(k in current and "AT_RISK" in current[k]["cause"] for k in changes),
        not_built=len(layer)-len(changes), counts=dict(counts), resolved_v6=len(current), resolved_v7=len(updated),
        partial_unchanged=True, input_sha256=inputs,
        output_sha256=hash_paths([V7 / "old_wards.csv", V7 / "build_audit.csv"]),
        rule="X6b merge_union: canonical same-district unique components; every geometry valid; no component reused",
        note="Derived GADM unions; not observed boundaries. Internal only, no redistribution.")
    write_json(V7 / "build_report.json", report)
    print(json.dumps(report, ensure_ascii=False), flush=True)


def development_inputs(legacy):
    s24 = legacy.S24
    return hash_paths([legacy.dump_path(ds) for ds in legacy.DATASETS] + [REPO / s24.PLACES_PKL,
        legacy.C1.A24_MANIFEST, legacy.dump_path("c1").parent / "reproduction.json",
        V6 / "old_wards.csv", V7 / "old_wards.csv", V7 / "build_report.json",
        BASE / "gate_v1/gate.json", BASE / "gate_v1/rows.csv", DECLARATION,
        REPO / s24.GS.P1_INTERIM / "ward_relations.csv",
        REPO / s24.GS.P1_RUN / "tables/polygon_quality_units.csv",
        REPO / s24.GS.P1_INTERIM / "element_points.csv", REPO / s24.RR.OSM_OLD_SNAPSHOT]
        + [REPO / p for p in legacy.LEAK_SOURCES.values()]
        + sorted((REPO / "data/processed/gazetteer/s3_v2").glob("*.csv")))


def geometry_catalog(legacy, folder, table):
    # Call the owning loader so profile, overlap groups and P1 quality are identical.
    runner = SimpleNamespace(ax=SimpleNamespace(geo=SimpleNamespace(), base=SimpleNamespace(table=table)))
    legacy.S24.Bank3RunA24.load_old_polygons(runner, folder.relative_to(REPO))
    return runner.ax.geo


def rebuild_geometry(legacy, data, catalog, table):
    s24 = legacy.S24
    runner = SimpleNamespace(ax=SimpleNamespace(geo=catalog, base=SimpleNamespace(table=table)),
        codes=[r["code"] for r in data["rows"]], cands=[(r["cands"], r["lookup_reason"]) for r in data["rows"]])
    runner.ward_geometry = MethodType(s24.S95.ExternalRun.ward_geometry, runner)
    runner.cand_polys = MethodType(s24.S95.ExternalRun.cand_polys, runner)
    s24.S103.install_h2(runner, Counter())
    runner.ward_geometry()
    geo = {code: dict(new=runner.new_poly.get(code), cands=runner.cand_polys(code),
        status=runner.wq[code].status, comp_key=runner.comp[code][0] if code in runner.comp else None)
        for code in runner.cmap}
    return geo


def rebuild_row_layers(legacy, data, geometry, points):
    """Mirror ExternalRun.build_layers, retaining frozen non-geometric lookup evidence."""
    s24 = legacy.S24
    C, G, H = s24.C, s24.G, s24.H
    geo_cache, contexts, line_cache, located_cache = {}, {}, {}, {}
    rows = []
    from src.evaluation.t2_lookup import street_key
    for row in data["rows"]:
        ev, code = row["L"].ev, row["code"]
        street = street_key(row["street"]) if row["street"] else ""
        g = geometry.get(code, {})
        d = ev.decision
        if d.reason or len(d.candidates) < 2:
            ge = G.GeoEvidence(False, "NOT_NEEDED")
        elif g.get("status") not in s24.GS.USABLE_STATUSES:
            ge = G.GeoEvidence(False, "WARD_"+g.get("status", "NO_CODE"))
        else:
            if (code, street) not in geo_cache:
                lines = data["lines"].get(street, []) if street else []
                lengths, totals, near = G.street_lengths(lines, g["new"], g["cands"], data["buffers"])
                geo_cache[code, street] = G.GeoEvidence(True, "", len(lines), near, lengths, totals, {}, 0, g["comp_key"])
            ge = geo_cache[code, street]
        if C.is_terminal(ev):
            pe, he = C.PointEvidence("NOT_NEEDED"), C.HNEvidence("NOT_NEEDED")
        elif not ge.usable:
            pe, he = C.PointEvidence("GEOMETRY_UNUSABLE"), C.HNEvidence("GEOMETRY_UNUSABLE")
        else:
            if code not in contexts:
                contexts[code] = C.WardContext.build(g["new"], g["cands"])
            ctx = contexts[code]
            if (code, street) not in located_cache:
                located_cache[code, street] = C.locate_points(points.get(street, []), ctx)
                line_cache[code, street] = H.merge_street_line_axis(data["lines"].get(street, []) if street else [], ctx)
            located = located_cache[code, street]
            status, line = line_cache[code, street]
            pe, he = C.point_evidence(located, ev.query), C.hn_evidence(ctx, status, line, located, ev.query)
        rows.append(dict(row, L=C.RowLayers(ev, ge, pe, he, None)))
    return dict(data, rows=rows, geo=geometry)


def answers():
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    from src.evaluation.t2_lookup import T2Table, street_key
    if RUN.exists():
        raise FileExistsError(RUN)
    legacy.existing_c1()
    build = load_json(V7 / "build_report.json")
    verify({**build_inputs(build), **build["output_sha256"]})
    before = development_inputs(legacy)
    before.update(build["output_sha256"])
    config = load_json(legacy.C1.A24_MANIFEST)["dev_frozen"]["systems"]["PRIMARY"]
    if config["tau"] != .15:
        raise ValueError("Frozen PRIMARY tau is not 0.15")
    table = T2Table.load(REPO / "data/processed/gazetteer/s3_v2")
    places = legacy.load(REPO / legacy.S24.PLACES_PKL)
    catalogs = {name: geometry_catalog(legacy, folder, table) for name, folder in (("v6", V6), ("v7", V7))}
    gate_rows = {(r["dataset"], r["row_id"]): r for r in read_csv(BASE / "gate_v1/rows.csv", ("dataset", "row_id", "a_missing", "b_at_risk"))}
    audit = read_csv(V7 / "build_audit.csv", ("key", "status", "branch"))
    added = {tuple(r["key"].split("|")) for r in audit if r["status"] == "OK" and r["branch"] == "a_missing"}
    replaced = {tuple(r["key"].split("|")) for r in audit if r["status"] == "OK" and r["branch"] == "b_replaced_name"}
    results, repro = [], {}
    for ds in legacy.DATASETS:
        data = legacy.project(legacy.load(legacy.dump_path(ds)))
        original = legacy.BUILDER.resolve_dump_without_gold(data, config, places)
        names = {street_key(r["street"]) for r in data["rows"] if r["street"]} - {""}
        _, _, points = legacy.inference_context(ds, data, [], names)
        outcomes, geometries = {}, {}
        for version in ("v6", "v7"):
            geometries[version] = rebuild_geometry(legacy, data, catalogs[version], table)
            rebuilt = rebuild_row_layers(legacy, data, geometries[version], points)
            outcomes[version] = legacy.BUILDER.resolve_dump_without_gold(rebuilt, config, places)
        bad = [r["row_id"] for r, a, b in zip(data["rows"], original, outcomes["v6"])
               if legacy.A2.a4_outcome(a) != legacy.A2.a4_outcome(b)]
        repro[ds] = dict(rows=len(data["rows"]), main_rows=sum(r["scored"] for r in data["rows"]),
                        mismatches=len(bad), mismatch_row_ids=bad)
        print(json.dumps(dict(stage="REPRODUCTION_NO_GOLD", dataset=ds, **repro[ds])), flush=True)
        if bad:
            write_json(BASE / "reproduction_failure_v7.json", repro)
            raise ValueError("v6 reproduction differs; no answers frozen: " + ds)
        for i, row in enumerate(data["rows"]):
            if not row["scored"]:
                continue
            flags = gate_rows[ds, row["row_id"]]
            keys = {c.key for c in row["cands"]}
            results.append(dict(dataset=ds, row_id=row["row_id"], cluster=row["code"],
                v6=legacy.A2.a4_outcome(outcomes["v6"][i]), v7=legacy.A2.a4_outcome(outcomes["v7"][i]),
                a_missing=flags["a_missing"] == "True", b_at_risk=flags["b_at_risk"] == "True",
                actual_a=bool(keys & added), actual_b=bool(keys & replaced),
                v6_quality=geometries["v6"].get(row["code"], {}).get("status"),
                v7_quality=geometries["v7"].get(row["code"], {}).get("status")))
    if len(results) != 2476 or len({(r["dataset"], r["row_id"]) for r in results}) != 2476:
        raise ValueError("Development universe changed")
    verify(before)
    write_json(RUN / "reproduction.json", dict(stage="MATCH_NO_GOLD", results=repro))
    path = RUN / "answers_without_gold.json"
    write_json(path, dict(stage="ANSWERS_FROZEN_NO_GOLD", config=config, rows=results))
    code = legacy.code_hashes()
    code.update(hash_paths([REPO / "scripts/120_s1_resolution_layer.py", REPO / "src/evaluation/s5_resolution_layer.py",
                           REPO / "tests/test_s5_resolution_layer.py", REPO / "tests/test_data_pipeline.py"]))
    manifest = dict(stage="ANSWERS_FROZEN_NO_GOLD", created_utc=datetime.now(timezone.utc).isoformat(),
        rows=len(results), answer_sha256=sha(path), reproduction_sha256=sha(RUN / "reproduction.json"),
        input_sha256=before, code_sha256=code, build_input_sha256=build_inputs(build),
        protocol="Fixed A24 PRIMARY+S1, v7 replaces v6; new-address features only; leakage exclusions unchanged; no tuning")
    write_json(RUN / "answers_manifest.json", manifest)
    print(json.dumps(dict(stage=manifest["stage"], rows=len(results), answer_sha256=manifest["answer_sha256"])), flush=True)


def score():
    if (RUN / "metrics.json").exists() or (RUN / "scored_rows.json").exists():
        raise FileExistsError("Development score already exists")
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    manifest = load_json(RUN / "answers_manifest.json")
    verify({**manifest["input_sha256"], **manifest["code_sha256"], **manifest["build_input_sha256"]})
    path = RUN / "answers_without_gold.json"
    if manifest["stage"] != "ANSWERS_FROZEN_NO_GOLD" or sha(path) != manifest["answer_sha256"] or sha(RUN / "reproduction.json") != manifest["reproduction_sha256"]:
        raise ValueError("Frozen answers/reproduction SHA mismatch before gold")
    frozen = load_json(path)["rows"]
    # First gold projection, only after every input/code/answer digest was verified.
    labels = {(ds, r["row_id"]): json.loads(json.dumps(r["gold"])) for ds in legacy.DATASETS
              for r in legacy.load(legacy.dump_path(ds))["rows"] if r["scored"]}
    if len(frozen) != len(labels) or {(r["dataset"], r["row_id"]) for r in frozen} != set(labels):
        raise ValueError("Frozen answer/gold universes differ")
    rows = [dict(r, gold=labels[r["dataset"], r["row_id"]]) for r in frozen]
    results = {}
    for ds in (*legacy.DATASETS, "pooled"):
        selected = [r for r in rows if ds == "pooled" or r["dataset"] == ds]
        result = S.development_summary(selected)
        result["by_branch"] = {branch: S.development_summary([r for r in selected if r[branch]])
                               for branch in ("a_missing", "b_at_risk", "actual_a", "actual_b")}
        result["by_branch"]["both_gate"] = S.development_summary([r for r in selected if r["a_missing"] and r["b_at_risk"]])
        results[ds] = result
        print(json.dumps(dict(stage="SCORED", dataset=ds, criteria=result["criteria"], conclusion=result["conclusion"])), flush=True)
    write_json(RUN / "scored_rows.json", rows)
    report = dict(stage="SCORED", created_utc=datetime.now(timezone.utc).isoformat(), results=results,
        conclusion=results["pooled"]["conclusion"], answer_sha256=manifest["answer_sha256"],
        answers_manifest_sha256=sha(RUN / "answers_manifest.json"), scored_rows_sha256=sha(RUN / "scored_rows.json"),
        ci=dict(resamples=10000, seed=20261014, cluster="new ward code shared across datasets"),
        interpretation="Reused development data only; not external validation")
    write_json(RUN / "metrics.json", report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--extract", action="store_true")
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--build-v7", action="store_true")
    mode.add_argument("--answers", action="store_true")
    mode.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.extract:
        extract()
    elif args.gate:
        gate()
    elif args.build_v7:
        build_v7()
    elif args.answers:
        answers()
    else:
        score()


if __name__ == "__main__":
    main()
