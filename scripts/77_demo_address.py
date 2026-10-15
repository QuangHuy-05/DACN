"""Minimal demo CLI: address string -> T0 spans -> T1 system -> T2 candidate list.

    python -m scripts.77_demo_address "địa chỉ" [--t0 heur|crf] [--default] [--json]

CPU only; no neural adapter.  ``--t0 crf`` runs CRF-INDEP in its own runtime as
a child process (the same file with ``--crf-worker``); if the runtime or the
locked checkpoint is missing the command exits with a code and a message and
never falls back to HEUR-JW.  Exit codes: 0 ok, 2 bad input, 3 CRF runtime
missing, 4 CRF checkpoint missing/hash mismatch, 5 CRF worker failed, 6 other
resource missing.

Only the standard library is imported at module level so the file can run as
the CRF worker (the CRF runtime has neither numpy nor pandas).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
import sys

REPO = Path(__file__).resolve().parents[1]
CRF_CONFIG = Path("data/interim/modeling/sprint03/final_completion_20261005_v1/light_test_runs_v2/crf-indep/model_config.json")


def crf_worker(repo: Path) -> None:
    """Read ``{"text": ...}`` from stdin, print ``{"spans": [...]}`` (CRF-INDEP, text only)."""
    sys.path.insert(0, str(REPO))  # code always comes from this repo; ``repo`` is only the data root
    from src.evaluation.adapters.crf_adapter import IndependentCRFAdapter

    config = json.loads((repo / CRF_CONFIG).read_text(encoding="utf-8"))
    adapter = IndependentCRFAdapter(**{key: str(repo / value) for key, value in config["adapter_kwargs"].items()})
    text = json.loads(sys.stdin.read())["text"]  # only the string reaches the model
    out = adapter.parse_spans(text)
    spans = [{"start": s.start, "end": s.end, "label": s.label, "text": s.text} for s in out.spans]
    sys.stdout.write(json.dumps({"spans": spans, "python": platform.python_version()}, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Demo: T0 -> T1 -> T2 on one Vietnamese address string")
    parser.add_argument("address", nargs="?", help="chuỗi địa chỉ")
    parser.add_argument("--t0", choices=("heur", "crf"), default="heur", help="mô hình T0 (mặc định heur)")
    parser.add_argument("--default", action="store_true",
                        help="thêm gợi ý mặc định (DEFAULT-MAIN, chưa xác minh) khi có nhiều ứng viên")
    parser.add_argument("--json", action="store_true", help="in JSON thay vì văn bản")
    parser.add_argument("--repo", type=Path, default=REPO, help=argparse.SUPPRESS)
    parser.add_argument("--crf-worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.crf_worker:
        crf_worker(args.repo)
        return 0
    sys.path.insert(0, str(REPO))
    # Windows consoles may default to a legacy code page; the output is Vietnamese.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    from src.demo import pipeline

    if args.address is None:
        parser.error("thiếu chuỗi địa chỉ")
    try:
        report = pipeline.run(args.repo, args.address, args.t0, args.default)
    except pipeline.DemoError as error:
        print(f"LỖI: {error.message}", file=sys.stderr)
        return error.code
    print(pipeline.format_json(report) if args.json else pipeline.format_text(report))
    return pipeline.EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
