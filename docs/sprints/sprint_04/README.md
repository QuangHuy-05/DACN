# Sprint 4

**Hiện hành — 21/10/2026:** Nhóm 1 (lấp khoảng trống khoa học) xong 15/10. Nhóm 2 (dữ liệu) đang gán: pilot 19 mẫu đã gán 20/10, vòng 1 gán lặp 30 mẫu bắt đầu 20/10, track địa chỉ cơ quan 516 mẫu đang gán đến 16/11 theo [Amendment A3](18_amendment_a3_schedule_shift.md) và [quyết định của chủ dự án](24_owner_decisions_20261015.md). Nhóm 3 (đóng sản phẩm) có chương kết quả LaTeX (`docs/report/`), đặc tả T3 và demo. Các gói cải thiện A1–A3 đã chạy và review. Phạm vi: chỉ dùng nội bộ trường; repo GitHub công khai nên dữ liệu nguồn và gói gán nhãn chỉ nằm trong `data/interim/` (gitignored).

Đọc [Protocol Sprint 4 v1](02_s4_protocol_v1.md) trước triển khai. IAA giữa hai người là `NOT_MEASURED`; kiểm tra thay thế là gán lặp thủ công của cùng người sau ít nhất 7 ngày, báo **intra-annotator** riêng.

## Mục tiêu

Tăng độ tin cậy của benchmark T0/T1 và xác định mức ổn định của các mô hình đã có kết quả trong Sprint 3. Sprint 4 giữ nguyên các release và kết quả Sprint 3 đã khóa; dữ liệu mới (nếu được thu thập và duyệt) phải phát hành thành phiên bản mới.

## Mục lục tài liệu

Mỗi báo cáo gói có bản review độc lập tương ứng trong [reviews/](reviews/) (review WP1 do phiên điều phối làm ngày 13/10, ghi lại thành file 15/10). Run nằm ở `data/processed/evaluation/sprint04/` (mỗi run một `run_manifest.json`); dữ liệu nguồn và gán nhãn ở `data/interim/annotation/sprint04/`.

### Khung, protocol và kế hoạch

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [01](01_sprint4_two_person_plan.md) | Kế hoạch Sprint 4 ban đầu cho hai người. | Tham khảo; giả định hai người/IAA đã bị protocol v1 thay |
| [02](02_s4_protocol_v1.md) | Protocol Sprint 4 v1: support, source register, gán lặp, split/holdout, Kaggle, lịch, nghiệm thu. | Hiện hành, bổ sung bởi A1–A3 |
| [03](03_execution_plan_before_20261019.md) | Kế hoạch đóng sprint trước 19/10. | Lịch đã bị A3 thay |
| [04](04_step1_decision_and_protocol_amendment.md) | Bước 1: phạm vi, quyền nguồn (decision log v2) và Amendment A1. | Hiện hành (ngày tháng của A1 thay bởi A3) |
| [05](05_project_review_and_remaining_tasks.md) | Rà soát toàn dự án, phản biện và việc còn lại. | Tham khảo |
| [06](06_group1_science_gap_plan.md) | Kế hoạch chi tiết Nhóm 1; mục 7 là lịch điều phối. | Xong |
| [07](07_agent_prompts_group1.md), [07b](07b_reviewer_prompt_group1.md) | Prompt agent hiện thực và agent review Nhóm 1 (Khối chung dùng lại cho Nhóm 2–3). | Hiện hành |
| [08](08_amendment_a2_group1_scope.md) | Amendment A2: đưa T2 baseline, thống kê hậu nghiệm và đa seed vào Nhóm 1. | Đã duyệt |

### Nhóm 1 — lấp khoảng trống khoa học (13–15/10/2026)

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [09](09_t2_baseline_results.md) | WP1: T2 baseline hai chiều, E2, E3. | Xong, review |
| [10](10_t1_h5_results.md) | WP2/WP2b: T1 và bảng H5 (mục 11: checkpoint huấn luyện lại cục bộ). | Xong, review; H5 NOT_SUPPORTED |
| [11](11_reliability_results.md) | WP3a: CI và kiểm định ghép cặp; WP3b: ba seed cục bộ. | Xong, review |
| [12](12_cpu_hypothesis_results.md) | WP4: H3, E1, H2, H4 Tầng 1 (CPU). | Xong, review; Tầng 2 bổ sung ở 32 |
| [13](13_constraint_ablation_and_h1.md) | WP5: ablation ràng buộc giải mã và tuyên bố về H1. | Xong, review; H1 NOT_TESTABLE |
| [14](14_group1_summary.md) | WP6: bảng giả thuyết, bảng T0/T1/T2, giới hạn, phần còn thiếu. | Xong, review |

### Nhóm 2–3 — kế hoạch, prompt và quyết định

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [15](15_group2_group3_plan.md) | Kế hoạch Nhóm 2 (dữ liệu) và Nhóm 3 (đóng sản phẩm). | Hiện hành |
| [16](16_orchestrator_kickoff_group2_group3.md) | Prompt khởi động phiên điều phối Nhóm 2–3. | Đã dùng |
| [17](17_agent_prompts_group2_group3.md), [17b](17b_reviewer_prompt_group2_group3.md) | Prompt agent hiện thực (G2-6, G3-2) và prompt review Nhóm 2–3. | Đã dùng |
| [17c](17c_agent_prompts_batch2.md) | Prompt đợt 2: G2-2, G3-3, G2-7a. | Đã dùng |
| [17d](17d_agent_prompt_g3_1.md) | Prompt G3-1 phần 1: chương kết quả LaTeX. | Đã dùng |
| [17e](17e_agent_prompts_batch3.md) | Prompt đợt 3: G2-2b, G2-5a, G2-4a; đính chính TB729 có địa chỉ cũ. | Đã dùng |
| [17f](17f_agent_prompt_g2_3_pilot_package.md) | Prompt G2-3a: gói pilot 19 mẫu. | Đã dùng |
| [17g](17g_agent_prompt_g2_3b_pilot_qa.md) | Prompt G2-3b: QA export pilot. | Đã dùng |
| [17h](17h_agent_prompts_improve_batch1.md) | Prompt cải thiện đợt 1: A1 (T1 ngữ cảnh), A3 (Tầng 2 neural). | Đã dùng |
| [17i](17i_agent_prompts_improve_batch2.md) | Prompt cải thiện đợt 2: A2 (T2 mới→cũ), B1 (chương kết quả phần 2). | Đã dùng |
| [18](18_amendment_a3_schedule_shift.md) | Amendment A3: dời lịch dữ liệu sang 16/11, giữ mọi cổng. | Đã duyệt 15/10; đính chính sau duyệt 21/10 ở cuối file |
| [24](24_owner_decisions_20261015.md) | Quyết định của chủ dự án: phạm vi nội bộ, kết quả âm, Deepparse, VQA/E4, pilot, gán lặp, `khac_type`, ngân sách track. | Hiện hành (cập nhật đến 20/10) |

### Nhóm 2 — dữ liệu và gán nhãn

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [19](19_data_feasibility_g2_6.md) | G2-6: khả thi dữ liệu cho E2, T2 loại A/C, nhãn mốc và `Lai` người viết. | PASS; kết quả âm (E2 NEEDS_NEW_SOURCE, T2 A NOT_FEASIBLE, C NEEDS_NEW_SOURCE) |
| [21](21_tb243_extraction.md) | G2-2: trích Phụ lục II TB243 (TP.HCM), 161 đơn vị / 165 dòng. | PASS; 6 xã vắng trong PDF chưa đối chiếu bản gốc |
| [23](23_unresolved_new_wards.md) | G2-7a: kiểm 298 dòng OSM tên phường mới không nhận ra; 9 alias chỉ đề xuất. | PASS; E2 vẫn NEEDS_NEW_SOURCE |
| [25](25_tb729_transcription.md) | G2-2b: chép bằng đọc ảnh bảng TB729 (Hà Nội), 126/126 đơn vị, 199 dòng. | PASS; cần người đối chiếu ảnh |
| [26](26_intra_annotator_scorer.md) | G2-5a: bộ chấm intra-annotator (exact-span, Kappa token, T1, cổng 168 giờ). | Mã xong; số đo chờ vòng 2 |
| [27](27_candidate_pool.md) | G2-4a: site/document group, kiểm trùng, pool 562 mẫu, tập gán lặp 30, thứ tự track 516. | PASS; quyết định kiểm trùng chờ chủ dự án duyệt |
| [28](28_pilot_package_and_howto.md) | G2-3a: gói pilot 19 mẫu cho Label Studio và hướng dẫn gán. | Đã dùng (pilot gán 20/10) |
| [29](29_pilot_results.md) | G2-3b: QA export pilot, phút/mẫu, kịch bản cỡ track, ca khó. | QA PASS (0 lỗi toàn vẹn); ca khó đã chốt vào guideline |
| [30](30_guideline_s4_v1.md) | Guideline `s4-span-v1`. | Đã khóa 20/10; thay bởi v2 |
| [30b](30b_guideline_s4_v2.md) | Guideline `s4-span-v2`: `address_system` được để trống khi quá mơ hồ (kèm cờ và lý do). | Đã khóa 20/10; dùng cho vòng gán lặp |
| [30c](30c_guideline_s4_v3.md) | Guideline `s4-span-v3`: thêm `khac_type` cho `Khac`, vùng đặc biệt. | Đã khóa 20/10; dùng cho track |

### Nhóm 3 — đóng sản phẩm

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [20](20_t3_specification.md) | G3-2: đặc tả T3 đối sánh hai địa chỉ qua ranh giới 01/07/2025. | Xong, review; chỉ đặc tả, hiện thực dành cho ĐATN |
| [22](22_demo_readme.md) | G3-3: demo CLI địa chỉ → T0 → T1 → T2 trên CPU. | Xong, review |
| [`docs/report/`](../../report/README.md) | G3-1 + B1: chương "Kết quả thực nghiệm và phân tích" bằng LaTeX, số có nguồn. | Phần 1 và 2 đã review; bản commit 21/10 chưa có kết quả A2 |

### Gói cải thiện kết quả (21/10/2026)

| Tài liệu | Nội dung | Trạng thái |
|---|---|---|
| [31](31_t1_context_results.md) | A1: T1-PIPE-CTX gỡ tên phường trùng hai hệ bằng ngữ cảnh. | NEGATIVE_RESULT (đổi sai 11/11 mẫu cu tên trùng trên test) |
| [32](32_tier2_h3_e1_results.md) | A3: Tầng 2 neural của H3/E1 trên 6 checkpoint `LOCAL_CPU_RETRAINED`. | Xong, review; H3 phủ cả neural, E1 giữ PARTLY_SUPPORTED |
| [33](33_t2_reverse_results.md) | A2: T2 mới→cũ bằng tên đường và từ chối (risk–coverage). | PARTLY_SUPPORTED: lỗi im lặng 554 → 24/600 khi trả lời 43,3%, chỉ trên Data 07 |
| [35](35_deepparse_zs_results.md) | A5: Deepparse không huấn luyện (DP-ZS-FT); prompt [17k](17k_agent_prompt_deepparse_zs.md), [review](reviews/review_a5_deepparse_20261102.md). | Xong, review; F1 0,3051 (5 nhãn), 0,2984 (11 nhãn), `POST_HOC_SECONDARY` |
| [36](36_t2_spatial_results.md) | P1: đa giác phường mới từ OSM thô, T2 cũ→mới ORACLE bằng toạ độ; prompt [17m](17m_agent_prompt_spatial_t2.md), [review](reviews/review_p1_spatial_20261102.md). | Xong, review; khớp 599/600 và 21/21 nhưng là độ khớp nội bộ OSM, "một phần" chưa giải quyết |
| [38](38_intra_annotator_results.md) | Độ ổn định của một người gán, vòng 1 so với vòng 2 (30 mẫu). | F1 trùng span 0,835 [0,761; 0,902], T1 Kappa 0,891; Kappa token chưa đo được (2 span cắt giữa từ) |
| [40](40_t1_abstain_results.md) | A6: T1-PIPE từ chối khi tên trùng hai hệ; prompt [17o](17o_agent_prompts_a6_a7.md). | Cải thiện theo tiêu chí trên dữ liệu sinh; test thật: mất 11 câu đúng, tránh 1 lỗi; không dùng làm mặc định |
| [41](41_t2_reverse_v2_results.md) | A7: T2 mới→cũ chọn ngoài fold, dải số nhà, margin; prompt [17o](17o_agent_prompts_a6_a7.md). | NEGATIVE_RESULT: không hệ nào hơn ABSTAIN (24 lỗi im lặng) |
| [42](42_t2_geo_reverse_results.md) | A8: T2 mới→cũ bằng hình học đường và crosswalk building; prompt [17p](17p_agent_prompt_a8_geo_reverse.md). | v1, v2 dừng ở cổng (OSM thiếu đa giác phường cũ); v3 với GADM 4.1: INDEX+GEOM độ phủ 0,433 → 0,630 với cùng 24 lỗi im lặng (IMPROVED ở L2, L1) |
| [43](43_research_t2_new_to_old.md) | Research hướng cải thiện T2 mới→cũ (12 nhóm nguồn). | Hai hướng ưu tiên đã thử ở A8; cần nguồn ranh giới cũ ngoài OSM |
| [44](44_t2_geo_combo_results.md) | A12: T2 mới→cũ kết hợp lớp bằng chứng và đầu lọc; prompt [17q](17q_agent_prompt_a12_layer_combination.md). | Kết quả âm: CONSENSUS 275 / 8 lỗi, VOTE 404 / 24, CI cụm chạm 0; POINT và HN không sửa lỗi nào trong 24 lỗi |
| [45](45_t2_hn_axis_results.md) | A13: trục đường cho đường đôi/nhánh rẽ để lớp HN chạy; HN-VETO, HN-OVERRIDE. | Kết quả âm: HN qua cổng 37 → 47 dòng, không mâu thuẫn INDEX+GEOM ở dòng nào; HN-OVERRIDE 390 / 24, CI chạm 0 |
| [46](46_t2_tb729_external_results.md) | A14: hệ T2 mới→cũ đóng băng trên Data 07, chấm trên bảng trụ sở TB729 (đáp án không từ OSM); mục 3a kiểm đáp án, mục 3b phụ lục hậu nghiệm A14b. | LEN-SHARE không chuyển giao; độ chính xác khi trả lời 0,83–0,93 (Data 07: 0,94–0,98) trên 41 dòng được trả lời, 6 dòng sai chung; đáp án 41/41 đúng khi người kiểm; độ phủ 14–20% |
| [47](47_research_t2_external_plan.md) | Research và kế hoạch sau A13, A14: chẩn đoán, nguồn đáp án ngoài mới (thông báo đổi địa chỉ chi nhánh ngân hàng), lớp thôn → xã cũ. | P0 xong (kiểm đáp án, A14b); P1–P3 chờ chủ dự án cho phép nguồn |
| [48](48_a15_bank_external_declaration.md) | A15: khai báo trước chấm bộ kiểm tra ngoài thứ hai (phụ lục đổi địa chỉ chi nhánh Techcombank, VIB), hệ đóng băng từ A14. | Khai báo; chưa chấm |
| [39](39_track_qa.md) | A3: bộ QA export track, đọc `khac_type`; prompt [17n](17n_agent_prompt_track_qa.md). | Xong, review của điều phối; chờ export track đầu tiên |
| [37](37_owner_task_guide_20261102.md) | Hướng dẫn từng bước các việc của chủ dự án (vòng 2, track, thu dữ liệu ngoài). | Tài liệu vận hành |

### Khác

- [Cấu hình protocol](../../../configs/annotation/sprint04/protocol_v1.json) và [nguồn ứng viên](../../../configs/annotation/sprint04/source_register_v1.csv).
- [Snapshot Sprint 3 trước/sau nhiệm vụ 1](../../../data/interim/annotation/sprint04/protocol_v1/baseline_snapshot.json) — phạm vi hash được ghi rõ; raw kiểm size/mtime.
- [Tổng kết toàn bộ Sprint 3](../sprint_03/53_sprint3_end_to_end_report_20261005.md) — quy trình, kết quả, khó khăn, giới hạn và khuyến nghị.
- Giới hạn dữ liệu Sprint 4: [docs/data_quality.md](../../data_quality.md).

Amendment A2 đã đưa T2 baseline vào phạm vi: câu cũ "không mở rộng Sprint 4 sang T2, T3, API/RAG" **đã được sửa** (T2 baseline vào phạm vi Nhóm 1 theo Amendment A2, tài liệu 08). T3 chỉ được đặc tả (tài liệu 20, theo đề cương mục 6), không hiện thực; API/RAG và các tác vụ ngoài kế hoạch vẫn ngoài phạm vi.

## Nguyên tắc

- Không sửa corpus, gold, split, Gazetteer, checkpoint, prediction hoặc run đã khóa của Sprint 3.
- Chỉ dùng dev để phát triển/chọn cấu hình; test Sprint 3 là kết quả đã công bố, không dùng lại để tune.
- Mọi dữ liệu Sprint 4 có provenance, nhóm nguồn và split mới; gán nhãn dự đoán hỗ trợ không được tính là gán độc lập.
- Nguồn công khai vẫn phải xác minh phạm vi sử dụng, đặc biệt cloud/redistribution (TB243 giữ PENDING; đồ án chỉ dùng nội bộ trường, [24](24_owner_decisions_20261015.md) mục 1).
- Mục tiêu 200 mẫu/3 seed/18 GPU-giờ là đề xuất kế hoạch, chưa phải số lượng hoặc quota đã xác minh.
- Không mở rộng Sprint 4 sang API/RAG hoặc các tác vụ ngoài kế hoạch đã duyệt. T2 baseline được đưa vào phạm vi cho Nhóm 1 bởi Amendment A2 ([08](08_amendment_a2_group1_scope.md)); T3 chỉ đặc tả.
