# Vietnamese Address Benchmark (DACN) - Hướng dẫn cho AI Agent

## 1. Mục tiêu dự án

Đề tài xây dựng bộ benchmark và các thành phần nền cho bài toán **chuẩn hóa, phân tích và phân giải địa chỉ tiếng Việt qua thay đổi hành chính năm 2025**.

Địa chỉ đầu vào có thể thiếu trường, viết tắt, có nhiễu OCR, dùng hệ hành chính cũ, hệ mới hoặc trộn cả hai. Trọng tâm của repository hiện tại là tạo dữ liệu có nguồn truy xuất được cho các bài toán sau:

- T0 - Tách span địa chỉ theo schema 11 nhãn.
- T1 - Phân loại hệ quy chiếu: `cu`, `moi`, `Lai`.
- T2 - Ánh xạ đơn vị hành chính giữa hai hệ trước và sau 01/07/2025.
- T3 - Đối sánh hai địa chỉ theo thời gian là định hướng giai đoạn sau, chưa hiện thực.

Đề cương đầy đủ: `docs/proposal/de-cuong-dacn-dia-chi-tieng-viet.pdf`.

## 2. Tech stack và môi trường chạy

- Ngôn ngữ: Python.
- Runtime chính: Python trong môi trường ảo WSL.
- Thư viện hiện dùng: `pandas`, `osmium`, `pyarrow`, `tqdm`.
- Dữ liệu: CSV UTF-8-sig, Parquet và OSM full-history `.osh.pbf`.
- Hệ điều hành làm việc: Windows, chạy lệnh trong WSL.

Từ WSL, chạy tại thư mục dự án:

```bash
cd /mnt/d/DACN
source ~/.venv_dacn/bin/activate
pip install -r requirements.txt
```

Không dùng môi trường `.venv/` của Windows khi đang chạy trong WSL. Không cài thư viện mới nếu chưa có yêu cầu rõ ràng từ người dùng.

## 3. Các lệnh quan trọng

```bash
# Trích snapshot OSM cũ và OSM diff
python -m scripts.01_extract_osm

# Lọc hóa đơn Viet-Receipt-VQA, tạo thống kê nhiễu cho Data 2
python -m scripts.02_filter_vqa_receipts

# Sinh các tập benchmark từ dữ liệu trung gian
python -m scripts.03_generate_benchmarks

# Xuất bảng giải thích từng OSM diff được giữ/loại
python -m scripts.04_audit_osm_diff_filters

# Chạy kiểm thử hồi quy
python -m unittest discover -s tests -v
```

`01_extract_osm` đọc file full-history lớn và có thể tốn nhiều thời gian/bộ nhớ. Nếu chỉ cần tái tạo benchmark từ CSV sẵn có, chạy `03_generate_benchmarks` thay vì chạy lại `01`.

## 4. Luồng dữ liệu

```text
data/raw/
  ├─ OSM full-history (.osh.pbf)
  └─ Viet-Receipt-VQA (.parquet)
        │
        ├─ scripts/01_extract_osm.py
        │    └─ data/interim/osm/ và data/processed/osm/
        │
        ├─ scripts/02_filter_vqa_receipts.py
        │    └─ data/interim/vqa/ + configs/noise_params.json
        │
        └─ scripts/03_generate_benchmarks.py
             └─ data/processed/benchmark/
```

Quy tắc dữ liệu:

- `data/raw/` là nguồn gốc, tuyệt đối không sửa trực tiếp.
- Kết quả trung gian đặt trong `data/interim/`.
- Chỉ ghi tập đầu ra chính thức vào `data/processed/`.
- Không ghi đè dữ liệu trong `third_party/`; đây là mã và dữ liệu bên thứ ba.
- Không dùng địa chỉ khách hàng thật. Chỉ sử dụng dữ liệu công khai, OSM, hoặc dữ liệu sinh tổng hợp có nguồn/nhãn rõ ràng.

## 5. Cấu trúc repository

```text
configs/
  noise_params.json                         Phân bố nhiễu ước lượng từ hóa đơn

data/
  raw/osm/                                  OSM full-history
  raw/viet_receipt_vqa/                     Parquet Viet-Receipt-VQA
  reference/administrative_units/           vietnam-sap-nhap-phuong-xa.csv (nguồn chuẩn 2025)
  interim/osm/                              Snapshot cũ, dữ liệu hiện hành, lịch sử đã trích
  interim/vqa/                              Hóa đơn thật sau lọc: chỉ profile nhiễu/kiểm tra ngoài
  interim/annotation/sprint03/              Queue, import/export Label Studio và QA tạm
  interim/annotation/sprint04/              Nguồn TB729/TB243, ứng viên, pool, gói pilot/gán lặp/track (gitignored, chỉ cục bộ)
  processed/osm/                            OSM diff và địa chỉ sạch
  processed/benchmark/                      Tập benchmark 01-07
  processed/annotation/sprint03/            Pilot gold T0 và manifest đã duyệt
  processed/gazetteer/s3_v1/                Gazetteer thời gian một phần; mã cũ còn chưa xác minh
  processed/gazetteer/s3_v2/                Gazetteer thời gian v2; tách mã cũ candidate, 5 chuyển đổi phi nguyên tử

docs/
  proposal/                                 Đề cương đồ án
  sprints/sprint_02/                        Hồ sơ lưu trữ Sprint 2
  sprints/sprint_03/                        Baseline audit, guideline, pilot và kế hoạch Sprint 3
  sprints/sprint_04/                        Protocol, amendment, báo cáo gói và review Sprint 4 (mục lục: README.md)
  report/                                   Chương kết quả LaTeX (G3-1, B1) và bảng nguồn số
  data_quality.md                           Số lượng, nguồn và giới hạn dữ liệu hiện tại

scripts/
  01_extract_osm.py                         Tạo snapshot cũ và OSM diff
  02_filter_vqa_receipts.py                 Làm sạch/lọc địa chỉ hóa đơn
  03_generate_benchmarks.py                 Điều phối sinh benchmark
  04_audit_osm_diff_filters.py              Giải thích từng bước lọc OSM diff
  05_run_baseline_pilot.py                  Chạy pilot baseline
  06_run_baseline_full.py                   Chạy baseline đầy đủ
  07_generate_baseline_report.py            Báo cáo từ prediction CSV
  08_generate_report_materials.py           Bảng và tài liệu theo run
  09_audit_baseline_runs.py                 Audit manifest/hash và kết quả baseline
  10_prepare_span_annotation.py              Chuẩn bị batch span 01; có output cố định
  11_convert_label_studio_pilot.py           QA/chuyển export pilot
  12_prepare_vqa_review.py                  Tạo queue rà soát; không phải clearance
  13_build_temporal_gazetteer.py            Build/lookup s3_v1; build ghi output cố định
  14_prepare_pilot_answer_key.py             Tạo candidate đáp án pilot
  15_import_pilot_predictions.py             Import prediction pilot vào Label Studio
  16_prepare_t0_corpus_batch.py              Sinh batch 02 train/dev (232 mẫu) và import Label Studio
  17_convert_span_annotation_batch.py        QA/chuyển export Label Studio tổng quát theo batch/role
  18_audit_corpus_split.py                  Audit rò rỉ group, benchmark và gần trùng SequenceMatcher
  19_build_temporal_gazetteer_v2.py          Build/lookup gazetteer s3_v2 độc lập, tách mã cũ candidate
  20_prepare_batch02_predictions.py           Gợi ý span từ text cho batch 02 train/dev; không dùng test
  21_prepare_source_reannotation.py           Gói candidate 68/232 có trace; output version riêng
  22_review_and_package_train_dev.py          Review nội dung, audit frozen split, candidate có cách ly
  23_run_span_dev.py                          Runner dev chỉ nhận text-only và corpus đã qua gate
  24_score_span_dev.py                        Chấm T0/T1 dev riêng sau inference; kiểm hash/version
  25_publish_train_dev.py                     Phát hành train/dev đã duyệt, kiểm hash, giữ ngoại lệ và từ chối ghi đè
  30_prepare_model_training_data.py            Alignment/BIO dẫn xuất 240/60; không tải model hoặc train
  31_train_deepparse_finetuned.py              Pipeline DP-FT-FT có resource/API gate; native integration pending
  32_train_phobert_crf.py                      Pipeline encoder + CRF thật; Torch/processor integration pending
  33_train_proposed_dynamic.py                 T0/T1 mask + giải mã confidence + cùng-checkpoint ablation
  34_audit_modeling_artifacts.py               Audit read-only preparation/checkpoint/prediction và frozen hash
  35_verify_gazetteer_sources.py               Reference verifier exact theo cha/ngày; không sửa s3_v2
  65_prepare_group1_guards.py                  Nhóm 1/WP0: báo cáo loại trừ rò rỉ (leak_guard) cho các tập benchmark
  66_run_t2_baseline.py                        Nhóm 1/WP1: T2 baseline hai chiều, E2, E3 (run t2_baseline_*)
  67_build_t1_sets.py                          Nhóm 1/WP2: tập T1 tổng hợp tách nhóm và Data 06 held-out
  68_run_t1_evaluation.py                      Nhóm 1/WP2: đánh giá T1/H5 tầng 1 (68b, 68c: tầng 2 neural trên checkpoint cục bộ)
  69_bootstrap_frozen_results.py               Nhóm 1/WP3a: CI và kiểm định ghép cặp trên prediction đã freeze
  70_run_multiseed_local.py                    Nhóm 1/WP3b: huấn luyện lại và chấm ba seed trên CPU cục bộ
  71_run_cpu_hypothesis_experiments.py         Nhóm 1/WP4: H3, E1, H2, H4 bằng CRF-INDEP/HEUR-JW
  72_run_constraint_ablation.py                Nhóm 1/WP5: ablation ràng buộc BIO bằng giải mã lại emission đã lưu; H1 NOT_TESTABLE
  73_generate_group1_report.py                 Nhóm 1/WP6: kiểm hash run, đối chiếu số tiêu đề, sinh bảng báo cáo 14
  74_audit_data_feasibility.py                 G2-6: khả thi dữ liệu cho E2, T2 loại A/C, nhãn mốc và Lai (chỉ đọc)
  75_t3_spec_examples.py                       G3-2: số đo minh họa cho đặc tả T3 (chỉ đọc, JSON)
  76_extract_tb243_candidates.py               G2-2: trích ứng viên Phụ lục II TB243; đầu ra chỉ ở data/interim
  77_demo_address.py                           G3-3: demo CLI địa chỉ → T0 → T1 → T2 trên CPU
  78_audit_unresolved_new_wards.py             G2-7a: kiểm 298 dòng OSM tên phường mới không nhận ra; alias chỉ đề xuất
  79_check_report_numbers.py                   G3-1/B1: kiểm mọi số của chương kết quả LaTeX có dòng nguồn
  80_check_tb729_transcription.py              G2-2b: kiểm/dựng bản chép (đọc ảnh) bảng TB729; đầu ra chỉ ở data/interim
  81_score_intra_annotator.py                  G2-5a: chấm intra-annotator hai vòng gán lặp, cổng 168 giờ
  82_freeze_candidate_pool.py                  G2-4a: nhóm site/document, kiểm trùng, đóng băng pool 562 mẫu và tập gán lặp 30
  83_build_pilot_package.py                    G2-3a: gói pilot 19 mẫu cho Label Studio, không gợi ý mô hình
  84_qa_pilot_export.py                        G2-3b: QA export pilot, phút/mẫu, kịch bản cỡ track, ca khó
  85_run_t1_context.py                         A1: T1-PIPE-CTX gỡ tên phường trùng bằng ngữ cảnh (kết quả âm)
  86_run_t2_reverse.py                         A2: T2 mới→cũ bằng bằng chứng tên đường và từ chối (risk–coverage)
  87_run_deepparse_zs.py                       A5: DP-ZS-FT không huấn luyện, chạy trong ~/.venv_deepparse (fetch/lock/infer), chấm trong ~/.venv_dacn
  88_run_t2_spatial.py                         P1: dựng đa giác phường mới từ OSM thô, kiểm chất lượng, chấm T2 cũ→mới ORACLE bằng toạ độ
  89_qa_track_export.py                        A3: QA export track (s4-span-v3), đọc khac_type; chỉ báo, không sửa nhãn
  90_run_t1_abstain.py                         A6: T1-PIPE từ chối khi tên trùng hai hệ (chọn trên dev)
  91_run_t2_reverse_v2.py                      A7: T2 mới→cũ chọn ngưỡng ngoài fold theo cụm, dải số nhà, margin (kết quả âm)
  92_run_t2_geo_reverse.py                     A8: T2 mới→cũ bằng hình học đường và crosswalk building; v1/v2 dừng ở cổng, v3 dùng đa giác cũ GADM 4.1
  93_run_t2_geo_combo.py                       A12: T2 mới→cũ kết hợp lớp INDEX, GEOM, POINT, HN, đầu lọc LEN-SHARE, VOTE, SCORE (kết quả âm)
  94_run_t2_hn_axis.py                         A13: trục đường cho đường đôi/nhánh rẽ để lớp HN chạy, HN-VETO/OVERRIDE trên INDEX+GEOM (kết quả âm)
  95_run_t2_tb729_external.py                  A14: hệ T2 mới→cũ đóng băng trên Data 07, chấm trên bảng trụ sở TB729 (đáp án không từ OSM)
  96_prepare_tb729_gold_check.py               P0 (báo cáo 47): gói kiểm mù đáp án TB729 cho người, đầu ra chỉ ở data/interim (cần Pillow: chạy bằng Python Windows)
  97_run_t2_tb729_posthoc.py                   A14b (hậu nghiệm): so hai phía Data 07 − TB729 bằng bootstrap cụm hai mẫu, chồng lấn câu trả lời, điểm vận hành
  98_extract_bank_appendices.py                A15: bản chép phụ lục ngân hàng (VIB trích máy, Techcombank đọc ảnh); đầu ra chỉ ở data/interim (Python Windows: PyMuPDF)
  99_run_t2_bank_external.py                   A15: hệ đóng băng trên phụ lục ngân hàng (--system-set a14|a17, --answers-only), chấm khoá đến khi người kiểm xong
  100_prepare_bank_gold_check.py               A15: gói kiểm mù đáp án ngân hàng (--check-file cho danh sách bổ sung; Python Windows)
  101_run_t2_parity_side.py                    A16: lớp chẵn/lẻ → bên đường (P2, kết quả âm) và tên đơn vị cũ trong chuỗi (B1)
  102_run_t2_a17_pipeline_fixes.py             A17: khôi phục GADM bỏ loại đơn vị, chuẩn hoá tên đường, ngõ; --prepare/--config/--summarise
  103_run_t2_a18_coverage.py                   A18: ưu tiên độ phủ (mục tiêu chọn rủi ro ≤ r, trả lời dạng tập, hợp đa giác phường mới); --config/--dataset/--summarise
  104_run_t2_a19_bank2_external.py             A19: bộ ngoài thứ ba (VietinBank + Sacombank, 50 trang ngẫu nhiên) chấm A18 một lần; --prepare-candidates/--answers-only
  105_run_t2_b1_guard.py                       A20: B1 có luật loại tên khu đô thị/KCN/dự án, đếm lại trên TB729, A15, A19 (tập phát triển)
  106_diagnose_t2_new_to_old.py                Báo cáo 60: chẩn đoán theo dòng T2 mới→cũ trên A19 (tập phát triển); đầu ra chỉ mã và số ở data/interim
  107_build_t2_tracker.py                      Bảng theo dõi T2 (HTML tự chứa) từ tracker/t2_tracker.json (do agent trực quan hoá viết)
  108_run_t2_a21_dev_pooled.py                 A21: --dump tb729|a15|a19, --extract-places (đối tượng có tên OSM), --evaluate (X0–X5 ngoài fold trên tập gộp)
  109_run_t2_x6_old_polygons.py                A22/A23 (X6/X6b): --build (v5), --build-v6 (v6/v6s), --polygons v5|v6|v6s, --dump, --evaluate (dùng lại A21)
  110_run_t2_a24_final_reserve.py              A24: kiểm tra cuối trên 74 trang dự trữ (46 V + 28 S); --prepare-candidates, --answers-only, chấm một lần sau kiểm mù
  111_build_t2_dev_pooled_v2.py               B0: dump A24 (--dump-a24 --polygons v6|v4), --check-a24 (tái lập báo cáo 66), --pooled-summary, --extra-metrics
  112_gate_t2_lane_anchors.py                 B1: cổng đếm không nhãn mốc ngõ/hẻm (Điều 7 TT 08/2024/TT-BXD)
  113_diagnose_t2_a24.py                      Chẩn đoán từng dòng PRIMARY trên A24/A19 (hậu nghiệm) và cổng N10b tên thôn
  114_gate_t2_dev_anchors.py                  Cổng N10a: điểm neo từ dòng khác của tập phát triển, loại SAME_SITE
  115_select_c1_sources.py                    C1: chọn tài liệu nguồn cho tập kiểm tra ngoài mới (seed 20261115), chưa chép
  116_run_t2_b3_lane_bracket.py               B3: --answers-only (không nhãn, SHA-256), --score, --posthoc-d6

src/
  data/administrative_mapping.py            Nạp/kiểm tra đồ thị ánh xạ hành chính nguyên tử
  data/administrative_alias.py              Alias OSM đã kiểm chứng; ghi vết từng thay đổi khi audit
  data/coverage_reporter.py                 Tổng hợp coverage theo nguồn, quan hệ, vùng, hình học, hình thức
  data/span_trace.py                        Render/align component với offset; abstain khi match mơ hồ
  data/osm_extractor.py                     Parse lịch sử OSM, làm sạch tag
  data/noise_profiler.py                    Đo nhiễu trên tập hóa đơn
  data/synthetic/raw_noisy.py               Sinh Data 2 nhiễu tổng hợp có ground truth
  data/synthetic/missing_fields.py          Sinh tập thiếu trường
  data/synthetic/hybrid_address.py          Sinh địa chỉ lai từ cạnh có một đích xác minh
  data/synthetic/bidirectional.py           Sinh cặp ánh xạ với bằng chứng OSM hoặc đích duy nhất
  evaluation/                               Adapter, scorer, protocol và run manifest
  evaluation/leak_guard.py                  Loại benchmark trùng train/dev/test; khóa nhóm hành chính (admin_group_key)
  evaluation/stats.py                       Bootstrap theo mẫu/cụm, ghép cặp, hoán vị xấp xỉ, McNemar chính xác
  evaluation/t2_lookup.py                   Tra bảng T2 hai chiều theo mức chuẩn hóa N0/N1/N2, STRICT/DEFAULT/SINGLE-VERSION/STREET
  evaluation/t2_scorer.py                   Chấm T2: accuracy theo chiều, lỗi im lặng, CI cụm, E3
  evaluation/t1_pipeline.py                 T1-PIPE (span của mô hình + luật gazetteer), T1-FEAT, T1-HEAD-PROBE
  evaluation/t1_situations.py               Thẻ tình huống A–D của T1 từ gazetteer
  evaluation/frozen_reliability.py          Biểu diễn theo mẫu của prediction đã freeze, CI T0/T1 và so sánh ghép cặp
  evaluation/perturbations.py               Dựng lại chuỗi (đảo/xáo thứ tự, bỏ phẩy, hạ chữ) có ánh xạ offset khả nghịch
  evaluation/constraint_ablation.py         Viterbi giải mã lại có/không cấm QuanHuyen; dư địa; ORACLE tách riêng
  evaluation/intra_annotator.py             G2-5a: exact-span, Kappa token, T1 giữa hai vòng gán lặp; cổng 168 giờ
  evaluation/t1_context.py                  A1: luật T1-PIPE-CTX theo ngữ cảnh cho tên phường trùng hai hệ
  evaluation/t2_reverse.py                  A2: T2-STREET-REV mới→cũ và mức từ chối
  evaluation/t2_hn_axis.py                  A13: trục đường từ nhiều mảnh (đồ thị đầu mút, đường ngắn nhất giữa hai nút xa nhất, độ phủ ≥ 90%)
  evaluation/t2_external_tb729.py           A14: tách địa chỉ mới/cũ của TB729 (chỉ văn bản), đáp án phường cũ, tập rò rỉ, kết luận chuyển giao
  evaluation/t2_transfer_posthoc.py         A14b: bootstrap cụm hai mẫu, Fisher chính xác hai phía, chồng lấn dòng trả lời/sai giữa các hệ
  evaluation/t2_external_bank.py            A15: tách địa chỉ cũ/mới của phụ lục ngân hàng, đáp án phường cũ, lọc SAME_SITE
  evaluation/t2_parity_side.py              A16: dải ranh giới dọc đường, chẵn/lẻ → bên đường, B1 tên đơn vị cũ trong chuỗi
  evaluation/t2_a17_fixes.py                A17: biến thể tên đường (dấu thanh, viết tắt, số tuyến), khớp GADM bỏ loại đơn vị, luật ngõ
  evaluation/t2_a18_coverage.py             A18: chọn điểm vận hành theo độ phủ với rủi ro ≤ r, trả lời dạng tập 2–3 phường, hợp đa giác phường mới nhập toàn bộ
  evaluation/t2_b1_guard.py                 A20: B1-BLOCK (bỏ tên sau dấu hiệu dự án/khu đô thị/KCN, trước từ thương hiệu) và B1-SETTLE (chỉ sau từ chỉ thôn/khu phố)
  evaluation/t2_a21_dev.py                  A21: fold theo cụm, chặn chỉ mục thiếu hình học, thu nhỏ tập theo tỷ lệ độ dài, xếp hạng trong tập, định vị đối tượng có tên
  evaluation/t2_x6_polygons.py              A22/X6: chuẩn hoá tên đơn vị (loại lặp, dấu thanh, qui/quy), khớp GADM cùng quận/duy nhất trong tỉnh, ghép đa giác theo bảng sáp nhập
  evaluation/t2_extra_metrics.py            B0: thước đo bổ sung (lượng mơ hồ loại được g, bảng 2×2 so DEFAULT-MAIN, phân tầng)
  evaluation/t2_lane_bracket.py             B3: mốc ngõ/hẻm (loại Ngách, miệng ngõ ≤ 30 m), luật kẹp giữa cùng chẵn/lẻ, kiểm đoạn trong đa giác cũ
  data/sprint4_candidate_pool.py            G2-4a: site group, kiểm trùng, tập gán lặp phân tầng, thứ tự track
  demo/pipeline.py                          G3-3: pipeline demo T0 → T1 → T2 (không neural)
  utils/text_normalize.py                   Chuẩn hóa văn bản và vùng miền
  modeling/                                Alignment, BIO, trainer, CRF, T1, checkpoint, protocol và resource gate

tests/
  test_data_pipeline.py                     Kiểm thử hồi quy pipeline
  test_evaluation_pipeline.py                Kiểm thử protocol, manifest và báo cáo
  test_span_evaluation.py                    Kiểm thử scorer span T0
  test_group1_*.py, test_t1_*.py, test_t2_baseline.py  Kiểm thử các gói Nhóm 1 (WP0–WP6)
  test_group2_feasibility.py, test_tb243_extraction.py, test_tb729_transcription.py, test_unresolved_new_wards.py,
  test_candidate_pool.py, test_pilot_package.py, test_pilot_qa.py, test_intra_annotator.py  Kiểm thử Nhóm 2
  test_t3_spec_examples.py, test_demo_pipeline.py, test_report_numbers.py  Kiểm thử Nhóm 3
  test_t1_context.py, test_tier2_h3_e1.py, test_t2_reverse.py, test_deepparse_zs.py, test_t2_spatial.py, test_track_qa.py, test_t1_abstain.py, test_t2_reverse_v2.py, test_t2_geo_reverse.py, test_t2_geo_combo.py, test_t2_hn_axis.py, test_t2_external_tb729.py, test_t2_transfer_posthoc.py, test_t2_external_bank.py, test_t2_parity_side.py, test_t2_a17_fixes.py, test_t2_a18_coverage.py, test_t2_a19_bank2_external.py, test_t2_b1_guard.py, test_t2_a21_dev.py, test_t2_x6_polygons.py, test_t2_a24_final_reserve.py  Kiểm thử gói cải thiện A1, A3, A2, A5, P1, QA track, A6, A7, A8, A12, A13, A14, A14b, A15, A16, A17, A18, A19, A20, A21, A22, A23, A24

third_party/
  vietnamadminunits/                        Bảng đối chiếu đơn vị hành chính cũ/mới
```

## 6. Hợp đồng dữ liệu và logic hành chính

Schema span theo đề cương có 11 nhãn:

```text
SoNha, TenDuong, Ngo/Hem, ToaNha/CanHo, PhuongXa,
QuanHuyen, TinhThanh, MocDinhVi, HuongDi, GhiChu, Khac
```

`QuanHuyen` chỉ thuộc hệ cũ. Địa chỉ hệ mới dùng cấu trúc hai cấp: `SoNha, TenDuong, PhuongXa, TinhThanh`.

Data 2 chính thức là `02_raw_noisy_synthetic_1000.csv`. Baseline chỉ nhận cột `ChuoiDiaChi`; `ChuoiDiaChiGoc`, `GT_*`, `LoaiNhieu`, `MucDoNhieu` và `Seed` là metadata đánh giá. Hóa đơn thật trong `interim/vqa/` không được thay thế Data 2 vì không có ground truth đầy đủ.

Tập benchmark 07 dùng các cột:

```text
ID_Node, DiaChi_Cu, DiaChi_Moi, LoaiAnhXa, QuanHe,
HinhThucSapNhap, MaPhuongXaMoi, Nguon
```

Quy tắc hiện hành của tập 07:

- Nguồn chuẩn là `vietnam-sap-nhap-phuong-xa.csv`; mỗi dòng là một cạnh đầy đủ `tỉnh cũ + quận/huyện cũ + phường/xã cũ → tỉnh mới + phường/xã mới`, không phải một danh sách tên phường.
- Phân loại cạnh theo bậc trong đồ thị: `C/1-1`, `A/1-N`, `B/N-1`, `M/M-N`. Không ép M-N thành A hay B.
- Khóa cũ luôn gồm tỉnh, quận/huyện và phường/xã để tránh trùng tên. Tên đơn vị giữ dấu và loại đơn vị; nếu không khớp chính xác thì để trạng thái chưa xác minh.
- Cặp quan sát từ OSM diff chỉ hợp lệ khi số nhà và tên đường không đổi; có thể thuộc A, B, C hoặc M vì đích đã được quan sát.
- Tra ID của OSM diff bằng `interim/osm/osm_old_snapshot_full.csv`; snapshot cân bằng chỉ phục vụ lấy mẫu benchmark, không được dùng để loại ID quan sát trực tiếp.
- Alias chỉ được áp dụng từ `administrative_alias.py`. Audit phải giữ tag gốc, giá trị chuẩn hóa và `AliasDaApDung`; không tự sinh alias hoặc cạnh hành chính chưa có trong CSV nguồn.
- `HinhHocCoDuLieu=False` nghĩa là thiếu bằng chứng, không phải hình học không đổi. Với way, fingerprint chỉ phản ánh chuỗi node thành phần; không đủ để tự kết luận ranh giới hành chính.
- Cặp dựng từ snapshot chỉ được tạo khi khóa cũ có đúng một đích (`B` hoặc `C`). Tuyệt đối không dựng A/M khi thiếu hình học hoặc tọa độ phân định phần lãnh thổ.
- `HinhThucSapNhap` và `MaPhuongXaMoi` được xuất cùng cặp để truy nguyên về bảng nguồn. `Nguon` phân biệt quan sát trực tiếp và dựng an toàn.
- Không gán nhãn ngẫu nhiên để đạt chỉ tiêu số lượng.

## 7. Quy tắc lập trình

### Bắt buộc

- Giữ tên hàm, biến và hằng số mới bằng tiếng Anh; giữ nguyên tên cột dữ liệu tiếng Việt vì đây là hợp đồng CSV hiện hữu.
- Ghi chú ngắn cho logic hành chính, điều kiện lọc dữ liệu, hoặc quy tắc chống gán nhãn sai.
- Dùng `pathlib.Path` cho đường dẫn; không ghi đường dẫn máy cá nhân tuyệt đối vào code.
- Kiểm tra tồn tại file và cột bắt buộc trước khi xử lý CSV/Parquet.
- Đặt seed cố định cho mọi thao tác lấy mẫu để tái lập kết quả.
- Giữ encoding `utf-8-sig` khi xuất CSV benchmark.
- Thêm hoặc cập nhật test trong `tests/test_data_pipeline.py` khi thay đổi logic trong `src/` hoặc pipeline sinh dữ liệu.
- Cập nhật `docs/data_quality.md` và README khi thay đổi số lượng, nguồn hoặc giới hạn của benchmark.

### Không được làm

- Không sửa trực tiếp `data/raw/`, `third_party/`, `.venv/`, `.venv_wsl/` hoặc file `__pycache__/`.
- Không đổi schema hoặc tên cột đầu ra nếu chưa cập nhật toàn bộ nơi đọc file và tài liệu liên quan.
- Không coi thay đổi nhãn OSM là bằng chứng sáp nhập nếu không đối chiếu cạnh tương ứng trong bảng hành chính chuẩn.
- Không tự xóa quận/huyện để gắn nhãn `moi` khi ánh xạ phường/xã chưa được xác minh.
- Không trộn cặp quan sát trực tiếp với cặp dựng từ snapshot mà không ghi rõ `Nguon`.
- Không thêm dữ liệu cá nhân, crawl nguồn mới, hoặc cài dependency mới nếu chưa được người dùng cho phép.

## 8. Kiểm thử và kiểm tra trước khi hoàn thành

`tests/test_data_pipeline.py` kiểm tra làm sạch tag OSM, xử lý node bị xóa, quy đổi tỉnh, tính tái lập của Data 2 nhiễu tổng hợp và dữ liệu thiếu trường, thống kê nhiễu, phân loại 1-N/N-1/M-N, alias có vết audit, tra cứu OSM diff trên snapshot đầy đủ, và quy tắc không suy đoán đích split/M-N.

Trước khi báo hoàn thành thay đổi logic:

1. Chạy `python -m unittest discover -s tests -v`.
2. Nếu thay đổi generator, chạy script liên quan hoặc kiểm tra trực tiếp output bằng mẫu dữ liệu nhỏ.
3. Kiểm tra số dòng, cột, encoding và bản ghi trùng của CSV đầu ra.
4. Báo cáo rõ dữ liệu là quan sát trực tiếp hay được dẫn xuất từ ánh xạ.

Repository hiện chưa có cấu hình linter/formatter Python riêng. Không tự thêm công cụ mới chỉ để format; giữ phong cách mã đang dùng và định dạng phần thay đổi nhất quán.

## 9. Trạng thái thực hiện

**05/10/2026 — kết quả Sprint 3:** SPRINT3_PARTIAL_DP_BLOCKED. T0 test F1: HEUR-JW 0,9112; CRF-INDEP 0,9076; PhoBERT-CRF 0,9843; PROPOSED-DYN 0,9821; ablation không constraint 0,9843. DYN T1 accuracy 0,7188 / macro-F1 0,5626 / Lai F1=0; HEUR T1 accuracy 0,9219 / macro-F1 0,9249. Deepparse-ZS-FT và DP-FT-FT chưa chạy vì license checkpoint chưa được xác minh. Bộ test nghiệm thu 266 PASS / 8 SKIP / 0 FAIL; IAA chưa đo, VQA đang HOLD, Data05 deferred, T2 chưa thực thi, Gazetteer mã cũ còn partial.

Kết quả, giới hạn và receipt được lưu tại:
- docs/sprints/sprint_03/49_sprint3_final_results.md
- docs/sprints/sprint_03/50_sprint3_reproduction_and_handoff.md
- docs/sprints/sprint_03/53_sprint3_end_to_end_report_20261005.md
- data/interim/modeling/sprint03/final_completion_20261005_v1/

Không mở lại nhãn, thay split, tune trên test, hoặc xóa/sửa raw, gold, split và evidence có hash. Tiếp tục Sprint 4 từ các manifest phát hành; chỉ xử lý Deepparse khi có bằng chứng điều kiện sử dụng checkpoint.

**15/10/2026 — Nhóm 1 Sprint 4 (lấp khoảng trống khoa học, nhánh `sprint4_group1`):** WP0–WP5 đã hiện thực, review độc lập và commit; WP6 gom lại ở `docs/sprints/sprint_04/14_group1_summary.md` (bảng giả thuyết, bảng T0/T1/T2, giới hạn, phần còn thiếu). Amendment A2 (`docs/sprints/sprint_04/08_amendment_a2_group1_scope.md`) đã đưa T2 vào phạm vi của Nhóm 1, nên "T2 chưa thực thi" ở đoạn Sprint 3 phía trên là mốc 05/10; T2 baseline đã chạy. Trạng thái giả thuyết (theo báo cáo đã sửa theo review): SUPPORTED H3, E3; PARTLY_SUPPORTED H2, E1; NOT_SUPPORTED H5; INCONCLUSIVE H4, E2; NOT_TESTABLE H1 (không có adapter); NOT_RUN E4 (VQA HOLD). Kết quả chính: T2 cũ→mới 0,965 và mới→cũ 0,077 với luật mặc định, chênh là cấu trúc của cải cách (95,3% khóa cũ giải tất định so với 4,1% khóa mới); mô hình đề xuất không phân biệt được với PhoBERT-CRF ở T0 (ba seed cục bộ 0,9783 ± 0,0111 so với 0,9787 ± 0,0030) và kém HEUR-JW ở T1; ràng buộc giải mã không có dư địa trên dữ liệu sạch. Còn thiếu: Tầng 2 neural của WP4 (cần ≥ 20 GiB ổ D: trống), DYN-T1-AUG, H1, E4, loại A/C của T2. Bộ test sau WP6: 453 test, 445 PASS / 8 SKIP / 0 FAIL (đo ngày 15/10/2026 trong `~/.venv_dacn`; 438 trước WP6 cộng 15 test của `tests/test_group1_summary.py`).

Hai bẫy vận hành đã gặp: (1) `git status`/`git diff` của WSL báo khoảng 90 file "bị sửa" giả (gold, gazetteer, tài liệu Sprint 3) do khác ký tự xuống dòng vì WSL không có `core.autocrlf`; dùng git của Windows và kiểm file được bảo vệ bằng SHA-256 theo manifest. (2) Ba runtime tách biệt, không runtime nào đủ thư viện: chính `~/.venv_dacn` (không có `pycrfsuite`, `torch`, scipy, sklearn), CRF `data/interim/evaluation/sprint03/runtime_py311/bin/python` (không numpy/pandas), neural `data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python` (không `pycrfsuite`); bước cần CRF hoặc neural chạy thành tiến trình riêng, đặt `OMP_NUM_THREADS=6` (cùng `MKL_NUM_THREADS=6`, `PYTHONDONTWRITEBYTECODE=1`) khi chạy neural trên CPU.

**21/10/2026 — Nhóm 2–3 Sprint 4 (cùng nhánh `sprint4_group1`; mục lục ở `docs/sprints/sprint_04/README.md`):** Amendment A3 (`18_amendment_a3_schedule_shift.md`) đã duyệt 15/10: dời lịch dữ liệu sang 16/11 (hạn cứng 23/11), giữ mọi cổng; có đính chính sau duyệt ở cuối file. Quyết định của chủ dự án ở `24_owner_decisions_20261015.md`: chỉ dùng nội bộ trường (quyền `local_research`/`annotation` đủ; `cloud_upload`/`redistribution` giữ PENDING); kết quả âm được chấp nhận; Deepparse có bằng chứng điều kiện sử dụng (upstream: trọng số theo MIT, GRAAL-Research/deepparse#327) nhưng **chưa hiện thực** (cần cài thư viện và tải trọng số, phải xin phép riêng); VQA/E4 `NOT_RUN`. Dữ liệu: G2-6 (`19`) không việc nào chạy được ngay, E2 `NEEDS_NEW_SOURCE`, T2 loại A `NOT_FEASIBLE`, loại C `NEEDS_NEW_SOURCE`; G2-7a (`23`) kiểm 298 dòng OSM, 9 alias chỉ đề xuất không áp dụng, E2 vẫn `NEEDS_NEW_SOURCE`; G2-2 (`21`) TB243 161 đơn vị / 165 dòng (bản PDF thiếu 6 xã cũ Bà Rịa-Vũng Tàu); G2-2b (`25`) TB729 chép bằng đọc ảnh 126/126 đơn vị, 199 dòng; G2-4a (`27`) pool 562 mẫu (pilot 14, gán lặp 30, track 516, loại trùng 2), 0 trùng với corpus Sprint 3. Gán nhãn (chủ dự án, một người): pilot 19 mẫu gán 20/10, QA 0 lỗi toàn vẹn (`29`); guideline `s4-span-v1` → `v2` → `v3` khóa 20/10 (`30`, `30b`, `30c`; track dùng v3, vòng 2 gán lặp giữ v2); vòng 1 gán lặp 30 mẫu bắt đầu 20/10, vòng 2 sớm nhất khoảng 27/10 (cổng 168 giờ); track 516 mẫu đang gán theo thứ tự ưu tiên đến 16/11. Track, pool và gán lặp **chưa phải gold đã phát hành**; IAA `NOT_MEASURED`; intra-annotator chờ vòng 2. Nhóm 3: G3-1 + B1 chương kết quả LaTeX ở `docs/report/` (số có nguồn kiểm bằng script 79); G3-2 đặc tả T3 (`20`, chỉ đặc tả, hiện thực dành cho ĐATN); G3-3 demo CLI (`22`). Gói cải thiện: A1 T1-PIPE-CTX là **kết quả âm** (`31`: đổi sai 11/11 mẫu cu tên trùng trên test); gói A3 Tầng 2 neural (`32`, `LOCAL_CPU_RETRAINED`, hậu nghiệm): H3 phủ cả PhoBERT-CRF và DYN, E1 giữ PARTLY_SUPPORTED; A2 T2 mới→cũ **PARTLY_SUPPORTED** (`33`: lỗi im lặng 554 → 24/600 khi trả lời 43,3%, chỉ trên Data 07). Repo GitHub đang **PUBLIC**: địa chỉ trích từ TB729/TB243 và mọi gói gán nhãn chỉ nằm trong `data/interim/` (gitignored); không đưa địa chỉ hay số điện thoại thật vào mã, test hay tài liệu commit. Bộ test (đo 21/10/2026 trong `~/.venv_dacn`): 713 test, 705 PASS / 8 SKIP / 0 FAIL.

Bẫy vận hành thứ ba: **không mở file CSV nguồn hành chính (`data/reference/`, `edges.csv`, CSV ứng viên) bằng Excel**; Excel đổi mã phường thành số và làm mất số 0 đầu mã. Đọc bằng pandas với `dtype=str` hoặc trình soạn văn bản.

**02/11/2026 — gói A5 Deepparse (`35_deepparse_zs_results.md`):** DP-ZS-FT đạt F1 0,3051 trên 5 nhãn hỗ trợ và 0,2984 trên 11 nhãn, 0/100 đúng trọn mẫu, `POST_HOC_SECONDARY`; đây là số đo của cấu hình cộng mapping khóa, không phải đánh giá Deepparse nói chung. DP-FT-FT vẫn ngoài phạm vi. Lock mới theo quyết định 11 của tài liệu 24. Runtime thứ tư `~/.venv_deepparse`. Bộ test (02/11/2026, `~/.venv_dacn`): 727 test, 719 PASS / 8 SKIP / 0 FAIL.

**02/11/2026 — gói P1 đa giác (`36_t2_spatial_results.md`):** file `data/raw/osm/vietnam-internal.osh.pbf` (tới 06/09/2026) đã có đa giác phường mới `admin_level=6`; dựng được 98,0% đơn vị, 23/23 phường của Data 07 đạt ngưỡng diện tích. Hệ ORACLE dùng toạ độ OSM khớp 599/600 nhãn Data 07 và 21/21 dòng "Tách — một phần", nhưng nhãn và đa giác cùng nguồn OSM (21 nhãn được gán trong một changeset sau lần sửa đa giác), nên đây là độ khớp nội bộ; "Tách — một phần" **chưa được giải quyết** về mặt khoa học, E2 và T2 loại A, C giữ nguyên trạng thái. Đa giác ở `data/interim/osm/boundaries_s4_v3/`. Quyết định 13 của tài liệu 24: phường bị tách thiếu đường, số nhà thì trả `AMBIGUOUS`; quyết định 16: chấp nhận việc v1, v2 của P1 đã bị xoá. Bộ test: 759 test, 751 PASS / 8 SKIP / 0 FAIL.

**02–03/11/2026 — gán lặp và QA track:** vòng 2 gán lặp xong; độ ổn định một người gán F1 trùng span 0,835 [0,761; 0,902], T1 Kappa 0,891, Kappa token chưa đo được (`38_intra_annotator_results.md`). Gói A3 (`39_track_qa.md`, `scripts/89`) là bộ QA cho export track: tách `khac_type` trước converter Sprint 3, `track_spans.jsonl` có `qa_status`; định dạng `khac_type` chưa kiểm trên export thật. Track 0/516 mẫu đã gán (03/11). Bộ test (03/11/2026): 788 test, 780 PASS / 8 SKIP / 0 FAIL.

**03/11/2026 — gói A6 và A7:** A6 (`40_t1_abstain_results.md`): T1-PIPE từ chối khi tên phường trùng hai hệ giảm lỗi im lặng trên dữ liệu sinh (synth_eval 631 → 162, data06 409 → 58) nhưng không tăng `Lai` recall, và trên test thật từ chối 11 câu đúng để tránh 1 lỗi; nguyên nhân là nhãn `Lai` của bộ sinh gán theo cách ghép, nhiều chuỗi trùng nguyên văn địa chỉ cũ hợp lệ. Không dùng làm mặc định. A7 (`41_t2_reverse_v2_results.md`): **kết quả âm**, chọn ngưỡng ngoài fold (K = 5 và LOCO) không có hệ nào hơn ABSTAIN của A2 (24 lỗi im lặng ở độ phủ 0,433); cả 24 lỗi có phường đúng không xuất hiện trong chỉ mục đường, nên cần bằng chứng ngoài chỉ mục (hình học hoặc nguồn mới). Bộ test (03/11/2026): 826 test, 818 PASS / 8 SKIP / 0 FAIL.

**03/11/2026 — research và gói A8:** research chiều mới→cũ (`43_research_t2_new_to_old.md`): không công cụ mở nào làm chiều mới→cũ; hướng chuẩn là crosswalk có trọng số (NHGIS, target-density weighting theo building) và đặt địa chỉ lên trục đường rồi đối chiếu ranh giới cũ. A8 (`42_t2_geo_reverse_results.md`) dừng ở cổng khả thi: OSM chỉ dựng được đa giác cho 15,7% phường cũ khớp `edges.csv`; v1 0/600 dòng Data 07 đủ đa giác ứng viên, v2 (phần bù cho một ứng viên thiếu) 91/600, dưới ngưỡng 30%; chưa hệ nào được chấm. Hướng tiếp: cần nguồn ranh giới phường cũ ngoài OSM (ví dụ GADM 4.1, phải được chủ dự án cho phép tải). Bộ test: 855 test, 847 PASS / 8 SKIP / 0 FAIL.

**03/11/2026 — A8 v3 với GADM 4.1:** chủ dự án cho tải GADM 4.1 (quyết định 17; `data/raw/gadm/`, gitignored; điều khoản cấm phát hành lại, nên đa giác dẫn xuất chỉ ở `data/interim/`, không commit). Cổng qua (513/600 dòng). INDEX+GEOM (chỉ mục A2, rồi hình học đường ∩ đa giác phường cũ GADM) nâng độ phủ chiều mới→cũ từ 0,433 lên 0,630 với cùng 24 lỗi im lặng (Δ độ phủ +0,197 [0,061; 0,232], ngoài fold), đạt tiêu chí ở L2 và L1, trượt một lỗi ở L3; không sửa được lỗi nào trong 24 lỗi của A2 (21/24 là đường đi qua ≥ 2 ứng viên). GEOM riêng: 217 trả lời, 5 lỗi. Kết quả phụ thuộc mạnh vào cụm `00004`. Bộ test: 862 test, 854 PASS / 8 SKIP / 0 FAIL.

**04/11/2026 — gói A12 kết hợp lớp (`44_t2_geo_combo_results.md`):** **kết quả âm** theo tiêu chí khai báo trên L2: không hệ nào hơn INDEX+GEOM (378 trả lời / 24 lỗi im lặng) với CI cụm không chứa 0. Đầu lọc LEN-SHARE (CONSENSUS) giảm lỗi im lặng 24 → 8 nhưng độ phủ 0,630 → 0,458; VOTE 404 / 24 (thêm 26 câu đúng). CI của cả hai chạm 0 vì hiệu ứng nằm ở ≤ 3 trên 23 cụm. Lớp điểm láng giềng (POINT) và vị trí số nhà dọc trục (HN) không sửa đúng được lỗi nào trong 24 lỗi: đáp án đúng không có điểm nào trên đường ở 24/24 lỗi; HN chỉ chạy được 37 dòng. Building OSM quá thưa để dùng trọng số (chỉ `00070` đủ mật độ). Mọi mức giảm lỗi đều đến từ từ chối. Bộ test: 886 test, 878 PASS / 8 SKIP / 0 FAIL.

**04/11/2026 — gói A13 trục đường và A14 kiểm tra ngoài bằng TB729 (worktree `Research_new_to_old`; `45_t2_hn_axis_results.md`, `46_t2_tb729_external_results.md`):** A13 **kết quả âm**: luật trục (đồ thị đầu mút gom trong 15 m, đường ngắn nhất giữa hai nút xa nhất, phủ ≥ 90% độ dài trong 40 m) nhận 16/25 cặp phường–đường (77/161 dòng `NON_LINEAR_STREET`); số dòng HN qua mọi cổng 37 → 47; không hệ nào đạt tiêu chí so với INDEX+GEOM. HN chưa từng mâu thuẫn với câu trả lời của INDEX+GEOM (0 lần `HN_VETO`); HN-OVERRIDE 390 / 24 (thêm 12 câu đúng ở 2 cụm, CI chạm 0). 5/13 lỗi từng bị chặn ở bước gộp nay có trục nhưng 0 điểm số nhà cùng chẵn/lẻ; nút thắt là điểm, không phải hình học. Run chính `t2_hn_axis_20261104_v2` (v1 giữ nguyên, chỉ thiếu dòng bảng phụ). A14: tham số chọn một lần trên toàn bộ Data 07 rồi đóng băng, chấm 188 dòng TB729 có đáp án (124 cụm phường mới Hà Nội, đáp án là "địa chỉ cũ" của văn bản, không từ OSM): độ chính xác khi trả lời 0,83–0,93 so với 0,94–0,98 trên Data 07, nhưng gộp cả bảy hệ chỉ có 41 dòng được trả lời và 6 dòng sai chung, nên nhãn `LOWER_ON_TB729` của CONSENSUS và `CONSISTENT` của các hệ khác phụ thuộc luật kết luận (so điểm Data 07 với CI TB729); kết luận vững nhất là đầu lọc LEN-SHARE không chuyển giao; chủ dự án đã kiểm mù 41/41 dòng được trả lời, cả 41 đúng (báo cáo 46, mục 3a); từ nay TB729 chỉ là tập phát triển ngoài (research `47_research_t2_external_plan.md`: đề xuất tập kiểm tra ngoài từ thông báo đổi địa chỉ chi nhánh ngân hàng và lớp thôn → xã cũ); độ phủ chỉ 14–20% (100/188 dòng là thôn/xóm không tên đường, chỉ mục OSM có bằng chứng ở 12/199 dòng); đầu lọc LEN-SHARE không bớt lỗi nào trên TB729; DEFAULT-MAIN đúng 0,351 (Data 07: 0,077). TB243 không dùng được (chỉ ghi "số cũ" của số nhà). Hình học đường TB729 ở `data/interim/osm/tb729_streets_s4_v1/` (gitignored). Bộ test trong worktree (04/11/2026, `~/.venv_dacn`): 896 test, 5 FAIL / 14 ERROR / 9 SKIP, đúng tập lỗi của mốc đầu phiên (858 test); lỗi do worktree thiếu file gitignore của gói T0/T1, không ở test T2; 38 test mới PASS.

**04/11/2026 — P0 sau review A14 (research `47_research_t2_external_plan.md`):** chủ dự án kiểm mù 41/41 dòng TB729 được trả lời, cả 41 đúng (`scripts/96`, báo cáo 46 mục 3a). Phụ lục hậu nghiệm A14b (`t2_tb729_posthoc_20261104_v1`, báo cáo 46 mục 3b): bootstrap cụm hai mẫu cho cùng nhãn với luật khai báo ở cả 7 hệ; chênh lệch của họ CONSENSUS sát ngưỡng (cận dưới CI 0,007 và 0,020; CONSENSUS không còn phân biệt được khi bỏ cụm `00004`); hợp các hệ là 41 dòng ở 33 cụm, 6 dòng sai, 0 dòng có hệ đúng còn hệ khác sai. TB729 từ nay là tập phát triển ngoài. Bộ test trong worktree: 914 test, 5 FAIL / 14 ERROR / 9 SKIP (cùng 19 lỗi môi trường); chạy lại các lớp chứa 19 lỗi đó trong `/mnt/d/DACN` (cùng commit `a6406e9`): 42 test OK; 18 test mới của A14b PASS.

**04–08/11/2026 — A15, A16, A17 và tổng hợp T2 mới→cũ (worktree `Research_new_to_old`; báo cáo 48–54):** chủ dự án cho tải phụ lục đổi địa chỉ chi nhánh ngân hàng (quyết định 18; `data/raw/bank_notices/`, gitignored). A15 (`48`, `49`): 402 dòng Techcombank + VIB, bộ chính 331 dòng / 194 phường mới, đáp án người kiểm mù 152/152 đúng; mọi hệ không phân biệt được với Data 07 và `UNDERPOWERED` (< 150 trả lời); LEN-SHARE có chuyển giao trên A15 (CONSENSUS −6 lỗi / −4 đúng so với INDEX+GEOM, bác H-A15-1), trái với TB729; GEOM 43/43 đúng, mọi lỗi đến từ chỉ mục địa chỉ OSM; DEFAULT-MAIN 0,351 trên cả A15 và TB729 so với 0,077 trên Data 07 (Data 07 lệch về địa chỉ ngoài phường cũ chính); A15 đã dùng, hệ mới cần tập ngoài mới. A16 (`52`): lớp chẵn/lẻ → bên đường kết quả âm (lỗi M1 chủ yếu là đường cắt ngang, không đủ điểm số nhà); B1 tên đơn vị cũ trong chuỗi +14/14 trên TB729 (người kiểm 14/14). Tổng hợp (`53`): chạy lại toàn bộ pipeline mới→cũ, mọi số 09–52 tái lập (tầng pipeline của baseline bị chặn trong worktree vì thiếu checkpoint T0, không đổi số mới→cũ); kết quả thấp chủ yếu do dữ liệu. A17 (`54`): khôi phục GADM bỏ loại đơn vị +280 khoá (Data 07 hình học 513 → 592), INDEX+GEOM 378/24 → 392/24; chuẩn hoá tên đường +2–3 đúng trên TB729; lớp ngõ không làm mặc định; trên A15 bộ A17 chỉ thêm 1–2 câu đúng, VOTE-AXIS+B1 111/101/10 (độ phủ 0,335). Hai bẫy mới: (4) PyMuPDF và Pillow chỉ có trong Python của Windows, không có trong `~/.venv_dacn`; script 96, 98, 100 chạy bằng Python Windows; (5) gọi script WSL từ Git Bash phải qua `wsl.exe -e bash -lc '...'`, vì Git Bash tự đổi đường dẫn `/mnt/c/...`. Bộ test T2 (08/11/2026, `~/.venv_dacn`): 230 test của 11 module T2, 0 FAIL.

**09/11/2026 — A18 ưu tiên độ phủ (`55`, `56`):** chủ dự án duyệt hướng 1 + 2 + 4 của research 55 (không tải dữ liệu). Trả lời dạng tập (2–3 phường cũ mà đường chạm, dải 50 m) chứa đáp án gần như luôn luôn (A15 47/48, Data 07 119/119), kích thước trung bình 2,4–2,7; độ phủ thông tin A15 của VOTE-AXIS+B1 0,335 → 0,480 không thêm lỗi câu trả lời đơn. Mục tiêu chọn "nhiều câu trả lời nhất với rủi ro ≤ 10%": Data 07 VOTE-AXIS 0,46 → 0,73 (toàn bộ ở cụm `00004`), CONSENSUS +83 đúng / +7 lỗi trên 8 cụm (p = 0,008); trên A15/TB729 chỉ +2–4 câu đúng; r = 5% quá chặt. Hợp đa giác phường mới dựng được 11/24 phường A15, chủ yếu tăng câu trả lời dạng tập. TB729 và A15 là tập phát triển; cần tập kiểm tra ngoài mới, khai báo trước thước đo độ phủ thông tin.

**09/11/2026 — A19 kiểm tra ngoài thứ ba (`57`, `58`):** chủ dự án cho tải phụ lục VietinBank và Sacombank (quyết định 19; `data/raw/bank_notices_a19/`, gitignored). Chép bằng đọc ảnh 50 trang rút ngẫu nhiên (612 dòng), bộ chính 536 dòng / 365 cụm, đáp án người kiểm mù 266/266 đúng; chấm A18 `full` một lần (`t2_a19_bank2_external_20261109_v1`). Hệ chính VOTE-AXIS+B1: đơn 138/127/11, độ chính xác 0,920 [0,865; 0,965] (đạt), tập 77/77 (đạt), độ phủ thông tin 0,401 (không đạt ngưỡng 0,45), so với Data 07 không phân biệt và `UNDERPOWERED`. Mọi tập của mọi hệ chứa đáp án; không kể B1, lỗi đơn 3–7 (độ chính xác 0,94–0,96). B1 không chuyển giao: 5/12 câu B1 sai vì tên khu đô thị/KCN/dự án trùng tên phường cũ lân cận. DEFAULT-MAIN 0,485. A19 nay là tập phát triển; hệ mới cần tập ngoài khác.

**09/11/2026 — A20 luật loại tên dự án cho B1 (`59`):** chẩn đoán trên tập phát triển TB729, A15, A19 (danh sách từ khoá viết sau khi xem lỗi A19). B1 gốc 30 đúng / 6 sai; B1-BLOCK (bỏ tên sau "khu đô thị", "KCN", "tòa nhà", "trung tâm", … hoặc trước "City", "Garden", …) 16 / 0; B1-SETTLE 3 / 0. Không đạt tiêu chí tự đặt: tên dự án nằm đúng phường cùng tên 14/20 lần, nên chặn hẳn mất nhiều câu đúng hơn câu sai. Mọi lỗi B1 là tên dự án; B1 trên tên không phải dự án 16/16. Khuyến nghị: B1-BLOCK cho hệ an toàn, B1 gốc cho hệ độ phủ; cần tập ngoài mới để kết luận.

**09/11/2026 — tổng hợp, chẩn đoán và kế hoạch T2 mới→cũ (`60`):** chẩn đoán A19 (536 dòng, hệ chính `full`): không có đường 25%, thiếu đa giác cũ 20% (đa giác đáp án thiếu 88/107), đường qua ≥ 2 phường 17% (phường có đoạn dài nhất đúng 0,53; chỉ 15/91 dòng có ≥ 2 điểm cùng chẵn/lẻ), lỗi chỉ mục dồn vào câu không có hình học xác nhận (27/4 so với 93/2). Kế hoạch: đổi tập chọn tham số sang TB729 + A15 + A19 gộp; giai đoạn 1 không tải (X1 vị trí thôn/KĐT/KCN từ OSM sẵn có, X2 chặn chỉ mục thiếu hình học, X3 thu nhỏ tập, X4 xếp hạng trong tập, X5 đa giác phần bù); giai đoạn 2 cần phép (X6 đa giác phường cũ 2025 từ nghị quyết UBTVQH 2023–2025, X7 đa giác phường mới, X8 Overture); kiểm tra cuối trên 74 trang chưa chép của hai phụ lục A19 (ước ~216 câu đơn). Chờ chủ dự án duyệt.

**10/11/2026 — A21 tập phát triển gộp và X1–X5 (`61`, `62`):** chọn tham số ngoài fold (K = 5 theo cụm) trên TB729 + A15 + A19 (1.055 dòng, 511 cụm); tái lập đúng A18 `full`. X0: VOTE-AXIS, CONSENSUS, GEOM chọn đúng tham số như Data 07 (độ phủ bị giới hạn bởi bằng chứng, không bởi ngưỡng); INDEX+GEOM +13 đúng / +2 lỗi. X1 lớp vị trí đối tượng có tên của OSM (20.465 đối tượng, mốc ≤ 30/06/2025): đơn 45/50 đúng, B1-BLOCK + vị trí 321/296/25 so với B1 gốc 303/277/26; đạt một phần (thêm 5 lỗi so với B1-BLOCK). X2 chặn chỉ mục thiếu hình học: lỗi −35% đến −50% nhưng độ phủ thông tin −0,03 đến −0,07, không đạt. X3b thu nhỏ tập (cho tập ban đầu đến 6 phường): đạt, +25 dòng, chứa đáp án 0,963. X5 phần bù: chỉ +6 câu (82% dòng thiếu đa giác thiếu ≥ 2 phường). Kết hợp (mô tả): độ phủ thông tin gộp 0,417 → 0,461, A19 0,401 → 0,433. Hệ đề xuất cho kiểm tra cuối: VOTE-AXIS + B1-BLOCK + vị trí + tập X3b.

**10/11/2026 — A22 / X6 đa giác phường cũ mốc 2025 (`63`):** chủ dự án cho mở X6. Lớp 1 khớp tên chuẩn hoá với GADM (GADM ghi "Phường Phường N", dấu thanh "Hoà"/"Hòa", quận đổi tên như Thủ Đức, Huế, Hoa Lư; cùng quận trước, rồi duy nhất trong tỉnh) và lớp 2 ghép đa giác 32 phường TP.HCM theo NQ 1278/NQ-UBTVQH15 và 1111/NQ-UBTVQH14 (chỉ nhập toàn bộ, hai nguồn tóm tắt; bảng ở `data/interim/x6/`). Khoá có đa giác 8.294 → 9.158; dòng bị chặn vì thiếu đa giác trên tập gộp 272 → 56. Hệ đề xuất A21 trên tập gộp 321/296/25 → 394/362/32, độ phủ thông tin 0,437 → 0,559 (A15 0,68, A19 0,53, TB729 0,43); không câu trả lời cũ nào đổi; 7/8 lỗi mới ở đa giác khớp tên (cùng tên nhưng ranh giới có thể đã đổi). Đạt tiêu chí khai báo trên tập phát triển; v5 ở `data/interim/osm/geo_reverse_s4_v5_x6/`.

**10/11/2026 — A23 / X6b thêm nghị quyết UBTVQH và A24 giai đoạn 1–3 trên 74 trang dự trữ (`64`, `65`):** A23 (`64`): thêm 42 trường hợp nhập toàn bộ ở Hà Nội theo NQ 1286/NQ-UBTVQH15 (lớp 2 tổng 74 trường hợp, cả 74 dựng được), 27 đơn vị "điều chỉnh một phần" bị loại khỏi mọi đa giác (kể cả v4), luật lớp 1 mới (bí danh tỉnh, bỏ hậu tố trong ngoặc ở tên huyện, khớp bỏ loại đơn vị trong cùng huyện, hậu tố số, tên kép); sinh `v6` (9.302 khoá có đa giác) và `v6s` (8.859 khoá, loại 443 đa giác khớp tên có cờ `AT_RISK`). Nghị quyết các tỉnh khác (Huế, Đồng Tháp, Ninh Bình…) **chưa** chép. Trên tập phát triển gộp (1.055 dòng, ngoài fold): `v6` 392/362/30 (rủi ro 0,077, tập ≥ 2 phường 202 chứa đáp án 200, độ phủ thông tin 0,563; cộng X3b: 0,589), `v6s` 367/339/28 (rủi ro 0,076, độ phủ thông tin 0,524); theo luật khai báo chọn **v6** (+23 câu đúng > 5). A24 (`65`, `scripts/110_run_t2_a24_final_reserve.py`): chép toàn bộ 74 trang dự trữ chưa lấy mẫu ở A19 (46 trang VietinBank = 693 dòng + 28 trang Sacombank = 279 dòng, tổng 972 dòng thô, SHA-256 `candidates.csv`: `5a161c65...`, trùng 3 dòng với A15/TB729/A19); đóng băng tham số tất định trên toàn bộ 1.055 dòng tập phát triển (`tau = 0,15`); chạy 4 hệ khai báo (`PRIMARY`, `REF-A18`, `REF-A21`, `SAFE`) chỉ trên địa chỉ mới (`new_text`, không đọc đáp án), lưu kết quả từng dòng kèm SHA-256 (`240fb1ff...`): trên 972 dòng thô, `PRIMARY` trả lời 324 đơn (292 STREET, 9 B1-BLOCK, 23 PLACE) + 206 tập ≥ 2 phường + 26 tập 1 phường; xuất danh sách kiểm mù 600 dòng (580 dòng có câu trả lời đơn/tập + 20 dòng ngẫu nhiên seed `20261110`, SHA-256: `d4094451...`) và gói HTML `data/interim/annotation/sprint04/bank3_reserve_s4_v1/gold_check_v1/review.html`. Chờ chủ dự án kiểm mù trước khi chấm một lần. Sửa đổi 1 của báo cáo 65 (mục 7, duyệt 10/11 trước kiểm mù): tập 1 phường tính vào C3 như A21/A23, báo thêm độ phủ không tính tập 1 phường (dòng `C3-S1`, chỉ mô tả); dòng SAI ghi bản sửa vào `transcription_corrections.csv` (`row_id, field, corrected_text, note`), sai `old_text` thì chấm theo bản sửa, sai `new_text` thì loại dòng khỏi chấm; `candidates.csv` và câu trả lời đóng băng giữ nguyên (script 110 v1.1).

**12/11/2026 — A24 chấm một lần (`66`):** kiểm mù 600/600 đúng (chủ dự án kiểm sơ bộ rồi xác nhận toàn bộ, agent điền; không tick từng dòng như A15, A19); không dòng SAI. Run chính thức `t2_a24_final_reserve_20261110_v2` (script 110 v1.2); `_v1` giữ nguyên nhưng CI cụm của C2 vượt 1 vì tử số gồm cả tập 1 phường, chỉ sửa phần tính CI, mọi bảng khác trùng từng byte. Bộ chính 875 dòng / 533 cụm (VietinBank 642, Sacombank 233). PRIMARY đạt C1–C5: đơn 292/264/28, độ chính xác 0,904 [0,869; 0,936]; tập ≥ 2 phường 175/181 = 0,967 [0,938; 0,990]; tập 1 phường 25 dòng, 23 chứa đáp án; độ phủ thông tin 0,569 (không tính tập 1 phường 0,541); so REF-A18 (240/216/24, độ phủ 0,423) +128 dòng có thông tin (p < 0,0001), +48 đúng, +4 lỗi (giới hạn 4,8); so REF-A21 (v4) +40 đúng / +2 lỗi; SAFE 282/256/26. TP.HCM và Hà Nội chiếm 21/28 lỗi đơn. Giới hạn: cùng nguồn với A19, quần thể đô thị, kiểm mù sơ bộ, bảng X6 chưa đối chiếu Công báo. Tập dự trữ đã dùng, A24 thành tập phát triển; hệ mới cần tập kiểm tra ngoài khác (nên có địa chỉ nông thôn). Bộ test T2 (12/11, `~/.venv_dacn`): 31 test của 5 module (a24, tracker, a21, x6, a19), 0 FAIL.

**Theo dõi gói T2 mới→cũ:** nguồn số duy nhất là `docs/sprints/sprint_04/tracker/t2_tracker.json` (chỉ số đếm, có `source` trỏ về báo cáo). Sau mỗi gói T2, cập nhật file này (thêm gói, kết quả, trạng thái mục kế hoạch), rồi chạy `python scripts/107_build_t2_tracker.py` để sinh lại `tracker/index.html`. Prompt dựng bảng theo dõi cho agent khác: `tracker/PROMPT_antigravity_dashboard.md`.

**15/11/2026 — vòng sau A24 cho T2 mới → cũ (kế hoạch `69`, quyết định 20–21 của tài liệu 24):** Codex `gpt-6.1-sol` nay gọi qua đăng nhập ChatGPT (`codex exec -m gpt-6.1-sol -s danger-full-access`, không qua LLMGate); sandbox `workspace-write` không ghi được `data/interim` (junction sang `D:\DACN\data\interim`, `--add-dir` không gỡ được), nên chạy không sandbox với danh sách đường dẫn được ghi trong prompt; hạn mức ChatGPT có thể hết giữa phiên. B0 (`70`): dump A24 v6/v4, tái lập khớp hoàn toàn báo cáo 66 (0 dòng lệch, reviewer kiểm lại); tập phát triển gộp TB729 + A15 + A19 + A24 = 1.930 dòng / 795 cụm; trên câu đơn A24, hệ đúng mà DEFAULT-MAIN sai 157/292, tầng không đường độ phủ 37/240. B1 (`71`): cổng mốc ngõ/hẻm `GATE_PASS` (170 dòng kẹp; trần cho B3: 97 dòng cùng đa giác cũ ở 64 cụm, 75 khi khoảng số ≤ 100). Đặc tả B3 phải loại mốc "Ngách", thêm ngưỡng khoảng cách miệng ngõ, xét đoạn giữa hai mốc. Chẩn đoán A24 (`72`, hậu nghiệm): 377/875 dòng không thông tin, gồm không tên đường 203, thiếu đa giác cũ 50, không hình học 38, đường ngoài phường mới 39. Hướng N10 (dùng cặp đã kiểm làm điểm neo, Phụ lục A của `69`): N10a 16 dòng, N10b 29 dòng, cả hai dưới ngưỡng 30, `GATE_FAIL`. N1 (điểm rủi ro hiệu chỉnh + conformal): nghiên cứu kép `73p` → `73a` (Opus), `73b` (Gemini), `73c` (phản biện); đang tổng hợp; dự báo chính: so với PRIMARY có tính tập 1 phường là câu đơn thì N1 khó thêm câu đúng. C1 (tập kiểm tra ngoài nông thôn): khai báo nháp `74`, chờ duyệt. Bộ test toàn repo trong worktree (15/11): 1.029 test, 5 FAIL / 14 ERROR / 9 SKIP, cùng 19 lỗi môi trường đã biết; nhóm T2 B0/B1 46 PASS.

**15/11/2026 (tiếp) — N1, B3, C1:** N1: tổng hợp `73` từ `73a`/`73b`/`73c`/`73d`; hai phiên hội tụ thiết kế và dự báo (so PRIMARY+S1, tập 1 phường tính là câu đơn: +8 đến +9 câu đúng, xác suất đạt +15 khoảng 20–25%); chỉ chạy cổng G1–G6 trước khi hiện thực. B3 (`75`, `76`): mốc ngõ/hẻm và luật kẹp giữa **kết quả âm** trên tập phát triển gộp: 67 câu mới, 56 đúng (0,836 [0,747; 0,921] < 0,90); B3+S1 so PRIMARY+S1 +53 đúng / +11 lỗi; hậu nghiệm 11/11 lỗi từ cặp hai mốc ngõ; review PASS_WITH_NOTES, 4 lệch đặc tả ghi ở 75 mục 8. C1 (`74`, duyệt 15/11; `74a`): thông báo trụ sở xã của 8 tỉnh không có cột địa chỉ cũ nên không có đáp án; chỉ phụ lục Vietcombank 2221/QĐ-VCB-TCNS đạt (khoảng 448 dòng thô, chưa chép), chưa có nguồn nông thôn. Trên tập phát triển, các hướng không cần nguồn mới (N10a, N10b, B3, dự báo N1) đều âm hoặc nhỏ; bước tiếp phụ thuộc nguồn mới. Codex qua ChatGPT có thể bị dừng ở giới hạn 1–2 giờ của tác vụ nền: chia việc nhỏ.
