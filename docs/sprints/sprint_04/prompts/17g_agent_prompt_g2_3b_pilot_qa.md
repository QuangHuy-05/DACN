# Prompt G2-3b: QA export pilot, đo phút/mẫu, ca khó (Sonnet 5.5 high)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. **Mốc test:** 660 test, 652 PASS / 8 SKIP / 0 FAIL (19/10/2026).

```text
NHIỆM VỤ: QA export pilot do chủ dự án gán (19 mẫu), đổi mã hiển thị về sample_id gốc, chuyển sang span chuẩn, đo phút/mẫu và dựng bảng kịch bản cỡ track,
liệt kê ca khó cho guideline S4. KHÔNG sửa nhãn, KHÔNG tự phân xử, KHÔNG gợi ý nhãn đúng; mọi bất thường chỉ được BÁO để chủ dự án quyết.

File bạn sở hữu: scripts/84_qa_pilot_export.py, tests/test_pilot_qa.py, data/interim/annotation/sprint04/pilot_qa_20261020_v1/,
docs/sprints/sprint_04/29_pilot_results.md.

Đầu vào (chỉ đọc; kiểm hash trước khi dùng):
- data/interim/annotation/sprint04/pilot_export_20261020/ (export_freeze_manifest.json ghi SHA-256 của project-8-at-2026-10-20-02-13-cca71ae0.json và timing_log.csv; ĐÓNG BĂNG, không sửa)
- data/interim/annotation/sprint04/pilot_package_20261020_neutral_v1/ (pilot_import.json, id_mapping.csv P01–P19 → sample_id, tb729_image_check.csv, pilot_manifest.json)
- data/interim/annotation/sprint04/pilot_review_20261008_v2/source_review_queue.json (text gốc, site_group, document_group, source_key)
- scripts/17_convert_span_annotation_batch.py (convert_annotation; cần queue CSV sample_id, text, group_id), src/evaluation/span_scorer.py (validate_span_integrity)

SỰ THẬT ĐÃ KIỂM (điều phối đo 20/10):
- Export: 19 task, mỗi task 1 annotation, 0 predictions. lead_time (giây): trung vị 37,3; trung bình 43,1; nhỏ nhất 16,8; lớn nhất 79,5; tổng 818,4.
- Span: PhuongXa 21, TenDuong 18, SoNha 18, QuanHuyen 8, TinhThanh 5, Ngo/Hem 4, Khac 1. address_system: moi 10, cu 8, trống 1. review_flag 0, review_note 0.
- timing_log.csv (chế độ đơn giản, chủ dự án chọn): chỉ điền source_review_seconds (ước lượng, có hậu tố "s", ví dụ "45s"; điền cả cho mẫu QH-KT),
  valid_sample (yes) và difficulty_note ("no" hoặc trống). Giờ bắt đầu/kết thúc để trống; thời gian gán lấy từ lead_time.

Việc cần làm:
1. Kiểm hash theo export_freeze_manifest.json và pilot_manifest.json; dừng nếu lệch. Đổi P01–P19 → sample_id gốc qua id_mapping.csv; kiểm text trong export == text gốc.
2. Dựng queue CSV (sample_id, text, group_id = site_group) trong thư mục đầu ra, chuyển export bằng convert_annotation của script 17 (không viết lại), kiểm: offset/substring, chồng lấp,
   span thiếu span_system, khoảng trắng/dấu câu ở mép span, address_system trống, nhãn hiếm (Khac), mẫu không span nào. Báo từng bất thường theo sample_id, KHÔNG sửa.
3. Phút/mẫu: per-sample = lead_time + source_review_seconds (parse "45s" → 45); báo trung vị, trung bình, p90, theo nguồn (TB729/QH-KT), và riêng phần lead_time.
   Ghi giới hạn: source_review là ước lượng của chủ dự án; lead_time có thể gồm thời gian mở mẫu mà không làm.
4. Bảng kịch bản cỡ track (ƯỚC LƯỢNG, ghi rõ): theo protocol §5 (số mẫu × phút/mẫu + gán lặp 30 mẫu × 2 vòng + ca khó + 20% dự phòng), với ngân sách 30 / 60 / 90 phút mỗi ngày
   trong 3–16/11 (14 ngày), và với hai giả định phút/mẫu: trung vị và p90. Tập ứng viên còn lại: đọc vai trò TRACK trong data/interim/annotation/sprint04/candidate_pool_20261020_v1/samples.csv;
   lưu ý mẫu TB729 cần thêm thời gian đối chiếu ảnh, TB243 thì không.
5. Ca khó cho guideline S4: liệt kê các mẫu có điểm đáng chốt (address_system trống, Khac, mép span, quyết định hệ span khác hệ toàn chuỗi, …) chỉ bằng sample_id và mô tả dạng,
   kèm câu hỏi cần chủ dự án trả lời. Không đề xuất nhãn đúng cho từng mẫu.
6. Đầu ra: pilot_spans.jsonl (đã đổi ID, sau convert), qa_issues.csv, timing_summary.json, track_scenarios.csv, hard_cases.csv, qa_manifest.json. Từ chối ghi đè.
   Báo cáo 29 không chứa địa chỉ thật (repo PUBLIC).

XONG KHI: QA chạy được và tái lập từng byte, báo cáo 29 có số phút/mẫu đo được, bảng kịch bản, danh sách bất thường và ca khó, test PASS (dữ liệu tổng hợp), bộ test cũ không đổi.
```
