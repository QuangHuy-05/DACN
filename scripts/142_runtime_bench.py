"""R1: CPU runtime and memory of the frozen components (no scoring, no label, no tuning).

WSL, main runtime (~/.venv_dacn):
    python -B scripts/142_runtime_bench.py            # all of: T1-PIPE, demo, T2 M2 (3 fresh processes each) + aggregate
    python -B scripts/142_runtime_bench.py --only t1  # one component
T0 PhoBERT-CRF is timed by scripts/142a_runtime_bench_neural.py in the neural runtime; run that first
(it also writes the 300-address sample spans used by T1-PIPE).  Aggregate reads its interim JSON.

Sample: 300 distinct address strings, seed 20261203, from the text columns of the BIDV candidate file
(a development set that is already used).  No answer column is opened.  Repository output holds numbers only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_runtime as R  # noqa: E402

INTERIM = REPO / "data/interim/sprint05/runtime_bench"
OUT = REPO / "data/processed/evaluation/sprint05/runtime_20261203_v1"
VIEW = INTERIM / "lf_view"
CANDIDATES = REPO / "data/interim/sprint05/s4_bidv/candidates.csv"


def sample_texts() -> list[str]:
    from src.evaluation.s5_province_alias import normalize_address_province
    return R.build_sample(CANDIDATES, normalize_address_province)


def timed_pass(fn, texts) -> list[float]:
    out = []
    for t in texts:
        s = time.perf_counter()
        fn(t)
        out.append(time.perf_counter() - s)
    return out


def lf_view() -> Path:
    """Data root for the frozen gazetteer hash check.

    This worktree is checked out with CRLF, so the frozen gazetteer files no longer match their SHA-256
    (AGENTS.md trap 1).  Hashes are checked on an LF copy made here; the frozen files are never edited.
    """
    import shutil
    rel = Path("data/processed/gazetteer")
    target = VIEW / rel
    if not (VIEW / "ready").exists():
        for f in (REPO / rel).rglob("*"):
            if not f.is_file():
                continue
            out = VIEW / rel / f.relative_to(REPO / rel)
            out.parent.mkdir(parents=True, exist_ok=True)
            raw = f.read_bytes()
            lf = raw.replace(bytes([13, 10]), bytes([10]))
            manifest = f.parent / "manifest.json"
            want = json.loads(manifest.read_text(encoding="utf-8")).get("output_sha256", {}).get(f.name) if manifest.exists() else None
            # Keep whichever line-ending variant matches the frozen manifest hash; otherwise copy unchanged.
            out.write_bytes(lf if want and hashlib.sha256(lf).hexdigest() == want
                            and hashlib.sha256(raw).hexdigest() != want else raw)
        (VIEW / "data").mkdir(exist_ok=True)
        link = VIEW / "data/interim"
        if not link.exists():
            link.symlink_to(REPO / "data/interim")
        (VIEW / "ready").write_text("ok")
    return VIEW


def worker_t1() -> dict:
    from src.evaluation import t1_pipeline as P
    spans_path = INTERIM / "sample_spans.jsonl"
    if not spans_path.exists():
        raise FileNotFoundError("run scripts/142a_runtime_bench_neural.py first: " + str(spans_path))
    rows = [json.loads(l) for l in spans_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    s = time.perf_counter()
    heur = P.load_locked_heur(lf_view())
    load_s = time.perf_counter() - s
    call = lambda r: P.pipe_predict(heur, r["text"], r["spans"])  # noqa: E731
    for r in rows[:R.WARMUP]:
        call(r)
    reps = [R.latency_summary(timed_pass(call, rows)) for _ in range(R.REPEATS)]
    return {"n": len(rows), "load_s": load_s, "per_repeat": reps, "rss_peak_mb": R.peak_rss_mb()}


def worker_demo() -> dict:
    from src.demo import pipeline as D
    texts = sample_texts()
    s = time.perf_counter()
    res = D.load_resources(lf_view())
    load_s = time.perf_counter() - s
    call = lambda t: D.analyze(res, t, D.T0_HEUR, D.heur_spans(res.heur, t))  # noqa: E731
    for t in texts[:R.WARMUP]:
        call(t)
    reps = [R.latency_summary(timed_pass(call, texts)) for _ in range(R.REPEATS)]
    return {"n": len(texts), "load_s": load_s, "per_repeat": reps, "rss_peak_mb": R.peak_rss_mb()}


def worker_m2() -> dict:
    """Stage-timed re-run of the frozen BIDV M2 answer path (scripts/141 answers) into a scratch folder.

    M2 has no per-address entry point: it is a batch over the 181 main rows (+ 18 other rows), so the unit is
    the whole batch.  New-side text only (the same projection as script 141); no label file is opened.
    """
    import importlib
    import os
    b = importlib.import_module("scripts.141_s4_bidv")
    s3 = b.s3mod()
    legacy = importlib.import_module("scripts.119_run_t2_a1_a4")
    s1 = importlib.import_module("scripts.120_s1_resolution_layer")
    cv0 = importlib.import_module("scripts.132_cv0_gates")
    stages: dict[str, float] = {}

    def wrap(owner, name, label):
        original = getattr(owner, name)

        def timed(*a, **k):
            s = time.perf_counter()
            try:
                return original(*a, **k)
            finally:
                stages[label] = stages.get(label, 0.0) + time.perf_counter() - s
        setattr(owner, name, timed)

    wrap(s3.C1, "recompute_answers", "infer_v6_s")
    wrap(s1, "geometry_catalog", "catalog_s")
    wrap(s1, "rebuild_geometry", "geometry_s")
    wrap(s1, "rebuild_row_layers", "row_layers_s")
    wrap(legacy.BUILDER, "resolve_dump_without_gold", "resolve_s")
    wrap(cv0, "evidence_for_row", "h2_evidence_s")
    scratch = INTERIM / f"m2_scratch_{os.getpid()}"
    b.ANSWERS = scratch
    start = time.perf_counter()
    b.answers()
    total = time.perf_counter() - start
    rows = len(json.loads((scratch / "answers_without_gold.json").read_text(encoding="utf-8"))["rows"])
    return {"rows": rows, "total_s": total, "stages": stages,
            "setup_other_s": total - sum(stages.values()), "rss_peak_mb": R.peak_rss_mb()}


def run_workers(kind: str, times: int = R.REPEATS) -> list[dict]:
    out = []
    for _ in range(times):
        done = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--worker", kind],
                              capture_output=True, text=True, encoding="utf-8", cwd=str(REPO))
        if done.returncode != 0:
            raise RuntimeError(kind + " worker failed: " + done.stderr[-800:])
        out.append(json.loads(done.stdout.strip().splitlines()[-1]))
    return out


def per_item(runs: list[dict]) -> dict:
    """Median over (process runs x in-process repeats) of p50/p95/mean."""
    reps = [r for run in runs for r in run["per_repeat"]]
    return {"n": runs[0]["n"], "process_runs": len(runs), "load_s": R.median([r["load_s"] for r in runs]),
            "p50_ms": R.median([r["p50_ms"] for r in reps]), "p95_ms": R.median([r["p95_ms"] for r in reps]),
            "mean_ms": R.median([r["mean_ms"] for r in reps]),
            "throughput_per_s": 1000.0 / R.median([r["mean_ms"] for r in reps]),
            # First timed pass of each process (after 20 warm-up items): the lru_cache of token lookups is
            # only partly filled; later passes reuse it.
            "first_pass_p50_ms": R.median([run["per_repeat"][0]["p50_ms"] for run in runs]),
            "first_pass_p95_ms": R.median([run["per_repeat"][0]["p95_ms"] for run in runs]),
            "first_pass_mean_ms": R.median([run["per_repeat"][0]["mean_ms"] for run in runs]),
            "rss_peak_mb": R.median([r["rss_peak_mb"] for r in runs])}


def machine() -> dict:
    def sh(cmd):
        return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()
    import pandas, shapely
    out = {"cpu": sh("lscpu | sed -n 's/^Model name: *//p'"), "logical_cpus": sh("nproc"),
           "wsl_memory": sh("free -m | sed -n 2p"), "kernel": platform.release(), "python": platform.python_version(),
           "pandas": pandas.__version__, "shapely": shapely.__version__, "gpu": "none (CPU only)"}
    try:
        import numpy
        out["numpy"] = numpy.__version__
    except ImportError:
        pass
    return out


def aggregate(only: str | None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    result: dict = {"seed": R.SEED, "sample_size": R.SAMPLE_SIZE, "warmup": R.WARMUP, "repeats": R.REPEATS,
                    "machine": machine(), "components": {}}
    neural = INTERIM / "neural_runs.jsonl"
    if neural.exists():
        runs = [json.loads(l) for l in neural.read_text(encoding="utf-8").splitlines() if l.strip()]
        med = lambda k: R.median([r["median"][k] for r in runs])  # noqa: E731
        result["components"]["T0_PHOBERT_CRF"] = {
            "n": runs[0]["n"], "alignment_rejected": runs[0]["alignment_rejected"], "process_runs": len(runs),
            "load_s_each_run": [r["load_s"] for r in runs], "load_s_median": R.median([r["load_s"] for r in runs]),
            "p50_ms": med("p50_ms"), "p95_ms": med("p95_ms"), "mean_ms": med("mean_ms"),
            "throughput_b1_per_s": med("throughput_b1_per_s"), "throughput_b16_per_s": med("throughput_b16_per_s"),
            "throughput_b32_per_s": med("throughput_b32_per_s"),
            "rss_peak_mb": R.median([r["rss_peak_mb_end"] for r in runs]),
            "batch32_equals_batch1": [r["batch32_spans_equal_batch1"] for r in runs]}
    if only in (None, "t1"):
        result["components"]["T1_PIPE"] = per_item(run_workers("t1"))
    if only in (None, "demo"):
        result["components"]["DEMO_NO_NEURAL"] = per_item(run_workers("demo"))
    if only in (None, "m2"):
        runs = run_workers("m2")
        result["components"]["T2_M2_BATCH"] = {
            "rows": runs[0]["rows"], "process_runs": len(runs), "total_s_each_run": [r["total_s"] for r in runs],
            "total_s_median": R.median([r["total_s"] for r in runs]),
            "per_row_s_median": R.median([r["total_s"] for r in runs]) / runs[0]["rows"],
            "stages_median_s": {k: R.median([r["stages"].get(k, 0.0) for r in runs]) for k in runs[0]["stages"]},
            "setup_other_median_s": R.median([r["setup_other_s"] for r in runs]),
            "rss_peak_mb": R.median([r["rss_peak_mb"] for r in runs])}
    target = OUT / ("runtime_metrics.json" if only is None else f"runtime_metrics_{only}.json")
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    with (OUT / "runtime_table.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["component", "load_s", "p50_ms", "p95_ms", "throughput_per_s", "rss_peak_mb"])
        for name, c in result["components"].items():
            w.writerow([name, c.get("load_s_median", c.get("load_s", "")), c.get("p50_ms", ""), c.get("p95_ms", ""),
                        c.get("throughput_per_s", c.get("throughput_b1_per_s", "")), round(c["rss_peak_mb"], 1)])
    print("wrote", target)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", choices=("t1", "demo", "m2"))
    ap.add_argument("--only", choices=("t1", "demo", "m2"))
    args = ap.parse_args()
    if args.worker:
        print(json.dumps({"t1": worker_t1, "demo": worker_demo, "m2": worker_m2}[args.worker]()))
        return 0
    aggregate(args.only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
