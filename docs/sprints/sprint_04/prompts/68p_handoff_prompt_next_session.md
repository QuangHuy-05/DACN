# Prompt bàn giao cho phiên làm việc mới (T2 mới → cũ, sau A24 giai đoạn 1–3)

> Ghi ngày 11/11/2026. Dán **toàn bộ phần dưới đường kẻ** vào phiên mới. Nếu chủ dự án **chưa** muốn chấm A24, xoá dòng "Phép chấm" ở mục 3 trước khi dán.

---

Bạn tiếp quản dự án DACN (benchmark và phân giải địa chỉ tiếng Việt qua đợt sắp xếp đơn vị hành chính 2025). Phiên trước đã hết ngữ cảnh; mọi thông tin cần thiết nằm trong prompt này và trong các file được dẫn. **Đọc `AGENTS.md` trước tiên**, nhất là mục 7 (quy tắc lập trình) và mục 9 (trạng thái theo ngày, đoạn cuối là A23/A24).

Trả lời chủ dự án bằng tiếng Việt, câu ngắn, giọng trang trọng. Mỗi con số phải có nguồn (báo cáo, file kết quả).

## 1. Môi trường

- **Worktree:** `C:\Users\quang\orca\workspaces\DACN\Research_new_to_old`, nhánh `QuangHuy-05/Research_new_to_old`. Làm mọi thứ trong thư mục này, không `cd` về repo gốc.
- **Python của dự án chạy trong WSL** (`~/.venv_dacn`). Từ Git Bash gọi:
  `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && <lệnh>'`
- **PyMuPDF và Pillow chỉ có trong Python của Windows** (script 96, 98, 100 chạy bằng `python` của Windows).
- **Git:** dùng git của Windows; git của WSL báo file "bị sửa" giả do ký tự xuống dòng.
- **In tiếng Việt ra console Windows:** đặt `PYTHONIOENCODING=utf-8`.
- Lệnh dài hơn 10 phút: chạy nền (`run_in_background`) rồi chờ thông báo, không ngủ chờ.

## 2. Ràng buộc bắt buộc

- **Repo GitHub là PUBLIC.** Không đưa địa chỉ thật, số điện thoại, toạ độ hay nội dung chép từ phụ lục ngân hàng/TB729 vào mã, test hay tài liệu commit. Địa chỉ chỉ nằm ở `data/raw/` và `data/interim/` (gitignored). Test chỉ dùng tên tổng hợp ("Xã C1", "Tỉnh A").
- **Đa giác GADM cấm phát hành lại:** chỉ ở `data/interim/`, không commit, không copy sang `data/processed/`.
- **Không commit** nếu chủ dự án chưa yêu cầu. Không cài thư viện, không tải dữ liệu, không crawl nguồn mới nếu chưa được phép.
- **Không sửa** `data/raw/`, `third_party/`, `.venv/`. Không mở CSV hành chính bằng Excel (đọc bằng pandas `dtype=str`).
- **Đánh giá một lần:** không chỉnh hệ, tham số hay luật sau khi đã thấy đáp án của tập kiểm tra. Mọi thay đổi quy trình phải ghi thành sửa đổi **trước** khi chấm.
- Tên hàm/biến mới bằng tiếng Anh; giữ tên cột CSV tiếng Việt; dùng `pathlib.Path`; seed cố định; CSV `utf-8-sig`; thêm test khi đổi logic.
- Sau mỗi gói T2: cập nhật `docs/sprints/sprint_04/tracker/t2_tracker.json`, chạy `python scripts/107_build_t2_tracker.py`, cập nhật `docs/sprints/sprint_04/README.md` và đoạn trạng thái trong `AGENTS.md` mục 9.

## 3. Trạng thái hiện tại của gói A24 (kiểm tra cuối)

**Khai báo:** `docs/sprints/sprint_04/65_a24_final_reserve_declaration.md` (đọc kỹ toàn bộ, gồm **mục 7 – Sửa đổi 1** đã được chủ dự án duyệt ngày 10/11, trước kiểm mù).

**Hệ chính `PRIMARY`:** VOTE-AXIS + B1-BLOCK + lớp vị trí (X1) + tập X3b, trên đa giác phường cũ **v6** (báo cáo 64). Ba hệ đối chiếu: `REF-A18` (v4, tham số A18 `full`), `REF-A21` (v4), `SAFE` (PRIMARY + chặn chỉ mục ≤ 1 điểm). Tham số đóng băng trên toàn bộ 1.055 dòng tập phát triển (TB729 + A15 + A19): lưới VOTE-AXIS chỉ số 0, `tau = 0,15`, `k_initial = 6`.

**Tiêu chí:** C1 cận dưới CI cụm của độ chính xác câu đơn ≥ 0,80; C2 tập ≥ 2 phường chứa đáp án ≥ 0,95 và cận dưới CI ≥ 0,90; C3 độ phủ thông tin ≥ 0,45; C4 hơn REF-A18 về số dòng có thông tin (đổi dấu theo cụm p < 0,05) và lỗi đơn tăng ≤ 10% số câu đúng tăng; C5 ≥ 150 câu đơn, nếu không thì C1, C4 gắn `UNDERPOWERED`. CI cụm theo mã phường mới, B = 10.000, seed 20261014. Dòng `C3-S1` (độ phủ không tính tập 1 phường) chỉ để mô tả.

**Đã xong (giai đoạn 1–3), file ở `data/interim/annotation/sprint04/bank3_reserve_s4_v1/`:**

| File | Nội dung | SHA-256 |
|---|---|---|
| `transcription.csv` | chép bằng đọc ảnh 74 trang (46 V = 693 dòng, 28 S = 279 dòng); STT liên tục khi ghép với A19 | `3c9541fc…191f` |
| `candidates.csv` | 972 dòng thô, `row_id` dạng `vtb_pXX_rNNN` / `stb_pXX_rNNN` | `5a161c65…8190` |
| `frozen_outcomes_without_gold.json` | câu trả lời từng dòng của 4 hệ, tính khi chưa đọc đáp án | `240fb1ff…396e` |
| `check_rows.csv` | 600 dòng kiểm mù (580 có câu trả lời + 20 ngẫu nhiên, seed 20261110) | `d4094451…8720` |
| `label_free_counts.json` | đếm không nhãn: PRIMARY 324 đơn + 206 tập ≥ 2 + 26 tập 1 phường; REF-A18 263 + 147; REF-A21 275 + 154 + 21; SAFE 312 + 206 + 26; trùng A15/TB729/A19: 3 dòng | — |
| `gold_check_v1/review.html` | gói kiểm mù (không hiện câu trả lời hệ) | `05b513da…284e` |
| `bank3_gold_check_result.csv` | **600/600 DUNG**, xem lưu ý dưới | `122107e0…e4e9` |

**Lưu ý về kết quả kiểm mù:** chủ dự án **kiểm sơ bộ** rồi xác nhận toàn bộ đúng, và yêu cầu agent điền file. Mỗi dòng có ghi chú: "Chủ dự án xác nhận ĐÚNG toàn bộ sau kiểm sơ bộ (10/11/2026); agent điền theo yêu cầu, không phải tick từng dòng". Agent phiên trước tự đối chiếu ảnh 21 dòng (trang S36, S54), khớp 21/21. Khác A15 (152/152) và A19 (266/266) là tick từng dòng. **Báo cáo kết quả phải ghi đúng như vậy.** Không có dòng SAI, nên không cần `transcription_corrections.csv`.

**Đã kiểm:** chạy thử giai đoạn 4 khi chưa có file kết quả kiểm mù: script tính lại toàn bộ (khoảng 10 phút), danh sách kiểm và câu trả lời trùng khớp bản đóng băng, rồi dừng ở `MISSING GOLD CHECK RESULT` đúng như thiết kế. Test `tests/test_t2_a24_final_reserve.py` (8 test) và các test T2 liên quan đều PASS.

**Chưa làm:** chấm một lần (giai đoạn 4) và báo cáo kết quả.

**Phép chấm:** chủ dự án giao prompt này nghĩa là cho phép chạy giai đoạn 4 **một lần**.

## 4. Việc 1 – Chấm A24 một lần và viết báo cáo 66

1. Kiểm lại SHA-256 các file ở bảng trên. Lệch thì dừng và báo.
2. Chạy (nền, khoảng 15–30 phút do bootstrap):
   `python -m scripts.110_run_t2_a24_final_reserve --out-dir data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v1`
   - Script từ chối nếu thư mục đã có, nếu danh sách kiểm hay câu trả lời tính lại khác bản đóng băng, hoặc nếu kết quả kiểm mù chưa đủ. Gặp lỗi thì **không** sửa hệ hay tham số; chỉ sửa lỗi kỹ thuật không ảnh hưởng kết quả, ghi rõ trong báo cáo, và chạy vào thư mục `_v2` mới.
   - Đầu ra: `run_manifest.json`, `metrics.json`, `tables/a24_main.csv`, `a24_criteria.csv`, `a24_compare.csv`, `a24_by_source.csv`, `a24_subsets.csv`, `a24_gold_and_filters.csv`, `a24_wards_v6.csv`, `a24_wards_v4.csv`.
3. Viết `docs/sprints/sprint_04/66_a24_final_reserve_results.md` (chỉ số đếm, không địa chỉ):
   - Kết luận theo C1–C5, đúng luật đã khai báo, không diễn giải lại ngưỡng.
   - Bảng 4 hệ: số dòng bộ chính, số cụm, đơn (trả lời / đúng / lỗi), độ chính xác và CI, tập ≥ 2 (số, chứa đáp án, CI), tập 1 phường, độ phủ thông tin, `C3-S1`.
   - So PRIMARY với từng hệ đối chiếu (Δ dòng có thông tin, Δ đúng, Δ lỗi, p).
   - Tách theo nguồn (VietinBank, Sacombank), theo tỉnh có ≥ 30 dòng, theo lớp trả lời (STREET, B1-BLOCK, PLACE, X3B_SET, PLACE_SET).
   - Đếm bộ lọc (GOLD_*, ADDRESS_CHANGED, NO_NEW_WARD, NEW_WARD_INCONSISTENT, SINGLE_CANDIDATE, OVERLAP_USED_SET, MAIN).
   - So với số phát triển (báo cáo 64: v6 392/362/30, độ phủ 0,563, cộng X3b 0,589) và với A19 (báo cáo 58: VOTE-AXIS+B1 138/127/11, độ phủ 0,401). Chỉ mô tả.
   - **Giới hạn:** cùng nguồn với A19 (cùng hai ngân hàng); hệ được lắp sau nhiều vòng trên tập phát triển; kiểm mù là xác nhận sơ bộ, không phải tick từng dòng; bảng X6 chép từ nguồn tóm tắt, chưa đối chiếu Công báo.
   - Mục tái lập (lệnh, SHA-256 của manifest).
4. Cập nhật tracker (gói A24: `verdict`, `results` từ `a24_main`, `criteria` từ `a24_criteria`, `gold_check` 600/600), chạy script 107, cập nhật README (dòng 65 và thêm dòng 66), `AGENTS.md` mục 9 (thay "Chờ chủ dự án kiểm mù…" bằng kết quả).
5. Chạy `python -m unittest tests.test_t2_a24_final_reserve tests.test_t2_tracker tests.test_t2_a21_dev tests.test_t2_x6_polygons tests.test_t2_a19_bank2_external -v`.
6. Báo chủ dự án: kết luận C1–C5, bảng ngắn 4 hệ, các giới hạn. Sau A24, tập dự trữ đã dùng; mọi hệ mới cần tập kiểm tra ngoài khác.

## 5. Việc 2 – Lập kế hoạch vòng sau (chỉ sau khi xong việc 1)

Hai bài rà soát kỹ thuật đã có, đều chỉ đọc:
- `docs/sprints/sprint_04/67_t2_technique_review_vietnamese_fit.md` (đề xuất P-NEW-1…6);
- `docs/sprints/sprint_04/67b_t2_technique_review_vietnamese_fit_independent.md` (đề xuất N1…N9, phiên độc lập). Prompt đã dùng: `67p_agent_prompt_t2_technique_review.md`.

Năm hướng ưu tiên chủ dự án đã nhận (từ 67b, tác động là SUY LUẬN, chưa đo):

| # | Hướng | Tác động kỳ vọng | Chi phí | Cần phép |
|---|---|---|---|---|
| 1 | N1: điểm rủi ro hiệu chỉnh + tập conformal từ các tín hiệu đã có (chỉ mục không hình học xác nhận, AT_RISK, dấu hiệu dự án) thay cho bộ lọc cứng | bớt 5–10 lỗi ở cùng độ phủ; tập nhỏ hơn | 2–3 ngày | Không |
| 2 | N2: mốc số nhà từ tên ngõ/hẻm và số nhà dạng xuyệt (Thông tư 08/2024/TT-BXD), luật "kẹp giữa" | chuyển 20–50 tập thành câu đơn nếu qua cổng đếm | 0,5 ngày cổng + 2–3 ngày | Không |
| 3 | N3: bảng dòng dõi theo nghị quyết cho các tỉnh còn lại, dùng để kiểm 963 đa giác khớp tên | độ phủ thông tin +0,02 đến +0,04 | 0,5–1 ngày mỗi tỉnh | Có |
| 4 | Tập kiểm tra ngoài mới, có địa chỉ nông thôn | điều kiện để kết luận sau A24 | 2–3 ngày + kiểm mù | Có |
| 5 | N5: độ bền với nhiễu tiếng Việt và thước đo bổ sung; N6: chiều cũ → mới trên các bộ ngoài đọc ngược | lộ khoảng trống đánh giá; số ngoài OSM đầu tiên cho chiều cũ → mới | 2–3 ngày | Không |

Keyword research chính: selective classification / risk–coverage; conformal prediction sets, clustered conformal; house number interpolation / address point geocoding; geographic crosswalk, areal interpolation; temporal gazetteer / polygon lineage; toponym disambiguation; Vietnamese address normalization, tone mark placement; nghị quyết sắp xếp đơn vị hành chính cấp xã ("nhập toàn bộ" so với "điều chỉnh một phần"); Thông tư 08/2024/TT-BXD (đánh số nhà, tên ngõ theo số nhà đầu ngõ); cluster bootstrap / few-clusters inference, pre-registration.

Việc cần làm:
1. Đọc 67 và 67b; lập bảng đối chiếu hai bài (đề xuất trùng, khác, mâu thuẫn); kiểm vài số chính của hai bài với báo cáo gốc (phiên trước từng phát hiện một agent ghi sai số trong AGENTS/README/tracker; báo cáo gốc là chuẩn).
2. Viết **kế hoạch** (`docs/sprints/sprint_04/69_t2_next_round_plan.md`): thứ tự gói, dữ liệu, cổng khả thi đếm không nhãn, tiêu chí khai báo trước, tập dùng để chọn (tập phát triển gộp, nay có thể thêm A24 sau khi đã chấm) và tập kiểm tra ngoài mới. Hướng cần phép thì ghi rõ để chủ dự án duyệt.
3. **Không chạy thực nghiệm nào** trước khi chủ dự án duyệt kế hoạch.

## 6. Bối cảnh kỹ thuật (để khỏi đọc lại từ đầu)

- **Bài toán:** địa chỉ hệ mới (số nhà, đường, phường/xã mới, tỉnh) → phường/xã cũ trước 01/07/2025. Hệ trả lời một phường, một tập 2–3 phường, hoặc từ chối. Độ phủ thông tin = (đơn + tập) / số dòng.
- **Các lớp:** INDEX (chỉ mục địa chỉ OSM), GEOM (hình học đường ∩ đa giác phường cũ), VOTE-AXIS, B1/B1-BLOCK (tên đơn vị cũ còn trong chuỗi, chặn tên dự án), PLACE/X1 (đối tượng có tên OSM, mốc ≤ 30/06/2025), X3b (thu tập theo tỷ lệ độ dài, tau), X6 (đa giác cũ mốc 2025: khớp tên chuẩn hoá với GADM + ghép theo nghị quyết; `src/evaluation/t2_x6_polygons.py`).
- **Script chính:** 104 (A19, mẫu cho tách và lọc), 108 (A21, `Evaluator`, `metrics()`), 109 (X6: `--build-v6`, `--polygons v6 --dump`), 110 (A24), 100 (gói kiểm mù, Python Windows), 107 (tracker). Tái lập A23: `python data/interim/evaluation/a23_logs/eval_compare.py`.
- **Dữ liệu trung gian:** đa giác `data/interim/osm/geo_reverse_s4_v6_x6b/`; dump tập phát triển `data/interim/evaluation/a23_x6b_v6_20261110/`, `a21_dev_pooled_20261110/` (có `places.pkl`); bảng nghị quyết `data/interim/x6/merges_x6_v2.csv` (74), `changed_x6_v2.csv` (27).
- **Số chuẩn A23 (báo cáo 64, đã chạy lại 10/11):** v6 9.302 khoá có đa giác; v6s 8.859 (loại 443 AT_RISK). Ngoài fold trên tập gộp: v6 392/362/30, tập ≥ 2 202 (200 chứa đáp án), độ phủ 0,563, cộng X3b 0,589 (tập 204/198, tập 1 phường 25/24); v6s 367/339/28, độ phủ 0,524.

## 7. Trạng thái repo (chưa commit)

Nhiều file chưa commit từ A15 trở đi (báo cáo 49–69p, script 101–110, `src/evaluation/t2_*.py` mới, test tương ứng, tracker, sửa AGENTS/README). Chạy `git status` bằng git Windows để xem. **Không commit** trừ khi chủ dự án yêu cầu; khi được yêu cầu, tạo nhánh hoặc commit trên nhánh hiện tại theo chỉ dẫn, kiểm không có địa chỉ thật hay file `data/interim` trong commit.
