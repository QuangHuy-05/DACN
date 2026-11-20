# Prompt cải thiện kết quả, đợt 1: A1 (T1 gỡ tên trùng) và A3 (Tầng 2 Nhóm 1)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 674 test, 666 PASS / 8 SKIP / 0 FAIL, 20/10/2026).
Ràng buộc chung: không chọn luật/ngưỡng/biến thể bằng test Sprint 3; mọi số trên test Sprint 3 ghi `POST_HOC_SECONDARY`; tập tổng hợp là stress track; kết quả âm hợp lệ; không sửa run cũ, ghi run mới có version.

---

## A1 — T1-PIPE-CTX: gỡ tên phường trùng giữa hai hệ bằng ngữ cảnh (Sonnet 5.5 high)

```text
NHIỆM VỤ: đề xuất và đánh giá một biến thể T1 dựa trên luật (không huấn luyện mô hình neural): T1-PIPE-CTX, mở rộng T1-PIPE của WP2 bằng cách quyết hệ của span
PhuongXa có tên trùng giữa hai hệ (tình huống D) theo ngữ cảnh trong chính chuỗi (QuanHuyen cũ có mặt hay không, tỉnh cũ/mới, cạnh gazetteer nối phường với quận/tỉnh đi kèm).
Mục tiêu: tăng recall Lai trên tình huống "C và D" mà không làm giảm accuracy trên moi/cu.

File bạn sở hữu: src/evaluation/t1_context.py, scripts/85_run_t1_context.py, tests/test_t1_context.py,
data/processed/evaluation/sprint04/t1_context_20261021_v1/, docs/sprints/sprint_04/31_t1_context_results.md.

Đọc: docs/sprints/sprint_04/10_t1_h5_results.md (đặc biệt §4 thẻ tình huống, §6, §8, §11), 14_group1_summary.md (b2, c2), reviews/review_wp2_20261013.md, review_wp2b_20261014.md.
Tái dùng, không viết lại: src/evaluation/t1_pipeline.py (load_locked_heur, pipe_predict, combine_systems, t1_metrics, to_units, aggregate_by_cluster), src/evaluation/t1_situations.py
(SituationTagger, thẻ A–D), src/evaluation/t2_lookup.py (T2Table, SingleVersionIndex.homonyms), src/evaluation/stats.py (cluster_bootstrap_ci, paired_bootstrap_delta, mcnemar_exact).

SỰ THẬT ĐÃ KIỂM (đo 21/10; tái lập trước khi làm):
- Tập T1 (data/interim/modeling/sprint04/t1_sets_20261015_v1/): t1_synth_train 105, t1_synth_dev 273, t1_synth_eval 2.195, t1_data06_heldout 580 dòng; cột key, text, gold_system, KieuLai,
  admin_group_key, province_new, gold_* (gold_* và KieuLai chỉ dùng phía chấm).
- data/processed/evaluation/sprint04/t1_h5_20261015_v1/tables/scoring_gold.csv: synth_eval cu 987 / Lai 879 / moi 329; data06 Lai 580; s3_test cu 47 / moi 12 / Lai 5.
- Kết quả cũ (báo cáo 14 b2 và c2): HEUR-JW data06 Lai recall 0,295 (171/580); nhóm "C và D" đúng 3/355, "C không D" 168/225; T1-PIPE-PCRF/-DYN test 0,969, data06 Lai recall 0,295;
  HEUR-JW synth_eval accuracy 0,498; T1-FEAT synth_eval 0,892, data06 0,548.

Thiết kế bắt buộc:
1. Span đầu vào: chạy với (a) span của HEUR-JW (cùng runtime chính) và (b) span CRF-INDEP nếu predictions đã có sẵn trong run WP2 (không chạy lại CRF nếu không có); thêm (c) ORACLE span từ gold
   chỉ để làm cận trên, báo riêng, không đưa vào bảng so sánh hệ.
2. Luật ngữ cảnh viết TRƯỚC khi chấm trên synth_eval/data06/test, chọn (nếu có nhiều phương án, tối đa 4) CHỈ bằng t1_synth_dev; ghi danh sách phương án, phương án chọn và lý do
   vào run_manifest.json trước khi chấm tập khác. Không dùng gold_*/KieuLai trong suy luận.
3. Báo trên synth_eval, data06 (held-out) và s3_test (POST_HOC_SECONDARY): accuracy, macro-F1, Lai recall, theo thẻ tình huống A–D (đặc biệt "C và D", "C không D"), CI bootstrap theo cụm
   (cụm như WP2), so sánh ghép cặp với T1-PIPE gốc cùng span (paired_bootstrap_delta, McNemar). Báo cả chỗ luật làm HẠI (moi/cu bị đổi sai thành Lai).
4. Ghi giới hạn: data06, synth và Lai của test cùng một generator (báo cáo 14 d4), nên cải thiện trên chúng chưa chứng minh tổng quát sang địa chỉ lai do người viết.

XONG KHI: báo cáo 31 có bảng trước/sau theo tập và theo tình huống, CI, phần làm hại, kết luận (cải thiện / không cải thiện / không kết luận được); script tái lập từng byte; test PASS; bộ test cũ không đổi.
```

---

## A3 — Tầng 2 của WP4: H3 và E1 trên PHOBERT-CRF và PROPOSED-DYN (Sonnet 5.5 high)

```text
NHIỆM VỤ: chạy phần Tầng 2 còn NOT_RUN của WP4 (báo cáo 12 §5): suy luận neural trên CPU cho 6 checkpoint LOCAL_CPU_RETRAINED (PHOBERT-CRF và PROPOSED-DYN, seed 42/1337/2025 của WP3b)
trên các biến đổi văn bản của H3 (đảo/xáo thứ tự) và E1 (bỏ phẩy, hạ chữ) đã có ở Tầng 1, rồi chấm và cập nhật kết luận H3/E1. Không huấn luyện.

File bạn sở hữu: data/processed/evaluation/sprint04/cpu_hypotheses_tier2_20261021_v1/, docs/sprints/sprint_04/32_tier2_h3_e1_results.md, tests/test_tier2_h3_e1.py (nếu cần test mới).
Được chạy (không sửa trừ khi chỉ cần tham số thư mục đầu ra): scripts/71_run_cpu_hypothesis_experiments.py (lệnh tier2-run, tier2-score). Nếu script ghi vào thư mục run cũ, dừng và báo; không ghi đè run cũ.

SỰ THẬT ĐÃ KIỂM (đo 21/10):
- Ổ D trống 208 GiB (cổng adapter cần ≥ 20 GiB; lần chạy trước bị chặn ở khoảng 18 GiB với lỗi DISK_BELOW_TRAINING_ARTIFACT_BUDGET). KHÔNG che hay sửa hàm đo dung lượng.
- Lệnh trong báo cáo 12 §5: smoke `tier2-run --only original_text --only-model pcrf --only-seed 42`, rồi `tier2-run` đủ 6 checkpoint tuần tự, rồi `tier2-score`.
- Runtime neural: data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python, bắt buộc OMP_NUM_THREADS=6, MKL_NUM_THREADS=6, PYTHONDONTWRITEBYTECODE=1 (14 luồng chậm gấp 10 lần).

Việc cần làm:
1. Chạy smoke trước; nếu điều kiện gốc không tái lập F1 test của checkpoint đó theo WP3b (multiseed_20261015_v1), dừng và báo.
2. Chạy đủ, chấm; báo H3 (Δ khi đảo thứ tự so với chuỗi dựng lại theo thứ tự gốc, CI) và E1 (bỏ phẩy, hạ chữ) cho từng checkpoint và mean ± std theo seed; giữ nhãn LOCAL_CPU_RETRAINED;
   test Sprint 3 là hậu nghiệm.
3. Báo cáo 32: bảng Tầng 2, so với Tầng 1, trạng thái mới đề xuất cho H3/E1 (không tự sửa báo cáo 12 hay 14; chỉ đề xuất), thời gian chạy, giới hạn.

XONG KHI: đủ 6 checkpoint (hoặc báo checkpoint nào lỗi và vì sao), báo cáo 32, bộ test cũ không đổi.
```
