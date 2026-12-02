"""E1: error analysis of the frozen M2 answers on S4-BIDV (now a development set; docs 46, 48).

WSL:  python -B scripts/143_bidv_error_analysis.py
Reads row-level files from data/interim/sprint05 (gitignored, contain addresses) and writes COUNTS ONLY
(no address, street or ward name) to data/processed/evaluation/sprint05/bidv_error_analysis_20261203_v1/.
Nothing is re-scored and no system or parameter changes: frozen answers are read as they are.

Geometry diagnosis is an approximation: the new-ward polygon is replaced by the union of the candidate old
polygons (v6 GADM polygons), so it explains a row but does not reproduce the frozen STREET layer exactly.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import pandas as pd  # noqa: E402
import shapely  # noqa: E402

from src.evaluation import s5_cv0_gates as C0  # noqa: E402
from src.evaluation import t2_geo_reverse as G  # noqa: E402
from src.evaluation.t2_lookup import T2Table, street_key  # noqa: E402

BASE = REPO / "data/interim/sprint05/s4_bidv"
GAZ = REPO / "data/processed/gazetteer/s3_v2"
POLY = REPO / "data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv"
STREETS = [REPO / "data/interim/osm/s4_bidv_streets_v1/streets.csv", BASE / "streets_h1/streets.csv"]
DEV_CV1 = REPO / "data/interim/sprint05/cv1/answers_without_gold.json"
DEV_GOLD = REPO / "data/interim/sprint05/s1/development_v7/scored_rows.json"
OUT = REPO / "data/processed/evaluation/sprint05/bidv_error_analysis_20261203_v1"
MIN_TOUCH_M = 30.0  # same value as s5_cv0_gates.MIN_TOUCH_M


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def bucket_k(k: int) -> str:
    return "2" if k == 2 else "3" if k == 3 else "4-5" if k <= 5 else "6-8" if k <= 8 else "9+"


def single_key(o):
    """Same rule as s5_cv1.single_key: an answer, or a one-ward set."""
    if o["answered"] and o["key"]:
        return tuple(o["key"])
    return tuple(o["set_keys"][0]) if o["set_size"] == 1 else None


def outcome_class(o):
    if single_key(o):
        return "single"
    return "set" if o["set_size"] >= 2 and not o["answered"] else "none"


class World:
    def __init__(self) -> None:
        self.table = T2Table.load(GAZ)
        self.by_code = defaultdict(list)
        self.old_prov_of_new = defaultdict(set)
        for e in self.table.edges:
            self.by_code[e.new_ward_code].append(e)
            self.old_prov_of_new[e.new_key[0]].add(e.old_key[0])
        ow = read_csv(POLY)
        self.poly = {r.key: (r.status, shapely.from_wkb(bytes.fromhex(r.wkb_hex)) if r.wkb_hex else None)
                     for r in ow.itertuples()}
        self.catalog = defaultdict(list)
        for p in STREETS:
            for r in read_csv(p).itertuples():
                self.catalog[r.street_key].append(shapely.from_wkb(bytes.fromhex(r.wkb_hex)))

    def ward_info(self, code: str) -> dict:
        edges = self.by_code.get(code, [])
        olds = {e.old_entity_id for e in edges}
        districts = {(e.old_key[0], e.old_key[1]) for e in edges}
        prov = edges[0].new_key[0] if edges else ""
        return {"n_old_wards": len(olds), "n_old_districts": len(districts), "new_province": prov,
                "province_merged": len(self.old_prov_of_new.get(prov, ())) > 1 if prov else None,
                "relations": sorted({e.relation for e in edges}), "forms": sorted({e.merge_form for e in edges})}

    def gold_edge(self, code: str, gold) -> dict | None:
        for e in self.by_code.get(code, []):
            if e.old_key == tuple(gold):
                return {"relation": e.relation, "merge_form": e.merge_form}
        return None

    def gold_share(self, code: str, skey: str, gold) -> str:
        """Gold ward's street length (50 m buffer) relative to the longest candidate: '<0.15' / '>=0.15' / 'NA'."""
        cp = {}
        for e in self.by_code.get(code, []):
            rec = self.poly.get("|".join(e.old_key))
            if rec and rec[1] is not None:
                cp[e.old_key] = rec[1]
        lines = self.catalog.get(skey, [])
        if tuple(gold) not in cp or not lines:
            return "NA"
        union = shapely.union_all(list(cp.values()))
        lengths, _, _ = G.street_lengths(lines, union, cp, [50])
        top = max(lengths[50].values(), default=0.0)
        return "NA" if top <= 0 else ("<0.15" if lengths[50][tuple(gold)] / top < 0.15 else ">=0.15")

    def geo_diag(self, code: str, skey: str, gold) -> str:
        """Why street geometry did / did not point to the gold old ward (approximate, see module docstring)."""
        edges = self.by_code.get(code, [])
        keys = list({e.old_key for e in edges})
        cp = {}
        for k in keys:
            rec = self.poly.get("|".join(k))
            if rec and rec[1] is not None:
                cp[k] = rec[1]
        if tuple(gold) not in cp:
            return "GOLD_POLYGON_MISSING"
        lines = self.catalog.get(skey, [])
        if not lines:
            return "STREET_NOT_IN_OSM"
        union = shapely.union_all(list(cp.values()))
        near = [ln for ln in lines if ln.distance(union) < 0.0005]
        if not near:
            return "NO_STREET_LINE_NEAR_WARD"
        lengths, _, _ = G.street_lengths(lines, union, cp, [0, 50])
        g0, g50 = lengths[0].get(tuple(gold), 0.0), lengths[50].get(tuple(gold), 0.0)
        if g0 >= MIN_TOUCH_M:
            return "GOLD_TOUCHED_BY_STREET"
        if g50 >= MIN_TOUCH_M:
            return "GOLD_TOUCHED_ONLY_WITHIN_50M_BUFFER"
        dist_m = shapely.union_all(near).distance(cp[tuple(gold)]) * 111_320
        return "GOLD_NEAR_STREET_UNDER_30M" if dist_m <= 50 else "GOLD_FAR_FROM_STREET"


def main() -> int:
    if OUT.exists():
        raise FileExistsError(OUT)
    W = World()
    scored = load(BASE / "scored_rows_v1.json")
    answers = {a["row_id"]: a for a in load(BASE / "answers_v1/answers_without_gold.json")["rows"]}
    parsed = read_csv(BASE / "prepared_v1/candidates_parsed.csv").set_index("row_id")
    spans = {r["key"]: r for r in (json.loads(x) for x in
             (BASE / "pcrf_spans.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())}
    rows = []
    for s in scored:
        rid = s["row_id"]
        p, a, m2 = parsed.loc[rid], answers[rid], s["outcomes"]["M2"]
        skey = street_key(p.new_street) if p.new_street else ""
        if not skey and rid and ("bidv|" + rid) in spans:
            rec = spans["bidv|" + rid]
            skey = C0.street_key_from_spans(rec["text"], rec["spans"]) or ""
        info = W.ward_info(s["cluster"])
        rows.append(dict(row_id=rid, s=s, m2=m2, base=a["base"], p=p, skey=skey, info=info,
                         street_in_text=bool(p.new_street), cls=outcome_class(m2),
                         correct=single_key(m2) == tuple(s["gold"]),
                         hit=tuple(s["gold"]) in [tuple(k) for k in m2["set_keys"]]))
    result: dict = {"rows": len(rows), "classes": dict(Counter(r["cls"] for r in rows))}

    # 1. silent errors: single answers that are wrong
    single = [r for r in rows if r["cls"] == "single"]
    wrong = [r for r in single if not r["correct"]]
    result["single_answers"] = {"total": len(single), "correct": len(single) - len(wrong), "wrong": len(wrong),
                                "by_source": {k: {"answers": sum(r["m2"]["source"] == k for r in single),
                                                  "wrong": sum(r["m2"]["source"] == k for r in wrong)}
                                              for k in sorted({r["m2"]["source"] for r in single})},
                                "street_layer_by_k": {b: {"answers": sum(bucket_k(r["s"]["k"]) == b for r in single if r["m2"]["source"] == "STREET"),
                                                           "wrong": sum(bucket_k(r["s"]["k"]) == b for r in wrong if r["m2"]["source"] == "STREET")}
                                                      for b in ("2", "3", "4-5", "6-8", "9+")}}
    result["silent_errors"] = []
    for i, r in enumerate(wrong, 1):
        ge = W.gold_edge(r["s"]["cluster"], r["s"]["gold"])
        cands = {e.old_key for e in W.by_code[r["s"]["cluster"]]}
        result["silent_errors"].append({
            "case": f"E{i}", "row_id": r["row_id"], "layer": r["m2"]["source"], "base_layer": r["base"]["source"],
            "h1_or_h2_used": bool(r["s"]["h1"] or r["s"]["h2"]), "new_unit": r["s"]["new_unit"],
            "old_unit": r["s"]["old_unit"], "k": r["s"]["k"], "n_old_wards_merged": r["info"]["n_old_wards"],
            "n_old_districts": r["info"]["n_old_districts"], "gold_edge": ge, "gold_in_candidates": tuple(r["s"]["gold"]) in cands,
            "street_in_new_text": r["street_in_text"], "street_in_old_text": bool(r["p"].old_street),
            "street_ways_in_osm_bucket": ("0" if not W.catalog.get(r["skey"]) else "1-20" if len(W.catalog[r["skey"]]) <= 20
                                          else "21-100" if len(W.catalog[r["skey"]]) <= 100 else ">100"),
            "geo_diagnosis": W.geo_diag(r["s"]["cluster"], r["skey"], r["s"]["gold"]),
            "default_answer_correct": single_key(load_default(r, answers)) == tuple(r["s"]["gold"])})

    # 2. sets that miss the answer
    sets = [r for r in rows if r["cls"] == "set"]
    miss = [r for r in sets if not r["hit"]]
    result["sets"] = {"total": len(sets), "hit": len(sets) - len(miss), "miss": len(miss),
                      "by_source": {k: {"sets": sum(r["m2"]["source"] == k for r in sets),
                                        "miss": sum(r["m2"]["source"] == k for r in miss)}
                                    for k in sorted({r["m2"]["source"] for r in sets})}}
    result["set_misses"] = []
    for i, r in enumerate(miss, 1):
        ge = W.gold_edge(r["s"]["cluster"], r["s"]["gold"])
        result["set_misses"].append({
            "case": f"S{i}", "row_id": r["row_id"], "source": r["m2"]["source"], "set_size": r["m2"]["set_size"],
            "k": r["s"]["k"], "new_unit": r["s"]["new_unit"], "old_unit": r["s"]["old_unit"],
            "street_in_new_text": r["street_in_text"], "h1": bool(r["s"]["h1"]), "h2": bool(r["s"]["h2"]),
            "province_merged": r["info"]["province_merged"], "n_old_districts": r["info"]["n_old_districts"],
            "gold_edge": ge, "geo_diagnosis": W.geo_diag(r["s"]["cluster"], r["skey"], r["s"]["gold"]) if r["skey"] else "NO_STREET_KEY",
            "gold_share_of_longest_50m": W.gold_share(r["s"]["cluster"], r["skey"], r["s"]["gold"]) if r["skey"] else "NA"})

    # 2b. province / ward factor, BIDV (this set) against development (five sources)
    def factor_table(items):
        out = {}
        for name, fn in (("province_merged", lambda r: str(r["info"]["province_merged"])),
                         ("k_bucket", lambda r: bucket_k(r["k"])),
                         ("districts_merged", lambda r: "1" if r["info"]["n_old_districts"] <= 1 else "2+"),
                         ("source", lambda r: r["source"])):
            cnt = defaultdict(lambda: [0, 0])
            for r in items:
                c = cnt[fn(r)]
                c[0] += 1
                c[1] += r["hit"]
            out[name] = {k: {"sets": v[0], "hit": v[1], "hit_rate": round(v[1] / v[0], 4)} for k, v in sorted(cnt.items())}
        return out
    bidv_sets = [dict(info=r["info"], k=r["s"]["k"], source=r["m2"]["source"], hit=r["hit"]) for r in sets]
    gold_dev = {(g["dataset"], g["row_id"]): g for g in load(DEV_GOLD)}
    dev_sets = []
    for d in load(DEV_CV1)["rows"]:
        o = d["final"]
        if outcome_class(o) != "set":
            continue
        g = gold_dev[(d["dataset"], d["row_id"])]
        dev_sets.append(dict(info=W.ward_info(d["cluster"]), k=d["k"], source=o["source"],
                             hit=tuple(g["gold"]) in [tuple(k) for k in o["set_keys"]]))
    result["set_factor_bidv"] = factor_table(bidv_sets)
    result["set_factor_dev_five_sources"] = factor_table(dev_sets)
    result["set_totals"] = {"bidv": [sum(r["hit"] for r in bidv_sets), len(bidv_sets)],
                            "dev": [sum(r["hit"] for r in dev_sets), len(dev_sets)]}
    # set size and narrowing: mean set size / K on misses and hits (descriptive)
    result["set_size_hits_vs_misses_bidv"] = {
        "hit_mean_size": round(sum(r["m2"]["set_size"] for r in sets if r["hit"]) / max(1, len(sets) - len(miss)), 3),
        "miss_mean_size": round(sum(r["m2"]["set_size"] for r in miss) / max(1, len(miss)), 3)}

    # 3 + 4. rejections and rural rows
    none = [r for r in rows if r["cls"] == "none"]

    def reason(r) -> str:
        if not r["skey"]:
            return "R1_NO_STREET_IN_TEXT_NO_SPAN_KEY"
        if not W.catalog.get(r["skey"]):
            return "R2_STREET_NOT_IN_OSM" if r["street_in_text"] else "R3_SPAN_STREET_NOT_IN_OSM"
        edges = W.by_code.get(r["s"]["cluster"], [])
        keys = {e.old_key for e in edges}
        miss_poly = sum(1 for k in keys if W.poly.get("|".join(k), (None, None))[1] is None)
        if miss_poly:
            return "R4_CANDIDATE_POLYGON_MISSING"
        cp = {k: W.poly["|".join(k)][1] for k in keys}
        union = shapely.union_all(list(cp.values()))
        near = [ln for ln in W.catalog[r["skey"]] if ln.distance(union) < 0.0005]
        if not near:
            return "R5_STREET_NAME_ELSEWHERE_NOT_NEAR_WARD"
        return "R6_STREET_NEAR_WARD_BUT_EVIDENCE_NOT_NARROWING"
    result["rejections"] = {"total": len(none), "by_reason": dict(sorted(Counter(reason(r) for r in none).items())),
                            "by_street_in_text": dict(Counter(("street" if r["street_in_text"] else "no_street") for r in none)),
                            "by_old_unit": dict(Counter(r["s"]["old_unit"] for r in none)),
                            "by_new_unit": dict(Counter(r["s"]["new_unit"] for r in none)),
                            "by_k_bucket": dict(sorted(Counter(bucket_k(r["s"]["k"]) for r in none).items())),
                            "h1_attempted_none": sum(answers[r["row_id"]]["h1_attempted"] for r in none)}
    rural = {}
    for unit in ("phường", "thị trấn", "xã"):
        grp = [r for r in rows if r["s"]["old_unit"] == unit]
        n = len(grp)
        rural[unit] = {
            "rows": n, "informative": sum(r["cls"] != "none" for r in grp),
            "single": sum(r["cls"] == "single" for r in grp), "set": sum(r["cls"] == "set" for r in grp),
            "street_in_new_text": sum(r["street_in_text"] for r in grp),
            "street_key_found_in_osm": sum(bool(r["skey"] and W.catalog.get(r["skey"])) for r in grp),
            "mean_k": round(sum(r["s"]["k"] for r in grp) / n, 3) if n else None,
            "k_ge_4": sum(r["s"]["k"] >= 4 for r in grp),
            "districts_merged_ge2": sum(r["info"]["n_old_districts"] >= 2 for r in grp),
            "none_reasons": dict(sorted(Counter(reason(r) for r in grp if r["cls"] == "none").items())),
            "candidate_polygon_missing_rows": sum(
                any(W.poly.get("|".join(e.old_key), (None, None))[1] is None for e in W.by_code[r["s"]["cluster"]]) for r in grp),
            "new_unit": dict(Counter(r["s"]["new_unit"] for r in grp)),
            "old_polygon_basis": dict(Counter(
                (W.poly.get("|".join(tuple(r["s"]["gold"])), ("NA", None))[0]) for r in grp))}
    result["rural_vs_urban"] = rural
    OUT.mkdir(parents=True)
    # drop row ids from nothing else: row ids carry no address; names/streets were never written
    (OUT / "bidv_error_analysis_counts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inputs = {str(p.relative_to(REPO)): sha(p) for p in (BASE / "scored_rows_v1.json", BASE / "answers_v1/answers_without_gold.json",
              BASE / "prepared_v1/candidates_parsed.csv", POLY, DEV_CV1, DEV_GOLD)}
    (OUT / "manifest.json").write_text(json.dumps({"stage": "E1_BIDV_ERROR_ANALYSIS", "input_sha256": inputs,
        "script_sha256": sha(Path(__file__)), "output_sha256": {"bidv_error_analysis_counts.json": sha(OUT / "bidv_error_analysis_counts.json")},
        "note": "counts only; geometry diagnosis approximates the new ward by the union of candidate old polygons"},
        indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


def load_default(r, answers):
    return answers[r["row_id"]]["default_main"]


if __name__ == "__main__":
    raise SystemExit(main())
