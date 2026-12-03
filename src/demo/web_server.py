"""Giao diện web cục bộ cho demo T0 -> T1 -> T2 (chỉ lớp giao diện; không đổi logic pipeline).

Chỉ thư viện chuẩn; bind 127.0.0.1; không ghi log địa chỉ ra đĩa; không CDN.
"""

from __future__ import annotations

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from src.demo import pipeline as P
from src.demo.neural_worker import NeuralWorker

HOST = "127.0.0.1"
PORT = 8090
WEB_MAX_CHARS = 300
INDEX_PATH = Path(__file__).resolve().parent / "web" / "index.html"
REPO = Path(__file__).resolve().parents[2]

_lock = threading.Lock()
_resources: P.DemoResources | None = None


def get_resources() -> P.DemoResources:
    """Nạp HEUR-JW + bảng T2 một lần (giống P.run, chỉ khác là dùng lại)."""
    global _resources
    with _lock:
        if _resources is None:
            _resources = P.load_resources(REPO)
        return _resources


_worker: NeuralWorker | None = None

MODEL_PCRF, MODEL_HEUR = "pcrf", "heur"
M2_NOTE = ("Chế độ M2 đầy đủ (lớp hình học) chạy theo lô, chưa phục vụ từng yêu cầu; "
           "T2 ở đây là tra bảng theo tên đơn vị.")


def set_worker(worker: NeuralWorker | None) -> None:
    global _worker
    _worker = worker


def get_worker() -> NeuralWorker | None:
    return _worker


def status() -> dict:
    info = _worker.status() if _worker is not None else {"state": "off", "message": "Tiến trình neural không bật.", "load_s": None}
    return {"neural": info, "m2_note": M2_NOTE}


def analyze_text(text: object, model: object = MODEL_HEUR) -> tuple[int, dict]:
    """Trả (mã HTTP, JSON). Chế độ luật: cùng cấu trúc P.run(..., t0_model='heur') cộng khóa 'meta'.

    model='pcrf': span từ PhoBERT-CRF (tiến trình con); chưa sẵn sàng hoặc lỗi -> tự lùi về HEUR-JW, ghi cảnh báo.
    """
    if not isinstance(text, str) or not text.strip():
        return 400, {"error": "Chuỗi địa chỉ rỗng."}
    if len(text.strip()) > WEB_MAX_CHARS:
        return 400, {"error": f"Chuỗi địa chỉ dài {len(text.strip())} ký tự, quá giới hạn {WEB_MAX_CHARS}."}
    if model not in (MODEL_PCRF, MODEL_HEUR):
        return 400, {"error": "Mô hình phải là 'pcrf' hoặc 'heur'."}
    started = time.perf_counter()
    try:
        value = P.validate_input(text)
        res = get_resources()
        used, fallback = model, ""
        spans = None
        t0_start = time.perf_counter()
        if model == MODEL_PCRF:
            try:
                if _worker is None:
                    raise P.DemoError(P.EXIT_CRF_WORKER_FAILED, "Tiến trình neural không bật.")
                spans = _worker.parse(value)
            except P.DemoError as error:
                used, fallback = MODEL_HEUR, error.message
        if spans is None:
            t0_start = time.perf_counter()
            spans = P.heur_spans(res.heur, value)
        t0_ms = (time.perf_counter() - t0_start) * 1000
        report = P.analyze(res, value, P.T0_PCRF if used == MODEL_PCRF else P.T0_HEUR, spans, False)
        if fallback:
            report["warnings"].insert(0, {"code": "NEURAL_FALLBACK",
                                          "message": "Không dùng được PhoBERT-CRF, đã lùi về luật HEUR-JW: " + fallback})
        total_ms = (time.perf_counter() - started) * 1000
        report["meta"] = {"model_requested": model, "model_used": used, "fallback": bool(fallback),
                          "fallback_reason": fallback, "total_ms": round(total_ms, 1),
                          "t0_ms": round(t0_ms, 1)}
        return 200, report
    except P.DemoError as error:
        return 500 if error.code == P.EXIT_RESOURCE_MISSING else 400, {"error": error.message}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, payload: dict) -> None:
        self._send(code, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, INDEX_PATH.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/status":
            self._json(200, status())
        else:
            self._json(404, {"error": "Không tìm thấy."})

    def do_POST(self) -> None:
        if self.path != "/api/analyze":
            self._json(404, {"error": "Không tìm thấy."})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 4096:
                self._json(400, {"error": "Yêu cầu quá lớn."})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            text = data.get("text") if isinstance(data, dict) else None
        except (ValueError, UnicodeDecodeError):
            self._json(400, {"error": "JSON không hợp lệ."})
            return
        code, payload = analyze_text(text, data.get("model", MODEL_HEUR))
        self._json(code, payload)

    def log_message(self, *args) -> None:  # không ghi log (địa chỉ) ra đĩa/stderr
        pass


def make_server(port: int = PORT) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((HOST, port), Handler)
