# Prompt G2-3a: dựng gói pilot 19 mẫu cho Label Studio (Sonnet 5.5 high)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. **Mốc test:** 647 test, 639 PASS / 8 SKIP / 0 FAIL (đo 19/10/2026).

```text
NHIỆM VỤ: dựng gói gán nhãn pilot cho chủ dự án: 19 mẫu hiệu lực, KHÔNG có gợi ý mô hình, kèm bảng ghi thời gian và hướng dẫn từng bước.
Agent KHÔNG gán nhãn, KHÔNG tạo gold, KHÔNG thêm "predictions" hay "annotations" vào file import, KHÔNG chạy mô hình trên 19 mẫu.

File bạn sở hữu: scripts/83_build_pilot_package.py, tests/test_pilot_package.py,
data/interim/annotation/sprint04/pilot_package_20261020_v1/, docs/sprints/sprint_04/28_pilot_package_and_howto.md.

Đầu vào (chỉ đọc, KHÔNG sửa gói cũ có hash): data/interim/annotation/sprint04/pilot_review_20261008_v2/ (source_review_queue.json 20 mục, label_config.xml,
timing_log.csv mẫu, manifest.json); decision log v2 (04 §3) và 24 mục 6 (G2-1 xong 19/10).

SỰ THẬT ĐÃ KIỂM (đo 19/10):
- source_review_queue.json có 20 mục; pilot hiệu lực 19: loại s4_pilot_qh06 (qhkt_notice_2024, annotation BLOCKED). 14 mẫu TB729 (AI_VISUAL_TRANSCRIPTION, HUMAN_REVIEW_REQUIRED) + 5 QH-KT.
- label_config.xml có control span_label (11 nhãn), span_system, address_system, review_flag, review_note (đã dùng ở Sprint 3; script 17 đọc được export).
- Label Studio 1.23.1 cài ở WSL: ~/.venv_labelstudio311 (Python 3.11.16); chủ dự án chạy:
  cd /mnt/d/DACN && source ~/.venv_labelstudio311/bin/activate && label-studio start --host http://localhost:8080 --port 8080 --no-browser

Việc cần làm:
1. Kiểm hash gói cũ theo manifest.json; dừng nếu lệch.
2. Xuất pilot_import.json: 19 task, mỗi task data = {sample_id, text} (text nguyên văn), thứ tự xáo seed 42; KHÔNG có predictions/annotations/meta gold.
   Xuất label_config.xml (bản sao nguyên văn, ghi hash), timing_log.csv 19 dòng (cột như mẫu cũ, bỏ qh06), pilot_manifest.json (hash đầu vào/đầu ra, seed, số task).
3. Với 14 mẫu TB729: thêm vào hướng dẫn một bước "đối chiếu text với ảnh" (đường dẫn ảnh và trang trong locator) để chủ dự án sửa lỗi chép TRƯỚC khi gán;
   nếu text sai thì chủ dự án ghi review_note và đánh dấu review_flag, không sửa text trong Label Studio (sửa text làm lệch offset).
4. Tài liệu 28 cho chủ dự án, từng bước: khởi động Label Studio (lệnh trên), tạo project mới tên "S4 pilot 20261020", dán label_config.xml, import pilot_import.json,
   TẮT mọi ML backend/predictions, cách gán (theo guideline s3-span-v1.1 ở docs/sprints/sprint_03/span_11_annotation_guideline.md; không bổ sung thành phần vắng, không sửa OCR),
   cách ghi thời gian (bắt đầu/kết thúc mỗi mẫu, giây), cách đánh dấu ca khó, cách export JSON khi xong và nơi lưu (data/interim/annotation/sprint04/pilot_export_<ngày>/), và
   "không mở lại để sửa sau khi export". Ghi rõ: phút/mẫu đo được sẽ quyết định cỡ track G2-4.
5. Test: không có predictions/annotations; đúng 19 task; không có qh06; text khớp nguồn; từ chối ghi đè. Không địa chỉ thật trong test/tài liệu (repo PUBLIC): tài liệu chỉ nêu ID.

XONG KHI: gói tạo lại giống từng byte trên thư mục mới, test PASS, bộ test cũ không đổi, tài liệu 28 đủ các bước.
```
