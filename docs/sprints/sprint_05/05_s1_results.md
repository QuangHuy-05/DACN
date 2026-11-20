# S1 bước 2: dựng v7 và chấm tập phát triển

**Hoàn tất. Kết luận: `NEGATIVE`.** Nguồn: [SCORE], `conclusion`.

Giữ cơ chế và tiêu chí trong [khai báo](04_s1_declaration.md). Không tune. Không đổi split, raw hoặc gold. Không đọc hai thư mục S3 bị cấm. Không tải nguồn, cài thư viện, commit hoặc stash.

## Nguồn số

Tất cả đường dẫn dưới đây tính từ gốc repository. Các artifact theo dòng và hình học chỉ ở thư mục trung gian nội bộ.

- [BUILD]: `data/interim/sprint05/s1/v7/build_report.json`; dấu vết `v7/build_audit.csv`.
- [REPRO]: `data/interim/sprint05/s1/development_v7/reproduction.json`.
- [ANSWER]: `data/interim/sprint05/s1/development_v7/answers_without_gold.json` và `answers_manifest.json`.
- [SCORE]: `data/interim/sprint05/s1/development_v7/metrics.json`; dấu vết nội bộ `scored_rows.json`.
- [TEST]: `data/interim/sprint05/s1/test_results_step2.json`; log `targeted_tests_step2.log`, `full_tests_step2.log` cùng thư mục.
- [AUDIT]: `data/interim/sprint05/s1/final_audit_step2.json`.

## Dựng hình học

Nguồn toàn bộ số trong bảng: [BUILD]. Đây là đa giác dẫn xuất từ hợp thành phần GADM. Không phải ranh giới quan sát độc lập.

| Mục | Số |
|---|---:|
| Điều khoản đầu vào | 187 |
| Dựng thành công | 179 |
| (a) Bổ sung chỗ thiếu | 89 |
| (b) Thay khớp tên | 90 |
| Trong (b), có cờ AT_RISK | 9 |
| Không dựng | 8 |
| Khóa có đa giác v6 | 9302 |
| Khóa có đa giác v7 | 9391 |

Không dựng vì thiếu khớp tên thành phần: **6**. Thành phần đã được đơn vị giữ lại sử dụng: **2**. Không bỏ cổng duy nhất/không tái sử dụng của lớp khớp tên X6b. Giữ nguyên các điều chỉnh một phần. Nguồn: [BUILD], `counts`; [AUDIT].

SHA-256 `v7/old_wards.csv` [BUILD]:

```text
1304750d2f48967216a1ddf69e790fa25eebf0abea0452537761a9fc15ae3838
```

## Tái lập và đóng băng

Dựng lại v6 và v7 qua cùng đường xử lý. Gọi lại hàm của chủ sở hữu để nạp đa giác, tính overlap, cổng chất lượng phường, complement và H2. Giữ bằng chứng tra bảng không hình học đã đóng băng. Dựng lại độ dài đường, điểm, số nhà và named places bằng luật PRIMARY hiện hành. Phần loại rò rỉ giữ đúng đường đọc của script 119; văn bản cũ chỉ dùng để loại bằng chứng cùng địa điểm, không dùng làm đặc trưng trả lời.

Nguồn bảng: [REPRO]. So sánh khóa, tập khóa, trạng thái và nguồn câu trả lời với PRIMARY trên dump gốc; kiểm cả dòng ngoài tập chính.

| Bộ | Dòng kiểm | Dòng chính | Lệch v6 |
|---|---:|---:|---:|
| TB729 | 199 | 188 | 0 |
| A15 | 402 | 331 | 0 |
| A19 | 612 | 536 | 0 |
| A24 | 972 | 875 | 0 |
| C1 | 670 | 546 | 0 |

Tham số lấy nguyên manifest A24, `tau = 0,15`. Tập một phường tính là câu đơn. Đóng băng câu trả lời trước khi nạp đáp án chấm. Score kiểm SHA của mã, đầu vào, build, answers và receipt tái lập trước khi nối gold. Nguồn: [ANSWER], [SCORE], [AUDIT].

SHA-256 câu trả lời [ANSWER], [SCORE]:

```text
8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893
```

## Tiêu chí và kết quả

Câu đơn mới gồm cả tập nhiều phường cũ chuyển thành đơn. Tập mới là tập có ít nhất hai phường và nội dung khác đối chứng. Đổi thứ tự tập hoặc chỉ đổi nguồn không tính là đổi đáp án. Thiếu mẫu cho tỷ lệ thì không đủ hỗ trợ, tính FAIL. C4 đếm lỗi đơn phát sinh và được loại bỏ trên câu trả lời cũ bị đổi; câu đơn sai chuyển sang đơn sai khác không làm tăng số lỗi. Các ngưỡng theo khai báo, không dùng cận CI làm ngưỡng.

Nguồn bảng: [SCORE], `results`. Hàng gộp quyết định kết luận.

| Bộ | Dòng | Đơn mới đúng/tổng | Tập mới trúng/tổng | Δ thông tin | Cụm có thêm | Đổi câu cũ | Lỗi sinh / sửa | C1 | C2 | C3 | C4 |
|---|---:|---|---|---:|---:|---:|---|---|---|---|---|
| TB729 | 188 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 | FAIL | FAIL | FAIL | PASS |
| A15 | 331 | 7/7 (1.000) | 9/9 (1.000) | +12 | 7 | 4 | 0 / 0 | PASS | PASS | FAIL | PASS |
| A19 | 536 | 7/7 (1.000) | 9/11 (0.818) | +15 | 9 | 3 | 0 / 2 | PASS | FAIL | PASS | PASS |
| A24 | 875 | 10/10 (1.000) | 12/13 (0.923) | +18 | 9 | 5 | 0 / 2 | PASS | FAIL | PASS | PASS |
| C1 | 546 | 5/5 (1.000) | 9/9 (1.000) | +12 | 8 | 2 | 0 / 1 | PASS | PASS | FAIL | PASS |
| POOLED | 2476 | 29/29 (1.000) | 39/42 (0.929) | +57 | 13 | 14 | 0 / 5 | PASS | FAIL | PASS | PASS |

CI cụm mã phường mới dùng chung giữa các bộ; **10.000** lần, seed **20261014**, mức **95%**. Nguồn: [SCORE], `ci`, từng trường CI.

| Bộ | CI độ đúng đơn mới | CI trúng tập mới | CI Δ tỷ lệ thông tin |
|---|---|---|---|
| TB729 | NOT_EVALUABLE_NO_SUPPORT: NO_UNITS | NOT_EVALUABLE_NO_SUPPORT: NO_UNITS | DEGENERATE: ALL_UNITS_IDENTICAL |
| A15 | DEGENERATE: ALL_UNITS_IDENTICAL | DEGENERATE: ALL_UNITS_IDENTICAL | [0.0089; 0.0787] |
| A19 | DEGENERATE: ALL_UNITS_IDENTICAL | [0.6364; 1.0000] | [0.0097; 0.0500] |
| A24 | DEGENERATE: ALL_UNITS_IDENTICAL | [0.7857; 1.0000] | [0.0058; 0.0409] |
| C1 | DEGENERATE: ALL_UNITS_IDENTICAL | DEGENERATE: ALL_UNITS_IDENTICAL | [0.0057; 0.0446] |
| POOLED | DEGENERATE: ALL_UNITS_IDENTICAL | [0.8621; 1.0000] | [0.0085; 0.0432] |

Trạng thái CI suy biến giữ nguyên từ hàm thống kê; không tự thay bằng khoảng có độ rộng bằng không. CI lỗi thay đổi được giữ ở [SCORE], `changed_error_delta_ci`.

## Tách nhánh

Nguồn: [SCORE], `results.*.by_branch`. (a), (b) là cờ gate ban đầu: thiếu đa giác và AT_RISK. `actual_a`, `actual_b` là có ứng viên thật sự được bổ sung hoặc thay trong lần dựng này, bao gồm thay khớp tên không có cờ AT_RISK. Các nhánh có thể giao nhau; không cộng chúng thành tổng.

| Bộ | Nhánh | Dòng | Đơn mới đúng/tổng | Tập mới trúng/tổng | Δ thông tin | Cụm thêm | Đổi câu cũ | Lỗi sinh / sửa |
|---|---|---:|---|---|---:|---:|---:|---|
| TB729 | a_missing | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| TB729 | b_at_risk | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| TB729 | actual_a | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| TB729 | actual_b | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| TB729 | both_gate | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A15 | a_missing | 5 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A15 | b_at_risk | 5 | 3/3 (1.000) | 1/1 (1.000) | +3 | 3 | 1 | 0 / 0 |
| A15 | actual_a | 5 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A15 | actual_b | 42 | 7/7 (1.000) | 9/9 (1.000) | +12 | 7 | 4 | 0 / 0 |
| A15 | both_gate | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A19 | a_missing | 8 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A19 | b_at_risk | 9 | 3/3 (1.000) | 2/3 (0.667) | +3 | 3 | 3 | 0 / 2 |
| A19 | actual_a | 8 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A19 | actual_b | 41 | 7/7 (1.000) | 9/11 (0.818) | +15 | 9 | 3 | 0 / 2 |
| A19 | both_gate | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A24 | a_missing | 23 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A24 | b_at_risk | 7 | 1/1 (1.000) | 2/2 (1.000) | +2 | 2 | 1 | 0 / 1 |
| A24 | actual_a | 22 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| A24 | actual_b | 70 | 10/10 (1.000) | 12/13 (0.923) | +18 | 9 | 5 | 0 / 2 |
| A24 | both_gate | 0 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| C1 | a_missing | 13 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| C1 | b_at_risk | 6 | 1/1 (1.000) | 1/1 (1.000) | +1 | 1 | 1 | 0 / 0 |
| C1 | actual_a | 13 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| C1 | actual_b | 53 | 5/5 (1.000) | 9/9 (1.000) | +12 | 8 | 2 | 0 / 1 |
| C1 | both_gate | 1 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| POOLED | a_missing | 49 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| POOLED | b_at_risk | 27 | 8/8 (1.000) | 6/7 (0.857) | +9 | 3 | 6 | 0 / 3 |
| POOLED | actual_a | 48 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |
| POOLED | actual_b | 206 | 29/29 (1.000) | 39/42 (0.929) | +57 | 13 | 14 | 0 / 5 |
| POOLED | both_gate | 1 | 0/0 (không đủ hỗ trợ) | 0/0 (không đủ hỗ trợ) | +0 | 0 | 0 | 0 / 0 |

CI theo nhánh và theo bộ giữ đầy đủ trong [SCORE], `by_branch`; cùng quy tắc bootstrap với bảng gộp.

## So sánh hệ

Nguồn: [SCORE], `systems`; số v6 khớp bảng PRIMARY+S1 của báo cáo 82 theo [AUDIT].

| Bộ | Hệ | Đơn | Đúng | Lỗi | Tập ≥ 2 | Trúng | Có thông tin |
|---|---|---:|---:|---:|---:|---:|---:|
| TB729 | v6 | 72 | 68 | 4 | 13 | 13 | 85 |
| TB729 | v7 | 72 | 68 | 4 | 13 | 13 | 85 |
| A15 | v6 | 159 | 146 | 13 | 76 | 73 | 235 |
| A15 | v7 | 165 | 152 | 13 | 82 | 80 | 247 |
| A19 | v6 | 186 | 172 | 14 | 115 | 112 | 301 |
| A19 | v7 | 191 | 179 | 12 | 125 | 121 | 316 |
| A24 | v6 | 317 | 287 | 30 | 181 | 175 | 498 |
| A24 | v7 | 325 | 297 | 28 | 191 | 184 | 516 |
| C1 | v6 | 198 | 180 | 18 | 103 | 96 | 301 |
| C1 | v7 | 202 | 185 | 17 | 111 | 105 | 313 |
| POOLED | v6 | 932 | 853 | 79 | 488 | 469 | 1420 |
| POOLED | v7 | 955 | 881 | 74 | 522 | 503 | 1477 |

## Kiểm thử và audit

- Test S1 và hợp đồng S1 trong data pipeline: **16**, **OK**. Nguồn: [TEST], `targeted`.
- Toàn repo: **1182** test; **5 failure**, **14 error**, **9 skipped**. Nguồn: [TEST], `full`.
- Danh sách failure giống log trước: **True**; danh sách error giống log trước: **True**. So log thực tế, không chỉ bản tóm tắt cũ. Các lỗi liên quan artifact thiếu/hash đóng băng và môi trường ngoài S1; không sửa nguồn bảo vệ để làm test xanh. Nguồn: [TEST], `previous` và log traceback.
- Audit cuối **PASS**: xác minh SHA, giữ đầu vào gate, không có gold trong answers, khóa resolved duy nhất, CSV UTF-8-sig, hợp đa giác đúng thành phần, giữ nguyên khóa v6 ngoài thay đổi và điều chỉnh một phần. Nguồn: [AUDIT].

Lệnh đã chạy trong WSL với môi trường `~/.venv_dacn`:

```bash
python -B scripts/120_s1_resolution_layer.py --build-v7
python -B scripts/120_s1_resolution_layer.py --answers
python -B scripts/120_s1_resolution_layer.py --score
python -B -m unittest tests.test_s5_resolution_layer tests.test_data_pipeline.Sprint5ResolutionContractTests -v
python -B -m unittest discover -s tests -v
```

## Kết luận và giới hạn

`NEGATIVE` theo hàng gộp và toàn bộ tiêu chí đã khai báo [SCORE]. Không đưa lớp này vào PRIMARY-v3.

Đây là bằng chứng trên tập phát triển đã qua nhiều vòng xem xét. Không phải kết quả kiểm tra ngoài. GADM có thể lệch mốc; hợp toàn bộ giả định biên thành phần không đổi. Kết quả không khẳng định vị trí ranh giới đúng ngoài thực địa. Hình học và đáp án không được đưa vào tài liệu công khai này.

Không sửa cơ chế hoặc tiêu chí. Khai báo 04 có mục 5 "Sửa đổi" (đường dẫn `v7`, nghĩa của `COMPONENT_CLAIMED`), ghi trước khi chạy câu trả lời; không đổi cơ chế. Không đổi số lượng/nguồn benchmark chính thức, nên README và tài liệu chất lượng benchmark giữ nguyên.
