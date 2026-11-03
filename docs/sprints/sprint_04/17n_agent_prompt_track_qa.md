# Prompt A3: bộ QA cho export track, đọc `khac_type` (Sonnet 5.5 high)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. Phiên điều phối review trực tiếp gói này, theo yêu cầu của chủ dự án ngày 03/11/2026. **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 759 test, 751 PASS / 8 SKIP / 0 FAIL, 02/11/2026, gồm cả test của gói P1 chưa commit).

Số do điều phối kiểm ngày 03/11/2026:
- `data/interim/annotation/sprint04/track_package_20261020_v1/` có `track_import.json` (516 task, `data` chỉ gồm `sample_id` và `text`), `id_mapping.csv` (cột `display_id,sample_id,document_group,site_group,priority_rank`), `tb729_image_check.csv`, `label_config.xml`, và `track_manifest.json` có SHA-256 của bốn file kia.
- `label_config.xml` có 8 control: `sample_id_display`, `span_label` (11 nhãn), `address_text`, `span_system` (perRegion, bắt buộc), `khac_type` (perRegion, chỉ hiện khi span là `Khac`, giá trị `duoi_cap_xa` / `khu_chuc_nang` / `khac`, không bắt buộc), `address_system`, `review_flag`, `review_note`.
- Project Label Studio `S4 track 20261020` có 516 task, **chưa task nào được gán**; thư mục `track_export_20261020/` đang trống. Chưa có export thật nào chứa `khac_type`.
- `scripts/17_convert_span_annotation_batch.py`, hàm `convert_annotation`, dừng với `unknown annotation control` khi gặp control lạ, nên hiện không đọc được export track.
- `scripts/84_qa_pilot_export.py` có `raw_checks`, `converted_checks`, `cross_sample_checks`, bảng `SEVERITY`, hàm `issue`, và quy ước exit code 0/1/2/3.

```text
NHIỆM VỤ: viết bộ QA cho export Label Studio của track (guideline s4-span-v3, docs/sprints/sprint_04/30c_guideline_s4_v3.md). Bộ QA chỉ BÁO bất thường; không sửa, không phân xử, không gợi ý nhãn. Phải xong trước lần export track đầu tiên (chủ dự án sẽ export sau khoảng 50 mẫu).

File bạn sở hữu: scripts/89_qa_track_export.py, tests/test_track_qa.py, docs/sprints/sprint_04/39_track_qa.md. Đầu ra chạy thật chỉ ở data/interim/annotation/sprint04/track_qa_<ngày export>_vN/ (gitignored). Không sửa scripts/17, scripts/84, src/evaluation/*, các gói và export đã có, AGENTS.md, README. Không đụng các file chưa commit của gói P1 (scripts/88, src/data/osm_boundaries.py, src/evaluation/t2_spatial.py, tests/test_t2_spatial.py, docs 36, 17m).

Đọc trước: 30c (R1–R9), review_b5_track_package_20261021.md (Q1, N1: yêu cầu cho khac_type), 28_pilot_package_and_howto.md, 29_pilot_results.md (các kiểm của 84), scripts/84 và scripts/17, track_manifest.json, label_config.xml của gói track.

Yêu cầu:
1. ĐẦU VÀO. --export <file JSON export>, --package-dir (mặc định gói track; kiểm hash theo track_manifest.json, lệch thì exit 2), --pool-dir candidate_pool_20261020_v1 (kiểm hash theo pool_manifest.json; dùng priority_rank, document_group), --session-log tùy chọn (CSV date,start,end,break_minutes,first_id,last_id theo docs/sprints/sprint_04/37_owner_task_guide_20261102.md mục 3), --out-dir. Kiểm file, cột bắt buộc; từ chối ghi đè (exit 3).
2. ĐỊNH DANH. Ánh xạ display_id t001..t516 sang sample_id qua id_mapping.csv. Mỗi task export phải có data đúng bằng task tương ứng trong track_import.json (chỉ sample_id, text), không có predictions; lệch thì exit 1 và không ghi gì. Task có nhiều annotation chưa hủy: ERROR.
3. EXPORT MỘT PHẦN. Export giữa chừng là bình thường. Báo: số task đã gán; prefix liên tục t001..tK đã gán; các task gán ngoài prefix hoặc bị bỏ trong prefix (vi phạm "gán đúng thứ tự", WARN); task bị Skip/was_cancelled. Chỉ chạy kiểm nội dung trên task đã gán.
4. KHAC_TYPE. Không sửa scripts/17. Trước khi gọi convert_annotation, tách các result from_name == "khac_type" ra và gắn lại vào span theo region id. Định dạng dự kiến giống span_system (perRegion, value có start/end/text/choices); vì chưa có export thật, viết parser chặt: dạng khác dự kiến thì ERROR có mô tả, không bỏ qua im lặng. Kiểm:
   - KHAC_MISSING_TYPE (ERROR): span Khac không có khac_type (R8; review B5 N1).
   - KHAC_TYPE_ON_NON_KHAC (ERROR): khac_type gắn vào span nhãn khác (review B5 Q1 (b), khi đổi nhãn sau khi chọn).
   - KHAC_TYPE_WITHOUT_SPAN (ERROR): khac_type có region id không có span.
   - KHAC_TYPE_OFFSET_MISMATCH (ERROR): start/end của khac_type khác span cùng id.
   - KHAC_TYPE_INVALID (ERROR): giá trị ngoài 3 lựa chọn hoặc nhiều hơn một.
5. KIỂM KẾ THỪA. Dùng lại raw_checks, converted_checks, cross_sample_checks của scripts/84 (import như 84 import 17; không chép logic). Thêm kiểm theo v3:
   - ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON (ERROR): R1 của v3 đòi CẢ cờ temporal_ambiguity VÀ review_note không rỗng; 84 chỉ đòi một trong hai, nên cần kiểm riêng.
   - STREET_PREFIX_AS_PHUONGXA (WARN): span PhuongXa có text bắt đầu bằng "phố", "đường", "đại lộ" (R7, không phân biệt hoa thường, sau NFC).
   - DAC_KHU_LABEL (WARN): span chứa "đặc khu" không phải PhuongXa hệ moi; span chứa "huyện Côn Đảo" không phải QuanHuyen hệ cu (R9).
   - CHEP_SAI (INFO): review_note bắt đầu bằng "CHEP_SAI:".
   Mọi kiểm chỉ báo dựa trên quy tắc viết sẵn trong guideline; không so với mô hình, gazetteer hay nhãn tham chiếu nào.
6. ĐẦU RA (byte-identical khi chạy lại cùng đầu vào; không có thời điểm chạy hay out_dir trong nội dung):
   - qa_issues.csv (utf-8-sig): sample_id, display_id, priority_rank, check, severity, region_id, start, end, label, system, khac_type, span_text, detail.
   - qa_summary.json: số task đã gán, prefix K, đếm theo check và severity, phân bố khac_type, phân bố address_system, số task có cờ, số CHEP_SAI.
   - track_spans.jsonl: mỗi task đã gán và không có ERROR chặn chuyển đổi: sample_id, display_id, priority_rank, text, spans (start, end, label, system, khac_type, text), address_system, review_flags, review_note, status = TRACK_CANDIDATE_NOT_GOLD.
   - timing_summary.json: trung vị và tứ phân vị lead_time (giây/mẫu, bỏ ngoại lai > 600 giây và ghi số bị bỏ); nếu có session_log thì phút/mẫu theo buổi và dự báo số mẫu xong trước 16/11/2026 với 3 giờ/ngày (ghi rõ là dự báo).
   - qa_manifest.json: SHA-256 đầu vào, mã (script 89, 84, 17), đầu ra; số test.
   Exit code như 84: 0 ok; 1 lỗi định danh hoặc có ERROR (vẫn ghi đầu ra để chẩn đoán); 2 lỗi đầu vào; 3 từ chối ghi đè.
7. TEST (tests/test_track_qa.py), chỉ dữ liệu tổng hợp (chuỗi bịa, không địa chỉ thật): mỗi kiểm mới có test bắt được và test không báo nhầm; export một phần (prefix, gán nhảy cóc, Skip); khac_type đi đúng vào track_spans.jsonl; parser báo lỗi với dạng khac_type lạ; định danh lệch thì exit 1 và không ghi; từ chối ghi đè; chạy hai lần cho file giống từng byte; scripts/17 và scripts/84 không đổi (so hash git HEAD). Dựng fixture gói track tổng hợp nhỏ (3–5 task) với manifest hash riêng, không đọc gói thật trong test.
8. CHẠY THỬ. Chạy lệnh trên một export tổng hợp đặt trong thư mục tạm ngoài repo, hoặc trên export thật nếu chủ dự án đã export trong lúc bạn làm. Không tự tạo hay sửa file trong track_export_20261020/.
9. TÀI LIỆU 39: mục đích, lệnh chạy cho chủ dự án và cho agent, bảng mọi kiểm (tên, mức, quy tắc guideline, ý nghĩa), cách đọc qa_issues.csv, giới hạn (định dạng khac_type suy từ cấu hình, chưa kiểm trên export thật; kiểm R7 và R9 theo chuỗi nên có thể báo nhầm). Không chép chuỗi địa chỉ thật.

XONG KHI: test của gói PASS; bộ test cũ không đổi; tài liệu 39 có lệnh chạy. Không commit, không push, chỉ dùng git của Windows. Kết thúc bằng: danh sách file, bảng kiểm, kết quả chạy thử, số test, điểm chưa kiểm được.
```
