# 31. A1 — T1-PIPE-CTX: gỡ tên phường trùng giữa hai hệ bằng ngữ cảnh

**Ngày chạy:** 21/10/2026. **Run:** `data/processed/evaluation/sprint04/t1_context_20261021_v1/`. **Mã:** `src/evaluation/t1_context.py`, `scripts/85_run_t1_context.py`, `tests/test_t1_context.py`.
**Phạm vi:** khối A1 của [17h](prompts/17h_agent_prompts_improve_batch1.md). Tập tổng hợp và Data 06 là stress track; mọi số trên test Sprint 3 là `POST_HOC_SECONDARY`. Không có gì được chọn bằng test.

## 1. Trạng thái và kết luận

| Đầu ra | Trạng thái |
|---|---|
| Tái lập các số "đo 21/10" | PASS (mục 2) |
| Bốn biến thể luật, chọn trên `t1_synth_dev`, khai báo trong `run_manifest.json` trước khi chấm tập khác | PASS — chọn CTX-V3 |
| Chấm `t1_synth_eval`, `t1_data06_heldout`, test Sprint 3 với span HEUR-JW, CRF-INDEP, ORACLE | PASS |
| Mục tiêu "tăng `Lai` recall ở 'C và D' mà không giảm accuracy moi/cu" | **NEGATIVE_RESULT** |

**Kết luận: không cải thiện.** T1-PIPE-CTX nâng `Lai` recall trên các tập stress rất mạnh (data06 0,295 → 0,903; "C và D" 3/355 → 354/355). Nhưng luật làm nên phần tăng đó (`R_HOMONYM`) chỉ là một ưu tiên cho cách đọc lai khi chuỗi đọc được theo cả hai hệ; nó đổi sai cả 11/11 mẫu cu có tên phường trùng trên test Sprint 3 (accuracy 0,922 → 0,750, Δ −0,171 [−0,365; −0,028], McNemar 0/11, p = 0,00098) và 18/53 trên `synth_eval`. Điều kiện "không giảm accuracy cu" không đạt. Phần tăng trên stress track chỉ cho thấy luật khớp cách generator gán nhãn, không cho thấy văn bản phân biệt được hai cách đọc (mục 6).

## 2. Tái lập trước khi làm

Mọi số khớp (kiểm bằng script, lưu ở `reproduction_checks` của manifest):

- Tập T1: `t1_synth_dev` 273 (cu 8 / moi 29 / `Lai` 236), `t1_synth_eval` 2.195, `t1_data06_heldout` 580, `t1_synth_train` 105; SHA-256 khớp manifest của `t1_sets_20261015_v1`.
- `scoring_gold.csv` của WP2 (hash khớp): synth_eval cu 987 / `Lai` 879 / moi 329; data06 `Lai` 580; s3_test cu 47 / moi 12 / `Lai` 5.
- Chạy lại HEUR-JW trên văn bản: trùng prediction WP2 ở 2.195/2.195 (synth_eval) và 580/580 (data06); accuracy synth_eval 1.093/2.195 = 0,498, data06 `Lai` recall 171/580 = 0,295; "C và D" 3/355, "C không D" 168/225.
- T1-PIPE trên span CRF-INDEP (file span của WP2, hash khớp): trùng T1-PIPE-CRF của WP2 ở 2.195/2.195 và 580/580; trên test, T1-PIPE với span đã freeze của HEUR-JW và CRF-INDEP trùng WP2 100/100. T1-PIPE-PCRF/-DYN 62/64 = 0,969 và T1-FEAT 0,8925 / 0,548 đọc lại từ prediction WP2 (không chạy lại).
- Thẻ tình huống tính lại bằng `SituationTagger` trùng WP2 ở 2.195/2.195 và 580/580.
- `resolve_items` (bản giữ ứng viên của vòng duyệt `pipe_predict`) cho cùng T1 với `pipe_predict` ở mọi mẫu của cả ba nguồn span.

**Mốc test:** lúc bắt đầu 680 test, 666 PASS / 14 SKIP / 0 FAIL. Khác mốc 674 / 666 / 8 của 17h vì phiên A3 đã thêm `tests/test_tier2_h3_e1.py` (6 test, đều SKIP lúc đo); số PASS không đổi.

## 3. Luật và cách chọn (viết trước khi chấm tập khác)

Ba luật, chỉ đọc văn bản, offset/nhãn span và gazetteer đã khóa `s3_v4_nso_dual_snapshot` (`entities.csv`, `edges.csv`). Không đọc `gold_*`, `KieuLai` hay thẻ tình huống.

| Luật | Điều kiện | Quyết định |
|---|---|---|
| `R_PROV` | Một quận/huyện cũ (span, hoặc đoạn văn bản có tiền tố cấp huyện mà không span nào phủ) mà **mọi** cách đọc đều nằm ngoài tỉnh cũ mang tên tỉnh đã viết, nhưng nằm trong tỉnh mới mang tên đó (theo `edges.csv`) | tỉnh = moi, huyện = cu |
| `R_SHAPE` | Span phường có ứng viên ở cả hai hệ, chuỗi không có dấu vết cấp huyện nào (cấu trúc hai cấp của hệ mới) | phường = moi |
| `R_HOMONYM` | Span phường có ứng viên ở cả hai hệ, đứng cạnh một quận/huyện cũ đã giải, và có cạnh nối một phường cũ của huyện đó với phường mới cùng tên | phường = moi |

Sau luật, quy tắc gộp của T1-PIPE giữ nguyên (cu + moi → `Lai`). `R_HOMONYM` không dựa trên bằng chứng: trong tình huống này cách đọc "toàn cũ" cũng nhất quán với gazetteer; luật là một ưu tiên khai báo trước.

Biến thể: CTX-V1 = `R_PROV`; CTX-V2 = `R_PROV` + `R_SHAPE`; CTX-V3 = cả ba; CTX-V4 = `R_HOMONYM`. Luật chọn (khai báo trước, `SELECTION_RULE`): trên `t1_synth_dev` với span HEUR-JW, biến thể chỉ hợp lệ nếu recall cu và recall moi không thấp hơn T1-PIPE; trong các biến thể hợp lệ lấy `Lai` recall cao nhất, rồi macro-F1, rồi ít luật hơn.

| Dev (273) | Accuracy | Macro-F1 | Recall cu (8) | Recall moi (29) | Recall `Lai` (236) |
|---|---|---|---|---|---|
| T1-PIPE | 0,355 | 0,264 | 0,875 | 0,172 | 0,360 |
| CTX-V1 | 0,462 | 0,349 | 0,875 | 0,172 | 0,483 |
| CTX-V2 | 0,549 | 0,579 | 0,875 | 1,000 | 0,483 |
| **CTX-V3 (chọn)** | 0,795 | 0,684 | 0,875 | 1,000 | 0,767 |
| CTX-V4 | 0,601 | 0,381 | 0,875 | 0,172 | 0,644 |

Cả bốn biến thể đều hợp lệ. Lý do chọn CTX-V3: `Lai` recall dev cao nhất. **Giới hạn của việc chọn:** dev chỉ có 8 mẫu cu và mẫu cu của dev hầu như không có phường trùng tên, nên rào chắn cu không đo được tác hại của `R_HOMONYM`. Rào chắn được giữ đúng như khai báo, không sửa sau khi thấy kết quả. CRF-INDEP không có span dev (không chạy lại CRF), nên biến thể chọn trên span HEUR-JW được áp nguyên cho CRF-INDEP.

## 4. Bảng trước/sau theo tập

CI: cluster bootstrap theo cụm của WP2 (`admin_group_key`), B = 10.000, seed 20261021. Δ: T1-PIPE-CTX − T1-PIPE trên **cùng** span, bootstrap ghép cặp theo cụm; McNemar chính xác (b = chỉ CTX đúng, c = chỉ PIPE đúng). Bảng đầy đủ: `tables/main.csv`.

### 4.1 Span HEUR-JW

| Tập | Hệ | Accuracy [CI] | Macro-F1 [CI] | Recall cu / moi | `Lai` đúng/support, recall [CI] | Abstain | Δ accuracy [CI] | McNemar b/c, p |
|---|---|---|---|---|---|---|---|---|
| `synth_eval` (2.195; 365 cụm) | T1-PIPE | 0,498 [0,333; 0,720] | 0,397 [0,271; 0,569] | 0,835 / 0,030 | 259/879 = 0,295 [0,123; 0,583] | 471 | — | — |
| | **CTX** | 0,853 [0,783; 0,892] | 0,868 [0,730; 0,903] | 0,800 / 1,000 | 754/879 = 0,858 [0,747; 0,919] | 57 | +0,355 [0,104; 0,529] | 814/34, p < 1e-190 |
| data06 (580; 48 cụm) | T1-PIPE | 0,295 [0,132; 0,622] | `NOT_EVALUABLE_SINGLE_CLASS` | – | 171/580 = 0,295 | 0 | — | — |
| | **CTX** | 0,903 [0,866; 0,942] | – | – | 524/580 = 0,903 | 0 | +0,609 [0,292; 0,769] | 353/0 |
| data06, nhóm chưa thấy (553; 34 cụm) | T1-PIPE / CTX | 0,271 → 0,906 | – | – | 150 → 501 / 553 | 0 | +0,635 [0,321; 0,793] | 351/0 |
| Test Sprint 3 (64; 33 cụm) `POST_HOC_SECONDARY` | T1-PIPE (= HEUR-JW) | 0,922 [0,838; 0,979] | 0,925 [0,824; 0,993] | 0,936 / 0,833 | 5/5 (P 0,833) | 3 | — | — |
| | **CTX** | 0,750 [0,552; 0,896] | 0,710 [0,490; 0,870] | 0,702 / 0,833 | 5/5 (P 0,278) | 2 | **−0,171 [−0,365; −0,028]** | 0/11, p = 0,00098 |

Δ macro-F1: synth_eval +0,470 [0,188; 0,601]; test −0,215 [−0,410; −0,053].

### 4.2 Span CRF-INDEP

| Tập | T1-PIPE accuracy | CTX accuracy [CI] | Recall cu PIPE → CTX | `Lai` recall PIPE → CTX | Δ accuracy [CI] | McNemar b/c |
|---|---|---|---|---|---|---|
| `synth_eval` | 0,498 | 0,853 [0,783; 0,892] | 0,840 → 0,812 | 0,291 → 0,844 | +0,354 [0,103; 0,529] | 806/28 |
| data06 | 0,295 | 0,903 [0,866; 0,942] | – | 0,295 → 0,903 | +0,609 [0,292; 0,769] | 353/0 |
| Test Sprint 3 `POST_HOC_SECONDARY` | 0,938 | 0,766 [0,556; 0,920] | 0,915 → 0,681 | 1 → 1 (P 1,000 → 0,313) | **−0,171 [−0,365; −0,028]** | 0/11, p = 0,00098 |

Macro-F1 test 0,985 → 0,749 (Δ −0,236 [−0,418; −0,052]).

### 4.3 ORACLE span — cận trên, không thuộc bảng so sánh hệ

Span lấy từ trường gold (tổng hợp) hoặc span T0 gold (test). T1-PIPE / CTX: synth_eval 0,497 → 0,862; data06 0,295 → 0,903; test 0,969 → 0,813 (Δ −0,156 [−0,352; 0,000], McNemar 1/11). Với span hoàn hảo, luật vẫn đổi sai đúng 11 mẫu cu của test: tác hại không đến từ lỗi tách span.

## 5. Theo thẻ tình huống (span HEUR-JW; số đúng T1-PIPE → CTX / n)

| Tập | Nhóm | n | T1-PIPE | CTX | Được sửa | Bị làm hại |
|---|---|---|---|---|---|---|
| `synth_eval` | C và D | 520 | 10 | 491 | 481 | 0 |
| | C không D | 359 | 249 | 263 | 14 | 0 |
| | cu có D | 53 | 51 | 33 | 0 | **18** |
| | cu không D | 934 | 773 | 757 | 0 | **16** |
| | moi (B; 321 có D) | 329 | 10 | 329 | 319 | 0 |
| | A | 15 | 15 | 15 | 0 | 0 |
| | NONE | 920 | 759 | 743 | 0 | 16 |
| data06 | C và D | 355 | 3 | 354 | 351 | 0 |
| | C không D | 225 | 168 | 170 | 2 | 0 |
| Test Sprint 3 | cu có D | 11 | 11 | **0** | 0 | **11** |
| | cu không D | 36 | 33 | 33 | 0 | 0 |
| | moi | 12 | 10 | 10 | 0 | 0 |
| | C không D (cả 5 `Lai`) | 5 | 5 | 5 | 0 | 0 |
| | A / B / NONE | 8 / 11 / 29 | 8 / 10 / 25 | 8 / 10 / 25 | 0 | 0 |

Bảng đủ cho ba nguồn span: `tables/by_situation.csv`. Test Sprint 3 vẫn không có mẫu "C và D" nên không đo được phần cải thiện ở đó.

## 6. Chỗ luật làm hại

Đếm theo luật đã kích hoạt (`tables/harm_transitions.csv`, `tables/harm_summary.csv`; span HEUR-JW):

| Tập | cu → `Lai` sai (`R_HOMONYM` / `R_SHAPE`) | cu `khong_ro` → moi (sai vẫn sai, `R_SHAPE`) | moi → `Lai` | Mẫu được sửa |
|---|---|---|---|---|
| `synth_eval` | 34 (26 / 8) | 94 | 0 | 814 (`Lai` 495, moi 319) |
| data06 | – | – | – | 353 |
| Test Sprint 3 | 11 (11 / 0) | 1 | 1 (moi bị PIPE gán cu, CTX gán `Lai`; sai vẫn sai) | 0 |

Span CRF-INDEP: `synth_eval` cu → `Lai` 28 (đều `R_HOMONYM`), test 11. ORACLE: 27 và 11.

Mười một mẫu cu bị hại trên test chỉ thuộc 4 cụm phường của Bắc Ninh (Kinh Bắc, Phương Liễu, Võ Cường, Vũ Ninh). McNemar tính ở mức mẫu nên coi 11 mẫu là độc lập; thước đo chính là CI bootstrap theo cụm (Δ −0,171 [−0,365; −0,028]). Các mẫu này đều là chuỗi cu thật có tên phường trùng giữa hai hệ, dạng "…, Phường Phương Liễu, Thị xã Quế Võ, Bắc Ninh" và "…, Phường Võ Cường, Thành phố Bắc Ninh, Bắc Ninh". Data06 chứa đúng dạng chuỗi ấy với nhãn `Lai` (ví dụ "6, Ngõ 42 Phố Trần Bình Trọng, Phường Phương Liễu, Thị xã Quế Võ, Bắc Ninh", `C1_PhuongMoi_QuanCu_TinhCu`). Cùng một cấu trúc văn bản mang nhãn ngược nhau tùy nguồn, nên không luật nào chỉ đọc văn bản và gazetteer lấy được cả hai. `R_HOMONYM` chọn cách đọc của generator, vì vậy thắng trên stress track và thua trên test. Điều này khớp nhận xét ở báo cáo 10 §3 và §9.4: nhãn `Lai` của các chuỗi trùng danh pháp là nhãn theo cách sinh; 22 chuỗi data06 trùng nguyên một địa chỉ cu của Data 03.

## 7. Phân tích phụ sau khi khóa (không phải kết quả chính)

`tables/variants_diagnostic.csv` chấm cả bốn biến thể trên span HEUR-JW **sau** khi manifest đã khóa lựa chọn. Đây là số `NOT_SELECTED_DIAGNOSTIC`: không dùng để chọn lại và không thay kết luận ở mục 1.

| Biến thể | `synth_eval` acc / recall cu / moi / `Lai` | `synth_eval` macro-F1 | data06 `Lai` recall | Test acc / recall cu | Test macro-F1 |
|---|---|---|---|---|---|
| T1-PIPE | 0,498 / 0,835 / 0,030 / 0,295 | 0,397 | 0,295 | 0,922 / 0,936 | 0,925 |
| CTX-V1 (`R_PROV`) | 0,511 / 0,835 / 0,030 / 0,328 | 0,411 | 0,298 | 0,922 / 0,936 | 0,925 |
| CTX-V2 (+`R_SHAPE`) | 0,653 / 0,827 / 1,000 / 0,328 | 0,680 | 0,298 | 0,922 / 0,936 | 0,890 |
| CTX-V3 (chọn) | 0,853 / 0,800 / 1,000 / 0,858 | 0,868 | 0,903 | 0,750 / 0,702 | 0,710 |
| CTX-V4 (`R_HOMONYM`) | 0,698 / 0,809 / 0,030 / 0,825 | 0,591 | 0,900 | 0,750 / 0,702 | 0,726 |

Trên span HEUR-JW, hai luật có căn cứ (`R_PROV`, `R_SHAPE`) không đổi mẫu cu nào của test. Dù vậy, macro-F1 test của CTX-V2 vẫn giảm từ 0,925 xuống 0,890 dù accuracy giữ 0,922. Lý do: `R_SHAPE` biến một mẫu moi (vốn đã sai thành cu) thành `Lai`, và một mẫu cu `khong_ro` thành moi. Mỗi lần đổi là sai thành sai, nhưng làm giảm precision của `Lai` và moi. Trên `synth_eval`, `R_SHAPE` vẫn đổi 8 mẫu cu thành `Lai` sai, vì phường được đọc là moi trong khi tỉnh chỉ khớp hệ cũ. Hai luật này sửa moi `khong_ro` (319/329) và một phần nhỏ `Lai` không thuộc D. Chúng không chạm tới nhóm "C và D". Toàn bộ phần tăng ở "C và D" đến từ `R_HOMONYM`. Nếu muốn dùng CTX-V2 làm hệ thì phải chọn lại trên một dev khác có đủ mẫu cu; ở run này nó không phải biến thể được chọn.

## 8. Giới hạn

1. Data06, `synth_eval` và 5 mẫu `Lai` của test đến từ cùng generator `generate_hybrid_addresses` trên cùng nguồn OSM (báo cáo 14 d4). Mọi cải thiện trên chúng chưa chứng minh tổng quát sang địa chỉ lai do người viết; ở đây cải thiện còn đi kèm tác hại đo được trên địa chỉ cu thật.
2. Dev dùng để chọn có 8 mẫu cu và gần như không có cu trùng tên phường, nên rào chắn chọn không có sức phân biệt với `R_HOMONYM` (suy luận từ việc rào chắn cho qua cả bốn biến thể; recall cu dev 7/8 ở mọi biến thể).
3. Test Sprint 3 chỉ có 11 mẫu cu có D và không có mẫu "C và D"; CI test rộng (33 cụm) và là `POST_HOC_SECONDARY`.
4. Thẻ D chỉ khớp tên có tiền tố (báo cáo 10 §4). Mẫu cu của `synth_eval` (Data 03) phần lớn không có tiền tố, nên "cu không D" vẫn có 16 mẫu bị `R_HOMONYM`/`R_SHAPE` đổi sai.
5. CRF-INDEP không có span dev và không được chạy lại. Biến thể của nó là biến thể chọn trên HEUR-JW.
6. `run_manifest.json` được ghi một lần lúc `declare()` (status `DECLARED_BEFORE_SCORING`) rồi ghi đè ở cuối (status `COMPLETE`, cùng nội dung khai báo, thêm `outputs`). Vì vậy không còn bản chụp riêng của lúc khai báo. Thứ tự được chứng minh qua `declared_at` < `finished_at` và qua mã, không qua một file riêng. Run sau nên lưu thêm bản chụp lúc khai báo.
7. Gazetteer mã cũ vẫn partial; `edges.csv` là bảng ánh xạ chuẩn 2025, không phải lịch sử hiệu lực pháp lý.

## 9. Tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.85_run_t1_context                    # từ chối ghi đè; --output <thư mục mới> để chạy lại
python -m unittest tests.test_t1_context -v
```

Chạy lại vào thư mục mới cho cùng SHA-256 ở `predictions.jsonl`, `metrics.json` và cả sáu bảng `tables/*.csv`. `run_manifest.json` chỉ khác ở `declared_at` và `finished_at`. Bộ test sau gói: xem mục 10.

Đầu ra: `run_manifest.json` (biến thể, luật chọn, các lần thử trên dev, biến thể chọn và lý do, khai báo trước khi chấm; SHA-256 đầu vào và mã; kiểm tái lập; số dòng), `predictions.jsonl` (17.250 dòng = 3 nguồn span × 2 hệ × 2.875 mẫu, kèm luật đã kích hoạt), `metrics.json`, `tables/main.csv` (24 × 43), `by_situation.csv` (144 × 13), `harm_transitions.csv` (38 × 9), `harm_summary.csv` (27 × 14), `dev_selection.csv` (5 × 18), `variants_diagnostic.csv` (15 × 21). Mọi CSV đều UTF-8-sig, không có dòng trùng.

## 10. Bộ test

Sau gói (`~/.venv_dacn`, 21/10/2026): 695 test, 681 PASS / 14 SKIP / 0 FAIL, tức 680 lúc bắt đầu cộng 15 test của `tests/test_t1_context.py`, đều PASS khi đã có thư mục run. Số PASS cũ (666) không đổi.
