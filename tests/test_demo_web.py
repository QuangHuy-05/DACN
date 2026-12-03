"""Test giao diện web demo: API trùng pipeline trực tiếp; đầu vào rỗng/quá dài trả 400."""
from pathlib import Path
import json
import threading
import unittest
import urllib.error
import urllib.request

from src.demo import pipeline as P
from src.demo import web_server as W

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

    def post(self, text):
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/analyze",
                                         json.dumps({"text": text}).encode("utf-8"),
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
            self.assertEqual(body, direct)

    def test_bad_input(self):
        self.assertEqual(self.post("   ")[0], 400)
        self.assertEqual(self.post("a" * 301)[0], 400)

    def test_index(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as response:
            self.assertIn("không nơ-ron", response.read().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
