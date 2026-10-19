# 28. Gói pilot Sprint 4 và hướng dẫn gán từng bước (G2-3a)

**Ngày soạn:** 19/10/2026. **Gói:** `s4-pilot-package-20261020-v1`. **Người gán:** chủ dự án (một người). **Lịch:** tuần 10, 27/10–2/11/2026 ([18](18_amendment_a3_schedule_shift.md) mục 2).
**Trạng thái:** `PILOT_PACKAGE_READY_NOT_ANNOTATED` — gói đã dựng, chưa gán mẫu nào. Agent không gán nhãn, không tạo gold, không thêm prediction, không chạy mô hình trên 19 mẫu.

Tài liệu này chỉ nêu ID mẫu; văn bản địa chỉ nằm trong thư mục dữ liệu cục bộ (gitignored), không đưa lên repo công khai.

## 1. Gói gồm gì

Thư mục `data/interim/annotation/sprint04/pilot_package_20261020_v1/` (dựng bằng `scripts/83_build_pilot_package.py`):

| File | Nội dung |
|---|---|
| `pilot_import.json` | 19 task Label Studio; mỗi task chỉ có `data = {sample_id, text}`, text nguyên văn từ `source_review_queue.json`. Không có `predictions`, `annotations`, `meta`, locator hay nhãn gợi ý. Thứ tự: `sorted(sample_id)` rồi xáo bằng `random.Random(42)`. |
| `label_config.xml` | Bản sao nguyên văn từ gói pilot v2 (SHA-256 `21434a9b…3f63`, giống nguồn). Control: `span_label` (11 nhãn), `span_system`, `address_system`, `review_flag`, `review_note`. |
| `timing_log.csv` | 19 dòng trống theo thứ tự import; cột như mẫu cũ: `sample_id, source_review_seconds, annotation_started_at, annotation_finished_at, annotation_seconds, review_seconds, valid_sample, difficulty_note`. |
| `tb729_image_check.csv` | 14 dòng TB729: vị trí trong thứ tự import, trang, dòng bảng (`row_position`), `bbox_normalized`, đường dẫn ảnh, SHA-256 ảnh, `start/end` trong khối nguồn. |
| `pilot_manifest.json` | Hash đầu vào/đầu ra, SHA-256 của script, seed 42, số task, mẫu bị loại, thứ tự task. Không có dấu thời gian nên gói tạo lại giống từng byte. |

**Thành phần:** 19 mẫu hiệu lực = 14 `hanoi_tb729` (`AI_VISUAL_TRANSCRIPTION`, `HUMAN_REVIEW_REQUIRED`) + 5 `qhkt_current` (`HTML_LITERAL_SUBSTRING`). Loại `s4_pilot_qh06` (`qhkt_notice_2024`, annotation `BLOCKED` theo decision log v2, [04](04_step1_decision_and_protocol_amendment.md) §3).

**Thứ tự import (cũng là thứ tự dòng trong `timing_log.csv`):**

| # | sample_id | # | sample_id | # | sample_id | # | sample_id |
|---|---|---|---|---|---|---|---|
| 1 | qh01 | 6 | qh02 | 11 | hn06a | 16 | hn04b |
| 2 | hn07b | 7 | qh04 | 12 | hn01b | 17 | hn05a |
| 3 | hn03a | 8 | hn04a | 13 | hn06b | 18 | hn01a |
| 4 | hn05b | 9 | hn07a | 14 | hn02a | 19 | hn02b |
| 5 | hn03b | 10 | qh03 | 15 | qh05 | | |

(Tiền tố `s4_pilot_` được lược trong bảng.)

## 2. Trước khi bắt đầu

1. Đọc lại guideline `s3-span-v1.1`: [span_11_annotation_guideline.md](../sprint_03/span_11_annotation_guideline.md), nhất là mục 1 (hợp đồng) và mục 3 (ca khó). Pilot dùng guideline này; ca khó gặp trong pilot sẽ được chốt thành guideline S4 sau pilot ([18](18_amendment_a3_schedule_shift.md) mục 3 điểm 3).
2. Tạo thư mục làm việc `data/interim/annotation/sprint04/pilot_export_<ngày>/` (ví dụ `pilot_export_20261102/`; đã có thì thêm `_v2`), **chép** `timing_log.csv` từ gói sang thư mục đó và chỉ điền trên bản chép, bằng trình soạn thảo văn bản hoặc bảng tính (lưu lại dạng CSV UTF-8). **Không điền vào file trong gói**, để `pilot_manifest.json` vẫn khớp hash.
3. Không mở `source_review_queue.json`, gói candidate, kết quả mô hình hay bất kỳ bảng nào có cột gợi ý nhãn trong lúc gán.

## 3. Khởi động Label Studio và tạo project

1. Mở terminal WSL và chạy:

   ```bash
   cd /mnt/d/DACN && source ~/.venv_labelstudio311/bin/activate && label-studio start --host http://localhost:8080 --port 8080 --no-browser
   ```

   Rồi mở `http://localhost:8080` trên trình duyệt Windows, đăng nhập bằng tài khoản cục bộ của bạn.
2. **Create Project**, tên: `S4 pilot 20261020`.
3. Tab **Labeling Setup** → **Code**: xóa nội dung mặc định, dán toàn bộ nội dung `label_config.xml` của gói → **Save**. Kiểm phần xem trước có 11 nhãn, ô Sample ID, phần hệ của span, `address_system`, `review_flag`, `review_note`.
4. Tab **Data Import**: chọn `data/interim/annotation/sprint04/pilot_package_20261020_v1/pilot_import.json` (trên Windows: `D:\DACN\data\interim\annotation\sprint04\pilot_package_20261020_v1\pilot_import.json`). Kiểm project có **19 task**, không task nào có prediction (cột *Predictions* = 0).
5. **Tắt mọi gợi ý mô hình:** trong **Settings → Model** không kết nối ML backend nào (nếu có thì xóa/ngắt); trong **Settings → Annotation** tắt *Use predictions to prelabel tasks* và mọi tùy chọn *Live predictions* / tự huấn luyện nếu có. Không bật *Auto-annotation*.
6. Sắp xếp danh sách task theo **ID tăng dần** để làm theo đúng thứ tự import (bảng mục 1). Đóng bảng thống kê/agreement nếu có.

## 4. Với 14 mẫu TB729: đối chiếu text với ảnh TRƯỚC khi gán

Text TB729 do AI chép từ ảnh (`AI_VISUAL_TRANSCRIPTION`), chưa được người kiểm. Mỗi mẫu `hn…` làm bước này trước khi chọn span:

1. Mở ảnh `data/interim/annotation/sprint04/readiness_20261007_v1/extracted/hanoi_tb729_page002.png` (trang 2 của TB729; cả 14 mẫu cùng ảnh này, SHA-256 `0e1bde8c…c69c8a7`).
2. Tra dòng của mẫu trong `tb729_image_check.csv`: `row_position` là dòng thứ mấy của bảng trên trang 2 (1–7); `bbox_normalized = [x0, y0, x1, y1]` là khung theo tỉ lệ chiều rộng/cao ảnh (cột địa chỉ ở khoảng 47–96% chiều ngang). Mỗi dòng bảng có hai mẫu: `…a` là phần đầu khối địa chỉ (`start = 0`), `…b` là phần sau (`start > 0`).
3. So từng ký tự text trong Label Studio với ảnh, nhất là dấu thanh (`oà/òa`, `uỵ/ụy` là chỗ dễ chép sai nhất), số nhà, dấu phẩy, ngoặc.
4. **Nếu text đúng:** ghi số giây đối chiếu vào `source_review_seconds` rồi gán như mục 5.
5. **Nếu text sai:** **không sửa text trong Label Studio** (sửa text làm lệch offset của mọi span). Vẫn gán span trên text như đang có theo guideline, rồi:
   - tích `review_flag` = `unreadable_ocr` (label config hiện không có lựa chọn riêng cho lỗi chép; config được giữ nguyên văn nên dùng cờ này);
   - ghi `review_note` bắt đầu bằng `CHEP_SAI:` và mô tả vị trí/loại lỗi (ví dụ "ký tự 12–15, sai dấu thanh"), không chép lại địa chỉ đầy đủ;
   - ghi `valid_sample = no_transcription` trong `timing_log.csv`. Phiên sau sẽ xử lý bản chép sửa thành version mới, không sửa gói này.

Mẫu `qh…` là chuỗi con nguyên văn của trang HTML nên không cần đối chiếu ảnh; để `source_review_seconds` trống.

## 5. Cách gán (guideline `s3-span-v1.1`)

- Chọn span ký tự nguyên văn, không kéo dấu phẩy/khoảng trắng ngoài vào span; tên loại đơn vị nằm trong span (`Phường …`, `Số …`).
- Gán mọi lần xuất hiện; span không chồng lấp. Mỗi span chọn hệ `cu` / `moi` / `khong_xac_dinh` theo guideline mục 1.
- **Không bổ sung thành phần vắng** (không tạo span cho trường không có trong chuỗi; địa chỉ hệ mới không có `QuanHuyen` là hợp lệ). **Không sửa OCR/chính tả**, không mở rộng viết tắt.
- `address_system` (toàn chuỗi): chọn `cu` / `moi` / `Lai` khi rõ; để trống khi không đủ căn cứ và ghi lý do trong `review_note`.
- Không tra cứu bảng hành chính, gazetteer, kết quả mô hình hay nguồn gốc khác để quyết định nhãn trong lúc gán; nếu cần tra để biết cấp hành chính, gắn `ambiguous_label`/`temporal_ambiguity` và ghi rõ đã tra gì.
- Bấm **Submit** khi xong một mẫu. Không quay lại sửa mẫu đã Submit trong lúc pilot, trừ khi phát hiện thao tác nhầm ngay lập tức (ghi vào `difficulty_note`).

## 6. Ghi thời gian

Cho mỗi mẫu, theo thứ tự import:

| Cột | Cách ghi |
|---|---|
| `source_review_seconds` | Giây đối chiếu text với ảnh (chỉ TB729); trống với `qh…`. |
| `annotation_started_at` | Giờ địa phương lúc mở mẫu để gán, dạng `2026-10-27T20:15:03+07:00`. |
| `annotation_finished_at` | Lúc bấm Submit, cùng định dạng. |
| `annotation_seconds` | `finished − started`, số nguyên giây (không gồm `source_review_seconds`). |
| `review_seconds` | Giây tự rà lại trước khi Submit nếu tách được; không tách được thì để trống. |
| `valid_sample` | `yes`; hoặc `no_transcription` (mục 4); hoặc `no_not_address` nếu chuỗi không phải địa chỉ. |
| `difficulty_note` | Ghi ngắn ca khó (xem mục 7); không chép lại địa chỉ. |

Nghỉ giữa chừng: dừng đồng hồ, ghi khoảng nghỉ vào `difficulty_note` và trừ khỏi `annotation_seconds`. Export của Label Studio có `lead_time` cho từng annotation; số này chỉ dùng để đối chiếu, `timing_log.csv` là số chính.

**Phút/mẫu đo được ở pilot sẽ quyết định cỡ track G2-4** (số mẫu × phút/mẫu + gán lặp + ca khó + 20% dự phòng, protocol [02](02_s4_protocol_v1.md) §5). Ghi đúng thời gian thật, kể cả mẫu chậm.

## 7. Đánh dấu ca khó

- Tích `review_flag` phù hợp: `ambiguous_label` (không chắc nhãn), `temporal_ambiguity` (không chắc hệ cũ/mới), `unreadable_ocr` (lỗi chép, mục 4), `privacy_review` (nghi có thông tin cá nhân).
- Ghi `review_note` một câu: quyết định đã chọn và lý do. Ghi tóm tắt tương tự vào `difficulty_note` để tổng hợp sau.
- Không tự "chốt" quy tắc mới giữa chừng; các ca khó sẽ được gom lại để chốt guideline S4 sau khi xong 19 mẫu.

## 8. Export khi xong

1. Khi cả 19 task đã Submit: **Export** → định dạng **JSON** (không chọn JSON-MIN hay CSV) → tải về.
2. Đặt file export vào thư mục làm việc `pilot_export_<ngày>/` đã tạo ở mục 2 bước 2, **không đổi nội dung**, cạnh bản `timing_log.csv` đã điền (bản trống trong gói giữ nguyên vẹn).
3. **Không mở lại project để sửa sau khi export.** Mọi sửa sau đó là version mới và báo riêng.
4. Báo phiên điều phối tên thư mục export. QA export (offset, substring, overlap, ID, thiếu mẫu, hệ) do phiên sau làm bằng converter Sprint 3 (`scripts/17_convert_span_annotation_batch.py` đọc được các control trên). `scripts/17` cần queue CSV có cột `sample_id`, `text`, `group_id`; phiên QA sau pilot sẽ dựng file này.

## 9. Tái lập gói

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate && python -m scripts.83_build_pilot_package --out-dir data/interim/annotation/sprint04/pilot_package_20261020_v2
```

Script kiểm hash mọi file của gói pilot v2 theo `manifest.json` (lệch thì dừng, mã 2), kiểm 20 → 19 mẫu (14 + 5, loại `qh06`) và `text == source_block[start:end]` (sai thì mã 1), kiểm hash ảnh TB729, và từ chối ghi đè thư mục đã có (mã 3). Đã kiểm 19/10/2026: dựng lại vào thư mục mới cho 5/5 file giống từng byte với `_v1`. Test: `tests/test_pilot_package.py` (13 test).

## 10. Giới hạn và điểm suy luận

- Thao tác menu Label Studio (mục 3 bước 5–6, mục 8) viết theo giao diện Label Studio 1.x; **chưa kiểm trực tiếp trên bản 1.23.1** vì gói việc không cho khởi động Label Studio. Nếu tên menu khác, mục tiêu vẫn là: không ML backend, không prediction.
- `label_config.xml` không có cờ riêng cho lỗi chép; tài liệu dùng `unreadable_ocr` + `CHEP_SAI:` thay vì sửa config (sửa config sẽ làm gói khác nguồn có hash). Nếu muốn thêm cờ riêng, cần quyết định của chủ dự án và gói version mới.
- Mã `valid_sample` (`yes`, `no_transcription`, `no_not_address`) là quy ước đề xuất ở đây; mẫu cũ chỉ có tên cột.
- Pilot do cùng người phát triển gán, không phải đánh giá mù độc lập; IAA người-người `NOT_MEASURED` (protocol §6). Mẫu pilot không vào tập gán lặp.
