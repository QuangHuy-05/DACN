# 65. Gói A24, khai báo trước: kiểm tra cuối hệ T2 mới → cũ trên 74 trang dự trữ (VietinBank + Sacombank)

**Ngày khai báo:** 10/11/2026.
- Ghi **trước khi chép bất kỳ dòng nào** của các trang dự trữ, trước khi chạy hệ và trước khi đọc đáp án.
- Trang V2, S3, S4, S56 đã được xem trước báo cáo 57, chỉ để kiểm định dạng (chưa chép, chưa chạy hệ).

**Phép làm:** chủ dự án yêu cầu (10/11/2026) làm kiểm tra cuối. Hai file nguồn đã tải theo quyết định 19, không tải gì thêm.

## 1. Nguồn và mẫu

- **Nguồn:** hai file phụ lục của A19 ([57](57_a19_bank2_external_declaration.md)), cùng SHA-256:
  - V (VietinBank): `9840bb27…c5bd8`;
  - S (Sacombank): `9fc7f82a…cd61c`.
- **Trang dự trữ:** **mọi trang chưa vào mẫu của A19.** Không rút mẫu, chép hết.
  - **V (46 trang):** 2, 3, 4, 5, 6, 8, 9, 10, 13, 15, 16, 17, 19, 22, 23, 25, 26, 27, 29, 31, 33, 34, 35, 36, 37, 39, 40, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 58, 60, 61, 62, 64, 65, 66, 67, 68.
  - **S (28 trang bảng):** 3, 4, 6, 7, 9, 10, 12, 17, 18, 20, 21, 24, 26, 27, 30, 31, 34, 35, 36, 37, 38, 41, 46, 50, 52, 54, 55, 56.
- **Ước lượng** (SUY LUẬN theo tỷ lệ A19): khoảng 960 dòng thô, khoảng 840 dòng bộ chính, khoảng 216 câu trả lời đơn của hệ A18.
- **Cách chép:** đọc ảnh như A19 (`AI_VISUAL_TRANSCRIPTION`), vào `data/interim/annotation/sprint04/bank3_reserve_s4_v1/transcription.csv`.
- **Bộ tách, luật đáp án, bộ lọc:** giống A19 (gồm Sửa đổi 1 về dấu thanh tên tỉnh), mã `src/evaluation/t2_external_bank.py` không đổi.
- **Loại trùng:** địa điểm (phường mới, số nhà, tên đường) trùng với A15, TB729 hoặc **A19** thì bỏ khỏi bộ chính.

## 2. Hệ (đóng băng trên tập phát triển trước khi chạy dự trữ)

**Hệ chính: VOTE-AXIS + B1-BLOCK + lớp vị trí (X1) + tập X3b,** trên đa giác phường cũ X6 (báo cáo 63, 64).

**Đa giác: v6 hay v6s** (báo cáo 64; v6s loại các đa giác khớp tên có cờ AT_RISK). Chọn **trên tập phát triển gộp, ngoài fold**, trước khi chạy bất kỳ dòng dự trữ nào, theo luật:
- lấy biến thể có **nhiều câu đúng đơn hơn** trong số các biến thể có rủi ro ≤ 0,10;
- nếu chênh ≤ 5 câu đúng thì lấy biến thể **ít lỗi hơn**.

Lựa chọn được ghi vào mục 6 của tài liệu này trước khi chạy hệ.

**Tham số đóng băng:**
- chọn trên **toàn bộ 1.055 dòng** của tập phát triển (TB729 + A15 + A19), mục tiêu "nhiều câu trả lời nhất với rủi ro ≤ 10%";
- τ của X3b: giá trị lớn nhất cho tỷ lệ tập chứa đáp án ≥ 0,95 trên toàn bộ tập phát triển;
- danh sách đối tượng OSM có tên của A21 (mốc ≤ 30/06/2025).

**Hệ đối chiếu (cùng dòng, chỉ mô tả, trừ C4):**
- **REF-A18:** VOTE-AXIS + B1 trên đa giác v4, tham số A18 `full` (hệ đã chấm ở A19);
- **REF-A21:** VOTE-AXIS + B1-BLOCK + vị trí + X3b trên đa giác v4;
- **SAFE:** hệ chính cộng chặn chỉ mục ≤ 1 điểm (X2b).

## 3. Thước đo và tiêu chí (hệ chính)

**Thước đo:** như A19 (báo cáo 57, mục 5): câu trả lời đơn, tập, độ phủ thông tin. CI cụm theo mã phường mới (B = 10.000, seed 20261014).

| Mã | Phát biểu | Đạt khi |
|---|---|---|
| C1 | Độ chính xác khi trả lời đơn | Cận dưới CI cụm ≥ 0,80 |
| C2 | Tập ≥ 2 phường đáng tin | Tỷ lệ chứa đáp án ≥ 0,95 và cận dưới CI cụm ≥ 0,90 |
| C3 | Độ phủ thông tin | ≥ 0,45 |
| C4 | Hơn hệ đã chấm ở A19 (REF-A18) | Số dòng có thông tin (đơn hoặc tập) tăng, kiểm định đổi dấu theo cụm p < 0,05; **và** lỗi đơn tăng không quá 10% số câu đúng tăng thêm |
| C5 | Đủ mẫu | ≥ 150 câu trả lời đơn; nếu không thì C1 và C4 gắn `UNDERPOWERED` |

## 4. Thứ tự bắt buộc

1. Chép mọi trang dự trữ, rồi đếm không nhãn.
2. Chọn biến thể đa giác và đóng băng tham số trên tập phát triển; ghi vào mục 6.
3. Chạy các hệ **chỉ trên địa chỉ mới**, chưa đọc đáp án. Lưu câu trả lời của từng dòng kèm SHA-256.
4. **Kiểm mù:** mọi dòng có câu trả lời đơn hoặc tập của ít nhất một hệ khai báo, cộng 20 dòng ngẫu nhiên (seed 20261110). Dòng ghi SAI thì sửa bản chép trước khi chấm.
5. Chấm **một lần.**

## 5. Giới hạn đã biết

- Cùng nguồn với A19 (cùng hai ngân hàng). Đây là kiểm tra trên phần giữ lại, không phải nguồn độc lập.
- Hệ được lắp sau nhiều vòng phát triển trên A19, nên A19 không phải kiểm tra ngoài cho hệ này. Chỉ tập dự trữ là kiểm tra ngoài.
- Bảng sáp nhập X6 chép từ nguồn tóm tắt và toàn văn trên báo pháp luật, chưa đối chiếu Công báo.

## 6. Lựa chọn trên tập phát triển (điền trước bước 3)

**Ghi ngày 10/11/2026, trước khi chạy hệ trên bất kỳ dòng dự trữ nào** (báo cáo [64](64_a23_x6b_more_resolutions.md), mục 3).

| Biến thể | Đơn (trả lời / đúng / lỗi), ngoài fold | Rủi ro |
|---|---|---|
| v6 | 392 / 362 / 30 | 0,077 |
| v6s | 367 / 339 / 28 | 0,076 |

**Chọn v6:** nhiều hơn v6s 23 câu đúng, vượt ngưỡng chênh 5 câu của luật.

Tham số và τ đóng băng sẽ được dựng tất định từ toàn bộ tập phát triển trên đa giác v6, kèm SHA-256 trong manifest của run.

## 7. Sửa đổi 1 (10/11/2026, trước kiểm mù và trước khi chấm)

**Bối cảnh:** chủ dự án duyệt ngày 10/11/2026, sau bước 3 (câu trả lời đã đóng băng: `frozen_outcomes_without_gold.json`, SHA-256 `240fb1ff…`) và **trước** bước 4–5. Chưa có dòng nào được kiểm, chưa chấm. Sửa đổi chỉ làm rõ cách tính và cách xử lý bản chép sai; không đổi hệ, tham số, câu trả lời hay danh sách kiểm mù.

**7.1. Tập 1 phường.** X3b có thể thu tập còn đúng 1 phường (hệ chính: 26 dòng trên 972 dòng thô).
- Giữ cách tính của A21/A23: tập 1 phường **tính** vào độ phủ thông tin (C3), **không** tính vào C1 (câu trả lời đơn) hay C2 (tập ≥ 2 phường).
- Báo cáo kết quả ghi thêm, chỉ để mô tả: (a) độ phủ thông tin khi **không** tính tập 1 phường; (b) số tập 1 phường và số tập chứa đáp án.
- Kết luận đạt/không đạt C3 vẫn theo con số chính.

**7.2. Dòng bị ghi SAI ở bước kiểm mù.**
- `candidates.csv` (SHA-256 `5a161c65…`) và câu trả lời đã đóng băng **giữ nguyên**; không chạy lại hệ.
- Bản sửa ghi riêng vào `data/interim/annotation/sprint04/bank3_reserve_s4_v1/transcription_corrections.csv` (cột `row_id, field, corrected_text, note`; `field` là `old_text` hoặc `new_text`). Chỉ dòng bị ghi SAI mới được có bản sửa, và mỗi dòng SAI phải có ít nhất một bản sửa.
- **Sai ở địa chỉ cũ** (`old_text`, phần sinh đáp án): đáp án và bộ lọc tính trên bản đã sửa.
- **Sai ở địa chỉ mới** (`new_text`, đầu vào của hệ): hệ đã chạy trên đầu vào sai, nên dòng bị **loại khỏi mọi tập chấm**, giống dòng KHÔNG RÕ. Số dòng bị loại được báo cáo.
- Manifest của run ghi SHA-256 của file bản sửa và danh sách dòng theo từng loại.

## 8. Sửa đổi 2 — ghi lệch sau chấm (12/11/2026)

**Bối cảnh:** ghi **sau** lần chấm duy nhất (báo cáo [66](66_a24_final_reserve_results.md), mục 6). Không đổi hệ, tham số, câu trả lời đóng băng, đáp án hay tiêu chí.

- **Lỗi:** script 110 v1.1 dựng đơn vị bootstrap của C2 với mẫu số là tập ≥ 2 phường nhưng tử số gồm cả câu trúng của tập 1 phường. CI cụm của C2 ở run `_v1` vượt 1 (PRIMARY [1,029; 1,169]); ước tính điểm 175/181 = 0,967 đúng.
- **Sửa:** script 110 v1.2 (hàm `multi_set_ci_units`) chỉ tính tập ≥ 2 phường ở cả tử và mẫu, đúng định nghĩa C2 ở mục 3. Chạy lại vào `t2_a24_final_reserve_20261110_v2`: C2 = 0,967 [0,938; 0,990], ĐẠT.
- **Phạm vi thay đổi:** chỉ hai cột CI của C2 (và `metrics.json`, `run_manifest.json` theo đó). Năm bảng còn lại trùng từng byte giữa `_v1` và `_v2`.
- **Mã băm script 110:** v1.1 `fa9abfd8…40b7` (run `_v1`), v1.2 `1d5cc92f…c789` (run `_v2`). Run `_v1` giữ nguyên, không xoá.
- **Làm rõ:** C4 tính "dòng có thông tin" gồm cả tập 1 phường, như C3 theo Sửa đổi 1 (mục 7.1). Báo cáo 66 ghi thêm Δ khi bỏ tập 1 phường (+103), chỉ để mô tả.
