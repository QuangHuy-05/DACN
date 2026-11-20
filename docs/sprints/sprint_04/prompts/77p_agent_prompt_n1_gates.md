# 77p. Prompt giao việc cho Codex gpt-6.1-sol: cổng khả thi N1 (G1–G6), chưa hiện thực mô hình

**Ngày:** 15/11/2026. **Căn cứ:** tổng hợp [73](../73_n1_design_synthesis.md) mục 3 và 5; [73a](../73a_n1_design_opus.md) mục 3.2 và 8; chủ dự án cho phép 15/11.

---

Bạn là implementer DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 9 (từ 12/11), tài liệu 73, 73a mục 3.2, 5.1, 8. Tiếng Việt, câu ngắn, mỗi số có nguồn. **Việc này phải xong trong dưới 60 phút**: không dựng lại mốc hay đa giác từ PBF/GADM; chỉ đọc dump đã có.

## Ràng buộc

- Không hiện thực mô hình, không chọn ngưỡng, không chấm hệ. Chỉ đếm.
- G1, G2, G5, G6 không đọc đáp án. G3, G4 đọc đáp án của tập phát triển (đã dùng nhiều lần), ghi rõ là cổng khả thi.
- Không sửa script 103–116 hay dump/run đã có. Không ghi địa chỉ vào docs/mã/test. Không commit.
- Python WSL: `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`.
- **Được ghi:** `scripts/117_gate_t2_n1.py`, `tests/test_t2_n1_gates.py`, `data/interim/evaluation/n1_gates_20261115/`, `docs/sprints/sprint_04/77_n1_gates.md`.

## Việc

Trên tập phát triển gộp 4 bộ (dump v6 TB729/A15/A19 ở `data/interim/evaluation/a23_x6b_v6_20261110/`, A24 ở `data/interim/evaluation/b0_dev_pooled_v2_20261112/v6/`), PRIMARY với tham số A24 đóng băng (dùng lại cách giải của 111/113), bộ chính, dòng `|C| ≥ 2`:

1. **Đếm chốt đặc trưng (73 mục 3):** trên dòng có chỉ mục, số dòng mà cách tách "chỉ mục có/không hình học" theo dòng (73a) và theo ứng viên (73d) cho giá trị khác nhau. Báo tỷ lệ; áp luật 73 mục 3 (< 5% thì theo 73a).
2. **G1:** tỷ lệ dòng có ít nhất một đặc trưng ngoài tiên nghiệm phường cũ chính khác nhau giữa các ứng viên, theo tầng (có đường + hình học / có đường không hình học / không đường). Dừng khi < 50% dòng có đường.
3. **G2:** bể tranh chấp = dòng PRIMARY trả tập (≥ 2 hoặc tập 1 phường) mà trong tập có ≥ 1 tín hiệu phân biệt ứng viên (chỉ mục có hình học, tỷ lệ độ dài khác nhau, B1, PLACE). Số dòng và số cụm. Dừng khi < 60 dòng hoặc < 10 cụm.
4. **G3:** trong dòng PRIMARY trả tập ≥ 2, với 3 phép chia khai báo ở đây (không thêm sau khi xem): (i) tỷ lệ độ dài lớn nhất ≥ 0,7 và chỉ mục cao nhất cùng ứng viên; (ii) chỉ mục có hình học ≥ 2 điểm cùng một ứng viên; (iii) B1 khớp đúng một ứng viên trong tập. Mỗi nhóm: số dòng, tỷ lệ top-1 đúng (top-1 = ứng viên được tín hiệu đó chọn). Qua khi có nhóm ≥ 30 dòng với top-1 ≥ 0,90.
5. **G4:** trong lỗi câu đơn của PRIMARY, số lỗi có ít nhất một dấu hiệu: chỉ mục không hình học, B1 tên dự án, PLACE loại quarter/suburb/residential, đa giác khớp tên (nếu trích được). Số cụm. Dừng khi < 10 lỗi hoặc < 10 cụm.
6. **G5:** số cụm, phân bố cỡ cụm, % dòng của cụm lớn nhất. Dừng khi một cụm > 5% dòng.
7. **G6:** có trích được nguồn gốc đa giác v6 (khớp chính xác / bỏ loại đơn vị / khớp tên / ghép nghị quyết, cờ AT_RISK) cho ≥ 95% ứng viên có đa giác không, từ đầu ra bước dựng v6 đã có trong `data/interim/osm/geo_reverse_s4_v6_x6b/` hoặc `data/interim/x6/`. Không dựng lại. Nếu không có sẵn, ghi `NOT_AVAILABLE`.
8. Ghi `counts.json` và báo cáo `77_n1_gates.md` (bảng cổng, PASS/FAIL theo ngưỡng 73 mục 5, kết luận: hiện thực đầy đủ / chỉ nhánh tập + hiệu chỉnh / dừng). Test tổng hợp cho hàm đếm. Chạy `python -m unittest tests.test_t2_n1_gates -v`.

## Trả về

Bảng cổng và kết luận; kết quả đếm chốt đặc trưng; test.
