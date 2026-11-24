# 33. Khai báo gói CV1: bộ tách PhoBERT-CRF trong T2 và tập 4–5 phường (trước khi chấm)

**Ngày:** 24/11/2026. **Căn cứ:** quyết định 34 của [24](../sprint_04/24_owner_decisions_20261015.md); cổng [29](29_cv0_gates.md) (hướng 1: 91 dòng; hướng 2: 69 dòng; cận trên độ phủ 0,574 → 0,636 trên năm nguồn có dump).

**Phạm vi:** năm nguồn có dump (TB729, A15, A19, A24, C1). S3 không có dump hình học nên không đưa vào; ghi giới hạn. Chỉ xử lý dòng PRIMARY+S1 `v6` **không có thông tin**; không đổi câu trả lời đã có. Không chọn tham số: mọi ngưỡng giữ nguyên A24 (`tau = 0,15`) và cổng 29.

## 1. Cơ chế (cố định)

**H1 – bộ tách PhoBERT-CRF:** với dòng pipeline hiện tại không có trường đường mà PhoBERT-CRF (checkpoint `pcrf_seed42`, span đã lưu ở `data/interim/sprint05/cv0/`) tách được span `TenDuong`, đưa tên đường đó vào đúng luồng STREET của hệ chính (hình học đường giao đa giác phường cũ, bỏ phiếu, thu nhỏ tập theo `tau`), với hình học đường OSM mốc ≤ 30/06/2025 (kể cả 1.435 way đọc bổ sung ở CV0). Đầu ra theo luật hệ chính: câu đơn, tập 2–3, hoặc từ chối.

**H2 – tập 4–5 phường:** với dòng vẫn chưa có thông tin sau H1, nếu tập bằng chứng (ứng viên đường chạm ≥ 30 m, cộng ứng viên có điểm chỉ mục, cộng ứng viên thiếu đa giác) có cỡ 4 hoặc 5 và nhỏ hơn toàn bộ tập ứng viên, thì trả tập đó. Không trả tập bằng toàn bộ ứng viên.

## 2. Tiêu chí (gộp năm nguồn, so hệ nền trên cùng dòng)

| Mã | Tiêu chí |
|---|---|
| CV-C1 | Câu đơn mới (H1) đúng ≥ 0,90 |
| CV-C2 | Tập mới cỡ 2–3 (H1) chứa đáp án ≥ 0,95 |
| CV-C3 | Tập mới cỡ 4–5 (H2) chứa đáp án ≥ 0,95; báo kèm mức thu hẹp trung bình g = log2(số ứng viên / cỡ tập) |
| CV-C4 | Δ dòng có thông tin ≥ +30, trải ≥ 10 cụm |
| CV-C5 | Độ chính xác câu đơn toàn hệ của mỗi nguồn giảm không quá 0,01 |

H1 và H2 kết luận riêng (`SUPPORTED_ON_DEV` / `NEGATIVE`); H1 dùng C1, C2, C4, C5; H2 dùng C3, C4. Báo thêm độ phủ thông tin trước/sau theo nguồn và độ phủ khi không tính tập 4–5. CI bootstrap cụm B = 10.000, seed `20261014`. Theo dõi riêng lỗi theo nguồn để kiểm chuyển giao (bảng theo nguồn thay cho LOSO, vì không có tham số chọn).

## 3. Thứ tự

Dựng câu trả lời H1, H2 (không nhãn) kèm SHA → nối nhãn → chấm → báo cáo `34_cv1_results.md`.

## 4. Giới hạn

- Năm nguồn đã dùng phát triển hệ nền; kết quả là bằng chứng phát triển.
- Tập 4–5 phường mang ít thông tin hơn tập 2–3; báo g để người đọc tự đánh giá.

## 5. Sửa đổi (diễn giải vận hành; ghi TRƯỚC khi nối nhãn, 24/11/2026)

Các điểm dưới đây khai báo chưa có luật rõ; chọn theo mã hệ chính hiện có, không chọn theo kết quả. Chưa đọc nhãn.

1. **Hệ nền** là PRIMARY+S1 `v6` đã đóng băng (cột `v6` trong `answers_without_gold.json`). Hình học dùng chính dump v6 của từng nguồn (`geo`), không dùng v7. Dòng không đổi giữ nguyên bằng cách giữ lớp `L` cũ; kiểm tái lập: kết quả dựng lại của mọi dòng chấm phải trùng `v6` đóng băng.
2. **H1 – dòng đủ điều kiện:** dòng chấm, nền không có thông tin, pipeline không có trường đường, PhoBERT-CRF có span `TenDuong` (span đầu theo vị trí), và danh mục đường (catalog 5 dump + 1.435 way CV0) có hình học cho `street_key` đó. Các dòng khác giữ nguyên.
3. **H1 – lớp bằng chứng:** bằng chứng tra bảng/chỉ mục (`ev`) giữ nguyên bản đóng băng (không tra lại chỉ mục theo tên đường mới). Lớp hình học `ge`, điểm `pe` và vị trí số nhà `he` dựng lại bằng đúng `rebuild_row_layers` (script 120) với `street` = span PhoBERT; điểm OSM lấy bằng `inference_context` cho tên PhoBERT. Dùng bộ nhớ đệm `GeometryCache` (đã chứng minh tương đương ở script 122).
4. **H1 – đầu ra:** hàm `resolve_dump_without_gold` với tham số PRIMARY (`tau = 0,15`). Tập tối đa 3 (k_max của hệ). Tập cỡ 1 tính là câu đơn, như `single_key` của S1.
5. **H2 – phạm vi:** dòng chấm còn không có thông tin sau H1 và có tên đường (của pipeline, hoặc của PhoBERT nếu H1 đã thử và có hình học). Tập bằng chứng đúng định nghĩa CV0 (`evidence_set`: chạm >= 30 m, chỉ mục, thiếu đa giác); trả khi cỡ 4–5 và nhỏ hơn toàn bộ ứng viên. Nguồn dòng H2 gồm dòng H1 đã thử mà vẫn rỗng (CV0 không đếm nhóm này).
6. **Độ chính xác câu đơn (C5, C1):** đúng / số dòng có `single_key`, so với nhãn năm nguồn; chỉ H1 sinh câu đơn mới.
7. **C4:** Δ = số dòng có thông tin sau − trước (không có dòng mất thông tin nào do thiết kế; vẫn đo); cụm = mã phường mới (`cluster`), đếm cụm của dòng thêm. H1 và H2 mỗi cái một Δ.
8. **Độ phủ** = dòng có thông tin / dòng chấm; "không tính 4–5" = sau H1 chỉ có.
9. **g** = trung bình log2(K / cỡ tập) trên dòng H2, K = số ứng viên của dòng.
10. **CI:** bootstrap cụm B = 10.000, seed 20261014 cho C1, C2, C3 (tỉ lệ trên dòng thêm).
11. **C5 theo nguồn:** độ chính xác = đúng / câu đơn toàn hệ (nền: `v6`; sau: sau H1+H2). Đạt khi cả năm nguồn giảm <= 0,01.
