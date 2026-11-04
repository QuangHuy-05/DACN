"""A14: T2 new -> old systems of A2/A8/A12/A13, frozen on Data 07, scored on the TB729 office table (gold not from OSM).

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.95_run_t2_tb729_external --out-dir data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1

The output directory must not exist.  Order of work (exit code 2 before anything is written when a step fails):
(1) the A13 pipeline on Data 07 is rebuilt (A2 preflight, A8 v3, A12 row by row, axis layers, A13 systems) and the
Data 07 numbers of the transferred systems are checked against ``t2_hn_axis_20261104_v2``; (2) each system's
parameters are chosen ONCE on all 23 Data 07 clusters with the A7/A8 selection objective and frozen; (3) TB729 rows
are parsed (text only, ``src/evaluation/t2_external_tb729.py``), the street geometry of their streets is read from the
OSM file into ``data/interim/osm/tb729_streets_s4_v1/`` (built once, gitignored), and the label-free layers are built;
(4) the declaration is written to ``run_manifest.json`` as ``DECLARED_BEFORE_SCORING``; (5) only then TB729 gold is
read and the frozen systems are scored.  Nothing is tuned on TB729.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import importlib
import json
from pathlib import Path
import platform
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S94 = importlib.import_module("scripts.94_run_t2_hn_axis")
S93, GS, RR = S94.S93, S94.GS, S94.RR

from src.data import osm_boundaries as B  # noqa: E402
from src.evaluation import t2_external_tb729 as X  # noqa: E402
from src.evaluation import t2_geo_combo as C  # noqa: E402
from src.evaluation import t2_geo_reverse as G  # noqa: E402
from src.evaluation import t2_hn_axis as H  # noqa: E402
from src.evaluation import t2_reverse as R  # noqa: E402
from src.evaluation import t2_reverse_v2 as V  # noqa: E402
from src.evaluation.leak_guard import normalize_for_overlap  # noqa: E402
from src.evaluation.t2_lookup import Resolution, street_key  # noqa: E402

DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1")
A13_RUN = Path("data/processed/evaluation/sprint04/t2_hn_axis_20261104_v2")
TB729_DIR = Path("data/interim/annotation/sprint04/tb729_candidates_20261019_v2")
TB729_COLUMNS = ("row_id", "reference_ward_code", "unit_type", "new_address_part", "old_address_part", "has_old_address",
                 "old_gazetteer_check", "multi_location")
STREETS_INTERIM = Path("data/interim/osm/tb729_streets_s4_v1")
SCRIPT_VERSION = "95_run_t2_tb729_external v1"
MAIN_LEAK = "L2-TB"
LEAKS = ("L1-TB", "L2-TB")
CI_SEED = S94.CI_SEED
MAX_SECONDS = 90 * 60
MAX_RSS_GB = 8.0
SOURCE_FILES = ("src/evaluation/t2_external_tb729.py", "scripts/95_run_t2_tb729_external.py", *S94.SOURCE_FILES)

SYS_DEFAULT = "T2-DEFAULT-MAIN"
# (name on TB729, family, kind of rule, Data 07 system whose out-of-fold numbers are the comparison)
TRANSFER = (
    (SYS_DEFAULT, None, "default", None),
    (V.SYS_ABSTAIN, None, "abstain", V.SYS_ABSTAIN),
    (G.SYS_GEOM, G.SYS_GEOM, "a8", G.SYS_GEOM),
    (G.SYS_INDEX_GEOM, G.SYS_INDEX_GEOM, "a8", G.SYS_INDEX_GEOM),
    (C.SYS_CONS, C.SYS_CONS, "a12", C.SYS_CONS),
    (C.SYS_CONS_POINT_HN + H.AXIS_SUFFIX, C.SYS_CONS_POINT_HN, "a12", C.SYS_CONS_POINT_HN + H.AXIS_SUFFIX),
    (C.SYS_VOTE + H.AXIS_SUFFIX, C.SYS_VOTE, "a12", C.SYS_VOTE + H.AXIS_SUFFIX),
    (H.SYS_IG_HN_OVERRIDE, H.SYS_IG_HN_OVERRIDE, "a13", H.SYS_IG_HN_OVERRIDE),
)
SYSTEMS_DECLARED = {
    SYS_DEFAULT: "DEFAULT-MAIN lookup (merge-form priority), always answers: the floor",
    V.SYS_ABSTAIN: "A2 street index with abstention (index from the OSM snapshot, TB729 leak filter)",
    G.SYS_GEOM: "A8 v3 GEOM (street geometry x GADM old polygons), parameters frozen on Data 07",
    G.SYS_INDEX_GEOM: "A8 v3 INDEX+GEOM, parameters frozen on Data 07",
    C.SYS_CONS: "A12 CONSENSUS (LEN-SHARE filter on the index answer), parameters frozen on Data 07",
    C.SYS_CONS_POINT_HN + H.AXIS_SUFFIX: "A12 CONSENSUS+POINT+HN with the A13 street axis, parameters frozen on Data 07",
    C.SYS_VOTE + H.AXIS_SUFFIX: "A12 VOTE with the A13 street axis, parameters frozen on Data 07 (XWALK never votes: "
                                "no building counts are built for TB729; the Data 07 selection uses no XWALK vote)",
    H.SYS_IG_HN_OVERRIDE: "A13 INDEX+GEOM+HN-OVERRIDE, parameters frozen on Data 07",
}
TRANSFER_CRITERION = {
    "status": "DECLARED_BEFORE_SCORING",
    "main_filter": MAIN_LEAK,
    "scored_rows": "TB729 rows whose old part resolves to exactly one old unit (gold RESOLVED); rows without a usable new "
                   "ward in the text stay in the denominator (the system cannot answer them)",
    "per_system": "accuracy when answered on TB729 with its new-ward cluster CI (bootstrap, B as given, seed as A2) vs the "
                  "Data 07 pooled out-of-fold (K=5, L2) accuracy when answered of the same system.  CONSISTENT when the "
                  "Data 07 value is inside the TB729 CI; LOWER_ON_TB729 when the CI is entirely below it; "
                  "HIGHER_ON_TB729 when entirely above; NOT_EVALUABLE when the system answers no TB729 row.  Coverage "
                  "and silent errors are reported, not judged (the two sets differ in street coverage by design).",
    "no_tuning": "parameters are chosen once on all 23 Data 07 clusters (objective of scripts/92) and frozen; TB729 "
                 "gold is read only after the declaration",
    "sensitivity": ["L1-TB filter", "one row per (new ward, new address text): office pairs at one site counted once",
                    "street rows only / village rows only", "phường vs xã"],
}
PARSE_RULE = {
    "status": "DECLARED_BEFORE_SCORING", "rule_version": X.RULE_VERSION, "province": X.PROVINCE,
    "text": "system input = the new part of the TB729 cell only.  New ward = last 'phường|xã|thị trấn <name>' (never "
            "after 'thị'); candidates looked up at N2, as written then with the other tone placement (oà/òa, uỵ/ụy).  "
            "Head before the ward: first comma segment; a leading 'Số N' / 'N' is the house number; the street is the "
            "rest (or the next segment when the rest is empty); lanes (ngõ/ngách/hẻm/kiệt ...) keep the street after "
            "the last 'phố|đường' (or after the lane token) and drop the house number; village / lot heads (thôn, xóm, "
            "đội, tổ dân phố, TDP, tiểu khu, khu, lô, cụm, ấp, bản, làng) have no street.  Gold = last old ward and "
            "last district of the old part, exactly one old unit at N2 (same tone fallback); else unresolved.",
}
LEAK_RULE = {
    "status": "DECLARED_BEFORE_SCORING",
    "L1-TB": "drop OSM snapshot elements whose normalised ChuoiDiaChi equals a TB729 new or old part",
    "L2-TB": "L1-TB, and drop elements whose (house number, street_key) equals the pair of a TB729 new or old part "
             "(the office building itself, as L2 drops the Data 07 element's twins); main filter",
    "applies_to": "the A2 index and the POINT/HN neighbours; street geometry (highway ways) is not filtered",
}


class ExternalRun:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        out = Path(args.out_dir)
        self.out = out if out.is_absolute() else REPO / out
        axis_args = argparse.Namespace(out_dir=REPO / "data/processed/evaluation/sprint04/_never_written_by_a14",
                                       resamples=args.resamples, layers_only=False)
        self.ax = S94.AxisRun(axis_args)
        self.log: list[dict] = []

    def step(self, name: str, status: str, **info) -> None:
        self.ax.step(name, status, **info)
        self.log.append(self.ax.log[-1])
        elapsed, rss = time.time() - self.t0, GS.rss_gb()
        if elapsed > MAX_SECONDS or rss > MAX_RSS_GB:
            raise SystemExit(f"STOP: limit exceeded (elapsed {elapsed:.0f}s, rss {rss:.2f} GiB) at step {name}")

    # -- 1. Data 07 ----------------------------------------------------------------------------------------

    def data07(self) -> dict | None:
        ax = self.ax
        checks, repro, bad = ax.geo.setup_and_reproduce()
        if bad:
            return {"a2": bad}
        ax.geo.load_geometry()
        if not ax.geo.gate()["summary"]["gate_pass"]:
            return {"gate": "A8 v3 gate does not pass"}
        ax.geo.build_systems()
        a8 = ax.reproduce_a8()
        if any(not v["ok"] for v in a8.values()):
            return {"a8": {k: v for k, v in a8.items() if not v["ok"]}}
        ax.build_layers()
        ax.build_systems()
        a12 = ax.reproduce_a12()
        if any(not v["ok"] for v in a12.values()):
            return {"a12": {k: v for k, v in a12.items() if not v["ok"]}}
        ax.a12_systems = ax.systems
        ax.build_axis_layers()
        unchanged = ax.build_all_systems()
        if any(not v["ok"] for v in unchanged.values()):
            return {"unchanged": unchanged}
        stored = {(r["system"], r["leak_filter"]): r for r in S93.read_rows(REPO / A13_RUN / "tables" / "a13_main.csv")}
        a13 = {}
        for _, _, _, ref in TRANSFER:
            if ref is None:
                continue
            row = stored[(ref, "L2")]
            want = (int(row["answered"]), int(row["correct"]), int(row["silent_errors"]))
            got = S93.counts_of(ax.systems[("L2", ref)]["rec"])
            a13[f"a13:{ref}@L2"] = {"expected": list(want), "observed": list(got), "ok": want == got}
        if any(not v["ok"] for v in a13.values()):
            return {"a13": a13}
        self.repro = {"a2_preflight_checks": len(checks), "report_33_41_checks": len(repro), "a8_checks": len(a8),
                      "a12_checks": len(a12), "a13_unchanged_checks": len(unchanged), "a13": a13}
        return None

    def freeze_parameters(self) -> list[dict]:
        """Each family's parameters chosen once on all Data 07 rows (L2), objective of scripts/92."""
        ax = self.ax
        abst = np.array([V.rule_abstain(L.ev)[0] is not None for L in ax.layers["L2"]])
        floor = min(G.COVERAGE_FLOOR, float(abst.mean()))
        n = len(abst)
        self.frozen: dict[str, dict] = {}
        rows = []
        for name, fam, kind, _ in TRANSFER:
            if fam is None:
                continue
            if kind == "a8":
                answered, correct = ax.geo.matrices["L2"][fam]
                grid = G.param_grid(fam)
            elif kind == "a12":
                answered, correct = ax.matrices["L2"][fam]
                grid = C.param_grid(fam)
            else:
                answered, correct = ax.matrices_new["L2"][fam]
                grid = H.param_grid(fam)
            silent = answered & ~correct
            gi = V.choose_operating_point(answered.sum(axis=1), silent.sum(axis=1), n, floor)
            self.frozen[name] = grid[gi]
            rows.append({"system": name, "params": json.dumps(grid[gi], sort_keys=True), "grid_index": gi,
                         "grid_size": len(grid), "data07_in_sample_answered": int(answered[gi].sum()),
                         "data07_in_sample_silent": int(silent[gi].sum()), "coverage_floor": round(floor, 4)})
        return rows

    def data07_reference(self) -> dict:
        """Data 07 pooled out-of-fold (K=5, L2) numbers of each transferred system; DEFAULT-MAIN from the lookup."""
        ax, base = self.ax, self.ax.base
        out = {}
        for name, _, _, ref in TRANSFER:
            if ref is None:
                L = base.L
                recs = [base._score(i, L.resolve_lookup(base.table, L.DEFAULT_MAIN, L.NEW_TO_OLD, "N2", base.fields_new[i]))
                        for i in range(len(base.rows07))]
            else:
                recs = ax.systems[("L2", ref)]["rec"]
            a, c, s = S93.counts_of(recs)
            ci = base.accepted_ci(recs)
            out[name] = {"answered": a, "correct": c, "silent": s, "rows": len(recs),
                         "accepted_accuracy": c / a if a else None,
                         "accepted_ci_low": ci.get("accepted_accuracy_ci_low"),
                         "accepted_ci_high": ci.get("accepted_accuracy_ci_high")}
        return out

    # -- 2. TB729 inputs (no gold) -------------------------------------------------------------------------

    def load_tb729(self) -> None:
        base = self.ax.base
        path = REPO / TB729_DIR / "candidates.csv"
        if not path.exists():
            raise FileNotFoundError(f"{path} missing (TB729 transcription, data/interim only)")
        rows = base.L.read_csv_rows(path, TB729_COLUMNS)
        ids = [r["row_id"] for r in rows]
        if len(set(ids)) != len(ids):
            raise ValueError("row_id is not unique in TB729 candidates")
        self.tb = rows
        self.queries = [X.parse_new(r["new_address_part"]) for r in rows]
        table = base.table
        self.cands, self.ward_used, self.codes = [], [], []
        for q in self.queries:
            cands, reason, ward = X.new_candidates(table, q)
            self.cands.append((tuple(cands), reason))
            self.ward_used.append(ward)
            edges, _ = table.match_new("N2", q.province, ward) if ward else ([], "")
            codes = {e.new_ward_code for e in edges}
            self.codes.append(next(iter(codes)) if len(codes) == 1 else "")
        self.clusters = [r["reference_ward_code"] for r in rows]  # document metadata, used for the bootstrap only
        texts, pairs = X.leak_sets([r["new_address_part"] for r in rows], [r["old_address_part"] for r in rows],
                                   self.queries)
        self.leak_texts, self.leak_pairs = texts, pairs
        self.indexes = {
            "L1-TB": R.build_reverse_street_index(table, base.snapshot, set(), texts, None),
            "L2-TB": R.build_reverse_street_index(table, base.snapshot, set(), texts, pairs),
        }

    def fields(self, i: int) -> dict:
        return {"province": self.queries[i].province, "district": "", "ward": self.ward_used[i]}

    def build_streets(self) -> dict:
        import shapely

        wanted = {street_key(q.street) for q in self.queries if q.street} - {""}
        d = REPO / STREETS_INTERIM
        if not (d / "streets.csv").exists():
            pbf = REPO / GS.OSM_PBF
            d.mkdir(parents=True, exist_ok=False)
            streets, _, _, report = G.read_street_and_building_ways(pbf, wanted, set())
            self.step("tb729_street_pass", "DONE", streets=len(streets))
            node_ids = {int(x) for _, refs in streets.values() for x in refs}
            nodes = B.read_nodes(pbf, node_ids)
            rows, dropped = [], 0
            for wid, (key, refs) in sorted(streets.items()):
                coords = nodes.coords(refs, "old")
                if coords is None or len(coords) < 2:
                    dropped += 1
                    continue
                rows.append({"way_id": wid, "street_key": key, "wkb_hex": shapely.LineString(coords).wkb_hex})
            RR.write_csv(d / "streets.csv", rows, ["way_id", "street_key", "wkb_hex"])
            RR.dump_json(d / "build_report.json", {
                "created_at": RR.now_iso(), "pbf": str(GS.OSM_PBF), "pbf_sha256": RR.sha256_file(pbf),
                "wanted_street_keys": len(wanted), "street_ways": len(rows), "dropped_missing_node": dropped,
                "way_pass": report, "view": "last version <= 2025-06-30 cutoff (as A8)",
                "note": "data/interim is gitignored; geometry never copied to data/processed"})
        info = json.loads((d / "build_report.json").read_text(encoding="utf-8"))
        self.lines: dict[str, list] = defaultdict(list)
        for r in GS.read_rows(d / "streets.csv"):
            self.lines[r["street_key"]].append(shapely.from_wkb(bytes.fromhex(r["wkb_hex"])))
        missing = sorted(wanted - set(self.lines))
        return {**info, "wanted_now": len(wanted), "keys_with_geometry": len(wanted & set(self.lines)),
                "keys_without_geometry": len(missing),
                "interim_sha256": RR.sha256_file(d / "streets.csv"), "wanted_matches_build": info["wanted_street_keys"] == len(wanted)}

    def ward_geometry(self) -> list[dict]:
        """Ward quality for the TB729 new wards (rule of scripts/92 ward_quality, GADM profile, complement allowed)."""
        import shapely

        geo, table = self.ax.geo, self.ax.base.table
        want = {c for c in self.codes if c}
        self.new_poly = {}
        for r in GS.read_rows(REPO / GS.P1_INTERIM / "ward_relations.csv"):
            if r["resolution"] == B.RESOLVED and r["status"] == "BUILT_VALID" and r["code"] in want and r["wkb_hex"]:
                self.new_poly[r["code"]] = shapely.from_wkb(bytes.fromhex(r["wkb_hex"]))
        edges_of_code = defaultdict(list)
        for e in table.edges:
            edges_of_code[e.new_ward_code].append(e)
        cmap = {}
        for code, (cands, reason) in zip(self.codes, self.cands):
            if code and not reason:
                if code in cmap and tuple(c.key for c in cmap[code]) != tuple(c.key for c in cands):
                    raise ValueError(f"rows of {code} disagree on the candidate set")
                cmap.setdefault(code, cands)
        self.cmap, self.wq, self.comp = cmap, {}, {}
        cov_deg = G.GADM_COVERAGE_BUFFER_M / 111_320
        rows = []
        for code, cands in sorted(cmap.items()):
            polys = {c.key: geo.old_poly.get(c.key) for c in cands}
            pure = bool(edges_of_code[code]) and all(e.merge_form == G.PURE_MERGE_FORM for e in edges_of_code[code])
            new_poly = self.new_poly.get(code) if geo.p1_new_quality.get(code) == "QUALIFIED" else None
            q = G.new_ward_quality(new_poly, polys, geo.overlap, pure, cov_deg)
            if q.status == "INCOMPLETE_OLD_POLYGONS":
                key, comp = G.complement_for(new_poly, polys, cov_deg)
                present = max((geo.overlap.get(k, 0.0) for k, g in polys.items() if g is not None), default=0.0)
                if comp.status == G.COMPLEMENT_VALID and present <= G.OLD_OVERLAP_MAX:
                    self.comp[code] = (key, comp)
                    q = G.WardQuality("QUALIFIED_COMPLEMENT", None, None, present, f"complement of {key[2]}")
            self.wq[code] = q
            rows.append({"new_ward_code": code, "rows": self.codes.count(code), "candidates": len(cands),
                         "candidates_with_gadm_polygon": sum(polys[k] is not None for k in polys),
                         "new_polygon_p1_quality": geo.p1_new_quality.get(code, "NO_POLYGON"), "quality": q.status})
        return rows

    def cand_polys(self, code: str) -> dict:
        polys = {c.key: self.ax.geo.old_poly.get(c.key) for c in self.cmap[code]}
        if code in self.comp:
            polys[self.comp[code][0]] = self.comp[code][1].geometry
        return polys

    def build_layers(self) -> dict:
        base = self.ax.base
        coords = {r["element_id"]: (float(r["lon"]), float(r["lat"]))
                  for r in GS.read_rows(REPO / GS.P1_INTERIM / "element_points.csv") if r["source"] == "snapshot" and r["lon"]}
        wanted = {street_key(q.street) for q in self.queries if q.street} - {""}
        geo_cache, ctx_cache, line_cache, loc_cache = {}, {}, {}, {}
        self.layers, self.point_counters = {}, {}
        for leak in LEAKS:
            pairs = self.leak_pairs if leak == "L2-TB" else None
            pts, counters = C.filter_snapshot_points(base.snapshot, coords, wanted, set(), self.leak_texts, pairs)
            self.point_counters[leak] = counters
            by_street = defaultdict(list)
            for p in pts:
                by_street[p.street].append(p)
            out = []
            for i, q in enumerate(self.queries):
                cands, reason = self.cands[i]
                street = street_key(q.street) if q.street else ""
                d = R.decide_reverse(base.table, self.indexes[leak], "N2", self.fields(i), q.house, q.street)
                ev = V.build_evidence(self.indexes[leak], d, q.house, q.street)
                code = self.codes[i]
                if d.reason or len(d.candidates) < 2:
                    ge = G.GeoEvidence(False, "NOT_NEEDED")
                elif self.wq.get(code) is None or self.wq[code].status not in GS.USABLE_STATUSES:
                    ge = G.GeoEvidence(False, "WARD_" + (self.wq[code].status if code in self.wq else "NO_CODE"))
                else:
                    if (code, street) not in geo_cache:
                        lines = self.lines.get(street, []) if street else []
                        lengths, totals, near = G.street_lengths(lines, self.new_poly[code], self.cand_polys(code), G.buffers())
                        comp_key = self.comp[code][0] if code in self.comp else None
                        geo_cache[(code, street)] = G.GeoEvidence(True, "", len(lines), near, lengths, totals, {}, 0, comp_key)
                    ge = geo_cache[(code, street)]
                if C.is_terminal(ev):
                    pe, he = C.PointEvidence("NOT_NEEDED"), C.HNEvidence("NOT_NEEDED")
                elif not ge.usable:
                    pe, he = C.PointEvidence("GEOMETRY_UNUSABLE"), C.HNEvidence("GEOMETRY_UNUSABLE")
                else:
                    if code not in ctx_cache:
                        ctx_cache[code] = C.WardContext.build(self.new_poly[code], self.cand_polys(code))
                    ctx = ctx_cache[code]
                    if (leak, code, street) not in loc_cache:
                        loc_cache[(leak, code, street)] = C.locate_points(by_street.get(street, []), ctx)
                    located = loc_cache[(leak, code, street)]
                    if (code, street) not in line_cache:
                        line_cache[(code, street)] = H.merge_street_line_axis(self.lines.get(street, []) if street else [], ctx)
                    status, line = line_cache[(code, street)]
                    pe = C.point_evidence(located, ev.query)
                    he = C.hn_evidence(ctx, status, line, located, ev.query)
                out.append(C.RowLayers(ev, ge, pe, he, None))
            self.layers[leak] = out
        return self.layer_counts()

    def layer_counts(self) -> list[dict]:
        """Label-free counts of the TB729 inputs and layers (written to the declaration)."""
        rows = []

        def add(scope, name, value):
            rows.append({"scope": scope, "count": name, "value": value})

        for k, v in sorted(Counter(q.kind for q in self.queries).items()):
            add("parse", f"kind={k}", v)
        add("parse", "rows", len(self.queries))
        add("parse", "rows_with_house_number", sum(bool(q.house) for q in self.queries))
        add("parse", "new_ward_matched_after_tone_fallback", sum(w != q.ward for w, q in zip(self.ward_used, self.queries)))
        for k, v in sorted(Counter(reason or "OK" for _, reason in self.cands).items()):
            add("candidates", f"lookup={k}", v)
        add("candidates", "rows_with_2_or_more", sum(len(c) >= 2 for c, r in self.cands if not r))
        add("candidates", "mean_candidates_matched", round(float(np.mean([len(c) for c, r in self.cands if not r])), 3))
        add("candidates", "parsed_code_differs_from_document_code",
            sum(1 for c, d, (_, r) in zip(self.codes, self.clusters, self.cands) if not r and c != d))
        for k, v in sorted(Counter(q.status for q in self.wq.values()).items()):
            add("wards", f"quality={k}", v)
        for leak in LEAKS:
            layers = self.layers[leak]
            add(leak, "index_rows_kept", self.indexes[leak].report["kept"])
            add(leak, "index_dropped_text", self.indexes[leak].report["dropped_text_overlap"])
            add(leak, "index_dropped_pair", self.indexes[leak].report["dropped_pair_overlap"])
            for k, v in sorted(Counter(L.ev.decision.evidence for L in layers).items()):
                add(leak, f"index_evidence={k}", v)
            add(leak, "rows_geometry_usable", sum(L.ge.usable for L in layers))
            add(leak, "rows_street_touches_ward", sum(L.ge.usable and L.ge.totals.get(0, 0) > 0 for L in layers))
            for k, v in sorted(Counter(L.pe.status for L in layers).items()):
                add(leak, f"point={k}", v)
            for k, v in sorted(Counter(C.hn_gate(L.he, 3, 0.6, 50.0) or "PASS" for L in layers).items()):
                add(leak, f"hn_fixed_gate={k}", v)
            for k, v in sorted(self.point_counters[leak].items()):
                add(leak, f"points:{k}", v)
        return rows

    # -- 3. systems on TB729 ------------------------------------------------------------------------------

    def resolve(self, leak: str, i: int, name: str, fam: str | None, kind: str) -> Resolution:
        L = self.layers[leak][i]
        base = self.ax.base
        if kind == "default":
            return base.L.resolve_lookup(base.table, base.L.DEFAULT_MAIN, base.L.NEW_TO_OLD, "N2", self.fields(i))
        if kind == "abstain":
            ans, reason = V.rule_abstain(L.ev)
            return G.to_resolution(name, L.ev, L.ge, ans, reason)
        p = self.frozen[name]
        if kind == "a8":
            ans, reason = G.apply_family(L.ev, L.ge, fam, p)
            return G.to_resolution(name, L.ev, L.ge, ans, reason)
        if kind == "a12":
            ans, reason = C.apply_family(L, fam, p)
            return C.to_resolution(name, L, ans, reason, p)
        ans, reason = H.apply_family(L, fam, p)
        return H.to_resolution(name, L, ans, reason, {**C.FIXED_LAYERS, **p})

    def score(self) -> None:
        base = self.ax.base
        self.gold = [X.parse_old_gold(base.table, r["old_address_part"]) for r in self.tb]  # first read of gold
        self.scored = [i for i, g in enumerate(self.gold) if g.status == "RESOLVED"]
        self.results: dict[tuple, list] = {}
        for leak in LEAKS:
            for name, fam, kind, _ in TRANSFER:
                recs = []
                for i in range(len(self.tb)):
                    res = self.resolve(leak, i, name, fam, kind)
                    g = self.gold[i]
                    rec = {**base.S.score_resolution(res, g.key, ""), "i": i, "cluster": self.clusters[i],
                           "kind": self.queries[i].kind, "unit_type": self.tb[i]["unit_type"], "res": res}
                    recs.append(rec)
                self.results[(leak, name)] = recs

    def summary_rows(self, ref: dict) -> list[dict]:
        S, base = self.ax.base.S, self.ax.base
        dedupe = self.dedupe_rows()
        rows = []
        for (leak, name), recs in self.results.items():
            subsets = {"all scored": [recs[i] for i in self.scored]}
            if leak == MAIN_LEAK:
                subsets.update({
                    "one row per site": [recs[i] for i in self.scored if i in dedupe],
                    "street rows (STREET, STREET_LANE)": [recs[i] for i in self.scored
                                                           if self.queries[i].kind in (X.KIND_STREET, X.KIND_LANE)],
                    "no-street rows (NO_STREET)": [recs[i] for i in self.scored if self.queries[i].kind == X.KIND_NO_STREET],
                    "phường": [recs[i] for i in self.scored if self.tb[i]["unit_type"] == "Phường"],
                    "xã": [recs[i] for i in self.scored if self.tb[i]["unit_type"] == "Xã"]})
            for label, sub in subsets.items():
                if not sub:
                    continue
                cell = S.summarize_cell(sub, True, CI_SEED, self.args.resamples)
                ci = base.accepted_ci(sub)
                a, c, s = sum(r["answered"] for r in sub), sum(r["correct"] for r in sub), sum(r["silent"] for r in sub)
                acc = c / a if a else None
                d07 = ref[name]
                rows.append({
                    "system": name, "leak_filter": leak, "subset": label, "rows": len(sub), "clusters": len({r["cluster"] for r in sub}),
                    "answered": a, "correct": c, "silent_errors": s, "coverage": round(a / len(sub), 4),
                    "accuracy_all_rows": round(c / len(sub), 4),
                    "accuracy_all_rows_ci_low": cell.get("accuracy_ci_low"), "accuracy_all_rows_ci_high": cell.get("accuracy_ci_high"),
                    "accepted_accuracy": round(acc, 4) if acc is not None else None,
                    "accepted_ci_low": ci.get("accepted_accuracy_ci_low"), "accepted_ci_high": ci.get("accepted_accuracy_ci_high"),
                    "clusters_with_answers": ci.get("clusters_with_answers"),
                    "data07_oof_answered": d07["answered"], "data07_oof_silent": d07["silent"],
                    "data07_oof_accepted_accuracy": round(d07["accepted_accuracy"], 4) if d07["accepted_accuracy"] else None,
                    "data07_accepted_ci_low": d07["accepted_ci_low"], "data07_accepted_ci_high": d07["accepted_ci_high"],
                    "transfer_verdict": X.transfer_verdict(d07["accepted_accuracy"], ci.get("accepted_accuracy_ci_low"),
                                                           ci.get("accepted_accuracy_ci_high")) if a else "NOT_EVALUABLE"})
        return rows

    def dedupe_rows(self) -> set[int]:
        keep, seen = set(), set()
        for i in sorted(range(len(self.tb)), key=lambda j: self.tb[j]["row_id"]):
            key = (self.clusters[i], normalize_for_overlap(self.tb[i]["new_address_part"]))
            if key not in seen:
                seen.add(key)
                keep.add(i)
        return keep

    def paired_rows(self) -> list[dict]:
        S = self.ax.base.S
        rows = []
        for leak in LEAKS:
            for name, _, _, _ in TRANSFER:
                for ref in (V.SYS_ABSTAIN, G.SYS_INDEX_GEOM):
                    if ref == name:
                        continue
                    a = [self.results[(leak, name)][i] for i in self.scored]
                    b = [self.results[(leak, ref)][i] for i in self.scored]
                    clusters = {"new_ward": [r["cluster"] for r in a]}
                    for metric, fld in (("silent", "silent"), ("coverage", "answered"), ("accuracy", "correct")):
                        cmp_ = S.paired_comparison([r[fld] for r in a], [r[fld] for r in b], clusters, CI_SEED,
                                                   self.args.resamples)
                        ci = cmp_.get("delta_ci_new_ward", {})
                        rows.append({"system": name, "leak_filter": leak, "reference": ref, "metric": metric,
                                     "n": cmp_["n"], "delta": cmp_.get("delta"), "delta_ci_low": ci.get("ci_low"),
                                     "delta_ci_high": ci.get("ci_high"), "n_clusters": ci.get("n_clusters")})
        return rows

    def gold_rows(self) -> list[dict]:
        cnt = Counter(g.status for g in self.gold)
        out = [{"count": f"gold={k}", "rows": v} for k, v in sorted(cnt.items())]
        out.append({"count": "scored_rows", "rows": len(self.scored)})
        out.append({"count": "scored_clusters", "rows": len({self.clusters[i] for i in self.scored})})
        out.append({"count": "scored_rows_gold_in_candidates",
                    "rows": sum(any(c.key == self.gold[i].key for c in self.cands[i][0]) for i in self.scored)})
        out.append({"count": "scored_rows_without_new_ward_in_text",
                    "rows": sum(self.queries[i].kind == X.KIND_NO_WARD for i in self.scored)})
        out.append({"count": "scored_rows_one_per_site", "rows": len(set(self.scored) & self.dedupe_rows())})
        return out

    def row_table(self) -> list[dict]:
        """One line per TB729 row: ids, codes and outcomes only (no text)."""
        rows = []
        for i, r in enumerate(self.tb):
            out = {"row_id": r["row_id"], "cluster": self.clusters[i], "unit_type": r["unit_type"],
                   "parse_kind": self.queries[i].kind, "has_house_number": bool(self.queries[i].house),
                   "candidates": len(self.cands[i][0]), "lookup": self.cands[i][1] or "OK",
                   "gold_status": self.gold[i].status, "scored": i in self.scored,
                   "geometry_usable": self.layers[MAIN_LEAK][i].ge.usable,
                   "index_evidence": self.layers[MAIN_LEAK][i].ev.decision.evidence,
                   "hn_status": self.layers[MAIN_LEAK][i].he.status}
            for name, _, _, _ in TRANSFER:
                rec = self.results[(MAIN_LEAK, name)][i]
                out[f"outcome:{name}"] = ("RIGHT" if rec["correct"] else "WRONG" if rec["answered"] else "ABSTAIN") \
                    if i in self.scored else "NOT_SCORED"
            rows.append(out)
        return rows

    def error_rows(self) -> list[dict]:
        """Silent errors of each system on the main filter: which layer decided, counts only."""
        rows = []
        for name, _, _, _ in TRANSFER:
            recs = self.results[(MAIN_LEAK, name)]
            cnt = Counter()
            for i in self.scored:
                r = recs[i]
                if r["silent"]:
                    res = r["res"]
                    cnt["silent_errors"] += 1
                    cnt[f"reason={res.reason}"] += 1
                    cnt[f"kind={self.queries[i].kind}"] += 1
            for k, v in sorted(cnt.items()):
                rows.append({"system": name, "count": k, "rows": v})
        return rows

    # -- execute --------------------------------------------------------------------------------------------

    def execute(self) -> int:
        self.t0 = self.ax.t0 = self.ax.geo.t0 = started = time.time()
        if self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        bad = self.data07()
        if bad:
            print("DATA 07 REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2, default=str)[:4000], file=sys.stderr)
            return 2
        self.step("reproduce_data07_a2_a8_a12_a13", "PASS")
        frozen = self.freeze_parameters()
        ref = self.data07_reference()
        self.step("freeze_on_data07", "DONE", systems=len(frozen))
        self.load_tb729()
        streets = self.build_streets()
        wards = self.ward_geometry()
        counts = self.build_layers()
        self.step("tb729_layers", "DONE", rows=len(self.tb), wards=len(wards))
        if self.args.layers_only:
            for r in counts:
                print(r)
            for r in wards:
                print(r)
            print(streets)
            return 0
        self.out.mkdir(parents=True)
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING", "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "package": "A14 (direction 2 of report 44, opening note of this worktree, 04/11/2026); report 46",
            "rule_versions": {"t2_external_tb729": X.RULE_VERSION, "t2_hn_axis": H.RULE_VERSION,
                              "t2_geo_combo": C.RULE_VERSION, "t2_geo_reverse": G.RULE_VERSION,
                              "t2_reverse_v2": V.RULE_VERSION, "t2_reverse": R.RULE_VERSION},
            "systems_declared": SYSTEMS_DECLARED, "frozen_parameters_from_data07": frozen,
            "data07_reference_oof_k5_l2": ref, "transfer_criterion": TRANSFER_CRITERION, "parse_rule": PARSE_RULE,
            "leak_rule": LEAK_RULE, "label_free_counts": counts, "ward_geometry": wards, "street_build": streets,
            "reproduction_data07": self.repro,
            "source_use": "TB729: local_research and annotation APPROVED (decision log v2, owner decision 1 of doc 24); "
                          "addresses stay in data/interim; outputs hold row ids, unit codes and counts",
            "input_sha256": {str(TB729_DIR / "candidates.csv"): RR.sha256_file(REPO / TB729_DIR / "candidates.csv"),
                             str(RR.OSM_OLD_SNAPSHOT): RR.sha256_file(REPO / RR.OSM_OLD_SNAPSHOT),
                             str(GS.P1_INTERIM / "element_points.csv"): RR.sha256_file(REPO / GS.P1_INTERIM / "element_points.csv"),
                             str(GS.P1_INTERIM / "ward_relations.csv"): RR.sha256_file(REPO / GS.P1_INTERIM / "ward_relations.csv"),
                             str(GS.INTERIM_V3 / "old_wards.csv"): RR.sha256_file(REPO / GS.INTERIM_V3 / "old_wards.csv")},
            "a13_run_sha256": {str(A13_RUN / "tables/a13_main.csv"): RR.sha256_file(REPO / A13_RUN / "tables/a13_main.csv")},
            "gadm": {"file": str(GS.GADM_GPKG), "sha256": GS.GADM_EXPECTED_SHA256,
                     "terms": "academic use only, no redistribution; polygons only in data/interim"},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        self.step("declared", "DONE")

        self.score()
        summary = self.summary_rows(ref)
        paired = self.paired_rows()
        self.step("scored", "DONE", scored=len(self.scored))
        tables = {
            "a14_main": [r for r in summary if r["subset"] == "all scored"],
            "a14_subsets": summary,
            "a14_paired": paired,
            "a14_frozen_parameters": frozen,
            "a14_gold": self.gold_rows(),
            "a14_label_free_counts": counts,
            "a14_wards": wards,
            "a14_rows": self.row_table(),
            "a14_error_counts": self.error_rows(),
        }
        n_rows = {name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows,
                                     list(dict.fromkeys(k for r in rows for k in r)) or ["empty"])
                  for name, rows in tables.items()}
        n_pred = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for (leak, name), recs in sorted(self.results.items()):
                for rec in recs:
                    res = rec["res"]
                    item = {"row_id": self.tb[rec["i"]]["row_id"], "system": name, "leak_filter": leak,
                            "answer": res.answer.cid if res.answer else None, "abstain": res.status != "ANSWER",
                            "reason": res.reason, "scored": rec["i"] in self.scored, "correct": rec["correct"],
                            "silent_error": rec["silent"]}
                    if leak == MAIN_LEAK:
                        item["flags"] = res.flags
                    stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {
            "label": "A14 T2 new->old systems frozen on Data 07, scored on TB729 (Hà Nội office table, gold from the "
                     "document's old address, not from OSM); see report 46", "main": tables["a14_main"]})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "max_rss_gb": round(GS.rss_gb(), 2), "build_log": self.log,
            "rows_out": {"predictions": n_pred, **{f"table:{k}": v for k, v in n_rows.items()}},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"}})
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done: {n_pred} predictions -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--layers-only", action="store_true",
                        help="rebuild Data 07, freeze parameters, build the TB729 layers (no gold), print counts, write "
                             "nothing except the street cache in data/interim")
    args = parser.parse_args(argv)
    return ExternalRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
