# A5c: khai báo trước khi chấm, sửa cách lấy số nhà từ PhoBERT-CRF

Ngày 27/11/2026. Cơ sở: [21](21_a5_results.md), [37](37_a5b_declaration.md), [38](38_a5b_results.md). Phép đo thăm dò trên tập đã dùng, chạy một lần.

## Kiểm không nhãn (đã chạy trước khi khai báo)

Nguồn: `data/interim/sprint05/a5b/pcrf_spans.jsonl`, lệnh `scripts/139_t3_pcrf_fix.py stats`. Không đọc nhãn cặp.

- Chuỗi duy nhất: 5.887. Có span SoNha: 2.168. Có span Ngo/Hem: 1.747. Có Ngo/Hem nhưng không SoNha: 1.673.
- Tổng span Ngo/Hem: 1.766 (cổng: tối thiểu 100, ĐẠT).
- Dạng số nhà thuần (HOUSE_ONLY): 1.442. Số nhà rồi mới tới ngõ (HOUSE_THEN_ALLEY): 16. Có từ ngõ đứng đầu (ALLEY_FIRST): 2. Dạng khác (OTHER, ví dụ "tổ N", "thửa đất số N", "tòa nhà số N"): 306.
- Vị trí HOUSE_ONLY: 1.294 ở đầu chuỗi (1.264 chuỗi không có SoNha), 178 sau span khác (148 không có SoNha).
- Mẫu số nhà được mở rộng một lần, trước khi chấm, vì 306 span "số N-N", "số nhà N" bị xếp OTHER ở bản mẫu đầu (OTHER 559, sau mở rộng 306).

## Luật ánh xạ cố định

Chỉ đổi cách lấy trường `house`; mọi thứ khác giữ như A5b.

1. Nếu chuỗi có span SoNha, dùng như A5b (span SoNha cuối). Luật mới không chạm.
2. Nếu không có SoNha: xét các span Ngo/Hem theo thứ tự từ trái, lấy span đầu tiên cho ra số nhà:
   - Văn bản khớp `^(số nhà|số)? N$` với N = `\d+[A-Za-z]?` nối bằng `/`, `-`, `–` (có thể có khoảng trắng), và không chứa từ ngõ, ngo, ngách, ngach, hẻm, hem, kiệt, kiet: dùng nguyên span làm SoNha.
   - Văn bản bắt đầu bằng số nhà dạng trên rồi đến từ ngõ (ví dụ "số 8 ngõ 6"): phần đứng trước từ ngõ là SoNha; phần ngõ bỏ.
   - Dạng khác (tổ, thửa, tòa nhà, ngõ đứng đầu): không dùng.
3. Không đổi tỉnh, quận/huyện, phường, đường.

## Giữ nguyên

- Bộ cặp: 2.944 cặp dương, 2.944 cặp âm (a, b, c, d) trong `data/interim/sprint05/a5/pair_results.csv`.
- Luật `decide`, thước đo A5 (precision, recall, F1 của KHỚP; FN gồm mọi cặp dương không dự đoán KHỚP), tỷ lệ KHÔNG XÁC ĐỊNH.
- Span PhoBERT đã lưu; không chạy lại mô hình.

## Hệ đo

- A5c: PhoBERT với luật ánh xạ mới.
- A5c-KH (kết hợp): A5c, trường nào còn trống lấy từ HEUR-JW (cùng cách A5b).
- Đối chiếu trên cùng cặp: A5 (HEUR), A5b PhoBERT, A5b kết hợp.

## Tiêu chí mô tả (không phải ngưỡng chấp nhận)

Recall, precision, F1, KHÔNG XÁC ĐỊNH, toàn bộ và theo nguồn; khớp nhầm theo loại âm a-d; CI 95% bootstrap cụm (nguồn + dòng cũ), B = 10.000, seed 20261014. Không chỉnh luật sau khi xem kết quả.
