# 71. B1 — Cổng đếm mốc ngõ và số nhà dạng xuyệt

**Ngày:** 15/11/2026. **Lần chạy:** 4; bổ sung mô tả theo review lần 5. **Kết luận:** `GATE_PASS`.

## 1. Căn cứ pháp lý

Đã đọc toàn văn Điều 7 Thông tư 08/2024/TT-BXD tại [Thư Viện Pháp Luật](https://thuvienphapluat.vn/van-ban/Xay-dung-Do-thi/Thong-tu-08-2024-TT-BXD-danh-so-va-gan-bien-so-nha-cong-trinh-xay-dung-613451.aspx), truy cập 15/11/2026. Trích ngắn: “tên ngõ được đặt tên theo số nhà mặt đường, phố nằm kề ngay trước đầu ngõ”. Khoản 1a áp dụng khi ngõ chưa có tên riêng và lấy số nhà nhỏ hơn nằm liền trước cửa ngõ. Khoản 2 áp dụng cách tương tự cho ngách dựa vào số nhà mặt ngõ. Khoản 1c, 2c quy định chiều đánh số; khoản 3 cho phép quyết định riêng với trường hợp đặc thù. Đây là căn cứ cho cổng khả thi, không chứng minh mọi tên OSM tuân thủ quy định. PDF hợp nhất trên moc.gov.vn trả lỗi truy cập; không bỏ kiểm tra TLS.

## 2. Định nghĩa và nguồn

Dòng xét là dòng chính có đường mà PRIMARY với tham số A24 đóng băng trả tập hoặc từ chối. Chỉ đọc trường đầu vào/lớp của dump; không truy cập `gold`, `gold_status`, kết quả chấm hoặc file kiểm mù. Cờ scored chỉ chọn bộ chính đã xác định. Số truy vấn tách thành số nhà đầu, số ngõ trong head và số đầu trước dấu xuyệt.

- (a) Đọc `data/raw/osm/vietnam-internal.osh.pbf` chỉ đọc. Lấy phiên bản highway còn hiệu lực tại 30/06/2025, khớp tên ngõ/ngách/hẻm/kiệt và street_key. Vị trí mốc ở điểm trên way gần đường chính nhất; ưu tiên khoảng cách nhỏ nhất.
- (b) Ghép `data/interim/osm/osm_old_snapshot_full.csv` với chỉ mục điểm hiện có `data/interim/osm/boundaries_s4_v3/element_points.csv`, source=snapshot. Giữ quy ước điểm đại diện way của chỉ mục.
- Hình học đường lấy từ dump v6 cả bốn bộ, bỏ bản sao hình học. Mốc phải nằm trong đa giác phường mới hoặc cách nó không quá 50 m; không suy thêm đa giác thiếu. Hai phía có số nhỏ hơn/lớn hơn nghiêm ngặt và cùng chẵn/lẻ với số truy vấn. Hai mốc gần nhất được xét có cùng một đa giác cũ v6 phủ cả hai điểm hay không. Hoà số giữ thứ tự nguồn tất định.

## 3. Kết quả

| Bộ | Dòng xét | Có số | Kẹp (a) | Kẹp (b) | Kẹp (a)+(b) | Cùng đa giác cũ (a) | (b) | (a)+(b) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TB729 | 40 | 36 | 11 | 3 | 14 | 6 | 0 | 8 |
| A15 | 145 | 145 | 29 | 14 | 40 | 17 | 6 | 23 |
| A19 | 236 | 235 | 40 | 10 | 45 | 24 | 1 | 25 |
| A24 | 372 | 372 | 60 | 23 | 71 | 34 | 5 | 41 |
| POOLED | 793 | 788 | 140 | 50 | 170 | 81 | 12 | 97 |

| Bộ | Số nhà đầu | Số ngõ | Số đầu xuyệt |
| --- | --- | --- | --- |
| TB729 | 34 | 1 | 1 |
| A15 | 144 | 0 | 1 |
| A19 | 230 | 1 | 4 |
| A24 | 362 | 2 | 8 |
| POOLED | 770 | 4 | 14 |

Phân bố khoảng cách số của hai mốc kẹp trên tập gộp (số dòng); phân bố từng giá trị nằm trong `counts.json`:

| Khoảng cách số | (a) | (b) | (a)+(b) |
| --- | --- | --- | --- |
| ≤10 | 12 | 3 | 16 |
| 11–50 | 60 | 11 | 71 |
| 51–100 | 25 | 10 | 33 |
| 101–200 | 24 | 13 | 29 |
| >200 | 19 | 13 | 21 |

Luật khai báo: dưới 40 dòng kẹp (a)+(b) thì GATE_FAIL. Quan sát 170 dòng; kết luận **GATE_PASS**. B1 chỉ đếm; chưa viết hoặc chấm luật B3.

Nguồn: `data/interim/evaluation/b1_lane_anchor_gate_20261112/counts.json` và `rows.csv`. CSV chỉ có định danh, mã và số đếm, mỗi dòng xét xuất hiện một lần; không lặp thêm lần pooled.

## 4. Lệnh, sửa lỗi và kiểm thử

| Lệnh Python trong WSL | Thời gian | Log trong `data/interim/agent_logs/` |
| --- | --- | --- |
| `python -u -m scripts.112_gate_t2_lane_anchors` | 127.418 giây | `b0_b1_run4_gate.log` |

Sửa mã cũ: dùng chỉ mục điểm thay cho giải mã fingerprint như WKT; hợp đường từ cả bốn dump; kiểm highway và phiên bản cuối kể cả đổi tên/xoá tag; dùng điểm trên way; không nhân đôi CSV khi tính pooled; đếm cùng đa giác và phân bố khoảng cách riêng cho ba loại mốc. Ngưỡng 40 giữ nguyên. Test dùng tên tổng hợp, gồm kiểm truy cập nhãn và các trường hợp way mất hiệu lực. Kết quả test và giới hạn toàn repository xem mục 7 của [70](70_b0_dev_pooled_v2.md).

## 5. Mô tả bổ sung theo review lần 5

Trần số dòng cho B3 dưới đây chỉ là số dòng có hai **điểm mốc** cùng nằm trong một đa giác cũ v6. Không kiểm đoạn đường nối hai mốc có nằm trọn trong đa giác hay không; không phải số câu trả lời đúng hoặc ước lượng độ chính xác. Khoảng cách là chênh lệch **số** giữa hai mốc, không phải mét. Không đổi cổng B1 hoặc ngưỡng 40.

| Bộ | Cùng đa giác | Cụm | Khoảng số ≤100 | Cụm | Khoảng số ≤50 | Cụm |
| --- | --- | --- | --- | --- | --- | --- |
| TB729 | 8 | 6 | 7 | 6 | 5 | 4 |
| A15 | 23 | 20 | 16 | 14 | 14 | 12 |
| A19 | 25 | 23 | 19 | 18 | 12 | 12 |
| A24 | 41 | 29 | 33 | 23 | 26 | 20 |
| POOLED | 97 | 64 | 75 | 49 | 57 | 38 |

Nguồn: `data/interim/evaluation/b1_lane_anchor_gate_20261112/review_run5_ceilings.json`, đếm từ `rows.csv` lần 4. Cụm là mã phường mới; số cụm gộp đã bỏ trùng giữa các bộ.

Mốc (a) đếm theo way OSM duy nhất, chỉ các way có hình học và xác định được điểm gần đường chính. “Đã trích” dùng các khóa đường được hỏi của bốn bộ; “Trong phường truy vấn” giữ thêm điều kiện dải 50 m của B1 và hợp theo way_id. Khoảng cách tới đường chính là khoảng cách mét giữa điểm trên way và điểm gần nhất trên hình học đường hợp từ bốn dump.

| Phạm vi mốc (a) | Số mốc | Trong đó Ngách | ≤10 m | >10–30 m | >30–100 m | >100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Đã trích | 9755 | 1 | 7060 | 259 | 1215 | 1221 |
| Trong phường truy vấn | 3452 | 0 | 2571 | 83 | 418 | 380 |

Nguồn: `review_run5_lane_descriptors.json` cùng thư mục. Hàm mô tả chạy trên bản sao trong bộ nhớ của hàm trích mốc để giữ thêm loại way và khoảng cách; script 112 không đổi. Không lọc lại mốc hoặc tính lại kết luận GATE_PASS sau khi nhìn bảng này.
