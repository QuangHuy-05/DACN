"""Tiến trình con bền của demo web: PhoBERT-CRF (pcrf_seed42, đóng băng) trong runtime neural.

Chạy bằng runtime neural (do src/demo/neural_worker.py khởi động; không chạy tay trừ khi kiểm thử):
    OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1 \
        data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python scripts/144a_demo_neural_worker.py

Nạp checkpoint bằng đúng đường adapter của scripts/141a và 142a (không đổi checkpoint, cấu hình hay bộ giải mã).
Giao thức stdin/stdout, mỗi dòng một JSON UTF-8:
    ra  : {"ready": true, "load_s": ...}                      (một lần, sau khi nạp xong)
    vào : {"id": ..., "text": "..."}
    ra  : {"id": ..., "status": "...", "spans": [{"start","end","label","text"}], "error": ""}
Thoát khi stdin đóng (tiến trình cha chết thì worker tự thoát, không mồ côi). Mọi thứ khác ghi ra stderr.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
CODE_ROOT = Path(os.environ.get("DACN_CODE_ROOT", REPO))
sys.path.insert(0, str(CODE_ROOT))


def main() -> int:
    # Giao thức đi qua một bản sao riêng của fd 1; fd 1 gốc chuyển sang stderr để log của thư viện (kể cả tiến
    # trình con như Java word segmenter ghi thẳng ra fd 1) không lẫn vào dòng JSON.
    out = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)
    sys.stdout = sys.stderr
    sys.stdin.reconfigure(encoding="utf-8")

    s70 = importlib.import_module("scripts.70_run_multiseed_local")
    os.environ["PATH"] = str(s70.JAVA_BIN) + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("JAVA_HOME", str(s70.JAVA_BIN.parent))
    s70._set_threads()
    run_dir = s70.INTERIM / s70.run_name("pcrf", 42)
    config = s70.inference_config("pcrf", 42, "pcrf", run_dir)
    module, name = config["adapter_factory"].split(":")
    started = time.perf_counter()
    adapter = getattr(importlib.import_module(module), name)(**config["adapter_kwargs"])
    out.write(json.dumps({"ready": True, "load_s": round(time.perf_counter() - started, 2)}) + "\n")
    out.flush()

    for line in sys.stdin:
        if not line.strip():
            continue
        request = json.loads(line)
        text = request["text"]
        try:
            result = adapter.parse_spans(text, sample_id=str(request.get("id", "")))
            reply = {"id": request.get("id"), "status": result.status, "error": result.error or "",
                     "spans": [{"start": s.start, "end": s.end, "label": s.label, "text": text[s.start:s.end]}
                               for s in result.spans]}
        except Exception as error:  # một yêu cầu lỗi không làm sập worker
            reply = {"id": request.get("id"), "status": "error", "error": f"{type(error).__name__}: {error}", "spans": []}
        out.write(json.dumps(reply, ensure_ascii=False) + "\n")
        out.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
