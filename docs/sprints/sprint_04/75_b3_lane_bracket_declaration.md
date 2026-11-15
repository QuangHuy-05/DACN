# 75. Gói B3, khai báo trước: mốc ngõ/hẻm và luật kẹp giữa cho T2 mới → cũ

**Ngày:** 15/11/2026. **Căn cứ:** kế hoạch [69](69_t2_next_round_plan.md) mục 3–4 (B3); cổng B1 `GATE_PASS` ([71](71_b1_lane_anchor_gate.md)); review lần 4 của B0/B1 (phát hiện M1–M3); quyết định 22 của [24](24_owner_decisions_20261015.md) (B3 trước N1).

**Tính chất:** khai báo trước khi viết luật và trước khi đọc đáp án của bất kỳ dòng nào qua luật. Mọi tham số dưới đây cố định; không chọn lại sau khi thấy kết quả. Tập phát triển gộp (TB729 + A15 + A19 + A24, 1.930 dòng / 795 cụm [R-70]) đã bị xem nhiều lần, nên kết quả B3 trên tập này là **chẩn đoán**. Kết luận cuối chỉ trên C1 ([74](74_c1_rural_external_declaration.md)).

## 1. Ý tưởng và căn cứ

- Ngõ chưa có tên riêng được gọi theo số nhà mặt đường nằm kề ngay trước đầu ngõ (Điều 7 khoản 1 Thông tư 08/2024/TT-BXD; [R-71] mục 1). Vậy mỗi way OSM tên "Ngõ/Hẻm/Kiệt N <đường>" cho một **mốc**: số N nằm ở miệng ngõ trên đường chính.
- Nút thắt đã đo: đường qua nhiều phường cũ, thiếu điểm neo số nhà [R-60, R-67b mục 3.4].
- Luật **kẹp giữa**, không nội suy: nếu hai mốc gần nhất hai phía của số nhà truy vấn (cùng chẵn/lẻ) và đoạn đường giữa chúng cùng nằm trong một phường cũ, trả lời phường đó.

## 2. Mốc (cố định)

| Tham số | Giá trị | Lý do |
|---|---|---|
| Loại way | `highway=*`, tên bắt đầu bằng "Ngõ", "Hẻm", "Kiệt" + số + tên đường chính (khớp `street_key`) | B1 [R-71] |
| **Loại "Ngách"** | Bỏ mọi way tên "Ngách" | Số ngách đánh theo số nhà trong ngõ, không theo đường chính (Điều 7 khoản 2; review M3). Trên tập gộp chỉ 1/9.755 mốc là ngách [R-71], nên ảnh hưởng nhỏ. |
| Mốc thời gian | Phiên bản way còn hiệu lực tại 30/06/2025 | Như B1 |
| Vị trí mốc | Điểm trên way gần đường chính nhất, chiếu lên đường chính | Như B1 |
| **Khoảng cách miệng ngõ** | Điểm mốc cách đường chính ≤ 30 m | Review M2. Trên tập gộp, trong phường truy vấn có 2.571 + 83 = 2.654/3.452 mốc ≤ 30 m [R-71]. |
| Điểm `addr:housenumber` (mốc loại b) | Giữ như B1: điểm OSM ≤ 30/06/2025, cùng `street_key`, trong phường mới ± 50 m | B1 |
| Số nhà truy vấn | Số nguyên đầu của số nhà; với số dạng xuyệt "N/k", dùng N (vị trí trên đường chính) | 67b N2 |

## 3. Luật quyết định (cố định)

Chỉ áp cho dòng mà PRIMARY (tham số A24 đóng băng) **không** trả câu đơn, có tên đường và số nhà.

1. Lấy mốc cùng chẵn/lẻ với số nhà truy vấn h. Chọn mốc gần nhất phía dưới (số < h) và phía trên (số > h), số mốc khác h.
2. **Khoảng số:** (số trên − số dưới) ≤ 100. Ngưỡng này chọn trước, dựa trên phân bố khoảng cách số không nhãn của B1 [R-71]; không đổi sau khi chấm.
3. **Cùng phường cũ:** cả hai điểm mốc nằm trong cùng một đa giác phường cũ v6, **và** đoạn đường chính giữa hai điểm chiếu có ≥ 90% chiều dài nằm trong đa giác đó (review M1: không chỉ xét hai đầu mút).
4. Phường đó phải thuộc tập ứng viên của phường mới. Nếu PRIMARY đang trả tập, phường đó phải thuộc tập; nếu không thuộc, giữ tập và đếm là `CONFLICT`.
5. Đạt 1–4 thì trả câu đơn (lớp `LANE`). Không đạt thì giữ câu trả lời của PRIMARY.
6. Không thay bất kỳ câu đơn nào PRIMARY đã có.

## 4. Thước đo và tiêu chí

Hệ chính: **PRIMARY+B3** (PRIMARY cộng lớp LANE). Đối chiếu: PRIMARY. Bộ: tập phát triển gộp, báo theo bốn bộ và gộp.

| Mã | Tiêu chí | Ghi chú |
|---|---|---|
| D1 | Câu đơn mới của lớp LANE đúng ≥ 20 | Kế hoạch 69 |
| D2 | Độ chính xác câu đơn mới ≥ 0,90; báo CI cụm (mã phường mới, B = 10.000, seed 20261014) | Kế hoạch 69 |
| D3 | 0 câu đơn cũ bị đổi | Theo luật 3.6, kiểm bằng mã |
| D4 | Câu đúng mới trải trên ≥ 5 cụm | Kế hoạch 69 mục 4 (không dùng p đổi dấu cho số nhỏ) |
| D5 (mô tả) | Số `CONFLICT`; số dòng bị loại ở từng bước 1–4; câu đơn mới đến từ tập (tập → đơn) hay từ từ chối | Chỉ mô tả |
| D6 (mô tả) | So với **PRIMARY+S1** (tập 1 phường tính là câu đơn, theo [73a](73a_n1_design_opus.md)): Δ câu đơn đúng, Δ lỗi | Chỉ mô tả; tránh cộng không công |

**Kết luận trên tập phát triển:** `SUPPORTED_ON_DEV` nếu đạt D1–D4; `NEGATIVE` nếu D1 hoặc D2 trượt. Đạt hay không, B3 chỉ được đưa vào hệ PRIMARY-v2 cho C1 nếu đạt D1–D4.

## 5. Thứ tự bắt buộc

1. Implementer viết hàm thuần (tách số, lọc mốc, kẹp giữa, kiểm đoạn) và test tổng hợp **trước**.
2. Chạy luật không nhãn trên tập gộp; lưu câu trả lời LANE từng dòng kèm SHA-256 **trước khi** nối đáp án.
3. Nối đáp án, chấm D1–D6.
4. Mọi lệch đặc tả ghi thành sửa đổi ở cuối file này, trước bước 3.

## 6. Vai

- Codex `gpt-6.1-sol` (quyết định 20): hàm thuần, test, chạy trên dump (`data/interim/evaluation/b0_dev_pooled_v2_20261112/` và các dump A21/A23), đầu ra chỉ ở `data/interim/evaluation/b3_lane_bracket_20261115/` và báo cáo `76_b3_lane_bracket_results.md`.
- Opus 5.5 medium: review.

## 7. Giới hạn đã biết

- Mốc dựa vào tên way OSM; ngõ có tên riêng, ngõ đã đổi tên, số nhà đã cấp lại theo TT 08/2024 sẽ làm mốc sai [R-67b G8].
- Quy ước gọi ngõ theo số nhà mạnh ở Hà Nội, yếu hơn nơi khác; tập phát triển lệch đô thị [R-66].
- Đa giác cũ v6 lệch biên với OSM (> 20 m ở nơi đã đo [R-52]); điều kiện 90% chiều dài có thể chặn dòng sát biên.
- Trần không nhãn: 75 dòng có kẹp cùng đa giác cũ với khoảng số ≤ 100 trước khi áp ngưỡng 30 m và điều kiện đoạn [R-71]; số dòng thực có thể thấp hơn nhiều.

## 8. Sửa đổi 1 — ghi lệch đặc tả (15/11/2026, điều phối ghi theo review)

Các lệch dưới đây đã được implementer ghi **trước khi chấm** trong `data/interim/evaluation/b3_lane_bracket_20261115/pre_score_report.md` (SHA-256 `8ab731…`, ghi lúc 05:32:45 UTC, trước bước chấm 05:32:54 UTC) và trường `geometry_policy` của manifest. Implementer không được ghi file này (prompt 75p), nên điều phối ghi lại ở đây. Không lệch nào đổi tham số mục 2–3.

1. **Đường chính nhiều nhánh hoặc đứt đoạn:** mục 3 chưa có luật chọn đoạn khi đoạn giữa hai điểm chiếu không xác định duy nhất. 7 dòng (5 nhiều đường nối, 2 đường đứt) bị dừng và giữ câu trả lời PRIMARY.
2. **Vị trí mốc loại a:** lưu là điểm trên way ngõ gần đường chính nhất, chưa chiếu lên đường chính như mục 2 ghi. Lệch tối đa 30 m (ngưỡng miệng ngõ). Chỉ ảnh hưởng phép kiểm hai điểm thuộc đa giác; phép kiểm đoạn dùng điểm chiếu. (Review phát hiện; chưa có trong `pre_score_report.md`.)
3. **Số truy vấn khi số nhà trống:** với dòng loại `STREET_LANE`, dùng số ngõ trong chuỗi làm số truy vấn (theo Điều 7 TT 08/2024/TT-BXD). 1 câu LANE dùng cách này. (Review phát hiện.)
4. **Nhãn bước loại:** bước 3 chỉ xét đa giác của phường ứng viên, nên trường hợp "ngoài ứng viên" được đếm ở bước 3; bước 4 luôn bằng 0. Câu trả lời không đổi.
