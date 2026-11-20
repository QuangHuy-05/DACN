# 79p. Prompt giao việc cho Codex gpt-6.1-sol: C1 bước 3, chấm một lần

**Ngày:** 16/11/2026. **Căn cứ:** khai báo [74](../74_c1_rural_external_declaration.md) mục 9; quyết định 24, 25 của [24](../24_owner_decisions_20261015.md); báo cáo [78](../78_c1_vcb_label_free.md).

---

Bạn là implementer DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 9 (từ 12/11), 74 mục 9, khai báo A24 [65](../65_a24_final_reserve_declaration.md) mục 3 và 7–8, báo cáo [66](../66_a24_final_reserve_results.md), và phần chấm của `scripts/110_run_t2_a24_final_reserve.py`. Tái dùng tối đa mã chấm của 110 (bộ lọc, CI cụm, đổi dấu theo cụm, bảng). Tiếng Việt, câu ngắn. Phải xong dưới 60 phút.

## Ràng buộc

- **Chấm một lần.** Kiểm SHA-256 của `candidates.csv` (`20958714…`), `frozen_outcomes_without_gold.json` (`7b4bdaec…`), `check_rows.csv` (`191e3917…`), `c1_gold_check_result.csv` (`59876261…`) trước khi đọc đáp án; lệch thì dừng. Không đổi hệ, tham số, luật lọc. Gặp lỗi kỹ thuật chỉ sửa phần không ảnh hưởng kết quả, ghi rõ, chạy vào thư mục `_v2`.
- Repo PUBLIC: `data/processed` và docs chỉ số đếm, mã phường. Không commit.
- Python WSL như các prompt trước (`wsl.exe -e bash -lc '... source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`).
- **Được ghi:** `scripts/118_run_t2_c1_vcb.py` (thêm `--score`), `tests/test_t2_c1_vcb.py`, `data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1/`, `data/interim/agent_logs/`, `docs/sprints/sprint_04/79_c1_vcb_external_results.md`.

## Việc

1. `--score --out-dir data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1`: từ chối nếu thư mục đã có; tính lại câu trả lời từ dump/ứng viên và dừng nếu khác bản đóng băng (như 110).
2. Đáp án và bộ lọc như A24 (`GOLD_*`, `ADDRESS_CHANGED`, `NO_NEW_WARD`, `NEW_WARD_INCONSISTENT`, `SINGLE_CANDIDATE`, `OVERLAP_USED_SET` với TB729 + A15 + A19 + **A24**, một dòng mỗi địa điểm). Không có dòng `SAI` nên không có `transcription_corrections.csv`.
3. Tiêu chí C1–C5 của 65 mục 3 cho PRIMARY (C4 so REF-A18; CI cụm theo mã phường mới, B = 10.000, seed 20261014; C2 dùng đơn vị bootstrap chỉ của tập ≥ 2 phường như bản sửa v1.2 của 110). Báo C3-S1.
4. Mô tả: DEFAULT-MAIN; PRIMARY+S1 (tập 1 phường tính là câu đơn); tách tầng xã / phường (loại đơn vị mới) và có đường / không đường; theo tỉnh có ≥ 30 dòng; theo lớp trả lời; ba thước đo của B0 (`g`, 2×2 so DEFAULT-MAIN, phân tầng; dùng `src/evaluation/t2_extra_metrics.py`).
5. Đầu ra: `run_manifest.json` (SHA đầu vào, mã, tham số), `metrics.json`, `tables/*.csv`.
6. Báo cáo `79_c1_vcb_external_results.md` theo mẫu 66: dữ liệu và kiểm mù (**ghi rõ: chủ dự án duyệt sơ bộ toàn bộ rồi xác nhận đúng, điều phối điền; không tick từng dòng**), bảng tiêu chí, bảng hệ, so sánh ghép cặp, tách nhỏ, so mô tả với A24 và tập phát triển, giới hạn (một nguồn ngân hàng; tầng xã dưới 40%; kiểm mù sơ bộ; 1 dòng chữ bị cắt; 2 dòng gán STT), tái lập.
7. Test tổng hợp cho phần chấm; chạy `python -m unittest tests.test_t2_c1_vcb tests.test_t2_a24_final_reserve -v`.

## Trả về

Kết luận C1–C5; bảng hệ (đơn trả lời/đúng/lỗi, độ chính xác + CI, tập ≥ 2 chứa đáp án + CI, tập 1 phường, độ phủ thông tin); bộ lọc; tách tầng; mọi lệch.
