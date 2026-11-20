# 06. Chép tập kiểm tra S3

## Chép S3 (20/11/2026)

Chép toàn bộ ba tài liệu theo [02](02_s3_declaration.md). Không rút trang. Không chạy hệ nào. Dữ liệu ở `data/interim/sprint05/s3/` (gitignored); mục này chỉ ghi số đếm.

**Nguồn:** SHA-256 của ba file gốc khớp `download_log.csv` trước khi đọc. `data/raw` không bị sửa.

| Nguồn | Trang | Dòng | Phương pháp | UNCLEAR | Dòng tách trang (đã ghép) |
|---|---:|---:|---|---:|---:|
| ACB | 32 (bảng từ trang 2) | 396 | MACHINE_TEXT_LAYER | 0 | 7 |
| Kienlongbank | 16 | 137 (3 hội sở/VPĐD + 134 chi nhánh/PGD) | MACHINE_TEXT_LAYER | 0 | 5 |
| Shinhan | HTML | 32 | HTML_PARSE | 0 | 0 |
| Tổng | | 565 | | 0 | 12 |

- Cả hai PDF có lớp chữ; không cần chép từ ảnh. Bảng dựng lại theo toạ độ cột và khung ô. Ô nhiều dòng được ghép lại; hàng bị cắt giữa hai trang được ghép về dòng bắt đầu (cột `note` ghi `row_split_pages`).
- Chữ giữ nguyên chính tả gốc (kể cả lỗi); chỉ gộp khoảng trắng thành một dấu cách. Không dòng nào có ô trống. 0 `row_id` trùng. UTF-8 có BOM.
- ACB: STT 1–396 liên tục. Kienlongbank: STT 1–3 và 1–134 (hai mục của tài liệu); `row_id` theo thứ tự xuất hiện. Dòng 565 so với ước tính 555 của khai báo: Kienlongbank có 137 dòng thay vì 127 (khai báo ghi 134 đơn vị cộng ba dòng hội sở/VPĐD).
- Cột Kienlongbank phụ (mã đăng ký, KV) không đưa vào `candidates.csv`.

**Đối chiếu ảnh** (seed 20261120): ACB các trang 11, 14, 16, 18, 20 (số dòng bảng nhìn thấy khớp số dòng CSV ở cả 5 trang); Kienlongbank các trang 3, 7, 12 (khớp 3/3). So văn bản các dòng đầu, giữa, cuối của từng trang mẫu: khớp. Lần chạy đầu bỏ sót phần chữ của dòng tách trang; phát hiện bằng quét ô kết thúc bằng dấu phẩy hoặc gạch nối, đã sửa trước khi xuất.

**SHA-256 `candidates.csv`:** `b9a8cb7fc2848f16d5aa93fd1b2932b216e6373a12eea629aafc5152d510ae7a`

Script: `data/interim/sprint05/s3/extract_acb_klb.py`. Chi tiết số đếm: `transcription_check.json`.
