"""Demo web cục bộ (127.0.0.1:8090): lớp giao diện cho pipeline T0 -> T1 -> T2 (src/demo/pipeline.py).

Chạy: python -m scripts.144_demo_web   (Ctrl+C để tắt). Không gửi dữ liệu ra ngoài.
"""
from src.demo.web_server import HOST, PORT, get_resources, make_server


def main() -> None:
    get_resources()
    server = make_server()
    print(f"Demo web: http://{HOST}:{PORT}/  (Ctrl+C để tắt)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
