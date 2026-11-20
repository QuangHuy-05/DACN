# 78p. Prompt giao việc cho Codex gpt-6.1-sol: C1 bước 1 (câu trả lời đóng băng) và bước 2 (gói kiểm mù)

**Ngày:** 16/11/2026. **Căn cứ:** khai báo [74](../74_c1_rural_external_declaration.md) mục 9; quyết định 24 của [24](../24_owner_decisions_20261015.md); chủ dự án cho chạy bước 2 và 3 ngày 16/11 (bước 3 chỉ sau khi chủ dự án kiểm mù xong).

---

Bạn là implementer DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 9 (từ 12/11), 74 mục 9, báo cáo [78](../78_c1_vcb_label_free.md), và trong `scripts/110_run_t2_a24_final_reserve.py` các phần `--answers-only`, danh sách kiểm và chuẩn bị gói kiểm mù; `scripts/100_prepare_bank_gold_check.py` (Python Windows, có PyMuPDF/Pillow). Tái dùng tối đa mã của 110, 118, 100. Tiếng Việt, câu ngắn.

## Ràng buộc

- Repo PUBLIC: địa chỉ chỉ ở `data/interim/`. Không ghi địa chỉ vào docs, mã, test. Không commit.
- Không sửa script 100–117; chỉ thêm vào `scripts/118_run_t2_c1_vcb.py` và `tests/test_t2_c1_vcb.py`.
- Không chọn lại tham số. Không chấm (bước 3 bị khoá đến khi có file kết quả kiểm mù).
- Python WSL: `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <lệnh>'`. Python Windows: `py -3`.
- **Được ghi:** `scripts/118_run_t2_c1_vcb.py`, `tests/test_t2_c1_vcb.py`, `data/interim/annotation/sprint04/c1_rural_s4_v1/` (file mới, không đè file cũ), `data/interim/osm/` (thư mục mới nếu phải dựng hình học đường, xem bước 1), `data/interim/agent_logs/`, `docs/sprints/sprint_04/78_c1_vcb_label_free.md`.

## Bước 1. Câu trả lời đóng băng (`--answers-only`)

1. Kiểm SHA-256 `candidates.csv` (bắt đầu `20958714`).
2. Chạy PRIMARY (đúng hệ và tham số đóng băng của A24: đọc `data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2/run_manifest.json`), REF-A18 và DEFAULT-MAIN **chỉ trên `new_text`**. Không đọc `old_text`.
3. **Hình học đường:** A24 dùng hình học đường dựng riêng cho các phường A24 (`data/interim/osm/bank3_streets_a24_v1/`). Nếu phường mới của Vietcombank thiếu, dựng thêm cho C1 bằng **đúng quy trình và tham số** A24/A19 đã dùng (từ PBF OSM có sẵn, mốc ≤ 30/06/2025), vào thư mục mới `data/interim/osm/c1_vcb_streets_s4_v1/`; ghi số phường, số tên đường, thời gian. Không đổi luật dựng. Nếu không tìm thấy quy trình dựng có sẵn để tái dùng, dừng và báo.
4. Ghi `frozen_outcomes_without_gold.json` (mỗi dòng: row_id, hệ, đơn/tập/từ chối, phường hoặc tập, lớp trả lời) kèm SHA-256, và `label_free_counts_systems.json`. Từ chối ghi đè.

## Bước 2. Gói kiểm mù (sau bước 1)

1. Tách đáp án (phường cũ) từ `old_text` bằng bộ tách và luật đáp án của A19/A24 (`src/evaluation/t2_external_bank.py`), **chỉ để lập gói kiểm**, không so với câu trả lời của hệ.
2. Danh sách kiểm `check_rows.csv`: mọi dòng có câu trả lời đơn hoặc tập của ít nhất một hệ khai báo + 20 dòng ngẫu nhiên khác (seed `20261116`). Ghi SHA-256.
3. Gói HTML kiểm mù như A24 (`gold_check_v1/review.html`): mỗi dòng hiện ảnh cắt dòng đó từ PDF gốc, địa chỉ cũ, địa chỉ mới, phường cũ mà bộ tách đọc được; ô chọn ĐÚNG / SAI / KHÔNG RÕ và ô ghi bản sửa. **Không hiện câu trả lời của hệ.** Có nút xuất kết quả ra `c1_gold_check_result.csv` (`row_id, verdict, corrected_text, note`).
4. Ghi số dòng kiểm, SHA của HTML.

## Báo cáo

Cập nhật 78: số câu trả lời đóng băng theo hệ (đơn theo lớp, tập ≥ 2, tập 1 phường, từ chối), SHA; số dòng trong danh sách kiểm; đường dẫn gói kiểm. Chỉ số đếm.

## Test

Test tổng hợp: `--answers-only` không đọc `old_text`; từ chối ghi đè; gói kiểm không chứa câu trả lời hệ. Chạy `python -m unittest tests.test_t2_c1_vcb -v`.

## Trả về

SHA các file; bảng đếm theo hệ; số dòng kiểm; đường dẫn gói HTML; mọi chỗ dừng.
