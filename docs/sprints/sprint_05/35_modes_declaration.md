# 35. Khai báo so sánh ba chế độ vận hành T2 mới → cũ (trước khi tính)

**Ngày:** 24/11/2026. **Căn cứ:** kết quả CV1 [34](34_cv1_results.md) và LLM1 [32](32_llm1_results.md); yêu cầu của chủ dự án ngày 24/11/2026: thử cả ba chế độ để chọn chế độ ổn định hơn.

**Tính chất:** chỉ ghép các câu trả lời **đã đóng băng** (không chạy lại hệ, không chọn tham số mới). Năm nguồn có đủ cả ba thành phần: TB729, A15, A19, A24, C1. S3 không có H1/H2 nên không đưa vào so sánh chính. Bằng chứng phát triển.

## 1. Ba chế độ (ghép theo thứ tự, mỗi bước chỉ điền dòng còn chưa có thông tin)

| Chế độ | Thành phần |
|---|---|
| **M1 – An toàn** | PRIMARY+S1 `v6` → H2 (tập 4–5 phường) |
| **M2 – Cân bằng** | PRIMARY+S1 `v6` → H1 (PhoBERT-CRF) → H2 |
| **M3 – Độ phủ cao** | M2 → V-RAG (LLM, RAG đóng) |

Không đổi câu trả lời đã có của bước trước.

## 2. Thước đo cho mỗi chế độ (theo nguồn và gộp)

Độ phủ thông tin; độ chính xác câu đơn toàn hệ; tỷ lệ tập ≥ 2 chứa đáp án; lỗi đơn; tiện ích ròng U = đúng đơn − 9 × sai đơn (ngưỡng hoà vốn 0,90); mức thu hẹp g trung bình của tập. CI bootstrap cụm B = 10.000, seed `20261014`. Meta-analysis hiệu ứng ngẫu nhiên (DerSimonian–Laird + Hartung–Knapp, mã của A1) cho độ chính xác câu đơn qua năm nguồn: ước lượng gộp, I², khoảng dự báo.

## 3. Luật chọn "chế độ ổn định hơn" (cố định trước)

Một chế độ **đủ điều kiện** nếu:
1. Độ chính xác câu đơn của **mọi** nguồn ≥ 0,88;
2. Tỷ lệ tập ≥ 2 chứa đáp án gộp ≥ 0,95;
3. Cận dưới khoảng dự báo meta của độ chính xác câu đơn ≥ 0,85.

Trong các chế độ đủ điều kiện, chọn chế độ có **độ phủ gộp cao nhất**; nếu hai chế độ chênh độ phủ dưới 0,01 thì chọn chế độ có biên độ độ chính xác giữa các nguồn (max − min) nhỏ hơn. Nếu không chế độ nào đủ điều kiện, báo M1 kèm lý do.

## 4. Giới hạn

- Năm nguồn đều đã dùng phát triển hệ; các số là bằng chứng phát triển.
- Nhãn đúng/sai lấy từ các bản chấm đã có của từng gói; S3 không vào so sánh chính.
