# A2 — T2 mới→cũ: chọn phường cũ bằng tên đường và cho phép từ chối

**Ngày chạy:** 21/10/2026. **Run:** `data/processed/evaluation/sprint04/t2_reverse_20261021_v2/` (manifest `run_manifest.json`), chạy lại sau review độc lập ([review_a2_20261021.md](reviews/review_a2_20261021.md)) chỉ để thêm cột báo cáo (CI của accuracy khi trả lời, mốc từ chối ngẫu nhiên mạnh hơn); hệ thống, ngưỡng, bộ lọc, seed giữ nguyên; `predictions.jsonl` và bảng ghép cặp trùng từng byte với `t2_reverse_20261021_v1/` (giữ nguyên, không ghi đè). **Mã:** `src/evaluation/t2_reverse.py`, `scripts/86_run_t2_reverse.py`, `tests/test_t2_reverse.py`. Tái dùng nguyên `t2_lookup.py` (T2Table, resolve_lookup, street_key, build_street_index, resolve_street, DEFAULT_MAIN, STRICT), `t2_scorer.py` (gold, summarize_cell, paired_comparison, slice_defs) và `stats.py`; không sửa file nào của WP1.
**Phạm vi:** chiều mới→cũ trên Data 07 (600 cặp, B 244, M 356), phân đoạn oracle, chuẩn hóa N2. Không huấn luyện, không dùng test Sprint 3.

## 0. Trạng thái

| Đầu ra | Trạng thái | Ghi chú |
|---|---|---|
| Tái lập các số "đo 21/10" | **PASS** | 18/18 kiểm tra trong `preflight` khớp, cộng đối chiếu với bảng `t2_main_oracle_n2.csv` của WP1 (mục 1) |
| T2-STREET-REV (bốn biến thể × ba bộ lọc rò rỉ) | **PASS** | Bảng chính mục 3 |
| Đường risk–coverage | **PASS** | Mục 4; 99 điểm ngưỡng (33 mỗi bộ lọc) |
| So ghép cặp với DEFAULT-MAIN, CI cụm 23 phường mới | **PASS** | Mục 3.2 |
| Phân tầng B/M, dạng sáp nhập | **PASS** với lát cắt M chỉ 5 cụm, "Tách — một phần" 1 cụm (CI `DEGENERATE`) | Mục 3.3 |
| Kết luận | **PARTLY_SUPPORTED** trên Data 07, không ngoại suy | Mục 6 (viết lại sau review: Q1, N1, N2) |

Bộ test: mốc đo lúc bắt đầu gói (21/10, `~/.venv_dacn`) là 695 test, 686 PASS / 8 SKIP / **1 FAIL**; FAIL duy nhất là `test_report_numbers.RepositoryChapterTests.test_chapter_numbers_trace_to_sources` (58 số chưa có dòng nguồn trong `docs/report/chapter_results.tex`), file thuộc phiên B1 đang sửa song song, không liên quan A2. Sau gói: xem mục 9.

## 1. Tái lập số "đo 21/10"

`scripts/86` tự đo lại trước khi ghi bất cứ thứ gì; lệch là dừng (mã thoát 2). **Không số nào lệch.**

| Số | Kỳ vọng | Đo được |
|---|---|---|
| Data 07: dòng; B / M; mã phường mới | 600; 244 / 356; 23 | 600; 244 / 356; 23 |
| DEFAULT-MAIN mới→cũ: đúng; accuracy [CI cụm] (k) | 46; 0,077 [0,040; 0,224] (23) | 46; 0,0767 [0,0398; 0,2243] (23) |
| DEFAULT-MAIN mới→cũ: lỗi im lặng | 554 | 554 |
| STRICT mới→cũ: trả lời / abstain | 0 / 600 | 0 / 600 |
| Khóa mới giải tất định; trung bình phường cũ / phường mới | 4,1%; 3,20 | 4,1% (135/3.316); 3,20 |
| WP1 T2-STREET L2-MAIN cũ→mới; DEFAULT-MAIN cũ→mới | 0,993; 0,965 | 0,993; 0,965 |
| Tỷ lệ bằng chứng L1 / L2 | 89,0% / 42,1% | 89,0% / 42,1% |
| Chuỗi có tên đường chưa có trong chỉ mục L2 | 162/600 | 162/600 |
| Bảng WP1 lưu sẵn (đúng, im lặng, CI) | 46, 554, 0,039807, 0,224301 | giống hệt |

Các số WP1 được dựng lại bằng chính `build_street_index`/`resolve_street` trên cùng đầu vào, không đọc từ bảng (trừ dòng cuối là đối chiếu chéo).

## 2. Thiết kế (khai báo trong `run_manifest.json` trước khi chấm)

**Chỉ mục bằng chứng (phía cũ).** Nguồn: `data/interim/osm/osm_old_snapshot_full.csv` (snapshot OSM 30/06/2025, nhãn hành chính cũ, 26.961 phần tử có OSM ID). Một dòng chỉ được nhận khi (tỉnh, huyện, phường) giải ở N2 về **đúng một** đơn vị cũ của `edges.csv` (không fuzzy, alias chỉ từ `administrative_alias.py`); khóa đường là `street_key` của WP1. 4.546 dòng thiếu phường, 12.776 dòng không giải được về một đơn vị cũ (thường do thiếu tiền tố "Phường/Xã" trong tag OSM), còn 9.639 dòng trước khi lọc rò rỉ.

**Lọc rò rỉ.** Snapshot có OSM ID nên lọc mạnh hơn WP1 (WP1 chỉ lọc bằng chuỗi):

| Bộ lọc | Định nghĩa | Bỏ thêm | Dòng giữ | Tên đường |
|---|---|---|---|---|
| L1 | bỏ 600 phần tử Data 07 theo ID + dòng có chuỗi chuẩn hóa trùng một `DiaChi_Cu`/`DiaChi_Moi` | 600 ID + 279 chuỗi | 8.760 | 4.125 |
| **L2 (chính)** | L1 + bỏ dòng trùng cặp (số nhà, `street_key`) với bất kỳ địa chỉ Data 07 nào (như L2 WP1) | 54 | **8.706** | 4.123 |
| L3 (độ nhạy) | L2 + bỏ toàn bộ 1.631 phần tử của tập OSM diff (`osm_real_bidirectional_pairs`, nơi Data 07 được lấy mẫu; hàng xóm được sửa cùng đợt) | 470 ID khác | 8.403 | 3.959 |

Cả 600 phần tử Data 07 có trong snapshot và đều bị loại (có test). Không bộ lọc nào loại được hàng xóm cùng đường do cùng người đóng góp gắn nhãn; L3 là cách gần nhất để ước lượng phần đó.

**Truy vấn.** Hệ thống chỉ nhận chuỗi `DiaChi_Moi` đã tách theo dấu phẩy: tỉnh mới, phường mới, số nhà, tên đường. Ứng viên = các phường cũ đổ vào phường mới (`new_to_old_candidates`, trung bình 9,07/dòng trên Data 07; không dòng nào có ứng viên duy nhất). Gold (`DiaChi_Cu` giải ở N2) chỉ có ở phía chấm.

**Hệ thống** (định nghĩa đầy đủ trong manifest):

| Hệ | Quy tắc |
|---|---|
| STRICT, DEFAULT-MAIN | baseline WP1, chạy lại |
| T2-STREET-REV-MAIN | bằng chứng đường rơi vào đúng một ứng viên → trả lời; nếu không, DEFAULT-MAIN trên các ứng viên có bằng chứng (hoặc toàn bộ); không bao giờ từ chối (tương tự T2-STREET-MAIN của WP1) |
| T2-STREET-REV-ABSTAIN | trả lời khi ứng viên duy nhất hoặc bằng chứng đường rơi vào đúng một ứng viên (độ thuần 1, hỗ trợ ≥ 1); còn lại từ chối có cảnh báo |
| T2-STREET-REV-STRONG | như ABSTAIN nhưng cần ≥ 3 dòng chỉ mục trên đáp án |
| T2-STREET-REV-HN-ABSTAIN | như ABSTAIN; khi đường còn ≥ 2 ứng viên, chọn phường của số nhà **cùng chẵn/lẻ** gần nhất trên cùng đường (hòa → từ chối) |
| T2-STREET-REV-SCORE | dùng cho đường risk–coverage: đáp án = ứng viên được nhiều dòng chỉ mục nhất (hòa → thứ tự DEFAULT-MAIN), không bằng chứng → DEFAULT-MAIN với độ tin 0; trả lời khi độ tin ≥ ngưỡng |

Độ tin = bộ ba so theo thứ tự từ điển (tầng, độ thuần, hỗ trợ): tầng 2 ứng viên duy nhất, 1 có bằng chứng đường, 0 không có; độ thuần = số dòng chỉ mục trên đáp án / số dòng trên mọi ứng viên. Hai điểm vận hành ABSTAIN (≥ 1) và STRONG (≥ 3) **chọn trước theo lý do miền, không tinh chỉnh**; không có tập chọn nên không chia 23 phường mới thành phần chọn/phần báo (khai báo "no selection split" trong manifest). Quy tắc cùng chẵn/lẻ cũng chọn trước (ranh giới phường thường chạy theo tim đường nên hai bên đường có thể thuộc hai phường).

**Chấm.** Như WP1: từ chối = không đúng; lỗi im lặng = trả lời, sai, không cảnh báo, trên 600 dòng; CI bootstrap percentile theo cụm phường mới (`MaPhuongXaMoi`, 23 cụm), B = 10.000, seed 20261014; so ghép cặp với DEFAULT-MAIN trên cùng 600 dòng bằng McNemar chính xác và bootstrap ghép cặp theo cụm, cho cả accuracy lẫn tỷ lệ lỗi im lặng.

## 3. Kết quả chính (bộ lọc L2)

### 3.1 Bảng so sánh (600 cặp, mới→cũ)

| Hệ | Accuracy [CI cụm] (k = 23) | Coverage | Accuracy khi trả lời [CI cụm] (cụm có trả lời / 23) | Lỗi im lặng /600 [CI tỷ lệ] |
|---|---|---|---|---|
| STRICT | 0,000 | 0,000 (600 abstain) | NOT_EVALUABLE (0 trả lời) | **0** |
| DEFAULT-MAIN | 0,077 [0,040; 0,224] | 1,000 | 0,077 [0,040; 0,224] (23) | **554** [0,776; 0,960] |
| T2-STREET-REV-MAIN | 0,560 [0,487; 0,723] | 1,000 | 0,560 [0,487; 0,723] (23) | **264** [0,277; 0,513] |
| **T2-STREET-REV-ABSTAIN** | 0,393 [0,335; 0,438] | 0,433 (260) | **0,908** (236/260) [0,829; 0,958] (14) | **24** [0,017; 0,082] |
| T2-STREET-REV-STRONG | 0,217 [0,182; 0,322] | 0,240 (144) | 0,903 (130/144) [0,816; 0,977] (10) | **14** [0,005; 0,067] |
| T2-STREET-REV-HN-ABSTAIN | 0,475 [0,392; 0,637] | 0,573 (344) | 0,828 (285/344) [0,671; 0,942] (14) | **59** [0,036; 0,212] |

CI của "accuracy khi trả lời" là bootstrap tỷ số Σđúng/Σtrả lời theo cụm phường mới (lấy lại cả 23 cụm, B = 10.000, seed 20261014; lần lấy mẫu không có câu trả lời nào bị bỏ và đếm: 0 ở mọi dòng ALL). Câu trả lời của ABSTAIN chỉ đến từ 14/23 phường mới, 151/260 từ một phường (`00004`), nên 0,908 là ước lượng trên ít cụm. Review độc lập tính bằng mã riêng ra [0,827; 0,957], [0,817; 0,978], [0,667; 0,942]; chênh ≤ 0,004 do cách sinh mẫu.

Để tham chiếu: trần của mọi luật trả về một phường cũ cố định cho mỗi phường mới trên Data 07 là 0,742 (tính lại trong run, trùng 09 §9). STREET-REV-MAIN (0,560) vẫn dưới trần đó; ABSTAIN không so được với trần vì chỉ trả lời 43%.

### 3.2 So ghép cặp với DEFAULT-MAIN (cùng 600 dòng, CI cụm phường mới k = 23)

| Hệ | Δ accuracy [CI] | hệ đúng & MAIN sai / ngược lại | Δ tỷ lệ lỗi im lặng [CI] | McNemar p (accuracy) |
|---|---|---|---|---|
| STREET-REV-MAIN | +0,483 [+0,364; +0,611] | 298 / 8 | −0,483 [−0,611; −0,364] | 2,7e-77 |
| STREET-REV-ABSTAIN | +0,317 [+0,143; +0,362] | 230 / 40 | −0,883 [−0,920; −0,728] | 1,3e-33 |
| STREET-REV-STRONG | +0,140 [−0,018; +0,229] | 126 / 42 | −0,900 [−0,936; −0,748] | 6,0e-11 |
| STREET-REV-HN-ABSTAIN | +0,398 [+0,214; +0,545] | 279 / 40 | −0,825 [−0,865; −0,625] | 3,0e-45 |
| STRICT | −0,077 [−0,224; −0,040] | 0 / 46 | −0,923 [−0,960; −0,776] | 2,8e-14 |

40 dòng DEFAULT-MAIN đúng mà ABSTAIN từ chối là các dòng luật mặc định "đoán trúng" (ứng viên ưu tiên trùng gold) nhưng đường không cho bằng chứng một ứng viên. McNemar giả định cặp độc lập; 600 cặp đến từ 23 phường mới, nên p chỉ để tham khảo, kết luận dựa trên CI cụm.

### 3.3 Phân tầng (L2)

| Hệ | B (n = 244, k = 20): acc / cov / acc khi trả lời / im lặng | M (n = 356, k = 5): acc / cov / acc khi trả lời / im lặng |
|---|---|---|
| DEFAULT-MAIN | 0,189 / 1,000 / 0,189 / 198 | 0,000 / 1,000 / 0,000 / 356 |
| STREET-REV-MAIN | 0,639 / 1,000 / 0,639 / 88 | 0,506 / 1,000 / 0,506 / 176 |
| STREET-REV-ABSTAIN | 0,352 / 0,418 / 0,843 / 16 | 0,421 / 0,444 / 0,949 / 8 |
| STREET-REV-STRONG | 0,184 / 0,217 / 0,849 / 8 | 0,239 / 0,256 / 0,934 / 6 |
| STREET-REV-HN-ABSTAIN | 0,508 / 0,639 / 0,795 / 32 | 0,452 / 0,528 / 0,856 / 27 |

Theo dạng sáp nhập: "Hợp nhất toàn bộ" trùng hệt lát B; "Tách — nhập chủ yếu" (335, 5 cụm) ABSTAIN trả lời 151, đúng 149, im lặng 2; **"Tách — một phần" (21 dòng, 1 cụm, CI `DEGENERATE`) ABSTAIN trả lời 7, đúng 1, im lặng 6** — với phường cũ chỉ góp một phần, các nhà cùng đường thường thuộc phường cũ khác, nên bằng chứng đường chỉ sai hướng. Lát M có 5 cụm và một phường mới (`00004`) chiếm 328/356 dòng: CI của M là cụm-kém-tin-cậy, không đọc như ước lượng chính xác. Bảng đầy đủ: `tables/t2r_metrics.csv`, `tables/t2r_paired_vs_default_main.csv`.

## 4. Đường risk–coverage (T2-STREET-REV-SCORE)

Mỗi điểm = trả lời mọi dòng có độ tin ≥ ngưỡng, từ chối có cảnh báo phần còn lại. Ba cột cuối là số lỗi im lặng kỳ vọng nếu một hệ trả-lời-hết đạt cùng độ phủ bằng cách từ chối **ngẫu nhiên** (lỗi im lặng khi trả lời hết × coverage): DEFAULT-MAIN (554), SCORE (308) và **STREET-REV-MAIN (264; mốc mạnh nhất: cùng bằng chứng đường, chỉ thiếu từ chối có chọn lọc)**. Hiệu giữa cột "Lỗi im lặng" và mốc STREET-REV-MAIN là phần đóng góp riêng của việc *chọn chỗ* từ chối.

| Ngưỡng (độ thuần, hỗ trợ) | Trả lời | Coverage | Acc khi trả lời | Lỗi im lặng /600 | Ngẫu nhiên: DEFAULT-MAIN | Ngẫu nhiên: SCORE | Ngẫu nhiên: STREET-REV-MAIN |
|---|---|---|---|---|---|---|---|
| không trả lời (= STRICT) | 0 | 0,000 | NOT_EVALUABLE | 0 | 0 | 0 | 0 |
| (1, ≥ 12) | 27 | 0,045 | 0,926 | 2 | 24,9 | 13,9 | 11,9 |
| (1, ≥ 7) | 42 | 0,070 | 0,905 | 4 | 38,8 | 21,6 | 18,5 |
| **(1, ≥ 3) = STRONG** | 144 | 0,240 | 0,903 | **14** | 133,0 | 73,9 | 63,4 |
| (1, ≥ 2) | 217 | 0,362 | 0,926 | 16 | 200,4 | 111,4 | 95,5 |
| **(1, ≥ 1) = ABSTAIN** | 260 | 0,433 | 0,908 | **24** | 240,1 | 133,5 | **114,4** |
| (0,97, ≥ 36) … (0,87, ≥ 76): thêm 13 dòng đa số rất lệch | 273 | 0,455 | 0,897 | 28 | 252,1 | 140,1 | 120,1 |
| (0,80, ≥ 4) … (0,62, ≥ 18): thêm 76 dòng đa số yếu | 349 | 0,582 | 0,745 | 89 | 322,2 | 179,2 | 153,6 |
| trả lời mọi dòng (đa số + DEFAULT-MAIN) | 600 | 1,000 | 0,487 | 308 | 554 | 308 | 264 |

(Bảng rút gọn; 33 điểm của L2 ở `tables/t2r_risk_coverage.csv`.) Đường có dạng bậc thang: độ chính xác khi trả lời giữ khoảng 0,90–0,93 trên toàn đoạn độ thuần = 1 (coverage 0,005 → 0,433), rồi tụt nhanh khi nhận các dòng mà đường đi qua nhiều phường cũ (độ thuần < 1). Đòi thêm hỗ trợ (STRONG) **không** làm tăng độ chính xác khi trả lời (0,903 so với 0,908), chỉ giảm độ phủ; số lỗi im lặng giảm (24 → 14) chủ yếu vì trả lời ít hơn. Điểm "trả lời mọi dòng" của SCORE (0,487) kém STREET-REV-MAIN (0,560): khi đường đi qua nhiều phường cũ, chọn theo đa số dòng chỉ mục tệ hơn chọn theo ưu tiên dạng sáp nhập trong các ứng viên có bằng chứng.

## 5. Độ nhạy theo bộ lọc rò rỉ và chất lượng bằng chứng

| Bộ lọc | Dòng có tên đường trong chỉ mục (/600) | Có bằng chứng trên ít nhất một ứng viên | Quyết định (một ứng viên) | Gold nằm trong các ứng viên có bằng chứng | ABSTAIN: cov / acc khi trả lời / im lặng | MAIN: acc / im lặng |
|---|---|---|---|---|---|---|
| L1 | 381 | 352 | 261 (43,5%) | 327 | 0,435 / 0,904 / 25 | 0,562 / 263 |
| **L2** | 377 | 349 | 260 (43,3%) | 325 | 0,433 / 0,908 / 24 | 0,560 / 264 |
| L3 | 314 | 255 | 210 (35,0%) | 232 | 0,350 / 0,890 / 23 | 0,405 / 357 |

Lọc theo cặp (số nhà, đường) gần như không đổi gì (L1 → L2: 54 dòng chỉ mục, 1 dòng quyết định), vì ID đã loại chính phần tử. Bỏ cả tập OSM diff (L3) làm mất 50 dòng quyết định và hạ accuracy của MAIN từ 0,560 xuống 0,405, nhưng độ chính xác khi trả lời của ABSTAIN gần như giữ nguyên (0,890) và lỗi im lặng vẫn 23. Nghĩa là: một phần bằng chứng đến từ hàng xóm cùng đợt sửa OSM, nhưng **phần bằng chứng còn lại vẫn đáng tin ở cùng mức**. Phần rò rỉ hàng xóm ngoài tập diff không đo được.

Lỗi im lặng của ABSTAIN-L2 (24): 16 "Hợp nhất toàn bộ", 6 "Tách — một phần", 2 "Tách — nhập chủ yếu"; 14/24 thuộc phường mới `00004`; tập trung ở các trục dài đi qua nhiều phường cũ (Lý Thái Tổ 5, Hoàng Diệu 5, Lê Hồng Phong 4, Trần Hưng Đạo 2), nơi chỉ mục chỉ thấy một đoạn của đường; 8/24 có hỗ trợ đúng 1 dòng.

## 6. Kết luận

**Mục tiêu đo: giảm lỗi im lặng bao nhiêu với giá độ phủ bao nhiêu.** Trên Data 07, với bộ lọc chính L2:

1. **Bằng chứng tên đường từ snapshot OSM cũ phân biệt được phường cũ bên trong một phường mới**, điều E2 (cũ→mới) không kiểm được: ở chiều này mỗi phường mới có nhiều đích cũ quan sát (trần luật hằng-số-theo-phường-mới 0,742), vậy mà STREET-REV-MAIN vẫn tăng accuracy từ 0,077 lên 0,560 (Δ +0,483 [+0,364; +0,611], k = 23) mà không từ chối dòng nào.
2. **Lỗi im lặng giảm từ 554 xuống 24 với giá chỉ trả lời 43,3% số dòng (90,8% câu trả lời đúng, CI cụm [0,829; 0,958], 14/23 cụm có trả lời); phần lớn là công của bằng chứng đường, phần còn lại của việc chọn chỗ từ chối.** Tách hai phần bằng mốc mạnh (review A2, Q1): nếu STREET-REV-MAIN — cùng bằng chứng đường nhưng không từ chối — đạt cùng độ phủ 0,433 bằng từ chối ngẫu nhiên, nó còn khoảng **114** lỗi im lặng (mốc SCORE ≈ 133; mốc DEFAULT-MAIN ≈ 240 là mốc yếu, không dùng để quy công). Vậy 554 → ~114 là nhờ dùng bằng chứng đường thay luật mặc định, còn ~114 → 24 là nhờ từ chối *đúng chỗ* (các dòng mà đường không thuần về một ứng viên). Accuracy trên toàn 600 dòng vẫn tăng so với DEFAULT-MAIN: **Δ +0,317 [+0,143; +0,362]** (k = 23; 230 dòng ABSTAIN đúng mà MAIN sai, 40 ngược lại). Đây mới là điều phân biệt ABSTAIN với STRICT: STRICT cũng giảm lỗi im lặng (−0,923, CI không chứa 0) nhưng làm accuracy giảm (Δ −0,077 [−0,224; −0,040]). Muốn ít lỗi hơn nữa phải trả bằng độ phủ: 14 lỗi ở 24% (STRONG; mốc STREET-REV-MAIN ≈ 63), 2 lỗi ở 4,5%. Không điểm nào trên đường cong đạt 0 lỗi im lặng với độ phủ > 0,7%.
3. **Số nhà cùng chẵn/lẻ** (HN-ABSTAIN) nâng độ phủ lên 57,3% nhưng thêm 35 lỗi im lặng (59), độ chính xác khi trả lời 0,828: có ích hơn đoán mặc định, nhưng kém tin cậy hơn chỉ dùng đường.
4. **Không cải thiện với "Tách — một phần"** (7 trả lời, 6 sai, 1 cụm). Đây là nơi tên đường đánh lừa có hệ thống.

Trạng thái: **PARTLY_SUPPORTED** — cải thiện lớn và hướng nhất quán qua ba bộ lọc và qua B/M: accuracy tăng so với DEFAULT-MAIN (CI cụm của Δ +0,317 không chứa 0) cùng lúc lỗi im lặng giảm (−0,883 [−0,920; −0,728]), và thấp hơn rõ so với mốc mạnh STREET-REV-MAIN thưa ngẫu nhiên (24 so với ≈ 114); nhưng chỉ trên Data 07 (vòng lặp, ít cụm, rò rỉ hàng xóm chưa đo hết; mục 7) và hỏng ở lát "một phần". Đây không phải bằng chứng rằng hệ thống đạt 90% trên địa chỉ ngoài Data 07. Thiết kế đúng cho chiều mới→cũ vẫn là: trả danh sách ứng viên hoặc từ chối mặc định; chỉ trả một phường cũ khi đường thuần về một ứng viên.

## 7. Giới hạn

- **Tính vòng lặp:** Data 07 được xác minh bằng chính CSV nguồn của `edges.csv`; candidate-recall = 1,000 do cấu trúc. Gold là nhãn phường cũ do người đóng góp OSM gắn trên chính phần tử; bằng chứng là nhãn phường cũ của các phần tử khác trên cùng đường, cùng nguồn OSM — "đúng" ở đây là "khớp nhãn OSM cũ", không phải khớp ranh giới pháp lý.
- **Rò rỉ hàng xóm:** đã loại chính phần tử (ID), chuỗi trùng, cặp (số nhà, đường), và ở L3 toàn bộ tập diff; hàng xóm cùng đường do cùng người gắn nhãn ngoài tập diff vẫn còn. Độ chính xác khi trả lời nên đọc là cận trên.
- **Cụm ít, lệch:** 23 phường mới; lát M 5 cụm, một phường mới chiếm 328/356 dòng M và 151/260 câu trả lời của ABSTAIN; "Tách — một phần" 1 cụm. 441/600 dòng ở Hà Nội. Câu trả lời của ABSTAIN chỉ đến từ 14/23 phường mới.
- **Độ phủ chỉ mục:** chỉ 9.639/26.961 dòng snapshot giải được về một đơn vị cũ (không fuzzy); 223/600 dòng Data 07 có tên đường không xuất hiện trong chỉ mục L2. Ngoài Data 07, độ phủ phụ thuộc mật độ địa chỉ OSM của khu vực.
- **Chỉ oracle-segmentation, N2;** không chạy điều kiện pipeline (span từ mô hình); không có A, C (`NOT_EVALUABLE_NO_SUPPORT` như WP1).
- **Số nhà:** chỉ lấy số nguyên đầu (`12C` → 12, `29-30` → 29); không xử lý ngõ/ngách như một trục riêng.

## 8. Điểm suy luận thay vì đo

- Giải thích lỗi ở "Tách — một phần" và ở các trục dài là suy luận từ phân bố lỗi (mục 3.3, 5), chưa kiểm bằng hình học.
- Lý do chọn quy tắc cùng chẵn/lẻ (ranh giới theo tim đường) là giả định miền, không đo trên dữ liệu.
- "Phần bằng chứng còn lại vẫn đáng tin" (mục 5) suy từ việc độ chính xác khi trả lời gần như không đổi giữa L2 và L3; mức rò rỉ còn lại không đo được.

## 9. Tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.86_run_t2_reverse --out-dir data/processed/evaluation/sprint04/t2_reverse_20261021_v2   # thư mục phải chưa tồn tại
python -m unittest tests.test_t2_reverse -v
python -m unittest discover -s tests
```

Chạy khoảng 26–30 giây. Run v2 đã chạy lại từ đầu vào một thư mục khác: 7/7 file kết quả (`predictions.jsonl`, `metrics.json`, 5 bảng CSV) **trùng SHA-256 từng byte**; chỉ `run_manifest.json` khác ở thời điểm. Bảng CSV: utf-8-sig, không dòng trùng, không dòng lệch cột (`t2r_main` 14 dòng × 33 cột, `t2r_metrics` 112 × 33, `t2r_paired_vs_default_main` 182 × 17, `t2r_risk_coverage` 99 × 17, `t2r_index` 3 × 22); `predictions.jsonl` 8.400 dòng, khóa (ID_Node, hệ, bộ lọc) duy nhất.

Test mới: `tests/test_t2_reverse.py`, 15 test (đồ thị dựng tay: lọc rò rỉ, khóa đúng một đơn vị, quyết định đường/đa số/không bằng chứng, số nhà cùng chẵn/lẻ và hòa, NO_MATCH có cảnh báo, thứ tự độ tin, từ chối ghi đè; dữ liệu thật: 600 phần tử Data 07 có trong snapshot và bị loại, không dòng chỉ mục nào rò chuỗi/cặp Data 07, đúng 8.706 dòng giữ).
Bộ test toàn repo sau sửa theo review (21/10, `~/.venv_dacn`): **713 test, 705 PASS / 8 SKIP / 0 FAIL**. Test thứ 15 (review N3) kiểm trực tiếp nội dung chỉ mục (ID, chuỗi, cặp số nhà–đường đã giữ) không giao với Data 07, độc lập với bộ đếm. Số test toàn repo tăng thêm từ các gói khác chạy song song; FAIL của mốc ở `test_report_numbers` (file của phiên B1) đã hết, không do A2.
