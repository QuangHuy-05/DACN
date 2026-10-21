# 32. Tầng 2 của WP4: H3 và E1 trên PHOBERT-CRF và PROPOSED-DYN (gói A3)

**Ngày chạy:** 21/10/2026 (UTC 01:30–02:06). **Nhãn bắt buộc:** mọi số neural ở đây là `LOCAL_CPU_RETRAINED` (6 checkpoint huấn luyện lại trên CPU cục bộ của WP3b, `multiseed_20261015_v1`), không phải checkpoint Kaggle khóa của Sprint 3.
**Căn cứ:** báo cáo 12 §5 (Tầng 2 `NOT_RUN` do cổng đĩa), prompt A3 trong `17h_agent_prompts_improve_batch1.md`. Test Sprint 3 đã bị quan sát: mọi số dưới đây là **phân tích độ bền hậu nghiệm**, không dùng để chọn gì.
**Mã:** không sửa mã. Chạy nguyên `scripts/71_run_cpu_hypothesis_experiments.py` (lệnh `tier2-prepare`, `tier2-run`, `tier2-score`), chỉ đổi tham số thư mục đầu ra. Test mới: `tests/test_tier2_h3_e1.py` (6 test, chỉ đọc run).
**Đầu ra:** `data/processed/evaluation/sprint04/cpu_hypotheses_tier2_20261021_v1/tier2_local_neural/` (`run_manifest.json`, `tier2_metrics.json`, 3 CSV utf-8-sig); prediction và log ở `data/interim/modeling/sprint04/cpu_hypotheses_tier2_20261021_v1/tier2/` (Git bỏ qua). Run cũ `cpu_hypotheses_20261016_v1` không bị ghi.
**Thống kê:** như Tầng 1 — bootstrap percentile 95%, B = 10.000, seed 20261016, ghép cặp theo mẫu (100 mẫu, 446 span). Cột "CI loại 0" đếm số seed có CI ghép cặp của Δ nằm hẳn dưới 0.

## 0. Điều kiện chạy và smoke

| Mục | Kết quả | Trạng thái |
|---|---|---|
| Ổ D trống trước khi chạy | 208 GiB (cổng adapter cần ≥ 20 GiB); không chạm hàm đo dung lượng, không xóa file | PASS |
| Runtime | neural `runtime_neural_d_v1`, `OMP_NUM_THREADS=6`, `MKL_NUM_THREADS=6`, `PYTHONDONTWRITEBYTECODE=1` (đặt trong lệnh và trong `worker_env()` của script 70; worker gọi `torch.set_num_threads(6)`). Số luồng không được ghi vào `run_manifest.json` hay log; bằng chứng ở mức đọc mã và thời gian suy luận (~35 giây/checkpoint) | PASS |
| 9 file đầu vào (`tier2-prepare` mới) | trùng từng byte với 9 file đã chuẩn bị ngày 14/10 trong run cũ | PASS |
| Smoke PCRF seed 42, `original_text` | 100/100 mẫu trùng span và T1 với prediction test WP3b; F1 0,9764 = WP3b seed 42 | PASS |
| Smoke cả 6 checkpoint (kiểm trong `tier2-score`) | 6/6 `spans_equal` và `t1_equal`; F1 `original_text` = bảng b2 của báo cáo 11 ở cả 6 dòng | PASS |
| Lỗi worker | 0 (`blockers_seen_in_worker_logs` rỗng) | PASS |

**Một điểm vận hành:** worker từ chối ghi đè prediction đã có, nên sau smoke thì lệnh `tier2-run` đầy đủ sẽ dừng ở PCRF seed 42 (`original_text.jsonl` đã tồn tại). Tôi không sửa script: PCRF seed 42 chạy 8 điều kiện còn lại, mỗi điều kiện một lần `--only`; 5 checkpoint khác chạy `--only-model/--only-seed`. Mỗi lần nạp lại cùng một checkpoint, nên prediction không phụ thuộc cách chia lệnh (đã kiểm ở §5).

## 1. H3 — thứ tự trường (mốc: chuỗi dựng lại theo thứ tự gốc)

**Bảng Tầng 2, từng checkpoint (F1 / Δ so mốc [CI ghép cặp]):**

| Hệ | Seed | (i) thứ tự gốc, dựng lại | (ii) đảo ngược | hoán vị 42 | hoán vị 1337 | hoán vị 2025 |
|---|---|---|---|---|---|---|
| PHOBERT-CRF | 42 | 0,9798 | 0,4883 / **−0,492** [−0,532; −0,451] | 0,6511 / −0,329 [−0,369; −0,291] | 0,6295 / −0,350 [−0,393; −0,309] | 0,6622 / −0,318 [−0,357; −0,278] |
| PHOBERT-CRF | 1337 | 0,9865 | 0,5987 / **−0,388** [−0,419; −0,357] | 0,6973 / −0,289 [−0,327; −0,253] | 0,6764 / −0,310 [−0,352; −0,269] | 0,7071 / −0,280 [−0,317; −0,241] |
| PHOBERT-CRF | 2025 | 0,9865 | 0,5023 / **−0,484** [−0,520; −0,450] | 0,7080 / −0,279 [−0,312; −0,246] | 0,6584 / −0,328 [−0,367; −0,289] | 0,7067 / −0,280 [−0,319; −0,240] |
| PROPOSED-DYN | 42 | 0,9821 | 0,5947 / **−0,387** [−0,419; −0,357] | 0,6993 / −0,283 [−0,318; −0,250] | 0,6949 / −0,287 [−0,324; −0,252] | 0,7214 / −0,261 [−0,297; −0,225] |
| PROPOSED-DYN | 1337 | 0,9910 | 0,6756 / **−0,315** [−0,348; −0,284] | 0,7619 / −0,229 [−0,263; −0,197] | 0,7486 / −0,242 [−0,280; −0,207] | 0,7950 / −0,196 [−0,232; −0,162] |
| PROPOSED-DYN | 2025 | 0,9843 | 0,5420 / **−0,442** [−0,472; −0,413] | 0,7220 / −0,262 [−0,296; −0,230] | 0,6861 / −0,298 [−0,337; −0,260] | 0,7063 / −0,278 [−0,322; −0,235] |

**Mean ± std theo seed (ddof = 1, n = 3) và so với Tầng 1 (báo cáo 12 §1):**

| Hệ | (i) mốc F1 | Δ đảo ngược | Δ hoán vị (3 seed hoán vị) | CI loại 0 |
|---|---|---|---|---|
| PHOBERT-CRF (Tầng 2) | 0,9843 ± 0,0039 | −0,455 ± 0,058 | −0,299 ± 0,027 / −0,330 ± 0,020 / −0,292 ± 0,022 | 12/12 |
| PROPOSED-DYN (Tầng 2) | 0,9858 ± 0,0046 | −0,382 ± 0,064 | −0,258 ± 0,027 / −0,276 ± 0,030 / −0,245 ± 0,043 | 12/12 |
| CRF-INDEP (Tầng 1) | 0,9329 | −0,716 | −0,478 / −0,506 / −0,468 | 4/4 |
| HEUR-JW (Tầng 1) | 0,9308 | −0,159 | −0,122 / −0,111 / −0,106 | 4/4 |

Theo nhãn (trung bình 3 seed, F1 mốc → đảo ngược): PHOBERT-CRF SoNha 1,000 → 0,084, TinhThanh 0,990 → 0,313, QuanHuyen 0,952 → 0,572, PhuongXa 0,981 → 0,774, TenDuong 0,992 → 0,691, Ngo/Hem 1,000 → 0,932; PROPOSED-DYN cùng mẫu hình (SoNha 0,074, TinhThanh 0,458). Giống CRF ở Tầng 1: mất nặng nhất ở hai đầu chuỗi (số nhà, tỉnh).

Chuỗi gốc (không dựng lại) cho F1 0,9787 ± 0,0030 (PCRF) và 0,9783 ± 0,0111 (DYN), thấp hơn mốc dựng lại khoảng 0,006–0,008; script không tính CI ghép cặp cho cặp này ở Tầng 2, nên chỉ ghi mô tả.

**Đọc:** cả hai mô hình neural phụ thuộc mạnh vào thứ tự trường: đảo ngược còn 0,53 (PCRF) và 0,60 (DYN), xáo ngẫu nhiên còn 0,65–0,74; cả 24 cặp (6 checkpoint × 4 điều kiện, trừ mốc) có CI loại 0. Mức sụt nằm giữa CRF-INDEP và HEUR-JW. PROPOSED-DYN sụt ít hơn PCRF khoảng 0,04–0,07 ở mọi điều kiện, nhưng chênh này nhỏ hơn 2 std theo seed ở điều kiện đảo ngược và không có kiểm định ghép cặp giữa hai hệ, nên **không kết luận** DYN bền hơn.

## 2. E1 — dấu phẩy × chữ hoa, chế độ (a) chỉ nhiễu lúc test (mốc: chuỗi gốc)

Tầng 2 chỉ có chế độ (a); chế độ (b) cần huấn luyện lại neural, ngoài phạm vi A3 (không huấn luyện).

**Bảng Tầng 2, từng checkpoint (F1 / Δ [CI ghép cặp]):**

| Hệ | Seed | gốc | bỏ phẩy, giữ hoa | giữ phẩy, hạ chữ | bỏ phẩy, hạ chữ |
|---|---|---|---|---|---|
| PHOBERT-CRF | 42 | 0,9764 | 0,7506 / −0,226 [−0,270; −0,185] | 0,9009 / −0,076 [−0,111; −0,044] | 0,4605 / −0,516 [−0,583; −0,451] |
| PHOBERT-CRF | 1337 | 0,9775 | 0,7191 / −0,258 [−0,308; −0,212] | 0,9222 / −0,055 [−0,084; −0,029] | 0,3520 / −0,626 [−0,687; −0,560] |
| PHOBERT-CRF | 2025 | 0,9821 | 0,7446 / −0,237 [−0,292; −0,186] | 0,9245 / −0,058 [−0,084; −0,033] | 0,5167 / −0,465 [−0,532; −0,401] |
| PROPOSED-DYN | 42 | 0,9708 | 0,6991 / −0,272 [−0,323; −0,223] | 0,8962 / −0,075 [−0,109; −0,043] | 0,4834 / −0,487 [−0,551; −0,423] |
| PROPOSED-DYN | 1337 | 0,9910 | 0,7349 / −0,256 [−0,306; −0,209] | 0,9323 / −0,059 [−0,085; −0,035] | 0,5381 / −0,453 [−0,519; −0,390] |
| PROPOSED-DYN | 2025 | 0,9730 | 0,7295 / −0,244 [−0,290; −0,198] | 0,9085 / −0,065 [−0,099; −0,032] | 0,5938 / −0,379 [−0,438; −0,321] |

**Mean ± std theo seed và so với Tầng 1 (báo cáo 12 §2, chế độ a):**

| Hệ | gốc | Δ bỏ phẩy | Δ hạ chữ | Δ bỏ phẩy + hạ chữ | CI loại 0 |
|---|---|---|---|---|---|
| PHOBERT-CRF (Tầng 2) | 0,9787 ± 0,0030 | −0,241 ± 0,017 | **−0,063 ± 0,011** | −0,536 ± 0,082 | 9/9 |
| PROPOSED-DYN (Tầng 2) | 0,9783 ± 0,0111 | −0,257 ± 0,014 | **−0,066 ± 0,008** | −0,440 ± 0,055 | 9/9 |
| CRF-INDEP (Tầng 1) | 0,9076 | −0,317 | −0,019 [−0,038; −0,001] | −0,251 | 3/3 |
| HEUR-JW (Tầng 1) | 0,9112 | −0,134 | 0,000 (DEGENERATE) | −0,134 | 2/3 |

Theo nhãn (trung bình 3 seed): bỏ phẩy làm mất chủ yếu TenDuong (PCRF 0,982 → 0,555; DYN 0,975 → 0,507) và PhuongXa (0,98 → 0,61–0,64), SoNha gần như giữ (≥ 0,975). Hạ chữ làm mất ở PhuongXa (0,98 → 0,84–0,85), QuanHuyen (0,94–0,95 → 0,86), TenDuong (→ 0,89–0,92) và Ngo/Hem (support 13), không mất ở SoNha và TinhThanh.

**Đọc:**
1. Bỏ dấu phẩy lúc test làm neural mất 0,24–0,26 F1 (6/6 CI loại 0), cùng bậc với CRF (−0,317) và lớn hơn HEUR-JW (−0,134).
2. **Hạ chữ có hại với neural, khác Tầng 1:** −0,063 / −0,066, cả 6 CI loại 0, gấp khoảng 3 lần CRF-INDEP (−0,019, CI sát 0); HEUR-JW không đổi.
3. **Hai nhiễu cộng hưởng ở neural:** bỏ phẩy + hạ chữ (−0,54 / −0,44) lớn hơn tổng hai tác động riêng (−0,30 / −0,32). Ở CRF Tầng 1 thì ngược lại (−0,251, nhỏ hơn riêng bỏ phẩy). Đây là so sánh điểm trung bình, không có kiểm định tương tác.

## 3. Trạng thái đề xuất (chỉ đề xuất; không sửa báo cáo 12 hay 14)

| Giả thuyết / ý | Trạng thái hiện tại (12, 14) | Bằng chứng Tầng 2 | Đề xuất |
|---|---|---|---|
| H3 — mô hình phụ thuộc thứ tự trường | SUPPORTED (CRF-INDEP, HEUR-JW) | PCRF và DYN: 24/24 CI loại 0; đảo ngược −0,455 ± 0,058 và −0,382 ± 0,064 | **SUPPORTED**, nay phủ cả hai mô hình neural chính (`LOCAL_CPU_RETRAINED`, hậu nghiệm) |
| E1 (1) bỏ phẩy gây suy giảm lúc test | ủng hộ | 6/6 CI loại 0, −0,24…−0,26 | ủng hộ, phủ cả neural |
| E1 (2) huấn luyện cùng điều kiện lấy lại phần lớn | ủng hộ một phần (chỉ CRF) | không kiểm (không huấn luyện) | giữ nguyên; neural `NOT_RUN` |
| E1 (3) hạ chữ gây suy giảm | không ủng hộ / không kết luận được | 6/6 CI loại 0, −0,063 / −0,066 | **phụ thuộc mô hình**: ủng hộ với neural, không ủng hộ với CRF/HEUR |
| E1 tổng | PARTLY_SUPPORTED | như trên | giữ **PARTLY_SUPPORTED** (ý 2 vẫn chỉ có CRF), nhưng phải sửa câu khuyến nghị |

**Đính chính đề xuất cho khuyến nghị của báo cáo 12 §2:** câu "tiền xử lý chuẩn hóa chữ hoa là an toàn" chỉ đúng với CRF-INDEP và HEUR-JW. Với PHOBERT-CRF và PROPOSED-DYN, hạ chữ đầu vào lúc test làm mất khoảng 0,06 F1; không nên hạ chữ đầu vào cho mô hình neural nếu chưa huấn luyện kèm dữ liệu chữ thường. Việc sửa báo cáo 12/14 thuộc phiên điều phối.

## 4. Thời gian chạy

| Bước | Thời gian |
|---|---|
| `tier2-prepare` | dưới 1 phút |
| Smoke PCRF-42 (1 điều kiện) | 3 phút 20 giây tường (nạp checkpoint 140 giây) |
| PCRF-42, 8 điều kiện còn lại, mỗi điều kiện nạp lại | 8 × 84–121 giây |
| 5 checkpoint còn lại, mỗi checkpoint 9 điều kiện | 117–126 giây mỗi checkpoint (nạp 83–95 giây) |
| Toàn bộ `tier2-run` + `tier2-score` | 01:34–02:06 UTC, khoảng 32 phút |

Phần lớn thời gian là nạp checkpoint từ `/mnt/d`; suy luận 9 × 100 chuỗi chỉ khoảng 35 giây mỗi checkpoint trên 6 luồng.

## 5. Tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1
I=<interim dir mới>; P=<processed dir mới>
python -m scripts.71_run_cpu_hypothesis_experiments tier2-prepare --interim-dir $I --processed-dir $P
python -m scripts.71_run_cpu_hypothesis_experiments tier2-run --only original_text --only-model pcrf --only-seed 42 --interim-dir $I --processed-dir $P   # smoke
# sau smoke: PCRF-42 chạy từng điều kiện còn lại bằng --only; các checkpoint khác bằng --only-model/--only-seed
python -m scripts.71_run_cpu_hypothesis_experiments tier2-score --interim-dir $I --processed-dir $P
python -m unittest tests.test_tier2_h3_e1 -v
```

Đã chạy lại từ đầu vào thư mục nháp ngoài repo (`tier2-prepare` → `tier2-run` không smoke, mỗi checkpoint nạp một lần → `tier2-score`, 02:07–02:25 UTC, khoảng 18 phút): `COMPLETE`, smoke 6/6, cả 4 file đầu ra (3 CSV và `tier2_metrics.json`) và 54/54 file prediction trùng từng byte với run v1. Vì vậy cách chia lệnh của PCRF-42 ở v1 (mỗi điều kiện một lần nạp) không ảnh hưởng kết quả.

Bộ test (`python -m unittest discover -s tests -v`, `~/.venv_dacn`, 21/10 sau khi chạy): 695 test, 687 PASS / 8 SKIP / 0 FAIL. Mốc gần nhất được ghi là 674 / 666 / 8 / 0 (20/10); tôi không đo lại mốc trước khi bắt đầu. Phần tăng gồm 6 test của `tests/test_tier2_h3_e1.py` và test của phiên khác làm song song (A1).

Kiểm đầu ra: `tier2_per_checkpoint.csv` 54 dòng × 26 cột, `tier2_per_checkpoint_per_label.csv` 594 dòng × 8 cột, `tier2_mean_std.csv` 18 dòng × 11 cột; cả ba utf-8-sig, không trùng khóa (hệ, seed, thí nghiệm, điều kiện[, nhãn]). `run_manifest.json` ghi hash 6 checkpoint, 9 đầu vào, 10 file mã, 4 đầu ra, 54 prediction; khai báo hệ, seed, điều kiện, mốc và policy giải mã lúc 01:30:15 UTC, trước khi chấm (02:06:32).

## 6. Giới hạn

1. Test Sprint 3 đã bị quan sát; 100 mẫu, 446 span. Mọi số là hậu nghiệm, không dùng để chọn.
2. Checkpoint là `LOCAL_CPU_RETRAINED`, không phải checkpoint Kaggle khóa (F1 gốc thấp hơn Kaggle 0,008–0,011, xem báo cáo 11 b2).
3. Chỉ chấm T0 (span). T1 của PROPOSED-DYN dưới các phép nhiễu chưa được chấm (script chỉ chấm F1 span).
4. E1 Tầng 2 chỉ có chế độ (a); không có chế độ (b) cho neural.
5. Chuỗi dựng lại ở H3 không còn nguyên văn ở 30/100 mẫu (như Tầng 1); phép tách 30/70 theo văn bản ngoài span chưa làm cho Tầng 2.
6. CI chỉ phản ánh biến thiên lấy mẫu 100 mẫu test trong từng checkpoint; biến thiên huấn luyện chỉ thể hiện qua std của 3 seed (n = 3).
7. `run_manifest.json` không ghi số dòng vào/ra (giới hạn của script 71, đã được review WP4 ghi nhận); số dòng có ở §5 và trong `prediction_sha256`. Tôi không sửa script.
8. `tests/test_tier2_h3_e1.py` chỉ kiểm tính nhất quán của run (trạng thái, nhãn, smoke, hash, đủ dòng, F1 gốc = WP3b), không tự chấm lại F1/Δ hay offset; phần chấm lại độc lập nằm ở `reviews/review_a3_20261021.md` (54/54 dòng khớp).

## 7. Điểm suy luận thay vì đo

- Lý do neural nhạy chữ hoa (dữ liệu huấn luyện 240 mẫu gần như luôn viết hoa đầu từ tên riêng, nên chữ hoa thành tín hiệu biên span; tokenizer của PhoBERT phân biệt hoa/thường): suy luận, chưa đo.
- Lý do neural ít phụ thuộc thứ tự hơn CRF-INDEP (CRF có đặc trưng `position_bucket`): suy luận từ thiết kế, chưa có thí nghiệm bóc tách.
- "Cộng hưởng" giữa bỏ phẩy và hạ chữ: so sánh trung bình, không có kiểm định tương tác.
