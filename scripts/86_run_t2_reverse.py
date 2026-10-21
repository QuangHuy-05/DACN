"""A2: T2 new -> old with old-side street evidence and abstention (risk-coverage) on Data 07.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.86_run_t2_reverse --out-dir data/processed/evaluation/sprint04/t2_reverse_20261021_v1

The output directory must not exist (no overwrite).  The preflight first
re-measures the facts of 21/10/2026 (DEFAULT-MAIN / STRICT new -> old, graph
fan-in, WP1 T2-STREET L2) and stops before writing anything on a mismatch.
Systems, leak filters, thresholds and seeds are written to ``run_manifest.json``
before any scoring; no threshold is chosen from Data 07 results.  Gold columns
are read only by the scoring helpers of ``t2_scorer``.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

REPO = Path(__file__).resolve().parents[1]
GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
DATA07 = Path("data/processed/benchmark/07_bidirectional_pairs_verified.csv")
DATA01 = Path("data/processed/benchmark/01_full_address_new_verified.csv")
OSM_LATEST = Path("data/interim/osm/osm_latest_clean.csv")
OSM_OLD_SNAPSHOT = Path("data/interim/osm/osm_old_snapshot_full.csv")
OSM_DIFF_PAIRS = Path("data/processed/osm/osm_real_bidirectional_pairs.csv")
BASELINE_RUN = Path("data/processed/evaluation/sprint04/t2_baseline_20261014_v1")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_reverse_20261021_v2")
SCRIPT_VERSION = "86_run_t2_reverse v2 (review A2: accepted-accuracy CI, MAIN random-abstention reference)"
MAIN_LEVEL = "N2"
MAIN_LEAK = "L2"
CI_SEED = 20261014

DATA07_COLUMNS = ("ID_Node", "DiaChi_Cu", "DiaChi_Moi", "LoaiAnhXa", "QuanHe", "HinhThucSapNhap",
                  "MaPhuongXaMoi", "Nguon")
DATA01_COLUMNS = ("SoNha", "TenDuong", "PhuongXa", "QuanHuyen", "TinhThanh", "ChuoiDiaChi")
OSM_COLUMNS = ("SoNha", "TenDuong", "PhuongXa", "QuanHuyen", "TinhThanh", "ChuoiDiaChi")
DIFF_COLUMNS = ("OSM_Type", "OSM_ID")

SOURCE_FILES = (
    "src/evaluation/t2_reverse.py", "scripts/86_run_t2_reverse.py", "src/evaluation/t2_lookup.py",
    "src/evaluation/t2_scorer.py", "src/evaluation/stats.py", "src/evaluation/leak_guard.py",
    "src/data/administrative_mapping.py", "src/data/administrative_alias.py",
)

# Facts measured by the orchestrator on 21/10/2026 (prompt 17i, block A2); a mismatch stops the run.
EXPECTED = {
    "data07_rows": 600,
    "data07_loai": {"B": 244, "M": 356},
    "data07_codes": 23,
    "default_main_moi_to_cu_correct": 46,
    "default_main_moi_to_cu_accuracy": 0.077,
    "default_main_moi_to_cu_ci": [0.040, 0.224],
    "default_main_moi_to_cu_clusters": 23,
    "default_main_moi_to_cu_silent": 554,
    "strict_moi_to_cu_answered": 0,
    "strict_moi_to_cu_abstain": 600,
    "new_keys_deterministic_pct": 4.1,
    "fan_in_mean": 3.20,
    "wp1_street_l2_main_accuracy": 0.993,
    "wp1_default_main_cu_to_moi_accuracy": 0.965,
    "wp1_street_l1_evidence_rate": 0.890,
    "wp1_street_l2_evidence_rate": 0.421,
    "wp1_street_l2_rows_without_street_in_index": 162,
}

LEAK_FILTERS = {
    "L1": "drop snapshot elements whose OSM id is a Data 07 ID_Node (600) and rows whose normalised ChuoiDiaChi "
          "equals a Data 07 DiaChi_Cu or DiaChi_Moi",
    "L2": "L1 plus drop rows sharing (house number, street_key) with any Data 07 address (as WP1 L2; empty house "
          "number counts as a value) -- MAIN",
    "L3": "L2 plus drop every element of the OSM diff set osm_real_bidirectional_pairs (1,631 ids; Data 07 was "
          "drawn from it, co-edited neighbours) -- sensitivity",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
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


def _pfmt(value) -> str | None:
    """p-values keep three significant digits (fixed 6 decimals would print 0.000000)."""
    return None if value is None else f"{value:.3g}"


def r3(value) -> float | None:
    return None if value is None else round(float(value) + 1e-12, 3)


METRIC_COLUMNS = [
    "system", "leak_filter", "slice_type", "slice", "status", "n", "answered", "correct", "abstain",
    "accuracy", "accuracy_ci_low", "accuracy_ci_high", "n_clusters", "accepted_accuracy", "coverage",
    "silent_errors", "silent_error_rate", "silent_ci_low", "silent_ci_high", "candidate_recall",
    "candidates_mean_matched", "macro_accuracy", "n_units", "largest_unit", "largest_unit_pairs",
    "accuracy_ci_status", "silent_ci_status", "ci_method",
    "accepted_accuracy_ci_low", "accepted_accuracy_ci_high", "accepted_accuracy_ci_status",
    "accepted_accuracy_ci_nonfinite_resamples", "clusters_with_answers",
]


def accepted_ratio(units) -> float:
    """sum(correct) / sum(answered) over resampled rows; NaN when a resample has no answer (counted, dropped)."""
    answered = float(units[:, 1].sum())
    return float(units[:, 0].sum()) / answered if answered else float("nan")


class ReverseRun:
    def __init__(self, args: argparse.Namespace) -> None:
        sys.path.insert(0, str(REPO))
        from src.evaluation import t2_lookup, t2_reverse, t2_scorer

        self.L, self.R, self.S = t2_lookup, t2_reverse, t2_scorer
        self.args = args
        out = Path(args.out_dir)
        self.out = out if out.is_absolute() else REPO / out
        self.preds: list[dict] = []
        self.cells: dict[tuple, list[dict]] = {}
        self.decisions: dict[str, list] = {}

    # -- inputs -----------------------------------------------------------------------

    def load_inputs(self) -> None:
        L, S = self.L, self.S
        self.table = L.T2Table.load(REPO / GAZETTEER_DIR)
        self.rows07 = L.read_csv_rows(REPO / DATA07, DATA07_COLUMNS)
        ids = [r["ID_Node"] for r in self.rows07]
        if len(set(ids)) != len(ids):
            raise ValueError("ID_Node is not unique in Data 07")
        self.old07 = [S.split_address(r["DiaChi_Cu"], "old") for r in self.rows07]
        self.new07 = [S.split_address(r["DiaChi_Moi"], "new") for r in self.rows07]
        self.fields_old = [S.lookup_fields(p) for p in self.old07]
        # System input of the new -> old direction: new ward + province, house number, street (text only).
        self.fields_new = [S.lookup_fields(p) for p in self.new07]
        self.house_street_new = [S.house_and_street(p["head"]) for p in self.new07]
        self.gold07 = [S.build_pair_gold(self.table, r) for r in self.rows07]
        self.snapshot = L.read_csv_rows(REPO / OSM_OLD_SNAPSHOT, self.R.REQUIRED_SNAPSHOT_COLUMNS)
        self.diff_ids = {f"{r['OSM_Type'].strip()}:{r['OSM_ID'].strip()}"
                         for r in L.read_csv_rows(REPO / OSM_DIFF_PAIRS, DIFF_COLUMNS)}

    # -- preflight: reproduce the 21/10 facts --------------------------------------------

    def preflight(self) -> dict:
        from collections import Counter

        L, S, table = self.L, self.S, self.table
        observed: dict = {
            "data07_rows": len(self.rows07),
            "data07_loai": dict(sorted(Counter(r["LoaiAnhXa"] for r in self.rows07).items())),
            "data07_codes": len({r["MaPhuongXaMoi"] for r in self.rows07}),
        }
        recs = {}
        for system in (L.DEFAULT_MAIN, L.STRICT):
            recs[system] = [self._score(i, L.resolve_lookup(table, system, L.NEW_TO_OLD, MAIN_LEVEL, self.fields_new[i]))
                            for i in range(len(self.rows07))]
        main = S.summarize_cell(recs[L.DEFAULT_MAIN], True, CI_SEED, self.args.resamples)
        strict = S.summarize_cell(recs[L.STRICT], False)
        observed.update({
            "default_main_moi_to_cu_correct": main["correct"],
            "default_main_moi_to_cu_accuracy": r3(main["accuracy"]),
            "default_main_moi_to_cu_ci": [r3(main["accuracy_ci_low"]), r3(main["accuracy_ci_high"])],
            "default_main_moi_to_cu_clusters": main["n_clusters"],
            "default_main_moi_to_cu_silent": main["silent_errors"],
            "strict_moi_to_cu_answered": strict["answered"],
            "strict_moi_to_cu_abstain": strict["abstain"],
        })
        graph = L.graph_analysis(table)
        fan_in = graph["fan_in_new_key"]
        n_new = sum(fan_in.values())
        observed["new_keys_deterministic_pct"] = round(100 * fan_in.get("1", fan_in.get(1, 0)) / n_new, 1)
        observed["fan_in_mean"] = round(sum(int(k) * v for k, v in fan_in.items()) / n_new, 2)

        # WP1 E2 (old -> new) rebuilt with the reused functions, L1 and L2 as in scripts/66.
        data01 = L.read_csv_rows(REPO / DATA01, DATA01_COLUMNS)
        osm = L.read_csv_rows(REPO / OSM_LATEST, OSM_COLUMNS)
        exclude_texts = {L.normalize_for_overlap(r["DiaChi_Moi"]) for r in self.rows07}
        pairs = self.data07_pairs()
        wp1 = {"L1": L.build_street_index(table, data01, osm, exclude_texts, None),
               "L2": L.build_street_index(table, data01, osm, exclude_texts, pairs)}
        for leak, index in wp1.items():
            multi = decisive = 0
            for i in range(len(self.rows07)):
                street = S.house_and_street(self.old07[i]["head"])[1]
                res = L.resolve_street(table, index, "main", MAIN_LEVEL, self.fields_old[i], street)
                multi += bool(res.flags.get("multi_candidate"))
                decisive += res.flags.get("evidence") == "decisive"
            observed[f"wp1_street_{leak.lower()}_evidence_rate"] = r3(decisive / multi)
        street_l2 = [self._score_old(i, L.resolve_street(table, wp1["L2"], "main", MAIN_LEVEL, self.fields_old[i],
                                                         S.house_and_street(self.old07[i]["head"])[1]))
                     for i in range(len(self.rows07))]
        default_old = [self._score_old(i, L.resolve_lookup(table, L.DEFAULT_MAIN, L.OLD_TO_NEW, MAIN_LEVEL,
                                                           self.fields_old[i])) for i in range(len(self.rows07))]
        observed["wp1_street_l2_main_accuracy"] = r3(sum(r["correct"] for r in street_l2) / len(street_l2))
        observed["wp1_default_main_cu_to_moi_accuracy"] = r3(sum(r["correct"] for r in default_old) / len(default_old))
        observed["wp1_street_l2_rows_without_street_in_index"] = sum(
            1 for p in self.old07 if not wp1["L2"].wards_for(S.house_and_street(p["head"])[1]))
        self.baseline_recs = recs
        self.baseline_main_summary = main
        checks = {name: {"expected": want, "observed": observed.get(name), "ok": observed.get(name) == want}
                  for name, want in EXPECTED.items()}
        # Cross-check against the stored WP1 table (same numbers, other code path).
        stored = self._stored_wp1_row()
        checks["stored_wp1_default_main_moi_to_cu"] = {
            "expected": [stored.get("correct"), stored.get("silent_errors"), stored.get("accuracy_ci_low"),
                         stored.get("accuracy_ci_high")],
            "observed": [str(main["correct"]), str(main["silent_errors"]), f"{main['accuracy_ci_low']:.6f}",
                         f"{main['accuracy_ci_high']:.6f}"],
        }
        checks["stored_wp1_default_main_moi_to_cu"]["ok"] = (
            checks["stored_wp1_default_main_moi_to_cu"]["expected"] == checks["stored_wp1_default_main_moi_to_cu"]["observed"])
        return checks

    def _stored_wp1_row(self) -> dict:
        path = REPO / BASELINE_RUN / "tables" / "t2_main_oracle_n2.csv"
        for row in self.L.read_csv_rows(path, ("system", "direction", "slice_type", "correct", "silent_errors")):
            if (row["system"] == self.L.DEFAULT_MAIN and row["direction"] == self.L.NEW_TO_OLD
                    and row["slice_type"] == "ALL"):
                return row
        return {}

    def data07_pairs(self) -> set[tuple[str, str]]:
        L, S = self.L, self.S
        pairs = set()
        for parsed in self.old07 + self.new07:
            house, street = S.house_and_street(parsed["head"])
            pairs.add((L.normalize_for_overlap(house), L.street_key(street)))
        return pairs

    # -- scoring helpers (gold side) -----------------------------------------------------

    def _score(self, i: int, res) -> dict:
        gold, row = self.gold07[i], self.rows07[i]
        gold_key = gold.old.key if gold.old else None
        outcome = self.S.score_resolution(res, gold_key, "")
        return {**outcome, "i": i, "cluster": gold.new_cluster, "loai": row["LoaiAnhXa"],
                "hinhthuc": row["HinhThucSapNhap"], "gold_key": gold_key}

    def _score_old(self, i: int, res) -> dict:
        gold, row = self.gold07[i], self.rows07[i]
        gold_key = gold.new.key if gold.new else None
        return {**self.S.score_resolution(res, gold_key, row["MaPhuongXaMoi"]), "cluster": gold.old_cluster}

    # -- manifest ---------------------------------------------------------------------------

    def write_declared_manifest(self, preflight: dict) -> dict:
        R = self.R
        inputs = {str(p): sha256_file(REPO / p) for p in (DATA07, DATA01, OSM_LATEST, OSM_OLD_SNAPSHOT, OSM_DIFF_PAIRS,
                                                           BASELINE_RUN / "tables" / "t2_main_oracle_n2.csv")}
        inputs.update({f"{GAZETTEER_DIR}/{name}": digest for name, digest in self.table.source_hashes.items()})
        manifest = {
            "stage": "declared_before_scoring",
            "script_version": SCRIPT_VERSION,
            "rule_versions": {"t2_lookup": self.L.RULE_VERSION, "t2_reverse": R.RULE_VERSION},
            "created_at": now_iso(),
            "python": platform.python_version(),
            "seeds": {"bootstrap_seed": CI_SEED, "bootstrap_resamples": self.args.resamples,
                      "sampling": "none (full Data 07, no sampling, no selection split)"},
            "direction": "moi_to_cu (new -> old), oracle segmentation, N2",
            "systems": {
                "T2-LOOKUP-STRICT": "WP1 baseline: abstain unless one old candidate",
                "T2-LOOKUP-DEFAULT-MAIN": "WP1 baseline: always pick by merge-form priority then source row",
                R.STREET_REV_MAIN: "street decisive -> that old unit; else DEFAULT-MAIN over the narrowed pool or all "
                                   "candidates; never abstains (analogue of WP1 T2-STREET-*-MAIN)",
                R.STREET_REV_ABSTAIN: "answer only on a unique candidate or when street support falls on exactly one "
                                      "candidate (purity 1, support >= 1); else abstain with warning",
                R.STREET_REV_STRONG: f"as ABSTAIN with support >= {R.STRONG_MIN_SUPPORT} index rows on the answer",
                R.STREET_REV_HN: "as ABSTAIN; when the street leaves >= 2 candidates, answer the old unit of the nearest "
                                 "same-parity house number on the same street (ties -> abstain)",
                R.STREET_REV_SCORE: "risk-coverage curve: answer = plurality of street support (ties DEFAULT-MAIN), "
                                    "no support -> DEFAULT-MAIN at confidence 0; answer iff confidence >= threshold",
            },
            "operating_points_declared": {
                "ABSTAIN": "purity == 1 and support >= 1",
                "STRONG": f"purity == 1 and support >= {R.STRONG_MIN_SUPPORT}",
                "choice": "fixed a priori (domain rule, not tuned); the curve reports every observed threshold",
            },
            "confidence": "tuple (tier, purity, support): tier 2 unique candidate, 1 street support, 0 none; "
                          "purity = support on answer / support on all candidates; lexicographic order",
            "rules": {
                "index_source": str(OSM_OLD_SNAPSHOT) + " (old labels, 30/06/2025); row kept only if (TinhThanh, "
                                "QuanHuyen, PhuongXa) resolves at N2 to exactly one old unit of edges.csv",
                "street_key": "t2_lookup.street_key (normalize_for_overlap, leading 'đường'/'phố' removed)",
                "query": "house number and street of DiaChi_Moi (unchanged between the two versions in Data 07)",
                "house_number": "leading integer; same parity only; nearest distance; ties abstain",
                "leak_filters": LEAK_FILTERS,
                "main_leak_filter": MAIN_LEAK,
                "gold": "old unit of DiaChi_Cu resolved at N2 (t2_scorer.build_pair_gold); abstain = not correct",
                "silent_error": "answered AND wrong AND no warning, over all 600 rows",
                "clusters": "new ward code MaPhuongXaMoi (23); cluster bootstrap percentile",
                "paired": "each system vs DEFAULT-MAIN on the same 600 rows: accuracy and silent-error rate, McNemar "
                          "exact + paired cluster bootstrap",
                "random_abstention_reference": "expected silent errors if the same coverage were reached by abstaining "
                                               "uniformly at random from the full-coverage answer = silent(full) x coverage; "
                                               "three full-coverage bases: DEFAULT-MAIN, SCORE (plurality), "
                                               "T2-STREET-REV-MAIN of the same leak filter (strongest, added in v2)",
                "accepted_accuracy_ci": "v2: cluster bootstrap (new ward, all clusters of the slice) of "
                                        "sum(correct)/sum(answered); resamples without any answer are NaN and dropped "
                                        "(count recorded)",
                "v2_change": "after independent review A2 (reviews/review_a2_20261021.md): only reporting columns added; "
                             "systems, thresholds, filters and seeds unchanged from v1",
            },
            "preflight_checks": preflight,
            "input_sha256": inputs,
            "source_sha256": {p: sha256_file(REPO / p) for p in SOURCE_FILES},
            "rows_in": {"data07": len(self.rows07), "osm_old_snapshot": len(self.snapshot),
                        "osm_diff_ids": len(self.diff_ids)},
        }
        dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    # -- run --------------------------------------------------------------------------------

    def build_indexes(self) -> dict:
        L, R = self.L, self.R
        ids07 = {r["ID_Node"] for r in self.rows07}
        texts = {L.normalize_for_overlap(r["DiaChi_Cu"]) for r in self.rows07} | \
                {L.normalize_for_overlap(r["DiaChi_Moi"]) for r in self.rows07}
        pairs = self.data07_pairs()
        return {
            "L1": R.build_reverse_street_index(self.table, self.snapshot, ids07, texts, None),
            "L2": R.build_reverse_street_index(self.table, self.snapshot, ids07, texts, pairs),
            "L3": R.build_reverse_street_index(self.table, self.snapshot, ids07 | self.diff_ids, texts, pairs),
        }

    def add(self, i: int, system: str, leak: str, res, decision=None) -> None:
        rec = self._score(i, res)
        rec["evidence"] = res.flags.get("evidence")
        self.cells.setdefault((system, leak), []).append(rec)
        house, street = self.house_street_new[i]
        self.preds.append({
            "ID_Node": self.rows07[i]["ID_Node"], "system": system, "leak_filter": leak,
            "input": {**self.fields_new[i], "house": house, "street": street},
            "n_candidates": len(res.candidates), "answer": res.answer.cid if res.answer else None,
            "answer_name": res.answer.display() if res.answer else None, "abstain": res.status != "ANSWER",
            "warning": res.warning, "reason": res.reason, "correct": rec["correct"], "silent_error": rec["silent"],
            "gold_in_candidates": rec["gold_in_candidates"], "flags": res.flags,
            "confidence": list(decision.confidence()) if decision is not None else None,
        })

    def run(self) -> None:
        L, R = self.L, self.R
        n = len(self.rows07)
        for system in (L.STRICT, L.DEFAULT_MAIN):
            for i in range(n):
                self.add(i, system, "NA", L.resolve_lookup(self.table, system, L.NEW_TO_OLD, MAIN_LEVEL, self.fields_new[i]))
        for leak, index in self.indexes.items():
            decisions = []
            for i in range(n):
                house, street = self.house_street_new[i]
                decisions.append(R.decide_reverse(self.table, index, MAIN_LEVEL, self.fields_new[i], house, street))
            self.decisions[leak] = decisions
            for system in (R.STREET_REV_MAIN, R.STREET_REV_ABSTAIN, R.STREET_REV_STRONG, R.STREET_REV_HN):
                for i, d in enumerate(decisions):
                    self.add(i, system, leak, R.apply_reverse_system(system, d), d)

    # -- tables -----------------------------------------------------------------------------

    def metric_rows(self) -> list[dict]:
        S = self.S
        rows = []
        for (system, leak), recs in self.cells.items():
            for slice_type, value, subset in S.slice_defs(recs):
                cell = S.summarize_cell(subset, True, CI_SEED, self.args.resamples)
                cell.update(self.accepted_ci(subset))
                rows.append({"system": system, "leak_filter": leak, "slice_type": slice_type, "slice": value, **cell})
        return rows

    def accepted_ci(self, subset: list[dict]) -> dict:
        """Cluster bootstrap (new ward) of accuracy among answered rows, as a ratio over all clusters of the slice."""
        import numpy as np

        from src.evaluation import stats

        clusters_with_answers = len({r["cluster"] for r in subset if r["answered"]})
        if not subset or not any(r["answered"] for r in subset):
            return {"accepted_accuracy_ci_status": self.S.NO_SUPPORT, "clusters_with_answers": clusters_with_answers}
        units = np.array([[float(r["correct"]), float(r["answered"])] for r in subset])
        ci = stats.cluster_bootstrap_ci(accepted_ratio, units, [r["cluster"] for r in subset], self.args.resamples,
                                        seed=CI_SEED)
        return {"accepted_accuracy_ci_low": ci.get("ci_low"), "accepted_accuracy_ci_high": ci.get("ci_high"),
                "accepted_accuracy_ci_status": ci["status"],
                "accepted_accuracy_ci_nonfinite_resamples": ci.get("n_nonfinite_resamples"),
                "clusters_with_answers": clusters_with_answers}

    def paired_rows(self) -> list[dict]:
        S, L = self.S, self.L
        base = self.cells[(L.DEFAULT_MAIN, "NA")]
        rows = []
        for (system, leak), recs in self.cells.items():
            if system == L.DEFAULT_MAIN:
                continue
            for slice_type, value, subset in S.slice_defs(recs):
                idx = [k for k, r in enumerate(recs) if r in subset]
                if not idx:
                    rows.append({"system": system, "leak_filter": leak, "slice_type": slice_type, "slice": value,
                                 "metric": "accuracy", "n": 0, "status": S.NO_SUPPORT})
                    continue
                clusters = {"new_ward": [recs[k]["cluster"] for k in idx]}
                for metric in ("accuracy", "silent"):
                    field = "correct" if metric == "accuracy" else "silent"
                    cmp_ = S.paired_comparison([recs[k][field] for k in idx], [base[k][field] for k in idx], clusters,
                                               CI_SEED, self.args.resamples)
                    ci = cmp_.get("delta_ci_new_ward", {})
                    rows.append({
                        "system": system, "leak_filter": leak, "slice_type": slice_type, "slice": value,
                        "metric": metric, "n": cmp_["n"], "status": cmp_["status"],
                        "system_value": cmp_.get("accuracy_a"), "default_main_value": cmp_.get("accuracy_b"),
                        "delta": cmp_.get("delta"), "system_only": cmp_.get("a_right_b_wrong"),
                        "default_only": cmp_.get("a_wrong_b_right"),
                        "mcnemar_p": _pfmt((cmp_.get("mcnemar") or {}).get("p_value")),
                        "delta_ci_low": ci.get("ci_low"), "delta_ci_high": ci.get("ci_high"),
                        "n_clusters": ci.get("n_clusters"), "ci_status": ci.get("status"),
                    })
        return rows

    def risk_coverage_rows(self) -> list[dict]:
        R = self.R
        rows = []
        n = len(self.rows07)
        for leak, decisions in self.decisions.items():
            full = [self._score(i, R.apply_reverse_system(R.STREET_REV_SCORE, d, (0, 0.0, 0)))
                    for i, d in enumerate(decisions)]
            silent_full = sum(r["silent"] for r in full)
            thresholds = sorted({d.confidence() for d in decisions if not d.reason}, reverse=True)
            for t in thresholds + [(3, 0.0, 0)]:
                recs = [self._score(i, R.apply_reverse_system(R.STREET_REV_SCORE, d, t)) for i, d in enumerate(decisions)]
                answered = sum(r["answered"] for r in recs)
                correct = sum(r["correct"] for r in recs)
                silent = sum(r["silent"] for r in recs)
                rows.append({
                    "leak_filter": leak, "threshold_tier": t[0], "threshold_purity": t[1], "threshold_support": t[2],
                    "n": n, "answered": answered, "coverage": answered / n, "correct": correct,
                    "accuracy_all": correct / n,
                    "accuracy_answered": (correct / answered) if answered else None,
                    "accuracy_answered_status": "OK" if answered else "NOT_EVALUABLE_NO_SUPPORT",
                    "silent_errors": silent, "silent_error_rate": silent / n,
                    "silent_if_random_abstention_score_full": silent_full * answered / n,
                    "silent_if_random_abstention_default_main": self.default_main_silent * answered / n,
                    # Stronger reference (review A2 Q1): the street system that never abstains, thinned at random.
                    "silent_if_random_abstention_street_rev_main":
                        sum(r["silent"] for r in self.cells[(R.STREET_REV_MAIN, leak)]) * answered / n,
                    "declared_point": self._declared_point(t),
                })
        return rows

    def _declared_point(self, t: tuple) -> str:
        if t == (1, 1.0, 1):
            return "ABSTAIN (purity 1, support >= 1)"
        if t == (1, 1.0, self.R.STRONG_MIN_SUPPORT):
            return f"STRONG (purity 1, support >= {self.R.STRONG_MIN_SUPPORT})"
        if t == (0, 0.0, 0):
            return "full coverage"
        if t[0] == 3:
            return "answer nothing (= STRICT on Data 07)"
        return ""

    def index_rows(self) -> list[dict]:
        S = self.S
        rows = []
        for leak, index in self.indexes.items():
            decisions = self.decisions[leak]
            multi = [i for i, d in enumerate(decisions) if not d.reason and len(d.candidates) > 1]
            with_street = [i for i in range(len(decisions)) if index.has_street(self.house_street_new[i][1])]
            decisive = [i for i in multi if decisions[i].evidence == self.R.EVIDENCE_STREET]
            plurality = [i for i in multi if decisions[i].evidence == self.R.EVIDENCE_PLURALITY]
            house = [i for i in plurality if decisions[i].house_answer is not None]
            # Gold is read here only to diagnose evidence quality (scoring side).
            gold_in_support = sum(1 for i in multi
                                  if self.gold07[i].old and self.gold07[i].old.key in decisions[i].supported)
            rows.append({
                "leak_filter": leak, **{k: v for k, v in index.report.items()},
                "data07_rows": len(decisions), "multi_candidate_rows": len(multi),
                "rows_with_street_in_index": len(with_street),
                "rows_with_support_on_a_candidate": len(decisive) + len(plurality),
                "decisive_rows": len(decisive), "plurality_rows": len(plurality), "house_decisive_rows": len(house),
                "evidence_rate_decisive_over_multi": (len(decisive) / len(multi)) if multi else None,
                "gold_among_supported_candidates": gold_in_support,
            })
        return rows

    # -- execute ----------------------------------------------------------------------------

    def execute(self) -> int:
        started = time.time()
        out = self.out
        if out.exists():
            print(f"REFUSED: {out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        self.load_inputs()
        checks = self.preflight()
        failed = {k: v for k, v in checks.items() if not v["ok"]}
        if failed:
            print("PREFLIGHT MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(failed, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        out.mkdir(parents=True)
        manifest = self.write_declared_manifest(checks)  # systems/thresholds/seeds fixed from here on
        self.indexes = self.build_indexes()
        self.default_main_silent = self.baseline_main_summary["silent_errors"]
        self.run()

        metrics = self.metric_rows()
        paired = self.paired_rows()
        curve = self.risk_coverage_rows()
        index = self.index_rows()
        base = self.cells[(self.L.DEFAULT_MAIN, "NA")]
        ceiling = self.S.unit_constant_ceiling(base, [r["gold_key"] for r in base])
        tables = {
            "t2r_metrics": (metrics, METRIC_COLUMNS),
            "t2r_main": ([r for r in metrics if r["slice_type"] == "ALL"], METRIC_COLUMNS),
            "t2r_paired_vs_default_main": (paired, ["system", "leak_filter", "slice_type", "slice", "metric", "n", "status",
                                                    "system_value", "default_main_value", "delta", "system_only",
                                                    "default_only", "mcnemar_p", "delta_ci_low", "delta_ci_high",
                                                    "n_clusters", "ci_status"]),
            "t2r_risk_coverage": (curve, list(curve[0])),
            "t2r_index": (index, list(index[0])),
        }
        counts = {name: write_csv(out / "tables" / f"{name}.csv", rows, cols) for name, (rows, cols) in tables.items()}
        with (out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for row in self.preds:
                stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
        dump_json(out / "metrics.json", {
            "label": "A2 T2 new->old on Data 07; circular w.r.t. edges.csv (see report 33); main leak filter L2",
            "metrics": metrics, "paired_vs_default_main": paired, "risk_coverage": curve, "index": index,
            "unit_constant_ceiling_moi_to_cu": {
                "value": ceiling, "n": len(base),
                "definition": "best accuracy of any rule returning one fixed old unit per new ward (cluster)"},
        })
        manifest.update({
            "stage": "completed", "finished_at": now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "rows_out": {"predictions": len(self.preds), **{f"table:{k}": v for k, v in counts.items()}},
            "output_sha256": {str(p.relative_to(out)).replace("\\", "/"): sha256_file(p) for p in sorted(out.rglob("*"))
                              if p.is_file() and p.name != "run_manifest.json"},
        })
        dump_json(out / "run_manifest.json", manifest)
        print(f"done: {len(self.preds)} predictions, {len(tables)} tables -> {out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    args = parser.parse_args(argv)
    return ReverseRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
