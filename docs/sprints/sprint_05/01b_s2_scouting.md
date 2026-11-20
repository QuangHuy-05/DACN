# 01b. S2 giai đoạn 0: dò nguồn danh mục thôn → xã cũ

**Ngày:** 18/11/2026. **Căn cứ:** [00](00_sprint5_plan.md) mục 2–3; quyết định 21, 27 của [24](../sprint_04/24_owner_decisions_20261015.md); hướng B2 của [R4-80](../sprint_04/80_primary_review_gemini.md); [R4-74a](../sprint_04/74a_c1_source_scouting.md). Chỉ dò và tải nguyên file, chưa chép nội dung.

Nguồn số: [hamlet_source_catalog.csv](../../data/interim/sprint05/s2/hamlet_source_catalog.csv) (14 dòng); [download_log.csv](../../data/raw/sprint05_s2_hamlets/download_log.csv) (3 file, SHA-256).

## 1. Kết quả

- **Văn bản đạt yêu cầu: 2 trên 14 (đạt một phần).** Cả hai là danh sách thôn đặc biệt khó khăn (ĐBKK) vùng dân tộc thiểu số và miền núi của Ủy ban Dân tộc, có đủ cột huyện, xã, thôn.
  - `UBDT-497`: QĐ 497/QĐ-UBDT ngày 30/07/2024, 86 trang, toàn quốc. Phụ lục II thêm 141 thôn (98 xã), Phụ lục IV có 755 thôn (460 xã), Phụ lục I bỏ 440 thôn (163 xã), Phụ lục III đính chính tên.
  - `UBDT-612-NA`: phụ lục tỉnh Nghệ An của QĐ 612/QĐ-UBDT ngày 16/09/2021, 22 trang, 588 thôn.
- **Số tỉnh phủ chắc chắn: 1 (Nghệ An) cho bản 612; tên tỉnh trong 497 chưa đếm** (tệp chữ nhưng mã font lỗi dấu khi trích bằng `pdftotext`).
- **Bản 612 toàn quốc** (13.222 thôn, 41 tỉnh) có thật nhưng **chưa tải được**: tệp tải về chỉ là quyết định 2 trang. Các bản có phụ lục bị chặn (thuvienphapluat 403, hoatieu cần đăng nhập, cổng Huế và Bình Phước không kết nối). Nguồn: catalog dòng `UBDT-612-QUOCGIA`.
- **Ước số thôn:** 588 (Nghệ An) + 896 còn hiệu lực theo 497 (141 + 755), nếu bản 612 toàn quốc tải được thì 13.222 trước điều chỉnh. Mọi số lấy từ Điều 1, 3 của QĐ 497 và Điều 1 của QĐ 612.
- **Nghị quyết HĐND tỉnh về thôn/tổ dân phố:** chỉ xác nhận có Nam Định 63/2021/NQ-HĐND (2.485 thôn/TDP cũ thành 972, phụ lục theo huyện–xã). Chưa tải được: trang luatvietnam trả 403 và bản Word cần đăng nhập. Các tỉnh khác (Thái Bình, Hải Dương, Quảng Ninh, Tuyên Quang, Hà Nội, Bình Phước, Hậu Giang) hoặc quá nhỏ (Hà Nội 38/2023: 26 đơn vị), hoặc cũ, hoặc không truy cập được (catalog).
- **Phụ lục đề án sắp xếp cấp xã 2025:** không tìm thấy bản liệt kê thôn của từng xã cũ; đề án thường chỉ liệt kê xã.
- **Mục tiêu khoảng 10 tỉnh: không đạt.** Công cụ tìm kiếm trả về chủ yếu tin tức và trang tóm tắt; nhiều cổng tỉnh chặn hoặc hết hạn chứng chỉ. Không vượt chặn, không bỏ kiểm TLS.

## 2. Số đếm theo tỉnh trong tập phát triển

Chưa có file đếm dòng không tên đường theo tỉnh. [province_dev_counts.csv](../../data/interim/annotation/sprint04/c1_rural_s4_v1/province_dev_counts.csv) chỉ có 9 tỉnh của C1 và đếm mọi dòng, không riêng dòng không đường, nên không dùng để xếp ưu tiên. Cần chạy lại phép đếm không nhãn (theo `settlement_keys` trong [script 113](../../scripts/113_diagnose_t2_a24.py)) với cột tỉnh trước khi chọn tỉnh.

## 3. Rủi ro

1. **Phạm vi lệch về miền núi.** Danh sách ĐBKK chỉ gồm thôn vùng dân tộc thiểu số và miền núi. Không phủ ấp Nam Bộ, xóm đồng bằng, khu phố, tổ dân phố; các nhóm này có trong dòng không đường của A24 (phụ thuộc phép đếm mục 2).
2. **Thiếu tầng cũ.** Nguồn chỉ nêu xã, không nêu huyện cũ khác hệ mới; dựng khóa (tỉnh, huyện cũ, xã cũ) cần đối chiếu cạnh với `edges.csv`. Hai tỉnh hợp nhất nên tên tỉnh trong văn bản 2021 khác tên tỉnh mới.
3. **Mốc thời gian.** 612 (09/2021) và 497 (07/2024) đều trước 01/07/2025 nhưng sau đợt sắp xếp 2023–2025 có thể đã đổi; 497 chỉ chỉnh được tới 07/2024. Thôn bị sáp nhập thành thôn khác sau 07/2024 không phản ánh.
4. **Trùng tên.** Thôn ghi số (Thôn 1, Bản 3) trùng trong một xã mới; theo luật B2 phải trả tập, không trả đơn.
5. **Đổi tên sau sáp nhập.** Hướng dẫn 4168/BNV-CQĐP ngày 23/6/2025 yêu cầu chuyển đổi, đổi tên thôn trùng tên; HĐND xã quyết định từ 2026, nên danh mục sau 01/07/2025 không dùng.
6. **Chất lượng trích.** PDF chữ nhưng mã font lỗi dấu khi dùng `pdftotext`; cần công cụ khác hoặc đọc ảnh. Bảng 497 có ô gộp theo STT, dòng tiếp nối không có tên xã.
7. **Tệp 497 từ bản xuất Google Docs, chưa đối chiếu với cổng Ủy ban Dân tộc.** Phải kiểm số trang và số thôn với Điều 1–3 trước khi dùng.

## 4. Đề xuất dựng bảng và cổng

1. Xin chủ dự án phép bổ sung (không crawl): thử cổng Ủy ban Dân tộc / Bộ Dân tộc và Tôn giáo cho QĐ 612 toàn quốc, tải thủ công Nam Định 63/2021 qua Công báo, và phép mở trình duyệt cho các cổng chặn.
2. Dựng bảng `(tỉnh, huyện cũ, xã cũ, loại thôn, tên thôn chuẩn hóa)` bằng bản chép đọc ảnh (nhiều dòng) hoặc trích chữ, kiểm mẫu hai nguồn 612 và 497 theo [R4-64].
3. Chuẩn hóa tên bằng `settlement_keys`; thôn thuần số hoặc khớp 2 đến 3 xã thì trả tập.
4. **Cổng đếm không nhãn (chạy trước khi chép):** trên tập phát triển gộp, đếm dòng `NO_STREET` có khóa (loại, tên thôn) khớp danh mục tỉnh đó. **Dừng nếu dưới 30 dòng khớp** (quy định của [74](../sprint_04/74_c1_rural_external_declaration.md) mục 5; ngưỡng 40 ở [R4-80] mạnh hơn). Với hai nguồn hiện có (chỉ miền núi), dự báo khả năng đạt ngưỡng thấp; chưa có số đếm để kết luận.

## 5. Luật tách nguồn

Mọi văn bản trong catalog dùng để dựng danh mục thôn, cột `use_for_s3_test` đều là `NO`. Không dùng làm tập kiểm tra S3 ([00](00_sprint5_plan.md) mục 3.4). Tệp gốc nằm ở `data/raw/sprint05_s2_hamlets/`, gitignored.

## 6. Giới hạn của lần dò

- Số lượt tìm kiếm khoảng 20; kết quả là trang tóm tắt, ít tệp phụ lục.
- Nhiều kết luận về số trang, phạm vi dựa trên tóm tắt công cụ tìm kiếm hoặc đọc đầu tệp; chỉ hai tệp được kiểm số trang bằng `pdfinfo`.
- Chưa mở nội dung từng dòng thôn; không kiểm tỉ lệ thôn ấp khớp với dòng tập phát triển.
