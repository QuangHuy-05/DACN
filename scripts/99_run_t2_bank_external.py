"""A15: the frozen A14 systems scored once on bank-branch address notices (declaration: docs/sprints/sprint_04/48).

Two stages, in the declared order (report 48, section 6):

    # stage 2: systems on the new part only, no gold read; writes the blind check list to data/interim
    python -m scripts.99_run_t2_bank_external --answers-only
    # stage 4: after the owner's blind gold check (result CSV in the bank folder), score once
    python -m scripts.99_run_t2_bank_external --out-dir data/processed/evaluation/sprint04/t2_bank_external_20261104_v1

Everything of A14 is reused: the Data 07 rebuild and check against A13, the parameters frozen once on Data 07, the
layers (A2 index, A8 geometry, A12 points, A13 axis) and the resolution of each system.  Only the input loader
(``src/evaluation/t2_external_bank.py``), the gold, the declared data filters and the transfer test (two-sample
cluster bootstrap of A14b) are new.  The street geometry of the bank streets is read once from the OSM file into
``data/interim/osm/bank_streets_s4_v1/`` (gitignored).
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import importlib
import json
from pathlib import Path
import platform
import random
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S95 = importlib.import_module("scripts.95_run_t2_tb729_external")
S97 = importlib.import_module("scripts.97_run_t2_tb729_posthoc")
RR, GS, X, V, G = S95.RR, S95.GS, S95.X, S95.V, S95.G

from src.evaluation import t2_external_bank as K  # noqa: E402
from src.evaluation import t2_transfer_posthoc as P  # noqa: E402
from src.evaluation.leak_guard import normalize_for_overlap  # noqa: E402

BANK_DIR = Path("data/interim/annotation/sprint04/bank_branches_s4_v1")
CHECK_ROWS = BANK_DIR / "check_rows.csv"
CHECK_RESULT = BANK_DIR / "bank_gold_check_result.csv"
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_bank_external_20261104_v1")
STREETS_INTERIM = Path("data/interim/osm/bank_streets_s4_v1")
DECLARATION = "docs/sprints/sprint_04/48_a15_bank_external_declaration.md"
SCRIPT_VERSION = "99_run_t2_bank_external v1"
CHECK_SEED = 20261104
CHECK_RANDOM = 20
POWER_MIN_ANSWERED = 150
MAIN_LEAK, LEAKS, CI_SEED = S95.MAIN_LEAK, S95.LEAKS, S95.CI_SEED
SOURCE_FILES = ("src/evaluation/t2_external_bank.py", "src/evaluation/t2_transfer_posthoc.py",
                "scripts/99_run_t2_bank_external.py", "scripts/98_extract_bank_appendices.py", *S95.SOURCE_FILES)

FILTER_RULE = {
    "status": "DECLARED_BEFORE_SCORING (report 48, section 4)",
    "order": ["gold RESOLVED (exactly one old unit at N2)", "SAME_SITE (house number and street equal, old vs new)",
              "new ward found in the table", "gold among the candidates of the new ward (else NEW_WARD_INCONSISTENT)",
              "main set: >= 2 candidates", "main set: one row per site (new ward, house, street), first row_id kept"],
}


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class BankRun(S95.ExternalRun):
    """A14 pipeline with the bank input, gold and filters."""

    def load_tb729(self) -> None:  # name kept: the A14 pipeline calls it
        base = self.ax.base
        rows = read_rows(REPO / BANK_DIR / "candidates.csv")
        for col in ("row_id", "source", "old_text", "new_text"):
            if col not in rows[0]:
                raise ValueError(f"candidates.csv: missing column {col}")
        if len({r["row_id"] for r in rows}) != len(rows):
            raise ValueError("row_id is not unique in the bank candidates")
        self.tb = rows
        parsed_new = [K.new_query(r["new_text"]) for r in rows]
        self.queries = [q for q, _ in parsed_new]
        self.parsed_new = [p for _, p in parsed_new]
        table = base.table
        self.cands, self.ward_used, self.codes = [], [], []
        for q in self.queries:
            cands, reason, ward = X.new_candidates(table, q) if q.ward else ([], "NO_WARD", "")
            self.cands.append((tuple(cands), reason))
            self.ward_used.append(ward)
            edges, _ = table.match_new("N2", q.province, ward) if ward else ([], "")
            codes = {e.new_ward_code for e in edges}
            self.codes.append(next(iter(codes)) if len(codes) == 1 else "")
        self.clusters = [c or f"NO_CODE:{r['row_id']}" for c, r in zip(self.codes, rows)]
        for r, q in zip(rows, self.queries):
            r["unit_type"] = q.ward.split(" ")[0] if q.ward else ""
        # leak sets from the new part and the old part (texts and house-street pairs); old parsing reads no gold label
        parsed_old = [K.parse_address(r["old_text"], old=True) for r in rows]
        texts, pairs = K.leak_sets([r["new_text"] for r in rows], [r["old_text"] for r in rows],
                                   self.parsed_new + parsed_old)
        self.leak_texts, self.leak_pairs = texts, pairs
        self.indexes = {
            "L1-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, None),
            "L2-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, pairs),
        }

    def answers_without_gold(self) -> dict[str, list[bool]]:
        """answered[system][i] on the main leak filter, before any gold is read."""
        out = {}
        for name, fam, kind, _ in S95.TRANSFER:
            out[name] = [self.resolve(MAIN_LEAK, i, name, fam, kind).status == "ANSWER" for i in range(len(self.tb))]
        return out

    def check_list(self, answered: dict[str, list[bool]]) -> list[dict]:
        abstainers = [n for n, _, kind, _ in S95.TRANSFER if kind != "default"]
        hit = [i for i in range(len(self.tb)) if any(answered[n][i] for n in abstainers)]
        rest = [i for i in range(len(self.tb)) if i not in set(hit)]
        rng = random.Random(CHECK_SEED)
        extra = sorted(rng.sample(rest, min(CHECK_RANDOM, len(rest))))
        rows = [{"row_id": self.tb[i]["row_id"], "why": "ANSWERED_BY_A_SYSTEM"} for i in hit]
        rows += [{"row_id": self.tb[i]["row_id"], "why": "RANDOM_OTHER"} for i in extra]
        return sorted(rows, key=lambda r: r["row_id"])

    # -- gold and filters (read after the declaration) ----------------------------------------------------------

    def score(self) -> None:
        base = self.ax.base
        self.gold, self.parsed_old = [], []
        for r in self.tb:  # first read of gold
            g, p = K.parse_old_gold(base.table, r["old_text"])
            self.gold.append(g)
            self.parsed_old.append(p)
        self.filter_status = []
        for i in range(len(self.tb)):
            g, (cands, reason) = self.gold[i], self.cands[i]
            if g.status != "RESOLVED":
                s = f"GOLD_{g.status}"
            elif not K.same_site(self.parsed_old[i], self.parsed_new[i]):
                s = "ADDRESS_CHANGED"
            elif reason:
                s = "NO_NEW_WARD"
            elif not any(c.key == g.key for c in cands):
                s = "NEW_WARD_INCONSISTENT"
            elif len(cands) < 2:
                s = "SINGLE_CANDIDATE"
            else:
                s = "MAIN"
            self.filter_status.append(s)
        dedupe = self.dedupe_rows()
        self.pool_all = [i for i, s in enumerate(self.filter_status) if s in ("MAIN", "SINGLE_CANDIDATE")]
        self.pool_dup = [i for i, s in enumerate(self.filter_status) if s == "MAIN"]
        self.scored = [i for i in self.pool_dup if i in dedupe]
        self.results = {}
        for leak in LEAKS:
            for name, fam, kind, _ in S95.TRANSFER:
                recs = []
                for i in range(len(self.tb)):
                    res = self.resolve(leak, i, name, fam, kind)
                    rec = {**base.S.score_resolution(res, self.gold[i].key, ""), "i": i, "cluster": self.clusters[i],
                           "kind": self.queries[i].kind, "unit_type": self.tb[i]["unit_type"], "res": res}
                    recs.append(rec)
                self.results[(leak, name)] = recs

    def dedupe_rows(self) -> set[int]:
        keep, seen = set(), set()
        for i in sorted(range(len(self.tb)), key=lambda j: self.tb[j]["row_id"]):
            p = self.parsed_new[i]
            key = (self.clusters[i], K.house_key(p.house), K.street_cmp_key(p.street),
                   "" if p.street else normalize_for_overlap(self.tb[i]["new_text"]))
            if key not in seen:
                seen.add(key)
                keep.add(i)
        return keep

    def summary_rows(self, ref: dict) -> list[dict]:
        S, base = self.ax.base.S, self.ax.base
        d07_clusters = {r["ID_Node"]: r["MaPhuongXaMoi"] for r in S97.read_csv(REPO / S97.DATA07)}
        d07 = S97.load_data07(d07_clusters)
        rows = []
        for (leak, name), recs in self.results.items():
            subsets = {"main": [recs[i] for i in self.scored]}
            if leak == MAIN_LEAK:
                provinces = Counter(self.queries[i].province for i in self.scored)
                subsets.update({
                    "all rows incl. single candidate": [recs[i] for i in self.pool_all],
                    "duplicate sites kept": [recs[i] for i in self.pool_dup],
                    "source S1 Techcombank": [recs[i] for i in self.scored if self.tb[i]["source"] == "S1_TECHCOMBANK"],
                    "source S2 VIB": [recs[i] for i in self.scored if self.tb[i]["source"] == "S2_VIB"],
                    **{f"province {p}": [recs[i] for i in self.scored if self.queries[i].province == p]
                       for p, n in sorted(provinces.items()) if n >= 30}})
            for label, sub in subsets.items():
                if not sub:
                    continue
                ci = base.accepted_ci(sub)
                a, c, s = sum(r["answered"] for r in sub), sum(r["correct"] for r in sub), sum(r["silent"] for r in sub)
                acc = c / a if a else None
                row = {"system": name, "leak_filter": leak, "subset": label, "rows": len(sub),
                       "clusters": len({r["cluster"] for r in sub}), "answered": a, "correct": c, "silent_errors": s,
                       "coverage": round(a / len(sub), 4), "accepted_accuracy": round(acc, 4) if acc is not None else None,
                       "accepted_ci_low": ci.get("accepted_accuracy_ci_low"),
                       "accepted_ci_high": ci.get("accepted_accuracy_ci_high"),
                       "clusters_with_answers": ci.get("clusters_with_answers")}
                ref_row = ref[name]
                row.update({"data07_oof_answered": ref_row["answered"], "data07_oof_silent": ref_row["silent"],
                            "data07_oof_accepted_accuracy": round(ref_row["accepted_accuracy"], 4)
                            if ref_row["accepted_accuracy"] else None,
                            "a14_one_sided_verdict": X.transfer_verdict(ref_row["accepted_accuracy"],
                                                                        ci.get("accepted_accuracy_ci_low"),
                                                                        ci.get("accepted_accuracy_ci_high"))
                            if a else "NOT_EVALUABLE"})
                if name in d07:  # two-sample test of A14b (DEFAULT-MAIN has no out-of-fold Data 07 rows)
                    ua, ca = S97.units_of(d07[name], d07_clusters)
                    import numpy as np
                    ub = np.array([[float(r["correct"]), float(r["answered"])] for r in sub]).reshape(-1, 2)
                    cb = [r["cluster"] for r in sub]
                    res = P.two_sample_cluster_delta(ua, ca, ub, cb, self.args.resamples, seed=CI_SEED)
                    verdict = P.two_sided_verdict(res["ci_low"], res["ci_high"]).replace("TB729", "A15")
                    row.update({"delta_data07_minus_a15": None if res["estimate"] is None else round(res["estimate"], 4),
                                "delta_ci_low": None if res["ci_low"] is None else round(res["ci_low"], 4),
                                "delta_ci_high": None if res["ci_high"] is None else round(res["ci_high"], 4),
                                "two_sided_verdict": verdict,
                                "power_flag": "UNDERPOWERED" if a < POWER_MIN_ANSWERED else ""})
                rows.append(row)
        return rows

    def gold_rows(self) -> list[dict]:
        out = [{"count": f"gold={k}", "rows": v} for k, v in sorted(Counter(g.status for g in self.gold).items())]
        out += [{"count": f"filter={k}", "rows": v} for k, v in sorted(Counter(self.filter_status).items())]
        out += [{"count": "main_rows_one_per_site", "rows": len(self.scored)},
                {"count": "main_clusters", "rows": len({self.clusters[i] for i in self.scored})},
                {"count": "main_rows_duplicates_kept", "rows": len(self.pool_dup)},
                {"count": "all_rows_incl_single_candidate", "rows": len(self.pool_all)}]
        for src, n in sorted(Counter(self.tb[i]["source"] for i in self.scored).items()):
            out.append({"count": f"main_source={src}", "rows": n})
        return out

    def row_table(self) -> list[dict]:
        rows = []
        for i, r in enumerate(self.tb):
            out = {"row_id": r["row_id"], "source": r["source"], "cluster": self.clusters[i], "unit_type": r["unit_type"],
                   "parse_kind": self.queries[i].kind, "has_house_number": bool(self.queries[i].house),
                   "candidates": len(self.cands[i][0]), "lookup": self.cands[i][1] or "OK",
                   "gold_status": self.gold[i].status, "filter": self.filter_status[i], "scored": i in self.scored,
                   "geometry_usable": self.layers[MAIN_LEAK][i].ge.usable,
                   "index_evidence": self.layers[MAIN_LEAK][i].ev.decision.evidence,
                   "hn_status": self.layers[MAIN_LEAK][i].he.status}
            for name, _, _, _ in S95.TRANSFER:
                rec = self.results[(MAIN_LEAK, name)][i]
                out[f"outcome:{name}"] = ("RIGHT" if rec["correct"] else "WRONG" if rec["answered"] else "ABSTAIN") \
                    if i in self.scored else "NOT_SCORED"
            rows.append(out)
        return rows

    # -- execute ---------------------------------------------------------------------------------------------------

    def prepare(self) -> tuple[list, dict, list, list, dict] | int:
        self.t0 = self.ax.t0 = self.ax.geo.t0 = time.time()
        bad = self.data07()
        if bad:
            print("DATA 07 REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2, default=str)[:4000], file=sys.stderr)
            return 2
        self.step("reproduce_data07_a2_a8_a12_a13", "PASS")
        frozen = self.freeze_parameters()
        stored = {r["system"]: r["params"]
                  for r in read_rows(REPO / S95.DEFAULT_OUT / "tables" / "a14_frozen_parameters.csv")}
        mismatch = [r["system"] for r in frozen if stored.get(r["system"]) != r["params"]]
        if mismatch:
            print(f"FROZEN PARAMETERS DIFFER FROM A14: {mismatch}", file=sys.stderr)
            return 2
        ref = self.data07_reference()
        self.step("freeze_on_data07_equals_a14", "PASS", systems=len(frozen))
        S95.STREETS_INTERIM = STREETS_INTERIM  # bank streets in their own cache
        self.load_tb729()
        streets = self.build_streets()
        wards = self.ward_geometry()
        counts = self.build_layers()
        self.step("bank_layers", "DONE", rows=len(self.tb), wards=len(wards))
        return frozen, ref, counts, wards, streets

    def execute(self) -> int:
        if not self.args.answers_only and self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        prep = self.prepare()
        if isinstance(prep, int):
            return prep
        frozen, ref, counts, wards, streets = prep
        answered = self.answers_without_gold()
        check = self.check_list(answered)

        if self.args.answers_only:
            path = REPO / CHECK_ROWS
            if path.exists():
                print(f"REFUSED: {path} exists; the blind check list is written once", file=sys.stderr)
                return 3
            RR.write_csv(path, check, ["row_id", "why"])
            RR.dump_json(REPO / BANK_DIR / "label_free_counts.json", {
                "created_at": RR.now_iso(), "declaration": DECLARATION, "rows": len(self.tb),
                "check_rows": Counter(r["why"] for r in check), "answered_by_system": {k: sum(v) for k, v in answered.items()},
                "counts": counts, "wards": Counter(w["quality"] for w in wards), "streets": streets,
                "check_rows_sha256": RR.sha256_file(path)})
            print(json.dumps({"rows": len(self.tb), "check": Counter(r["why"] for r in check),
                              "answered": {k: sum(v) for k, v in answered.items()}}, ensure_ascii=False))
            return 0

        # stage 4: the blind check must be complete and must list exactly the check rows
        listed = [r["row_id"] for r in read_rows(REPO / CHECK_ROWS)]
        if [r["row_id"] for r in check] != listed:
            print("CHECK LIST DIFFERS FROM THE ONE GIVEN TO THE OWNER: stop.", file=sys.stderr)
            return 2
        result = {r["row_id"]: r for r in read_rows(REPO / CHECK_RESULT)}
        if set(result) != set(listed):
            print("GOLD CHECK RESULT DOES NOT COVER THE CHECK LIST: stop.", file=sys.stderr)
            return 2
        pending = [k for k, r in result.items() if r["ket_qua"] not in ("DUNG", "SAI", "KHONG_RO")]
        wrong = [k for k, r in result.items() if r["ket_qua"] == "SAI"]
        if pending or wrong:
            print(f"GOLD CHECK: {len(pending)} rows unchecked, {len(wrong)} rows marked SAI; correct the transcription "
                  f"into a new candidates version before scoring.", file=sys.stderr)
            return 2
        unclear = sorted(k for k, r in result.items() if r["ket_qua"] == "KHONG_RO")

        self.out.mkdir(parents=True)
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING", "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(),
            "python": platform.python_version(), "package": "A15 (P1 of report 47); declaration " + DECLARATION,
            "leak_filter_names": "L1-TB / L2-TB are the A14 names; here they filter the bank rows' own texts and pairs",
            "systems_declared": S95.SYSTEMS_DECLARED, "frozen_parameters_from_data07": frozen,
            "frozen_equal_to_a14": True, "data07_reference_oof_k5_l2": ref, "filter_rule": FILTER_RULE,
            "transfer_test": "two-sample cluster bootstrap of A14b (Data 07 minus A15), B as given, seed 20261014; "
                             f"UNDERPOWERED when a system answers < {POWER_MIN_ANSWERED} main rows",
            "label_free_counts": counts, "ward_geometry": wards, "street_build": streets,
            "gold_check": {"file": str(CHECK_RESULT), "sha256": RR.sha256_file(REPO / CHECK_RESULT),
                           "rows": len(result), "khong_ro": unclear},
            "reproduction_data07": self.repro,
            "source_use": "owner decision 18 (doc 24): appendix files only; addresses stay in data/raw and data/interim",
            "input_sha256": {str(BANK_DIR / "candidates.csv"): RR.sha256_file(REPO / BANK_DIR / "candidates.csv"),
                             str(CHECK_ROWS): RR.sha256_file(REPO / CHECK_ROWS)},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        self.step("declared", "DONE")

        self.score()
        # KHONG_RO rows are left out of every scored set (declared: unclear gold is not scored)
        drop = {i for i, r in enumerate(self.tb) if r["row_id"] in set(unclear)}
        self.scored = [i for i in self.scored if i not in drop]
        self.pool_all = [i for i in self.pool_all if i not in drop]
        self.pool_dup = [i for i in self.pool_dup if i not in drop]
        summary = self.summary_rows(ref)
        paired = self.paired_rows()
        self.step("scored", "DONE", scored=len(self.scored))
        tables = {"a15_main": [r for r in summary if r["subset"] == "main"], "a15_subsets": summary,
                  "a15_paired": paired, "a15_gold_and_filters": self.gold_rows(), "a15_label_free_counts": counts,
                  "a15_wards": wards, "a15_rows": self.row_table(), "a15_error_counts": self.error_rows()}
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
                    stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {"label": "A15 frozen T2 new->old systems on bank-branch notices "
                                                          "(gold = the bank's old address, not OSM); report 49",
                                                 "main": tables["a15_main"]})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - self.t0, 1),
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
    parser.add_argument("--answers-only", action="store_true",
                        help="stage 2: run the systems on the new part only and write the blind check list; no gold")
    args = parser.parse_args(argv)
    args.layers_only = False
    return BankRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
