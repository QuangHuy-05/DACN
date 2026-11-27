# 44. Hướng dẫn gán nhãn độc lập cho đo IAA hai người

**Ngày:** 27/11/2026. Dành cho người gán thứ hai. Gói gồm 49 địa chỉ. Gán xong, chủ dự án đo mức đồng thuận giữa hai người.

## Các file trong gói

Thư mục: `data/interim/annotation/sprint05/iaa_tung_package/`.

- `label_config_v3.xml`: cấu hình nhãn (11 nhãn span, hệ của span, `khac_type`, hệ cả địa chỉ, cờ, ghi chú).
- `iaa_import.json`: 49 mẫu để import. Mỗi mẫu chỉ có `item_id` và `text`.
- `export/`: nơi đặt file xuất sau khi gán.

Không mở `id_mapping.csv` và `manifest.json`. Hai file này chỉ dành cho chủ dự án.

## Chuẩn bị

1. Đọc guideline v3: `docs/sprints/sprint_04/30c_guideline_s4_v3.md`.
2. Đọc phụ lục: `docs/sprints/sprint_05/41_guideline_addendum.md`. Phụ lục có ba quy tắc bổ sung. Làm đúng theo đó.

## Import vào Label Studio

1. Tạo project mới, đặt tên tùy ý.
2. Vào Settings, Labeling Interface, chọn Code.
3. Dán toàn bộ nội dung `label_config_v3.xml`, bấm Save.
4. Vào Data Manager, bấm Import, chọn `iaa_import.json`. Phải thấy 49 task.

## Quy tắc gán độc lập

- Tự gán từng mẫu theo guideline. Không xem nhãn của người khác.
- Không dùng công cụ tự động hay mô hình để gợi ý nhãn.
- Không trao đổi với chủ dự án về từng mẫu. Có thắc mắc chung về công cụ thì được hỏi, nhưng không nêu mẫu cụ thể.
- Không sửa văn bản của mẫu. Chọn đúng ký tự, không dính khoảng trắng hay dấu chấm cuối.
- Mỗi span chọn hệ của span. Span `Khac` chọn thêm `khac_type`.
- Chọn `address_system` khi đủ căn cứ. Nếu quá mơ hồ thì để trống, tích `temporal_ambiguity` và ghi lý do một câu.
- Gán một lượt, không quay lại sửa theo trí nhớ của lượt trước.

## Thời gian

Khoảng 2 đến 3 giờ cho 49 mẫu. Có thể chia thành nhiều lần. Bấm Submit cho từng mẫu.

## Xuất kết quả

1. Khi cả 49 mẫu đã Submit, vào Data Manager, bấm Export.
2. Chọn định dạng JSON (không chọn JSON-MIN).
3. Đặt file vào `data/interim/annotation/sprint05/iaa_tung_package/export/`.
4. Báo cho chủ dự án. Chủ dự án chạy `python -m scripts.140_score_iaa`.
