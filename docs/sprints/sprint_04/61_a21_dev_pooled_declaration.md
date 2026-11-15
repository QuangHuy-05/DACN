# 61. Gói A21, khai báo: chọn tham số trên tập phát triển gộp (X0) và năm lớp không cần tải (X1–X5)

**Ngày khai báo:** 10/11/2026.
- Ghi trước khi chạy bước `--evaluate`.
- Các bước `--dump` chỉ dựng lại các lớp đã có của A18 `full`.

**Phép làm:** chủ dự án duyệt giai đoạn 0 và 1 của báo cáo [60](60_t2_new_to_old_review_research_plan.md), không tải dữ liệu.

**Mã:**
- `scripts/108_run_t2_a21_dev_pooled.py`;
- `src/evaluation/t2_a21_dev.py` (luật thuần, có test);
- dùng lại các họ hệ A8, A12, A17, A18 và `t2_b1_guard.py` (A20).

## 1. Dữ liệu và giao thức

**Tập phát triển gộp:**
- TB729 (188 dòng có đáp án);
- A15 (331 dòng bộ chính);
- A19 (536 dòng bộ chính);
- tổng 1.055 dòng.

Cả ba **đã được chấm** nên mọi số ở đây là **phát triển, không phải kiểm tra ngoài**.

**Kiểm định chéo theo cụm:**
- K = 5 fold theo cụm (mã phường mới), chia tất định (`random.Random(20261110)`).
- Mọi lựa chọn (tham số họ hệ, ngưỡng τ của X3) làm trên 4 fold rồi áp lên fold còn lại.
- Kết quả là **câu trả lời ngoài fold** trên toàn bộ 1.055 dòng.

**Mục tiêu chọn tham số:** như A18 H3, chọn điểm lưới có **nhiều câu trả lời đơn nhất với rủi ro ≤ 10%** trên các fold huấn luyện.

**Hệ được báo cáo:**
- VOTE-AXIS (hệ chính, có và không có B1);
- CONSENSUS;
- GEOM;
- INDEX+GEOM (có và không có B1).

**Thước đo** như A18/A19:
- câu trả lời đơn: trả lời / đúng / lỗi, độ phủ, độ chính xác;
- câu trả lời tập: số dòng có tập, tỷ lệ tập chứa đáp án, kích thước trung bình;
- độ phủ thông tin.

Báo theo từng bộ và gộp. So sánh ghép cặp dùng kiểm định đổi dấu theo cụm (`cluster_sign_flip`).

**Kiểm tái lập:** tham số đóng băng trên Data 07 (A18 `full`) áp lên dữ liệu đã lưu phải cho lại số của hệ chính VOTE-AXIS+B1:
- TB729: 54 / 49 / 5;
- A15: 111 / 101 / 10;
- A19: 138 / 127 / 11.

## 2. Các thử nghiệm và tiêu chí (khai báo trước)

| Mã | Nội dung | Tiêu chí (trên tập gộp, ngoài fold) |
|---|---|---|
| X0 | Chọn tham số trên tập gộp thay cho Data 07 | Báo cáo Δ đúng / Δ lỗi so với tham số Data 07 trên cùng dòng. **Chấp nhận làm nền** nếu rủi ro ngoài fold ≤ 0,10 và số câu đúng không thấp hơn. Nền cho X1–X5 là nền nào thắng |
| X1 | Lớp vị trí đối tượng có tên của OSM (thôn, khu dân cư, KĐT, KCN; mốc ≤ 30/06/2025) cho dòng không có đường | **Cổng (không nhãn):** ≥ 40 dòng không có đường có tên khớp một đối tượng nằm trong phường mới; dưới 40 thì dừng. **Đạt** nếu ≥ +15 câu đúng (đơn hoặc tập), độ chính xác đơn ≥ 0,90 và không thêm lỗi so với B1-BLOCK |
| X2 | Chặn câu trả lời từ đường khi hình học không xác nhận (phường trả lời không nằm trong tập phường mà đường chạm, dải 50 m, ≥ 30 m). Biến thể X2b chỉ chặn khi chỉ mục dựa trên ≤ 1 điểm | **Đạt** nếu lỗi đơn giảm ≥ 30% và độ phủ thông tin giảm ≤ 0,02 (câu bị chặn được trả lời dạng tập nếu có thể) |
| X3 | Thu nhỏ tập: giữ phường có tỷ lệ độ dài đường ≥ τ. τ chọn ngoài fold là giá trị lớn nhất cho tỷ lệ tập chứa đáp án ≥ 0,95 trên fold huấn luyện. X3a: tập ban đầu 2–3 phường; X3b: tập ban đầu đến 6 phường, sau khi thu nhỏ ≤ 3 | **Đạt** nếu tỷ lệ tập chứa đáp án ngoài fold ≥ 0,95 và kích thước trung bình giảm ≥ 0,3 (X3a), hoặc độ phủ thông tin tăng mà tỷ lệ chứa đáp án vẫn ≥ 0,95 (X3b). Tập 1 phường sau khi thu nhỏ được báo riêng, **không** tính là câu trả lời đơn |
| X4 | Xếp hạng trong tập: theo tỷ lệ độ dài, hoặc phường cũ chính trước | Chỉ báo cáo: top-1, top-2 trong tập; không đổi câu trả lời |
| X5 | Đa giác phần bù cho phường mới thiếu đúng một đa giác cũ: chẩn đoán vì sao chưa dùng được, thử nới cổng phần bù | **Đạt** nếu thêm câu trả lời mà không thêm lỗi. Chỉ chấm lại các họ dùng hình học (GEOM, INDEX+GEOM) trên các dòng bị ảnh hưởng |

## 3. Giới hạn đã biết

- Ba bộ đã dùng, nên mọi lựa chọn chỉ có giá trị chẩn đoán. Kết luận cuối cần tập dự trữ (báo cáo 60, R6).
- Danh sách từ chỉ loại địa danh của X1 và danh sách B1-BLOCK được viết sau khi đã xem lỗi B1 của A19.
- X1 chỉ dùng điểm `place=*` và vùng là way khép kín. Không dùng quan hệ multipolygon.
