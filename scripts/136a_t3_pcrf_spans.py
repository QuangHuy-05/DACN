"""A5b step 2: PhoBERT-CRF spans for every unique old/new string of the A5 pairs (neural runtime, own process).

    DACN_CODE_ROOT=/mnt/d/DACN OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1 \
        data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python scripts/136a_t3_pcrf_spans.py
Input : data/interim/sprint05/a5b/pcrf_input.jsonl  (written by 136_t3_pcrf.py prepare)
Output: data/interim/sprint05/a5b/pcrf_spans.jsonl  (interim, gitignored; resumable)
Same adapter path as script 132a; checkpoint pcrf_seed42 unchanged.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CODE_ROOT = Path(os.environ.get("DACN_CODE_ROOT", REPO))
sys.path.insert(0, str(CODE_ROOT))
OUT = REPO / "data/interim/sprint05/a5b"


def main() -> int:
    s70 = importlib.import_module("scripts.70_run_multiseed_local")
    os.environ["PATH"] = str(s70.JAVA_BIN) + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("JAVA_HOME", str(s70.JAVA_BIN.parent))
    s70._set_threads()
    run_dir = s70.INTERIM / s70.run_name("pcrf", 42)
    config = s70.inference_config("pcrf", 42, "pcrf", run_dir)
    module, name = config["adapter_factory"].split(":")
    adapter = getattr(importlib.import_module(module), name)(**config["adapter_kwargs"])
    rows = [json.loads(x) for x in (OUT / "pcrf_input.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    target = OUT / "pcrf_spans.jsonl"
    done = set()
    if target.exists():
        done = {json.loads(x)["key"] for x in target.read_text(encoding="utf-8").splitlines() if x.strip()}
    started = time.perf_counter()
    with target.open("a", encoding="utf-8", newline="\n") as stream:
        for i, item in enumerate(rows):
            if item["key"] in done:
                continue
            out = adapter.parse_spans(item["text"], sample_id=item["key"])
            stream.write(json.dumps({"key": item["key"], "status": out.status,
                                     "spans": [{"start": s.start, "end": s.end, "label": s.label} for s in out.spans]},
                                    ensure_ascii=False) + "\n")
            if i % 100 == 0:
                stream.flush()
                print(f"{i}/{len(rows)} {time.perf_counter() - started:.0f}s", flush=True)
    print("done", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
