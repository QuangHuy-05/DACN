# 72. Chẩn đoán từng dòng A24 sau B0 và B1

**Ngày:** 15/11/2026. **Loại:** chẩn đoán hậu nghiệm trên tập đã dùng. Không thay kết luận của báo cáo [66](66_a24_final_reserve_results.md), không đổi hệ hoặc tham số.

## 1. Nguồn và quy tắc

Chỉ chạy sau `--check-a24` MATCH. Đọc dump A24 v6 và giải PRIMARY với tham số A24 đóng băng. Bộ chính có 875 dòng, một dòng mỗi địa điểm, L2-TB. Mỗi dòng nhận đúng một nhóm theo thứ tự: đơn đúng/sai, tập ≥ 2, tập 1, rồi các nguyên nhân thiếu thông tin. Tên nhóm giữ tương ứng báo cáo [60](60_t2_new_to_old_review_research_plan.md) mục 2.1; nhóm MULTI nay tách riêng tập đã có thông tin. Nhóm không tên đường chia bằng chính `head_type` của script 106. Khi lớp phường không dùng được, số đường thực lấy từ catalog dump để tránh coi bộ đếm mặc định 0 là thiếu đường.

Nguồn số: `data/interim/evaluation/a24_diag_20261115/counts.json`; `rows.csv` chỉ giữ định danh, mã, nhóm và cờ đếm.

## 2. Mỗi dòng đi đâu

| Nhóm | Dòng | % |
| --- | --- | --- |
| Trả lời đơn đúng | 264 | 30.17 |
| Trả lời đơn sai | 28 | 3.20 |
| Tập ≥ 2 chứa đáp án | 175 | 20.00 |
| Tập ≥ 2 không chứa đáp án | 6 | 0.69 |
| Tập 1 phường | 25 | 2.86 |
| Không có tên đường | 203 | 23.20 |
| Thiếu đa giác phường cũ | 50 | 5.71 |
| Không có hình học đường | 38 | 4.34 |
| Đường không nằm trong phường mới | 39 | 4.46 |
| Đường chạm ≥ 4 phường | 11 | 1.26 |
| Phường mới thiếu đa giác | 9 | 1.03 |
| Khác | 27 | 3.09 |

| Lớp trả lời đơn | Đúng | Sai |
| --- | --- | --- |
| STREET | 240 | 23 |
| B1-BLOCK | 7 | 2 |
| PLACE | 17 | 3 |

| Loại đầu chuỗi không có đường | Dòng |
| --- | --- |
| BUILDING | 14 |
| LOT_PARCEL | 2 |
| OTHER | 70 |
| PROJECT_AREA | 19 |
| SETTLEMENT | 98 |

Đính chính bảng lần 4: bảng Markdown chưa nhận sửa lỗi bộ đếm hình học ở cuối phiên đó. Đã đồng bộ mục 2–3 với `counts.json` lần 4 và kết quả chạy lại lần 5 (trùng toàn bộ số nhóm). Có 23 dòng trước đây bị ghi nhầm vào nhóm ngoài phường mới; log `data/interim/agent_logs/b0_b1_run4_diag_quality_gate_audit.json` đã ghi chuyển 18 dòng sang OTHER và 5 dòng sang NO_NEW_POLYGON. Logic `classify_row`, câu trả lời và tập PRIMARY giữ nguyên.

## 3. Theo nguồn và tỉnh

| Nguồn | Dòng | Trả lời đơn đúng | Trả lời đơn sai | Tập ≥ 2 chứa đáp án | Tập ≥ 2 không chứa đáp án | Tập 1 phường | Không có tên đường | Thiếu đa giác phường cũ | Không có hình học đường | Đường không nằm trong phường mới | Đường chạm ≥ 4 phường | Phường mới thiếu đa giác | Khác |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_SACOMBANK | 233 | 75 | 6 | 57 | 1 | 10 | 35 | 15 | 8 | 14 | 3 | 3 | 6 |
| V_VIETINBANK | 642 | 189 | 22 | 118 | 5 | 15 | 168 | 35 | 30 | 25 | 8 | 6 | 21 |

Các tầng tỉnh mới có ít nhất 30 dòng, hiển thị tên tỉnh công khai từ khóa tỉnh của dump:

| Tên tỉnh mới | Dòng | Trả lời đơn đúng | Trả lời đơn sai | Tập ≥ 2 chứa đáp án | Tập ≥ 2 không chứa đáp án | Tập 1 phường | Không có tên đường | Thiếu đa giác phường cũ | Không có hình học đường | Đường không nằm trong phường mới | Đường chạm ≥ 4 phường | Phường mới thiếu đa giác | Khác |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bắc Ninh | 40 | 15 | 2 | 2 | 1 | 0 | 14 | 1 | 3 | 2 | 0 | 0 | 0 |
| Hà Nội | 120 | 46 | 9 | 22 | 1 | 1 | 17 | 18 | 3 | 2 | 1 | 0 | 0 |
| Hồ Chí Minh | 196 | 79 | 12 | 60 | 1 | 6 | 15 | 6 | 5 | 3 | 0 | 4 | 5 |
| Nghệ An | 32 | 5 | 0 | 4 | 0 | 0 | 18 | 1 | 1 | 1 | 0 | 0 | 2 |
| Phú Thọ | 32 | 3 | 0 | 10 | 0 | 0 | 15 | 0 | 0 | 1 | 3 | 0 | 0 |
| Quảng Ninh | 39 | 10 | 0 | 8 | 0 | 1 | 12 | 1 | 2 | 0 | 2 | 1 | 2 |
| Đà Nẵng | 32 | 9 | 2 | 14 | 0 | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 1 |

## 4. Cổng N10b — tên thôn/ấp làm điểm neo (sửa theo review)

Giữ phạm vi chẩn đoán: nhóm NO_STREET chưa có thông tin sau PRIMARY; đây là 442 dòng trên bốn bộ, trong đó A24 có 203 dòng. Neo thuộc bộ chính của bốn bộ, `gold_status=RESOLVED` và có đáp án; khác định danh (dataset,row_id). Không dùng đáp án để chọn hoặc sửa tên. Khóa mới là **(loại đã chuẩn hóa, tên đã chuẩn hóa)**, kèm tỉnh hoặc mã phường mới; chỉ quy đổi viết tắt KP → khu phố, TDP → tổ dân phố. Không cho khu phố khớp ấp chỉ vì cùng tên.

Hàm giữ tên chỉ là số sau các dấu hiệu có trong regex (kể cả khu phố và tổ dân phố); không nhận “tổ” đứng riêng. Cột “Bỏ tên số” loại tên chỉ gồm chữ số sau chuẩn hóa, còn các điều kiện khác giữ nguyên. Cột mã phường vẫn dùng khóa (loại,tên). Mỗi dòng được đếm tối đa một lần trong mỗi biến thể.

| Bộ | NO_STREET | Tên đọc được | Khóa cũ cùng tỉnh | (Loại,tên) cùng tỉnh | Bỏ tên số | Cùng mã phường mới | Cùng mã và bỏ tên số |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A24 | 203 | 76 | 19 | 15 | 4 | 4 | 3 |
| POOLED | 442 | 202 | 35 | 29 | 9 | 10 | 5 |

Theo [kế hoạch 69, Phụ lục A](69_t2_next_round_plan.md), **N10b dừng nếu <30 dòng trên tập gộp bốn bộ**. Khóa chính (loại,tên) cùng tỉnh có **29 dòng**, nên **GATE_FAIL**; không hiện thực luật N10b. Khóa chỉ tên cũ có 35 dòng nhưng trộn loại đơn vị nên không dùng để kết luận. Các khóa chặt hơn có 9, 10 và 5 dòng. Đây chỉ là cổng khả thi, chưa xác nhận hai địa điểm cùng tên là cùng một thôn, chưa phát hành ánh xạ.

Nguồn: `data/interim/evaluation/a24_diag_20261115/review_run5_counts.json`, mục `n10b`; hàm `settlement_gate` và `settlement_keys` của script 113. Các file lần 4 được giữ để truy nguyên; bảng trên thay cho số đếm khóa cũ ở mục 4 trước review.

## 5. Lệnh và kiểm thử

| Lệnh Python trong WSL | Thời gian | Log trong `data/interim/agent_logs/` |
| --- | --- | --- |
| `python -u -m scripts.113_diagnose_t2_a24` | 4.014 giây | `b0_b1_run4_diag.log` |

Test tổng hợp trong `tests/test_t2_b0_b1.py` kiểm thứ tự đơn/tập trước thiếu hình học, các nhóm thiếu thông tin, tên thôn có dấu hiệu kể cả tên số và không nhận từ “tổ” đứng riêng. Nhóm test yêu cầu PASS; xem báo cáo 70 và log `b0_b1_run4_tests.log`. Bảng này dùng lại dữ liệu đã xem đáp án; không có kết luận tổng quát hoá mới.

## 6. A19 cùng định nghĩa với A24

Đã chạy chính hàm `classify_row` của script 113 trên dump A19 v6, với cấu hình PRIMARY đọc nguyên từ dump A24 đã đóng băng. Không chọn lại tham số. A19 có 536 dòng chính; A24 có 875 dòng. Hai cột dùng cùng thứ tự phân nhóm.

| Nhóm | A19 | A24 |
| --- | --- | --- |
| Đơn đúng | 161 | 264 |
| Đơn sai | 13 | 28 |
| Tập ≥2 chứa đáp án | 112 | 175 |
| Tập ≥2 không chứa đáp án | 3 | 6 |
| Tập 1 phường | 12 | 25 |
| Không có tên đường | 124 | 203 |
| Thiếu đa giác cũ | 26 | 50 |
| Không có hình học đường | 21 | 38 |
| Đường không nằm trong phường mới | 30 | 39 |
| Đường chạm ≥4 phường | 7 | 11 |
| Thiếu đa giác mới | 2 | 9 |
| Khác | 25 | 27 |

| Lớp đơn A19 | Đúng | Sai |
| --- | --- | --- |
| STREET | 144 | 10 |
| B1-BLOCK | 1 | 0 |
| PLACE | 16 | 3 |

Ánh xạ định nghĩa sang báo cáo [60, mục 2.1](60_t2_new_to_old_review_research_plan.md):

| Nhóm báo cáo 60 | Nhóm báo cáo 72 | Giới hạn đối chiếu |
| --- | --- | --- |
| Trả lời đúng / sai | ANSWER_OK / ANSWER_WRONG | Hệ 60 dùng full; hệ 72 dùng PRIMARY đóng băng |
| Không có tên đường | NO_STREET | Chỉ dòng chưa được đơn/tập giải trước đó |
| Thiếu đa giác cũ | GEOM_UNUSABLE:WARD_INCOMPLETE | v6 khác lớp đa giác cũ của 60 |
| MULTI | SET_HIT / SET_MISS / SET_SINGLE và MULTI_TOUCHED_4+ | Tách tập đã có thông tin; không ánh xạ từng dòng 1–1 |
| Không có hình học / ngoài phường mới | NO_STREET_GEOMETRY + STREET_NOT_IN_NEW_WARD | 72 tách hai nhóm |
| Phường mới thiếu đa giác | GEOM_UNUSABLE:NO_NEW_POLYGON | Giữ thứ tự ưu tiên nhóm của 113 |
| Khác | OTHER | Gồm lớp hình học không dùng được vì lý do khác |

Nguồn: `review_run5_counts.json/diagnosis`, `review_run5_rows.csv` cùng thư mục chẩn đoán. Đây là đối chiếu trên tập phát triển đã dùng; không suy hiệu quả mới bằng cách trừ hai bảng dùng hệ khác nhau.

## 7. Cổng N10a — neo số nhà từ tập phát triển

Truy vấn là dòng chính PRIMARY trả tập hoặc từ chối, có tên đường và số nhà đọc được; lấy số nguyên đầu (kể cả dạng xuyệt), không lấy số ngõ khi house rỗng. Neo là dòng khác trong bốn bộ có đáp án RESOLVED, cùng mã phường mới, cùng street_key, khác số truy vấn và cùng chẵn/lẻ. Loại mọi dòng SAME_SITE bằng đúng hàm của A15, so số nhà và đường chuẩn hóa; không so đáp án truy vấn. Chỉ nhãn trong vai neo được dùng, không truy cập gold/gold_status ở hàm đếm truy vấn. Dòng có thể làm truy vấn ở lượt này và làm neo cho dòng khác ở lượt khác.

Cột “cùng phường cũ” xét hai số neo gần nhất; nếu nhiều neo hòa số, toàn bộ neo tại hai số đó phải có cùng một khóa phường cũ. Không chọn cặp có nhãn thuận lợi.

| Bộ | Truy vấn | Kẹp hai phía | Cụm | Cùng phường cũ | Cụm |
| --- | --- | --- | --- | --- | --- |
| TB729 | 35 | 0 | 0 | 0 | 0 |
| A15 | 145 | 2 | 2 | 2 | 2 |
| A19 | 234 | 3 | 3 | 1 | 1 |
| A24 | 370 | 11 | 9 | 5 | 5 |
| POOLED | 784 | 16 | 13 | 8 | 8 |

Theo [69, Phụ lục A](69_t2_next_round_plan.md), dừng nếu <30 dòng kẹp hai phía cùng chẵn/lẻ. Có **16 dòng / 13 cụm**, nên **GATE_FAIL**; 8 dòng / 8 cụm có hai neo gần nhất cùng phường cũ. Không hiện thực hoặc chấm luật N10a.

Nguồn: `data/interim/evaluation/n10a_gate_20261115/counts.json`, `rows.csv` (chỉ định danh, mã, số đếm). Script mới: `scripts/114_gate_t2_dev_anchors.py`. Đây là cổng trên dữ liệu đã dùng; không phải đánh giá ngoài fold hoặc trên C1.

## 8. Lệnh lần 5 và phạm vi

Mọi lệnh Python chạy qua WSL trong `~/.venv_dacn`, `PYTHONDONTWRITEBYTECODE=1`; không cài dependency.

| Lệnh | Thời gian thực | Log trong `data/interim/agent_logs/` |
| --- | --- | --- |
| `python -u data/interim/agent_logs/b0_b1_run5_review.py` | 106.11 giây | `b0_b1_run5_review.log` |
| `python -m scripts.114_gate_t2_dev_anchors` | 4.95 giây | `b0_b1_run5_n10a.log` |
| `python -m scripts.111_build_t2_dev_pooled_v2 --check-a24` | 5.55 giây | `b0_b1_run5_check_a24.log` |
| `python -m unittest tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve tests.test_t2_a21_dev tests.test_t2_x6_polygons -v` | 1.50 giây | `b0_b1_run5_tests_final.log` |

Lệnh review gọi `classify_row` của 113 trên cả bốn bộ bằng PRIMARY đóng băng, đếm năm khóa N10b và các mô tả B1; không ghi đè dump hoặc đầu ra lần 4. `--check-a24` vẫn MATCH, không dòng lệch. Nhóm bắt buộc 46 PASS; toàn repo và so tên lỗi xem [70, mục 7](70_b0_dev_pooled_v2.md).

Các bảng N10 chỉ xét bộ chính. N10b giữ phạm vi NO_STREET chưa có thông tin của chẩn đoán; không đếm lại những dòng không đường đã được PRIMARY giải bằng đơn/tập. N10a dùng số nhà nên không gồm các dòng chỉ có số ngõ. Đây là định nghĩa mẫu số được ghi rõ để không lẫn với cổng B1.

Không thay hệ, tham số hoặc ngưỡng; không sửa script 103/104/108/109/110/112, không sửa tracker/README/AGENTS, raw, gold, split, run đã đóng băng. Không commit. Mọi bảng theo dòng và mô tả mốc chỉ nằm trong `data/interim/`; docs chỉ chứa số đếm, nhóm và tên tỉnh công khai.

Kiểm tra cuối: SHA-256 cả sáu script được bảo vệ không đổi. CSV N10a có 784 dòng, CSV chẩn đoán gộp có 1.930 dòng; đều có BOM UTF-8, không trùng (dataset,row_id), không có cột địa chỉ, tọa độ hay đáp án. Nguồn: `data/interim/agent_logs/b0_b1_run5_validation.json`.
