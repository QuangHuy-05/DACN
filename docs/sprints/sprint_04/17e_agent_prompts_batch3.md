# Prompt đợt 3 cho agent Nhóm 2: G2-2b, G2-5a, G2-4a

Dùng như [17_agent_prompts_group2_group3.md](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. **Mốc test:** 585 test, 577 PASS / 8 SKIP / 0 FAIL (đo 18/10/2026). Phạm vi dự án: nội bộ trường ([24](24_owner_decisions_20261015.md)); repo GitHub là PUBLIC: mọi địa chỉ trích từ nguồn chỉ nằm trong `data/interim/` (bị `.gitignore` bỏ qua), không có địa chỉ hay số điện thoại thật trong test, tài liệu hoặc mã được commit.

Thứ tự: G2-2b và G2-5a chạy song song (file rời nhau); G2-4a chạy sau khi G2-2b được commit.

**Đính chính (đo 18/10):** tài liệu 04 §5 nói TB729 có "OCR trang scan có sẵn trong `readiness_20261007_v1/extracted/`". Sai: 19 file `hanoi_tb729_page0NN.txt` đều 0 byte và `hanoi_tb729_pages.json` có `text` rỗng; không có tesseract hay thư viện OCR nào trên máy. 14 mẫu pilot TB729 được trích bằng `AI_VISUAL_TRANSCRIPTION` (agent đọc ảnh PNG), có cờ `HUMAN_REVIEW_REQUIRED`. Ngoài ra TB729 có khối "(địa chỉ cũ: …)" kèm quận/huyện, nên **TB729 không chỉ có địa chỉ hệ mới** như A3 §3 điểm 2 ghi: track có thể có mẫu `cu`.

---

## G2-2b — Chép tay (đọc ảnh) bảng địa chỉ TB729 (Sonnet 5.5 high)

```text
NHIỆM VỤ: chép văn bản bảng địa điểm trụ sở 126 phường/xã của Thông báo 729/TB-UBND (Hà Nội) từ ảnh trang scan, để làm danh sách ứng viên
cho document group doc_hanoi_tb729. Đây là chép văn bản (thay OCR), KHÔNG gán nhãn span, KHÔNG tạo gold, KHÔNG sửa chính tả, KHÔNG suy đoán chữ mờ.

File bạn sở hữu: scripts/80_check_tb729_transcription.py, tests/test_tb729_transcription.py,
data/interim/annotation/sprint04/tb729_candidates_20261019_v1/, docs/sprints/sprint_04/25_tb729_transcription.md.

Dữ liệu (chỉ đọc): data/interim/annotation/sprint04/readiness_20261007_v1/extracted/hanoi_tb729_page001.png … page019.png (19 trang; trang 1 là công văn,
các trang sau là phụ lục bảng), sources/hanoi_tb729.pdf, fetch_manifest.json (SHA-256); pilot_review_20261008_v2/source_review_queue.json (14 mẫu pilot TB729 đã chép trước,
cùng cách làm, dùng làm mẫu định dạng và để đánh dấu trùng); data/processed/gazetteer/s3_v2/edges.csv (Thành phố Hà Nội có 126 mã phường mới — đo 18/10; chỉ để đối chiếu tên).

SỰ THẬT ĐÃ KIỂM (đo 18/10): xem "Đính chính" ở đầu file. Mỗi dòng phụ lục có địa chỉ trụ sở mới và có thể có "(địa chỉ cũ: …)" ghi cả quận/huyện cũ;
ví dụ dạng (không phải nguyên văn): "Số …, phường X (địa chỉ cũ: số …, phường Y, quận Z)".

Việc cần làm:
1. Đọc từng trang PNG (công cụ đọc ảnh), chép nguyên văn từng dòng: tên đơn vị mới (cột 1), khối địa chỉ đầy đủ (nguyên văn), và tách riêng địa chỉ mới / địa chỉ cũ
   nếu có cụm "địa chỉ cũ" rõ ràng (cắt theo vị trí trong khối, không viết lại). Ghi page, row_position, bbox gần đúng như pilot, image_sha256.
2. Mỗi dòng có cờ: legibility (CLEAR / PARTIAL / ILLEGIBLE), has_old_address, multi_location, matches_pilot_sample_id (nếu trùng 14 mẫu pilot), extraction_method=AI_VISUAL_TRANSCRIPTION,
   source_text_review=HUMAN_REVIEW_REQUIRED. Chữ không đọc được ghi [?] và cờ PARTIAL; không đoán.
3. Đối chiếu tên đơn vị với 126 mã Hà Nội trong edges.csv; báo thiếu/trùng/lệch. Kiểm chéo 14 mẫu pilot: chép lại của bạn so với bản pilot (báo khác biệt, không sửa bản pilot).
4. scripts/80 KHÔNG chép ảnh; nó kiểm file chép tay: cột bắt buộc, page/row hợp lệ, hash ảnh khớp fetch_manifest, đối chiếu 126 tên, không số điện thoại, xuất bảng đếm. Test dùng dữ liệu tổng hợp.
5. Ghi transcription_manifest.json: hash ảnh, số dòng, số dòng theo legibility, thời điểm. Từ chối ghi đè thư mục.

XONG KHI: candidates.csv có một dòng cho mỗi đơn vị đọc được (mục tiêu 126; báo số thật), báo cáo 25 có bảng đếm (CLEAR/PARTIAL/ILLEGIBLE, có địa chỉ cũ, trùng pilot, thiếu so với 126),
scripts/80 mã thoát 0, test PASS, bộ test cũ không đổi. Báo cáo 25 không chứa địa chỉ thật (chỉ row_id và mô tả dạng).
```

---

## G2-5a — Scorer intra-annotator (Sonnet 5.5 high)

```text
NHIỆM VỤ: hiện thực bộ chấm độ ổn định một người gán (intra-annotator) đúng protocol s4-protocol-v1 §6 (docs/sprints/sprint_04/02_s4_protocol_v1.md), để dùng ngày 10–16/11
khi có hai vòng gán. Chỉ mã + test trên dữ liệu tổng hợp; không chạm dữ liệu thật.

File bạn sở hữu: src/evaluation/intra_annotator.py, scripts/81_score_intra_annotator.py, tests/test_intra_annotator.py, docs/sprints/sprint_04/26_intra_annotator_scorer.md.

Tái dùng, không viết lại: src/evaluation/span_scorer.py (validate_span_integrity, evaluate_single_sample_spans, compute_exact_span_metrics). Đọc scripts/11_convert_label_studio_pilot.py
và scripts/17_convert_span_annotation_batch.py để biết định dạng export Label Studio đã dùng; script 11 có mã Kappa của pilot hai người: KHÔNG dùng lại cổng hai người, không giả ID người gán.

Yêu cầu theo protocol §6 điểm 4:
1. Exact-span P/R/F1 micro: vòng 1 là reference, vòng 2 là prediction; match khi trùng [start, end, label]. Báo per-label support.
2. Cohen Kappa token-level: token = regex Unicode \w+|[^\w\s]; token nằm trọn trong span nhận nhãn span đó, còn lại O. Token cắt qua ranh giới span → Kappa = NOT_MEASURED_TOKEN_ALIGNMENT
   kèm danh sách lỗi; exact-span vẫn đo. Expected agreement = 1 hoặc không có token → Kappa null + lý do.
3. T1 agreement chỉ trên mẫu cả hai vòng eligible; đếm riêng null / mask / bất đồng; confusion 3×3.
4. Kiểm cách ly: mỗi mẫu có dấu thời gian vòng 1 và vòng 2; nếu cách nhau < 168 giờ thì mẫu đó bị loại khỏi chỉ số và báo; nếu < 30 mẫu hợp lệ, vẫn tính nhưng ghi cỡ mẫu nhỏ.
   Ánh xạ ID hiển thị (thứ tự xáo) → ID gốc đọc từ file mapping; thiếu mapping thì dừng.
5. Không có ngưỡng "đạt/không đạt"; chỉ báo số và cỡ mẫu. Không đọc kết quả sau phân xử.
6. Test: ví dụ tính tay (Kappa, P/R/F1), ranh giới token cắt span, expected agreement = 1, mẫu < 168 giờ, mapping xáo thứ tự, T1 null/mask.

XONG KHI: script chạy trên bộ dữ liệu tổng hợp trong test cho ra số khớp tính tay, tài liệu 26 nêu định dạng đầu vào (export vòng 1, vòng 2, mapping, timestamps) và lệnh chạy, test PASS,
bộ test cũ không đổi.
```

---

## G2-4a — Nhóm site/document, kiểm trùng và đóng băng tập ứng viên (Sonnet 5.5 high; sau G2-2b)

```text
NHIỆM VỤ: từ ứng viên TB243 (data/interim/annotation/sprint04/tb243_candidates_20261016_v3/candidates.csv, 165 dòng / 161 đơn vị) và TB729 (đầu ra G2-2b), gán document group
và site group TRƯỚC khi chia, kiểm trùng với Sprint 3 và trong nội bộ, rồi đóng băng (seed 42) ba danh sách: (a) tập gán lặp 30 mẫu phân tầng (G2-5), (b) danh sách track
địa chỉ cơ quan theo thứ tự ưu tiên gán (G2-4; cỡ cuối chốt sau pilot, nên xuất thứ tự chứ không cắt), (c) loại trừ 14+5 mẫu pilot khỏi (a). KHÔNG gán nhãn.
File bạn sở hữu: src/data/sprint4_candidate_pool.py, scripts/82_freeze_candidate_pool.py, tests/test_candidate_pool.py,
data/interim/annotation/sprint04/candidate_pool_20261020_v1/, docs/sprints/sprint_04/27_candidate_pool.md.
Quy tắc (protocol §5): biến thể cũ/mới của cùng địa điểm, cùng tòa nhà, cùng đơn vị cùng site group; trùng exact/normalized/near-duplicate với corpus Sprint 3 (src/evaluation/leak_guard.py)
và trong nội bộ; mỗi cặp mơ hồ ghi quyết định và lý do. Phân tầng tập gán lặp theo nguồn (TB729/TB243), có/không địa chỉ cũ, legibility, cờ ca khó; không chỉ chọn ca dễ.
Sẽ được đặc tả chi tiết (SỰ THẬT ĐÃ KIỂM) sau khi G2-2b xong; KHÔNG mở phiên khi khối này chưa được cập nhật.
```
