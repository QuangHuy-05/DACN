# Chất lượng dữ liệu và giới hạn — 06/10/2026 (cập nhật 15/10/2026: Nhóm 1 Sprint 4; 21/10/2026: Nhóm 2–3 Sprint 4)

## Kết quả Sprint 3

Trạng thái là SPRINT3_PARTIAL_DP_BLOCKED. Bản hiện hành gồm [corpus_v1_release2](../data/processed/annotation/sprint03/corpus_v1_release2/manifest.json) và [test_gold_v1_release2](../data/processed/annotation/sprint03/test_gold_v1_release2/manifest.json): 240 train, 60 dev và 100 test. Test có 446 span T0; T1 có 64 mẫu eligible, 20 null và 16 excluded. Các ngoại lệ T1 giữ theo manifest, toàn bộ T0 được bảo toàn.

T0 test F1: HEUR-JW 0,9112; CRF-INDEP 0,9076; PhoBERT-CRF 0,9843; PROPOSED-DYN 0,9821; ablation không constraint 0,9843. DYN T1 accuracy 0,7188, macro-F1 0,5626, Lai F1 bằng 0 trên support 5. CRF/PhoBERT-CRF chưa triển khai T1. Hai cấu hình Deepparse chưa chạy do điều kiện sử dụng checkpoint chưa được xác minh. Agreement độc lập giữa người gán chưa đo. Cập nhật 02/11/2026: DP-ZS-FT đã chạy hậu nghiệm trên cùng test (F1 0,2984, [báo cáo 35](sprints/sprint_04/35_deepparse_zs_results.md)); số đo gồm cả mapping khóa, DP-FT-FT chưa chạy.

Đa giác phường mới (gói P1, 02/11/2026, [báo cáo 36](sprints/sprint_04/36_t2_spatial_results.md)): dựng từ OSM thô có sẵn, phủ 98,0% đơn vị (Bắc Ninh, Quảng Ninh, Đồng Nai thiếu quan hệ cấp tỉnh nên một phần đơn vị tên trùng không phân giải được). Sai số diện tích so với bảng tham chiếu: trung vị 0,53%, 290 đơn vị lệch quá 10%; với đơn vị có tên trùng giữa các tỉnh, cột diện tích tham chiếu có dấu hiệu bị ghép theo tên nên cổng diện tích không đáng tin. Nhãn Data 07 và đa giác cùng nguồn OSM; độ khớp 599/600 không phải kiểm chứng độc lập.

Bộ kiểm tra nghiệm thu đạt 266 PASS / 8 SKIP / 0 FAIL. Audit cuối xác nhận 2.352 hash được bảo vệ và 4 kiểm tra size/mtime không đổi. Chi tiết nằm trong [kết quả](sprints/sprint_03/49_sprint3_final_results.md), [hướng dẫn tái lập](sprints/sprint_03/50_sprint3_reproduction_and_handoff.md) và [báo cáo tổng kết](sprints/sprint_03/53_sprint3_end_to_end_report_20261005.md).

## Kết quả Nhóm 1 Sprint 4 (15/10/2026)

Nhóm 1 lấp các khoảng trống khoa học theo Amendment A2 ([08](sprints/sprint_04/08_amendment_a2_group1_scope.md)): T2 baseline, T1/H5, khoảng tin cậy và đa seed, H2/H3/E1/H4, ablation ràng buộc. Không có dữ liệu mới và không sửa corpus, gold, split, gazetteer, checkpoint hay prediction của Sprint 3; mọi run mới nằm ở `data/processed/evaluation/sprint04/` (mỗi run một `run_manifest.json`). Bảng giả thuyết H1–H5/E1–E4, bảng T0/T1/T2 hợp nhất, giới hạn và phần còn thiếu nằm ở [báo cáo tổng hợp 14](sprints/sprint_04/14_group1_summary.md); báo cáo theo gói: [09](sprints/sprint_04/09_t2_baseline_results.md) (T2), [10](sprints/sprint_04/10_t1_h5_results.md) (T1, H5), [11](sprints/sprint_04/11_reliability_results.md) (CI, đa seed), [12](sprints/sprint_04/12_cpu_hypothesis_results.md) (H2, H3, E1, H4), [13](sprints/sprint_04/13_constraint_ablation_and_h1.md) (ràng buộc, H1).

Giới hạn dữ liệu mới của các run này, cần đọc cùng mọi số:
- Data 07 (T2) chỉ có B 244 và M 356 (A và C `NOT_EVALUABLE_NO_SUPPORT`), 23 mã phường mới, 49 đơn vị cũ chuẩn hóa, 441/600 ở Hà Nội; mỗi đơn vị cũ chỉ có một đích quan sát và Data 07 được xác minh bằng chính CSV nguồn của gazetteer, nên accuracy tra bảng không nói về độ phủ bảng ngoài Data 07.
- Dữ liệu T1 tổng hợp (train 105 dòng, `t1_synth_eval` 2.195, Data 06 held-out 580) cùng một generator và thuộc stress track; `Lai` của test chỉ có support 5; 870/987 dòng `cu` của `t1_synth_eval` mang khóa `UNRESOLVED`.
- Mọi số trên test Sprint 3 là hậu nghiệm (`POST_HOC_SECONDARY`): test đã bị quan sát. Checkpoint huấn luyện lại trên CPU cục bộ (ba seed) mang nhãn `LOCAL_CPU_RETRAINED` và không trộn với hàng Kaggle seed 42; ba seed là ước lượng thô.
- Track 5 trường là `DEVELOPMENT_TRACK`; nhãn Data 04 là silver từ generator; E4 chưa chạy (VQA HOLD); Tầng 2 neural của H3/E1 `NOT_RUN` (cần ≥ 20 GiB ổ D: trống); H1 `NOT_TESTABLE` vì chưa có adapter.

Bộ kiểm tra hiện tại: 453 test, 445 PASS / 8 SKIP / 0 FAIL (đo ngày 15/10/2026 trong `~/.venv_dacn`; 438 trước WP6 cộng 15 test của `tests/test_group1_summary.py`) (mốc Sprint 3: 266 PASS / 8 SKIP / 0 FAIL).

## Dữ liệu Sprint 4 Nhóm 2–3: track địa chỉ cơ quan (21/10/2026)

Nguồn mới là hai văn bản hành chính có số hiệu (document group riêng), lưu và xử lý chỉ trong `data/interim/annotation/sprint04/` (gitignored, vì repo GitHub đang công khai); tài liệu commit chỉ chứa ID và số đếm, không chứa địa chỉ.

| Nguồn | Quyền (decision log v2 [04](sprints/sprint_04/04_step1_decision_and_protocol_amendment.md) §3; [24](sprints/sprint_04/24_owner_decisions_20261015.md) mục 1, 6) | Ứng viên |
|---|---|---|
| TB729 Hà Nội (`doc_hanoi_tb729`) | local, annotation, cloud, phân phối lại đều APPROVED; chủ dự án xác nhận nguồn 19/10. Theo quyết định phạm vi nội bộ, cloud/phân phối lại **không dùng** | 126/126 đơn vị, 199 dòng ([25](sprints/sprint_04/25_tb729_transcription.md)) |
| TB243 TP.HCM, Phụ lục II (`doc_hcm_tb243`) | local, annotation APPROVED; cloud, phân phối lại PENDING | 161 đơn vị / 165 dòng, không phải 168 ([21](sprints/sprint_04/21_tb243_extraction.md)) |

Pool ứng viên ([27](sprints/sprint_04/27_candidate_pool.md)): 562 mẫu = pilot 14 + tập gán lặp 30 + track 516 + loại trùng nội bộ 2. Mỗi dòng TB729 có khối "(địa chỉ cũ: …)" được tách thành phần mới và phần cũ, cùng site group, nên track có mẫu hệ cũ. Site group bảo thủ theo phường mới: 284 sau nối. Trùng với corpus Sprint 3 (train/dev/test): 0. Mọi quyết định kiểm trùng là luật khai báo trước, chủ dự án chưa duyệt.

Trạng thái gán (một người, chủ dự án): pilot 19 mẫu (TB729 14, QH-KT 5) gán 20/10, QA 0 lỗi toàn vẹn ([29](sprints/sprint_04/29_pilot_results.md)); vòng 1 gán lặp 30 mẫu (15 TB729 + 15 TB243) bắt đầu 20/10 sau khi khóa guideline `s4-span-v1`, vòng 2 sớm nhất khoảng 27/10 (cổng 168 giờ); track 516 mẫu đang gán theo thứ tự ưu tiên đã đóng băng, khoảng 3 giờ/ngày, dừng ở hạn 16/11 ([24](sprints/sprint_04/24_owner_decisions_20261015.md) mục 7–9). Pool, track và tập gán lặp **chưa phải gold đã phát hành**; holdout vẫn `HOLDOUT_NOT_COMMITTED` (quyết định cổng 16/11). IAA giữa hai người `NOT_MEASURED` (một người gán); intra-annotator đang đo, chỉ có số khi vòng 2 xong ([26](sprints/sprint_04/26_intra_annotator_scorer.md)).

Giới hạn:
- TB729 là ảnh scan, không có văn bản OCR dùng được; bản chép do agent đọc ảnh, không phải OCR, và giữ cờ `HUMAN_REVIEW_REQUIRED` tới khi chủ dự án đối chiếu ([25](sprints/sprint_04/25_tb729_transcription.md)). Người gán phải so với ảnh.
- Bản PDF TB243 đã tải chỉ có 162 đơn vị; 6 xã cũ Bà Rịa-Vũng Tàu vắng mặt và **chưa đối chiếu bản gốc** của văn bản.
- Track là địa chỉ trụ sở cơ quan, không phải holdout đại diện; tên luôn ghi "địa chỉ cơ quan" ([18](sprints/sprint_04/18_amendment_a3_schedule_shift.md) mục 3 và đính chính cuối file).
- Tập T1 tổng hợp (lai) và Data 06 cùng một generator: gói A1 cho thấy luật tăng mạnh trên stress track chỉ vì khớp cách generator gán nhãn, nhưng đổi sai 11/11 mẫu cu tên trùng trên test ([31](sprints/sprint_04/31_t1_context_results.md)). Không dùng tập này để kết luận về văn bản thật.
- G2-6 và G2-7a ([19](sprints/sprint_04/19_data_feasibility_g2_6.md), [23](sprints/sprint_04/23_unresolved_new_wards.md)): E2 `NEEDS_NEW_SOURCE`; T2 loại A `NOT_FEASIBLE` (3 cạnh), loại C `NEEDS_NEW_SOURCE` (132 cạnh, 0 quan sát); nhãn MocDinhVi/HuongDi/ToaNha-CanHo và `Lai` do người viết chưa có nguồn đã duyệt. 9 alias do G2-7a đề xuất chưa áp dụng.
- Không mở CSV nguồn hành chính hay CSV ứng viên bằng Excel (mất số 0 đầu mã phường).
- Cập nhật cho mục Nhóm 1 ở trên: Tầng 2 neural của H3/E1 đã chạy ngày 21/10 trên 6 checkpoint `LOCAL_CPU_RETRAINED` (hậu nghiệm, [32](sprints/sprint_04/32_tier2_h3_e1_results.md)); ghi chú `NOT_RUN` ở mục đó là mốc 15/10.

## Benchmark và nguồn dữ liệu

- Data 01–04 và 06–07 là các benchmark công khai/OSM hoặc dữ liệu tổng hợp có thể truy nguyên; Data 02 giữ ground truth trong các cột metadata và baseline chỉ nhận ChuoiDiaChi.
- Data 05 chưa phát hành vì thiếu nguồn mốc/hướng đã xác minh. Địa chỉ Viet-Receipt-VQA chỉ dùng cho hồ sơ nhiễu và đang HOLD; không thay thế benchmark có ground truth.
- Không dùng địa chỉ khách hàng thật. data/raw/ và third_party/ là nguồn gốc, không sửa trực tiếp.
- Bộ chuẩn hành chính là bảng nguồn chính cho cạnh cũ → mới. Cặp quan sát OSM cần giữ tag gốc, alias có audit và quan hệ Nguon.
- T2 baseline đã thực thi ở Nhóm 1 Sprint 4 (mốc 05/10 của Sprint 3 ghi "T2 chưa thực thi"; xem mục Kết quả Nhóm 1). Gazetteer s3_v4_nso_dual_snapshot_release2 có 14.149 entity, 10.597 cạnh xã nguyên tử, 187 alias audit và 5 chuyển đổi phi nguyên tử; mã cũ vẫn partial do còn unresolved và giới hạn điều khoản nguồn. Xem [manifest](../data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2/manifest.json).

## Quy tắc phát hành

Giữ encoding UTF-8-sig cho CSV benchmark, seed cố định và manifest/hash cho từng phát hành. Không ghi đè split/gold đã phát hành; không nâng candidate thành verified khi thiếu nguồn chính xác. Kết quả track 5 trường là development/compatibility, không phải T0/T1 test.