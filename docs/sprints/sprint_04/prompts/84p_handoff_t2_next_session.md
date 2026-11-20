# 84p. Bàn giao cho phiên điều phối mới (T2 mới → cũ), 16/11/2026

Bạn là phiên điều phối (Claude Opus 5.5, medium) của DACN, worktree `Research_new_to_old`, nhánh `QuangHuy-05/Research_new_to_old`. Chỉ làm T2 chiều mới → cũ. Trả lời chủ dự án bằng tiếng Việt, câu ngắn; mỗi số có nguồn. **Không dán lại lịch sử; đọc file khi cần, giao đọc file lớn cho subagent/Codex.**

## Đọc trước (theo thứ tự, chỉ phần cần)

1. `AGENTS.md` mục 7 và đoạn cuối mục 9 (15/11).
2. `docs/sprints/sprint_04/24_owner_decisions_20261015.md`: quyết định 20–26 (vai, phép, C1).
3. `docs/sprints/sprint_04/81_a1_a4_declaration.md` (khai báo A1–A4) và `82_a1_a4_results.md` (kết quả đến nay).
4. `docs/sprints/sprint_04/tracker/t2_tracker.json` (nguồn số duy nhất của tracker).

## Trạng thái

- Hệ tốt nhất: PRIMARY (A24). Tập dự trữ: 292/264/28, độ phủ 0,569 [66]. Vietcombank (C1): 187/170/17, độ phủ 0,551, trượt C2 (tập 0,932) [79]. Không còn tập kiểm tra sạch.
- A1–A4 trên tập phát triển 5 bộ: **A2 âm** (câu đơn mới 34/41; tập 15/15), **A4 âm** (NARROW 6/7; STRICT 3/3 dưới 10 câu) [82]. **A3 đang chạy hoặc đã bị ngắt** (Codex, log `data/interim/agent_logs/codex_a3_20261116.log`); kiểm mục A3 trong 82 trước khi giao lại. **A1 chưa làm.**
- Slide cuối Sprint 4: `docs/sprints/sprint_04/presentation_v2/sprint4_final_report.pdf` (15 trang, đã sửa theo chủ dự án). Còn hỏi: bỏ việc gán track/đồng thuận/chương kết quả ở slide 14 cho khớp slide 13?
- Gemini rà soát PRIMARY: `80_primary_review_gemini.md` (hai hướng có thể đột phá cần nguồn mới: B1 nghị quyết các tỉnh, B2 danh mục thôn → xã cũ; chưa có phép).

## Việc còn lại (theo thứ tự)

1. Kiểm A3; nếu chưa xong, giao Codex làm tiếp (prompt `81p_agent_prompt_a1_a4.md`, lượt "CHỈ PHẦN A3"). Rồi A1.
2. Giao Codex sửa tài liệu theo review C1: báo cáo 79 mục 8 thêm hai giới hạn (bộ loại rò rỉ chỉ phía mới; 27 dòng TP.HCM bị loại vì viết tắt "HCM"), nói rõ danh sách kiểm phủ 670 dòng do DEFAULT-MAIN; ghi lại dòng 44–77 của báo cáo 78 bằng UTF-8. (Khai báo 74 đã có Sửa đổi 2.)
3. Sau A1: reviewer Opus medium soát 82; cập nhật tracker (chạy `python scripts/107_build_t2_tracker.py`), README sprint 4, AGENTS.md mục 9.
4. Rút gọn `AGENTS.md`: chuyển nhật ký mục 9 sang `docs/sprints/sprint_04/status_log.md`, giữ trạng thái hiện tại 2–3 KB và các bẫy vận hành; mục 5 chỉ giữ thư mục chính. Kiểm không mất quy tắc mục 6–8.
5. Commit khi chủ dự án bảo (chưa commit: 77–84, scripts 117–119, tests, presentation_v2, sửa 24/74/81, tracker).

## Cách gọi (đã thử)

- Codex: `codex exec -m gpt-6.1-sol -c model_reasoning_effort='"high"' -s danger-full-access --skip-git-repo-check "<prompt>" < /dev/null` (bắt buộc `< /dev/null`, nếu không sẽ treo chờ stdin). Hạn mức ChatGPT hết sau khoảng 4–5 lượt; tác vụ nền bị cắt ở 2 giờ.
- Gemini: `agy --input-format stream-json --output-format stream-json --model gemini-4-argon-high --mode plan -p= < file.ndjson`, dòng NDJSON `{"event":"user","message":{"content":"..."}}`; Gemini không được đọc file ở chế độ này, phải nhúng nội dung đã commit.
- Python: `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`.
- Repo PUBLIC: không đưa địa chỉ, toạ độ, đa giác GADM, đáp án vào file commit.
