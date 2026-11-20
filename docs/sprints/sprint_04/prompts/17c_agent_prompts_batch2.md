# Prompt đợt 2 cho agent Nhóm 2–3: G2-2, G3-3, G2-7a

Dùng cùng cách như [17_agent_prompts_group2_group3.md](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. **Mốc test:** 484 test, 476 PASS / 8 SKIP / 0 FAIL (đo 15/10/2026 sau G2-6 và G3-2). Phạm vi dự án: chỉ dùng nội bộ trường (xác nhận của chủ dự án 15/10/2026): quyền cloud và phát hành lại không dùng.

---

## G2-2 — Trích Phụ lục II của TB243 (Sonnet 5.5 high)

```text
NHIỆM VỤ: trích danh sách ứng viên địa chỉ từ Phụ lục II của Thông báo 243/TB-UBND (TP.HCM) đã tải, làm nguồn thứ hai (document group
doc_hcm_tb243) cho track địa chỉ cơ quan hệ mới. Chỉ trích văn bản và loại bỏ; KHÔNG gán nhãn span, KHÔNG tạo gold, KHÔNG đưa gì vào corpus.

File bạn sở hữu: scripts/76_extract_tb243_candidates.py, tests/test_tb243_extraction.py,
data/interim/annotation/sprint04/tb243_candidates_20261016_v1/, docs/sprints/sprint_04/21_tb243_extraction.md.

Dữ liệu (chỉ đọc): data/interim/annotation/sprint04/source_tb243_20261013_v1/ (TB-243-2025-phu-luc-II.pdf, TB-243-2025-main.pdf, pl2_utf8.txt là text layer,
source_manifest.json có SHA-256); data/processed/gazetteer/s3_v2/edges.csv và non_atomic_transitions.csv (chỉ để đối chiếu tên phường mới);
data/interim/annotation/sprint04/decision_log_20261013_v2/source_use_decisions.csv.
Quyền: TB243 chỉ local_research và annotation APPROVED; cloud_upload và redistribution PENDING; phạm vi dự án nội bộ trường.

SỰ THẬT ĐÃ KIỂM (điều phối đo 15/10; tái lập trước khi làm):
- Text layer pl2_utf8.txt (23.009 byte) có khoảng 162 dòng bắt đầu bằng "Phường/Xã/Đặc khu" (regex thô, chưa phải số cuối). Đích: 168 đơn vị.
- Gazetteer: TP.HCM có 167 mã phường mới trong edges.csv; Đặc khu Côn Đảo là chuyển đổi phi nguyên tử (non_atomic_transitions.csv) nên không có cạnh phường:
  167 + Côn Đảo = 168. Dùng làm danh sách tham chiếu để đối chiếu, KHÔNG dùng để sinh địa chỉ.
- Text layer có dòng hỏng: tên trung tâm ở cột 1 lệch với phường trong địa chỉ (ví dụ "Phường Chợ Quán  18 Đoàn Như Hài, phường Xóm Chiếu"; "Phường Khánh Hội ... 2");
  dòng thiếu địa chỉ (đặc biệt cuối file: Vũng Tàu, Tam Thắng, Phước Thắng, Rạch Dừa, Long Sơn, Côn Đảo); số điện thoại nhiều dạng (028.xxxxxxxx, 0909.846.555, 090 7030922, 0254...);
  chú thích "(số cũ ...)"; phường cũ Bà Rịa-Vũng Tàu nay thuộc TP.HCM. Địa chỉ chỉ thuộc hệ mới (không có QuanHuyen).

Việc cần làm:
1. Tái lập số trên. Phân tích text layer thành bản ghi theo từng đơn vị; dùng PHƯỜNG TRONG ĐỊA CHỈ (không dùng cột 1) để gắn đơn vị, đối chiếu danh sách 167+1; báo đơn vị thiếu, trùng, lệch.
2. Mỗi bản ghi xuất: row_id, tên đơn vị theo địa chỉ, địa chỉ thô nguyên văn (chưa sửa chính tả), địa chỉ sau khi bỏ số điện thoại (không sửa gì khác),
   cờ (has_old_number_note, text_layer_suspect, missing_address, ward_mismatch, phone_removed). Số điện thoại KHÔNG được xuất hiện trong bất kỳ file đầu ra nào (kiểm bằng test).
3. Dòng bị loại hoặc nghi ngờ có lý do trong rejected.csv; không "sửa" địa chỉ bằng suy đoán; dòng thiếu địa chỉ thì để thiếu, không bổ sung từ nguồn khác.
4. Nếu có công cụ đọc PDF sẵn trong runtime chính (không cài mới), kiểm chéo ít nhất 20 dòng ngẫu nhiên (seed 42) giữa text layer và PDF; không có thì ghi CHƯA KIỂM kèm lý do.
   Báo số 166/167/168 cuối cùng và vì sao.
5. Ghi source manifest + SHA-256 đầu vào/mã + số dòng vào/ra. Từ chối ghi đè thư mục đầu ra. CSV utf-8-sig.

XONG KHI: có candidates.csv, rejected.csv, báo cáo 21 với bảng đếm (tổng, hợp lệ, loại theo lý do, thiếu so với 168), test mới PASS (kể cả "không số điện thoại trong đầu ra"),
bộ test cũ không đổi. Không gán nhãn, không nhóm site/split (việc của G2-4).
```

---

## G3-3 — Demo tối thiểu (Sonnet 5.5 high)

```text
NHIỆM VỤ: viết CLI demo tối thiểu: nhập một chuỗi địa chỉ → T0 (span) → T1 (hệ quy chiếu) → T2 (tra bảng hai chiều, trả danh sách ứng viên khi mơ hồ). Chạy trên CPU,
KHÔNG dùng adapter neural, KHÔNG cài thư viện. Đây là "bản demo tối thiểu" của đề cương, không phải sản phẩm.

File bạn sở hữu: scripts/77_demo_address.py, src/demo/__init__.py, src/demo/pipeline.py, tests/test_demo_pipeline.py, docs/sprints/sprint_04/22_demo_readme.md.

Đọc: AGENTS.md; docs/sprints/sprint_04/14_group1_summary.md; 09_t2_baseline_results.md; 10_t1_h5_results.md; 20_t3_specification.md (chỉ để biết T3 ngoài phạm vi).
Tái dùng, không viết lại: src/evaluation/t1_pipeline.py (load_locked_heur, heur_predict, pipe_predict, combine_systems), src/evaluation/adapters/heur_jw_followup.py (parse_spans),
src/evaluation/t2_lookup.py (T2Table, resolve_lookup, fields_from_spans, DEFAULT_MAIN, STRICT, Candidate), src/evaluation/t1_situations.py (thẻ A–D).

SỰ THẬT ĐÃ KIỂM (điều phối đo 15/10):
- HEUR-JW chạy trong runtime chính (~/.venv_dacn). CRF-INDEP cần runtime riêng data/interim/evaluation/sprint03/runtime_py311/bin/python (không numpy/pandas); checkpoint và config CRF
  nằm dưới data/interim/modeling/sprint03/final_completion_20261005_v1/ (ví dụ light_selection_v7/crf-indep_model_config.json); bạn phải tự tìm đúng checkpoint đã khóa qua execution_registry.json.
- T2 baseline Nhóm 1 (báo cáo 09, 14 mục b3): cũ→mới 0,965, mới→cũ 0,077 với DEFAULT-MAIN; 554/600 lỗi im lặng ở chiều mới→cũ. Demo PHẢI cảnh báo khi một khóa mới có nhiều ứng viên cũ
  và KHÔNG chọn một cái im lặng: mặc định trả DANH SÁCH ứng viên với cờ AMBIGUOUS; chỉ nêu "gợi ý mặc định" khi người dùng bật --default.

Yêu cầu:
1. `python -m scripts.77_demo_address "địa chỉ" [--t0 heur|crf] [--default] [--json]` in: span T0 (nhãn, bề mặt), hệ T1 (cu/moi/Lai/khong_ro), tình huống A–D nếu xác định được,
   kết quả T2 theo chiều phù hợp (cũ→mới hoặc mới→cũ) kèm số ứng viên và reason code, và dòng cảnh báo giới hạn. --t0 crf chạy CRF bằng tiến trình con trong runtime CRF;
   nếu checkpoint hoặc runtime thiếu thì thoát với mã và thông báo rõ, KHÔNG âm thầm đổi sang heur. Mặc định heur.
2. Suy luận chỉ nhận chuỗi văn bản; không đọc gold hay metadata.
3. Bốn ví dụ trong README (22) lấy từ dữ liệu thật (Data 06/07), đủ bốn tình huống A–D, kèm đầu ra thật của lệnh; không bịa đầu ra; ghi rõ ví dụ lấy từ dòng nào.
4. Ngoài phạm vi: T3, API, giao diện web, Docker, neural. README nêu giới hạn (khóa theo tên phường, không dùng hình học, gazetteer hai bản chụp 30/06–01/07/2025, mã cũ chưa xác minh).
5. Test: hàm thuần của src/demo/pipeline.py (định dạng, cờ AMBIGUOUS, không chọn im lặng, từ chối khi crf thiếu), một test đầu cuối HEUR-JW trên hai ví dụ thật.
   Không import torch/pycrfsuite ở mức module.

XONG KHI: lệnh chạy được trên máy, test PASS, README ngắn có bốn ví dụ với đầu ra thật, bộ test cũ không đổi.
```

---

## G2-7a — Kiểm 298 dòng OSM "tên phường mới không nhận ra" (Sonnet 5.5 high; mở sau G2-2 hoặc G3-3)

```text
NHIỆM VỤ: phân loại 298 dòng của data/processed/osm/osm_real_bidirectional_pairs.csv bị loại với lý do "tên không thuộc đơn vị mới" (NEW_TARGET_UNRESOLVED), theo báo cáo G2-6
(docs/sprints/sprint_04/19_data_feasibility_g2_6.md §2; data/processed/evaluation/sprint04/data_feasibility_20261016_v3/osm_row_audit.csv). Trả lời: bao nhiêu dòng là
(i) thiếu alias có thể kiểm chứng, (ii) nhãn OSM không phải đơn vị hành chính mới (tên đường/khu phố nhập nhầm), (iii) đơn vị hợp lệ nhưng bảng nguồn thiếu, (iv) chưa phân loại được;
và với mỗi nhóm có làm E2 chạy được không.
Chỉ ĐỀ XUẤT alias; KHÔNG sửa src/data/administrative_alias.py, KHÔNG sửa dữ liệu nguồn, KHÔNG dựng cặp mới (AGENTS.md mục 6: không tự sinh alias hoặc cạnh hành chính chưa có trong CSV nguồn).

File bạn sở hữu: scripts/78_audit_unresolved_new_wards.py, tests/test_unresolved_new_wards.py, data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1/,
docs/sprints/sprint_04/23_unresolved_new_wards.md.
Ví dụ cần xem: Thành phố Hồ Chí Minh|Quận 3|Phường Võ Thị Sáu (114 dòng, 99 bị loại), Long Hồ|Hòa Phú|Phú Hưng, Hà Nội|Hoàng Mai|Giáp Bát. Tái lập 298 và 667/1.631 trước khi làm.
XONG KHI: bảng phân loại có số dòng/đơn vị, danh sách alias đề xuất (không áp dụng), kết luận E2 là RUNNABLE_AFTER_ALIAS hoặc NEEDS_NEW_SOURCE kèm số đơn vị ≥ 2 đích hợp lệ nếu áp alias đề xuất
(ghi rõ là ước lượng), test PASS.
```
