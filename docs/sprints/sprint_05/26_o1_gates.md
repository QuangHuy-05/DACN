# O1: cổng đếm không nhãn cho Overture và Open Buildings

Ngày chạy: 23/11/2026. Mã: `scripts/130_o1_gates.py`, `src/evaluation/s5_o1_gates.py`, `tests/test_s5_o1_gates.py`.
Số nguồn: `data/interim/sprint05/o1/gate.json` (SHA-256 `b4bc18fe127da86ed1fdd9e6bcd12b6cb3f20230dc1639e643ab3dc13cecfa98`, file `gate.json.sha256`).
Chỉ đếm. Không đọc gold. `classify_row` chỉ gọi cho dòng chưa trả lời có tập rỗng (nhánh này không đụng `gold`). Câu trả lời: PRIMARY+S1 v6 đã đóng băng, như G0.
Khai báo trước: toà nhà confidence >= 0,7 và 15 <= diện tích <= 1.000 m2; vùng đệm 40 m; >= 20 toà nhà; tỷ lệ đầu >= 0,8.
Phạm vi: 5 bộ có dump (TB729, A15, A19, A24, C1). S3 không có dump hình học nên chưa tính (107 dòng tập >= 2 của S3 nằm ngoài O1-BLD).

## Kết quả

| Nguồn | Số đếm | Cổng | Kết luận |
|---|---|---|---|
| O1-ROAD: dòng có segment Overture cùng tên giao phường mới | 24 (19 cặp mã phường + đường khác nhau) | >= 30 | FAIL |
| O1-ROAD: trong đó giao đa giác phường cũ ứng viên | 24 (cả 24 có >= 30 m trong ứng viên) | (không có cổng riêng) | không đổi kết luận |
| O1-BLD: dòng tập >= 2 có >= 20 toà nhà và tỷ lệ đầu >= 0,8 | 79 (63 cặp khác nhau) | >= 30 | PASS |
| Kiểm chất lượng Overture: tên OSM tìm thấy trong Overture | 98,2% | (kiểm) | Overture lặp OSM |

## O1-ROAD

Dòng chưa trả lời, tập rỗng, thuộc hai nhóm: "đường không nằm trong phường mới" 109 (như G0) và "không có hình học đường" 100. Khớp tên chính xác sau chuẩn hoá (số tuyệt đối, bỏ tiền tố đường/phố), tên lấy từ `names.primary` và `names.common.vi`.

| Nhóm | Dòng | Có segment trong phường mới | Giao ứng viên | Có nguồn ngoài OSM |
|---|---|---|---|---|
| Đường không nằm trong phường mới | 109 | 21 | 21 | 0 |
| Không có hình học đường | 100 | 3 | 3 | 0 |
| Tổng | 209 | 24 | 24 | 0 |

Theo bộ (tìm thấy): A19 9, C1 8, A24 3, TB729 3, A15 1. Hai dòng nhóm "không có hình học" không có đa giác phường mới.
Nhận xét: 185 trên 209 dòng không có đường cùng tên trong phường mới ở cả Overture. Số tìm thấy (24) thấp hơn cổng 30. Cả 24 đều có nguồn OSM (xem phần chất lượng), nên không có thông tin độc lập với OSM.

## O1-BLD

Dòng PRIMARY+S1 trả tập >= 2 có dump: 488 (TB729 13, A15 76, A19 115, A24 181, C1 103). 17 dòng không có đường OSM trong phường mới; còn 471 dòng có phần đường theo ứng viên. Toà nhà (đã lọc) quét từ 112.497.425 dòng của 8 ô; giữ 4.197.520 toà nhà nằm gần các đoạn đường liên quan (lưới 0,005 độ).
Mỗi toà nhà trong 40 m của đoạn đường được gán cho ứng viên có đoạn đường gần nhất.

| Chỉ số | Số dòng |
|---|---|
| Có >= 20 toà nhà | 470 |
| Tỷ lệ đầu >= 0,6 | 251 |
| Tỷ lệ đầu >= 0,7 | 145 |
| Tỷ lệ đầu >= 0,8 | 79 |
| Tỷ lệ đầu >= 0,9 | 28 |

Theo bộ, dòng đạt cổng (>= 20 toà nhà, tỷ lệ đầu >= 0,8): TB729 4, A15 13, A19 19, A24 27, C1 16.
Giới hạn:
- Cổng chỉ đo độ tập trung toà nhà, chưa biết tỷ lệ đầu có đúng với phường thật hay không (không dùng nhãn). Cần kiểm LOSO nếu làm G1.
- Tỷ lệ phụ thuộc chiều dài đoạn đường từng ứng viên: ứng viên có đoạn dài hơn tự có nhiều toà nhà hơn. Chưa chuẩn hoá theo chiều dài.
- 464 trong 470 dòng có >= 2 ứng viên cùng có toà nhà, nên tỷ lệ 0,8 là phân biệt thực, không phải do chỉ một ứng viên có đoạn đường.
- 63 cặp (mã phường, đường) khác nhau trong 79 dòng; các bộ có địa chỉ trùng.

## Kiểm chất lượng Overture

| Chỉ số | Giá trị |
|---|---|
| Segment có tên (primary hoặc common.vi) | 807.657 trên 6.523.515 |
| Segment mọi loại có nguồn ngoài OpenStreetMap | 26.911 |
| Segment có tên có nguồn ngoài OpenStreetMap | 0 |
| Phường mới trong dump / có đường OSM có tên | 900 / 799 |
| Cặp (phường mới, tên đường) của OSM | 11.016 |
| Trong đó có cùng tên trong Overture | 10.819 (98,2%) |
| Segment có tên trong 799 phường đó, nguồn ngoài OSM | 0 trên 433.793 |

Kết luận: Overture lặp lại OSM. Toàn bộ segment có tên đều có nguồn OSM; 26.911 segment nguồn khác đều không có tên. Phần "tìm thấy thêm" 24 dòng ở O1-ROAD là OSM mới hơn dump cũ hoặc khác biến thể tên, không phải dữ liệu độc lập.
Giới hạn: danh mục OSM là catalog hình học của dump (594 tên đường dùng bởi các dòng), không phải toàn bộ OSM; vì vậy không báo số tên Overture-only (không có nghĩa).

## Đề xuất

1. Không dùng Overture roads làm nguồn bổ sung hình học đường: 24 trên 30, không có nguồn độc lập OSM. Loại hướng này.
2. Open Buildings: PASS về đếm (79 dòng, 63 cặp khác nhau, so với cổng 30). Có thể làm G1 dạng đặc trưng "tỷ lệ toà nhà theo ứng viên" cho dòng tập >= 2, nhưng phải khai báo trước ngưỡng, chuẩn hoá theo chiều dài đoạn, và kiểm bằng LOSO. Trần lợi ích: tối đa 79 trên 488 dòng tập >= 2 có dump (khoảng 16%), cộng thêm S3 nếu dựng dump.
3. Trước khi làm G1, cần quyết định có cho phép dùng gold ở bước kiểm LOSO không (O1 chưa kiểm độ đúng của tỷ lệ).
4. Giấy phép: Open Buildings CC BY-4.0 (hoặc ODbL khi kết hợp); Overture có thành phần ODbL/TomTom. Dẫn xuất chỉ ở `data/interim/sprint05/o1/`; không đưa toạ độ toà nhà vào repo công khai.
