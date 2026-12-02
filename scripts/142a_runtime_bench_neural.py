"""R1: runtime of the frozen PhoBERT-CRF (T0) on CPU.  Run in the neural runtime, own process:

    OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1 \
        data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python scripts/142a_runtime_bench_neural.py

Same checkpoint and adapter path as scripts/141a (pcrf_seed42).  Times load, batch-1 latency, batch 16/32
throughput and peak RSS on a fixed text-only sample.  No gold, no label is read.  Writes interim spans of the
sample (addresses; gitignored) and timing JSON; the repository output holds numbers only.
"""
from __future__ import annotations

import importlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
CODE_ROOT = Path(os.environ.get("DACN_CODE_ROOT", REPO))
sys.path.insert(0, str(CODE_ROOT))
import importlib.util  # noqa: E402


def _load_pure(name: str):
    """Stdlib-only helpers from THIS checkout (CODE_ROOT may be an older checkout without them)."""
    spec = importlib.util.spec_from_file_location(name, REPO / "src/evaluation" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = _load_pure("s5_runtime")
normalize_address_province = _load_pure("s5_province_alias").normalize_address_province

BASE = REPO / "data/interim/sprint05/s4_bidv"
OUT_INTERIM = REPO / "data/interim/sprint05/runtime_bench"
BATCHES = (16, 32)


def batch_parse(adapter, texts):
    """Batched forward + CRF decode (same operations as adapter.parse_spans, padded batch)."""
    import torch
    from src.evaluation.span_features import BIO_LABELS
    from src.modeling.alignment import decode_tags
    alignments = [adapter.processor.align_text(t) for t in texts]
    pad = getattr(adapter.processor.tokenizer, "pad_token_id", 1)
    width = max(len(a.input_ids) for a in alignments)
    ids = torch.full((len(texts), width), pad, dtype=torch.long)
    mask = torch.zeros((len(texts), width), dtype=torch.long)
    for i, a in enumerate(alignments):
        ids[i, :len(a.input_ids)] = torch.tensor(a.input_ids)
        mask[i, :len(a.input_ids)] = 1
    with torch.no_grad():
        result = adapter.model(ids, mask, [a.unit_to_model for a in alignments])
        paths = adapter.model.crf.decode(result["emissions"], result["mask"])
    return [[(s.start, s.end, s.label) for s in decode_tags(a, [BIO_LABELS[j] for j in p])[0]]
            for a, p in zip(alignments, paths)]


def main() -> int:
    import torch
    s70 = importlib.import_module("scripts.70_run_multiseed_local")
    os.environ["PATH"] = str(s70.JAVA_BIN) + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("JAVA_HOME", str(s70.JAVA_BIN.parent))
    s70._set_threads()
    texts = R.build_sample(BASE / "candidates.csv", normalize_address_province)
    warm = texts[:R.WARMUP]
    run_dir = s70.INTERIM / s70.run_name("pcrf", 42)
    config = s70.inference_config("pcrf", 42, "pcrf", run_dir)
    module, name = config["adapter_factory"].split(":")
    rss_before = R.peak_rss_mb()
    t0 = time.perf_counter()
    adapter = getattr(importlib.import_module(module), name)(**config["adapter_kwargs"])
    load_s = time.perf_counter() - t0
    rss_after_load = R.peak_rss_mb()
    # Texts the segmenter alignment rejects (the adapter abstains on them) are counted and left out of the timed
    # set, so batch-1 and batch-N runs time exactly the same addresses.
    test, rejected = [], 0
    for t in texts:
        try:
            adapter.processor.align_text(t)
            test.append(t)
        except ValueError:
            rejected += 1
    for t in warm:
        adapter.parse_spans(t)
    batch_parse(adapter, warm[:16])
    per_repeat, spans_out = [], None
    for rep in range(R.REPEATS):
        lat, spans = [], []
        for t in test:
            s = time.perf_counter()
            out = adapter.parse_spans(t)
            lat.append(time.perf_counter() - s)
            spans.append([{"start": x.start, "end": x.end, "label": x.label} for x in out.spans])
        row = {"repeat": rep + 1, **R.latency_summary(lat), "throughput_b1_per_s": R.throughput(len(test), sum(lat))}
        for b in BATCHES:
            s = time.perf_counter()
            for i in range(0, len(test), b):
                batch_parse(adapter, test[i:i + b])
            row[f"throughput_b{b}_per_s"] = R.throughput(len(test), time.perf_counter() - s)
        per_repeat.append(row)
        spans_out = spans
    # Batch consistency check: padded batches must give the same spans as batch 1.
    agree = 0
    for i in range(0, len(test), 32):
        got = batch_parse(adapter, test[i:i + 32])
        for j, g in enumerate(got):
            agree += g == [(x["start"], x["end"], x["label"]) for x in spans_out[i + j]]
    result = {
        "component": "T0 PhoBERT-CRF (pcrf_seed42, frozen)", "n": len(test), "sample_size": len(texts), "alignment_rejected": rejected, "warmup": len(warm), "repeats": R.REPEATS,
        "threads": s70.THREADS, "torch": torch.__version__, "torch_num_threads": torch.get_num_threads(),
        "load_s": load_s, "rss_peak_mb_after_load": rss_after_load, "rss_peak_mb_end": R.peak_rss_mb(),
        "rss_before_mb": rss_before, "per_repeat": per_repeat,
        "median": {k: statistics.median(r[k] for r in per_repeat) for k in per_repeat[0] if k != "repeat"},
        "batch32_spans_equal_batch1": agree, "batch32_checked": len(test),
    }
    OUT_INTERIM.mkdir(parents=True, exist_ok=True)
    (OUT_INTERIM / "neural_timing.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    # One line per process run (load time and peak RSS need a fresh process each time).
    with (OUT_INTERIM / "neural_runs.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({"load_s": load_s, "rss_peak_mb_after_load": rss_after_load,
                                 "rss_peak_mb_end": R.peak_rss_mb(), "median": result["median"],
                                 "n": len(test), "alignment_rejected": rejected,
                                 "batch32_spans_equal_batch1": agree}) + "\n")
    with (OUT_INTERIM / "sample_spans.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for t, sp in zip(test, spans_out):
            stream.write(json.dumps({"text": t, "spans": sp}, ensure_ascii=False) + "\n")
    print(json.dumps(result["median"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
