# A5b — khai báo trước khi đo T3 bản luật với bộ tách PhoBERT-CRF

Ngày 24/11/2026. Cơ sở: [20](20_a5_declaration.md), [21](21_a5_results.md). Đây là phép đo thăm dò trên các tập đã dùng, chạy một lần.

## Giữ nguyên so với A5

- Bộ cặp: đúng 2.944 cặp dương và 2.944 cặp âm (loại a, b, c, d) trong `data/interim/sprint05/a5/pair_results.csv`. Không dựng lại, không đổi seed.
- Luật `decide` trong `src/evaluation/s5_t3_rules.py`: cùng điều kiện đủ trường, tra N2 STRICT, so tỉnh, phường mới, `street_key`, số nhà. Không chỉnh luật, không chỉnh ngưỡng.
- Thước đo: precision, recall, F1 của KHỚP (FN gồm mọi cặp dương không dự đoán KHỚP), tỷ lệ KHÔNG XÁC ĐỊNH, khớp nhầm theo loại âm.

## Điều duy nhất thay đổi

Nguồn thành phần. Cả chuỗi cũ và chuỗi mới của mọi cặp được tách bằng PhoBERT-CRF (checkpoint `pcrf_seed42`, cùng đường nạp với script 132a), thay cho HEUR-JW.

Ánh xạ span → trường giữ đúng quy tắc A5: tỉnh, quận/huyện, phường là span `TinhThanh`, `QuanHuyen`, `PhuongXa` ngoài cùng bên phải (`fields_from_spans`); đường là `TenDuong`, số nhà là `SoNha` (span cuối nếu nhiều span). Nhãn `Ngo/Hem` và `ToaNha/CanHo` không vào số nhà. Văn bản span cắt theo offset từ chuỗi gốc.

## Tiêu chí mô tả (không phải ngưỡng chấp nhận)

1. So A5 trên cùng cặp: precision, recall, F1, tỷ lệ KHÔNG XÁC ĐỊNH, toàn bộ và theo nguồn.
2. Khớp nhầm, tách đúng, không xác định theo loại âm a, b, c, d.
3. Nguyên nhân KHÔNG XÁC ĐỊNH còn lại theo mã lý do.
4. Khoảng tin cậy 95% bootstrap cụm, B = 10.000, seed 20261014. Cụm là nguồn + dòng cũ của cặp (cặp âm cùng neo cũ với cặp dương cùng dòng chung cụm).

## Biến thể kết hợp (chỉ mô tả)

PhoBERT trước; từng trường mà PhoBERT bỏ trống thì lấy từ HEUR-JW (trường đã lưu trong kết quả A5). Cùng luật, cùng thước đo. Báo cạnh biến thể PhoBERT thuần. Không chọn biến thể tốt nhất để thay A5.

## Dữ liệu

Chuỗi và span chỉ ở `data/interim/sprint05/a5b/`. Đầu ra công khai chỉ chứa số đếm, tỷ lệ và mã băm. Chạy một lần; không tinh chỉnh sau khi xem kết quả.
