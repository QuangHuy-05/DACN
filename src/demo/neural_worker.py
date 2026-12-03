"""Quản lý tiến trình con PhoBERT-CRF cho demo web (chỉ thư viện chuẩn; không import torch).

Web server chạy trong runtime chính; PhoBERT chỉ chạy trong runtime neural nên đặt ở tiến trình con bền,
nạp một lần (~97 s), giao tiếp JSON từng dòng qua stdin/stdout. Mọi lỗi -> DemoError; trạng thái chuyển
sang "unavailable" và tầng web tự lùi về luật.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time

from src.demo.pipeline import DemoError, EXIT_CRF_RUNTIME_MISSING, EXIT_CRF_WORKER_FAILED

NEURAL_RUNTIME = Path("data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python")
WORKER_SCRIPT = Path("scripts/144a_demo_neural_worker.py")
LOAD_TIMEOUT_S = 1800
REQUEST_TIMEOUT_S = 60

STATE_OFF, STATE_LOADING, STATE_READY, STATE_UNAVAILABLE = "off", "loading", "ready", "unavailable"


class NeuralWorker:
    def __init__(self, repo: Path) -> None:
        self.repo = Path(repo)
        self.state = STATE_OFF
        self.message = ""
        self.load_s: float | None = None
        self._proc: subprocess.Popen | None = None
        self._stderr = None
        self._lock = threading.Lock()
        self._next_id = 0

    def start(self) -> None:
        """Khởi động tiến trình con và trả về ngay; trạng thái 'loading' cho tới khi worker báo ready."""
        runtime = self.repo / NEURAL_RUNTIME
        if not runtime.exists():
            self._fail(f"Thiếu runtime neural ({NEURAL_RUNTIME.as_posix()}).")
            return
        env = dict(os.environ)
        # data/interim có thể là junction sang checkout khác; mã khóa dùng đường dẫn checkpoint tương đối so với
        # checkout đó (như scripts/141a, 142a) nên trỏ DACN_CODE_ROOT tới checkout thực chứa data/interim.
        interim = (self.repo / "data/interim").resolve()
        if self.repo.resolve() not in interim.parents:
            env["DACN_CODE_ROOT"] = str(interim.parents[1])
        env.update(OMP_NUM_THREADS="6", MKL_NUM_THREADS="6", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        self._stderr = tempfile.TemporaryFile()
        try:
            self._proc = subprocess.Popen([str(runtime), str(self.repo / WORKER_SCRIPT)], stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, stderr=self._stderr, cwd=str(self.repo), env=env,
                                          text=True, encoding="utf-8", bufsize=1)
        except OSError as error:
            self._fail(f"Không khởi động được tiến trình neural: {error}")
            return
        self.state, self.message = STATE_LOADING, "Đang nạp mô hình PhoBERT-CRF."
        threading.Thread(target=self._wait_ready, daemon=True).start()

    def _stderr_tail(self) -> str:
        try:
            self._stderr.seek(0)
            lines = self._stderr.read().decode("utf-8", "replace").strip().splitlines()
            return " | ".join(lines[-3:])
        except (OSError, ValueError, AttributeError):
            return ""

    def _fail(self, message: str) -> None:
        self.state, self.message = STATE_UNAVAILABLE, message
        self._kill()

    def _wait_ready(self) -> None:
        proc = self._proc
        timer = threading.Timer(LOAD_TIMEOUT_S, lambda: proc.kill())
        timer.start()
        reply: dict = {}
        try:
            # Bỏ qua dòng không phải JSON (log lạc); dừng ở dòng ready hoặc khi EOF (worker đã chết).
            for line in iter(proc.stdout.readline, ""):
                try:
                    reply = json.loads(line)
                except ValueError:
                    continue
                if isinstance(reply, dict) and reply.get("ready"):
                    break
                reply = {}
        except OSError:
            reply = {}
        finally:
            timer.cancel()
        with self._lock:
            if reply.get("ready"):
                self.load_s, self.state, self.message = reply.get("load_s"), STATE_READY, "PhoBERT-CRF đã sẵn sàng."
            else:
                self._fail("Tiến trình neural thoát khi nạp mô hình: " + self._stderr_tail())

    def parse(self, text: str) -> list[dict]:
        """Gửi một chuỗi, nhận span. Lỗi giao tiếp -> DemoError và worker bị đánh dấu không dùng được."""
        if self.state != STATE_READY:
            raise DemoError(EXIT_CRF_WORKER_FAILED, self.message or "Mô hình PhoBERT-CRF chưa sẵn sàng.")
        with self._lock:
            self._next_id += 1
            request = json.dumps({"id": self._next_id, "text": text}, ensure_ascii=False)
            proc = self._proc
            timer = threading.Timer(REQUEST_TIMEOUT_S, lambda: proc.kill())
            timer.start()
            try:
                proc.stdin.write(request + "\n")
                proc.stdin.flush()
                line = proc.stdout.readline()
                reply = json.loads(line)
            except (ValueError, OSError) as error:
                self._fail(f"Tiến trình neural lỗi khi xử lý yêu cầu ({type(error).__name__}): " + self._stderr_tail())
                raise DemoError(EXIT_CRF_WORKER_FAILED, self.message) from error
            finally:
                timer.cancel()
        if reply.get("id") != self._next_id or reply.get("status") == "error":
            raise DemoError(EXIT_CRF_WORKER_FAILED, "PhoBERT-CRF báo lỗi: " + str(reply.get("error", "")))
        # status 'abstain' (bộ căn chỉnh từ chối chuỗi) -> không có span; giữ nguyên như adapter đóng băng.
        return reply["spans"]

    def _kill(self) -> None:
        proc, self._proc = self._proc, None
        if proc is None:
            return
        try:
            proc.kill()
        except OSError:
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.SubprocessError:
            pass
        for stream in (proc.stdin, proc.stdout, self._stderr):
            try:
                stream.close()
            except (OSError, AttributeError):
                pass

    def stop(self) -> None:
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.stdin.close()  # EOF -> worker thoát sạch
                proc.wait(timeout=10)
            except (OSError, subprocess.SubprocessError):
                pass
        self._kill()
        if self.state != STATE_UNAVAILABLE:
            self.state, self.message = STATE_OFF, ""

    def status(self) -> dict:
        return {"state": self.state, "message": self.message, "load_s": self.load_s}
