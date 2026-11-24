"""CV0 direction 1: PhoBERT-CRF span inference on NEW-side address strings only (Sprint 5).

Run with the neural runtime as its own process (numpy + torch, no pandas):
    OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1 \
        data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python scripts/132a_cv0_pcrf_spans.py

Env   : DACN_CODE_ROOT=/mnt/d/DACN (checkout that holds data/interim; locked code is imported from there)
Input : data/interim/sprint05/cv0/pcrf_input.jsonl   rows {"key", "text"} (text is the new address only)
Output: data/interim/sprint05/cv0/pcrf_spans.jsonl   rows {"key", "text", "spans", "status"} (interim, gitignored)
The frozen multiseed checkpoint pcrf_seed42 is loaded through the same adapter path as script 70; no
checkpoint, config or decoder is modified.  No gold, no old-side text is ever read here.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
# data/interim is a junction to the main checkout; locked modeling code takes repo-relative checkpoint paths,
# so run it from the checkout that physically holds data/interim (set DACN_CODE_ROOT) without changing it.
CODE_ROOT = Path(os.environ.get("DACN_CODE_ROOT", REPO))
sys.path.insert(0, str(CODE_ROOT))
OUT = REPO / "data/interim/sprint05/cv0"


def main() -> int:
    s70 = importlib.import_module("scripts.70_run_multiseed_local")
    os.environ["PATH"] = str(s70.JAVA_BIN) + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("JAVA_HOME", str(s70.JAVA_BIN.parent))
    s70._set_threads()
    run_dir = s70.INTERIM / s70.run_name("pcrf", 42)
    config = s70.inference_config("pcrf", 42, "pcrf", run_dir)
    module, name = config["adapter_factory"].split(":")
    adapter = getattr(importlib.import_module(module), name)(**config["adapter_kwargs"])
    rows = [json.loads(line) for line in (OUT / "pcrf_input.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    target = OUT / "pcrf_spans.jsonl"
    done = set()
    if target.exists():  # resume support: skip keys already written
        done = {json.loads(line)["key"] for line in target.read_text(encoding="utf-8").splitlines() if line.strip()}
    started = time.perf_counter()
    with target.open("a", encoding="utf-8", newline="\n") as stream:
        for i, item in enumerate(rows):
            if item["key"] in done:
                continue
            out = adapter.parse_spans(item["text"], sample_id=item["key"])
            stream.write(json.dumps({
                "key": item["key"], "text": item["text"], "status": out.status,
                "spans": [{"start": s.start, "end": s.end, "label": s.label} for s in out.spans]},
                ensure_ascii=False) + "\n")
            if i % 100 == 0:
                stream.flush()
                print(f"{i}/{len(rows)} {time.perf_counter() - started:.0f}s", flush=True)
    print("done", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
