"""Demo web cục bộ (127.0.0.1:8090): lớp giao diện cho pipeline T0 -> T1 -> T2 (src/demo/pipeline.py).

Chạy: python -m scripts.144_demo_web [--no-neural]   (Ctrl+C để tắt). Không gửi dữ liệu ra ngoài.
Mặc định khởi động tiến trình con PhoBERT-CRF (runtime neural, nạp ~97 s); trong lúc nạp, chế độ luật dùng được.
Không có runtime/checkpoint -> tự lùi về luật HEUR-JW. Tiến trình con tắt cùng server.
"""
import argparse
import atexit
import signal
import sys

from src.demo import web_server as W
from src.demo.neural_worker import NeuralWorker


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-neural", action="store_true", help="không khởi động PhoBERT-CRF (chỉ luật HEUR-JW)")
    parser.add_argument("--port", type=int, default=W.PORT)
    args = parser.parse_args()
    W.get_resources()
    worker = None
    if not args.no_neural:
        worker = NeuralWorker(W.REPO)
        W.set_worker(worker)
        atexit.register(worker.stop)
        worker.start()
        print("Đang nạp PhoBERT-CRF ở tiến trình con (~97 s); chế độ luật dùng được ngay.", flush=True)
    server = W.make_server(args.port)
    # SIGTERM -> thoát bình thường để finally/atexit dọn tiến trình con
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    print(f"Demo web: http://{W.HOST}:{args.port}/  (Ctrl+C để tắt)", flush=True)
    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        server.server_close()
        if worker is not None:
            worker.stop()


if __name__ == "__main__":
    main()
