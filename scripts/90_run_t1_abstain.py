"""T1-PIPE-ABS (package A6): abstain when the system rests on a cross-system name homonym.

Usage (repository root, main venv ``~/.venv_dacn``):
    python -m scripts.90_run_t1_abstain
    python -m scripts.90_run_t1_abstain --output data/processed/evaluation/sprint04/t1_abstain_20261103_v2

Order of work (one run directory, never overwritten):
1. load and hash-check the same inputs as A1 (script 85) and reproduce WP2 and the A1 T1-PIPE numbers;
   stop on any difference;
2. score the three declared variants on the pooled dev (``t1_synth_dev`` + Sprint 3 dev, HEUR-JW spans),
   apply the declared selection rule and write ``run_manifest.json`` (``DECLARED_BEFORE_SCORING``);
3. only then score ``t1_synth_eval``, ``t1_data06_heldout`` and the Sprint 3 test (``POST_HOC_SECONDARY``)
   with T1-PIPE and T1-PIPE-ABS on the same spans (HEUR-JW, CRF-INDEP; ORACLE apart as an upper bound).

Spans are not recomputed for CRF-INDEP (WP2 run / frozen Sprint 3 predictions).  The CRF has no dev spans, so the
variant chosen on HEUR-JW dev spans is applied to it unchanged.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import importlib
import json
from pathlib import Path
import platform
import sys

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

m68 = importlib.import_module("scripts.68_run_t1_evaluation")
m85 = importlib.import_module("scripts.85_run_t1_context")

SCRIPT_VERSION = "t1-abstain-run-v1"
CI_SEED = 20261103
DEFAULT_RESAMPLES = 10_000
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t1_abstain_20261103_v1")
A1_RUN = Path("data/processed/evaluation/sprint04/t1_context_20261021_v1")
PROTECTED_DIRS = (*m85.PROTECTED_DIRS, A1_RUN, Path("data/processed/evaluation/sprint04/t1_context_20261021_v2"))
SPAN_SOURCES, MAIN_SOURCES, SCORED, COLUMNS = m85.SPAN_SOURCES, m85.MAIN_SOURCES, m85.SCORED, m85.COLUMNS
PIPE, ABS = "T1-PIPE", "T1-PIPE-ABS"
SOURCE_FILES = (*m85.SOURCE_FILES, "scripts/90_run_t1_abstain.py", "src/evaluation/t1_abstain.py",
                "src/evaluation/t1_context.py", "scripts/85_run_t1_context.py")

sha256_file, write_csv, dump_json, now_iso = m68.sha256_file, m68.write_csv, m68.dump_json, m68.now_iso
_ci_fields, _label = m68._ci_fields, m85._label


def guard_output_dir(out: Path) -> Path:
    out = out if out.is_absolute() else REPO / out
    for protected in PROTECTED_DIRS:
        root = (REPO / protected).resolve()
        if out.resolve() == root or root in out.resolve().parents:
            raise ValueError(f"{out} is inside an earlier run directory {protected}")
    if out.exists():
        raise FileExistsError(f"{out} already exists; refusing to overwrite. Use a _v2 directory.")
    return out


class AbstainRun(m85.ContextRun):
    """Reuses A1 loading, span building and WP2 reproduction; replaces the rules by abstention variants."""

    def __init__(self, out: Path, resamples: int) -> None:
        super().__init__(out, resamples)
        from src.evaluation import t1_abstain
        self.A = t1_abstain
        self.traces: dict[tuple[str, str, str], dict[str, dict]] = {}

    # -- dev --------------------------------------------------------------------------------

    def load_dev(self) -> None:
        P = self.P
        records, _ = self.G.load_corpus_records(REPO / m68.CORPUS_DIR)  # verifies manifest hashes
        dev = [r for r in records["dev"] if r.get("address_system") in P.CLASSES]
        self.texts["s3_dev"] = [(r["sample_id"], r["text"]) for r in dev]
        self.dev_gold = {("s3_dev", r["sample_id"]): r["address_system"] for r in dev}
        sets = self.sets["t1_synth_dev"]
        self.dev_gold.update({("synth_dev", k): g for k, g in zip(sets["key"], sets["gold_system"])})
        self.spans[("HEUR-JW", "s3_dev")] = {
            k: [s.to_dict() for s in self.heur.parse_spans(t).spans] for k, t in self.texts["s3_dev"]}

    def reproduce_a1(self) -> None:
        """T1-PIPE here must equal the A1/WP2 T1-PIPE rows (correct counts per column and source)."""
        with (REPO / A1_RUN / "tables" / "main.csv").open(encoding="utf-8-sig", newline="") as stream:
            reference = {(r["span_source"], r["column"]): r for r in csv.DictReader(stream) if r["system"] == PIPE}
        for source in SPAN_SOURCES:
            for column, (dataset, flag, _) in COLUMNS.items():
                gold = self.gold[dataset]
                gold = gold[gold[flag]] if flag else gold
                labels = self.predict_abs(source, dataset, None, None)
                correct = sum(labels[k] == g for k, g in zip(gold["key"], gold["gold_system"]))
                ref = reference[(source, column)]
                self.checks[f"a1_pipe_{source}_{column}"] = {"agree": correct, "n": int(ref["correct"]),
                                                            "rows": len(gold)}
        bad = {n: v for n, v in self.checks.items() if "agree" in v and v["agree"] != v["n"]}
        if bad:
            raise SystemExit(f"REPRODUCTION_MISMATCH {json.dumps(bad, ensure_ascii=False)}")

    # -- prediction -------------------------------------------------------------------------

    def predict_abs(self, source: str, dataset: str, variant: str | None, system: str | None) -> dict:
        spans = self.spans[(source, dataset)]
        texts = dict(self.texts[dataset])
        labels, traces = {}, {}
        for key in sorted(spans):
            labels[key], traces[key] = self.A.abstain_predict(self.heur, texts[key], spans[key], variant)
        if system is not None:
            self.predictions[(source, system, dataset)] = labels
            self.traces[(source, system, dataset)] = traces
        return labels

    def select(self) -> None:
        A, P = self.A, self.P
        keys = [("synth_dev", k) for k, _ in self.texts["synth_dev"]] + [("s3_dev", k) for k, _ in self.texts["s3_dev"]]
        gold = [self.dev_gold[key] for key in keys]

        def pooled(variant):
            labels = {d: self.predict_abs("HEUR-JW", d, variant, None) for d in ("synth_dev", "s3_dev")}
            predicted = [labels[d][k] for d, k in keys]
            return {"metrics": P.t1_metrics(gold, predicted), "silent_by_class": A.silent_errors_by_class(gold, predicted)}

        baseline = pooled(None)
        trial_input = {name: pooled(name) for name in A.VARIANTS}
        self.chosen, self.trials = A.select_variant(trial_input, baseline)
        self.dev_gold_support = dict(Counter(gold))
        self.dev_rows = [self._dev_row("T1-PIPE", baseline, None)] + [
            self._dev_row(name, trial_input[name], next(t for t in self.trials if t["variant"] == name))
            for name in A.VARIANTS]
        for row in self.dev_rows:
            row["selected"] = row["variant"] == self.chosen

    def _dev_row(self, name: str, info: dict, trial: dict | None) -> dict:
        metrics = info["metrics"]
        return {"variant": name, "admissible": None if trial is None else trial["admissible"],
                "silent_errors": self.A.silent_errors(metrics), "silent_cu": info["silent_by_class"]["cu"],
                "silent_moi": info["silent_by_class"]["moi"], "silent_Lai": info["silent_by_class"]["Lai"],
                "n": metrics["n"], "correct": metrics["correct"], "accuracy": metrics["accuracy"],
                "coverage": metrics["coverage"], "accepted_accuracy": metrics["accepted_accuracy"],
                "abstain_count": metrics["abstain_count"]}

    def declare(self) -> None:
        A = self.A
        self.manifest = {
            "script_version": SCRIPT_VERSION, "status": "DECLARED_BEFORE_SCORING", "declared_at": now_iso(),
            "work_package": "A6 (17o_agent_prompts_a6_a7.md)",
            "seeds": {"ci_bootstrap": CI_SEED, "t1_sets": 20261015}, "n_resamples": self.resamples,
            "rule_versions": {"t1_abstain": A.RULE_VERSION, "t1_context": self.C.RULE_VERSION,
                              "t1_pipeline": self.P.RULE_VERSION, "t1_situations": self.S.RULE_VERSION,
                              "heur_jw": self.heur.RULE_VERSION},
            "candidate_variants": A.VARIANT_DEFINITIONS, "variant_reasons": A.VARIANT_REASONS,
            "abstention_output": "khong_ro with a reason code (HOMONYM_WARD, HOMONYM_WARD_DIST, HOMONYM_ANY) in "
                                 "predictions.jsonl; BASE_ABSTAIN marks strings T1-PIPE already abstains on",
            "selection_set": f"pooled dev {self.dev_gold_support}, HEUR-JW spans (dev has 8 synthetic cu, almost no cu "
                             "with a homonym ward: the selection is weak)",
            "selection_rule": A.SELECTION_RULE, "selection_trials": self.trials,
            "selected_variant": self.chosen, "selected_reason": _selection_reason(self.chosen, self.trials),
            "improvement_criterion": A.IMPROVEMENT_CRITERION,
            "systems": {PIPE: "t1_pipeline.pipe_predict on the span source (unchanged)",
                        ABS: "t1_abstain.abstain_predict with the selected variant on the same spans"},
            "span_sources": {"HEUR-JW": "locked HEUR-JW parse_spans (synthetic sets, dev); frozen Sprint 3 predictions "
                                        "(test)",
                             "CRF-INDEP": "WP2 run work/crf_indep_spans.jsonl and frozen Sprint 3 predictions; no dev "
                                          "spans, the HEUR-JW dev choice is applied",
                             "ORACLE": "gold fields located in the text (synthetic) / gold T0 spans (test); upper "
                                       "bound, reported apart"},
            "columns": {n: {"dataset": d, "subset": f, "label": label} for n, (d, f, label) in COLUMNS.items()},
            "statistics": {
                "ci": f"percentile cluster bootstrap over WP2 clusters (admin_group_key), B = {self.resamples}, "
                      f"seed {CI_SEED}; silent errors enter the CI as a rate (wrong answers / n); counts are exact",
                "paired": "T1-PIPE-ABS minus T1-PIPE on the same spans: cluster paired bootstrap of silent-error rate, "
                          "accepted accuracy, accuracy, coverage",
                "abstention": "khong_ro counts as not correct in accuracy; silent error = a wrong answer",
                "silent_errors_exclude": "abstentions"},
            "test_usage": "Sprint 3 test is POST_HOC_SECONDARY; nothing is selected on it",
            "inputs_sha256": dict(sorted(self.inputs.items())),
            "code_sha256": {name: sha256_file(REPO / name) for name in dict.fromkeys(SOURCE_FILES)},
            "python": platform.python_version(), "reproduction_checks": self.checks,
            "rows_in": {d: len(self.texts[d]) for d in self.texts},
        }
        self.out.mkdir(parents=True)
        (self.out / "tables").mkdir()
        dump_json(self.out / "run_manifest.json", self.manifest)

    # -- scoring ----------------------------------------------------------------------------

    def score_cell(self, source: str, system: str, column: str) -> tuple[dict, dict]:
        P, np, stats, A = self.P, self.np, self.stats, self.A
        dataset, gold = self.column_gold(column)
        labels = [self.predictions[(source, system, dataset)][k] for k in gold["key"]]
        golds = gold["gold_system"].tolist()
        metrics = P.t1_metrics(golds, labels)
        row = {"span_source": source, "system": system, "column": column, "column_label": COLUMNS[column][2],
               "role": "ORACLE_UPPER_BOUND" if source == "ORACLE" else "MAIN", **_flat(metrics),
               "n_clusters": int(gold["cluster"].nunique())}
        grouped = P.aggregate_by_cluster(P.to_units(golds, labels), gold["cluster"].tolist())
        ids = np.arange(len(grouped))
        kw = {"n_resamples": self.resamples, "seed": CI_SEED}
        named = {"accuracy": P.accuracy_stat, "silent_rate": A.silent_error_rate_stat,
                 "coverage": A.coverage_stat, "accepted_accuracy": A.accepted_accuracy_stat}
        ci = {name: stats.cluster_bootstrap_ci(fn, grouped, ids, **kw) for name, fn in named.items()}
        for name, result in ci.items():
            row.update(_ci_fields(result, name))
        detail = {"metrics": metrics, "ci": ci}
        if system == ABS:
            ref = [self.predictions[(source, PIPE, dataset)][k] for k in gold["key"]]
            ref_metrics = P.t1_metrics(golds, ref)
            ref_grouped = P.aggregate_by_cluster(P.to_units(golds, ref), gold["cluster"].tolist())
            detail["paired_vs_pipe"] = {}
            row["changed"] = sum(a != b for a, b in zip(labels, ref))
            for name, fn in named.items():
                delta = stats.paired_bootstrap_delta(fn, grouped, ref_grouped, cluster_ids=ids, **kw)
                detail["paired_vs_pipe"][name] = delta
                row.update(_ci_fields(delta, f"delta_{name}"))
                row[f"delta_{name}_prop_le_0"] = delta.get("prop_delta_le_0")
            row["pipe_silent_errors"] = A.silent_errors(ref_metrics)
            row["delta_silent_errors"] = A.silent_errors(metrics) - A.silent_errors(ref_metrics)
            row["delta_accuracy"] = metrics["accuracy"] - ref_metrics["accuracy"]
            row["delta_coverage"] = metrics["coverage"] - ref_metrics["coverage"]
            pa, ra = metrics["accepted_accuracy"], ref_metrics["accepted_accuracy"]
            row["delta_accepted_accuracy"] = None if pa is None or ra is None else pa - ra
            b = sum(p == g and r != g for p, r, g in zip(labels, ref, golds))
            c = sum(p != g and r == g for p, r, g in zip(labels, ref, golds))
            mc = stats.mcnemar_exact(b, c)
            row.update({"mcnemar_b_abs_only_correct": b, "mcnemar_c_pipe_only_correct": c,
                        "mcnemar_p": mc.get("p_value")})
        return row, detail

    def situation_rows(self) -> list[dict]:
        rows = []
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                gold = self.gold[dataset]
                tags = gold["tags"].map(lambda t: set(t.split("|")))
                groups = {"ALL": tags.map(lambda t: True)}
                for label in self.P.CLASSES:
                    groups[f"gold={label}"] = gold["gold_system"] == label
                    groups[f"gold={label}&D"] = (gold["gold_system"] == label) & tags.map(lambda t: "D" in t)
                    groups[f"gold={label}&NOT_D"] = (gold["gold_system"] == label) & tags.map(lambda t: "D" not in t)
                for tag in ("A", "B", "D", "NONE"):
                    groups[tag] = tags.map(lambda t, tag=tag: tag in t)
                groups["C_AND_D"] = tags.map(lambda t: {"C", "D"} <= t)
                groups["C_NOT_D"] = tags.map(lambda t: "C" in t and "D" not in t)
                pipe = self.predictions[(source, PIPE, dataset)]
                abst = self.predictions[(source, ABS, dataset)]
                for value, selector in groups.items():
                    part = gold[selector.astype(bool)]
                    base = {"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                            "group": value, "n": len(part)}
                    if len(part) == 0:
                        rows.append({**base, "status": self.P.NOT_EVALUABLE_NO_SUPPORT})
                        continue
                    g, keys = part["gold_system"].tolist(), part["key"].tolist()
                    row = {**base, "status": "OK"}
                    for tag, preds in (("pipe", pipe), ("abs", abst)):
                        answered = [k for k in keys if preds[k] in self.P.CLASSES]
                        correct = sum(preds[k] == x for k, x in zip(keys, g))
                        row.update({f"{tag}_answered": len(answered), f"{tag}_correct": correct,
                                    f"{tag}_silent": len(answered) - correct,
                                    f"{tag}_accepted_accuracy": correct / len(answered) if answered else None})
                    rows.append(row)
        return rows

    def transition_rows(self) -> tuple[list[dict], list[dict]]:
        transitions, remaining = [], []
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                gold_frame = self.gold[dataset]
                gold = dict(zip(gold_frame["key"], gold_frame["gold_system"]))
                tags = dict(zip(gold_frame["key"], gold_frame["tags"]))
                pipe = self.predictions[(source, PIPE, dataset)]
                abst = self.predictions[(source, ABS, dataset)]
                trace = self.traces[(source, ABS, dataset)]
                counts = Counter((gold[k], pipe[k], abst[k], trace[k]["reason"]) for k in gold if pipe[k] != abst[k])
                for (g, p, a, reason), n in sorted(counts.items()):
                    effect = "AVOIDED_SILENT_ERROR" if p != g else "LOST_CORRECT_ANSWER"
                    transitions.append({"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                                        "gold_system": g, "pipe_prediction": p, "abs_prediction": a,
                                        "reason": reason, "effect": effect, "n": n})
                oracle = self.predictions.get(("ORACLE", ABS, dataset), {})
                for key, g in gold.items():
                    if abst[key] in self.P.CLASSES and abst[key] != g:
                        t = trace[key]
                        if source == "ORACLE":
                            cause = "ORACLE_ALSO_WRONG"
                        elif oracle.get(key) == g:
                            cause = "SPAN_MODEL_ERROR_ORACLE_RIGHT"
                        elif oracle.get(key) == self.P.ABSTAIN:
                            cause = "ORACLE_ABSTAINS"
                        else:
                            cause = "ORACLE_ALSO_WRONG"
                        remaining.append({"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                                          "key": key, "gold_system": g, "pipe_prediction": pipe[key],
                                          "abs_prediction": abst[key], "tags": tags[key], "cause": cause,
                                          "homonym_levels": "+".join(t["homonym_levels"]) or "-",
                                          "levels_resolved": "+".join(t["levels"]) or "-"})
        return transitions, remaining

    def variant_rows(self) -> list[dict]:
        """All declared variants on the report sets, point estimates only (diagnostic)."""
        rows = []
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                gold = self.gold[dataset]
                golds = gold["gold_system"].tolist()
                for name in (None, *self.A.VARIANTS):
                    labels = self.predict_abs(source, dataset, name, None)
                    predicted = [labels[k] for k in gold["key"]]
                    metrics = self.P.t1_metrics(golds, predicted)
                    role = ("BASELINE" if name is None else "SELECTED" if name == self.chosen
                            else "NOT_SELECTED_DIAGNOSTIC")
                    rows.append({"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                                 "variant": name or PIPE, "role": role, **_flat(metrics)})
        return rows

    def verdict(self, main: list[dict]) -> dict:
        index = {(r["span_source"], r["system"], r["column"]): r for r in main}
        out = {"selected_variant": self.chosen, "criterion": self.A.IMPROVEMENT_CRITERION, "by_source": {}}
        for source in MAIN_SOURCES:
            checks = {}
            for column in ("t1_synth_eval", "t1_data06_heldout"):
                r = index[(source, ABS, column)]
                high = r.get("delta_silent_rate_ci_high")
                checks[column] = {"delta_silent_errors": r["delta_silent_errors"],
                                  "delta_silent_rate_ci": [r.get("delta_silent_rate_ci_low"), high],
                                  "ci_below_zero": high is not None and high < 0}
            t = index[(source, ABS, "s3_test_eligible")]
            d = t["delta_accepted_accuracy"]
            checks["s3_test_eligible"] = {"delta_accepted_accuracy": d, "not_lower": d is not None and d >= -1e-12,
                                          "pipe_silent": t["pipe_silent_errors"], "abs_silent": t["silent_errors"]}
            out["by_source"][source] = {
                "improved": bool(checks["t1_synth_eval"]["ci_below_zero"] and checks["t1_data06_heldout"]["ci_below_zero"]
                                 and checks["s3_test_eligible"]["not_lower"]), "checks": checks}
        out["improved_all_main_sources"] = all(v["improved"] for v in out["by_source"].values())
        return out

    def run(self) -> None:
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                self.predict_abs(source, dataset, None, PIPE)
                self.predict_abs(source, dataset, None if self.chosen == "NONE" else self.chosen, ABS)
        main, detail = [], {}
        for source in SPAN_SOURCES:
            for system in (PIPE, ABS):
                for column in COLUMNS:
                    row, info = self.score_cell(source, system, column)
                    main.append(row)
                    detail[f"{source}|{system}|{column}"] = info
        situations = self.situation_rows()
        transitions, remaining = self.transition_rows()
        summary = Counter((r["span_source"], r["dataset"], r["gold_system"], r["cause"], r["homonym_levels"],
                           r["levels_resolved"]) for r in remaining)
        summary_rows = [dict(zip(("span_source", "dataset", "gold_system", "cause", "homonym_levels",
                                  "levels_resolved"), key), n=n) for key, n in sorted(summary.items())]
        variants = self.variant_rows()
        verdict = self.verdict(main)
        tables = self.out / "tables"
        outputs = {
            "tables/main.csv": write_csv(tables / "main.csv", main, MAIN_COLUMNS),
            "tables/by_situation.csv": write_csv(tables / "by_situation.csv", situations, SITUATION_COLUMNS),
            "tables/transitions.csv": write_csv(tables / "transitions.csv", transitions, TRANSITION_COLUMNS),
            "tables/remaining_silent_errors.csv": write_csv(tables / "remaining_silent_errors.csv", remaining,
                                                            REMAINING_COLUMNS),
            "tables/remaining_silent_errors_summary.csv": write_csv(
                tables / "remaining_silent_errors_summary.csv", summary_rows,
                ["span_source", "dataset", "gold_system", "cause", "homonym_levels", "levels_resolved", "n"]),
            "tables/dev_selection.csv": write_csv(tables / "dev_selection.csv", self.dev_rows, DEV_COLUMNS),
            "tables/variants_diagnostic.csv": write_csv(tables / "variants_diagnostic.csv", variants,
                                                        ["span_source", "dataset", "column_label", "variant", "role",
                                                         *FLAT]),
        }
        count = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for source in SPAN_SOURCES:
                for system in (PIPE, ABS):
                    for dataset in SCORED:
                        labels = self.predictions[(source, system, dataset)]
                        traces = self.traces[(source, system, dataset)]
                        for key in sorted(labels):
                            row = {"dataset": dataset, "key": key, "span_source": source, "system": system,
                                   "predicted_system": labels[key]}
                            if system == ABS:
                                row["reason"] = traces[key]["reason"]
                                row["pipe_prediction"] = traces[key]["base"]
                            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                            count += 1
        outputs["predictions.jsonl"] = {"rows": count}
        dump_json(self.out / "metrics.json", {"selected_variant": self.chosen, "verdict": verdict, "cells": detail,
                                              "reproduction_checks": self.checks})
        outputs["metrics.json"] = {}
        for name, info in outputs.items():
            info["sha256"] = sha256_file(self.out / name)
        self.manifest.update({"status": "COMPLETE", "finished_at": now_iso(), "outputs": outputs,
                              "rows_scored": {c: len(self.column_gold(c)[1]) for c in COLUMNS}})
        dump_json(self.out / "run_manifest.json", self.manifest)
        print(json.dumps({"selected": self.chosen, "improved_by_source": {s: v["improved"] for s, v in
                                                                          verdict["by_source"].items()},
                          "outputs": {k: v.get("rows") for k, v in outputs.items()}}, ensure_ascii=False))


def _selection_reason(chosen: str, trials: list[dict]) -> str:
    if chosen == "NONE":
        return "no variant lowered the pooled dev silent errors without raising one class; T1-PIPE is kept"
    best = next(t for t in trials if t["variant"] == chosen)
    return (f"{chosen} is admissible (silent errors {best['silent_errors']} vs {best['baseline_silent_errors']} for "
            f"T1-PIPE) and has the highest accepted accuracy ({best['accepted_accuracy']:.4f}) among admissible "
            f"variants; coverage {best['coverage']:.4f}")


def _flat(metrics: dict) -> dict:
    per = metrics["per_class"]

    def prec(label):
        return per[label]["precision"] if per[label]["predicted"] else "NOT_EVALUABLE_NO_PREDICTION"

    def rec(label):
        return per[label]["recall"] if per[label]["support"] else "NOT_EVALUABLE_NO_SUPPORT"

    silent = metrics["n"] - metrics["correct"] - metrics["abstain_count"]
    out = {"n": metrics["n"], "correct": metrics["correct"], "accuracy": metrics["accuracy"],
           "macro_f1": metrics["macro_f1"], "coverage": metrics["coverage"], "abstain_count": metrics["abstain_count"],
           "accepted_accuracy": metrics["accepted_accuracy"], "silent_errors": silent}
    for label in ("cu", "moi", "Lai"):
        out[f"support_{label}"], out[f"precision_{label}"], out[f"recall_{label}"] = per[label]["support"], prec(label), rec(label)
    return out


FLAT = ["n", "correct", "accuracy", "macro_f1", "coverage", "abstain_count", "accepted_accuracy", "silent_errors",
        "support_cu", "precision_cu", "recall_cu", "support_moi", "precision_moi", "recall_moi", "support_Lai",
        "precision_Lai", "recall_Lai"]
_CI = ["accuracy", "silent_rate", "coverage", "accepted_accuracy"]
MAIN_COLUMNS = (["span_source", "system", "column", "column_label", "role", *FLAT, "n_clusters"]
                + [f"{n}_ci_{s}" for n in _CI for s in ("low", "high", "status")]
                + ["changed", "pipe_silent_errors", "delta_silent_errors", "delta_accuracy", "delta_coverage",
                   "delta_accepted_accuracy"]
                + [f"delta_{n}_ci_{s}" for n in _CI for s in ("low", "high", "status")]
                + [f"delta_{n}_prop_le_0" for n in _CI]
                + ["mcnemar_b_abs_only_correct", "mcnemar_c_pipe_only_correct", "mcnemar_p"])
SITUATION_COLUMNS = ["span_source", "dataset", "column_label", "group", "status", "n"] + [
    f"{t}_{m}" for t in ("pipe", "abs") for m in ("answered", "correct", "silent", "accepted_accuracy")]
TRANSITION_COLUMNS = ["span_source", "dataset", "column_label", "gold_system", "pipe_prediction", "abs_prediction",
                      "reason", "effect", "n"]
REMAINING_COLUMNS = ["span_source", "dataset", "column_label", "key", "gold_system", "pipe_prediction",
                     "abs_prediction", "tags", "cause", "homonym_levels", "levels_resolved"]
DEV_COLUMNS = ["variant", "admissible", "selected", "silent_errors", "silent_cu", "silent_moi", "silent_Lai", "n",
               "correct", "accuracy", "coverage", "accepted_accuracy", "abstain_count"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=DEFAULT_RESAMPLES)
    args = parser.parse_args(argv)
    out = guard_output_dir(args.output)
    run = AbstainRun(out, args.resamples)
    run.load()
    run.build_spans()
    run.load_dev()
    run.reproduce_a1()
    run.select()
    run.declare()  # manifest with the selected variant is on disk before any report-set scoring
    run.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
