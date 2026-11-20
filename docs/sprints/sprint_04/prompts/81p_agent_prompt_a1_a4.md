# 81p. Prompt giao việc cho Codex gpt-6.1-sol: gói A1–A4 (mỗi lượt một phần)

**Ngày:** 16/11/2026. **Căn cứ:** khai báo [81](../81_a1_a4_declaration.md); chủ dự án cho làm A1–A4 ngày 16/11.

---

Bạn là implementer DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 9 (từ 12/11), **toàn bộ** khai báo 81, và mã: `scripts/111_build_t2_dev_pooled_v2.py` (dump, `resolve_dump_without_gold`), `scripts/113_diagnose_t2_a24.py` (`classify_row`), `scripts/116_run_t2_b3_lane_bracket.py` + `src/evaluation/t2_lane_bracket.py` (B3), `scripts/117_gate_t2_n1.py` (đặc trưng N1), `scripts/118_run_t2_c1_vcb.py` (C1), `src/evaluation/t2_a17_fixes.py` (biến thể tên đường), `src/evaluation/t2_a21_dev.py` (X1, X3b). Tiếng Việt, câu ngắn, mỗi số có nguồn.

## Ràng buộc

- Mỗi lượt gọi chỉ làm **phần được giao** trong câu lệnh gọi, và phải xong dưới 60 phút. Nếu sắp hết giờ: lưu trạng thái, ghi rõ việc còn lại vào báo cáo, dừng.
- Repo PUBLIC: địa chỉ, tên đường, toạ độ chỉ ở `data/interim/`. Không commit, không stash.
- Không sửa script 103–118 hay dump/run đã có; viết script mới `scripts/119_run_t2_a1_a4.py` (tuỳ chọn con `--part a2|a4|a3|a1` và `--stage gate|answers|score`) và module `src/evaluation/t2_a1_a4.py`; test `tests/test_t2_a1_a4.py`.
- Thứ tự bắt buộc của 81 mục 0. Câu trả lời không nhãn lưu kèm SHA-256 trước khi nối đáp án; bước chấm kiểm SHA trước.
- **Tập 5 bộ:** dump v6 TB729/A15/A19 (`data/interim/evaluation/a23_x6b_v6_20261110/`), A24 (`data/interim/evaluation/b0_dev_pooled_v2_20261112/v6/`), C1 (nếu chưa có dump cùng định dạng, dựng `data/interim/evaluation/a1_a4_20261116/c1_dump/` bằng cách tái dùng mã của 111/118, kiểm tái lập PRIMARY của C1 = báo cáo 79 trước khi dùng; lệch thì dừng).
- Python WSL: `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`.
- **Được ghi:** `scripts/119_run_t2_a1_a4.py`, `src/evaluation/t2_a1_a4.py`, `tests/test_t2_a1_a4.py`, `data/interim/evaluation/a1_a4_20261116/`, `data/interim/osm/` (thư mục mới cho danh mục POI của A3 nếu cần), `data/interim/agent_logs/`, `docs/sprints/sprint_04/82_a1_a4_results.md`, và **chỉ** mục "Sửa đổi" cuối `docs/sprints/sprint_04/81_a1_a4_declaration.md` (ghi lệch đặc tả trước khi chấm).

## Báo cáo `82_a1_a4_results.md`

Một mục mỗi gói: cổng (số đếm, PASS/FAIL), SHA câu trả lời, bảng tiêu chí theo bộ và gộp, kết luận `SUPPORTED_ON_DEV` / `NEGATIVE` / `GATE_FAIL`, lệch đặc tả, giới hạn. Mục cuối (sau A1): PRIMARY-v2 (gộp các gói đạt) so PRIMARY+S1 theo bộ. Chỉ số đếm.

## Trả về

Phần đã làm; cổng; kết luận; SHA; test (`python -m unittest tests.test_t2_a1_a4 -v` và toàn repo: chỉ 19 lỗi môi trường đã biết).
