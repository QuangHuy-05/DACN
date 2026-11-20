"""Count N1 feasibility gates on existing development dumps; never fit a model."""
from __future__ import annotations

from collections import Counter
import csv
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
OUT = REPO / "data/interim/evaluation/n1_gates_20261115"
DATASETS = ("tb729", "a15", "a19", "a24")
FIELDS = ("dataset", "row_id", "cluster", "code", "kind", "house", "street", "province",
          "cands", "lookup_reason", "L", "b1", "head", "default_key", "scored")


def ratio(n, d):
    return n / d if d else None


def unique_top(values, keys):
    """Ties and absent/zero evidence do not select a candidate."""
    best = max((values.get(k, 0) for k in keys), default=0)
    tops = [k for k in keys if values.get(k, 0) == best]
    return tops[0] if best > 0 and len(tops) == 1 else None


def varies(values, keys):
    return len({values.get(k, 0) for k in keys}) > 1


def count_features(keys, support, lengths, measurable, blocked, project, place):
    """No labels: candidate feature vectors from the fixed 50 m layer."""
    confirmed = {k: bool(measurable and lengths.get(k, 0) > 0) for k in keys}
    # The declared share uses summed touched lengths, exactly as X3b (not ge.totals).
    total = sum(lengths.get(k, 0) for k in keys if lengths.get(k, 0) >= 30) if measurable else 0
    share = {k: lengths.get(k, 0) / total if measurable and total > 0 else 0 for k in keys}
    vectors = {
        "share": share,
        "touched": {k: int(measurable and lengths.get(k, 0) >= 30) for k in keys},
        "index_geometry": {k: support.get(k, 0) if confirmed[k] else 0 for k in keys},
        "index_no_geometry": {k: support.get(k, 0) if not confirmed[k] else 0 for k in keys},
        "b1": {k: int(k in blocked) for k in keys},
        "b1_project": {k: int(k in project) for k in keys},
        "place": {k: (1 / len(place) if k in place else 0) for k in keys},
    }
    different = any(support.get(k, 0) > 0 and measurable and not confirmed[k] for k in keys)
    return vectors, different


def count_unlabeled(rows):
    """G1/G2/G5 and the feature decision only accept label-free records."""
    indexed = [r for r in rows if any(r["support"].values())]
    different = sum(r["split_differs"] for r in indexed)
    choice = "73a_row" if indexed and different / len(indexed) < .05 else "73d_candidate"

    def distinguishable(r):
        vectors = dict(r["vectors"])
        if choice == "73a_row":
            measurable = r.get("measurable", r["stratum"] == "street_geometry")
            vectors["index_geometry"] = r["support"] if measurable else {}
            vectors["index_no_geometry"] = {} if measurable else r["support"]
        return any(varies(v, r["keys"]) for v in vectors.values())

    strata = {}
    for stratum in ("street_geometry", "street_no_geometry", "no_street"):
        subset = [r for r in rows if r["stratum"] == stratum]
        n = sum(distinguishable(r) for r in subset)
        strata[stratum] = {"rows": len(subset), "different": n, "rate": ratio(n, len(subset))}
    street = [r for r in rows if r["stratum"] != "no_street"]
    good = sum(distinguishable(r) for r in street)
    disputed, strict = [], []
    for r in rows:
        if not r["set_keys"]:
            continue
        # For a singleton set, distinguish its member from C\S, not from itself.
        signals = [r["vectors"][k] for k in ("index_geometry", "share", "b1", "b1_project", "place")]
        if any(varies(v, r["keys"]) and any(v.get(k, 0) > 0 for k in r["set_keys"]) for v in signals):
            disputed.append(r)
        if any(varies(v, r["set_keys"]) for v in signals):
            strict.append(r)
    clusters = Counter(r["cluster"] for r in rows)
    largest = max(clusters.values(), default=0)
    return {
        "feature_split": {"indexed_rows": len(indexed), "different_rows": different,
                          "rate": ratio(different, len(indexed)),
                          "choice": choice},
        "G1": {"strata": strata, "street_rows": len(street), "different": good,
               "rate": ratio(good, len(street)), "status": "PASS" if street and good / len(street) >= .5 else "FAIL"},
        "G2": {"rows": len(disputed), "clusters": len({r["cluster"] for r in disputed}),
               "set1_rows": sum(len(r["set_keys"]) == 1 for r in disputed),
               "strict_within_set_rows": len(strict), "strict_within_set_clusters": len({r["cluster"] for r in strict}),
               "status": "PASS" if len(disputed) >= 60 and len({r["cluster"] for r in disputed}) >= 10 else "FAIL"},
        "G5": {"rows": len(rows), "clusters": len(clusters), "size_distribution": dict(sorted(Counter(clusters.values()).items())),
               "largest_rows": largest, "largest_fraction": ratio(largest, len(rows)),
               "status": "PASS" if rows and largest / len(rows) <= .05 else "FAIL"},
    }


def declared_selections(row):
    """Exactly the three prerequested G3 splits; no fallback for a tie."""
    keys = row["set_keys"]
    share = row["vectors"]["share"]
    length_top = unique_top(share, keys)
    index_top = unique_top(row["support"], keys)
    agreed = length_top if length_top is not None and share[length_top] >= .7 and length_top == index_top else None
    supported = [k for k in keys if row["vectors"]["index_geometry"].get(k, 0) >= 2]
    b1 = [k for k in keys if row["vectors"]["b1"].get(k, 0) or row["vectors"]["b1_project"].get(k, 0)]
    return (agreed, supported[0] if len(supported) == 1 else None, b1[0] if len(b1) == 1 else None)


def count_labeled(rows, gold):
    """Only G3/G4 access development answers; these are feasibility counts."""
    groups = []
    for i in range(3):
        selected = [(r, declared_selections(r)[i]) for r in rows if len(r["set_keys"]) >= 2]
        selected = [(r, k) for r, k in selected if k is not None]
        correct = sum(k == gold[r["id"]] for r, k in selected)
        groups.append({"split": i + 1, "rows": len(selected), "clusters": len({r["cluster"] for r, _ in selected}),
                       "correct": correct, "top1": ratio(correct, len(selected)),
                       "status": "PASS" if len(selected) >= 30 and correct / len(selected) >= .9 else "FAIL"})
    errors = [r for r in rows if r["answered"] and r["answer_key"] != gold[r["id"]]]
    flagged = [r for r in errors if any(r["risk"].values())]
    return {
        "G3": {"groups": groups, "status": "PASS" if any(g["status"] == "PASS" for g in groups) else "FAIL"},
        "G4": {"single_errors": len(errors), "flagged_errors": len(flagged),
               "clusters": len({r["cluster"] for r in flagged}),
               "by_sign": {k: sum(r["risk"][k] for r in errors) for k in ("index_no_geometry", "b1_project", "place_ambiguous", "polygon_name")},
               "status": "PASS" if len(flagged) >= 10 and len({r["cluster"] for r in flagged}) >= 10 else "FAIL"},
    }


def provenance(path):
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"key", "basis", "cause", "resolution", "status"}.issubset(reader.fieldnames or []):
            return {}
        return {tuple(r["key"].split("|")): {"basis": r["basis"], "at_risk": r["cause"] == "AT_RISK"}
                for r in reader if r["key"] and r["basis"] and r["resolution"] == "RESOLVED" and r["status"] == "BUILT_VALID"}


def name_basis(basis):
    return basis.startswith(("X6_CANON_", "X6_TYPEFREE", "X6_NUMERAL_"))


def collect(data, config, place_data, origins):
    """Strip label fields before invoking the existing resolver or deriving features."""
    builder = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    import shapely
    safe = {"rows": [{k: r[k] for k in FIELDS} for r in data["rows"]], "geo": data["geo"]}
    outcomes = builder.resolve_dump_without_gold(safe, config, place_data)
    features = [f for f in place_data["features"] if s110.D.usable_place_name(f["bare"])]
    tree = shapely.STRtree([f["geom"] for f in features])
    result, polygon_counts, unique_polygons = [], Counter(), {}
    for row, outcome in zip(safe["rows"], outcomes):
        if not row["scored"] or len(row["cands"]) < 2:
            continue
        if not row["code"]:
            raise ValueError("Missing new-ward code; cannot silently invent a cluster")
        keys = tuple(c.key for c in row["cands"])
        geo = safe["geo"].get(row["code"], {})
        for k in keys:
            if geo.get("cands", {}).get(k) is not None:
                origin = origins.get(k)
                polygon_counts["available" if origin else "missing"] += 1
                unique_polygons[k] = origin
                if origin:
                    polygon_counts["basis:" + origin["basis"]] += 1
                    polygon_counts["at_risk"] += origin["at_risk"]
        names = {c.key: s110.B1_PREFIX.sub("", c.key[2]) for c in row["cands"]}
        # Per-candidate matching retains ambiguous multi-name hits without resolving them by labels.
        plain = {k for k, n in names.items() if s110.BG.guarded_name_in_text(row["head"], {k: n}, s110.BG.MODE_PLAIN) == k}
        blocked = {k for k, n in names.items() if s110.BG.guarded_name_in_text(row["head"], {k: n}, s110.BG.MODE_BLOCK) == k}
        place, kinds = (), set()
        polygon = geo.get("new")
        if polygon is not None:
            nearby = [features[j] for j in tree.query(polygon.buffer(s110.D.NEAR_NEW_WARD_DEG), predicate="intersects")]
            matches = s110.D.match_places(row["head"], nearby)
            polys = {k: p for k, p in geo.get("cands", {}).items() if p is not None and k in keys}
            located = [s110.D.locate_feature(f["geom"], polys) for f in matches]
            _, place = s110.D.combine_locations(located)
            kinds = {f["kind"] for f, (status, ks) in zip(matches, located) if status in ("SINGLE", "SET") and ks}
        measurable = s110.C.geometry_measurable(row["L"].ge, 50)
        vectors, differs = count_features(keys, row["L"].ev.support, row["L"].ge.lengths.get(50, {}),
                                          measurable, blocked, plain - blocked, place)
        result.append({"id": (row["dataset"], row["row_id"]), "cluster": row["code"], "keys": keys,
                       "measurable": measurable,
                       "stratum": "no_street" if not row["street"] else ("street_geometry" if measurable else "street_no_geometry"),
                       "vectors": vectors, "support": {k: row["L"].ev.support.get(k, 0) for k in keys},
                       "split_differs": differs, "set_keys": outcome["set_keys"],
                       "answered": outcome["answered"], "answer_key": outcome["key"],
                       "risk": {"index_no_geometry": any(vectors["index_no_geometry"].values()),
                                "b1_project": bool(plain - blocked),
                                "place_ambiguous": bool(kinds & {"quarter", "suburb", "residential", "landuse=residential"}),
                                "polygon_name": any(name_basis(origins.get(k, {}).get("basis", "")) for k in keys)}})
    return result, polygon_counts, unique_polygons


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    if (OUT / "counts.json").exists():
        raise FileExistsError(OUT / "counts.json")
    builder = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
    s110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    paths = {d: REPO / (builder.WORK / "v6" if d == "a24" else s110.DEV_V6_DIR) / f"dump_{d}.pkl" for d in DATASETS}
    origin_path = REPO / "data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv"
    inputs = list(paths.values()) + [REPO / s110.PLACES_PKL, REPO / builder.RUN_MANIFEST]
    if origin_path.is_file():
        inputs.append(origin_path)
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(path)
    hashes = {str(p.relative_to(REPO)): sha256(p) for p in inputs}
    config = json.loads((REPO / builder.RUN_MANIFEST).read_text(encoding="utf-8"))["dev_frozen"]["systems"]["PRIMARY"]
    # Selection receipts contain old correctness counts; the resolver needs parameters only.
    config = {k: v for k, v in config.items() if k != "vote_axis_selection"}
    with (REPO / s110.PLACES_PKL).open("rb") as stream:
        places = pickle.load(stream)
    origins = provenance(origin_path)
    all_rows, gold, source_counts, polygons, unique_polygons = [], {}, {}, Counter(), {}
    dumps = {}
    for dataset, path in paths.items():
        with path.open("rb") as stream:
            data = pickle.load(stream)
        rows, pc, up = collect(data, config, places, origins)
        source_counts[dataset] = {"main_rows": sum(r["scored"] for r in data["rows"]), "eligible_rows": len(rows)}
        all_rows.extend(rows)
        polygons.update(pc)
        unique_polygons.update(up)
        dumps[dataset] = data
    counts = count_unlabeled(all_rows)
    available, missing = polygons["available"], polygons["missing"]
    counts["G6"] = {"candidate_occurrences_with_polygon": available + missing, "available": available,
                    "missing": missing, "rate": ratio(available, available + missing),
                    "unique_with_polygon": len(unique_polygons), "unique_available": sum(v is not None for v in unique_polygons.values()),
                    "basis_counts": dict(sorted(polygons.items())),
                    "status": "NOT_AVAILABLE" if not origins else ("PASS" if available + missing and available / (available + missing) >= .95 else "FAIL")}
    # The only explicit answer read occurs after every label-free count is complete.
    for dataset, data in dumps.items():
        gold.update({(dataset, r["row_id"]): r["gold"] for r in data["rows"] if r["scored"] and len(r["cands"]) >= 2})
    counts.update(count_labeled(all_rows, gold))
    stop = any(counts[g]["status"] != "PASS" for g in ("G1", "G2", "G4", "G5"))
    counts["conclusion"] = "STOP" if stop else ("FULL" if counts["G3"]["status"] == "PASS" else "SETS_CALIBRATION_ONLY")
    counts["sources"] = source_counts
    counts["config"] = config
    counts["input_sha256"] = hashes
    counts["label_access"] = {"G1_G2_G5_G6": "No answer fields accessed; pickle containers also carry labels, removed by explicit projection.",
                              "G3_G4": "Reused development answers; feasibility only."}
    counts["scope"] = "Main scored rows with |C| >= 2; cluster = new ward code pooled across sources."
    if len({r["id"] for r in all_rows}) != len(all_rows):
        raise ValueError("Duplicate dataset/row identifiers")
    if any(sha256(p) != hashes[str(p.relative_to(REPO))] for p in inputs):
        raise RuntimeError("An input changed during counting")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
