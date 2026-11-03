"""P1: ward polygons from the OSM full-history file, polygon quality gate, then spatial T2 (old -> new) on Data 07.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.88_run_t2_spatial --out-dir data/processed/evaluation/sprint04/t2_spatial_20261102_v1

Neither the output directory nor (without ``--reuse-interim``) the interim directory may exist.  The systems,
buffers, quality thresholds and the unit-matching rule are written to ``run_manifest.json`` before any
polygon is built or scored.  No network access.  The ORACLE systems use OSM coordinates, which a text-only
system does not have; they are a feasibility measurement, not a deployable system.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import resource
import sys
import time

REPO = Path(__file__).resolve().parents[1]
GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
DATA07 = Path("data/processed/benchmark/07_bidirectional_pairs_verified.csv")
REFERENCE = Path("data/reference/administrative_units/vietnam-sap-nhap-phuong-xa.csv")
OSM_PBF = Path("data/raw/osm/vietnam-internal.osh.pbf")
OSM_OLD_SNAPSHOT = Path("data/interim/osm/osm_old_snapshot_full.csv")
BASELINE_RUN = Path("data/processed/evaluation/sprint04/t2_baseline_20261014_v1")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_spatial_20261102_v3")
DEFAULT_INTERIM = Path("data/interim/osm/boundaries_s4_v3")
SCRIPT_VERSION = "88_run_t2_spatial v3"
VERSION_REASON = (
    "v1 -> v2: only the OLD-polygon feasibility rule changed (v1 required the last version <= cutoff to be "
    "administrative: 147 relations, no Doi Can/Kim Ma, because OSM re-tagged them boundary=historic before the "
    "cutoff). v2 -> v3: reporting only; the province-polygon gap was misleading (the OSM polygon of several merged "
    "provinces is far larger than the reference extent), so province_gaps.csv adds ward-union holes and "
    "polygon/reference ratios. Polygons, systems, buffers, thresholds and every scoring table are byte-identical "
    "across v1, v2, v3 (checked) and each version was re-run from scratch")
MAIN_LEVEL = "N2"
CI_SEED = 20261014
OLD_NAME_PREFIXES = ("Phường ", "Xã ", "Thị trấn ")
KEY_UNITS = ("Phường Đội Cấn", "Phường Kim Mã")  # old Hanoi wards named in the P1 brief (Data 07 is public)
PARTIAL_FORM = "Tách — một phần"
MAIN_SYSTEMS_BASES = ("ANY", "CAND")

DATA07_COLUMNS = ("ID_Node", "DiaChi_Cu", "DiaChi_Moi", "LoaiAnhXa", "QuanHe", "HinhThucSapNhap",
                  "MaPhuongXaMoi", "Nguon")
SNAPSHOT_COLUMNS = ("OSM_Type", "OSM_ID", "PhuongXa", "QuanHuyen", "TinhThanh", "HinhHoc")

SOURCE_FILES = (
    "src/data/osm_boundaries.py", "src/evaluation/t2_spatial.py", "scripts/88_run_t2_spatial.py",
    "src/evaluation/t2_lookup.py", "src/evaluation/t2_scorer.py", "src/evaluation/stats.py",
)

# Facts measured on 02/11/2026 and 14/10/2026 (reports 09, 17m); a mismatch stops the run before anything is written.
EXPECTED = {
    "data07_rows": 600,
    "data07_codes": 23,
    "data07_forms": {"Hợp nhất toàn bộ": 244, "Tách — nhập chủ yếu": 335, "Tách — một phần": 21},
    "data07_partial_codes": ["00004"],
    "reference_units": 3321,
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _fmt(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, float):
        return f"{value:.6f}"
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({c: _fmt(row.get(c)) for c in columns})
    return len(rows)


def dump_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n",
                    encoding="utf-8", newline="\n")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def rss_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024  # Linux: KiB


def read_rows(path: Path) -> list[dict]:
    csv.field_size_limit(sys.maxsize)  # polygon WKB hex fields are far above the 128 KiB default
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class SpatialRun:
    def __init__(self, args: argparse.Namespace) -> None:
        sys.path.insert(0, str(REPO))
        from src.data import osm_boundaries
        from src.evaluation import t2_lookup, t2_scorer, t2_spatial

        self.B, self.L, self.S, self.P = osm_boundaries, t2_lookup, t2_scorer, t2_spatial
        self.args = args
        self.out = args.out_dir if args.out_dir.is_absolute() else REPO / args.out_dir
        self.interim = args.interim_dir if args.interim_dir.is_absolute() else REPO / args.interim_dir
        self.t0 = time.time()
        self.steps: dict[str, dict] = {}

    # -- step bookkeeping ------------------------------------------------------------------

    def step(self, name: str, status: str, **info) -> None:
        self.steps[name] = {"status": status, "elapsed_s": round(time.time() - self.t0, 1),
                            "max_rss_gb": round(rss_gb(), 2), **info}
        print(f"[{name}] {status} t={self.steps[name]['elapsed_s']}s rss={self.steps[name]['max_rss_gb']}GB", flush=True)
        if rss_gb() > 8 or time.time() - self.t0 > 90 * 60:
            raise RuntimeError(f"run limit exceeded at step {name}: rss={rss_gb():.1f}GB, "
                               f"elapsed={(time.time() - self.t0) / 60:.0f} min")

    # -- inputs ----------------------------------------------------------------------------

    def load_inputs(self) -> None:
        L, S = self.L, self.S
        self.table = L.T2Table.load(REPO / GAZETTEER_DIR)
        self.rows07 = L.read_csv_rows(REPO / DATA07, DATA07_COLUMNS)
        self.units = self.B.load_reference_units(REPO / REFERENCE)
        self.old07 = [S.split_address(r["DiaChi_Cu"], "old") for r in self.rows07]
        self.fields_old = [S.lookup_fields(p) for p in self.old07]
        self.gold07 = [S.build_pair_gold(self.table, r) for r in self.rows07]
        self.snapshot = L.read_csv_rows(REPO / OSM_OLD_SNAPSHOT, SNAPSHOT_COLUMNS)
        if not (REPO / OSM_PBF).exists():
            raise FileNotFoundError(REPO / OSM_PBF)
        # code -> new-side Candidate (one entity per code; checked)
        by_code: dict[str, list] = defaultdict(list)
        for cand in L.group_candidates(self.table.edges, "new"):
            by_code[cand.code].append(cand)
        self.cand_by_code = {}
        for code, cands in by_code.items():
            if len({c.cid for c in cands}) != 1:
                raise ValueError(f"several new entities share code {code}")
            self.cand_by_code[code] = cands[0]

    def preflight(self) -> dict:
        obs = {
            "data07_rows": len(self.rows07),
            "data07_codes": len({r["MaPhuongXaMoi"] for r in self.rows07}),
            "data07_forms": dict(Counter(r["HinhThucSapNhap"] for r in self.rows07)),
            "data07_partial_codes": sorted({r["MaPhuongXaMoi"] for r in self.rows07 if r["HinhThucSapNhap"] == PARTIAL_FORM}),
            "reference_units": len(self.units),
        }
        checks = {k: {"expected": v, "observed": obs[k], "ok": obs[k] == v} for k, v in EXPECTED.items()}
        ids = [r["ID_Node"] for r in self.rows07]
        checks["data07_unique_ids"] = {"expected": True, "observed": len(set(ids)) == len(ids),
                                       "ok": len(set(ids)) == len(ids)}
        return checks

    # -- declared manifest -----------------------------------------------------------------

    def write_declared_manifest(self, preflight: dict) -> dict:
        P, L = self.P, self.L
        stat = (REPO / OSM_PBF).stat()
        inputs = {str(p): sha256_file(REPO / p) for p in (DATA07, REFERENCE, OSM_OLD_SNAPSHOT, OSM_PBF)}
        inputs.update({f"{GAZETTEER_DIR}/{n}": h for n, h in self.table.source_hashes.items()})
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING",
            "script_version": SCRIPT_VERSION,
            "version_reason": VERSION_REASON,
            "rule_versions": {"t2_spatial": P.RULE_VERSION, "t2_lookup": L.RULE_VERSION},
            "created_at": now_iso(),
            "python": platform.python_version(),
            "label": "ORACLE: systems use OSM coordinates of the element (not text-only); feasibility measurement only",
            "seeds": {"bootstrap_seed": CI_SEED, "bootstrap_resamples": self.args.resamples,
                      "sampling": "none (full Data 07, 600 rows)"},
            "systems": {
                P.SYSTEM_ANY: "ward polygon (any resolved unit) containing the element point; no polygon, several "
                              "polygons (overlap) or an unresolved polygon -> abstain",
                P.SYSTEM_CAND: "as ANY but the unit must belong to the targets of the old key in edges.csv "
                               "(old_to_new_candidates at N2 from the old address text); outside -> abstain",
                "buffers_m": {"main": P.BUFFER_MAIN_M, "sensitivity": list(P.BUFFER_SENSITIVITY_M),
                              "rule": "abstain when the distance from the point to the boundary of the containing "
                                      "polygon is < buffer; main systems are ANY, CAND (buffer 0) and ANY-B10, CAND-B10"},
                "baseline_pair": "T2-LOOKUP-DEFAULT-MAIN old -> new, same 600 rows, N2",
            },
            "polygon_building": {
                "history_views": "cur = last version in the file; old = last version with timestamp <= 2025-06-30T23:59:59Z "
                                 "(osm_extractor.CUTOFF_TIME); a deleted last version means absent",
                "ward_relations": "boundary=administrative, admin_level=6, name exactly equal (NFC) to a reference new-ward name",
                "province_relations": "boundary=administrative, admin_level=4, name equal to a reference new-province name",
                "assembly": "linemerge of outer ways into rings; every ring must close; every ring must be a valid "
                            "polygon; holes from inner rings; any failure is a status, make_valid is diagnostic only",
                "unit_matching": "name exact incl. unit type; a name occurring once in the reference identifies the unit; a "
                                 "name occurring in several provinces needs a province from the parent province relation "
                                 "(subarea membership) or the province polygon containing the ward representative point; "
                                 "parent and polygon disagreeing, province lacking the name, or two relations for one unit "
                                 "-> UNRESOLVED; no fuzzy match; no alias",
                "element_point": "node: its location; way: representative_point of the closed ring else line midpoint; "
                                 "all in the old view",
            },
            "quality_thresholds_declared": {
                "area": f"relative error vs reference 'Diện tích mới (km²)' (equal-area projection); pass <= {P.AREA_ERR_PASS}, "
                        f"warn <= {P.AREA_ERR_WARN}",
                "overlap": f"overlap area with other resolved polygons / own area <= {P.OVERLAP_RATIO_PASS}",
                "qualified": "valid polygon AND area error <= 0.10 AND overlap ratio <= 0.05",
                "neighbours": f"resolved polygons within {P.NEIGHBOUR_BUFFER_M} m",
                "row_tiers": "GOLD_QUALIFIED = the gold ward is qualified; LOCAL_QUALIFIED = gold ward and all its "
                             "neighbours qualified; thresholds are not changed after seeing results",
            },
            "pbf": {"path": str(OSM_PBF), "size_bytes": stat.st_size, "mtime": datetime.fromtimestamp(
                stat.st_mtime, timezone.utc).isoformat(), "sha256_in_input_sha256": True},
            "preflight_checks": preflight,
            "input_sha256": inputs,
            "source_sha256": {p: sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    # -- build (reads the history file) -------------------------------------------------------

    def build(self) -> None:
        B = self.B
        pbf = REPO / OSM_PBF
        ward_names = {u["name"] for u in self.units.values()}
        province_names = {u["province"] for u in self.units.values()}
        cur_wards, cur_prov, old_wards, rel_stats = B.read_relations(pbf, ward_names, province_names, OLD_NAME_PREFIXES)
        strict_ids = set(rel_stats.pop("old_strict_ids"))
        self.step("build_relations", "DONE", wards=len(cur_wards), provinces=len(cur_prov),
                  old_wards=len(old_wards), **rel_stats)

        element_ids = [r["ID_Node"] for r in self.rows07]
        snap = [f"{r['OSM_Type'].strip()}:{r['OSM_ID'].strip()}" for r in self.snapshot
                if r["OSM_Type"].strip() in ("node", "way")]
        elements = list(dict.fromkeys(element_ids + snap))
        way_ids = {int(e.split(":")[1]) for e in elements if e.startswith("way:")}
        for rec in list(cur_wards.values()) + list(cur_prov.values()) + list(old_wards.values()):
            way_ids.update(ref for t, ref, role in rec.members if t == "w")
        ways = B.read_ways(pbf, way_ids)
        self.step("build_ways", "DONE", ways_wanted=len(way_ids))

        node_ids = {int(e.split(":")[1]) for e in elements if e.startswith("node:")}
        for wv in ways.values():
            for arr in (wv.cur, wv.old):
                if arr is not None:
                    node_ids.update(int(x) for x in arr)
        nodes = B.read_nodes(pbf, node_ids)
        self.step("build_nodes", "DONE", nodes_wanted=len(node_ids))

        self.interim.mkdir(parents=True, exist_ok=self.args.reuse_interim)
        # provinces first (cross-check and gap analysis), then wards
        prov_rows, prov_geom, parent = [], {}, {}
        for rid, rec in sorted(cur_prov.items()):
            asm = B.build_relation_polygon(rec.members, ways, nodes, "cur")
            prov_rows.append({"relation_id": rid, "name": rec.name, "timestamp": rec.timestamp, "status": asm.status,
                              "detail": asm.detail, "recoverable_by_make_valid": asm.recoverable_by_make_valid,
                              "wkb_hex": asm.geometry.wkb_hex if asm.geometry is not None else ""})
            if asm.geometry is not None:
                prov_geom[rec.name] = asm.geometry
            for t, ref, role in rec.members:
                if t == "r":
                    parent.setdefault(ref, set()).add(rec.name)
        ward_geom, ward_asm = {}, {}
        for rid, rec in sorted(cur_wards.items()):
            asm = B.build_relation_polygon(rec.members, ways, nodes, "cur")
            ward_asm[rid] = asm
            if asm.geometry is not None:
                ward_geom[rid] = asm.geometry
        parent_province = {rid: next(iter(p)) for rid, p in parent.items() if rid in cur_wards and len(p) == 1}
        from shapely.strtree import STRtree
        pnames = list(prov_geom)
        ptree = STRtree([prov_geom[n] for n in pnames])
        province_by_point = {}
        for rid, geom in ward_geom.items():
            pt = geom.representative_point()
            hit = [pnames[int(i)] for i in ptree.query(pt, predicate="intersects")]
            if len(hit) == 1:
                province_by_point[rid] = hit[0]
        wards_info = {rid: {"name": rec.name} for rid, rec in cur_wards.items()}
        resolution = B.resolve_ward_units(wards_info, self.units, parent_province, province_by_point)
        ward_rows = []
        for rid, rec in sorted(cur_wards.items()):
            asm, res = ward_asm[rid], resolution[rid]
            ward_rows.append({
                "relation_id": rid, "timestamp": rec.timestamp, "status": asm.status, "detail": asm.detail,
                "recoverable_by_make_valid": asm.recoverable_by_make_valid, "resolution": res.status,
                "resolution_cause": res.cause, "code": res.code, "province": res.province,
                "parent_province": parent_province.get(rid, ""), "polygon_province": province_by_point.get(rid, ""),
                "name": rec.name, "wkb_hex": asm.geometry.wkb_hex if asm.geometry is not None else ""})
        # old wards: build only to report feasibility; keep summary rows
        old_rows = []
        for rid, rec in sorted(old_wards.items()):
            asm = B.build_relation_polygon(rec.members, ways, nodes, "old")
            row = {"relation_id": rid, "name": rec.name, "version_timestamp": rec.timestamp, "status": asm.status,
                   "detail": asm.detail, "recoverable_by_make_valid": asm.recoverable_by_make_valid,
                   "strict_at_cutoff": rid in strict_ids}
            if asm.geometry is not None:
                p = asm.geometry.representative_point()
                row.update({"lon": p.x, "lat": p.y, "area_km2": B.area_km2(asm.geometry),
                            "wkb_hex": asm.geometry.wkb_hex if rec.name in KEY_UNITS else ""})
            old_rows.append(row)
        pts = []
        sources = {e: "data07" for e in element_ids}
        for e in elements:
            lon, lat, reason = B.element_point(e, ways, nodes, "old")
            pts.append({"element_id": e, "source": sources.get(e, "snapshot"), "lon": lon, "lat": lat, "reason": reason})
        cols_geom = ["relation_id", "name", "timestamp", "status", "detail", "recoverable_by_make_valid", "wkb_hex"]
        write_csv(self.interim / "province_relations.csv", prov_rows, cols_geom)
        write_csv(self.interim / "ward_relations.csv", ward_rows, cols_geom + [
            "resolution", "resolution_cause", "code", "province", "parent_province", "polygon_province"])
        write_csv(self.interim / "old_ward_relations.csv", old_rows, [
            "relation_id", "name", "version_timestamp", "status", "detail", "recoverable_by_make_valid", "lon", "lat",
            "area_km2", "strict_at_cutoff", "wkb_hex"])
        write_csv(self.interim / "element_points.csv", pts, ["element_id", "source", "lon", "lat", "reason"])
        dump_json(self.interim / "build_report.json", {
            "created_at": now_iso(), "pbf_sha256": sha256_file(REPO / OSM_PBF), **rel_stats,
            "ways_wanted": len(way_ids), "nodes_wanted": len(node_ids),
            "note": "data/interim is gitignored; contains polygons and coordinates, never copied to data/processed"})
        self.step("build_write", "DONE", ward_rows=len(ward_rows), province_rows=len(prov_rows),
                  old_rows=len(old_rows), points=len(pts))

    # -- load interim ----------------------------------------------------------------------------

    def load_interim(self) -> None:
        import shapely

        def geom(row):
            return shapely.from_wkb(bytes.fromhex(row["wkb_hex"])) if row.get("wkb_hex") else None

        self.prov_rows = read_rows(self.interim / "province_relations.csv")
        self.ward_rows = read_rows(self.interim / "ward_relations.csv")
        self.old_rows = read_rows(self.interim / "old_ward_relations.csv")
        self.points = {r["element_id"]: r for r in read_rows(self.interim / "element_points.csv")}
        self.prov_geom = {r["name"]: geom(r) for r in self.prov_rows if r["status"] == "BUILT_VALID"}
        self.ward_geom = {}  # relation id -> geometry (built)
        for r in self.ward_rows:
            g = geom(r)
            if g is not None:
                self.ward_geom[r["relation_id"]] = g
        self.resolved = {r["code"]: r for r in self.ward_rows
                         if r["resolution"] == self.B.RESOLVED and r["status"] == "BUILT_VALID"}
        self.old_geom = {r["relation_id"]: geom(r) for r in self.old_rows if r.get("wkb_hex")}

    # -- quality ---------------------------------------------------------------------------------

    def quality(self) -> None:
        B, P = self.B, self.P
        code_geom = {c: self.ward_geom[r["relation_id"]] for c, r in self.resolved.items()}
        ov = P.overlap_and_neighbours(code_geom)
        status_by_code = {}
        for r in self.ward_rows:
            if r["resolution"] == B.RESOLVED:
                status_by_code[r["code"]] = r["status"]
        self.unit_rows, errors = [], []
        data07_codes = {r["MaPhuongXaMoi"] for r in self.rows07}
        for code, unit in sorted(self.units.items()):
            status = status_by_code.get(code, "NO_RELATION")
            row = {"code": code, "ward_unit_type": unit["name"].split(" ")[0], "relation_status": status,
                   "ref_area_km2": unit["area_km2"], "in_data07": code in data07_codes,
                   "partial_form_code": code in set(EXPECTED["data07_partial_codes"])}
            if code in code_geom:
                area = ov[code]["area_km2"]
                err = P.relative_area_error(area, unit["area_km2"])
                ratio = ov[code]["overlap_km2"] / area if area else None
                row.update({"relation_id": self.resolved[code]["relation_id"], "poly_area_km2": area,
                            "area_rel_err": err, "overlap_km2": ov[code]["overlap_km2"], "overlap_ratio": ratio,
                            "n_neighbours": len(ov[code]["neighbours"]),
                            "quality": P.unit_quality("BUILT_VALID", err, ratio)})
                if err is not None:  # blank reference area: polygon kept, no area error
                    errors.append(err)
            else:
                row["quality"] = P.unit_quality("NO_POLYGON", None, None)
            self.unit_rows.append(row)
        self.quality_by_code = {r["code"]: r["quality"] for r in self.unit_rows}
        self.neighbours = {c: ov[c]["neighbours"] for c in ov}
        by_prov = defaultdict(list)
        for code, unit in self.units.items():
            by_prov[unit["province"]].append(code)
        self.province_rows = []
        for prov, codes in sorted(by_prov.items()):
            built = [c for c in codes if c in code_geom]
            row = {"province": prov, "ref_units": len(codes), "built_units": len(built),
                   "missing_ref_area_km2": sum(self.units[c]["area_km2"] or 0.0 for c in codes if c not in code_geom)}
            ref_total = sum(self.units[c]["area_km2"] or 0.0 for c in codes)
            holes = P.ward_union_holes([code_geom[c] for c in built])
            row.update({"ref_total_km2": ref_total, "ward_union_km2": holes["union_km2"],
                        "ward_union_over_ref": (holes["union_km2"] / ref_total) if ref_total else None,
                        "enclosed_gap_km2": holes["enclosed_gap_km2"], "n_enclosed_gaps": holes["n_enclosed_gaps"]})
            if prov in self.prov_geom:
                row.update(P.province_gap(self.prov_geom[prov], [code_geom[c] for c in built]))
                row["province_polygon"] = "BUILT_VALID"
                row["province_over_ref"] = row["province_km2"] / ref_total if ref_total else None
            else:
                row["province_polygon"] = "NONE"
            self.province_rows.append(row)
        self.area_summary = P.area_error_summary(errors)
        self.step("quality", "DONE", area_summary=self.area_summary)

    # -- spatial scoring ----------------------------------------------------------------------------

    def _spatial_resolution(self, system: str, answer, text_candidates, table_gold):
        L = self.L
        if answer.code is None:
            return L.Resolution(system, "ABSTAIN", answer.reason, text_candidates, None, True, {})
        cand = self.cand_by_code.get(answer.code)
        if cand is None:
            return L.Resolution(system, "ABSTAIN", "CODE_NOT_IN_GAZETTEER", text_candidates, None, True, {})
        return L.Resolution(system, "ANSWER", "OK_SPATIAL", text_candidates, cand, False, {})

    def score(self) -> None:
        L, S, P = self.L, self.S, self.P
        polys = [P.UnitPolygon(c, self.ward_geom[r["relation_id"]]) for c, r in self.resolved.items()]
        resolved_ids = {r["relation_id"] for r in self.resolved.values()}
        polys += [P.UnitPolygon("", g) for rid, g in self.ward_geom.items() if rid not in resolved_ids]
        self.index = P.PolygonIndex(polys)
        n = len(self.rows07)
        self.text_cands, self.cand_codes = [], []
        for i in range(n):
            f = self.fields_old[i]
            cands, reason, _ = self.table.old_to_new_candidates(MAIN_LEVEL, f["province"], f["district"], f["ward"])
            self.text_cands.append(cands)
            self.cand_codes.append({c.code for c in cands})
        self.point_info = []
        for r in self.rows07:
            pr = self.points[r["ID_Node"]]
            self.point_info.append((float(pr["lon"]), float(pr["lat"])) if pr["lon"] not in ("", None) else None)
        self.point_reason = [self.points[r["ID_Node"]]["reason"] for r in self.rows07]

        buffers = sorted(set((0.0, P.BUFFER_MAIN_M) + P.BUFFER_SENSITIVITY_M))
        self.cells: dict[str, list[dict]] = {}
        self.row_out = []
        base_answers = {}
        for i, r in enumerate(self.rows07):
            if self.point_info[i] is None:
                base_answers[i] = {}
                continue
            lon, lat = self.point_info[i]
            base_answers[i] = {"ANY": P.resolve_point(self.index, lon, lat, None, 0.0),
                               "CAND": P.resolve_point(self.index, lon, lat, self.cand_codes[i], 0.0)}
        for base_key, base_name in (("ANY", P.SYSTEM_ANY), ("CAND", P.SYSTEM_CAND)):
            for buf in buffers:
                system = P.system_name(base_name, buf)
                recs = []
                for i, r in enumerate(self.rows07):
                    ans = base_answers[i].get(base_key)
                    if ans is None:
                        res = L.Resolution(system, "ABSTAIN", self.point_reason[i] or "NO_POINT", self.text_cands[i],
                                           None, True, {})
                        dist = None
                    else:
                        if ans.code is not None and ans.distance_m is not None and ans.distance_m < buf:
                            ans = P.SpatialAnswer(None, "WITHIN_BUFFER", ans.distance_m, ans.containing)
                        res = self._spatial_resolution(system, ans, self.text_cands[i], None)
                        dist = ans.distance_m
                    recs.append(self._record(i, res, dist, ans))
                self.cells[system] = recs
        for i in range(n):
            f = self.fields_old[i]
            res = L.resolve_lookup(self.table, L.DEFAULT_MAIN, L.OLD_TO_NEW, MAIN_LEVEL, f)
            self.cells.setdefault(L.DEFAULT_MAIN, []).append(self._record(i, res, None, None))
        self.step("score", "DONE", systems=sorted(self.cells))

    def _record(self, i: int, res, dist, ans) -> dict:
        gold, row = self.gold07[i], self.rows07[i]
        gold_key = gold.new.key if gold.new else None
        outcome = self.S.score_resolution(res, gold_key, row["MaPhuongXaMoi"])
        code = row["MaPhuongXaMoi"]
        tier_gold = self.quality_by_code.get(code) == "QUALIFIED"
        neigh = self.neighbours.get(code, [])
        tier_local = tier_gold and all(self.quality_by_code.get(c) == "QUALIFIED" for c in neigh)
        return {**outcome, "i": i, "cluster": code, "loai": row["LoaiAnhXa"], "hinhthuc": row["HinhThucSapNhap"],
                "gold_key": gold_key, "system": res.system, "answer_code": res.answer.code if res.answer else "",
                "reason_code": res.reason, "dist_m": dist, "ID_Node": row["ID_Node"], "gold_code": code,
                "gold_qualified": tier_gold, "local_qualified": tier_local,
                "point_codes": list(ans.containing) if ans is not None else []}

    # -- tables ----------------------------------------------------------------------------------

    METRIC_COLUMNS = ["system", "slice_type", "slice", "status", "n", "answered", "correct", "abstain", "accuracy",
                      "accuracy_ci_low", "accuracy_ci_high", "n_clusters", "accepted_accuracy", "coverage",
                      "silent_errors", "silent_error_rate", "silent_ci_low", "silent_ci_high", "candidate_recall",
                      "accuracy_ci_status", "silent_ci_status", "ci_method"]

    def extra_slices(self, recs):
        yield "GoldQuality", "GOLD_QUALIFIED", [r for r in recs if r["gold_qualified"]]
        yield "GoldQuality", "GOLD_NOT_QUALIFIED", [r for r in recs if not r["gold_qualified"]]
        yield "GoldQuality", "LOCAL_QUALIFIED", [r for r in recs if r["local_qualified"]]
        yield "GoldQuality", "LOCAL_NOT_QUALIFIED", [r for r in recs if not r["local_qualified"]]

    def metric_rows(self) -> list[dict]:
        S = self.S
        rows = []
        for system, recs in self.cells.items():
            for st, val, subset in list(S.slice_defs(recs)) + list(self.extra_slices(recs)):
                cell = S.summarize_cell(subset, True, CI_SEED, self.args.resamples)
                rows.append({"system": system, "slice_type": st, "slice": val, **cell})
        return rows

    def paired_rows(self) -> list[dict]:
        S, L = self.S, self.L
        base = self.cells[L.DEFAULT_MAIN]
        rows = []
        for system, recs in self.cells.items():
            if system == L.DEFAULT_MAIN:
                continue
            for st, val, subset in S.slice_defs(recs):
                idx = [k for k, r in enumerate(recs) if r in subset]
                if not idx:
                    continue
                clusters = {"new_ward": [recs[k]["cluster"] for k in idx]}
                for metric, field in (("accuracy", "correct"), ("silent", "silent")):
                    c = S.paired_comparison([recs[k][field] for k in idx], [base[k][field] for k in idx], clusters,
                                            CI_SEED, self.args.resamples)
                    ci = c.get("delta_ci_new_ward", {})
                    p = (c.get("mcnemar") or {}).get("p_value")
                    rows.append({"system": system, "slice_type": st, "slice": val, "metric": metric, "n": c["n"],
                                 "system_value": c.get("accuracy_a"), "default_main_value": c.get("accuracy_b"),
                                 "delta": c.get("delta"), "system_only": c.get("a_right_b_wrong"),
                                 "default_only": c.get("a_wrong_b_right"),
                                 "mcnemar_p": None if p is None else f"{p:.3g}",
                                 "delta_ci_low": ci.get("ci_low"), "delta_ci_high": ci.get("ci_high"),
                                 "n_clusters": ci.get("n_clusters"), "ci_status": ci.get("status")})
        return rows

    def sensitivity_rows(self) -> list[dict]:
        P = self.P
        rows = []
        for base_name in (P.SYSTEM_ANY, P.SYSTEM_CAND):
            for buf in sorted(set((0.0, P.BUFFER_MAIN_M) + P.BUFFER_SENSITIVITY_M)):
                recs = self.cells[P.system_name(base_name, buf)]
                for label, subset in (("ALL", recs), (PARTIAL_FORM, [r for r in recs if r["hinhthuc"] == PARTIAL_FORM])):
                    ans = sum(r["answered"] for r in subset)
                    cor = sum(r["correct"] for r in subset)
                    rows.append({"base": base_name, "buffer_m": buf, "slice": label, "n": len(subset), "answered": ans,
                                 "coverage": ans / len(subset), "correct": cor, "accuracy_all": cor / len(subset),
                                 "accuracy_answered": (cor / ans) if ans else None,
                                 "accuracy_answered_status": "OK" if ans else "NOT_EVALUABLE_NO_SUPPORT",
                                 "silent_errors": sum(r["silent"] for r in subset)})
        return rows

    def mismatch_rows(self) -> list[dict]:
        """Rows where the point unit (ANY, buffer 0) is not the label, or the point gives no unit."""
        P = self.P
        recs = self.cells[P.system_name(P.SYSTEM_ANY, 0.0)]
        cands = self.cells[P.system_name(P.SYSTEM_CAND, 0.0)]
        rows = []
        for r, c in zip(recs, cands):
            if r["correct"]:
                continue
            code = r["answer_code"]
            rows.append({"ID_Node": r["ID_Node"], "LoaiAnhXa": r["loai"], "HinhThucSapNhap": r["hinhthuc"],
                         "label_code": r["gold_code"], "point_code": code, "reason": r["reason_code"],
                         "distance_to_boundary_m": r["dist_m"],
                         "point_code_in_text_candidates": (code in self.cand_codes[r["i"]]) if code else None,
                         "label_code_in_text_candidates": r["gold_code"] in self.cand_codes[r["i"]],
                         "cand_answer": c["answer_code"], "cand_reason": c["reason_code"],
                         "label_unit_quality": self.quality_by_code.get(r["gold_code"], "NO_POLYGON"),
                         "point_unit_quality": self.quality_by_code.get(code, "") if code else ""})
        return rows

    # -- feasibility -----------------------------------------------------------------------------

    def feasibility(self) -> dict:
        L, P = self.L, self.P
        edges_by_old: dict[str, set[str]] = defaultdict(set)
        code_of_new = {}
        for e in self.table.edges:
            edges_by_old[e.old_entity_id].add(e.new_entity_id)
            code_of_new[e.new_entity_id] = e.new_ward_code
        multi = {o: ts for o, ts in edges_by_old.items() if len(ts) >= 2}
        a_old = {e.old_entity_id for e in self.table.edges if self.table.relations.get(e.source_row) == "A"}
        rows = []
        n_node_rows = sum(1 for r in self.snapshot if r["OSM_Type"].strip() == "node")
        node_with_coord = sum(1 for r in self.snapshot if r["OSM_Type"].strip() == "node"
                              and r["HinhHoc"].startswith("node:") and "," in r["HinhHoc"])
        per_old: dict[str, Counter] = defaultdict(Counter)
        stats = Counter()
        for r in self.snapshot:
            typ = r["OSM_Type"].strip()
            if typ not in ("node", "way"):
                stats["rows_other_type"] += 1
                continue
            stats[f"rows_{typ}"] += 1
            edges, _ = self.table.match_old(MAIN_LEVEL, r["TinhThanh"], r["QuanHuyen"], r["PhuongXa"])
            olds = {e.old_entity_id for e in edges}
            if len(olds) != 1:
                stats["rows_old_unit_not_unique"] += 1
                continue
            old = next(iter(olds))
            if old not in multi:
                stats["rows_old_unit_single_target"] += 1
                continue
            stats["rows_old_unit_multi_target"] += 1
            pt = self.points.get(f"{typ}:{r['OSM_ID'].strip()}")
            if pt is None or pt["lon"] == "":
                stats["rows_multi_no_point"] += 1
                per_old[old]["NO_POINT"] += 1
                continue
            targets = {code_of_new[t] for t in multi[old]}
            ans = P.resolve_point(self.index, float(pt["lon"]), float(pt["lat"]), None, 0.0)
            if ans.code is None:
                per_old[old][ans.reason] += 1
            elif ans.code in targets:
                per_old[old][ans.code] += 1
            else:
                per_old[old]["OTHER_UNIT"] += 1
        spatial_multi = {}
        for old, cnt in per_old.items():
            targets = {code_of_new[t] for t in multi[old]}
            hit = {c: v for c, v in cnt.items() if c in targets}
            spatial_multi[old] = hit
        n_ge2 = sum(1 for h in spatial_multi.values() if len(h) >= 2)
        rows_ge2 = sum(sum(h.values()) for h in spatial_multi.values() if len(h) >= 2)
        a_rows = []
        for old in sorted(a_old):
            hit = spatial_multi.get(old, {})
            a_rows.append({"old_entity_id": old, "n_targets_in_edges": len(edges_by_old[old]),
                           "snapshot_points_in_a_target": sum(hit.values()), "targets_observed": len(hit),
                           "points_per_target": sorted(hit.values(), reverse=True),
                           "all_outcomes": dict(per_old.get(old, {}))})
        # old polygons (condition for new -> old)
        old_total = len(self.old_rows)
        old_status = Counter(r["status"] for r in self.old_rows)
        strict_rows = [r for r in self.old_rows if r["strict_at_cutoff"] == "True"]
        strict_status = Counter(r["status"] for r in strict_rows)
        key_rows = []
        hn = {c for c, u in self.units.items() if u["province"] == "Thành phố Hà Nội"}
        hn_geoms = [self.ward_geom[self.resolved[c]["relation_id"]] for c in hn if c in self.resolved]
        import shapely
        hn_union = shapely.union_all(hn_geoms) if hn_geoms else None
        for r in self.old_rows:
            if r["name"] in KEY_UNITS:
                in_hn = False
                if hn_union is not None and r.get("lon"):
                    in_hn = bool(hn_union.contains(shapely.Point(float(r["lon"]), float(r["lat"]))))
                row = {"relation_id": r["relation_id"], "name": r["name"], "status": r["status"],
                       "area_km2": r.get("area_km2"), "centroid_in_hanoi_wards": in_hn}
                if r["relation_id"] in self.old_geom and in_hn:
                    og = self.old_geom[r["relation_id"]]
                    og_m = self.B.project_geometry(og)
                    parts = {}
                    for c in hn:
                        if c in self.resolved:
                            inter = og_m.intersection(self.B.project_geometry(
                                self.ward_geom[self.resolved[c]["relation_id"]])).area
                            if inter > 0:
                                parts[c] = round(inter / og_m.area, 4)
                    row["fraction_in_new_wards"] = dict(sorted(parts.items(), key=lambda kv: -kv[1]))
                key_rows.append(row)
        return {
            "snapshot_rows": len(self.snapshot), "snapshot_node_rows": n_node_rows,
            "snapshot_node_rows_with_coordinate_in_HinhHoc": node_with_coord, "stats": dict(stats),
            "old_units_with_ge2_targets_in_edges": len(multi),
            "old_units_with_ge2_targets_observed_spatially": n_ge2, "rows_in_those_units": rows_ge2,
            "e2_declared_threshold": "units >= 10 and rows >= 30 (report 19)",
            "type_a_edges": a_rows, "old_polygons": {
                "relations_at_cutoff": old_total, "status": dict(old_status),
                "built_ratio": (old_status.get("BUILT_VALID", 0) / old_total) if old_total else None,
                "rule": "last version <= cutoff that was boundary=administrative, admin_level 8, ward-like name",
                "strict_relations": len(strict_rows), "strict_status": dict(strict_status),
                "strict_rule": "the last version <= cutoff must itself be administrative (later historic re-tags excluded)"},
            "key_old_units": key_rows,
        }

    # -- execute ---------------------------------------------------------------------------------

    def execute(self) -> int:
        if self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        if self.interim.exists() and not self.args.reuse_interim:
            print(f"REFUSED: {self.interim} already exists; pass --reuse-interim or choose a new directory", file=sys.stderr)
            return 3
        if self.args.reuse_interim and not (self.interim / "build_report.json").exists():
            print("REFUSED: --reuse-interim but build_report.json is missing", file=sys.stderr)
            return 3
        self.load_inputs()
        checks = self.preflight()
        failed = {k: v for k, v in checks.items() if not v["ok"]}
        if failed:
            print("PREFLIGHT MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(failed, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.out.mkdir(parents=True)
        manifest = self.write_declared_manifest(checks)
        self.step("declare", "DONE")
        if not self.args.reuse_interim:
            self.build()
        else:
            self.step("build", "SKIPPED_REUSE_INTERIM")
        self.load_interim()
        self.quality()
        self.score()
        metrics = self.metric_rows()
        paired = self.paired_rows()
        sens = self.sensitivity_rows()
        mism = self.mismatch_rows()
        feas = self.feasibility()
        self.step("feasibility", "DONE")
        res_counts = Counter(r["resolution"] + ":" + r["resolution_cause"] for r in self.ward_rows)
        status_counts = Counter(r["status"] for r in self.ward_rows)
        prov_status = {r["name"]: r["status"] for r in self.prov_rows}
        built_units = sum(1 for r in self.unit_rows if r["quality"] != "NO_POLYGON")
        q_counts = Counter(r["quality"] for r in self.unit_rows)
        d07_quality = {r["code"]: r["quality"] for r in self.unit_rows if r["in_data07"]}
        point_stats = Counter(self.point_reason[i] or "OK" for i in range(len(self.rows07)))
        tables = {
            "polygon_quality_units": (self.unit_rows, ["code", "ward_unit_type", "relation_status", "relation_id",
                                                       "ref_area_km2", "poly_area_km2", "area_rel_err", "overlap_km2",
                                                       "overlap_ratio", "n_neighbours", "quality", "in_data07",
                                                       "partial_form_code"]),
            "province_gaps": (self.province_rows, ["province", "province_polygon", "ref_units", "built_units",
                                                   "missing_ref_area_km2", "ref_total_km2", "ward_union_km2",
                                                   "ward_union_over_ref", "enclosed_gap_km2", "n_enclosed_gaps",
                                                   "province_km2", "province_over_ref", "union_km2", "gap_km2",
                                                   "outside_km2"]),
            "t2s_metrics": (metrics, self.METRIC_COLUMNS),
            "t2s_main": ([m for m in metrics if m["slice_type"] in ("ALL", "LoaiAnhXa", "HinhThucSapNhap")
                          and m["system"] in self.main_systems()], self.METRIC_COLUMNS),
            "t2s_paired_vs_default_main": (paired, ["system", "slice_type", "slice", "metric", "n", "system_value",
                                                    "default_main_value", "delta", "system_only", "default_only",
                                                    "mcnemar_p", "delta_ci_low", "delta_ci_high", "n_clusters",
                                                    "ci_status"]),
            "t2s_buffer_sensitivity": (sens, list(sens[0])),
            "t2s_mismatch_rows": (mism, ["ID_Node", "LoaiAnhXa", "HinhThucSapNhap", "label_code", "point_code",
                                         "reason", "distance_to_boundary_m", "point_code_in_text_candidates",
                                         "label_code_in_text_candidates", "cand_answer", "cand_reason",
                                         "label_unit_quality", "point_unit_quality"]),
            "feasibility_type_a": (feas["type_a_edges"], ["old_entity_id", "n_targets_in_edges",
                                                          "snapshot_points_in_a_target", "targets_observed",
                                                          "points_per_target", "all_outcomes"]),
        }
        counts = {n: write_csv(self.out / "tables" / f"{n}.csv", rows, cols) for n, (rows, cols) in tables.items()}
        dump_json(self.out / "metrics.json", {
            "label": "ORACLE spatial T2 (old -> new) on Data 07: uses OSM coordinates; polygons and labels both from "
                     "OSM, so agreement is not independent validation",
            "polygon_quality": {
                "reference_units": len(self.units), "units_with_valid_polygon": built_units,
                "area_error": self.area_summary, "quality_counts": dict(q_counts),
                "ward_relation_status": dict(status_counts), "resolution_counts": dict(res_counts),
                "province_polygon_status": prov_status, "data07_unit_quality": d07_quality,
                "ward_relations_found": len(self.ward_rows),
                "invalid_recoverable_by_make_valid": sum(1 for r in self.ward_rows
                                                         if r["recoverable_by_make_valid"] == "True")},
            "data07_points": dict(point_stats), "feasibility": feas,
            "metrics": metrics, "paired_vs_default_main": paired, "buffer_sensitivity": sens,
            "pairing_note": "paired against T2-LOOKUP-DEFAULT-MAIN old -> new on the same 600 rows (text only; not a like-for-like comparison)"})
        manifest.update({
            "stage": "completed", "finished_at": now_iso(), "elapsed_seconds": round(time.time() - self.t0, 1),
            "max_rss_gb": round(rss_gb(), 2), "steps": self.steps,
            "rows_out": {f"table:{k}": v for k, v in counts.items()},
            "interim_dir": str(self.interim.relative_to(REPO)) if self.interim.is_relative_to(REPO) else "outside-repo",
            "interim_sha256": {p.name: sha256_file(p) for p in sorted(self.interim.glob("*")) if p.is_file()},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"},
        })
        dump_json(self.out / "run_manifest.json", manifest)
        print(f"done -> {self.out}")
        return 0

    def main_systems(self) -> set[str]:
        P = self.P
        return {P.SYSTEM_ANY, P.SYSTEM_CAND, P.system_name(P.SYSTEM_ANY, P.BUFFER_MAIN_M),
                P.system_name(P.SYSTEM_CAND, P.BUFFER_MAIN_M), self.L.DEFAULT_MAIN}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--interim-dir", type=Path, default=DEFAULT_INTERIM)
    parser.add_argument("--reuse-interim", action="store_true")
    parser.add_argument("--resamples", type=int, default=10_000)
    args = parser.parse_args(argv)
    return SpatialRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
