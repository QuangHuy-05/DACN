"""Count N10a development anchors without scoring or reading query labels."""
from __future__ import annotations

from collections import defaultdict
import csv
import importlib
import json
from pathlib import Path
import pickle
import re
import sys
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
BUILDER = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
OUT = Path("data/interim/evaluation/n10a_gate_20261115")
DATASETS = ("tb729", "a15", "a19", "a24")


def house_number(value: str) -> int | None:
    """Use the leading house integer, including slash forms, as in B1."""
    match = re.match(r"^\s*(\d+)", value or "")
    return int(match.group(1)) if match else None


def query_fields(row: dict) -> dict:
    """Explicit allowlist prevents a query-label dependency."""
    return {key: row[key] for key in ("dataset", "row_id", "code", "house", "street")}


def build_anchor_index(rows: list[dict]) -> dict:
    from src.evaluation.t2_lookup import street_key
    index = defaultdict(list)
    for row in rows:
        # Labels belong to the anchor role only; they never score a query.
        if not row["scored"] or row["gold_status"] != "RESOLVED":
            continue
        number = house_number(row["house"])
        if not row["code"] or not row["street"] or number is None or row["gold"] is None:
            continue
        index[(row["code"], street_key(row["street"]))].append(
            {**query_fields(row), "number": number, "old_key": row["gold"]})
    return index


def count_query(query: dict, index: dict) -> dict:
    from src.evaluation.t2_external_bank import same_site
    from src.evaluation.t2_lookup import street_key
    query = query_fields(query)
    number = house_number(query["house"])
    candidates = index.get((query["code"], street_key(query["street"])), []) if query["code"] else []
    anchors = [a for a in candidates if number is not None
               and (a["dataset"], a["row_id"]) != (query["dataset"], query["row_id"])
               and a["number"] != number and a["number"] % 2 == number % 2
               and not same_site(SimpleNamespace(**query), SimpleNamespace(**a))]
    lower = [a for a in anchors if a["number"] < number]
    upper = [a for a in anchors if a["number"] > number]
    bracket = bool(lower and upper)
    # Nearest numbers define the bracket. With ties, require one unique old unit
    # across every anchor at either nearest number; do not cherry-pick labels.
    nearest = []
    if bracket:
        low, high = max(a["number"] for a in lower), min(a["number"] for a in upper)
        nearest = [a for a in lower + upper if a["number"] in (low, high)]
    return {"dataset": query["dataset"], "row_id": query["row_id"], "code": query["code"],
            "lower_anchors": len(lower), "upper_anchors": len(upper),
            "bracket": int(bracket),
            "same_old_unit": int(bracket and len({a["old_key"] for a in nearest}) == 1)}


def summarize(rows: list[dict]) -> dict:
    bracketed = [r for r in rows if r["bracket"]]
    same = [r for r in rows if r["same_old_unit"]]
    return {"queries": len(rows), "bracket": len(bracketed), "same_old_unit": len(same),
            "bracket_clusters": len({r["code"] for r in bracketed}),
            "same_old_unit_clusters": len({r["code"] for r in same})}


def load_inputs() -> tuple[dict, dict]:
    runner = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
    check = json.loads((REPO / BUILDER.WORK / "check_a24.json").read_text(encoding="utf-8"))
    if check["status"] != "MATCH":
        raise RuntimeError("A24 reproduction must match first")
    dumps = {}
    for dataset in DATASETS:
        folder = BUILDER.WORK / "v6" if dataset == "a24" else runner.DEV_V6_DIR
        with (REPO / folder / f"dump_{dataset}.pkl").open("rb") as stream:
            dumps[dataset] = pickle.load(stream)
    with (REPO / runner.PLACES_PKL).open("rb") as stream:
        places = pickle.load(stream)
    return dumps, places


def run() -> int:
    target = REPO / OUT
    if target.exists():
        raise FileExistsError(target)
    dumps, places = load_inputs()
    config = dumps["a24"]["frozen"]["systems"]["PRIMARY"]
    pool = [{**row, "dataset": ds} for ds, data in dumps.items() for row in data["rows"]]
    index = build_anchor_index(pool)
    details = []
    for ds, data in dumps.items():
        outcomes = BUILDER.resolve_dump_without_gold(data, config, places)
        if len(outcomes) != len(data["rows"]):
            raise RuntimeError("Resolver output length differs")
        for row, outcome in zip(data["rows"], outcomes):
            if row["scored"] and not outcome["answered"] and row["street"] and house_number(row["house"]) is not None:
                query = {key: row[key] for key in ("row_id", "code", "house", "street")}
                details.append(count_query({"dataset": ds, **query}, index))
    counts = {ds: summarize([r for r in details if r["dataset"] == ds]) for ds in DATASETS}
    counts["pooled"] = summarize(details)
    counts["declared_threshold"] = 30
    counts["status"] = "GATE_PASS" if counts["pooled"]["bracket"] >= 30 else "GATE_FAIL"
    target.mkdir(parents=True)
    with (target / "rows.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("dataset", "row_id", "code", "lower_anchors",
                                                     "upper_anchors", "bracket", "same_old_unit"))
        writer.writeheader()
        writer.writerows(details)
    (target / "counts.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")
    print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
