# 75p. Prompt giao việc cho Codex gpt-6.1-sol: gói B3 (mốc ngõ/hẻm, luật kẹp giữa)

**Ngày:** 15/11/2026. **Căn cứ:** khai báo [75](../75_b3_lane_bracket_declaration.md); quyết định 20, 22 của [24](../24_owner_decisions_20261015.md).

---

Bạn là implementer của dự án DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 6, 7, 9 (từ 09/11), **toàn bộ** khai báo 75, báo cáo [71](../71_b1_lane_anchor_gate.md) và mã `scripts/112_gate_t2_lane_anchors.py`, `scripts/111_build_t2_dev_pooled_v2.py`, `scripts/113_diagnose_t2_a24.py` trước khi làm. Tiếng Việt, câu ngắn, mỗi số có nguồn.

## Ràng buộc

1. Repo PUBLIC: không địa chỉ, tên đường cụ thể, toạ độ trong docs, mã, test. Test dùng tên tổng hợp.
2. Không sửa script 103, 104, 108, 109, 110, 111, 112, 113, 114; không sửa `data/raw`, các dump và run đã có. Import lại hàm khi cần (ví dụ trích mốc của 112); nếu cần đổi hành vi (loại "Ngách", ngưỡng 30 m, kiểm đoạn), viết hàm mới.
3. **Thứ tự bắt buộc của 75 mục 5:** hàm thuần + test trước; chạy luật không nhãn và lưu câu trả lời LANE từng dòng kèm SHA-256 **trước khi** nối đáp án; rồi mới chấm. Không đổi tham số của 75 mục 2–3 sau khi thấy kết quả. Lệch đặc tả: dừng phần đó, ghi vào báo cáo; không tự đoán.
4. Chạy không sandbox như 70p lần 4–5. Python WSL: `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`. Lệnh dài ghi log vào `data/interim/agent_logs/b3_*.log`. Không commit, không stash.

**Được ghi:** `src/evaluation/t2_lane_bracket.py` (mới), `scripts/116_run_t2_b3_lane_bracket.py` (mới), `tests/test_t2_b3_lane_bracket.py` (mới), `data/interim/evaluation/b3_lane_bracket_20261115/`, `data/interim/agent_logs/`, `docs/sprints/sprint_04/76_b3_lane_bracket_results.md` (mới).

## Việc

1. **Hàm thuần** trong `src/evaluation/t2_lane_bracket.py`: tách số nhà truy vấn (số đầu; "N/k" → N); nhận dạng tên way ngõ/hẻm/kiệt (loại "Ngách"); chọn mốc kẹp gần nhất hai phía cùng chẵn/lẻ (số khác h); kiểm khoảng số ≤ 100; kiểm cùng đa giác cũ cho hai điểm và ≥ 90% chiều dài đoạn đường chính giữa hai điểm chiếu nằm trong đa giác; luật quyết định 75 mục 3 (gồm `CONFLICT`, không đổi câu đơn cũ). Test tổng hợp cho từng hàm và cho luật (hình học giả lập bằng shapely).
2. **Chạy không nhãn** (`scripts/116 --answers-only`): trên tập phát triển gộp 4 bộ (dump v6 của TB729/A15/A19 ở `data/interim/evaluation/a23_x6b_v6_20261110/`, dump A24 v6 ở `data/interim/evaluation/b0_dev_pooled_v2_20261112/v6/`), PRIMARY với tham số A24 đóng băng (như 111/113). Mốc: dùng lại cách trích mốc (a) và (b) của 112 nhưng áp 75 mục 2 (loại Ngách, ≤ 30 m miệng ngõ). Ghi `lane_answers.csv` (`dataset, row_id, cluster, lane_answer, step_failed`) và SHA-256 vào `answers_manifest.json`. Không đọc `gold`, `gold_status` ở bước này; có test kiểm điều đó.
3. **Chấm** (`scripts/116 --score`): kiểm SHA-256 của `lane_answers.csv`; chấm D1–D6 của 75 mục 4 theo bộ và gộp; CI cụm B = 10.000, seed 20261014; D6 so với PRIMARY+S1. Ghi `metrics.json`, `tables/*.csv` (chỉ mã, số đếm).
4. **Báo cáo `76_b3_lane_bracket_results.md`:** kết luận theo luật 75 mục 4 (`SUPPORTED_ON_DEV` hoặc `NEGATIVE`); bảng D1–D6; số dòng bị loại ở từng bước; theo bộ; giới hạn (tập phát triển đã dùng nhiều lần); mục tái lập.
5. Test: `python -m unittest tests.test_t2_b3_lane_bracket tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve -v` PASS; chạy toàn repo, xác nhận chỉ còn 19 lỗi môi trường đã biết.

## Trả về

File đã tạo; SHA-256 câu trả lời không nhãn; bảng D1–D6 và kết luận; số dòng loại theo bước; mọi lệch đặc tả; kết quả test.
