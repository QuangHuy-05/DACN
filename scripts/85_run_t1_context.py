"""T1-PIPE-CTX (package A1): context rules for cross-system ward homonyms, selected on dev only.

Usage (repository root, main venv ``~/.venv_dacn``):
    python -m scripts.85_run_t1_context
    python -m scripts.85_run_t1_context --output data/processed/evaluation/sprint04/t1_context_20261021_v2

Order of work (one run directory, never overwritten):
1. load and hash-check the T1 sets, the WP2 run (scoring gold, CRF-INDEP spans,
   predictions), the Sprint 3 corpus and the frozen Sprint 3 test predictions;
2. reproduce WP2 (HEUR-JW T1 on the synthetic sets, T1-PIPE on HEUR-JW and
   CRF-INDEP spans, situation tags) and stop on any difference;
3. score the candidate variants on ``t1_synth_dev`` only (HEUR-JW spans), apply
   the declared selection rule and write ``run_manifest.json``;
4. only then score ``t1_synth_eval``, ``t1_data06_heldout`` and the Sprint 3
   test (``POST_HOC_SECONDARY``) with T1-PIPE and T1-PIPE-CTX on the same spans.

CRF-INDEP is not run again: its spans come from the WP2 run (synthetic sets)
and from the frozen Sprint 3 predictions (test).  It has no dev spans, so the
variant chosen on HEUR-JW dev spans is applied to it unchanged.  ORACLE spans
(gold fields) give an upper bound that is reported apart.
"""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import platform
import sys

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

m68 = importlib.import_module("scripts.68_run_t1_evaluation")

SCRIPT_VERSION = "t1-context-run-v1"
CI_SEED = 20261021
DEFAULT_RESAMPLES = 10_000
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t1_context_20261021_v1")
SETS_DIR = m68.DEFAULT_SETS
WP2_RUN = m68.DEFAULT_OUT
PROTECTED_DIRS = (SETS_DIR, WP2_RUN, Path("data/processed/evaluation/sprint04/t1_h5_tier2_local_20261016_v1"))
SPAN_SOURCES = ("HEUR-JW", "CRF-INDEP", "ORACLE")
MAIN_SOURCES = ("HEUR-JW", "CRF-INDEP")  # ORACLE is an upper bound, never in the system comparison
PIPE, CTX = "T1-PIPE", "T1-PIPE-CTX"
SCORED = ("synth_eval", "data06", "s3_test")
COLUMNS = {  # column -> (dataset, gold flag or None, label)
    "t1_synth_eval": ("synth_eval", None, "STRESS_TRACK"),
    "t1_data06_heldout": ("data06", None, "STRESS_TRACK"),
    "t1_data06_heldout_unseen_groups": ("data06", "unseen_group", "STRESS_TRACK"),
    "s3_test_eligible": ("s3_test", None, "POST_HOC_SECONDARY"),
}
SOURCE_FILES = (
    "scripts/85_run_t1_context.py", "src/evaluation/t1_context.py", "src/evaluation/t1_pipeline.py",
    "src/evaluation/t1_situations.py", "src/evaluation/t2_lookup.py", "src/evaluation/stats.py",
    "src/evaluation/leak_guard.py", "src/evaluation/adapters/heur_jw_adapter.py",
    "src/evaluation/adapters/heur_jw_followup.py", "scripts/68_run_t1_evaluation.py",
)
WP2_OUTPUTS = ("tables/scoring_gold.csv", "predictions.jsonl")

sha256_file, write_csv, dump_json, now_iso = m68.sha256_file, m68.write_csv, m68.dump_json, m68.now_iso


def rel(path: Path) -> str:
    return Path(path).resolve().relative_to(REPO).as_posix()


def guard_output_dir(out: Path) -> Path:
    out = out if out.is_absolute() else REPO / out
    for protected in PROTECTED_DIRS:
        root = (REPO / protected).resolve()
        if out.resolve() == root or root in out.resolve().parents:
            raise ValueError(f"{out} is inside an earlier run directory {protected}")
    if out.exists():
        raise FileExistsError(f"{out} already exists; refusing to overwrite. Use a _v2 directory.")
    return out


class ContextRun:
    def __init__(self, out: Path, resamples: int) -> None:
        import numpy as np
        import pandas as pd

        from src.evaluation import leak_guard, stats, t1_context, t1_pipeline, t1_situations
        self.np, self.pd = np, pd
        self.P, self.C, self.S, self.G, self.stats = t1_pipeline, t1_context, t1_situations, leak_guard, stats
        self.out, self.resamples = out, resamples
        self.inputs: dict[str, str] = {}
        self.checks: dict = {}
        self.texts: dict[str, list[tuple[str, str]]] = {}  # dataset -> [(key, text)]
        self.spans: dict[tuple[str, str], dict[str, list[dict]]] = {}  # (source, dataset) -> key -> spans
        self.predictions: dict[tuple[str, str, str], dict[str, str]] = {}  # (source, system, dataset) -> key -> label
        self.fired: dict[tuple[str, str], dict[str, list[str]]] = {}  # (source, dataset) -> key -> rules

    def _hash(self, relative: Path, expected: str | None = None) -> str:
        digest = sha256_file(REPO / relative)
        if expected is not None and digest != expected:
            raise ValueError(f"HASH_MISMATCH {relative}: expected {expected}, got {digest}")
        self.inputs[Path(relative).as_posix()] = digest
        return digest

    # -- loading -----------------------------------------------------------------

    def load(self) -> None:
        pd = self.pd
        manifest = json.loads((REPO / SETS_DIR / "run_manifest.json").read_text(encoding="utf-8"))
        self._hash(SETS_DIR / "run_manifest.json")
        self.sets = {}
        for name in ("t1_synth_dev", "t1_synth_eval", "t1_data06_heldout"):
            path = SETS_DIR / f"{name}.csv"
            self._hash(path, manifest["outputs"][f"{name}.csv"]["sha256"])
            frame = pd.read_csv(REPO / path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            missing = [c for c in ("key", "text", "gold_system", "admin_group_key", "gold_province",
                                   "gold_district", "gold_ward") if c not in frame]
            if missing:
                raise ValueError(f"{path}: missing columns {missing}")
            self.sets[name] = frame
        for dataset, name in (("synth_dev", "t1_synth_dev"), ("synth_eval", "t1_synth_eval"),
                              ("data06", "t1_data06_heldout")):
            frame = self.sets[name][["key", "text"]]
            self.texts[dataset] = list(zip(frame["key"].tolist(), self.P.inference_texts(frame)))

        wp2 = json.loads((REPO / WP2_RUN / "run_manifest.json").read_text(encoding="utf-8"))
        self._hash(WP2_RUN / "run_manifest.json")
        for name in WP2_OUTPUTS:
            self._hash(WP2_RUN / name, wp2["outputs"][name]["sha256"])
        wp2_metrics = json.loads((REPO / WP2_RUN / "metrics.json").read_text(encoding="utf-8"))
        self._hash(WP2_RUN / "metrics.json", wp2["outputs"]["metrics.json"]["sha256"])
        crf_path = WP2_RUN / "work" / "crf_indep_spans.jsonl"
        self._hash(crf_path, _find_key(wp2_metrics, "crf_span_file_sha256"))
        gold = pd.read_csv(REPO / WP2_RUN / "tables" / "scoring_gold.csv", dtype=str, keep_default_na=False,
                           encoding="utf-8-sig")
        gold["unseen_group"] = gold["unseen_group"] == "True"
        self.gold = {d: gold[gold["dataset"] == d].reset_index(drop=True) for d in SCORED}
        self.wp2_predictions = {}
        for row in self.P.read_jsonl(REPO / WP2_RUN / "predictions.jsonl"):
            self.wp2_predictions.setdefault((row["system"], row["dataset"]), {})[row["key"]] = row["predicted_system"]
        crf = {}
        for row in self.P.read_jsonl(REPO / crf_path):
            dataset, key = row["key"].split("|", 1)
            crf.setdefault(dataset, {})[key] = row["spans"]
        for dataset in ("synth_eval", "data06"):
            self.spans[("CRF-INDEP", dataset)] = crf[dataset]

        records, hashes = self.G.load_corpus_records(REPO / m68.CORPUS_DIR)  # verifies manifest hashes
        self.inputs.update({f"{m68.CORPUS_DIR.as_posix()}/{n}": h for n, h in hashes.items()})
        self._hash(m68.CORPUS_DIR / "manifest.json")
        self._hash(m68.CORPUS_DIR / "test_input.jsonl")
        test_inputs = self.P.read_jsonl(REPO / m68.CORPUS_DIR / "test_input.jsonl")
        if [r["sample_id"] for r in test_inputs] != [r["sample_id"] for r in records["test"]]:
            raise ValueError("test_input.jsonl and test gold differ in sample order")
        self.texts["s3_test"] = [(r["sample_id"], r["text"]) for r in test_inputs]
        # Oracle spans of the test split: gold T0 spans (scoring side, upper bound only).
        self.spans[("ORACLE", "s3_test")] = {r["sample_id"]: [s for s in r["spans"] if s["label"] in self.P.ADMIN_LABELS]
                                             for r in records["test"]}
        index = json.loads((REPO / m68.FROZEN_INDEX).read_text(encoding="utf-8"))
        self._hash(m68.FROZEN_INDEX)
        for model in ("HEUR-JW", "CRF-INDEP"):
            path = m68.FROZEN_TEST_RUNS[model] / "predictions.jsonl"
            self._hash(path, index["models"][model]["predictions_sha256"])
            rows = {r["sample_id"]: r for r in self.P.read_jsonl(REPO / path)}
            if set(rows) != {k for k, _ in self.texts["s3_test"]}:
                raise ValueError(f"{model}: frozen predictions do not cover the test split")
            self.spans[(model, "s3_test")] = {k: r["spans"] for k, r in rows.items()}
            if model == "HEUR-JW":
                self.frozen_heur = {k: (self.P.ABSTAIN if r["abstain"] else r["predicted_system"])
                                    for k, r in rows.items()}
        self._hash(m68.LIGHT_RUNS / "heur-jw" / "model_config.json")

    # -- spans and reproduction checks --------------------------------------------------

    def build_spans(self) -> None:
        P, C = self.P, self.C
        self.heur = P.load_locked_heur(REPO)
        self.index = C.ContextIndex(self.heur)
        self._hash(Path(rel(Path(self.heur.gazetteer_dir) / "edges.csv")))
        heur_labels = {}
        for dataset in ("synth_dev", "synth_eval", "data06"):
            spans, labels = {}, {}
            for key, text in self.texts[dataset]:
                output = self.heur.parse_spans(text)
                spans[key] = [span.to_dict() for span in output.spans]
                labels[key] = P.ABSTAIN if output.abstain else output.predicted_system
            self.spans[("HEUR-JW", dataset)] = spans
            heur_labels[dataset] = labels
        for dataset, name in (("synth_dev", "t1_synth_dev"), ("synth_eval", "t1_synth_eval"),
                              ("data06", "t1_data06_heldout")):
            frame = self.sets[name]
            self.spans[("ORACLE", dataset)] = {
                row["key"]: C.oracle_spans(row["text"], row["gold_province"], row["gold_district"], row["gold_ward"])
                for row in frame.to_dict("records")}
            located = sum(len(s) for s in self.spans[("ORACLE", dataset)].values())
            expected = sum(bool(row[f].strip()) for row in frame.to_dict("records")
                           for f in ("gold_province", "gold_district", "gold_ward"))
            self.checks[f"oracle_fields_located_{dataset}"] = {"located": located, "non_empty_gold_fields": expected}

        # WP2 reproduction: HEUR-JW T1 and T1-PIPE (HEUR-JW, CRF-INDEP spans) must match exactly.
        for dataset in ("synth_eval", "data06"):
            ref = self.wp2_predictions[("HEUR-JW", dataset)]
            agree = sum(heur_labels[dataset][k] == ref[k] for k in ref)
            self.checks[f"heur_t1_vs_wp2_{dataset}"] = {"agree": agree, "n": len(ref)}
            ref = self.wp2_predictions[("T1-PIPE-CRF", dataset)]
            texts = dict(self.texts[dataset])
            agree = sum(P.pipe_predict(self.heur, texts[k], self.spans[("CRF-INDEP", dataset)][k])[0] == ref[k]
                        for k in ref)
            self.checks[f"pipe_crf_vs_wp2_{dataset}"] = {"agree": agree, "n": len(ref)}
        test_text = dict(self.texts["s3_test"])
        for model, system in (("HEUR-JW", "HEUR-JW"), ("CRF-INDEP", "T1-PIPE-CRF")):
            ref = self.wp2_predictions[(system, "s3_test")]
            agree = sum(P.pipe_predict(self.heur, test_text[k], self.spans[(model, "s3_test")][k])[0] == ref[k]
                        for k in ref)
            self.checks[f"pipe_{model}_spans_vs_wp2_s3_test"] = {"agree": agree, "n": len(ref)}
        for dataset in ("synth_dev", "synth_eval", "data06", "s3_test"):
            texts = dict(self.texts[dataset])
            for source in SPAN_SOURCES:
                spans = self.spans.get((source, dataset))
                if spans is None:
                    continue
                agree = sum(C.pipe_items_check(self.heur, texts[k], spans[k]) for k in spans)
                self.checks[f"resolve_items_equals_pipe_predict_{source}_{dataset}"] = {"agree": agree,
                                                                                         "n": len(spans)}
        self.check_situations()
        bad = {name: value for name, value in self.checks.items()
               if "agree" in value and value["agree"] != value["n"]}
        if bad:
            raise SystemExit(f"REPRODUCTION_MISMATCH {json.dumps(bad, ensure_ascii=False)}")

    def check_situations(self) -> None:
        """Situation tags recomputed from the gold fields must equal WP2's scoring gold."""
        tagger = self.S.SituationTagger.load(REPO / m68.GAZETTEER_DIR)
        self.inputs.update({f"{m68.GAZETTEER_DIR.as_posix()}/{n}": h for n, h in tagger.table.source_hashes.items()})
        for dataset, name in (("synth_eval", "t1_synth_eval"), ("data06", "t1_data06_heldout")):
            frame = self.sets[name]
            tags = {r["key"]: self.S.format_tags(tagger.tags(r["gold_system"], r["gold_province"], r["gold_district"],
                                                             r["gold_ward"])) for r in frame.to_dict("records")}
            gold = self.gold[dataset]
            agree = sum(tags[k] == t for k, t in zip(gold["key"], gold["tags"]))
            self.checks[f"situation_tags_vs_wp2_{dataset}"] = {"agree": agree, "n": len(gold)}

    # -- prediction ----------------------------------------------------------------------

    def predict(self, source: str, dataset: str, variant_rules: tuple[str, ...] | None, system: str) -> dict:
        spans = self.spans[(source, dataset)]
        texts = dict(self.texts[dataset])
        labels, fired = {}, {}
        for key in sorted(spans):
            if variant_rules is None:
                labels[key] = self.P.pipe_predict(self.heur, texts[key], spans[key])[0]
            else:
                labels[key], trace = self.C.ctx_predict(self.heur, self.index, texts[key], spans[key], variant_rules)
                fired[key] = trace["fired"]
        if system is not None:
            self.predictions[(source, system, dataset)] = labels
            if variant_rules is not None:
                self.fired[(source, dataset)] = fired
        return labels

    def select(self) -> None:
        P, C = self.P, self.C
        dev = self.sets["t1_synth_dev"]
        gold = dict(zip(dev["key"], dev["gold_system"]))  # dev labels: selection only
        keys = sorted(gold)
        base = self.predict("HEUR-JW", "synth_dev", None, None)
        base_metrics = P.t1_metrics([gold[k] for k in keys], [base[k] for k in keys])
        variant_metrics = {}
        self.dev_rows = [_metric_row("T1-PIPE", (), base_metrics)]
        for name, rules in C.VARIANTS.items():
            labels = self.predict("HEUR-JW", "synth_dev", rules, None)
            variant_metrics[name] = P.t1_metrics([gold[k] for k in keys], [labels[k] for k in keys])
            self.dev_rows.append(_metric_row(name, rules, variant_metrics[name]))
        self.chosen, self.trials = C.select_variant(variant_metrics, base_metrics)
        self.chosen_rules = C.VARIANTS.get(self.chosen)
        for row in self.dev_rows:
            trial = next((t for t in self.trials if t["variant"] == row["variant"]), None)
            row["admissible"] = None if trial is None else trial["admissible"]
            row["selected"] = row["variant"] == self.chosen

    def declare(self) -> None:
        self.manifest = {
            "script_version": SCRIPT_VERSION,
            "status": "DECLARED_BEFORE_SCORING",
            "declared_at": now_iso(),
            "work_package": "A1 (17h_agent_prompts_improve_batch1.md)",
            "seeds": {"ci_bootstrap": CI_SEED, "t1_sets": 20261015},
            "n_resamples": self.resamples,
            "rule_versions": {"t1_context": self.C.RULE_VERSION, "t1_pipeline": self.P.RULE_VERSION,
                              "t1_situations": self.S.RULE_VERSION, "heur_jw": self.heur.RULE_VERSION},
            "rules": {
                "R_PROV": "old district (span or free district-prefixed segment, every reading) outside the old province "
                          "named by the rightmost province span but inside the new province of that name (gazetteer "
                          "edges) -> province moi, district cu",
                "R_SHAPE": "ward span with cu and moi contenders and no district evidence in the string -> ward moi",
                "R_HOMONYM": "ward span with cu and moi contenders next to a resolved old district, and an edge links an "
                             "old ward of that district to a moi contender -> ward moi",
                "combination": "after the rules, the T1-PIPE system rule: cu+moi -> Lai, one system -> it, none -> khong_ro",
            },
            "candidate_variants": {name: list(rules) for name, rules in self.C.VARIANTS.items()},
            "selection_set": "t1_synth_dev (273 rows: cu 8 / moi 29 / Lai 236), HEUR-JW spans",
            "selection_rule": self.C.SELECTION_RULE,
            "selection_trials": self.trials,
            "selected_variant": self.chosen,
            "selected_rules": list(self.chosen_rules or ()),
            "selection_reason": _selection_reason(self.chosen, self.trials),
            "span_sources": {
                "HEUR-JW": "spans of the locked HEUR-JW (parse_spans) on the synthetic sets; frozen Sprint 3 HEUR-JW "
                           "predictions on the test split",
                "CRF-INDEP": "WP2 run work/crf_indep_spans.jsonl (synth_eval, data06) and frozen Sprint 3 CRF-INDEP "
                             "predictions (test); not run again; no dev spans, the HEUR-JW dev choice is applied",
                "ORACLE": "gold ward/district/province fields located in the text (synthetic) and gold T0 spans (test); "
                          "upper bound only, never part of the system comparison",
            },
            "systems": {PIPE: "t1_pipeline.pipe_predict on the span source (WP2 rule, unchanged)",
                        CTX: "t1_context.ctx_predict with the selected rules on the same spans"},
            "columns": {name: {"dataset": d, "subset": f, "label": label} for name, (d, f, label) in COLUMNS.items()},
            "statistics": {
                "ci": "percentile cluster bootstrap over WP2 clusters (admin_group_key), per-cluster count matrices, "
                      f"B = {self.resamples}, seed {CI_SEED}",
                "paired": "T1-PIPE-CTX vs T1-PIPE on the same spans: cluster paired bootstrap of the accuracy (and "
                          "macro-F1) difference, exact McNemar on correct/wrong",
                "abstention": "khong_ro counts as wrong",
            },
            "inference_contract": "rules read the text, the span offsets/labels and the locked gazetteer; gold_*, "
                                  "KieuLai and tags are read only for scoring and for ORACLE spans",
            "test_usage": "Sprint 3 test is POST_HOC_SECONDARY; nothing is selected on it",
            "inputs_sha256": dict(sorted(self.inputs.items())),
            "code_sha256": {name: sha256_file(REPO / name) for name in SOURCE_FILES},
            "python": platform.python_version(),
            "reproduction_checks": self.checks,
            "rows_in": {d: len(self.texts[d]) for d in self.texts},
        }
        self.out.mkdir(parents=True)
        (self.out / "tables").mkdir()
        dump_json(self.out / "run_manifest.json", self.manifest)

    # -- scoring -------------------------------------------------------------------------

    def column_gold(self, column: str):
        dataset, flag, _ = COLUMNS[column]
        gold = self.gold[dataset]
        return dataset, (gold[gold[flag]].reset_index(drop=True) if flag else gold)

    def score_cell(self, source: str, system: str, column: str) -> tuple[dict, dict]:
        P, np, stats = self.P, self.np, self.stats
        dataset, gold = self.column_gold(column)
        labels = [self.predictions[(source, system, dataset)][k] for k in gold["key"]]
        golds = gold["gold_system"].tolist()
        metrics = P.t1_metrics(golds, labels)
        row = {"span_source": source, "system": system, "column": column, "column_label": COLUMNS[column][2],
               "role": "ORACLE_UPPER_BOUND" if source == "ORACLE" else "MAIN", **_flat_metrics(metrics),
               "n_clusters": int(gold["cluster"].nunique())}
        units = P.to_units(golds, labels)
        grouped = P.aggregate_by_cluster(units, gold["cluster"].tolist())
        ids = np.arange(len(grouped))
        kwargs = {"n_resamples": self.resamples, "seed": CI_SEED}
        ci = {"accuracy": stats.cluster_bootstrap_ci(P.accuracy_stat, grouped, ids, **kwargs)}
        multi = metrics["classes_with_support"] > 1
        if multi:
            ci["macro_f1"] = stats.cluster_bootstrap_ci(P.macro_f1_stat, grouped, ids, **kwargs)
        ci["lai_recall"] = stats.cluster_bootstrap_ci(P.class_recall_stat("Lai"), grouped, ids, **kwargs)
        for name, result in ci.items():
            row.update(m68._ci_fields(result, name))
        detail = {"metrics": metrics, "ci": ci}
        if system == CTX:
            ref_labels = [self.predictions[(source, PIPE, dataset)][k] for k in gold["key"]]
            ref_metrics = P.t1_metrics(golds, ref_labels)
            ref_grouped = P.aggregate_by_cluster(P.to_units(golds, ref_labels), gold["cluster"].tolist())
            delta = stats.paired_bootstrap_delta(P.accuracy_stat, grouped, ref_grouped, cluster_ids=ids, **kwargs)
            b = sum(p == g and r != g for p, r, g in zip(labels, ref_labels, golds))
            c = sum(p != g and r == g for p, r, g in zip(labels, ref_labels, golds))
            mcnemar = stats.mcnemar_exact(b, c)
            row.update({"delta_acc_vs_pipe": metrics["accuracy"] - ref_metrics["accuracy"],
                        **m68._ci_fields(delta, "delta_acc"), "delta_acc_prop_le_0": delta.get("prop_delta_le_0"),
                        "mcnemar_b_ctx_only_correct": b, "mcnemar_c_pipe_only_correct": c,
                        "mcnemar_p": mcnemar.get("p_value"), "mcnemar_status": mcnemar.get("status"),
                        "changed": sum(p != r for p, r in zip(labels, ref_labels))})
            detail["paired_vs_pipe"] = {"accuracy": delta, "mcnemar": mcnemar}
            if multi:
                delta_f1 = stats.paired_bootstrap_delta(P.macro_f1_stat, grouped, ref_grouped, cluster_ids=ids,
                                                        **kwargs)
                row.update({"delta_macro_f1_vs_pipe": metrics["macro_f1"] - ref_metrics["macro_f1"],
                            **m68._ci_fields(delta_f1, "delta_macro_f1")})
                detail["paired_vs_pipe"]["macro_f1"] = delta_f1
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
                for value, selector in groups.items():
                    part = gold[selector.astype(bool)]
                    base = {"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                            "group": value, "n": len(part)}
                    if len(part) == 0:
                        rows.append({**base, "status": self.P.NOT_EVALUABLE_NO_SUPPORT})
                        continue
                    pipe = self.predictions[(source, PIPE, dataset)]
                    ctx = self.predictions[(source, CTX, dataset)]
                    g = part["gold_system"].tolist()
                    p_ok = sum(pipe[k] == x for k, x in zip(part["key"], g))
                    c_ok = sum(ctx[k] == x for k, x in zip(part["key"], g))
                    rows.append({**base, "status": "OK", "pipe_correct": p_ok, "pipe_accuracy": p_ok / len(part),
                                 "ctx_correct": c_ok, "ctx_accuracy": c_ok / len(part), "delta_correct": c_ok - p_ok,
                                 "helped": sum(pipe[k] != x and ctx[k] == x for k, x in zip(part["key"], g)),
                                 "harmed": sum(pipe[k] == x and ctx[k] != x for k, x in zip(part["key"], g))})
        return rows

    def harm_rows(self) -> tuple[list[dict], list[dict]]:
        transitions, summary = [], []
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                gold = dict(zip(self.gold[dataset]["key"], self.gold[dataset]["gold_system"]))
                pipe = self.predictions[(source, PIPE, dataset)]
                ctx = self.predictions[(source, CTX, dataset)]
                fired = self.fired[(source, dataset)]
                counts = Counter((gold[k], pipe[k], ctx[k], "+".join(fired[k]) or "-") for k in gold if pipe[k] != ctx[k])
                for (g, p, c, rules), n in sorted(counts.items()):
                    effect = "HELPED" if c == g else "HARMED" if p == g else "WRONG_TO_WRONG"
                    transitions.append({"span_source": source, "dataset": dataset, "column_label": _label(dataset),
                                        "gold_system": g, "pipe_prediction": p, "ctx_prediction": c,
                                        "rules_fired": rules, "effect": effect, "n": n})
                for label in self.P.CLASSES:
                    keys = [k for k in gold if gold[k] == label]
                    rule_counts = Counter(r for k in keys for r in fired[k])
                    summary.append({
                        "span_source": source, "dataset": dataset, "column_label": _label(dataset),
                        "gold_system": label, "n": len(keys),
                        "status": "OK" if keys else self.P.NOT_EVALUABLE_NO_SUPPORT,
                        "changed": sum(pipe[k] != ctx[k] for k in keys),
                        "helped": sum(pipe[k] != label and ctx[k] == label for k in keys),
                        "harmed": sum(pipe[k] == label and ctx[k] != label for k in keys),
                        "harmed_to_lai": sum(pipe[k] == label and ctx[k] == "Lai" for k in keys) if label != "Lai" else 0,
                        "wrong_to_lai": sum(ctx[k] == "Lai" and pipe[k] != "Lai" for k in keys) if label != "Lai" else 0,
                        "fired_R_PROV": rule_counts["R_PROV"], "fired_R_SHAPE": rule_counts["R_SHAPE"],
                        "fired_R_HOMONYM": rule_counts["R_HOMONYM"]})
        return transitions, summary

    def variant_rows(self) -> list[dict]:
        """All candidate variants on HEUR-JW spans, after the lock (diagnostic, no CI)."""
        rows = []
        for dataset in SCORED:
            gold = self.gold[dataset]
            golds = gold["gold_system"].tolist()
            for name, rules in [("T1-PIPE", None), *self.C.VARIANTS.items()]:
                labels = self.predict("HEUR-JW", dataset, rules, None)
                metrics = self.P.t1_metrics(golds, [labels[k] for k in gold["key"]])
                role = ("BASELINE" if rules is None else "SELECTED" if name == self.chosen
                        else "NOT_SELECTED_DIAGNOSTIC")
                rows.append({"dataset": dataset, "column_label": _label(dataset), "role": role,
                             **_metric_row(name, rules or (), metrics)})
        return rows

    def run(self) -> None:
        for source in SPAN_SOURCES:
            for dataset in SCORED:
                self.predict(source, dataset, None, PIPE)
                self.predict(source, dataset, self.chosen_rules or (), CTX)
        main, detail = [], {}
        for source in SPAN_SOURCES:
            for system in (PIPE, CTX):
                for column in COLUMNS:
                    row, info = self.score_cell(source, system, column)
                    main.append(row)
                    detail[f"{source}|{system}|{column}"] = info
        situations = self.situation_rows()
        transitions, harm = self.harm_rows()
        variants = self.variant_rows()
        tables = self.out / "tables"
        outputs = {
            "tables/main.csv": write_csv(tables / "main.csv", main, MAIN_COLUMNS),
            "tables/by_situation.csv": write_csv(tables / "by_situation.csv", situations, SITUATION_COLUMNS),
            "tables/harm_transitions.csv": write_csv(tables / "harm_transitions.csv", transitions, TRANSITION_COLUMNS),
            "tables/harm_summary.csv": write_csv(tables / "harm_summary.csv", harm, HARM_COLUMNS),
            "tables/dev_selection.csv": write_csv(tables / "dev_selection.csv", self.dev_rows, VARIANT_COLUMNS),
            "tables/variants_diagnostic.csv": write_csv(tables / "variants_diagnostic.csv", variants,
                                                        ["dataset", "column_label", "role", *VARIANT_COLUMNS]),
        }
        count = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for source in SPAN_SOURCES:
                for system in (PIPE, CTX):
                    for dataset in SCORED:
                        labels = self.predictions[(source, system, dataset)]
                        for key in sorted(labels):
                            row = {"dataset": dataset, "key": key, "span_source": source, "system": system,
                                   "predicted_system": labels[key]}
                            if system == CTX:
                                row["rules_fired"] = self.fired[(source, dataset)][key]
                            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                            count += 1
        outputs["predictions.jsonl"] = {"rows": count}
        dump_json(self.out / "metrics.json", {"selected_variant": self.chosen, "cells": detail,
                                              "reproduction_checks": self.checks})
        outputs["metrics.json"] = {}
        for name, info in outputs.items():
            info["sha256"] = sha256_file(self.out / name)
        self.manifest.update({"status": "COMPLETE", "finished_at": now_iso(), "outputs": outputs,
                              "rows_scored": {c: len(self.column_gold(c)[1]) for c in COLUMNS}})
        dump_json(self.out / "run_manifest.json", self.manifest)
        print(json.dumps({"selected": self.chosen, "outputs": {k: v.get("rows") for k, v in outputs.items()}},
                         ensure_ascii=False))


def _find_key(payload, name):
    if isinstance(payload, dict):
        if name in payload:
            return payload[name]
        for value in payload.values():
            found = _find_key(value, name)
            if found is not None:
                return found
    elif isinstance(payload, list):
        for value in payload:
            found = _find_key(value, name)
            if found is not None:
                return found
    return None


def _label(dataset: str) -> str:
    return "POST_HOC_SECONDARY" if dataset == "s3_test" else "STRESS_TRACK"


def _recall(metrics: dict, label: str):
    per = metrics["per_class"][label]
    return per["recall"] if per["support"] else "NOT_EVALUABLE_NO_SUPPORT"


def _flat_metrics(metrics: dict) -> dict:
    lai = metrics["per_class"]["Lai"]
    return {"n": metrics["n"], "correct": metrics["correct"], "accuracy": metrics["accuracy"],
            "macro_f1": metrics["macro_f1"], "support_cu": metrics["per_class"]["cu"]["support"],
            "recall_cu": _recall(metrics, "cu"), "support_moi": metrics["per_class"]["moi"]["support"],
            "recall_moi": _recall(metrics, "moi"), "lai_support": lai["support"], "lai_tp": lai["tp"],
            "lai_predicted": lai["predicted"],
            "lai_precision": lai["precision"] if lai["predicted"] else "NOT_EVALUABLE_NO_PREDICTION",
            "lai_recall": _recall(metrics, "Lai"), "abstain_count": metrics["abstain_count"]}


def _metric_row(name: str, rules, metrics: dict) -> dict:
    return {"variant": name, "rules": "+".join(rules) or "-", **_flat_metrics(metrics)}


def _selection_reason(chosen: str, trials: list[dict]) -> str:
    if chosen == "NONE":
        return "no variant kept cu and moi dev recall at the T1-PIPE level; T1-PIPE is kept"
    best = next(t for t in trials if t["variant"] == chosen)
    return (f"{chosen} is admissible (dev cu recall {best['dev_recall_cu']:.4f}, moi recall "
            f"{best['dev_recall_moi']:.4f}, not below T1-PIPE) and has the highest dev Lai recall "
            f"({best['dev_recall_lai']:.4f}) among admissible variants; dev has only 8 cu rows, so the cu guard is weak")


FLAT = ["n", "correct", "accuracy", "macro_f1", "support_cu", "recall_cu", "support_moi", "recall_moi",
        "lai_support", "lai_tp", "lai_predicted", "lai_precision", "lai_recall", "abstain_count"]
VARIANT_COLUMNS = ["variant", "rules", "admissible", "selected", *FLAT]
MAIN_COLUMNS = [
    "span_source", "system", "column", "column_label", "role", *FLAT, "n_clusters",
    "accuracy_ci_low", "accuracy_ci_high", "accuracy_ci_status", "macro_f1_ci_low", "macro_f1_ci_high",
    "macro_f1_ci_status", "lai_recall_ci_low", "lai_recall_ci_high", "lai_recall_ci_status", "changed",
    "delta_acc_vs_pipe", "delta_acc_ci_low", "delta_acc_ci_high", "delta_acc_ci_status", "delta_acc_prop_le_0",
    "delta_macro_f1_vs_pipe", "delta_macro_f1_ci_low", "delta_macro_f1_ci_high", "delta_macro_f1_ci_status",
    "mcnemar_b_ctx_only_correct", "mcnemar_c_pipe_only_correct", "mcnemar_p", "mcnemar_status",
]
SITUATION_COLUMNS = ["span_source", "dataset", "column_label", "group", "status", "n", "pipe_correct", "pipe_accuracy",
                     "ctx_correct", "ctx_accuracy", "delta_correct", "helped", "harmed"]
TRANSITION_COLUMNS = ["span_source", "dataset", "column_label", "gold_system", "pipe_prediction", "ctx_prediction",
                      "rules_fired", "effect", "n"]
HARM_COLUMNS = ["span_source", "dataset", "column_label", "gold_system", "status", "n", "changed", "helped", "harmed",
                "harmed_to_lai", "wrong_to_lai", "fired_R_PROV", "fired_R_SHAPE", "fired_R_HOMONYM"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=DEFAULT_RESAMPLES)
    args = parser.parse_args(argv)
    out = guard_output_dir(args.output)
    run = ContextRun(out, args.resamples)
    run.load()
    run.build_spans()
    run.select()
    run.declare()  # manifest with the selected variant is on disk before any non-dev scoring
    run.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
