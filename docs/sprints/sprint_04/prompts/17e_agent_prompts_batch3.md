# Prompt đợt 3 cho agent Nhóm 2: G2-2b, G2-5a, G2-4a

Dùng như [17_agent_prompts_group2_group3.md](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. **Mốc test:** 585 test, 577 PASS / 8 SKIP / 0 FAIL (đo 18/10/2026). Phạm vi dự án: nội bộ trường ([24](../24_owner_decisions_20261015.md)); repo GitHub là PUBLIC: mọi địa chỉ trích từ nguồn chỉ nằm trong `data/interim/` (bị `.gitignore` bỏ qua), không có địa chỉ hay số điện thoại thật trong test, tài liệu hoặc mã được commit.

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

## G2-4a — Nhóm site/document, kiểm trùng và đóng băng tập ứng viên (Sonnet 5.5 high; sau G2-2b — đặc tả đầy đủ 19/10)

```text
NHIỆM VỤ: từ hai danh sách ứng viên đã duyệt, gán document group và site group TRƯỚC khi chia, kiểm trùng, rồi đóng băng (seed 42):
(a) đơn vị mẫu (chuỗi sẽ đưa người gán), (b) tập gán lặp 30 mẫu phân tầng cho G2-5, (c) thứ tự ưu tiên gán cho track G2-4 (xuất thứ tự, không cắt cỡ).
KHÔNG gán nhãn, KHÔNG gợi ý nhãn, KHÔNG chạy mô hình trên ứng viên.

File bạn sở hữu: src/data/sprint4_candidate_pool.py, scripts/82_freeze_candidate_pool.py, tests/test_candidate_pool.py,
data/interim/annotation/sprint04/candidate_pool_20261020_v1/, docs/sprints/sprint_04/27_candidate_pool.md.

Đầu vào (chỉ đọc; kiểm hash theo manifest của từng thư mục):
- TB729: data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv (bản chính thức sau review; v1 là bản trước).
- TB243: data/interim/annotation/sprint04/tb243_candidates_20261016_v3/candidates.csv (bản chính thức; v1, v2 là bản trước).
- Pilot: data/interim/annotation/sprint04/pilot_review_20261008_v2/source_review_queue.json (14 mẫu TB729 + 5 mẫu QH-KT; đã có site_group/document_group).
- Sprint 3: src/evaluation/leak_guard.py (build_exclusion_index, normalize_for_overlap) trên corpus_v1_release2 và test.
- Protocol §5 (02_s4_protocol_v1.md), A3 §3 (18), đính chính ở đầu file này.

SỰ THẬT ĐÃ KIỂM (đo 19/10; tái lập trước khi làm):
- TB729 v2: 199 dòng × 31 cột, 126 đơn vị; has_old_address True 198 / False 1; legibility CLEAR 199; multi_location True 146 (đơn vị có trụ sở Đảng ủy và UBND
  riêng); old_gazetteer_check: MATCH 188, NOT_PARSED 6, DISTRICT_MISMATCH 2, WARD_NOT_FOUND 2, NO_OLD_ADDRESS 1; 7 dòng trùng mẫu pilot (matches_pilot_sample_id).
  Cột chính: address_block, new_address_part, old_address_part, unit_resolved, reference_ward_code, office_label.
- TB243 v3: 165 dòng × 17 cột, 161 đơn vị; dùng address_no_phone (KHÔNG dùng address_raw: r023/r024 có token <SDT> chen giữa); ward_mismatch True 18;
  has_old_number_note True 7; text_layer_suspect 1; restored_from_pdf 1. Chỉ có địa chỉ hệ mới.
- Pilot đã tách một dòng TB729 thành hai mẫu: phần mới và phần cũ (ví dụ s4_pilot_hn03b là phần cũ), cùng site_group.

Quyết định thiết kế (đã chốt bởi điều phối; ghi vào báo cáo 27):
1. Đơn vị mẫu: mỗi dòng TB729 cho tối đa hai chuỗi — phần mới và phần cũ, cắt nguyên văn theo offset trong address_block (không viết lại); mỗi dòng TB243 cho một chuỗi
   (address_no_phone). Không đưa cả khối "mới (địa chỉ cũ: …)" thành một mẫu ở vòng này (đó là ca temporal_multimention, để guideline S4 quyết sau pilot).
   Mỗi mẫu giữ trace: row_id nguồn, offset trong khối, image_sha256 hoặc dòng text layer.
2. Site group BẢO THỦ = đơn vị hành chính MỚI (reference_ward_code với TB729, đơn vị theo địa chỉ với TB243): mọi trụ sở, phần mới và phần cũ của cùng đơn vị cùng một group.
   Ghi thêm building_key (địa chỉ chuẩn hóa) để báo cáo, nhưng không dùng để tách group. Document group: doc_hanoi_tb729, doc_hcm_tb243.
3. Kiểm trùng: exact và normalized (normalize_for_overlap) giữa mọi mẫu mới với corpus Sprint 3 (train/dev/test) và trong nội bộ; near-duplicate bằng SequenceMatcher ratio ≥ 0,9
   (giống scripts/18) — mỗi cặp near-dup ghi quyết định MERGE_GROUP / KEEP_SEPARATE kèm lý do. Trùng với test Sprint 3 → loại mẫu đó, đếm riêng.
4. Pilot: 19 mẫu pilot và mọi mẫu cùng site group với chúng bị loại khỏi tập gán lặp; các mẫu pilot giữ trạng thái PILOT, không vào track.
5. Tập gán lặp 30 mẫu: chọn theo site group (không quá 2 mẫu/group), phân tầng theo nguồn (TB729/TB243), loại chuỗi (mới/cũ), và cờ ca khó
   (multi_location, old_gazetteer_check ≠ MATCH, ward_mismatch, has_old_number_note); mỗi tầng có xác suất chọn ghi rõ; không chỉ chọn ca dễ. Các site group của tập gán lặp
   được ghi role=REPEAT_TRAIN_DEV và KHÔNG được vào phần holdout sau này (protocol §6 chọn tập gán lặp từ train/dev).
6. Thứ tự track: xáo seed 42 theo site group, xen kẽ hai document group; xuất priority_rank cho mọi mẫu không phải pilot/repeat; không cắt cỡ (cỡ chốt sau pilot).
7. Thống kê: số mẫu/site group/document group theo vai trò; số mẫu có QuanHuyen dự kiến (phần cũ TB729) — ghi là đặc trưng bề mặt, KHÔNG phải nhãn T1.

Đầu ra: samples.csv (sample_id, document_group, site_group, building_key, source_row_id, part=NEW/OLD/SINGLE, text, start, end, flags, role, priority_rank),
dedupe_decisions.csv, repeat_set.csv (30 dòng, display_id xáo seed 42 và mapping riêng repeat_mapping_round1.csv), pool_manifest.json (hash đầu vào/mã, seed, đếm).
Từ chối ghi đè. Báo cáo 27 không chứa địa chỉ thật (chỉ ID và số đếm). Test chỉ dùng dữ liệu tổng hợp.

XONG KHI: số mẫu theo vai trò cộng đủ, 0 trùng chưa xử lý với Sprint 3, tập gán lặp đúng 30 (hoặc ít hơn kèm lý do), scripts/82 tái lập từng byte trên thư mục mới,
test PASS, bộ test cũ không đổi.
```
