# 29. G2-3b — QA export pilot, phút/mẫu, kịch bản cỡ track và ca khó

**Ngày:** 20/10/2026. **Gói:** `s4-pilot-qa-20261020-v2` (v1 giữ nguyên; v2 sửa theo review độc lập [review_g2_3b](reviews/review_g2_3b_20261020.md): mã thoát, hàng độ nhạy, số đồng hồ và độ dài chuỗi). **Người gán pilot:** chủ dự án (một người, 20/10/2026, mã hiển thị trung tính P01–P19).
**Trạng thái:** QA **PASS** (0 lỗi toàn vẹn), phút/mẫu **PASS (đo được, phần đối chiếu ảnh là ước lượng)**, kịch bản cỡ track **ƯỚC LƯỢNG**, ca khó **CHỜ CHỦ DỰ ÁN QUYẾT**. Agent không sửa nhãn, không phân xử, không đề xuất nhãn đúng.

Tài liệu chỉ nêu ID mẫu và số đếm; văn bản địa chỉ nằm trong thư mục dữ liệu cục bộ (gitignored), không đưa lên repo công khai.

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.84_qa_pilot_export                         # ghi pilot_qa_20261020_v2; từ chối ghi đè (mã 3); --out-dir ..._v3 để chạy lại
python -m unittest tests.test_pilot_qa -v
```

Mã thoát: 0 đạt; 1 khi kiểm định danh thất bại (không ghi gì) hoặc `qa_issues.csv` có ít nhất một dòng ERROR (vẫn ghi đầu ra để chẩn đoán, khi đó phút/mẫu và kịch bản chỉ tính trên các mẫu chuyển được); 2 lỗi đầu vào (thiếu file/cột, hash lệch manifest), 3 từ chối ghi đè. Chỉ thư viện chuẩn, runtime chính, dưới 1 giây.

## 1. Tái lập số "đo 20/10" và kiểm đầu vào

| Số điều phối | Tái lập |
|---|---|
| Export 19 task, mỗi task 1 annotation, 0 prediction | **khớp** |
| lead_time (giây): trung vị 37,3; trung bình 43,1; nhỏ nhất 16,8; lớn nhất 79,5; tổng 818,4 | **khớp** (37,302 / 43,075 / 16,766 / 79,491 / 818,42) |
| Span: PhuongXa 21, TenDuong 18, SoNha 18, QuanHuyen 8, TinhThanh 5, Ngo/Hem 4, Khac 1 | **khớp** (75 span) |
| address_system: moi 10, cu 8, trống 1 | **khớp** |
| review_flag 0, review_note 0 | **khớp** (không có kết quả control nào ngoài span_label, span_system, address_system) |
| timing_log.csv: chỉ `source_review_seconds` (hậu tố "s"), `valid_sample`, `difficulty_note`; giờ trống | **khớp**: 45s ×5 (QH-KT), 60s ×14 (TB729); `valid_sample` = yes ×19; `difficulty_note` = "no" ×19 |
| Mốc test 660 / 652 PASS / 8 SKIP / 0 FAIL | **khớp** (đo đầu gói, `~/.venv_dacn`) |

Hash kiểm trước khi dùng (đều khớp): export và `timing_log.csv` theo `export_freeze_manifest.json`; `id_mapping.csv`, `pilot_import.json` theo `pilot_manifest.json`; `source_review_queue.json` theo `manifest.json` của pilot review v2; `samples.csv` theo `pool_manifest.json`. Export không bị sửa (hash sau khi chạy vẫn khớp manifest đóng băng).

Định danh: 19/19 mã P01–P19 đổi về `sample_id` gốc qua `id_mapping.csv` (một-một); `data` của từng task trùng `pilot_import.json`; text trong export trùng text gốc của `source_review_queue.json` cho 19/19 mẫu.

## 2. QA và chuyển đổi

Queue `pilot_queue.csv` (`sample_id, text, group_id = site_group`) được đọc lại bằng `read_queue` của script 17; export chuyển bằng `convert_annotation` của script 17 (không viết lại): **19/19 chuyển được**, `validate_span_integrity` của `span_scorer` không báo lỗi. Kiểm thô chạy trước converter để mọi lỗi đều được liệt kê chứ không dừng ở lỗi đầu.

| Kiểm | Mức | Số dòng | Mẫu |
|---|---|---|---|
| Offset/substring, chồng lấp, span thiếu `span_system`, system mồ côi, mẫu không span, lỗi converter | ERROR | **0** | – |
| `EDGE_WHITESPACE` (span có khoảng trắng ở mép) | WARN | 3 | qh01, hn06a, qh05 |
| `EDGE_PUNCTUATION` (span kết thúc bằng dấu chấm) | WARN | 3 | qh03, qh04, qh05 |
| `ADDRESS_SYSTEM_EMPTY` / `…_NO_NOTE` (trống, không cờ, không ghi chú) | WARN | 1 / 1 | qh02 |
| `SAME_SURFACE_DIFFERENT_LABEL` (cùng chuỗi con, nhãn khác giữa các mẫu) | WARN | 4 | hn05a, hn05b, hn06a, hn06b |
| `DIGIT_ONLY_LABEL_VARIES` (span toàn chữ số, nhãn khác giữa các mẫu) | WARN | 2 | qh01, qh03 |
| `RARE_LABEL` (Khac) | INFO | 1 | qh05 |
| `HOUSE_NUMBER_INTERNAL_PUNCT` (SoNha chứa `/` hoặc `-`) | INFO | 3 | hn03a, hn03b, qh04 |
| `SOURCE_REVIEW_ON_NON_IMAGE_SOURCE` (QH-KT có giây đối chiếu ảnh) | INFO | 5 | qh01–qh05 |
| `UNCOVERED_WORD_TOKEN`, `QUANHUYEN_IN_MOI_ADDRESS`, `SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM` | – | 0 | – |

(Tiền tố `s4_pilot_` được lược.) Tổng 23 dòng: 14 WARN, 9 INFO. Chi tiết theo span (region, offset, nhãn, hệ) trong `qa_issues.csv`. Không bất thường nào được sửa; span có mép khoảng trắng vẫn giữ nguyên trong `pilot_spans.jsonl` (trạng thái `PILOT_UNADJUDICATED`).

Ghi nhận quy trình: 1 mẫu để trống `address_system` nhưng không có `review_flag`/`review_note`, và `difficulty_note` là "no" cho cả 19 mẫu; how-to [28](28_pilot_package_and_howto.md) §5 yêu cầu ghi lý do khi để trống. Không mẫu TB729 nào có `CHEP_SAI`/`no_transcription`.

## 3. Phút/mẫu

Định nghĩa (theo prompt): phút/mẫu = `lead_time` + `source_review_seconds` (bỏ hậu tố "s"). p90 = nội suy tuyến tính giữa thống kê thứ tự (`statistics.quantiles(n=10, method="inclusive")`).

| Phạm vi | n | Trung vị | Trung bình | p90 | Nhỏ nhất | Lớn nhất | Tổng |
|---|---|---|---|---|---|---|---|
| **Tổng, 19 mẫu** | 19 | **1,55 phút** (93,2 s) | 1,65 phút (99,1 s) | **2,07 phút** (124,3 s) | 71,5 s | 139,5 s | 31,4 phút |
| TB729 (lead + đối chiếu ảnh) | 14 | 1,71 phút (102,5 s) | 1,75 phút (104,7 s) | 2,17 phút (130,0 s) | 76,8 s | 139,5 s | 24,4 phút |
| QH-KT (lead + 45 s ghi) | 5 | 1,37 phút (82,3 s) | 1,39 phút (83,4 s) | 1,53 phút (91,9 s) | 71,5 s | 94,8 s | 7,0 phút |
| **Chỉ lead_time, 19 mẫu** | 19 | **0,62 phút** (37,3 s) | 0,72 phút (43,1 s) | **1,07 phút** (64,3 s) | 16,8 s | 79,5 s | 13,6 phút |
| Chỉ lead_time, TB729 | 14 | 42,5 s | 44,7 s | 70,0 s | 16,8 s | 79,5 s | 10,4 phút |
| Chỉ lead_time, QH-KT | 5 | 37,3 s | 38,4 s | 46,9 s | 26,5 s | 49,8 s | 3,2 phút |
| Chỉ đối chiếu ảnh (ước lượng) | 19 | 60 s | 56,1 s | 60 s | 45 s | 60 s | 17,8 phút |

**Kiểm chéo đồng hồ (đo được):** từ bản nháp đầu tiên (01:50:14Z) đến lần Submit cuối (02:13:12Z) là **1.377 s (23,0 phút)**, nhỏ hơn tổng lead + đối chiếu ảnh **1.883 s (31,4 phút)**. Thời gian ngoài Label Studio trong cửa sổ chỉ **558,8 s** (1.377 − 818,4), trong khi ước lượng đối chiếu là 1.065 s; riêng một khoảng trống liền trước task thứ ba đã chiếm khoảng 495–497 s (tùy lấy mốc Submit nào), 17 lượt chuyển task còn lại trung bình khoảng 20 s. How-to [28](28_pilot_package_and_howto.md) §4 bước 3 yêu cầu so text **trong Label Studio** với ảnh, tức là làm khi task đang mở. Vì vậy khả năng cao nhất là phần đối chiếu ảnh **đã nằm trong `lead_time`** và bị cộng hai lần: phút/mẫu TB729 (và tổng 19 mẫu) ở bảng trên là **cận trên**. Số chính vẫn giữ định nghĩa của hợp đồng; §4 thêm hàng độ nhạy. Chỉ chủ dự án biết khoảng trống 495 s là nghỉ, đối chiếu ảnh theo lô hay việc khác.

Giới hạn: `source_review_seconds` là **ước lượng làm tròn của chủ dự án** (chỉ hai giá trị 45 và 60), không phải đo; `lead_time` có thể gồm thời gian mở task mà không thao tác; mẫu QH-KT không cần đối chiếu ảnh nhưng vẫn được ghi 45 s (giữ nguyên theo prompt); 19 mẫu, cùng một người, guideline còn mở, nên có hiệu ứng học/thứ tự.

## 4. Kịch bản cỡ track (ƯỚC LƯỢNG)

Công thức protocol [02](02_s4_protocol_v1.md) §5: `1,2 × (track × phút/mẫu + gán lặp 30 mẫu × 2 vòng + ca khó)`, ngân sách 30/60/90 phút/ngày × 14 ngày (3–16/11, [A3](18_amendment_a3_schedule_shift.md) §2). Giả định chốt trong mã trước khi tính:

- Phút/mẫu TB729 = trung vị/p90 của **tổng** 14 mẫu pilot TB729 (gán + đối chiếu ảnh). TB243 là text layer, không đối chiếu ảnh: = trung vị/p90 của **lead_time** cả 19 mẫu.
- Gán lặp: 30 mẫu `REPEAT_TRAIN_DEV` (15 TB729 + 15 TB243). Vòng 1 tính như mẫu track; vòng 2 chỉ lead_time (ảnh đã đối chiếu).
- Ca khó: tỷ lệ mẫu pilot có trong `hard_cases.csv` = **11/19 = 0,579**; mỗi mẫu ca khó tốn thêm một lượt lead_time (cho track và tập gán lặp).
- Track: 516 mẫu `TRACK` của pool G2-4a ([27](27_candidate_pool.md)), lấy theo `priority_rank` tăng dần đến khi chạm ngân sách.
- **Chỉ tính phần gán:** gán + đối chiếu ảnh + gán lặp + một lượt ca khó. **Không** gồm phân xử, viết guideline S4, QA track, chạy hệ. "Vừa? có" chỉ có nghĩa phần gán vừa ngân sách; cần chừa thêm thời gian ngoài bảng cho các việc kia.

| Giả định | Phút/ngày | Ngân sách | TB729 / TB243 (phút/mẫu) | Gán lặp | Toàn track 516 | Vừa? | Track tối đa | TB729 + TB243 | Site group | Doc group |
|---|---|---|---|---|---|---|---|---|---|---|
| trung vị | 30 | 420 | 1,71 / 0,62 | 53,6 | 1.162 | không | **159** | 119 + 40 | 80 | 2 |
| trung vị | 60 | 840 | 1,71 / 0,62 | 53,6 | 1.162 | không | **353** | 265 + 88 | 177 | 2 |
| trung vị | 90 | 1.260 | 1,71 / 0,62 | 53,6 | 1.162 | **có** | **516** | 366 + 150 | 267 | 2 |
| p90 | 30 | 420 | 2,17 / 1,07 | 80,7 | 1.648 | không | **99** | 75 + 24 | 49 | 2 |
| p90 | 60 | 840 | 2,17 / 1,07 | 80,7 | 1.648 | không | **239** | 178 + 61 | 123 | 2 |
| p90 | 90 | 1.260 | 2,17 / 1,07 | 80,7 | 1.648 | không | **377** | 284 + 93 | 187 | 2 |

(Phút, đã gồm 20% dự phòng.) Số site/document group là của tập track được chọn, chưa phải holdout (cổng holdout chỉ quyết ngày 16/11, A3 §3). Ở hàng "trung vị/90 → có", phần dư chỉ 97,5 phút trên 14 ngày cho mọi việc ngoài bảng.

**Hai thiên lệch ngược chiều.** (1) Phút/mẫu TB729 có khả năng cao là cận trên (đếm hai lần đối chiếu ảnh, §3), làm cỡ track tối đa nhìn **nhỏ** hơn thực tế. (2) Bảng bỏ ngoài phân xử/guideline/QA/chạy hệ, làm tổng thời gian nhìn **thấp** hơn thực tế.

**Độ nhạy** (hàng `SENSITIVITY` trong `track_scenarios.csv`; cùng công thức, thứ tự và tỷ lệ ca khó; chỉ đổi phút/mẫu TB729, riêng hàng p90 chỉ-lead đổi cả TB243 và lead; số trùng bảng độ nhạy của review):

| Giả định phút/mẫu TB729 | TB729 / TB243 | 30 phút/ngày | 60 phút/ngày | 90 phút/ngày | Toàn track 516 (phút) |
|---|---|---|---|---|---|
| Chính: trung vị tổng | 1,709 / 0,622 | 159 | **353** | 516 | 1.162 |
| Co theo đồng hồ: tổng × 1.377/1.883 (= 0,731) | 1,249 / 0,622 | 201 | **441** | 516 | 953 |
| Chỉ lead_time TB729, trung vị (cận dưới) | 0,709 / 0,622 | 287 | **516** | 516 | 705 |
| Chính: p90 tổng | 2,166 / 1,072 | 99 | 239 | 377 | 1.648 |
| Chỉ lead_time, p90 | 1,166 / 1,072 | 150 | 349 | 516 | 1.191 |

Ở 60 phút/ngày, phần gán cho khoảng **353–516 mẫu** theo trung vị và **239–349 mẫu** theo p90, tùy phần đối chiếu ảnh có nằm trong `lead_time` hay không. Chủ dự án cần trả lời điểm này trước khi chọn cỡ track.

**Đòn bẩy chính** là phút/mẫu TB729 và ngân sách ngày, không phải tỷ lệ ca khó. Tỷ lệ 0,579 có hai mẫu chỉ mang loại INFO `HOUSE_NUMBER_INTERNAL_PUNCT` (hn03a, hn03b); bỏ chúng thì tỷ lệ là 9/19 = 0,474 và hàng trung vị/60 đổi từ 353 thành 367 (số của review). Quy tắc đã chốt trước nên giữ nguyên, không chỉnh hậu nghiệm.

**Hướng lệch của giả định TB243.** TB243 lấy trung vị lead_time gộp 19 mẫu (0,622 phút, bằng trung vị QH-KT; trung vị lead TB729 là 0,709). Độ dài chuỗi (trung vị, số ký tự; `timing_summary.json`): track TB243 35, track TB729 40, pilot 54 (TB729 48,5; QH-KT 60). Chuỗi track ngắn hơn chuỗi pilot, nên giả định cho TB243 **có xu hướng cao**. Tuy vậy, chưa có mẫu TB243 nào được gán, và giả định "TB243 không cần đối chiếu nguồn" là của hợp đồng, chưa được đo. Ảnh hưởng nhỏ vì TB243 chỉ chiếm 150/516.

## 5. Ca khó cho guideline S4 (chủ dự án trả lời; agent không đề xuất nhãn)

| ID | Loại | Mẫu | Mô tả dạng | Câu hỏi cho chủ dự án | Tham chiếu s3-span-v1.1 |
|---|---|---|---|---|---|
| HC01 | ADDRESS_SYSTEM_EMPTY | qh02 | `address_system` trống, không cờ/ghi chú | Khi nào được để trống `address_system`, và có bắt buộc ghi lý do (cờ/`review_note`) không? | §1; how-to 28 §5 |
| HC02 | DIGIT_ONLY_LABEL_VARIES | qh01, qh03 | Span toàn chữ số đứng đầu chuỗi (không từ chỉ loại) nhận hai nhãn khác nhau giữa hai mẫu | Số đứng đầu chuỗi không có từ chỉ loại gán theo quy tắc nào; số và tên đường là một hay hai span? | §3 mục 9 |
| HC03 | EDGE_PUNCTUATION | qh03, qh04, qh05 | Span kết thúc bằng dấu chấm (cuối chuỗi, có trường hợp ngay sau chữ viết tắt) | Dấu chấm cuối chuỗi, và dấu chấm viết tắt nằm ở cuối chuỗi, thuộc span hay để ngoài? | §1 (chưa nêu dấu chấm cuối chuỗi) |
| HC04 | EDGE_WHITESPACE | hn06a, qh01, qh05 | Span bắt đầu bằng khoảng trắng | Xác nhận quy tắc mép span cho S4; lỗi mép span của pilot sửa bằng version mới hay giữ nguyên? | §1 |
| HC05 | HOUSE_NUMBER_INTERNAL_PUNCT | hn03a, hn03b, qh04 | SoNha dạng số/số hoặc khoảng số có `-` | Giữ quy tắc s3 cho `/` và khoảng số `-` (một span, nhãn nào) trong S4? | §3 mục 6 |
| HC06 | RARE_LABEL | qh05 | Nhãn hiếm cho đơn vị dưới cấp xã | Phạm vi nhãn này cho đơn vị dưới cấp xã trong S4 có giữ như s3 không? | §1, §2 |
| HC07 | SAME_SURFACE_DIFFERENT_LABEL | hn05a, hn05b, hn06a, hn06b | Cùng chuỗi con (tiền tố loại đường + tên) nhận nhãn khác nhau giữa phần mới và phần cũ của cùng dòng nguồn (hai cặp) | Khác biệt là chủ ý hay thao tác nhầm? Nếu chủ ý, căn cứ nào ghi vào guideline S4? | §2 |

Câu trả lời của chủ dự án quyết định cả guideline S4 (khóa trước vòng 1 gán lặp, A3 §3 điểm 3) và việc pilot có cần version sửa (`_v2`) hay không; gói này không tạo version sửa.

## 6. Đầu ra

`data/interim/annotation/sprint04/pilot_qa_20261020_v2/` (gitignored; `_v1` giữ nguyên để truy vết):

| File | Dòng × cột | Nội dung |
|---|---|---|
| `pilot_queue.csv` | 19 × 3 | `sample_id, text, group_id` cho script 17 |
| `pilot_spans.jsonl` | 19 | sau đổi ID và convert; `status = PILOT_UNADJUDICATED`, `annotation_mode = HUMAN_MANUAL` |
| `qa_issues.csv` | 23 × 11 | mỗi bất thường theo `sample_id`/span |
| `timing_summary.json` | – | thống kê §3, theo nguồn, kiểm chéo đồng hồ (thời gian ngoài Label Studio, khoảng trống lớn nhất, hệ số co), độ dài chuỗi, từng mẫu |
| `track_scenarios.csv` | 15 × 25 | bảng §4: 6 hàng `MAIN` và 9 hàng `SENSITIVITY` (cột `assumption_role`) |
| `hard_cases.csv` | 7 × 7 | bảng §5 |
| `qa_manifest.json` | – | hash đầu vào/mã nguồn/đầu ra, quy tắc, số đếm; không dấu thời gian |

CSV đều UTF-8-sig, số cột đồng nhất, 0 dòng trùng. Chạy lại vào thư mục mới: **7/7 file giống từng byte** với `_v2` (SHA-256 trùng); chạy lại vào `_v2` bị từ chối (mã 3). So với `_v1`: `pilot_queue.csv`, `pilot_spans.jsonl`, `qa_issues.csv`, `hard_cases.csv` giống từng byte; `timing_summary.json` và `track_scenarios.csv` có thêm trường/hàng, 6 hàng `MAIN` giữ nguyên số; `qa_manifest.json` đổi hash mã nguồn.

## 7. Kiểm thử

`tests/test_pilot_qa.py`: 14 test — 13 test trên dữ liệu tổng hợp (tên "Mẫu", số giả): đổi ID và đủ 7 đầu ra, nhãn không bị sửa (span mép khoảng trắng giữ nguyên), tái lập từng byte và từ chối ghi đè, hash lệch là lỗi đầu vào, text lệch gói và export có prediction là lỗi định danh, các kiểm hợp đồng (mép, address_system trống, nhãn hiếm, cùng chuỗi khác nhãn, chữ số khác nhãn, từ chưa phủ), lỗi toàn vẹn (thiếu `span_system`, chồng lấp) được báo đủ và cho mã thoát 1, ca khó có câu hỏi và không chứa chuỗi địa chỉ, parse "45s", p90 inclusive, kịch bản không vượt ngân sách và đúng công thức (cả hàng độ nhạy), tập track được chọn là tối đa (thêm mẫu kế tiếp sẽ vượt ngân sách). Thêm 1 test đọc export thật (tự bỏ qua nếu thiếu `data/interim`) chỉ kiểm số đếm 20/10.

Toàn bộ bộ test sau gói (20/10, `~/.venv_dacn`): **674 test, 666 PASS / 8 SKIP / 0 FAIL**; trừ 14 test mới là 660 / 652 / 8, đúng mốc đầu gói.

## 8. Giới hạn và điểm suy luận

- Toàn bộ bảng §4 là **ước lượng** từ 19 mẫu pilot; thời gian gán TB243 suy từ lead_time của mẫu QH-KT/TB729 (chưa có mẫu TB243 nào được gán; chuỗi track TB243 ngắn hơn chuỗi pilot nên giả định có xu hướng cao).
- Phút/mẫu TB729 theo định nghĩa hợp đồng có khả năng cao là cận trên (§3); hàng co theo đồng hồ dùng một hệ số chung cho cả 19 mẫu, cũng chỉ là xấp xỉ.
- Chi phí ca khó là giả định (một lượt lead_time thêm cho tỷ lệ 0,579); thời gian phân xử thật chưa đo.
- `valid_sample = yes` cho 14 mẫu TB729 được hiểu là bản chép khớp ảnh (how-to §4); đây là suy luận từ quy ước, chủ dự án không ghi riêng.
- Kiểm `SAME_SURFACE_DIFFERENT_LABEL`/`DIGIT_ONLY_LABEL_VARIES` báo mọi thành viên của nhóm, không xếp bên nào đúng.
- Pilot do cùng người phát triển gán; IAA người-người `NOT_MEASURED` (protocol §6); mẫu pilot không vào tập gán lặp.
