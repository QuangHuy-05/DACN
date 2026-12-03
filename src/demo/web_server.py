"""Giao diện web cục bộ cho demo T0 -> T1 -> T2 (chỉ lớp giao diện; không đổi logic pipeline).

Chỉ thư viện chuẩn; bind 127.0.0.1; không ghi log địa chỉ ra đĩa; không CDN.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from src.demo import pipeline as P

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


def analyze_text(text: object) -> tuple[int, dict]:
    """Trả (mã HTTP, JSON). Cùng cấu trúc P.run(..., t0_model='heur')."""
    if not isinstance(text, str) or not text.strip():
        return 400, {"error": "Chuỗi địa chỉ rỗng."}
    if len(text.strip()) > WEB_MAX_CHARS:
        return 400, {"error": f"Chuỗi địa chỉ dài {len(text.strip())} ký tự, quá giới hạn {WEB_MAX_CHARS}."}
    try:
        value = P.validate_input(text)
        res = get_resources()
        spans = P.heur_spans(res.heur, value)
        return 200, P.analyze(res, value, P.T0_HEUR, spans, False)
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
        code, payload = analyze_text(text)
        self._json(code, payload)

    def log_message(self, *args) -> None:  # không ghi log (địa chỉ) ra đĩa/stderr
        pass


def make_server(port: int = PORT) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((HOST, port), Handler)
