"""Test giao diện web demo: API trùng pipeline trực tiếp; đầu vào rỗng/quá dài trả 400.

Chế độ luật như cũ; chế độ PhoBERT-CRF tự bỏ qua nếu runtime neural không có (nạp ~97 s); lùi về luật khi
tiến trình con lỗi được kiểm bằng worker giả.
"""
from pathlib import Path
import json
import threading
import time
import unittest
import urllib.error
import urllib.request

from src.demo import pipeline as P
from src.demo import web_server as W
from src.demo.neural_worker import NEURAL_RUNTIME, NeuralWorker

REPO = Path(__file__).resolve().parents[1]
SAMPLES = [
    "12 Đường Giả Định, Phường Mẫu 3, Quận Thử Nghiệm, Thành phố Hồ Chí Minh",
    "Phường Tân Bình, Thành phố Hồ Chí Minh",
    "Phường Bến Thành, Thành phố Hồ Chí Minh",
]


class DemoWebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            P.load_resources(REPO)
        except P.DemoError as error:
            raise unittest.SkipTest(str(error))
        cls.server = W.make_server(0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, text, model=None):
        payload = {"text": text} if model is None else {"text": text, "model": model}
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/analyze",
                                         json.dumps(payload).encode("utf-8"),
                                         {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read().decode("utf-8"))

    def test_matches_pipeline(self):
        for text in SAMPLES:
            code, body = self.post(text)
            self.assertEqual(code, 200)
            for key in ("t0", "t1", "t2"):
                self.assertIn(key, body)
            direct = json.loads(json.dumps(P.run(REPO, text), ensure_ascii=False))
            meta = body.pop("meta")
            self.assertEqual(body, direct)
            self.assertEqual((meta["model_used"], meta["fallback"]), ("heur", False))
            self.assertGreaterEqual(meta["total_ms"], 0)

    def test_bad_input(self):
        self.assertEqual(self.post("   ")[0], 400)
        self.assertEqual(self.post("a" * 301)[0], 400)
        self.assertEqual(self.post("x", "khong_co")[0], 400)

    def test_fallback_when_worker_off_or_failing(self):
        class Broken:
            state = "ready"

            def parse(self, text):
                raise P.DemoError(P.EXIT_CRF_WORKER_FAILED, "giả lập lỗi")

            def status(self):
                return {"state": "unavailable", "message": "giả lập lỗi", "load_s": None}

        previous = W.get_worker()
        try:
            for worker in (None, Broken()):
                W.set_worker(worker)
                code, body = self.post(SAMPLES[0], "pcrf")
                self.assertEqual(code, 200)
                self.assertTrue(body["meta"]["fallback"])
                self.assertEqual(body["meta"]["model_used"], "heur")
                self.assertEqual(body["t0"]["model"], "HEUR-JW")
                self.assertEqual(body["warnings"][0]["code"], "NEURAL_FALLBACK")
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/status") as response:
                self.assertIn("m2_note", json.loads(response.read().decode("utf-8")))
        finally:
            W.set_worker(previous)

    def test_missing_runtime_is_unavailable(self):
        import tempfile
        with tempfile.TemporaryDirectory() as empty:
            worker = NeuralWorker(Path(empty))
            worker.start()
            self.assertEqual(worker.status()["state"], "unavailable")
            with self.assertRaises(P.DemoError):
                worker.parse("x")

    def test_index(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as response:
            self.assertIn("không nơ-ron", response.read().decode("utf-8"))


class DemoWebPhoBertTest(unittest.TestCase):
    """Cần runtime neural và checkpoint đóng băng; nạp ~97 s một lần."""

    @classmethod
    def setUpClass(cls):
        if not (REPO / NEURAL_RUNTIME).exists():
            raise unittest.SkipTest("Không có runtime neural")
        try:
            P.load_resources(REPO)
        except P.DemoError as error:
            raise unittest.SkipTest(str(error))
        cls.worker = NeuralWorker(REPO)
        cls.worker.start()
        deadline = time.time() + 400
        while cls.worker.state == "loading" and time.time() < deadline:
            time.sleep(1)
        if cls.worker.state != "ready":
            message = cls.worker.message
            cls.worker.stop()
            raise unittest.SkipTest("PhoBERT-CRF không nạp được: " + message)
        cls.previous = W.get_worker()
        W.set_worker(cls.worker)

    @classmethod
    def tearDownClass(cls):
        W.set_worker(cls.previous)
        cls.worker.stop()

    def test_pcrf_mode(self):
        code, body = W.analyze_text(SAMPLES[0], "pcrf")
        self.assertEqual(code, 200)
        self.assertEqual(body["t0"]["model"], "PhoBERT-CRF")
        self.assertFalse(body["meta"]["fallback"])
        self.assertTrue(body["t0"]["spans"])
        for span in body["t0"]["spans"]:
            self.assertEqual(span["text"], SAMPLES[0][span["start"]:span["end"]])
        for key in ("t1", "t2"):
            self.assertIn(key, body)


if __name__ == "__main__":
    unittest.main()
