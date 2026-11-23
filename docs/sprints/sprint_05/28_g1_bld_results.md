# 28. Kết quả G1-BLD: nâng tập 2–3 phường bằng mật độ toà nhà

**Ngày:** 23/11/2026. **Khai báo:** [27](27_g1_bld_declaration.md) (kèm mục 5 Sửa đổi, ghi trước khi nối nhãn). **Mã:** `scripts/131_g1_bld.py`, `src/evaluation/s5_g1_bld.py`, `tests/test_s5_g1_bld.py`.
**Kết luận: `NEGATIVE`.** Không θ nào đạt chuẩn chọn ở bất kỳ lượt LOSO nào, nên không nâng dòng nào.

## 1. Thứ tự và SHA

Đúng thứ tự khai báo: đặc trưng không nhãn, quyết định LOSO, rồi chấm.

| Bước | File (`data/interim/sprint05/g1_bld/`) | SHA-256 |
|---|---|---|
| Đặc trưng | `features.json` | `784933b8af480446e7eb1b97c2f614ee4b59c873b28a2502b9feabd796678d50` |
| Quyết định | `decisions.json` | `a18ac0bc284e43605293aedec621450fc6f7e374ecb726938e0dc7e0bfbd2820` |
| Chỉ số chi tiết | `metrics.json` | (bản đếm công khai dưới đây) |
| Chỉ số đếm | `data/processed/evaluation/sprint05/g1_bld_20261123_v1/metrics_counts.json` | `28bf7f30e50834a1ab916e00c326e60ec48aebf7229ca38dc4a7579b3325eb5e` |

Câu trả lời đóng băng `answers_without_gold.json`: SHA khớp `answer_sha256` của manifest (`8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893`). SHA năm dump khớp `input_sha256`.
Đặc trưng: 471 dòng có đoạn đường (khớp O1, [26](26_o1_gates.md)); 17 dòng loại (16 không có đa giác mới hoặc đường OSM, 1 không có đoạn trong ứng viên nào). Ở θ = 0,80 có 79 dòng đạt luật, khớp O1.
Lượt `--decide` chỉ nạp nhãn của bốn nguồn huấn luyện (test `test_decide_loads_only_training_labels`). Quyết định lưu trước `--score`.

## 2. θ chọn ở từng lượt LOSO

Chuẩn: θ nhỏ nhất có độ chính xác ≥ 0,91 và ≥ 10 dòng nâng trên bốn nguồn huấn luyện. Bảng: số dòng nâng / đúng / độ chính xác trên bốn nguồn huấn luyện (nguồn: `metrics.json`, `selection_trace`).

| Nguồn giữ lại | θ = 0,70 | 0,75 | 0,80 | 0,85 | 0,90 | θ chọn | Dòng nâng |
|---|---|---|---|---|---|---|---|
| TB729 | 140/96 (0,686) | 112/74 (0,661) | 75/52 (0,693) | 50/38 (0,760) | 28/23 (0,821) | không | 0 |
| A15 | 119/82 (0,689) | 95/62 (0,653) | 66/46 (0,697) | 45/34 (0,756) | 24/19 (0,792) | không | 0 |
| A19 | 115/81 (0,704) | 93/64 (0,688) | 60/43 (0,717) | 43/32 (0,744) | 22/18 (0,818) | không | 0 |
| A24 | 89/60 (0,674) | 73/48 (0,658) | 52/34 (0,654) | 31/23 (0,742) | 15/13 (0,867) | không | 0 |
| C1 | 117/81 (0,692) | 91/60 (0,659) | 63/45 (0,714) | 43/33 (0,767) | 23/19 (0,826) | không | 0 |

Độ chính xác chỉ tăng đơn điệu theo θ và chưa chạm 0,91 ở θ = 0,90 (cao nhất 0,867). Số dòng ở θ = 0,90 còn 15–28, ít hơn nhiều so với cổng 30 của gói.

## 3. Bảng tiêu chí (gộp LOSO)

| Mã | Tiêu chí | Kết quả | Đạt |
|---|---|---|---|
| BLD-C1 | độ chính xác phần nâng ≥ 0,90 | không có dòng nâng (không xác định) | không |
| BLD-C2 | ≥ 30 dòng nâng | 0 dòng | không |
| BLD-C3 | lỗi đơn thêm ≤ 10% câu đúng thêm | 0 lỗi, 0 câu đúng thêm; không có phần nâng để so | không |
| BLD-C4 | độ chính xác câu đơn mỗi nguồn không giảm quá 0,01 | giảm 0,000 ở cả năm nguồn | đạt (do không nâng) |

Theo nguồn (LOSO, không nâng): câu đơn nền / đúng / độ chính xác: TB729 69 / 65 / 0,9420; A15 149 / 136 / 0,9128; A19 174 / 161 / 0,9253; A24 292 / 264 / 0,9041; C1 187 / 170 / 0,9091. Gộp 871 / 796 / 0,9139.
CI bootstrap cụm và cận Wilson không tính được vì không có dòng nâng. Số trùng cặp (mã phường, đường) với nguồn huấn luyện: 0 (không có dòng nâng).

## 4. Mô tả (không dùng chọn, không vào kết luận)

Cổng tổng ≥ 20 toà nhà giữ nguyên; θ = 0,80 cố định, năm nguồn. Nhãn nối sau quyết định.

**Luật gốc (tỷ lệ toà nhà thô), θ = 0,80.** Gộp 79 dòng nâng, 55 đúng, 24 sai; độ chính xác 0,6962; cận Wilson một phía 0,6058; CI bootstrap cụm 95% [0,5949; 0,7949]. BLD-C1 và BLD-C3 không đạt.

| Nguồn | Câu đơn nền (đúng/số) | Nâng | Đúng | Sai | Acc nền | Acc mới | Giảm |
|---|---|---|---|---|---|---|---|
| TB729 | 65/69 | 4 | 3 | 1 | 0,9420 | 0,9315 | 0,0105 |
| A15 | 136/149 | 13 | 9 | 4 | 0,9128 | 0,8951 | 0,0177 |
| A19 | 161/174 | 19 | 12 | 7 | 0,9253 | 0,8964 | 0,0289 |
| A24 | 264/292 | 27 | 21 | 6 | 0,9041 | 0,8934 | 0,0107 |
| C1 | 170/187 | 16 | 10 | 6 | 0,9091 | 0,8867 | 0,0224 |

**Biến thể chuẩn hoá chiều dài (toà nhà trên 100 m), θ = 0,80.** Gộp 17 dòng nâng, 10 đúng, 7 sai; độ chính xác 0,5882; Wilson một phía 0,3934; CI [0,3125; 0,8235]. Biến thể nâng ít dòng hơn và không chính xác hơn.

| Nguồn | Nâng | Đúng | Sai | Giảm |
|---|---|---|---|---|
| TB729 | 1 | 0 | 1 | 0,0135 |
| A15 | 3 | 3 | 0 | -0,0017 |
| A19 | 2 | 2 | 0 | -0,0008 |
| A24 | 7 | 3 | 4 | 0,0111 |
| C1 | 4 | 2 | 2 | 0,0086 |

## 5. Kết luận

- G1-BLD là `NEGATIVE` theo khai báo: BLD-C1, C2, C3 không đạt; C4 chỉ đạt vì không nâng gì.
- Mật độ toà nhà không đủ để chọn phường: ở θ = 0,80 độ chính xác chỉ 0,70 (so với hệ nền 0,91), và dòng nâng làm giảm độ chính xác câu đơn của cả năm nguồn (0,011 đến 0,029).
- Độ chính xác chỉ đạt 0,87 ở θ = 0,90 (A24 giữ lại), vẫn dưới 0,91, và còn dưới 30 dòng. Không có ngưỡng nào trong lưới cho kết quả dùng được.
- Biến thể chuẩn hoá chiều dài không cứu được tín hiệu.
- Hệ nền giữ nguyên. Không nâng dòng nào. Hướng Open Buildings dạng đặc trưng mật độ dừng ở đây. Không thử thêm ngưỡng ngoài lưới đã khai báo.

## 6. Giới hạn

- LOSO trên năm nguồn đã dùng phát triển hệ nền; chưa phải tập kiểm tra ngoài. S3 không có dump hình học nên không có trong gói.
- Mật độ toà nhà đo nơi đông nhà dọc đoạn đường của ứng viên, không phải vị trí số nhà. Ứng viên không có đoạn đường tính 0 toà nhà, nên đúng ứng viên có thể bị bỏ sót.
- Open Buildings có sai số nhận dạng; ngưỡng lọc cố định trước (confidence ≥ 0,7, 15–1.000 m², vùng đệm 40 m).
- Các nguồn có địa chỉ trùng (63 cặp khác nhau trong 79 dòng ở θ = 0,80); phần mô tả ở mục 4 chưa loại trùng. Số nâng/đúng ở mục 4 vì vậy lệch theo cụm, và CI cụm đã tính theo cụm nguồn.
- Nhãn `gold` là khoá phường mới đã dùng ở đánh giá S1; không mở lại nhãn.
- Dữ liệu dẫn xuất (toạ độ, khoá, địa chỉ) chỉ ở `data/interim/sprint05/g1_bld/`; thư mục `processed` chỉ chứa số đếm.
