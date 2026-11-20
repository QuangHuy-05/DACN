# 04. Khai báo lớp S1: đa giác phường cũ theo nghị quyết 2023–2025 của 10 tỉnh (trước khi dựng và chấm)

**Ngày:** 20/11/2026. **Căn cứ:** quyết định 27 của [24](../sprint_04/24_owner_decisions_20261015.md); trích xuất và cổng [03](03_s1_extract_gate.md) (187 điều khoản "nhập toàn bộ", kiểm tay 30/30, `GATE_PASS` 75 dòng riêng biệt); cách dựng lớp 2 của X6b [R4-64].

## 1. Cơ chế (cố định)

1. **Dựng `v7`:** lấy `v6` [R4-64], thêm lớp 2 từ `layer2_provinces_v1.csv` (187 điều khoản). Đa giác của đơn vị kết quả là hợp đa giác GADM của các đơn vị thành phần, chỉ khi **mọi** thành phần đều có đa giác (khớp tên theo luật lớp 1 của X6b). Thiếu một thành phần thì không dựng.
2. **Thay đa giác khớp tên rủi ro:** nếu một đơn vị mốc 2025 đã có đa giác `v6` khớp tên (lớp 1) nhưng lại là kết quả của một điều khoản "nhập toàn bộ" ở bước 1, thì đa giác lớp 2 (hợp thành phần) thay cho đa giác lớp 1.
3. **"Điều chỉnh một phần":** không ghép, không thay. Đơn vị có điều chỉnh một phần giữ nguyên trạng thái `v6` (như A23).
4. **Hệ:** PRIMARY+S1 với đa giác `v7` thay `v6`. Mọi tham số giữ nguyên bản đóng băng của A24 (`tau = 0,15`). **Không chọn tham số**, vì vậy chấm trên toàn bộ tập phát triển 5 bộ, không cần fold.

## 2. Tiêu chí (trên tập phát triển 5 bộ, 2.476 dòng)

Đối chứng: PRIMARY+S1 với `v6`.

| Mã | Tiêu chí |
|---|---|
| S1-C1 | Câu đơn mới (dòng trước đây không có câu đơn) có độ chính xác ≥ 0,90 |
| S1-C2 | Tập ≥ 2 phường mới chứa đáp án ≥ 0,95 |
| S1-C3 | Δ dòng có thông tin ≥ +15, trải ≥ 5 cụm |
| S1-C4 | Câu trả lời cũ bị đổi: số lỗi đơn không tăng (lỗi mới sinh ≤ lỗi được sửa) |

Đạt cả bốn thì `SUPPORTED_ON_DEV`, và lớp S1 vào PRIMARY-v3. Trượt bất kỳ tiêu chí nào thì `NEGATIVE`. CI cụm B = 10.000, seed `20261014`; báo theo bộ và gộp, kèm tách (a) thiếu đa giác / (b) thay khớp tên.

## 3. Thứ tự

Dựng `v7` kèm SHA-256 → chạy hệ chỉ trên địa chỉ mới, lưu câu trả lời kèm SHA-256 → chấm, kiểm SHA trước khi nối đáp án → báo cáo `05_s1_results.md`. Không đọc thư mục S3.

## 4. Giới hạn

- Hợp đa giác GADM giả định ranh giới thành phần không đổi khi nhập. GADM 4.1 có thể đã lệch mốc ở một số đơn vị.
- Chỉ 10 tỉnh ưu tiên và chỉ bản có lớp chữ; Cà Mau có 0 điều khoản hợp lệ [03].
- Tập phát triển đã được nhìn qua nhiều vòng; kết quả là bằng chứng phát triển. Chứng cứ cuối là S3.

## 5. Sửa đổi (20/11/2026, trước khi chạy câu trả lời v7)

1. **Đường dẫn `v7`:** mục 1 không ghi đường dẫn, nhưng lời nhắc thực thi ghi `data/interim/osm/geo_reverse_s5_v7/`. Thực tế `v7` nằm ở `data/interim/sprint05/s1/v7/` (gitignored). Chỉ khác vị trí, không khác cơ chế. Nguồn: `data/interim/sprint05/s1/v7/build_report.json`.
2. **Nghĩa của "thành phần đã được đơn vị giữ lại sử dụng" (`COMPONENT_CLAIMED`):** luật lớp 1 của X6b coi một hàng GADM đã gán cho một đơn vị mốc 2025 khác (đơn vị này không phải đích của điều khoản đang xét và vẫn giữ đa giác `v6`) là không còn khả dụng. Điều khoản có thành phần rơi vào trường hợp này thì không dựng, để không dùng một hàng GADM cho hai đơn vị. Có 2/187 điều khoản. Không nới luật này, vì nới là chọn tham số.
