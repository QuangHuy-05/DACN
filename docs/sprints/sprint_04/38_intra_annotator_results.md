# 38. Độ ổn định của người gán (intra-annotator) — vòng 1 so với vòng 2

**Ngày chấm:** 02/11/2026. **Người gán:** chủ dự án (một người); đây là độ ổn định của một người qua thời gian, **không phải IAA** (IAA vẫn `NOT_MEASURED`). **Tập:** 30 mẫu gán lặp (15 TB729 + 15 TB243), guideline `s4-span-v2` ở cả hai vòng, mã hiển thị xáo lại ở vòng 2. **Bộ chấm:** `scripts/81_score_intra_annotator.py` nguyên trạng ([26](26_intra_annotator_scorer.md)); vòng 1 là reference, vòng 2 là prediction.

Đầu ra cục bộ (gitignored, có thể chứa chuỗi địa chỉ trong phần chẩn đoán): `data/interim/annotation/sprint04/intra_annotator_round2_20261102_{all,exposed,unexposed,kappa_sensitivity}_v1/`; đầu vào nhóm con ở `intra_annotator_round2_20261102_inputs/`. Export vòng 2 đóng băng trước mọi QA và chấm: `repeat_round2_export_20261027/export_freeze_manifest.json`, SHA-256 `13d39ed7…9cc6`; export vòng 1 `397d3899…ad57`.

**Khai báo trước khi chấm** (ghi trong manifest đóng băng):
- chấm cả 30 mẫu bằng bộ chấm nguyên trạng;
- chạy lại cùng bộ chấm trên hai nhóm theo quyết định 12 của [24](24_owner_decisions_20261015.md);
- thêm CI bootstrap theo mẫu 95% cho F1 trùng span, B = 10.000, seed 20261014.

Phép độ nhạy Kappa ở mục 2 là **hậu nghiệm**, thêm sau khi thấy Kappa không đo được.

## 1. Kết quả chính

| Chỉ số | Giá trị |
|---|---|
| Mẫu hợp lệ | 30/30; khoảng cách hai vòng 315,7–317,0 giờ (cổng 168 giờ) |
| F1 trùng span (micro) | **0,835 [0,761; 0,902]**; P 0,817, R 0,854; tp/fp/fn 76/17/13 |
| Mẫu có span giống hệt hai vòng | 17/30 |
| Kappa theo token | `NOT_MEASURED_TOKEN_ALIGNMENT`: hai span ở vòng 2 kết thúc giữa một từ |
| T1 (`address_system`) | 21/22 khớp, **Kappa 0,891**; trống chỉ ở vòng 1: 5, chỉ ở vòng 2: 2, cả hai vòng: 1 |
| Phân bố T1 | vòng 1: `cu` 6, `moi` 16, `Lai` 0; vòng 2: `cu` 7, `moi` 15, `Lai` 0. Một mẫu đổi `moi` → `cu` |

Theo nhãn (F1, support vòng 1):

| Nhãn | Support | F1 |
|---|---|---|
| TenDuong | 20 | 0,923 |
| PhuongXa | 30 | 0,889 |
| SoNha | 17 | 0,882 |
| QuanHuyen | 6 | 0,769 |
| Khac | 14 | 0,690 |
| ToaNha/CanHo, MocDinhVi | 1 mỗi nhãn | 0 (support quá nhỏ) |

Phân rã 30 lỗi:
- 7 lỗi biên, ví dụ một vòng đưa phần ghi chú trong ngoặc vào span số nhà, hoặc span dính khoảng trắng;
- 7 lỗi nhãn, ví dụ số nhà và tên đường đổi vai, hoặc mốc và tòa nhà;
- 3 span thừa;
- 0 span bỏ sót.

## 2. Độ nhạy (hậu nghiệm): bỏ 2 mẫu có span cắt giữa từ

Trên 28 mẫu còn lại: F1 0,864, **Kappa token 0,907**, T1 20/21. Hai span cắt giữa từ là lỗi thao tác (thiếu ký tự cuối khi bôi đen), không phải bất đồng về nhãn. Số Kappa này chỉ để tham khảo, không thay số chính.

## 3. Theo nhóm tiếp xúc (quyết định 12, cách b)

| Nhóm | Mẫu | F1 trùng span [CI 95%] | Mẫu giống hệt | T1 khớp |
|---|---|---|---|---|
| Có "anh em" trong track | 14 | 0,819 [0,700; 0,930] | 8/14 | 8/8 |
| Không | 16 | 0,849 [0,763; 0,933] | 9/16 | 13/14 |

Không thấy dấu hiệu nhóm có tiếp xúc ổn định hơn: hai CI chồng nhau nhiều và nhóm tiếp xúc còn thấp hơn một chút. Lưu ý: tại thời điểm chấm, thư mục export track còn trống, nên **chưa xác nhận được** các mẫu anh em đã thực sự được gán trước vòng 2. Nếu track chưa bắt đầu thì không có tiếp xúc, và hai nhóm chỉ là một cách chia ngẫu nhiên.

## 4. QA toàn vẹn export vòng 2

0 thiếu mẫu, 0 prediction, 0 lệch text, 0 chồng span, 0 span thiếu hệ, 0 ô `khac_type` (đúng với config v2). Hai lỗi:
- 2 mẫu `address_system` trống mà không có cờ `temporal_ambiguity` kèm lý do (vòng 1 có 6 mẫu như vậy);
- 2 mẫu span dính khoảng trắng ở mép (vòng 1 có 2).

Thời gian gán vòng 2: trung vị 53 giây/mẫu, lớn nhất 109 giây; cả vòng khoảng 30 phút.

## 5. Diễn giải và giới hạn

- F1 0,835 nghĩa là khoảng 1/6 span thay đổi giữa hai lần gán của cùng một người. Phần lớn là quyết định biên và vai trò của số, đúng các điểm đã thành quy tắc R2, R4, R5 của guideline.
- `Khac` (0,690) kém ổn định nhất. Đây là nhãn mà v3 đã bổ sung `khac_type`; vòng gán lặp dùng v2 nên chưa đo được tác dụng của v3.
- `Lai` có support 0 ở cả hai vòng, nên độ ổn định T1 không nói gì về lớp `Lai`.
- Tập gán lặp là mẫu phân tầng có chủ đích, 30 mẫu; một người gán; không có phân xử. Kết quả có thể bị đẩy lên do nhớ mẫu, dù khoảng cách khoảng 13 ngày.
- Số này dùng làm trần tham khảo cho F1 của mô hình trên dữ liệu Sprint 4: chênh nhỏ hơn mức dao động của chính người gán thì không nên diễn giải là khác biệt thật.

## 6. Bước tiếp theo

- Mở cho chủ dự án danh sách lỗi QA chi tiết của vòng 1 (đã giữ kín tới khi vòng 2 export xong).
- Phân xử (chủ dự án): 13 mẫu có span khác nhau và 1 mẫu T1 khác nhau, quyết nhãn cuối thành version mới. Agent chỉ liệt kê vị trí khác nhau của hai vòng, không đề xuất nhãn.
