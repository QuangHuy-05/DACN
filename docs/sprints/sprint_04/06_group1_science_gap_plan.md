# Kế hoạch chi tiết Nhóm 1 — Lấp khoảng trống khoa học

**Ngày lập:** 13/10/2026 (tuần 8/15 của đề cương). **Khung thời gian:** tuần 8–11, theo lịch của tài liệu 05 v2. Hạn 18–20/10 chỉ là hạn của Sprint 4, không phải hạn của Nhóm 1 hay của đồ án (chủ dự án xác nhận 13/10).
**Nguồn yêu cầu:** mục 2, Nhóm 1 của [05_project_review_and_remaining_tasks.md](05_project_review_and_remaining_tasks.md).
**Prompt cho agent:** [07_agent_prompts_group1.md](prompts/07_agent_prompts_group1.md).

Mọi con số ở mục 1 được đo trực tiếp trên repo ngày 13/10 (lệnh đọc CSV/JSONL, không chạy mô hình). Các điểm là suy luận hoặc đề xuất được ghi rõ.

## 1. Hiện trạng đã kiểm, ảnh hưởng trực tiếp tới thiết kế

| # | Quan sát (đo trên repo) | Hệ quả cho kế hoạch |
|---|---|---|
| F1 | Data 07 có 600 cặp nhưng **chỉ có `M` (356) và `B` (244)**; không có `A`, không có `C`. Chỉ 23 mã phường mới, 69 đơn vị cũ; 441/600 ở Hà Nội, 151 Bắc Ninh, 8 TP.HCM. | Bảng "theo A/B/C/M" trên Data 07 chỉ điền được B và M; A và C phải ghi `NOT_EVALUABLE_NO_SUPPORT`. Bù bằng phân tích toàn bộ đồ thị cạnh (F2). CI phải bootstrap theo cụm đơn vị, không coi 600 cặp là độc lập. |
| F2 | Gazetteer `s3_v4_nso_dual_snapshot_release2/edges.csv`: 10.597 cạnh = B 9.432, M 1.030, C 132, **A chỉ 3**. | Tình huống A thuần (1-N) gần như không tồn tại trong cải cách 2025; "một cũ → nhiều mới" thực tế nằm ở M. Phải nói rõ trong báo cáo, không ép M thành A. |
| F3 | Data 07 được xác minh bằng chính CSV nguồn đã dựng nên `edges.csv`. Phía cũ của Data 07 là chuỗi OSM thô ("Hà Nội", "Ho Chi Minh City"): so chuỗi thô chỉ khớp 5/600 khóa cũ, qua chuẩn hóa của `AdministrativeMapping` khớp 535/600; phía mới khớp 600/600. Ở chiều cũ→mới, 343/600 cặp có nhiều ứng viên (299 cặp có 4 đích). | Với chuẩn hóa đủ mạnh, candidate-recall tiến tới 100% **do cấu trúc**; accuracy khi đó đo khả năng **chọn đúng trong các ứng viên**, không đo độ phủ của bảng. Mức chuẩn hóa tên (thô / chuẩn hóa / alias đã kiểm chứng) là một yếu tố thí nghiệm thật và phải báo riêng. |
| F4 | Data 06: 600 dòng, **100% `Lai`, 100% loại `B`**, ba kiểu `C1` 420 / `C2` 120 / `C3` 60; khoảng 68% ở Bắc Ninh, 78 phường. Không có cột "tình huống A–D". | Chỉ đo được recall của `Lai`. Muốn có precision/F1 phải thêm tập đối chứng `moi` (Data 01) và `cu` (Data 03). "Tình huống A–D" phải được gán bằng quy tắc từ gazetteer (mục 3, WP2). |
| F5 | Test Sprint 3 lấy đúng 20 mẫu từ mỗi tập Data 01/02/03/04/06 (khớp chuỗi chính xác với toàn corpus, đã được WP0 tái lập: Data 01 = 20, 02 = 20, 03 = 21, 04 = 21 gồm 1 dòng trùng train, 06 = 20). 5 mẫu `Lai` của test đến từ Data 06. | Mọi huấn luyện dùng Data 04/06 phải loại mẫu trùng test/dev theo chuỗi chuẩn hóa **và** theo nhóm đơn vị hành chính. Tăng `Lai` F1 trên test bằng dữ liệu cùng generator chỉ chứng minh học được mẫu sinh, không chứng minh tổng quát. |
| F6 | Train có 16 `Lai` / 119 `cu` / 71 `moi`; dev 8 `Lai`. DYN: đầu T1 tuyến tính trên CLS, `t1_loss_weight=0.5`, ngưỡng 0,7 / margin 0,2. HEUR-JW suy T1 từ hệ của span hành chính khớp gazetteer. | Giả thuyết làm việc (suy luận): DYN thua vì thiếu dữ liệu `Lai` và không có tri thức gazetteer, không phải vì kiến trúc đầu phân loại. WP2 thiết kế để tách hai nguyên nhân này. |
| F7 | Dev có 8 `Lai` (< 10). | Theo protocol mục 7, hiệu chỉnh ngưỡng trên dev là `CALIBRATION_NOT_EVALUABLE`; muốn hiệu chỉnh phải dùng T1-dev tổng hợp tách nhóm và khai báo trước. |
| F8 | Data 04 và Data 06 để ngõ/hẻm **bên trong** `TenDuong` (ví dụ "Ngách 1/88 Phạm Tuấn Tài"); gold Sprint 3 tách `Ngo/Hem` riêng. | Không được đưa thẳng các tập này vào huấn luyện T0: sẽ dạy sai quy ước nhãn. Phải lọc dòng có tiền tố ngõ/hẻm/ngách/kiệt hoặc tách theo quy tắc guideline rồi kiểm mẫu. |
| F9 | Test có support 0 cho `MocDinhVi`, `HuongDi`, `GhiChu`, `ToaNha/CanHo`; dev có 1 `HuongDi`; train 5–6 mỗi nhãn. | H4 chỉ kiểm được "đường sá" so với "hành chính". Nhóm "mốc" ghi `NOT_EVALUABLE_NO_GOLD_SUPPORT`. |
| F10 | `src/modeling/cli.py` không có tham số `--seed`; seed nằm trong config. CRF-INDEP dùng L-BFGS tất định. | Đa seed neural cần config overlay theo seed. CRF đổi seed không đổi kết quả: ghi `DETERMINISTIC_SEED_INVARIANT`, không báo std giả. |
| F11 | Prediction test đã freeze của 5 hệ nằm trong `data/interim/modeling/sprint03/final_completion_20261005_v1/` (`light_test_runs_v2/`, `kaggle_final_output_v4/.../pcrf_test`, `dyn_test`, `dyn_off_test`). Checkpoint `best.pt` của PCRF c02 và DYN c02 có sẵn cục bộ. | Bootstrap CI và kiểm định ghép cặp làm được ngay trên CPU, không cần GPU, không đọc lại mô hình. |
| F12 | Protocol `s4-protocol-v1` ghi T2 ngoài phạm vi và "không dùng lại test Sprint 3 để phát triển". | Cần **Amendment A2** trước khi chạy (mục 2). |

## 2. Quyết định cần chủ dự án xác nhận trước khi chạy

**Amendment A2 (bổ sung, không sửa `s4-protocol-v1`). Trạng thái: chủ dự án đã duyệt cả năm điểm ngày 13/10/2026.**

1. Đưa **T2 baseline** vào phạm vi: tra bảng hai chiều trên Data 07 và phân tích đồ thị cạnh. Chỉ đọc gazetteer; không sửa, không phát hành lại gazetteer.
2. Cho phép **phân tích thống kê hậu nghiệm** (bootstrap, kiểm định ghép cặp) trên prediction test Sprint 3 đã freeze. Đây là báo cáo độ bất định, không phải phát triển mô hình.
3. Cho phép **huấn luyện lại đa seed** (1337, 2025) với cấu hình c02 đã khóa và chấm test Sprint 3 đúng một lần mỗi seed. Báo mọi seed; không chọn seed, checkpoint, ngưỡng bằng test.
4. Biến thể mô hình mới (đầu T1 có dữ liệu lai tổng hợp, CRF huấn luyện kèm thiếu trường) được chọn **chỉ bằng dev / dev tổng hợp tách nhóm**; kết quả trên test Sprint 3 ghi nhãn `POST_HOC_SECONDARY` vì test đã bị quan sát ở Sprint 3.
5. Mọi tập sinh tổng hợp dùng để huấn luyện/đánh giá thuộc **stress track**, báo riêng, không bù support quan sát.

**Nơi chạy huấn luyện (chốt 13/10 sau khi đo máy):** chạy cục bộ trên CPU là phương án chính (i7-12700H, 6 luồng: 1,05 s/bước; khoảng 15–30 phút/lượt); RTX 3050 4 GB không dùng được vì hardware profile đã khóa đòi tối thiểu 8 GiB VRAM. Kaggle chỉ là dự phòng; nếu dùng, chủ dự án đọc quota và đồng ý upload trước.

## 3. Các gói việc

Ký hiệu trạng thái đầu ra: `PASS`, `PARTIAL`, `NEGATIVE_RESULT` (thí nghiệm chạy đúng, giả thuyết không được ủng hộ), `NOT_EVALUABLE`, `BLOCKED`.

### WP0 — Nền dùng chung (làm trước, khoảng nửa ngày, CPU)

- Ghi Amendment A2 thành `docs/sprints/sprint_04/08_amendment_a2_group1_scope.md` sau khi chủ dự án xác nhận.
- `src/evaluation/leak_guard.py`: từ `identity_registry.jsonl` và `train/dev/test` của `corpus_v1_release2`, dựng tập khóa loại trừ gồm chuỗi chuẩn hóa (NFC, hạ chữ, gộp khoảng trắng, bỏ dấu câu) và `source_group`. Hàm lọc một DataFrame benchmark, trả về phần giữ lại và lý do loại từng dòng.
- `src/evaluation/stats.py`: bootstrap theo mẫu và theo cụm (percentile, B = 10.000, seed cố định), bootstrap ghép cặp cho hiệu F1, hoán vị ngẫu nhiên xấp xỉ (approximate randomization), McNemar chính xác. Chỉ dùng `numpy` và thư viện chuẩn.
- Kiểm thử: `tests/test_group1_shared.py`.
- **Xong khi:** test mới PASS; `leak_guard` tái lập đúng các số trùng ở F5; bộ test hiện có không đổi kết quả.

### WP1 — T2 baseline, E2, E3 [Bắt buộc]

**Câu hỏi:** tra bảng đúng bao nhiêu theo từng chiều; chiều nào khó hơn; bao nhiêu lỗi là lỗi im lặng.

**Hệ thống so sánh (cố định trước khi chạy):**

| ID | Mô tả | Chiều |
|---|---|---|
| `T2-LOOKUP-STRICT` | Tra khóa đầy đủ trên `edges.csv`; chỉ trả lời khi đúng một ứng viên, còn lại abstain kèm danh sách ứng viên | cả hai |
| `T2-LOOKUP-DEFAULT-MAIN` | Như trên nhưng luôn chọn một ứng viên: ưu tiên `merge_form` "Hợp nhất toàn bộ" → "Tách — nhập chủ yếu" → "Tách — một phần", hòa thì lấy `source_row` nhỏ nhất | cả hai |
| `T2-LOOKUP-DEFAULT-FIRST` | Luôn chọn ứng viên có `source_row` nhỏ nhất. Báo cùng `DEFAULT-MAIN` vì 335/356 cặp M của Data 07 thuộc dạng "nhập chủ yếu", có lợi cho `DEFAULT-MAIN` | cả hai |
| `T2-VNADMIN` | `vietnamadminunits.convert` qua adapter hiện có, **tắt geocoder mạng**, ghi nhánh fallback | cũ→mới; mới→cũ ghi `NOT_SUPPORTED` |
| `T2-SINGLE-VERSION` | Khớp tên trên gazetteer chỉ một hệ (không biết phiên bản) | cả hai; dùng đo tình huống D |
| `T2-STREET` (E2, [Nên]) | Chọn ứng viên bằng chỉ mục `tên đường → phường mới` dựng từ Data 01 và `data/interim/osm/osm_latest_clean.csv`. Không nguồn nào có OSM ID nên chống rò rỉ bằng chuỗi (loại dòng trùng `DiaChi_Moi`, và biến thể nghiêm ngặt loại cả trùng số nhà + tên đường) | cũ→mới |

**Mức chuẩn hóa tên:** N0 chuỗi thô; N1 khóa chuẩn hóa của `administrative_mapping.py`; N2 thêm alias đã kiểm chứng. Bảng chính ở N2, N0/N1 là bảng độ nhạy. Dòng không khớp là `NO_MATCH` (thất bại có cảnh báo, không phải lỗi im lặng).

**Điều kiện đầu vào:** (a) *oracle-segmentation*: tách theo dấu phẩy từ phải sang, báo số dòng không khớp khóa ở từng mức chuẩn hóa; (b) *pipeline*: span từ HEUR-JW và CRF-INDEP rồi mới tra.

**Metric (tách theo chiều, theo `LoaiAnhXa`, theo `HinhThucSapNhap`):** accuracy đơn vị đích (khóa đầy đủ: mới = tỉnh + phường; cũ = tỉnh + huyện + phường); coverage và tỷ lệ abstain; **tỷ lệ lỗi im lặng** = số câu trả lời sai mà không có cảnh báo / tổng số mẫu; candidate-recall; số ứng viên trung bình. CI bootstrap theo cụm (cụm = đơn vị nguồn của chiều đang xét). E3: McNemar ghép cặp cũ→mới so với mới→cũ trên cùng 600 cặp.

**Phân tích đồ thị toàn bộ 10.597 cạnh:** phân phối fan-out (cũ→mới) và fan-in (mới→cũ), tỷ lệ khóa giải được tất định theo từng chiều, tách A/B/C/M. Ghi nhãn "cận cấu trúc", không gọi là accuracy quan sát.

**Phần T2 của H5:** đưa 600 chuỗi lai (Data 06) vào tra bảng → tỷ lệ thất bại/lỗi im lặng (tình huống C); đếm và đo tình huống D (tên phường tồn tại ở cả hai hệ trong cùng tỉnh nhưng tập cạnh khác nhau).

**Đầu ra:** `scripts/66_run_t2_baseline.py`, `src/evaluation/t2_lookup.py`, `src/evaluation/t2_scorer.py`, `tests/test_t2_baseline.py`; kết quả tại `data/processed/evaluation/sprint04/t2_baseline_20261014_v1/`; báo cáo `09_t2_baseline_results.md`.

**Xong khi:** có bảng T2 theo chiều × loại × hệ thống kèm CI; có số lỗi im lặng; có đoạn phân tích bất đối xứng; các giới hạn F1–F3 được nêu trong báo cáo; A/C trên Data 07 ghi `NOT_EVALUABLE_NO_SUPPORT`.

### WP2 — Đánh giá lại và sửa T1, bảng H5 [Bắt buộc]

**Bước A — đánh giá, không huấn luyện.** Dựng `t1_stress_v1` = Data 06 (`Lai`) + Data 01 (`moi`) + Data 03 (`cu`), sau khi `leak_guard` loại mẫu trùng train/dev/test. Gán thẻ tình huống cho từng mẫu bằng quy tắc từ gazetteer: A = `cu` có phường nguồn nhiều đích; B = `moi` có phường đích gộp từ nhiều nguồn; C = `Lai`; D = có tên phường trùng danh pháp giữa hai hệ. Chạy HEUR-JW và DYN (checkpoint c02 đã khóa, suy luận CPU cục bộ nếu runtime có sẵn; nếu không, gộp vào job Kaggle của WP3b). Báo ma trận nhầm lẫn, P/R/F1 từng lớp, tách theo `KieuLai` C1/C2/C3, theo tình huống A–D, theo tỉnh.

**Bước B — ba biến thể T1, chọn bằng dev.**

| ID | Ý tưởng | Chi phí | Trả lời câu hỏi |
|---|---|---|---|
| `T1-PIPE-<T0>` | Span của CRF-INDEP / PHOBERT-CRF / DYN + luật hệ quy chiếu của HEUR-JW trên gazetteer | CPU | Thiếu tri thức gazetteer có phải nguyên nhân chính? Đồng thời lấp ô `NOT_IMPLEMENTED` của CRF và PhoBERT-CRF |
| `T1-FEAT` | Phân loại tuyến tính nhỏ trên đặc trưng bề mặt + thành viên gazetteer (viết bằng `numpy`) | CPU | Mốc học máy rẻ |
| `T1-HEAD-PROBE` | Đầu softmax tuyến tính trên vector CLS của encoder DYN đã đóng băng, huấn luyện bằng dữ liệu lai tổng hợp tách nhóm | CPU cục bộ, cần nạp được checkpoint | Biểu diễn của encoder có đủ để tách `Lai` khi có đủ dữ liệu không? |
| `DYN-T1-AUG` | Huấn luyện lại DYN với dữ liệu lai | **Hoãn** (`DEFERRED_NEEDS_TRAINING_PROTOCOL_CHANGE`): `load_corpus` và `load_config` ghim hash corpus và config, phải có protocol huấn luyện mới | — |

**Dữ liệu lai tổng hợp:** sinh bằng `generate_hybrid_addresses` với seed mới; chia `t1_synth_train / t1_synth_dev / t1_synth_eval` theo **mã phường mới** (nhóm rời nhau); loại mọi nhóm xuất hiện trong test/dev Sprint 3; xử lý quy ước `Ngo/Hem` theo F8; cân bằng thêm mẫu `cu`/`moi` để không dạy mô hình "có huyện thì là lai".

**Báo cáo:** Bảng H5 = hệ thống × {test Sprint 3 (64 eligible, `POST_HOC_SECONDARY`), `t1_synth_eval`, `t1_stress_v1`} × {accuracy, macro-F1, `Lai` P/R/F1, coverage, abstain}. Nếu `Lai` F1 vẫn bằng 0: viết giải thích âm có số liệu (phân phối posterior, ngưỡng, support).

**Đầu ra:** `scripts/67_build_t1_sets.py`, `scripts/68_run_t1_evaluation.py`, `src/evaluation/t1_pipeline.py`, `tests/test_t1_group1.py`; `data/processed/evaluation/sprint04/t1_h5_20261015_v1/`; báo cáo `10_t1_h5_results.md`.

### WP3 — Độ tin cậy T0/T1 [Bắt buộc]

**3a — CI và kiểm định trên prediction đã freeze (CPU, làm ngay).** Cho 5 hệ: T0 micro P/R/F1, F1 từng nhãn, T1 accuracy và macro-F1, mỗi số kèm CI 95% bootstrap theo mẫu và theo `source_group`. Cặp so sánh: PCRF–DYN, DYN bật–tắt, PCRF–CRF, PCRF–HEUR, CRF–HEUR, mỗi cặp có ΔF1, CI ghép cặp, p-value hoán vị và McNemar trên exact-match cả địa chỉ. Lặp lại cho dev và cho track 5 trường (4.800 hàng; ghi rõ đây là track development). Xác minh hash prediction trước khi tính; tái lập đúng điểm số đã công bố ở `49_sprint3_final_results.md` trước khi báo CI.

**3b — Đa seed (cục bộ CPU; Kaggle dự phòng).** PHOBERT-CRF c02 và PROPOSED-DYN c02 với seed 1337 và 2025 (chạy cả seed 42 cục bộ để ba seed cùng môi trường; run Kaggle seed 42 của Sprint 3 báo thành hàng riêng). Seed truyền qua tham số `--seed` mới của `cli.py`, không tạo config mới vì `load_config` từ chối hash lạ: 4 lượt huấn luyện + suy luận; DYN tắt ràng buộc dùng lại trọng số DYN bật. Thứ tự ưu tiên khi thiếu quota: seed 1337 cho cả hai mô hình trước, rồi 2025; thiếu thì ghi `PARTIAL_SEEDS`. Chọn epoch theo quy tắc dev đã khóa. Báo từng seed và mean ± std (`ddof=1`, n = 3).

**Đầu ra:** `scripts/69_bootstrap_frozen_results.py`, `scripts/70_prepare_multiseed_kaggle.py`, config overlay tại `configs/modeling/sprint04/`, `tests/test_group1_reliability.py`; `data/processed/evaluation/sprint04/reliability_20261014_v1/`; báo cáo `11_reliability_results.md`.

**Kỳ vọng trung thực (suy luận):** với 100 mẫu và chênh 1 span, CI của PCRF và DYN gần như chắc chắn chồng nhau. Kết luận hợp lệ là "không phân biệt được", không phải "tương đương".

### WP4 — Thí nghiệm rẻ trên CPU: H2, H3, E1, H4 [Nên]

Mô hình chính: CRF-INDEP (huấn luyện lại vài giây); HEUR-JW chạy thêm ở các phép nhiễu lúc test. Siêu tham số CRF giữ nguyên cấu hình đã chọn ở Sprint 3 cho mọi điều kiện.

| TN | Thiết kế | Đối chứng bắt buộc | Giới hạn phải ghi |
|---|---|---|---|
| H3 | Dựng lại chuỗi test từ gold span theo thứ tự đảo (lớn→nhỏ) và 3 hoán vị ngẫu nhiên có seed; tính lại offset | Chuỗi dựng lại theo **thứ tự gốc** để tách ảnh hưởng của việc đổi dấu phân cách | Chuỗi dựng lại không còn nguyên văn; chỉ kiểm tính bền với thứ tự |
| E1 | 2×2: giữ/bỏ dấu phẩy × giữ/hạ chữ hoa; hai chế độ: nhiễu chỉ lúc test, và huấn luyện + test cùng điều kiện | Điều kiện gốc | Offset phải được ánh xạ lại và kiểm khả nghịch |
| H2 | CRF huấn luyện trên train, so với train + N địa chỉ thiếu trường (Data 04 qua `leak_guard`, xử lý F8); đánh giá bằng **scorer 5 trường** trên phần Data 04 giữ lại và trên 20 mẫu `04_missing` của test | Cùng kích thước tăng cường nhưng bằng địa chỉ đầy đủ (tách tác dụng của "thêm dữ liệu") | Nhãn Data 04 là silver từ generator; 20 mẫu test quá ít |
| H4 | F1 theo nhóm nhãn: hành chính / đường sá / mốc / khác, từ prediction đã freeze, kèm CI | — | Nhóm mốc `NOT_EVALUABLE_NO_GOLD_SUPPORT` |

**Đầu ra:** `scripts/71_run_cpu_hypothesis_experiments.py`, `src/evaluation/perturbations.py`, `tests/test_group1_cpu_experiments.py`; `data/processed/evaluation/sprint04/cpu_hypotheses_20261015_v1/`; báo cáo `12_cpu_hypothesis_results.md` với bốn bảng, kể cả kết quả âm.

### WP5 — Ablation thay cho adapter và tuyên bố về H1 [Nên]

- Ghép cặp DYN bật/tắt ràng buộc trên: test, dev, track 5 trường, từng seed của WP3b, và `t1_stress_v1` (phần `moi`, nơi ràng buộc cấm `QuanHuyen` mới có cơ hội tác dụng).
- Ablation nguồn T1 cho ràng buộc: (a) đầu T1 của DYN, (b) T1 của HEUR-JW, (c) T1 gold làm **oracle**, ghi nhãn rõ là cận trên và không phải kết quả mô hình. Mục đích: ràng buộc có thể giúp tới đâu nếu T1 hoàn hảo.
- Đếm "dư địa": số mẫu `moi` mà mô hình không ràng buộc dự đoán `QuanHuyen`. Nếu dư địa bằng 0 thì ràng buộc không có gì để sửa; nêu đúng như vậy.
- Mục trung thực: **H1 `NOT_TESTABLE`** vì không có gazetteer adapter hay type adapter nào được hiện thực; thứ đã kiểm là "mask T1 + giải mã có ràng buộc". Không diễn giải ablation này như bằng chứng về adapter.

**Đầu ra:** `scripts/72_run_constraint_ablation.py`; `data/processed/evaluation/sprint04/constraint_ablation_20261017_v1/`; báo cáo `13_constraint_ablation_and_h1.md`. Phụ thuộc WP3b và WP2.

### WP6 — Tổng hợp

`14_group1_summary.md`: một bảng giả thuyết (H1–H5, E1–E4) × trạng thái × bằng chứng; cập nhật `docs/data_quality.md`, README và mục 9 của `AGENTS.md`; chạy toàn bộ bộ test.

## 4. Thứ tự, phụ thuộc và lịch

```text
WP0 ─┬─ WP1 (T2)  ───────────────┐
     ├─ WP3a (CI) ───────────────┤
     ├─ WP4 (CPU) ───────────────┼─ WP6
     ├─ WP2-A ─ WP2-B ─┐         │
     └─ WP3b (đa seed) ─┴─ WP5 ───┘
```

| Tuần | Việc | Cổng |
|---|---|---|
| 8 (đang chạy) | WP0 — **đã nghiệm thu 13/10**; WP1 (T2) | Tái lập các số đã đo ở F1–F3 trước khi viết hệ thống |
| 9 | WP2 (T1, H5); viết mục T2 của chương kết quả | Chọn biến thể bằng dev trước khi chấm test |
| 10 | WP3: CI trên prediction đã freeze, rồi đa seed chạy **cục bộ trên CPU** (6 luồng, khoảng 15–30 phút/lượt, đo 13/10); Kaggle chỉ là dự phòng | Tái lập đúng điểm Sprint 3 trước khi báo CI |
| 11 | WP4 (H2, H3, E1, H4); WP5; WP6 | Mốc giữa kỳ: T0/T1/T2 đều có bảng |

WP3 phần CI chỉ cần CPU và không phụ thuộc WP1/WP2, nên có thể kéo lên tuần 8–9 nếu cần số có khoảng tin cậy sớm.

Các agent ghi vào tập file riêng (bảng mục 3), không hai agent nào cùng sửa một file. Chỉ WP6 sửa `data_quality.md`, README và `AGENTS.md`.

## 5. Quy tắc chung cho mọi gói việc

1. Tuân thủ `AGENTS.md`: WSL, không cài thư viện mới. `~/.venv_dacn` không có `pycrfsuite` hay `torch`; CRF chạy bằng `data/interim/evaluation/sprint03/runtime_py311`, neural CPU bằng `data/interim/modeling/sprint03/runtime_neural_d_v1`, mỗi loại một tiến trình riêng (chi tiết trong Khối chung của prompt). Ngoài ra: `pathlib`, seed cố định, CSV `utf-8-sig`, tên hàm/biến tiếng Anh, giữ tên cột tiếng Việt.
2. Không sửa `data/raw/`, `third_party/`, gold, split, gazetteer, checkpoint, prediction hay evidence đã có hash. Đầu ra mới vào thư mục có version; từ chối ghi đè.
3. Suy luận chỉ nhận văn bản. Metadata, `GT_*`, `KieuLai`, `LoaiAnhXa` chỉ dùng ở phía chấm điểm.
4. Không chọn mô hình, seed, ngưỡng, luật bằng test Sprint 3. Luật mặc định và danh sách hệ thống phải được ghi vào `run_manifest.json` trước khi chấm.
5. Quản trị nhẹ: mỗi run một `run_manifest.json` (hash đầu vào, hash mã, seed, phiên bản luật, thời gian). Không tạo thêm lớp ledger/audit mới.
6. Kết quả âm và `NOT_EVALUABLE` là đầu ra hợp lệ; ghi mẫu số và support cạnh mọi tỷ lệ.
7. Hành động ra ngoài (upload/submit Kaggle) chỉ làm sau khi chủ dự án đồng ý trong phiên.

## 6. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Huấn luyện CPU chậm hơn ước lượng | Đo epoch đầu rồi cập nhật; ưu tiên seed 1337 của hai mô hình → `DYN-T1-AUG` → seed 2025; chuyển Kaggle nếu một lượt vượt 1 giờ. Phần thiếu ghi `PARTIAL_SEEDS` |
| T2 trên Data 07 quá dễ do F3 | Báo thêm điều kiện pipeline, chiều mới→cũ và phân tích đồ thị; nêu rõ tính vòng lặp |
| `Lai` F1 tăng nhờ học mẫu sinh (F5) | Báo riêng `t1_synth_eval` tách nhóm; test Sprint 3 chỉ là số phụ |
| CI rộng làm mất "người thắng" | Chấp nhận; viết kết luận theo CI |
| `vietnamadminunits` gọi geocoder mạng | Tắt geocoder, ghi nhánh fallback; không gọi dịch vụ ngoài |

## 7. Lịch điều phối còn lại (lập 14/10/2026)

Vòng lặp cho mỗi gói: phiên điều phối rà prompt trên dữ liệu thật → phiên hiện thực → phiên review độc lập → sửa theo review → phiên điều phối commit. Chủ dự án duyệt ở các cổng ghi trong bảng.

**Mô hình theo vai (chủ dự án chốt 14/10):**

| Vai | Mô hình | Ghi chú |
|---|---|---|
| Điều phối, rà prompt | Opus 5.5 | Phiên giữ bối cảnh và các số đã đo |
| Hiện thực gói đã đặc tả kỹ (WP2 Tầng 2, WP4, WP6) | Sonnet 5.5, mức high | Tiết kiệm token |
| Hiện thực gói nặng thiết kế (WP5) | Opus 5.5 | Xem lại khi tới lượt |
| **Mọi phiên review** | **Opus 5.5, mức medium** | Áp dụng từ review WP3b trở đi; review WP3a đã khởi động bằng Sonnet high trước quyết định này và không chạy lại |

**Cập nhật 15/10/2026:** bước 1–15 đã xong và commit (WP0 `05aba52`, WP1 `e199299`, WP2 `3c06f5b`, WP3a `5748a1f`, WP3b `59b3dad`, WP2b `71c48c2`, WP4 `7e12c70`, WP5 `d16e83e`); WP6 đã hiện thực (báo cáo `14_group1_summary.md`), chờ review độc lập. Cột "Trạng thái" trong bảng dưới ghi từng bước; phần còn lại của mục này giữ nguyên như lúc lập 14/10.

**Trạng thái đầu vào (lúc lập 14/10):** WP0, WP1, WP2 (Tầng 1) đã review và commit. WP3a commit `5748a1f`, review đang chạy. WP3b commit `59b3dad` (đủ 6 lượt trên CPU), **chưa review**. Bảy checkpoint `best.pt` huấn luyện trên CPU nằm ở `data/interim/modeling/sprint04/multiseed_20261015_v1/` (3,7 GB).

| Bước | Việc | Phiên / mô hình | Điều kiện bắt đầu | Cổng của chủ dự án | Trạng thái (15/10/2026) |
|---|---|---|---|---|---|
| 1 | Nhận phán quyết review WP3a; gửi danh sách sửa cho phiên WP3a nếu có | Điều phối | Review WP3a xong | Duyệt phán quyết | Xong — review WP3a `859c224`: chấp nhận có điều kiện |
| 2 | Review độc lập WP3b | Review, Opus 5.5 medium | Có thể chạy song song với bước 1 (chỉ đọc) | Bấm thẻ khởi động | Xong — review WP3b, commit `70688a0` |
| 3 | Sửa theo review WP3b; commit | Phiên WP3 + điều phối | Bước 2 xong | Duyệt phán quyết | Xong — sửa báo cáo 11 và 10, commit `70688a0` |
| 4 | Rà và viết prompt "WP2 Tầng 2 trên checkpoint cục bộ" | Điều phối | Bước 3 xong (cần biết WP3b đứng vững) | — | Xong — prompt WP2b, commit `ab09687` |
| 5 | Hiện thực WP2 Tầng 2 | Hiện thực, Sonnet 5.5 high | Bước 4 | Bấm thẻ khởi động | Xong — commit `71c48c2` |
| 6 | Review WP2 Tầng 2 | Review, Opus 5.5 medium | Bước 5 xong | Bấm thẻ; duyệt phán quyết | Xong — chấp nhận có điều kiện, commit `71c48c2` |
| 7 | Cập nhật báo cáo 10 (bảng H5, câu về tính không ổn định theo seed của T1); commit | Phiên WP2 Tầng 2 + điều phối | Bước 6 | — | Xong — báo cáo 10 mục 11, commit `71c48c2` |
| 8 | Rà prompt WP4 trên dữ liệu thật | Điều phối | Bước 7 xong (một phiên ghi mã tại một thời điểm) | — | Xong — prompt WP4, commit `9e372e2` |
| 9 | Hiện thực WP4 (H2, H3, E1, H4) | Hiện thực, Sonnet 5.5 high | Bước 8 | Bấm thẻ khởi động | Xong — commit `7e12c70` |
| 10 | Review WP4 | Review, Opus 5.5 medium | Bước 9 xong | Bấm thẻ; duyệt phán quyết | Xong — chấp nhận có điều kiện, commit `7e12c70` |
| 11 | Sửa theo review; commit | Phiên WP4 + điều phối | Bước 10 | — | Xong — sửa báo cáo 12, commit `7e12c70` |
| 12 | Rà và viết prompt WP5 (ablation ràng buộc bằng giải mã lại) | Điều phối | Bước 11 xong | — | Xong — commit `9908769` |
| 13 | Hiện thực WP5 | Hiện thực | Bước 12 | Bấm thẻ khởi động | Xong — commit `d16e83e` |
| 14 | Review WP5 | Review, Opus 5.5 medium | Bước 13 xong | Bấm thẻ; duyệt phán quyết | Xong — chấp nhận có điều kiện (ba đoạn diễn giải đã sửa), commit `d16e83e` |
| 15 | Rà và viết prompt WP6 | Điều phối | Bước 14 xong | — | Xong — commit `a348d1c` |
| 16 | Hiện thực WP6 (báo cáo 14, script 73, cập nhật tài liệu trạng thái) | Hiện thực, Sonnet 5.5 high | Bước 15 | Bấm thẻ khởi động | Hiện thực xong 15/10/2026; chưa commit, chờ review |
| 17 | Review WP6: đối chiếu báo cáo 14 với các báo cáo gốc | Review, Opus 5.5 medium | Bước 16 xong | Bấm thẻ; duyệt phán quyết | Chưa làm |

**Nội dung của bước 4–5 (WP2 Tầng 2).** Dùng lại `scripts/68b_run_t1_neural_local.py` và đầu vào đã lưu ở `data/processed/evaluation/sprint04/t1_h5_20261015_v1/tier2_inputs/`, thay checkpoint Sprint 3 (không nạp được trên CPU) bằng `dyn_seed42/checkpoints/best.pt` và `pcrf_seed42/checkpoints/best.pt` của WP3b. Kết quả ghi vào thư mục run mới, không ghi đè `t1_h5_20261015_v1`. Báo cả ba seed của DYN nếu thời gian cho phép, vì WP3b cho thấy T1 của DYN phụ thuộc seed rất mạnh; nếu chỉ chạy seed 42 thì ghi rõ. Mọi số phải mang nhãn "checkpoint huấn luyện lại trên CPU cục bộ, không phải checkpoint đã khóa của Sprint 3". Điều cần rà ở bước 4: `68b` có nhận đường dẫn checkpoint qua tham số không hay phải sửa; adapter có nạp được checkpoint cục bộ với resource lock cục bộ không (WP3b đã suy luận test bằng chính các checkpoint này, nên kỳ vọng là được).

**Nội dung cần rà ở bước 8 (WP4), trước khi mở phiên.** Các giả định của khối WP4 hiện chưa được kiểm trên dữ liệu:
- CRF-INDEP huấn luyện lại ở điều kiện gốc có tái lập test T0 F1 0,9076 không (đường dẫn checkpoint và siêu tham số: `crf_followup_20261003_v1/ctx1_c10.1_c21`; `feature_version` trong `model_metadata.json`).
- Runtime CRF không có numpy/pandas: huấn luyện và suy luận CRF phải là tiến trình riêng.
- H2: sau `leak_guard` và sau khi loại dòng có ngõ/hẻm và dòng `UNRESOLVED`, Data 04 còn bao nhiêu dòng để chia `aug_train` / `heldout_missing`. WP2 cho thấy bước loại theo lãnh thổ của dev/test cắt rất mạnh (2.531 → 854 dòng), nên N = 120 và 240 có thể không đạt.
- H3 và E1: phép dựng lại chuỗi và ánh xạ offset có khả nghịch trên toàn bộ gold không (số span lồng nhau, số mẫu có văn bản ngoài span).
- H4: dùng lại biểu diễn theo mẫu của `src/evaluation/frozen_reliability.py` (WP3a) thay vì viết lại.

**Rủi ro vận hành.**
- Giới hạn sử dụng: phiên hiện thực WP2 đã dừng giữa chừng một lần. Mọi prompt giữ yêu cầu "dừng ở mốc sạch và ghi rõ còn gì".
- Ứng dụng không cho phiên điều phối tự mở phiên mới trong lượt do thông báo kích hoạt; khi đó phiên mới là thẻ đề xuất và chủ dự án phải bấm.
- Phiên review không được sửa file của gói và không được commit (đã ghi vào `07b`); nếu review và hiện thực cùng do một phiên làm thì phần sửa không còn được kiểm độc lập.
- Ổ D còn khoảng 27 GB; WP2 Tầng 2 và WP4 không huấn luyện mô hình neural nên không tăng đáng kể.
