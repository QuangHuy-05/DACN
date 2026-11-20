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
| [07](prompts/07_agent_prompts_group1.md), [07b](prompts/07b_reviewer_prompt_group1.md) | Prompt agent hiện thực và agent review Nhóm 1 (Khối chung dùng lại cho Nhóm 2–3). | Hiện hành |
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
| [17](prompts/17_agent_prompts_group2_group3.md), [17b](prompts/17b_reviewer_prompt_group2_group3.md) | Prompt agent hiện thực (G2-6, G3-2) và prompt review Nhóm 2–3. | Đã dùng |
| [17c](prompts/17c_agent_prompts_batch2.md) | Prompt đợt 2: G2-2, G3-3, G2-7a. | Đã dùng |
| [17d](prompts/17d_agent_prompt_g3_1.md) | Prompt G3-1 phần 1: chương kết quả LaTeX. | Đã dùng |
| [17e](prompts/17e_agent_prompts_batch3.md) | Prompt đợt 3: G2-2b, G2-5a, G2-4a; đính chính TB729 có địa chỉ cũ. | Đã dùng |
| [17f](prompts/17f_agent_prompt_g2_3_pilot_package.md) | Prompt G2-3a: gói pilot 19 mẫu. | Đã dùng |
| [17g](prompts/17g_agent_prompt_g2_3b_pilot_qa.md) | Prompt G2-3b: QA export pilot. | Đã dùng |
| [17h](prompts/17h_agent_prompts_improve_batch1.md) | Prompt cải thiện đợt 1: A1 (T1 ngữ cảnh), A3 (Tầng 2 neural). | Đã dùng |
| [17i](prompts/17i_agent_prompts_improve_batch2.md) | Prompt cải thiện đợt 2: A2 (T2 mới→cũ), B1 (chương kết quả phần 2). | Đã dùng |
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
| [35](35_deepparse_zs_results.md) | A5: Deepparse không huấn luyện (DP-ZS-FT); prompt [17k](prompts/17k_agent_prompt_deepparse_zs.md), [review](reviews/review_a5_deepparse_20261102.md). | Xong, review; F1 0,3051 (5 nhãn), 0,2984 (11 nhãn), `POST_HOC_SECONDARY` |
| [36](36_t2_spatial_results.md) | P1: đa giác phường mới từ OSM thô, T2 cũ→mới ORACLE bằng toạ độ; prompt [17m](prompts/17m_agent_prompt_spatial_t2.md), [review](reviews/review_p1_spatial_20261102.md). | Xong, review; khớp 599/600 và 21/21 nhưng là độ khớp nội bộ OSM, "một phần" chưa giải quyết |
| [38](38_intra_annotator_results.md) | Độ ổn định của một người gán, vòng 1 so với vòng 2 (30 mẫu). | F1 trùng span 0,835 [0,761; 0,902], T1 Kappa 0,891; Kappa token chưa đo được (2 span cắt giữa từ) |
| [40](40_t1_abstain_results.md) | A6: T1-PIPE từ chối khi tên trùng hai hệ; prompt [17o](prompts/17o_agent_prompts_a6_a7.md). | Cải thiện theo tiêu chí trên dữ liệu sinh; test thật: mất 11 câu đúng, tránh 1 lỗi; không dùng làm mặc định |
| [41](41_t2_reverse_v2_results.md) | A7: T2 mới→cũ chọn ngoài fold, dải số nhà, margin; prompt [17o](prompts/17o_agent_prompts_a6_a7.md). | NEGATIVE_RESULT: không hệ nào hơn ABSTAIN (24 lỗi im lặng) |
| [42](42_t2_geo_reverse_results.md) | A8: T2 mới→cũ bằng hình học đường và crosswalk building; prompt [17p](prompts/17p_agent_prompt_a8_geo_reverse.md). | v1, v2 dừng ở cổng (OSM thiếu đa giác phường cũ); v3 với GADM 4.1: INDEX+GEOM độ phủ 0,433 → 0,630 với cùng 24 lỗi im lặng (IMPROVED ở L2, L1) |
| [43](43_research_t2_new_to_old.md) | Research hướng cải thiện T2 mới→cũ (12 nhóm nguồn). | Hai hướng ưu tiên đã thử ở A8; cần nguồn ranh giới cũ ngoài OSM |
| [44](44_t2_geo_combo_results.md) | A12: T2 mới→cũ kết hợp lớp bằng chứng và đầu lọc; prompt [17q](prompts/17q_agent_prompt_a12_layer_combination.md). | Kết quả âm: CONSENSUS 275 / 8 lỗi, VOTE 404 / 24, CI cụm chạm 0; POINT và HN không sửa lỗi nào trong 24 lỗi |
| [45](45_t2_hn_axis_results.md) | A13: trục đường cho đường đôi/nhánh rẽ để lớp HN chạy; HN-VETO, HN-OVERRIDE. | Kết quả âm: HN qua cổng 37 → 47 dòng, không mâu thuẫn INDEX+GEOM ở dòng nào; HN-OVERRIDE 390 / 24, CI chạm 0 |
| [46](46_t2_tb729_external_results.md) | A14: hệ T2 mới→cũ đóng băng trên Data 07, chấm trên bảng trụ sở TB729 (đáp án không từ OSM); mục 3a kiểm đáp án, mục 3b phụ lục hậu nghiệm A14b. | LEN-SHARE không chuyển giao; độ chính xác khi trả lời 0,83–0,93 (Data 07: 0,94–0,98) trên 41 dòng được trả lời, 6 dòng sai chung; đáp án 41/41 đúng khi người kiểm; độ phủ 14–20% |
| [47](47_research_t2_external_plan.md) | Research và kế hoạch sau A13, A14: chẩn đoán, nguồn đáp án ngoài mới (thông báo đổi địa chỉ chi nhánh ngân hàng), lớp thôn → xã cũ. | P0 xong (kiểm đáp án, A14b); P1–P3 chờ chủ dự án cho phép nguồn |
| [48](48_a15_bank_external_declaration.md) | A15: khai báo trước chấm bộ kiểm tra ngoài thứ hai (phụ lục đổi địa chỉ chi nhánh Techcombank, VIB), hệ đóng băng từ A14; Sửa đổi 1 (08/11) thêm hệ A17 và kiểm bổ sung. | Khai báo; đã chấm (49) |
| [49](49_a15_bank_external_results.md) | A15: kết quả trên 331 dòng, 194 phường, nhiều tỉnh; đáp án người kiểm 152/152 đúng. | Không phân biệt được với Data 07, mọi hệ `UNDERPOWERED`; LEN-SHARE có chuyển giao (bác H-A15-1); GEOM 43/43; VOTE-AXIS+B1 111/101/10 (độ phủ 0,335); DEFAULT-MAIN 0,351 cho thấy Data 07 lệch phân bố |
| [17r](prompts/17r_agent_prompt_research_t2_layers.md) | Prompt cho agent research các lớp bằng chứng T2 mới→cũ. | Đã dùng cho báo cáo 50 |
| [50](50_research_t2_new_to_old_layers.md) | Research (agent): lớp bằng chứng và 5 phương án kết hợp M1–M8. | PA1–PA5; được đánh giá ở 51 |
| [51](51_t2_new_to_old_model_proposal.md) | Đánh giá báo cáo 50 và đề xuất kiến trúc T2-REV-POS (khối bằng chứng + vị trí + từ chối). | Đề xuất; lớp chẵn/lẻ bị bác ở 52 |
| [52](52_a16_parity_side_results.md) | A16: lớp chẵn/lẻ → bên đường (P2), tên đơn vị cũ trong chuỗi (B1), đếm GADM 7a. | P2 kết quả âm; B1 +14/14 TB729 (người kiểm 14/14) |
| [53](53_t2_new_to_old_rerun_synthesis.md) | Chạy lại toàn bộ pipeline mới→cũ, dữ liệu dùng, phân rã nguyên nhân (dữ liệu hay pipeline), hướng cải thiện. | Mọi số 09–52 tái lập; kết quả thấp chủ yếu do dữ liệu (thiếu vị trí cấp nhà, địa chỉ không đường, OSM thưa) |
| [54](54_a17_pipeline_fixes_results.md) | A17: sửa pipeline (khôi phục GADM bỏ loại đơn vị, chuẩn hoá tên đường, ngõ, B1). | GADM +280 khoá, Data 07 hình học 513 → 592, INDEX+GEOM +14 đúng 0 lỗi mới; 24 lỗi giữ nguyên |
| [55](55_research_t2_coverage_priority.md) | Research hướng ưu tiên độ phủ T2 mới→cũ: phân rã từ chối trên A15, 6 hướng H1–H6. | Đề xuất A18 (đổi mục tiêu chọn, trả lời dạng tập, đa giác mới bằng phép hợp) và A19 (đa giác cũ sau sắp xếp 2023–2025, POI Overture; cần phép) |
| [56](56_a18_coverage_results.md) | A18: ưu tiên độ phủ (H3 mục tiêu chọn rủi ro ≤ 10%, H4 trả lời dạng tập 2–3 phường, H2 hợp đa giác phường mới). | Tập chứa đáp án gần như 100% (kích thước 2,4–2,7); A15 độ phủ thông tin VOTE-AXIS+B1 0,335 → 0,480; H3 tăng mạnh trên Data 07 nhưng tập trung ở cụm `00004`; tập phát triển, cần tập ngoài mới |
| [57](57_a19_bank2_external_declaration.md) | A19: khai báo trước chấm bộ kiểm tra ngoài thứ ba (phụ lục đổi địa chỉ VietinBank + Sacombank, 50 trang ngẫu nhiên / 612 dòng) để chấm A18 một lần; Sửa đổi 1 (08/11) thêm `tone_variants` cho tỉnh mới. | Xong; người kiểm 266/266 đúng; kết quả ở [58](58_a19_bank2_external_results.md) |
| [58](58_a19_bank2_external_results.md) | A19: chấm A18 một lần trên 536 dòng / 365 cụm (VietinBank + Sacombank). | H-A19-1 đạt (VOTE-AXIS+B1 0,920 [0,865; 0,965]); H-A19-2 đạt (tập 77/77); H-A19-3 không đạt (độ phủ thông tin 0,401); H-A19-4 không phân biệt, thiếu mẫu; B1 sai 5/12 trên tên khu đô thị/KCN; A19 thành tập phát triển |
| [59](59_a20_b1_project_guard.md) | A20: luật loại tên khu đô thị/KCN/dự án cho B1 (B1-BLOCK, B1-SETTLE), chẩn đoán trên TB729, A15, A19 (tập phát triển). | Không đạt tiêu chí tự đặt: B1-BLOCK bỏ 6/6 lỗi B1 nhưng mất 14/30 câu đúng (tên dự án đúng phường cùng tên 70%); B1 trên tên không phải dự án 16/16; B1-SETTLE gần như không trả lời |
| [60](60_t2_new_to_old_review_research_plan.md) | Tổng hợp T2 mới → cũ (WP1–A20), chẩn đoán theo dòng trên A19, research R1–R6, kế hoạch X0–X8 và kiểm tra cuối trên 74 trang dự trữ. | Kế hoạch, chờ chủ dự án duyệt; thiếu đa giác cũ 20%, không có đường 25%, đường qua ≥ 2 phường 17%; lỗi chỉ mục dồn vào câu không có hình học xác nhận |
| [61](61_a21_dev_pooled_declaration.md) | A21: khai báo chọn tham số trên tập phát triển gộp (X0) và X1–X5 không tải. | Khai báo trước khi đánh giá |
| [62](62_a21_dev_pooled_results.md) | A21: kết quả X0–X5 trên TB729 + A15 + A19 (1.055 dòng, ngoài fold theo cụm). | X0 không đổi hệ chính; X1 lớp vị trí OSM 45/50 đúng, B1-BLOCK + vị trí trội B1 gốc (+19 đúng, −1 lỗi); X2 không đạt; X3b đạt; X5 rất nhỏ; kết hợp: độ phủ thông tin gộp 0,417 → 0,461 (A19 0,433) |
| [63](63_a22_x6_old_polygons.md) | A22 (X6): đa giác phường cũ mốc 2025 còn thiếu trong GADM: khớp tên chuẩn hoá + ghép 32 phường TP.HCM theo NQ 1278/1111; khai báo và kết quả. | Đạt (tập phát triển): khoá có đa giác 8.294 → 9.158; dòng bị chặn vì thiếu đa giác 272 → 56; hệ đề xuất 321/296/25 → 394/362/32, độ phủ thông tin gộp 0,437 → 0,559 (A15 0,68; A19 0,53); không câu cũ nào đổi; 7/8 lỗi mới ở đa giác khớp tên |
| [64](64_a23_x6b_more_resolutions.md) | A23 (X6b): thêm nghị quyết Hà Nội (NQ 1286/NQ-UBTVQH15), đánh dấu đơn vị điều chỉnh một phần, mở rộng luật khớp tên, so v6 và v6s trên tập phát triển gộp. | Xong: lớp 2 có 74 trường hợp nhập toàn bộ (cả 74 dựng được), 27 đơn vị điều chỉnh một phần bị loại; v6 (392/362/30, độ phủ thông tin 0,563) hơn v6s (367/339/28, độ phủ 0,524) +23 câu đúng; chọn **v6** cho A24 |
| [65](65_a24_final_reserve_declaration.md) | A24: khai báo trước kiểm tra cuối T2 mới → cũ trên toàn bộ 74 trang dự trữ (46 V + 28 S = 972 dòng thô); hệ chính trên đa giác v6. | Đã chép 74 trang, đóng băng tham số, xuất gói kiểm mù; Sửa đổi 1 (mục 7: tập 1 phường, xử lý dòng SAI) duyệt trước kiểm mù; kiểm mù 600/600 đúng (xác nhận sơ bộ); kết quả ở [66](66_a24_final_reserve_results.md) |
| [66](66_a24_final_reserve_results.md) | A24: chấm một lần trên 875 dòng / 533 cụm của 74 trang dự trữ (run `t2_a24_final_reserve_20261110_v2`; `_v1` có CI của C2 vượt 1, đã sửa). | Đạt C1–C5: PRIMARY 292/264/28, độ chính xác 0,904 [0,869; 0,936]; tập ≥ 2 phường 175/181 = 0,967 [0,938; 0,990]; độ phủ thông tin 0,569; so REF-A18 +128 dòng có thông tin (p < 0,0001), +48 đúng, +4 lỗi; cùng nguồn với A19, quần thể đô thị; A24 thành tập phát triển |
| [67](67_t2_technique_review_vietnamese_fit.md) | Rà soát kỹ thuật T2 hai chiều, độ phù hợp tiếng Việt và quy định (một phiên, chỉ đọc); đề xuất P-NEW-1…6. | Tài liệu tham khảo; một số số không có nguồn, xem đối chiếu ở [69](69_t2_next_round_plan.md) |
| [67b](67b_t2_technique_review_vietnamese_fit_independent.md) | Rà soát độc lập cùng chủ đề (prompt [67p](prompts/67p_agent_prompt_t2_technique_review.md)); đề xuất N1…N9. | Tài liệu tham khảo cho kế hoạch [69](69_t2_next_round_plan.md) |
| [68p](prompts/68p_handoff_prompt_next_session.md) | Prompt bàn giao phiên cũ. | Đã được thay bằng prompt điều phối ngày 12/11/2026 |
| [69](69_t2_next_round_plan.md) | Kế hoạch vòng sau cho T2 mới → cũ: đối chiếu 67/67b (kiểm số với báo cáo gốc), gói B0–B5, cổng đếm, tiêu chí khai báo trước, tập phát triển gộp 1.930 dòng, tập kiểm tra ngoài mới C1. | B0, B1 duyệt (quyết định 20); cả bốn đề xuất sau A24 duyệt 15/11 (quyết định 21); Phụ lục A: hướng N10 (cặp đã kiểm làm điểm neo), cả hai cổng trượt ([72](72_a24_row_diagnosis.md)) |
| [70](70_b0_dev_pooled_v2.md) | B0: dump A24 (v6, v4), kiểm tái lập, tập phát triển gộp 4 bộ, ba thước đo bổ sung (prompt [70p](prompts/70p_agent_prompt_b0_b1_sol.md), Codex, lần chạy 4–5). | Tái lập khớp hoàn toàn báo cáo 66 (0 dòng lệch); tập gộp 1.930 dòng / 795 cụm; trên câu đơn A24, hệ đúng mà DEFAULT-MAIN sai 157/292; tầng không đường độ phủ 37/240 |
| [71](71_b1_lane_anchor_gate.md) | B1: cổng đếm không nhãn mốc ngõ/hẻm (Điều 7 TT 08/2024/TT-BXD). | `GATE_PASS`: 170 dòng kẹp hai phía; trần cho B3 97 dòng cùng đa giác cũ (64 cụm), 75 khi khoảng số ≤ 100, 57 khi ≤ 50 |
| [72](72_a24_row_diagnosis.md) | Chẩn đoán từng dòng A24 (hậu nghiệm), A19 cùng định nghĩa; cổng N10a, N10b. | 377/875 dòng không thông tin: không tên đường 203, thiếu đa giác cũ 50, không hình học 38, đường ngoài phường mới 39, khác 47; N10a 16 dòng, N10b 29 dòng, cả hai < 30: `GATE_FAIL` |
| [73p](prompts/73p_brief_n1_calibrated_risk.md) | Đề bài nghiên cứu kép thiết kế N1 (điểm rủi ro hiệu chỉnh + tập conformal); báo cáo [73a](73a_n1_design_opus.md) (Opus), [73b](73b_n1_design_gemini.md) (Gemini), phản biện [73c](73c_critique_opus_on_gemini.md). | Tổng hợp ở [73](73_n1_design_synthesis.md), phản biện ngược [73d](73d_critique_gemini_on_opus.md): hai phiên hội tụ, so PRIMARY+S1 dự báo +8 đến +9 câu đúng (xác suất đạt +15 khoảng 20–25%); chỉ chạy cổng G1–G6 trước |
| [74](74_c1_rural_external_declaration.md) | Khai báo trước giai đoạn 0 (nháp) tập kiểm tra ngoài mới C1 có địa chỉ nông thôn: thông báo trụ sở xã và phụ lục ngân hàng chưa dùng. | Duyệt 15/11 (quyết định 22); dò nguồn ở [74a](74a_c1_source_scouting.md) (prompt [74p](prompts/74p_agent_prompt_c1_scouting.md)): thông báo trụ sở xã không có cột địa chỉ cũ; chỉ Vietcombank đạt (khoảng 448 dòng thô) |
| [75](75_b3_lane_bracket_declaration.md) | B3: khai báo trước mốc ngõ/hẻm và luật kẹp giữa (prompt [75p](prompts/75p_agent_prompt_b3.md)); mục 8 Sửa đổi 1 ghi 4 lệch đặc tả trước chấm. | Kết quả ở [76](76_b3_lane_bracket_results.md) |
| [76](76_b3_lane_bracket_results.md) | B3: chấm trên tập phát triển gộp 1.930 dòng. | `NEGATIVE`: 67 câu mới, 56 đúng (0,836 [0,747; 0,921] < 0,90); B3+S1 so PRIMARY+S1 +53 đúng / +11 lỗi; 11/11 lỗi từ cặp hai mốc ngõ (hậu nghiệm); không vào hệ cho C1 |
| [77](77_n1_gates.md) | Cổng khả thi N1 G1–G6 (prompt [77p](prompts/77p_agent_prompt_n1_gates.md)). | G1, G2, G4, G5, G6 qua; **G3 trượt** (top-1 trong tập PRIMARY: 2/6, 5/15, 12/20): bỏ nhánh câu đơn mới, chỉ còn nhánh tập + hiệu chỉnh |
| [74q](prompts/74q_agent_prompt_c1_vcb_transcription.md) | Prompt chép bản đọc ảnh phụ lục Vietcombank cho C1. | Đã chép 670 dòng thô; số đếm ở [78](78_c1_vcb_label_free.md) |
| [78](78_c1_vcb_label_free.md) | C1 Vietcombank: đếm không nhãn bước (1) của [74 mục 9](74_c1_rural_external_declaration.md) (prompt [78p](prompts/78p_agent_prompt_c1_answers_goldcheck.md)). | 670 dòng thô, 659 khớp bảng, bộ chính tối đa 657; tầng xã 197/657 = 29,98% (< 40%) |
| [79](79_c1_vcb_external_results.md) | C1 Vietcombank: chấm PRIMARY một lần trên 546 dòng / 408 cụm (prompt [79p](prompts/79p_agent_prompt_c1_score.md)). | C1, C3, C4, C5 PASS; C2 FAIL (tập ≥ 2 chứa đáp án 96/103 = 0,932 [0,880; 0,978]); PRIMARY 187/170/17, độ phủ thông tin 0,551; kiểm mù là xác nhận sơ bộ |
| [80](80_primary_review_gemini.md) | Rà soát cấu trúc hệ PRIMARY: điểm yếu và hướng cải thiện (phiên Gemini, chỉ đọc tài liệu). | Tài liệu tham khảo; 7 hướng chưa chạy |
| [81](81_a1_a4_declaration.md) | Khai báo trước gói A1–A4 (A2 khôi phục khớp tên đường, A4 mốc ngõ, A3 quét đường ẩn/POI, A1 hạ cấp câu đơn; prompt [81p](prompts/81p_agent_prompt_a1_a4.md)). | Khai báo trước khi chấm; kết quả ở [82](82_a1_a4_results.md) |
| [82](82_a1_a4_results.md) | Kết quả gói A1–A4 trên năm bộ phát triển (2.476 dòng). | A2, A4, A3, A1 đều NEGATIVE; PRIMARY-v2 = PRIMARY+S1 (932/853/79); A3 câu đơn mới 57/71; A1 hạ cấp 158, tập trúng 150/158 (< 0,95) |
| [83](83_sprint4_final_summary_for_slides.md) | Tổng kết Sprint 4 cho slide báo cáo cuối Sprint (so với Sprint 3); thư mục `presentation_v2/` chứa bản trình chiếu. | Tài liệu tổng hợp |
| [84p](prompts/84p_handoff_t2_next_session.md) | Prompt bàn giao cho phiên T2 kế tiếp. | Tài liệu vận hành |
| [39](39_track_qa.md) | A3: bộ QA export track, đọc `khac_type`; prompt [17n](prompts/17n_agent_prompt_track_qa.md). | Xong, review của điều phối; chờ export track đầu tiên |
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
