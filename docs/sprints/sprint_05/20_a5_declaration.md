# A5 — khai báo trước khi đo T3 bản luật

Ngày 22/11/2026. Cơ sở: `20_t3_specification.md`, mục 1–4; kế hoạch Sprint 5 mục 4. Đây là phép đo thăm dò trên các tập đã dùng, không phải test ngoài mới.

## Cặp và nhãn

Lấy các dòng bộ chính TB729, A15, A19, A24, C1 và S3 từ bản chép nội bộ, nối theo `row_id` với danh sách dòng đã chấm của từng bộ. Mỗi dòng có hai chuỗi cũ/mới là một cặp dương theo nguồn; không sửa nhãn nguồn. Ghi nhận số dòng thiếu chuỗi và loại khỏi tập. Cặp âm ghép địa chỉ cũ dòng i với địa chỉ mới dòng j trong cùng nguồn, i khác j. Dùng thông tin nguồn đã phân tích để xác định loại, không dùng dự đoán T0 để chọn cặp:

- a: khác phường mới và khác phần tử điểm đã biết.
- b: cùng phường mới, khác đường có mặt.
- c: cùng phường mới, cùng đường có mặt, khác số nhà có mặt.
- d: cùng phường mới, phường cũ khác và phần tử điểm khác theo b hoặc c. Đây là tầng phụ, không suy ra khác địa điểm chỉ từ phường cũ khác.

Mỗi loại dùng tối đa một cặp cho mỗi neo trong mỗi lượt; seed `20261122`. Chia đều mục tiêu giữa bốn loại; khi loại thiếu sức chứa, phân bổ phần còn lại lần lượt a, b, c, d; được lặp neo nhưng không lặp cặp có thứ tự. Nếu tổng sức chứa không đủ thì báo thiếu và không tự gán nhãn. Bốn loại độc quyền theo thứ tự d, c, b, a. Kiểm tra trùng chuỗi và loại cặp có hai chuỗi trùng một cặp dương; không dựng âm bằng cách đổi sang đích khác của cùng phường cũ. Báo số cặp mỗi loại và theo nguồn.

## Luật và đo

Mỗi phía tách span bằng HEUR-JW của demo. Biết chiều cũ → mới theo cấu tạo cặp; không dùng nhãn nguồn hay thành phần nguồn khi suy luận. Yêu cầu đủ tỉnh, phường, đường, số nhà hai phía và quận/huyện phía cũ; tra `T2Table` N2 cũ → mới STRICT, xác thực phường mới bằng bảng. Thiếu, không tra được, hoặc nhiều đích → `KHÔNG XÁC ĐỊNH`. Với các trường đầy đủ và tra duy nhất, so khóa tỉnh, phường mới, đường `street_key`, số nhà chuẩn hóa: tất cả bằng → `KHỚP`, khác bất kỳ trường nào → `KHÔNG KHỚP`. Không chọn mặc định cho ánh xạ mơ hồ. Ghi mã lý do và span nội bộ.

Đây là chiếu rồi so bảo thủ, không thực hiện đầy đủ bốn nhãn của đặc tả: `SAME_CONDITIONAL` không được khẳng định khi có nhiều đích. Nhãn đánh giá là cùng/khác theo nguồn và cách dựng, tương ứng `latent_truth`, không phải `gold_decision` của đặc tả. Không suy luận chất lượng bốn nhãn từ phép đo này.

Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), trong đó mọi cặp dương không dự đoán KHỚP tính vào FN. Báo tỷ lệ KHÔNG XÁC ĐỊNH trên toàn bộ, theo nguồn và loại; báo khớp nhầm trên từng loại âm, tách nhầm trên cặp dương, cùng mẫu số. Không tinh chỉnh luật sau khi xem kết quả. Cặp và kết quả dòng chỉ ở `data/interim/sprint05/a5/`; đầu ra công khai chỉ chứa số đếm, tỷ lệ và mã băm.

## Sửa đổi (ghi trước khi chạy đo, 22/11/2026)

1. Danh sách dòng chính: TB729, A15, A19, A24, C1 lấy từ `scored_rows.json` của tập phát triển v7 (2476 dòng, trường `dataset`); S3 lấy từ `scored_rows_v1.json`, khóa `PRIMARY-v3` (468 dòng). Chuỗi cũ/mới lấy từ `candidates.csv` của từng bộ (TB729: `old_address_part`, `new_address_part`).
2. Siêu dữ liệu loại âm (phường mới, đường, số nhà, phường cũ) lấy từ các hàm phân tích nguồn của script 121 (`new_site`, `old_site`), phía mới cho cả hai chuỗi của cặp dương. Không dùng dự đoán T0.
3. Thêm một điều kiện loại: cặp âm có hai chuỗi mới (đã chuẩn hóa) trùng nhau cũng bị loại.
4. Worktree có JSON của gazetteer s3_v4 bị đổi CRLF nên `load_locked_heur` báo lệch SHA. HEUR-JW khóa nạp từ bản byte-chính-xác của repo chính (`--heur-repo`); bảng T2 nạp từ worktree (CSV khớp SHA). Luật và cấu hình không đổi.
5. Không áp dụng chuẩn hóa tên tỉnh trước khi tách span, đúng như khai báo.
