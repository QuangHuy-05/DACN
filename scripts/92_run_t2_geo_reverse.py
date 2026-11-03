"""A8: T2 new -> old with street geometry and a building-weighted crosswalk on Data 07.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.92_run_t2_geo_reverse --out-dir data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1

The output directory must not exist.  Order of work (exit code 2 before anything is written when a step
fails): (1) the A2 preflight and the report-33 / report-41 reproduction of STRICT, DEFAULT-MAIN,
STREET-REV-MAIN, ABSTAIN; (2) the OSM geometry cache (old ward polygons, highway ways of the query
streets, building points; built once into ``data/interim/osm/geo_reverse_s4_v1/``); (3) the FEASIBILITY
GATE (old polygons for every candidate); if fewer than 30% of the Data 07 rows have a complete, qualified
polygon set the run stops and reports feasibility only; (4) the declaration (systems, grids, folds,
objective, criterion) is written to ``run_manifest.json`` as ``DECLARED_BEFORE_SCORING``; (5) thresholds
are chosen on training clusters and applied out of fold; only then the pooled numbers are computed.
Gold is read only by scoring/selection helpers (training clusters only for selection).
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import importlib
import json
from pathlib import Path
import platform
import resource
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

RR = importlib.import_module("scripts.86_run_t2_reverse")
V2S = importlib.import_module("scripts.91_run_t2_reverse_v2")

from src.data import osm_boundaries as B  # noqa: E402
from src.evaluation import t2_geo_reverse as G  # noqa: E402
from src.evaluation import t2_reverse_v2 as V  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

OSM_PBF = Path("data/raw/osm/vietnam-internal.osh.pbf")
P1_INTERIM = Path("data/interim/osm/boundaries_s4_v3")
P1_RUN = Path("data/processed/evaluation/sprint04/t2_spatial_20261102_v3")
INTERIM = Path("data/interim/osm/geo_reverse_s4_v1")
INTERIM_V3 = Path("data/interim/osm/geo_reverse_s4_v3")
GADM_GPKG = Path("data/raw/gadm/gadm41_VNM.gpkg")
GADM_SOURCE = Path("data/raw/gadm/SOURCE.md")
GADM_EXPECTED_SHA256 = "f0a9d7df28fa6057c20c0cf029a2619ab2a5dc20cfe7433cdbae925aaf697e41"
GADM_EXPECTED_ROWS = 11163
DEFAULT_OUT_V3 = Path("data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v3")
INTERIM_DIAG = Path("data/interim/osm/geo_reverse_s4_v1_diag_ignore_deletions")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1")
SCRIPT_VERSION = "92_run_t2_geo_reverse v3 (v1 rule; --complement = v2; --gadm = v3)"
DEFAULT_OUT_V2 = Path("data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v2")
USABLE_STATUSES = ("QUALIFIED", "QUALIFIED_COMPLEMENT")
VERSION_REASON_V3 = (
    "v1 and v2 stopped at the feasibility gate (0/600 and 91/600 rows with usable old polygons) because the OSM full-history "
    "file lacks or lost many old ward relations.  v3 (owner decision 17) takes the OLD ward polygons from GADM 4.1 level 3 "
    "(2022, independent of the OSM tags behind the Data 07 labels) matched to edges.csv keys by exact names; the v2 complement "
    "rule and thresholds are kept; street buffers and the coverage buffer are widened (declared) because two independently "
    "drawn boundary sets differ by tens of metres.  v1 and v2 are untouched")
VERSION_REASON = (
    "v1 (t2_geo_reverse_20261103_v1) stopped at the feasibility gate: 0/600 rows had a complete old-polygon set, three "
    "clusters (441 rows) each missing exactly one candidate (Phường Đồng Xuân, Phường Văn Miếu Quốc Tử Giám).  v2 keeps "
    "v1 untouched and adds one geometry rule declared before scoring: a complement polygon for exactly one missing "
    "candidate (new ward minus the union of the present candidates inside it), valid only under the declared area, "
    "fragment and overlap thresholds; every complement row/answer is flagged COMPLEMENT.  Source hashes differ from v1 "
    "because the code gained this option; v1 behaviour is unchanged without --complement")
FOLD_SEED = V2S.FOLD_SEED
K_MAIN, K_SENS = V2S.K_MAIN, V2S.K_SENS
CI_SEED = RR.CI_SEED
MAIN_LEAK = "L2"
PARTIAL_FORM = "Tách — một phần"
BBOX_MARGIN_DEG = 0.02

SOURCE_FILES = ("src/evaluation/t2_geo_reverse.py", "scripts/92_run_t2_geo_reverse.py", "src/data/osm_boundaries.py",
                "src/evaluation/t2_reverse_v2.py", "src/evaluation/t2_reverse.py", "src/evaluation/t2_lookup.py",
                "src/evaluation/t2_scorer.py", "src/evaluation/stats.py", "scripts/86_run_t2_reverse.py",
                "scripts/91_run_t2_reverse_v2.py")

IMPROVEMENT_CRITERION = {
    "status": "DECLARED_BEFORE_SCORING",
    "text": "IMPROVED if, on pooled out-of-fold numbers (K=5 clusters), a system has (a) fewer silent errors than ABSTAIN "
            "with answered >= 260/600 (coverage >= 0.433) and the cluster CI (k=23) of the paired delta in silent errors "
            "excludes 0, or (b) more answered than ABSTAIN with silent errors <= 24 and the cluster CI of the paired delta "
            "in coverage excludes 0.  Better on the point estimate with a CI containing 0 is INDISTINGUISHABLE.  "
            "Anything else is NOT_IMPROVED.  McNemar is reference only.",
}
SELECTION_OBJECTIVE = {
    "status": "DECLARED_BEFORE_SCORING",
    "text": "Same as A7: on the training clusters minimise silent errors subject to coverage >= min(0.40, ABSTAIN coverage "
            "on the same training rows); ties -> more answered rows, then earlier position in the declared grid; if no "
            "combo meets the floor take the combo with most answered rows.",
}


def rss_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024  # Linux: KiB -> GiB


def read_rows(path: Path) -> list[dict]:
    csv.field_size_limit(sys.maxsize)  # WKB hex of large polygons exceeds the default 128 KiB field limit
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class GeoRun:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.v2 = V2S.V2Run(args)
        self.base = self.v2.base
        self.out = self.base.out
        self.diag = bool(getattr(args, "diagnostic_ignore_deletions", False))
        self.complement_mode = bool(getattr(args, "complement", False)) or bool(getattr(args, "gadm", False))
        self.comp: dict[str, tuple] = {}  # code -> (missing candidate key, G.Complement) for VALID complements
        self.comp_attempts: dict[str, tuple] = {}
        self.gadm_mode = bool(getattr(args, "gadm", False))
        if self.gadm_mode:
            G.use_profile("gadm")
        self.base_interim = REPO / INTERIM  # OSM streets and buildings (v1 build), reused by v2 and v3
        self.interim = REPO / (INTERIM_V3 if self.gadm_mode else INTERIM_DIAG if self.diag else INTERIM)
        self.log: list[dict] = []

    def step(self, name: str, status: str, **info) -> None:
        self.log.append({"step": name, "status": status, "rss_gb": round(rss_gb(), 2), "t": round(time.time() - self.t0, 1),
                         **info})
        print(f"[{self.log[-1]['t']:8.1f}s rss {rss_gb():.2f} GiB] {name}: {status} {info or ''}", flush=True)

    # -- 1. reproduce --------------------------------------------------------------------------

    def setup_and_reproduce(self):
        base = self.base
        base.load_inputs()
        checks = base.preflight()
        failed = {k: v for k, v in checks.items() if not v["ok"]}
        if failed:
            return checks, {}, failed
        base.indexes = base.build_indexes()
        base.default_main_silent = base.baseline_main_summary["silent_errors"]
        base.run()
        self.v2.prepare()
        repro = self.v2.reproduce()
        bad = {k: v for k, v in repro.items() if not v["ok"]}
        return checks, repro, bad

    # -- 2. geometry cache -----------------------------------------------------------------------

    def build_interim(self) -> None:
        import shapely

        base, table = self.base, self.base.table
        pbf = REPO / OSM_PBF
        self.interim.mkdir(parents=True, exist_ok=False)
        rels = G.read_old_hierarchy(pbf, ignore_deletions=self.diag)
        level_counts = Counter(r.level for r in rels.values())
        resolution = G.resolve_old_keys(rels, {e.old_key for e in table.edges})
        self.step("build_hierarchy", "DONE", relations=dict(level_counts))
        ward_rels = {rid: r for rid, r in rels.items() if r.level == "8"}
        way_ids = {ref for r in ward_rels.values() for t, ref, _ in r.members if t == "w"}
        ways = B.read_ways(pbf, way_ids)
        self.step("build_ward_ways", "DONE", ways=len(way_ids))
        wanted = {street_key(s) for _, s in base.house_street_new} - {""}
        exclude = G.way_element_ids({r["ID_Node"] for r in base.rows07} | base.diff_ids)
        streets, b_ids, b_first, report = G.read_street_and_building_ways(pbf, wanted, exclude)
        self.step("build_street_building_pass", "DONE", streets=len(streets), buildings=len(b_ids), **report)
        node_ids = set()
        for wv in ways.values():
            if wv.old is not None:
                node_ids.update(int(x) for x in wv.old)
        for _, refs in streets.values():
            node_ids.update(int(x) for x in refs)
        nodes = B.read_nodes(pbf, node_ids)
        self.step("build_nodes", "DONE", nodes=len(node_ids))

        ward_rows = []
        for rid, rel in sorted(ward_rels.items()):
            asm = B.build_relation_polygon(rel.members, ways, nodes, "old")
            res = resolution[rid]
            ward_rows.append({
                "relation_id": rid, "name": rel.name, "timestamp": rel.timestamp, "status": asm.status,
                "detail": asm.detail, "resolution": res.status, "basis": res.basis, "cause": res.cause,
                "key": "|".join(res.key) if res.key else "",
                "area_km2": B.area_km2(asm.geometry) if asm.geometry is not None else "",
                "wkb_hex": asm.geometry.wkb_hex if asm.geometry is not None else ""})
        RR.write_csv(self.interim / "old_wards.csv", ward_rows, list(ward_rows[0]))
        street_rows, dropped = [], 0
        for wid, (key, refs) in sorted(streets.items()):
            coords = nodes.coords(refs, "old")
            if coords is None or len(coords) < 2:
                dropped += 1
                continue
            street_rows.append({"way_id": wid, "street_key": key, "wkb_hex": shapely.LineString(coords).wkb_hex})
        RR.write_csv(self.interim / "streets.csv", street_rows, ["way_id", "street_key", "wkb_hex"])
        self.step("build_write_polygons_streets", "DONE", old_wards=len(ward_rows), street_ways=len(street_rows),
                  street_ways_dropped_missing_node=dropped)

        # building points inside the bounding box of the Data 07 new wards
        new_geom = self.new_polygons_for_data07()
        minx = min(g.bounds[0] for g in new_geom.values()) - BBOX_MARGIN_DEG
        miny = min(g.bounds[1] for g in new_geom.values()) - BBOX_MARGIN_DEG
        maxx = max(g.bounds[2] for g in new_geom.values()) + BBOX_MARGIN_DEG
        maxy = max(g.bounds[3] for g in new_geom.values()) + BBOX_MARGIN_DEG
        uniq = np.unique(b_first)
        lon, lat = G.read_node_points_old(pbf, uniq)
        idx = np.searchsorted(uniq, b_first)
        pts = np.column_stack([lon[idx], lat[idx]])
        ok = ~np.isnan(pts).any(axis=1)
        box = ok & (pts[:, 0] >= minx) & (pts[:, 0] <= maxx) & (pts[:, 1] >= miny) & (pts[:, 1] <= maxy)
        np.save(self.interim / "buildings_bbox.npy", pts[box])
        RR.dump_json(self.interim / "build_report.json", {
            "created_at": RR.now_iso(), "pbf_sha256": RR.sha256_file(pbf), "relations_by_level": dict(level_counts),
            "street_building_pass": report, "buildings_total": int(len(b_ids)),
            "buildings_without_location": int((~ok).sum()), "buildings_in_bbox": int(box.sum()),
            "bbox": [minx, miny, maxx, maxy], "exclude_way_ids": len(exclude),
            "note": "data/interim is gitignored; polygons and coordinates never copied to data/processed"})
        self.step("build_buildings", "DONE", total=int(len(b_ids)), in_bbox=int(box.sum()))

    def build_interim_gadm(self) -> None:
        """GADM 4.1 ADM_ADM_3 rows matched to edges.csv old keys; matched polygons go to the (gitignored) interim dir."""
        if not (self.base_interim / "streets.csv").exists():
            raise FileNotFoundError("OSM streets/buildings cache missing; run the v1 build first")
        gpkg = REPO / GADM_GPKG
        sha = RR.sha256_file(gpkg)
        if sha != GADM_EXPECTED_SHA256:
            raise ValueError(f"GADM sha256 mismatch: {sha}")
        rows = G.read_gadm_adm3(gpkg)
        if len(rows) != GADM_EXPECTED_ROWS:
            raise ValueError(f"GADM ADM_ADM_3 rows {len(rows)} != {GADM_EXPECTED_ROWS}")
        edge_keys = {e.old_key for e in self.base.table.edges}
        match = G.match_edge_keys_to_gadm(edge_keys, rows)
        key_of_row = {m.index: k for k, m in match.items() if m.status == G.RESOLVED}
        self.interim.mkdir(parents=True, exist_ok=False)
        out_rows = []
        for i, row in enumerate(rows):
            geom = row["geometry"]
            valid = geom is not None and geom.is_valid and not geom.is_empty and geom.geom_type in ("Polygon", "MultiPolygon")
            key = key_of_row.get(i)
            out_rows.append({
                "relation_id": row["GID_3"], "name": f"{row['TYPE_3']} {row['NAME_3']}", "timestamp": "GADM 4.1 (2022)",
                "status": B.STATUS_BUILT if valid else B.STATUS_INVALID, "detail": "",
                "resolution": G.RESOLVED if key else "UNRESOLVED_GADM_ROW_UNMATCHED",
                "basis": "GADM_EXACT_NAME" if key else "", "cause": "", "key": "|".join(key) if key else "",
                "area_km2": B.area_km2(geom) if (key and valid) else "",
                "wkb_hex": geom.wkb_hex if (key and valid) else ""})
        RR.write_csv(self.interim / "old_wards.csv", out_rows, list(out_rows[0]))
        by_status = Counter(m.status for m in match.values())
        RR.dump_json(self.interim / "build_report.json", {
            "created_at": RR.now_iso(), "gadm_sha256": sha, "gadm_rows": len(rows), "edge_old_keys": len(edge_keys),
            "edge_key_match_status": dict(by_status),
            "gadm_rows_invalid_geometry": sum(1 for r in out_rows if r["status"] != B.STATUS_BUILT),
            "note": "GADM terms: academic use, no redistribution; polygons only in data/interim (gitignored)"})
        self.step("build_gadm", "DONE", edge_keys=len(edge_keys), **dict(by_status))

    def new_polygons_for_data07(self) -> dict:
        """code -> shapely polygon (new wards of Data 07) from the P1 interim output (read only)."""
        import shapely

        codes = {r["MaPhuongXaMoi"] for r in self.base.rows07}
        out = {}
        for r in read_rows(REPO / P1_INTERIM / "ward_relations.csv"):
            if r["resolution"] == B.RESOLVED and r["status"] == "BUILT_VALID" and r["code"] in codes and r["wkb_hex"]:
                out[r["code"]] = shapely.from_wkb(bytes.fromhex(r["wkb_hex"]))
        return out

    def load_geometry(self) -> None:
        import shapely

        self.old_rows = read_rows(self.interim / "old_wards.csv")
        self.old_poly: dict[tuple, object] = {}
        self.old_info: dict[tuple, dict] = {}
        for r in self.old_rows:
            if r["resolution"] == B.RESOLVED and r["status"] == B.STATUS_BUILT:
                key = tuple(r["key"].split("|"))
                self.old_poly[key] = shapely.from_wkb(bytes.fromhex(r["wkb_hex"]))
                self.old_info[key] = r
        self.lines: dict[str, list] = defaultdict(list)
        for r in read_rows(self.base_interim / "streets.csv"):
            self.lines[r["street_key"]].append(shapely.from_wkb(bytes.fromhex(r["wkb_hex"])))
        self.buildings = np.load(self.base_interim / "buildings_bbox.npy")
        self.new_poly = self.new_polygons_for_data07()
        quality = {r["code"]: r["quality"] for r in read_rows(REPO / P1_RUN / "tables" / "polygon_quality_units.csv")}
        self.p1_new_quality = quality
        # old-ward overlap within one (province, district)
        groups: dict[tuple, dict] = defaultdict(dict)
        for key, geom in self.old_poly.items():
            groups[key[:2]][key] = geom
        self.overlap: dict[tuple, float] = {}
        for members in groups.values():
            self.overlap.update(G.polygon_overlap_ratios(members) if len(members) > 1 else {k: 0.0 for k in members})


    # -- v2: complement tables --------------------------------------------------------------------------

    def assumption_rows(self) -> list[dict]:
        """Does the union of the candidate old polygons cover the new ward?  Measured on every new ward whose full
        candidate set has polygons (so it is a conditional statement: selection towards well-mapped, mostly pure-merge wards)."""
        import shapely

        by_code: dict[str, set] = defaultdict(set)
        for e in self.base.table.edges:
            by_code[e.new_ward_code].add(e.old_key)
        new_all = {}
        for r in read_rows(REPO / P1_INTERIM / "ward_relations.csv"):
            if r["resolution"] == B.RESOLVED and r["status"] == "BUILT_VALID" and r["wkb_hex"]                     and self.p1_new_quality.get(r["code"]) == "QUALIFIED":
                new_all[r["code"]] = shapely.from_wkb(bytes.fromhex(r["wkb_hex"]))
        cover, single = [], 0
        for code, keys in by_code.items():
            if code in new_all and keys and all(k in self.old_poly for k in keys):
                cover.append(G.new_ward_coverage(new_all[code], [self.old_poly[k] for k in keys]))
                single += len(keys) == 1
        cover = np.array(sorted(cover))
        rows = [{"statistic": "new wards with every candidate polygon and a QUALIFIED new polygon", "value": len(cover)},
                {"statistic": "of which with exactly one candidate", "value": single},
                {"statistic": "new wards in edges.csv", "value": len(by_code)}]
        if len(cover):
            for label, q in (("min", 0.0), ("p10", 0.1), ("p25", 0.25), ("median", 0.5), ("p75", 0.75), ("max", 1.0)):
                rows.append({"statistic": f"coverage of the new ward by the union of its old polygons, {label}",
                             "value": round(float(np.quantile(cover, q)), 4)})
            for thr in (0.9, 0.95, 0.99):
                rows.append({"statistic": f"share of those wards with coverage >= {thr}",
                             "value": round(float((cover >= thr).mean()), 4)})
        return rows

    def complement_rows(self) -> list[dict]:
        rows = []
        sizes = Counter(r["MaPhuongXaMoi"] for r in self.base.rows07)
        for code, (key, comp, present_overlap) in sorted(self.comp_attempts.items()):
            rows.append({"new_ward_code": code, "rows": sizes[code], "missing_candidate": "|".join(key) if key else "",
                         "status": comp.status if present_overlap <= G.OLD_OVERLAP_MAX or comp.status != G.COMPLEMENT_VALID
                         else "PRESENT_DISTRICT_OVERLAP", "area_km2": comp.area_km2, "share_of_new": comp.share_of_new,
                         "largest_piece_share": comp.largest_piece_share, "present_overlap_in_ward": comp.present_overlap,
                         "present_district_overlap_max": present_overlap, "used": code in self.comp})
        return rows

    def complement_split_rows(self) -> list[dict]:
        """Main systems on rows of wards with and without a complement polygon (L2, K=5 out of fold)."""
        flagged = [self.ges[MAIN_LEAK][i].complement_key is not None for i in range(len(self.base.rows07))]
        rows = []
        for name in (V.SYS_ABSTAIN, G.SYS_GEOM, G.SYS_INDEX_GEOM, G.SYS_XWALK, G.SYS_FULL, G.SYS_XWALK_ARGMAX):
            sysd = self.systems[(MAIN_LEAK, name)]
            for label, want in (("ward with COMPLEMENT", True), ("ward without COMPLEMENT", False)):
                recs = [(r, res) for r, res, f in zip(sysd["rec"], sysd["res"], flagged) if f == want]
                answered = [r for r, _ in recs if r["answered"]]
                rows.append({"system": name, "subset": label, "rows": len(recs), "answered": len(answered),
                             "correct": sum(r["correct"] for r in answered), "silent_errors": sum(r["silent"] for r, _ in recs),
                             "answers_using_complement": sum(1 for r, res in recs if res.flags.get("COMPLEMENT_USED")),
                             "silent_errors_using_complement": sum(1 for r, res in recs
                                                                   if r["silent"] and res.flags.get("COMPLEMENT_USED"))})
        return rows

    # -- 3. gate -----------------------------------------------------------------------------------

    def candidate_map(self) -> dict[str, tuple]:
        """new ward code -> candidates (same for every row of that ward; text-only lookup)."""
        out: dict[str, tuple] = {}
        for i, row in enumerate(self.base.rows07):
            d = self.base.decisions[MAIN_LEAK][i]
            code = row["MaPhuongXaMoi"]
            if code in out and tuple(c.key for c in out[code]) != tuple(c.key for c in d.candidates):
                raise ValueError(f"rows of {code} disagree on the candidate set")
            out.setdefault(code, tuple(d.candidates))
        return out

    def ward_quality(self) -> dict:
        """code -> WardQuality (new polygon quality from P1, old polygon set quality from this package)."""
        edges_of_code: dict[str, list] = defaultdict(list)
        for e in self.base.table.edges:
            edges_of_code[e.new_ward_code].append(e)
        out = {}
        for code, cands in self.candidate_map().items():
            polys = {c.key: self.old_poly.get(c.key) for c in cands}
            pure = bool(edges_of_code[code]) and all(e.merge_form == G.PURE_MERGE_FORM for e in edges_of_code[code])
            new_poly = self.new_poly.get(code) if self.p1_new_quality.get(code) == "QUALIFIED" else None
            cov_deg = G.GADM_COVERAGE_BUFFER_M / 111_320 if self.gadm_mode else 0.0
            q = G.new_ward_quality(new_poly, polys, self.overlap, pure, cov_deg)
            if self.complement_mode and q.status == "INCOMPLETE_OLD_POLYGONS":
                key, comp = G.complement_for(new_poly, polys, cov_deg)
                present_overlap = max((self.overlap.get(k, 0.0) for k, g in polys.items() if g is not None), default=0.0)
                self.comp_attempts[code] = (key, comp, present_overlap)
                if comp.status == G.COMPLEMENT_VALID and present_overlap <= G.OLD_OVERLAP_MAX:
                    self.comp[code] = (key, comp)
                    q = G.WardQuality("QUALIFIED_COMPLEMENT", None, None, present_overlap,
                                      f"complement of {key[2]}: {comp.area_km2:.3f} km2")
                else:
                    q.detail += f"; complement {comp.status if comp.status != G.COMPLEMENT_VALID else 'PRESENT_DISTRICT_OVERLAP'}"
            out[code] = q
        return out

    def cand_polys(self, code: str, cands) -> dict:
        """Old polygons of the candidates; the missing one is replaced by the complement when v2 built it."""
        polys = {c.key: self.old_poly.get(c.key) for c in cands}
        if code in self.comp:
            polys[self.comp[code][0]] = self.comp[code][1].geometry
        return polys

    def gate(self) -> dict:
        base = self.base
        cmap = self.candidate_map()
        wq = self.ward_quality()
        rows = []
        for i, row in enumerate(base.rows07):
            code = row["MaPhuongXaMoi"]
            cands = cmap[code]
            have = [c.key in self.old_poly for c in cands]
            gold = self.v2.gold_keys[i]
            rows.append({"cluster": code, "n_cand": len(cands), "unique": len(cands) == 1, "full_poly": all(have),
                         "qualified": wq[code].status in USABLE_STATUSES, "via_complement": wq[code].status == "QUALIFIED_COMPLEMENT",
                         "gold_poly": gold in self.old_poly if gold else False,
                         "gold_in_cands": gold in {c.key for c in cands}})
        n = len(rows)
        multi = [r for r in rows if r["n_cand"] > 1]

        def share(pred, subset):
            k = sum(1 for r in subset if pred(r))
            return {"rows": k, "of": len(subset), "share": round(k / len(subset), 4) if subset else None}

        clusters_ok = sorted({r["cluster"] for r in rows if r["qualified"]})
        summary = {
            "rows_all": n, "clusters": len(cmap),
            "full_poly_all": share(lambda r: r["full_poly"], rows),
            "full_qualified_all": share(lambda r: r["qualified"], rows),
            "via_complement_all": share(lambda r: r["via_complement"], rows),
            "gold_poly_all": share(lambda r: r["gold_poly"], rows),
            "full_poly_multi": share(lambda r: r["full_poly"], multi),
            "full_qualified_multi": share(lambda r: r["qualified"], multi),
            "gold_poly_multi": share(lambda r: r["gold_poly"], multi),
            "clusters_full_qualified": clusters_ok, "n_clusters_full_qualified": len(clusters_ok),
            "gate_rule": f"continue iff share of the {n} Data 07 rows with a complete and QUALIFIED old-polygon set "
                         f"(full_qualified_all{', complement counted' if self.complement_mode else ''}) >= {G.GATE_MIN_ROW_SHARE}",
        }
        summary["gate_pass"] = bool(summary["full_qualified_all"]["share"] >= G.GATE_MIN_ROW_SHARE)
        sizes = Counter(r["cluster"] for r in rows)
        cluster_rows = []
        for code, cands in sorted(cmap.items()):
            q = wq[code]
            cluster_rows.append({
                "new_ward_code": code, "rows": sizes[code], "candidates": len(cands),
                "candidates_with_polygon": sum(c.key in self.old_poly for c in cands),
                "new_polygon_p1_quality": self.p1_new_quality.get(code, "NO_POLYGON"), "quality": q.status,
                "coverage_of_new": q.coverage, "area_ratio_old_sum_over_new": q.area_ratio, "max_old_overlap": q.max_overlap,
                "detail": q.detail})
        self.ward_q = wq
        status = Counter((r["resolution"], r["status"]) for r in self.old_rows)
        basis = Counter(r["basis"] for r in self.old_rows if r["resolution"] == B.RESOLVED)
        poly_rows = [{"resolution": a, "polygon_status": b, "relations": c} for (a, b), c in sorted(status.items())]
        poly_rows += [{"resolution": "RESOLVED_BY_BASIS", "polygon_status": k, "relations": v} for k, v in sorted(basis.items())]
        overlaps = sorted(self.overlap.values())
        summary["old_polygons"] = {
            "relations": len(self.old_rows), "resolved_and_built": len(self.old_poly),
            "overlap_max": overlaps[-1] if overlaps else None,
            "overlap_gt_5pct": sum(1 for v in overlaps if v > G.OLD_OVERLAP_MAX)}
        edge_old = {e.old_key for e in self.base.table.edges}
        summary["edges_old_units"] = len(edge_old)
        summary["edges_old_units_with_polygon"] = len(edge_old & set(self.old_poly))
        return {"summary": summary, "clusters": cluster_rows, "old_polygon_status": poly_rows, "rows": rows}

    # -- 4. geometry evidence per row ---------------------------------------------------------------

    def geo_evidence(self, leak: str):
        """GeoEvidence for every row; computed once per (ward, street) and shared by the leak filters."""
        if not hasattr(self, "_geo_cache"):
            self._geo_cache = {}
        base, cmap = self.base, self.candidate_map()
        out = []
        for i, row in enumerate(base.rows07):
            d = base.decisions[MAIN_LEAK][i]
            code = row["MaPhuongXaMoi"]
            street = street_key(base.house_street_new[i][1])
            if d.reason or len(d.candidates) < 2:
                out.append(G.GeoEvidence(False, "NOT_NEEDED"))
                continue
            ckey = (code, street)
            if ckey not in self._geo_cache:
                self._geo_cache[ckey] = self._compute_geo(code, street, cmap[code])
            out.append(self._geo_cache[ckey])
        return out

    def _compute_geo(self, code: str, street: str, cands) -> G.GeoEvidence:
        q = self.ward_q[code]
        if q.status not in USABLE_STATUSES:
            return G.GeoEvidence(False, "WARD_" + q.status)
        polys = self.cand_polys(code, cands)
        new_poly = self.new_poly[code]
        lines = self.lines.get(street, []) if street else []
        lengths, totals, near = G.street_lengths(lines, new_poly, polys, G.buffers())
        counts = G.building_counts(self.buildings, new_poly, polys)
        comp_key = self.comp[code][0] if code in self.comp else None
        return G.GeoEvidence(True, "", len(lines), near, lengths, totals, counts, sum(counts.values()), comp_key)

    # -- 5. selection and systems ---------------------------------------------------------------------

    def families(self) -> list[str]:
        return list(G.FAMILIES)

    def outcome_matrices(self, evs: list, ges: list) -> dict:
        n = len(evs)
        out = {}
        for fam in G.FAMILIES:
            grid = G.param_grid(fam)
            answered = np.zeros((len(grid), n), dtype=bool)
            correct = np.zeros((len(grid), n), dtype=bool)
            for gi, params in enumerate(grid):
                for i in range(n):
                    ans, _ = G.apply_family(evs[i], ges[i], fam, params)
                    if ans is not None:
                        answered[gi, i] = True
                        correct[gi, i] = self.v2.gold_keys[i] is not None and ans.key == self.v2.gold_keys[i]
            out[fam] = (answered, correct)
        return out

    def oof(self, leak: str, k: int) -> dict:
        evs, ges, mats = self.v2.evidence[leak], self.ges[leak], self.matrices[leak]
        n = len(evs)
        clusters = self.v2.clusters
        folds = V.assign_cluster_folds(dict(Counter(clusters)), k, FOLD_SEED)
        fold_of = np.array([folds[c] for c in clusters])
        abst = np.array([V.rule_abstain(ev)[0] is not None for ev in evs])
        answers = {fam: [None] * n for fam in G.FAMILIES}
        log = []
        for f in range(k):
            test = fold_of == f
            train = ~test
            n_train = int(train.sum())
            floor = min(G.COVERAGE_FLOOR, float(abst[train].mean()))
            for fam in G.FAMILIES:
                answered, correct = mats[fam]
                silent = answered & ~correct
                gi = V.choose_operating_point(answered[:, train].sum(axis=1), silent[:, train].sum(axis=1), n_train, floor)
                params = G.param_grid(fam)[gi]
                log.append({"leak_filter": leak, "k": k, "fold": f, "family": fam, "params": json.dumps(params, sort_keys=True),
                            "train_rows": n_train, "train_answered": int(answered[gi, train].sum()),
                            "train_silent": int(silent[gi, train].sum()), "coverage_floor": round(floor, 4),
                            "test_rows": int(test.sum())})
                for i in np.flatnonzero(test):
                    answers[fam][i] = G.apply_family(evs[i], ges[i], fam, params)
        return {"answers": answers, "log": log, "folds": folds}

    def _store(self, leak: str, name: str, answers: list, k, kind: str) -> None:
        evs, ges = self.v2.evidence[leak], self.ges[leak]
        res = [G.to_resolution(name, ev, ge, ans, reason) for ev, ge, (ans, reason) in zip(evs, ges, answers)]
        self.systems[(leak, name)] = {"res": res, "rec": [self.base._score(i, r) for i, r in enumerate(res)],
                                      "k": k, "kind": kind}

    def build_systems(self) -> None:
        self.ges = {leak: self.geo_evidence(leak) for leak in self.v2.evidence}
        self.matrices = {leak: self.outcome_matrices(self.v2.evidence[leak], self.ges[leak]) for leak in self.v2.evidence}
        self.systems: dict[tuple, dict] = {}
        self.selection_log: list[dict] = []
        self.fold_maps: dict = {}
        for leak, evs in self.v2.evidence.items():
            ges = self.ges[leak]
            self._store(leak, V.SYS_ABSTAIN, [V.rule_abstain(ev) for ev in evs], None, "reference")
            self._store(leak, G.SYS_XWALK_ARGMAX, [G.apply_family(ev, ge, G.SYS_XWALK_ARGMAX, {}) for ev, ge in zip(evs, ges)],
                        None, "reference_always_answers")
            for fam, params in G.fixed_points().items():
                self._store(leak, fam + "-FIXED", [G.apply_family(ev, ge, fam, params) for ev, ge in zip(evs, ges)], None, "fixed")
            for k, suffix in ((K_MAIN, ""), (K_SENS, f"@LOCO{K_SENS}")):
                res = self.oof(leak, k)
                self.selection_log.extend(res["log"])
                self.fold_maps[(leak, k)] = res["folds"]
                for fam in G.FAMILIES:
                    self._store(leak, fam + suffix, res["answers"][fam], k, "oof")

    # -- tables ---------------------------------------------------------------------------------------

    def metric_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            for slice_type, value, subset in S.slice_defs(sysd["rec"]):
                if (leak != MAIN_LEAK or "@LOCO" in name) and slice_type != "ALL":
                    continue
                cell = S.summarize_cell(subset, True, CI_SEED, self.args.resamples)
                cell.update(self.base.accepted_ci(subset))
                rows.append({"system": name, "leak_filter": leak, "kind": sysd["kind"], "k_folds": sysd["k"],
                             "slice_type": slice_type, "slice": value, **cell})
        return rows

    def paired_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            if name == V.SYS_ABSTAIN:
                continue
            ref = self.systems[(leak, V.SYS_ABSTAIN)]["rec"]
            recs = sysd["rec"]
            for slice_type, value, subset in S.slice_defs(recs):
                if (leak != MAIN_LEAK or "@LOCO" in name) and slice_type != "ALL":
                    continue
                idx = [i for i, r in enumerate(recs) if r in subset]
                if not idx:
                    continue
                clusters = {"new_ward": [recs[i]["cluster"] for i in idx]}
                for metric, field in (("silent", "silent"), ("coverage", "answered"), ("accuracy", "correct")):
                    cmp_ = S.paired_comparison([recs[i][field] for i in idx], [ref[i][field] for i in idx], clusters,
                                               CI_SEED, self.args.resamples)
                    ci = cmp_.get("delta_ci_new_ward", {})
                    rows.append({
                        "system": name, "leak_filter": leak, "slice_type": slice_type, "slice": value, "metric": metric,
                        "n": cmp_["n"], "status": cmp_["status"], "system_value": cmp_.get("accuracy_a"),
                        "abstain_value": cmp_.get("accuracy_b"), "delta": cmp_.get("delta"),
                        "system_only": cmp_.get("a_right_b_wrong"), "abstain_only": cmp_.get("a_wrong_b_right"),
                        "mcnemar_p": RR._pfmt((cmp_.get("mcnemar") or {}).get("p_value")),
                        "delta_ci_low": ci.get("ci_low"), "delta_ci_high": ci.get("ci_high"),
                        "n_clusters": ci.get("n_clusters"), "ci_status": ci.get("status")})
        return rows

    def verdicts(self, metrics: list[dict], paired: list[dict]) -> list[dict]:
        return V2S.V2Run.verdicts(self, metrics, paired)

    def risk_coverage_rows(self) -> list[dict]:
        """Descriptive sweep of the XWALK / FULL threshold at fixed geometry parameters (not out of fold)."""
        n = len(self.base.rows07)
        rows = []
        main_silent = sum(r["silent"] for r in self.base.cells[(self.base.R.STREET_REV_MAIN, MAIN_LEAK)])
        evs, ges = self.v2.evidence[MAIN_LEAK], self.ges[MAIN_LEAK]
        fp = G.fixed_points()[G.SYS_FULL]
        for family, label in ((G.SYS_XWALK, "XWALK-SCORE tau sweep"), (G.SYS_FULL, "FULL tau sweep (fixed buffer and min length)")):
            for tau in (*G.TAU_X, 0.0):
                params = {"tau": tau} if family == G.SYS_XWALK else {**fp, "tau": tau}
                recs = []
                for i in range(n):
                    ans, reason = G.apply_family(evs[i], ges[i], family, params)
                    recs.append(self.base._score(i, G.to_resolution(family, evs[i], ges[i], ans, reason)))
                answered = sum(r["answered"] for r in recs)
                correct = sum(r["correct"] for r in recs)
                silent = sum(r["silent"] for r in recs)
                rows.append({"curve": label, "tau": tau, "n": n, "answered": answered, "coverage": answered / n,
                             "correct": correct, "silent_errors": silent,
                             "accuracy_answered": (correct / answered) if answered else None,
                             "silent_if_random_abstention_street_rev_main": main_silent * answered / n})
        return rows

    # -- error analysis -------------------------------------------------------------------------------

    def data07_points(self) -> dict:
        pts = {}
        for r in read_rows(REPO / P1_INTERIM / "element_points.csv"):
            if r["source"] == "data07" and r["lon"]:
                pts[r["element_id"]] = (float(r["lon"]), float(r["lat"]))
        return pts

    def cause(self, i: int, answer_key, ref: dict) -> str:
        """Why geometry did not settle row i (reference geometry parameters), by counts on declared checks."""
        ev, ge, gold = self.v2.evidence[MAIN_LEAK][i], self.ges[MAIN_LEAK][i], self.v2.gold_keys[i]
        if gold is None or gold not in {c.key for c in ev.decision.candidates}:
            return "GOLD_NOT_CANDIDATE"
        if not ge.usable:
            return ge.unusable_reason
        if ge.n_lines_any == 0:
            return "NO_STREET_GEOMETRY"
        if ge.totals.get(ref["buffer"], 0.0) <= 0.0:
            return "STREET_NOT_IN_WARD"
        hits = G.touched(ge, ev.decision.candidates, ref["buffer"], ref["min_len"])
        if not hits:
            return "GEOM_NO_CANDIDATE"
        if len(hits) >= 2:
            return "GEOM_MULTI_CANDIDATE_GOLD_TOUCHED" if gold in {c.key for c in hits} else "GEOM_MULTI_CANDIDATE_GOLD_NOT_TOUCHED"
        return "GEOM_ONE_CANDIDATE_IS_GOLD" if hits[0].key == gold else "GEOM_ONE_CANDIDATE_NOT_GOLD"

    def error_rows(self) -> tuple[list[dict], list[dict]]:
        import shapely

        ref = G.fixed_points()[G.SYS_GEOM]
        pts = self.data07_points()
        abst = self.systems[(MAIN_LEAK, V.SYS_ABSTAIN)]["rec"]
        a_err = {i for i, r in enumerate(abst) if r["silent"]}
        full = self.systems[(MAIN_LEAK, G.SYS_FULL)]["rec"]
        idx = sorted(a_err | {i for i, r in enumerate(full) if r["silent"]})
        rows = []
        for i in idx:
            gold = self.v2.gold_keys[i]
            row = self.base.rows07[i]
            p = pts.get(row["ID_Node"])
            in_gold = None
            if p is not None and gold in self.old_poly:
                in_gold = bool(self.old_poly[gold].contains(shapely.Point(*p)))
            ev, ge = self.v2.evidence[MAIN_LEAK][i], self.ges[MAIN_LEAK][i]
            outcome = {}
            for name in (V.SYS_ABSTAIN, G.SYS_GEOM, G.SYS_INDEX_GEOM, G.SYS_XWALK, G.SYS_FULL, G.SYS_XWALK_ARGMAX):
                rec = self.systems[(MAIN_LEAK, name)]["rec"][i]
                outcome[name] = "RIGHT" if rec["correct"] else ("WRONG" if rec["answered"] else "ABSTAIN")
            rows.append({
                "ID_Node": row["ID_Node"], "cluster": self.v2.clusters[i], "hinhthuc": row["HinhThucSapNhap"],
                "in_abstain_errors": i in a_err, "n_candidates": len(ev.decision.candidates),
                "cause_reference_geom": self.cause(i, None, ref),
                "lines_any": ge.n_lines_any, "lines_near": ge.n_lines_near,
                "street_m_in_ward_at_fixed_buffer": round(ge.totals.get(G.fixed_points()[G.SYS_GEOM]["buffer"], 0.0), 1),
                "gold_has_polygon": gold in self.old_poly, "data07_point_in_gold_polygon": in_gold,
                "buildings_in_ward": ge.total_count,
                "gold_building_share": round(ge.counts.get(gold, 0) / ge.total_count, 4) if ge.total_count else None,
                **{f"outcome_{k}": v for k, v in outcome.items()}})
        causes = Counter((r["in_abstain_errors"], r["cause_reference_geom"]) for r in rows if r["in_abstain_errors"])
        cause_rows = [{"scope": "24 silent errors of ABSTAIN (L2)", "cause": c, "rows": v} for (_, c), v in sorted(causes.items())]
        full_err = [r for r in rows if r["outcome_" + G.SYS_FULL] == "WRONG"]
        for c, v in sorted(Counter(r["cause_reference_geom"] for r in full_err).items()):
            cause_rows.append({"scope": "silent errors of FULL (K=5 out of fold, L2)", "cause": c, "rows": v})
        return rows, cause_rows

    def point_in_polygon_rows(self) -> list[dict]:
        """ORACLE diagnostic (uses the OSM point of the element): is the point inside the gold old polygon?"""
        import shapely

        pts = self.data07_points()
        by_cluster: dict[str, Counter] = defaultdict(Counter)
        for i, row in enumerate(self.base.rows07):
            gold = self.v2.gold_keys[i]
            p = pts.get(row["ID_Node"])
            if gold not in self.old_poly:
                state = "GOLD_NO_POLYGON"
            elif p is None:
                state = "NO_POINT"
            else:
                state = "INSIDE" if self.old_poly[gold].contains(shapely.Point(*p)) else "OUTSIDE"
            by_cluster[row["MaPhuongXaMoi"]][state] += 1
            by_cluster["ALL"][state] += 1
        return [{"cluster": c, **{s: v.get(s, 0) for s in ("INSIDE", "OUTSIDE", "GOLD_NO_POLYGON", "NO_POINT")}}
                for c, v in sorted(by_cluster.items())]

    # -- manifest -----------------------------------------------------------------------------------------

    def declared_manifest(self, preflight: dict, repro: dict, gate: dict, stage: str) -> dict:
        sizes = Counter(self.v2.clusters)
        interim_hashes = {p.name: RR.sha256_file(p) for p in sorted(self.interim.glob("*")) if p.is_file()}
        manifest = {
            "stage": stage, "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(), "python": platform.python_version(),
            "rule_versions": {"t2_geo_reverse": G.RULE_VERSION, "t2_reverse_v2": V.RULE_VERSION,
                              "t2_reverse": self.base.R.RULE_VERSION, "t2_lookup": self.base.L.RULE_VERSION},
            "direction": "moi_to_cu (new -> old), oracle segmentation, N2; Data 07 (600 rows, 23 new-ward clusters)",
            "systems_declared": {
                G.SYS_ABSTAIN: "A2 ABSTAIN reference (index only)",
                G.SYS_GEOM: "highway ways of the query street (street_key, OSM state 30/06/2025) clipped to the new ward polygon "
                            "buffered by b; the candidate old ward counts as touched when the clipped street inside "
                            "candidate.buffer(b) is >= min_len metres; exactly one touched candidate answers, else abstain",
                G.SYS_INDEX_GEOM: "ABSTAIN answer kept; otherwise GEOM; ABSTAIN and GEOM answering different units -> abstain",
                G.SYS_XWALK: "share = buildings in (candidate old polygon ∩ new polygon) / buildings in the new ward over "
                             "candidates; answer the top candidate iff share >= tau and no tie",
                G.SYS_FULL: "ABSTAIN answer -> else GEOM -> else XWALK-SCORE",
                G.SYS_XWALK_ARGMAX: "reference: always answers the candidate with most buildings (ties/no buildings -> "
                                    "DEFAULT-MAIN order), to isolate the value of building weights vs DEFAULT-MAIN 0.077",
            },
            "grids": {fam: G.param_grid(fam) for fam in G.FAMILIES}, "fixed_points": G.fixed_points(), "buffers_m": list(G.buffers()),
            "geometry_rules": {
                "street": f"highway in {sorted(G.HIGHWAY_VALUES)} with a name tag whose street_key equals the query street_key; "
                          "last version <= 30/06/2025; element ids of Data 07 and of the OSM diff set are excluded",
                "buildings": "ways with a building tag (not 'no'), last version <= 30/06/2025; the first node is the point; "
                             "Data 07 / OSM diff element ids excluded; relations (multipolygon buildings) ignored",
                "old_polygons": "P1 wide rule (last administrative version <= cutoff, later historic re-tag allowed); "
                                "key = (province, district, ward) of edges.csv by exact name + parent relation at the cutoff, "
                                "else unique ward name; anything else UNRESOLVED",
                "usable_ward": f"new polygon QUALIFIED in P1 and every candidate old polygon present; max overlap among old "
                               f"wards of a district <= {G.OLD_OVERLAP_MAX}; union of candidate old polygons covers >= "
                               f"{G.NEW_COVERAGE_MIN} of the new polygon; pure-merge wards: |sum(old)/new - 1| <= "
                               f"{G.PURE_MERGE_AREA_TOL}; an unusable ward makes the geometry rules abstain (no guess)",
                "unique_candidate": "answered as in A2 (OK_UNIQUE) by every system"},
            "selection": {"folds": {"K_main": K_MAIN, "K_sensitivity": K_SENS, "seed": FOLD_SEED,
                                    "method": "largest-first greedy balancing of whole MaPhuongXaMoi clusters (A7)",
                                    "main_fold_of_cluster": V.assign_cluster_folds(dict(sizes), K_MAIN, FOLD_SEED),
                                    "cluster_sizes": dict(sizes)},
                          "objective": SELECTION_OBJECTIVE, "no_selection_on": "held-out fold; Sprint 3 test (not touched)"},
            "improvement_criterion": IMPROVEMENT_CRITERION,
            "reporting": {"main_filter": MAIN_LEAK, "sensitivity_filters": ["L1", "L3"],
                          "ci": f"cluster bootstrap percentile B={self.args.resamples} seed={CI_SEED}"},
            "feasibility_gate": gate["summary"],
            "version": {"complement_mode": self.complement_mode, "gadm_mode": self.gadm_mode,
                        "version_reason": (VERSION_REASON_V3 if self.gadm_mode else VERSION_REASON if self.complement_mode else None),
                        "complement_rule": ({
                            "rule_version": G.COMPLEMENT_RULE_VERSION, "status": "DECLARED_BEFORE_SCORING",
                            "construction": "exactly one candidate without polygon and all others valid: new ward polygon minus the "
                                            "union of (other candidates ∩ new ward); two or more missing: not built",
                            "valid_iff": {"area_km2_min": G.COMPLEMENT_MIN_AREA_KM2, "share_of_new_min": G.COMPLEMENT_MIN_SHARE_OF_NEW,
                                          "largest_piece_share_min": G.COMPLEMENT_MIN_LARGEST_PIECE,
                                          "present_overlap_inside_ward_max": G.COMPLEMENT_MAX_PRESENT_OVERLAP,
                                          "present_district_overlap_max": G.OLD_OVERLAP_MAX},
                            "flags": "COMPLEMENT on rows of such wards; COMPLEMENT_USED on answers resting on geometry there",
                            "assumption": "the old wards feeding a new ward cover it; measured on wards with complete polygons "
                                          "(t2g_complement_assumption), not assumed",
                            "gate": f"unchanged: >= {G.GATE_MIN_ROW_SHARE} of rows with a usable ward, complement counted"}
                            if self.complement_mode else None)},
            "reproduction_of_report_33_41": repro, "a2_preflight": preflight,
            "input_sha256": {str(p): RR.sha256_file(REPO / p) for p in (RR.DATA07, RR.OSM_OLD_SNAPSHOT, RR.OSM_DIFF_PAIRS, OSM_PBF)},
            "interim_sha256": interim_hashes,
            "interim_streets_buildings_sha256": {p.name: RR.sha256_file(p) for p in sorted(self.base_interim.glob("*"))
                                                  if p.is_file() and p.name in ("streets.csv", "buildings_bbox.npy")},
            "gadm": ({"file": str(GADM_GPKG), "sha256": RR.sha256_file(REPO / GADM_GPKG), "source_note": str(GADM_SOURCE),
                      "layer": "ADM_ADM_3 (11,163 units, year 2022)",
                      "terms": "academic use only, no redistribution; derived polygons only in data/interim; "
                               "data/processed holds counts, unit codes and ID_Node only",
                      "key_match": "NAME_1|NAME_2|TYPE_3 NAME_3 vs edges.csv province|district|ward: exact after NFC and "
                                   "casefold, district type prefix removed, no fuzzy match, no alias, GADM polygons never merged",
                      "boundary_tolerance": {"street_buffers_m": list(G.buffers()),
                                             "coverage_buffer_m": G.GADM_COVERAGE_BUFFER_M,
                                             "complement_present_buffer_m": G.GADM_COVERAGE_BUFFER_M},
                      "independence": "GADM is independent of the OSM tags that produced the Data 07 labels; the NEW ward "
                                      "polygons (P1) and the street geometry are still OSM"} if self.gadm_mode else None),
            "p1_inputs_sha256": {str(p): RR.sha256_file(REPO / p) for p in (P1_INTERIM / "ward_relations.csv",
                                                                           P1_INTERIM / "element_points.csv",
                                                                           P1_RUN / "tables" / "polygon_quality_units.csv")},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
            "build_log": self.log,
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    # -- execute ---------------------------------------------------------------------------------------------

    def execute(self) -> int:
        self.t0 = started = time.time()
        if self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        checks, repro, bad = self.setup_and_reproduce()
        if bad:
            print("PREFLIGHT / REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.step("reproduce", "PASS", checks=len(checks) + len(repro))
        if not self.interim.exists():
            (self.build_interim_gadm if self.gadm_mode else self.build_interim)()
        else:
            self.step("interim", "REUSED", path=str(self.interim.relative_to(REPO)))
        if self.args.build_only:
            return 0
        self.load_geometry()
        gate = self.gate()
        self.step("gate", "PASS" if gate["summary"]["gate_pass"] else "STOP", **{
            k: gate["summary"][k] for k in ("full_poly_all", "full_qualified_all", "gold_poly_all")})
        self.out.mkdir(parents=True)
        gate_tables = {
            "t2g_gate_summary": ([{"metric": k, **(v if isinstance(v, dict) and "rows" in v else {"value": json.dumps(v, ensure_ascii=False)})}
                                  for k, v in gate["summary"].items() if k != "clusters_full_qualified"], None),
            "t2g_gate_clusters": (gate["clusters"], None),
            "t2g_old_polygons": (gate["old_polygon_status"], None),
            "t2g_gold_point_in_polygon": (self.point_in_polygon_rows(), None),
        }
        if self.complement_mode:
            gate_tables["t2g_complement_wards"] = (self.complement_rows() or [{"new_ward_code": "", "status": "NONE_ATTEMPTED"}], None)
            gate_tables["t2g_complement_assumption"] = (self.assumption_rows(), None)
        stage = ("GATE_DIAGNOSTIC_POSTHOC" if self.diag else
                 "DECLARED_BEFORE_SCORING" if gate["summary"]["gate_pass"] else "STOPPED_AT_GATE")
        manifest = self.declared_manifest(checks, repro, gate, stage)
        counts = {}
        for name, (rows, _) in gate_tables.items():
            cols = sorted({k for r in rows for k in r}, key=lambda c: list(rows[0]).index(c) if c in rows[0] else 99)
            counts[name] = RR.write_csv(self.out / "tables" / f"{name}.csv", rows, cols)
        if self.diag or not gate["summary"]["gate_pass"]:
            manifest.update({"stage": stage, "diagnostic_rule": (
                "POST-HOC: a deletion of the relation before 30/06/2025 does not remove it (chosen after the official gate "
                "stopped at 0/600); feasibility counts only, nothing is scored" if self.diag else None), "finished_at": RR.now_iso(),
                             "elapsed_seconds": round(time.time() - started, 1), "rows_out": counts, "max_rss_gb": round(rss_gb(), 2)})
            RR.dump_json(self.out / "run_manifest.json", manifest)
            print("GATE FAILED: feasibility report only.")
            return 0

        self.build_systems()
        metrics = self.metric_rows()
        paired = self.paired_rows()
        verdicts = self.verdicts(metrics, paired)
        curve = self.risk_coverage_rows()
        errors, causes = self.error_rows()
        metric_cols = ["system", "leak_filter", "kind", "k_folds", *RR.METRIC_COLUMNS[2:]]
        paired_cols = ["system", "leak_filter", "slice_type", "slice", "metric", "n", "status", "system_value", "abstain_value",
                       "delta", "system_only", "abstain_only", "mcnemar_p", "delta_ci_low", "delta_ci_high", "n_clusters", "ci_status"]
        fold_rows = [{"k": k, "leak_filter": lk, "cluster": c, "fold": f, "rows": Counter(self.v2.clusters)[c]}
                     for (lk, k), fm in self.fold_maps.items() if lk == MAIN_LEAK for c, f in sorted(fm.items())]
        tables = {
            "t2g_metrics": (metrics, metric_cols),
            "t2g_main": ([r for r in metrics if r["slice_type"] == "ALL"], metric_cols),
            "t2g_paired_vs_abstain": (paired, paired_cols),
            "t2g_verdicts": (verdicts, list(verdicts[0])),
            "t2g_risk_coverage": (curve, list(curve[0])),
            "t2g_selection_log": (self.selection_log, list(self.selection_log[0])),
            "t2g_folds": (fold_rows, list(fold_rows[0])),
            "t2g_error_analysis": (errors, list(errors[0])),
            "t2g_cause_counts": (causes, ["scope", "cause", "rows"]),
            **({"t2g_complement_split": (self.complement_split_rows(), None)} if self.complement_mode else {}),
        }
        counts.update({name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows, cols or list(rows[0])) for name, (rows, cols) in tables.items()})
        n_pred = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for (leak, name), sysd in sorted(self.systems.items()):
                for i, (res, rec) in enumerate(zip(sysd["res"], sysd["rec"])):
                    stream.write(json.dumps({
                        "ID_Node": self.base.rows07[i]["ID_Node"], "system": name, "leak_filter": leak, "k_folds": sysd["k"],
                        "answer": res.answer.cid if res.answer else None, "abstain": res.status != "ANSWER", "reason": res.reason,
                        "correct": rec["correct"], "silent_error": rec["silent"], "flags": res.flags},
                        ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {
            "label": "A8 T2 new->old with street geometry and building crosswalk on Data 07 (OSM labels and OSM polygons share a "
                     "source; see report 42)", "feasibility_gate": gate["summary"], "metrics": metrics,
            "paired_vs_abstain": paired, "verdicts": verdicts})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "max_rss_gb": round(rss_gb(), 2), "rows_out": {"predictions": n_pred, **{f"table:{k}": v for k, v in counts.items()}},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"}})
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done: {n_pred} predictions -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=None, help="default: v1 dir, or the v2 dir with --complement")
    parser.add_argument("--gadm", action="store_true",
                        help="v3: old ward polygons from GADM 4.1 level 3 (implies --complement)")
    parser.add_argument("--complement", action="store_true",
                        help="v2 rule: complement polygon for exactly one missing candidate (declared before scoring)")
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--build-only", action="store_true", help="only build the interim geometry cache")
    parser.add_argument("--diagnostic-ignore-deletions", action="store_true",
                        help="POST-HOC feasibility diagnostic with deletions before the cutoff ignored; never scores")
    args = parser.parse_args(argv)
    if args.out_dir is None:
        args.out_dir = DEFAULT_OUT_V3 if args.gadm else DEFAULT_OUT_V2 if args.complement else DEFAULT_OUT
    return GeoRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
