# G0: cổng đếm không nhãn (PA2a, PA2b, PA3)

Ngày chạy: 23/11/2026. Mã: `scripts/129_g0_gates.py`, `src/evaluation/s5_g0_gates.py`, `tests/test_s5_g0_gates.py`.
Số nguồn: `data/interim/sprint05/g0/gate.json` (SHA-256 `30036f8e7a42218c518558a42ddc77874540b1747947dd157f4aea747b60d7b7`, file `gate.json.sha256`).
Chỉ đếm. Không đọc gold, không đọc `scored_rows`. Với dòng đã trả lời, không gọi `classify_row` (hàm này so với gold).

## Kết quả

| Hướng | Số đếm | Cổng | Kết luận |
|---|---|---|---|
| PA2a: câu đơn chọn phường gắn cờ | 32 | >= 30 | PASS (sát ngưỡng) |
| PA2b: dòng có đúng một đường trong vùng đệm 120 m | 0 | >= 30 | FAIL |
| PA3: dòng tập >= 2 có >= 2 điểm cùng chẵn/lẻ | 29 | >= 30 | FAIL (thiếu 1) |
| PA3: điểm nhãn yếu | 2.262 | >= 300 | PASS |

PA3 cần cả hai cổng, nên FAIL.

## PA2a: cờ bất đồng thuận điểm và đa giác

Nguồn: snapshot `osm_old_snapshot_full.csv`, đa giác phường cũ v6, câu trả lời PRIMARY+S1 v6 đã đóng băng.

- Điểm VN có phường và tỉnh: 17.940. Khớp đúng một khoá cũ: 15.209. Không khớp khoá: 2.675. Khoá mơ hồ (bỏ): 56.
- Phường cũ có >= 10 điểm khớp khoá: 203. Có đa giác v6: 203.
- Chỉ 7.736 điểm là way (không có toạ độ, chỉ có dấu vân tay). Phép thử trong/ngoài đa giác dùng điểm node. Phường có >= 10 điểm node: 132.
- Phường gắn cờ (tỷ lệ ngoài đa giác > 0,15): 18 trên 132.
- Câu đơn của PRIMARY+S1 chọn phường gắn cờ, theo bộ:

| Bộ | Câu đơn |
|---|---|
| TB729 | 2 |
| A15 | 5 |
| A19 | 6 |
| A24 | 12 |
| C1 | 1 |
| S3 | 6 |
| Tổng | 32 |

Giới hạn:
- 32 sát ngưỡng 30. Các bộ có thể chứa địa chỉ trùng nhau; chưa khử trùng giữa bộ.
- Cờ chỉ báo bất đồng thuận. Chưa biết dòng nào sai (không dùng nhãn).
- Có 34 câu đơn có khoá không nằm trong `old_wards.csv` (tb729 1, a15 7, a19 7, a24 11, c1 5, s3 3). Các câu này không thể gắn cờ.

## PA2b: đường trong vùng đệm 120 m

- Dòng thuộc nhóm "đường không nằm trong phường mới" (theo `classify_row`, dùng câu trả lời PRIMARY+S1): 109 (tb729 3, a15 8, a19 30, a24 39, c1 29).
- Dòng có đường cùng tên chuẩn hoá giao vùng đệm 120 m: 0.
- Khoảng cách gần nhất từ đường cùng tên đến đa giác phường mới, 9 dòng A24 kiểm tay: từ 5,4 km đến hơn 280 km. Đường cùng tên chỉ có ở nơi khác.
- Kết luận: OSM thiếu đường này quanh phường mới. Vùng đệm không cứu được dòng nào.
- S3 chưa tính: không có dump hình học đã lưu (cần dựng lại hình học bằng script 121). Với 4 bộ có dump, kết quả 0/109 đủ để loại hướng.

## PA3: xếp hạng trong tập và nhãn yếu

Quy ước:
- Số nhà tách kiểu VN: `12A` thành 12, `12/3/5` thành 12, `184-186` thành 184. Số nhà có ngõ/ngách/hẻm/kiệt bị bỏ vì mặt tiền không rõ.
- Điểm OSM trùng (đường, số nhà) với bất kỳ dòng nào của sáu nguồn bị loại: 177 điểm.
- Điểm sạch có số nhà, đường, phường cũ có đa giác: 8.604.

| Bộ | Dòng tập >= 2 | Dòng có >= 2 điểm cùng chẵn/lẻ |
|---|---|---|
| TB729 | 13 | 2 |
| A15 | 76 | 4 |
| A19 | 115 | 5 |
| A24 | 181 | 9 |
| C1 | 103 | 3 |
| S3 | 107 | 6 |
| Tổng | 595 | 29 |

Nhãn yếu: điểm sạch nằm trên đường xuất hiện ở 2 đến 5 phường cũ trong cùng quận/huyện. Số điểm: 2.262, trên 161 đường. Đây là cận dưới số phường đường đi qua (đếm từ điểm, không dùng hình học đường).

Giới hạn:
- 29 trên 595 dòng tập là 4,9%. Thiếu điểm neo theo từng dòng, dù tổng điểm đủ.
- Nhãn yếu chưa kiểm độ đúng.

## Bỏ qua

- PA2c (Voronoi), PA1: không tính.

## Đề xuất

1. PA2b: loại. Không dựng G1 phần vùng đệm.
2. PA2a: có thể làm G1 chỉ với cờ bất đồng thuận. Chỉ tác động tối đa 32 câu đơn, cần khai báo trước ngưỡng và kiểm LOSO. Lợi ích kỳ vọng nhỏ so với dự báo +0,06 đến +0,10.
3. PA3: nhãn yếu đủ (2.262), nhưng điểm neo theo dòng thiếu (29 trên 595). Chỉ nên làm nếu dùng nhãn yếu để học đặc trưng toàn cục, không dùng để nâng riêng từng dòng.
4. Với 3 hướng trên, trần tăng của G1 và G2 đều thấp. Cân nhắc nguồn dữ liệu mới thay vì thêm luật hình học.
