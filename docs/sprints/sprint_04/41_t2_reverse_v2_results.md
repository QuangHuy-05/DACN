# A7 — T2 mới→cũ: chọn ngưỡng ngoài fold không cải thiện được điểm vận hành của A2; chỉ điểm liên tục cải thiện xếp hạng ở vùng độ chính xác cao

**Ngày chạy:** 03/11/2026. **Run:** `data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1/` (manifest `run_manifest.json`, trạng thái khai báo `DECLARED_BEFORE_SCORING`). **Mã:** `src/evaluation/t2_reverse_v2.py`, `scripts/91_run_t2_reverse_v2.py`, `tests/test_t2_reverse_v2.py`. Chỉ import `t2_reverse.py`, `t2_lookup.py`, `t2_scorer.py`, `stats.py` và `scripts/86` (tái dùng nạp dữ liệu, preflight, dựng chỉ mục, chấm); không sửa file hay run cũ nào.
**Phạm vi:** chiều mới→cũ trên Data 07 (600 cặp, 23 phường mới), phân đoạn oracle, N2, chỉ mục L2 (chính), L1 và L3 (độ nhạy). Không dùng đa giác P1, không dùng test Sprint 3, không tạo nhãn mới.

## 0. Trạng thái

| Đầu ra | Trạng thái | Ghi chú |
|---|---|---|
| Tái lập báo cáo 33 | **PASS** | 6 hệ × số (trả lời, đúng, lỗi im lặng) trên L2, ABSTAIN trên L1 và L3, và preflight 18/18 của `scripts/86`; ABSTAIN viết lại trong v2 trùng v1 từng dòng cả ba bộ lọc. Lệch thì script dừng trước khi ghi |
| Chọn ngưỡng ngoài fold (K = 5, LOCO 23) | **PASS** | Mục 2 |
| Có hệ nào cải thiện theo tiêu chí khai báo? | **NEGATIVE_RESULT** | 0 hệ `IMPROVED`; 1 hệ `INDISTINGUISHABLE` (mục 3) |
| Điểm liên tục SCORE-OOF, AURC | **PARTLY_SUPPORTED** (kết quả phụ, ngoài tiêu chí) | AURC giảm, CI cụm không chứa 0 ở L2 và L3 (mục 4) |
| Phân tích 24 lỗi im lặng còn lại | **PASS** | Mục 5 |

## 1. Tái lập báo cáo 33 (trước khi chấm bất kỳ hệ A7 nào)

| Hệ (L2) | Trả lời | Đúng | Lỗi im lặng | Báo cáo 33 |
|---|---|---|---|---|
| STRICT | 0 | 0 | 0 | 0 / 0 / 0 |
| DEFAULT-MAIN | 600 | 46 | 554 | 600 / 46 / 554 |
| STREET-REV-MAIN | 600 | 336 | 264 | 600 / 336 / 264 |
| STREET-REV-ABSTAIN | 260 | 236 | 24 | 260 / 236 / 24 |
| STREET-REV-STRONG | 144 | 130 | 14 | 144 / 130 / 14 |
| STREET-REV-HN-ABSTAIN | 344 | 285 | 59 | 344 / 285 / 59 |

ABSTAIN trên L1 (261 trả lời, 25 lỗi) và L3 (210, 23) cũng trùng.

## 2. Thiết kế (khai báo trong manifest trước khi chấm)

**Chia fold.** 23 cụm `MaPhuongXaMoi` chia **K = 5** fold bằng cân bằng tham lam theo kích thước cụm (lớn trước, hòa phá bằng seed **20261103**); cụm không bao giờ bị tách. `00004` (350 dòng) nằm một mình ở fold 0; bốn fold còn lại 90 / 57 / 52 / 51 dòng. Độ nhạy: **LOCO** (K = 23, mỗi cụm một fold). Chọn và chấm đều theo fold: mọi ngưỡng chọn trên các fold còn lại rồi áp lên fold giữ lại; mọi số "OOF" dưới đây là số gộp ngoài fold.

**Hàm mục tiêu chọn.** Trên phần huấn luyện: tối thiểu lỗi im lặng với độ phủ ≥ min(0,40; độ phủ của ABSTAIN trên đúng phần huấn luyện đó); hòa → nhiều câu trả lời hơn, rồi vị trí sớm trong lưới. Nếu không điểm nào đạt sàn thì lấy điểm trả lời nhiều nhất.

**Hệ thống.**

| Hệ | Quy tắc | Lưới chọn |
|---|---|---|
| ABSTAIN (mốc) | trả lời khi ứng viên duy nhất hoặc bằng chứng đường rơi vào đúng một ứng viên | không |
| RANGE | trả lời khi số nhà truy vấn nằm (trong biên δ) trong đúng một khoảng [min, max] **cùng chẵn/lẻ** của một ứng viên có bằng chứng đường; `gate=False` giữ nguyên các câu trả lời quyết định của ABSTAIN, `gate=True` kiểm cả chúng | δ ∈ {0, 2, 5, 10, 25, 100} × gate ∈ {F, T} = 12 |
| MARGIN | trả lời ứng viên đứng đầu khi hỗ trợ ≥ τ_s, s1 > s2 và (s1 − s2) / tổng hỗ trợ ≥ τ_m | τ_m ∈ {0,4; 0,6; 0,8; 0,9; 1,0} × τ_s ∈ {1, 2, 3} = 15 |
| RANGE+MARGIN | MARGIN trước; không đạt thì cứu bằng khoảng duy nhất ở δ | τ_m × τ_s × δ = 90 |
| SCORE-OOF | hồi quy logistic (L2 = 1, chuẩn hóa) trên 11 đặc trưng (độ thuần, log hỗ trợ, margin, ứng viên duy nhất, không bằng chứng, đáp án nằm trong khoảng, khoảng cách tới khoảng, số ứng viên trong khoảng …); nhãn = đáp án đa số trùng gold; ngưỡng chọn bằng cùng hàm mục tiêu | huấn luyện chỉ trên cụm huấn luyện |
| `*-FIXED` | điểm vận hành chọn trước theo lý do miền, **không tinh chỉnh**: RANGE δ = 2, gate; MARGIN τ_m = 0,6, τ_s = 2; RANGE+MARGIN τ_m = 0,6, τ_s = 2, δ = 2 | không |

τ_m = 1,0 và τ_s = 1 trùng ABSTAIN (có test). Quy tắc "cùng chẵn/lẻ" giữ từ A2 (ranh giới thường theo tim đường). Đề xuất "trục liên ranh giới" của research R6 **không** được làm, đúng lý do ở khối A7 và số đo ở mục 5.

**Tiêu chí cải thiện (khai báo trước).** `IMPROVED` nếu số OOF thỏa (a) ít lỗi im lặng hơn ABSTAIN với số trả lời ≥ 260 (độ phủ ≥ 0,433) và CI cụm (k = 23) của Δ lỗi im lặng ghép cặp loại trừ 0, hoặc (b) nhiều trả lời hơn ABSTAIN với lỗi im lặng ≤ 24 và CI cụm của Δ độ phủ loại trừ 0. Tốt hơn ở điểm nhưng CI chứa 0 → `INDISTINGUISHABLE`. Còn lại `NOT_IMPROVED`. McNemar chỉ tham khảo. Có 4 hệ × 3 bộ lọc được xét nên có đa so sánh; kết quả không có `IMPROVED` nên không bị ảnh hưởng.

## 3. Có cải thiện không?

**Không.** Theo tiêu chí đã khai báo, không hệ nào `IMPROVED` ở bộ lọc chính L2, cũng không ở L1 hay L3. Hệ gần nhất là RANGE+MARGIN: 22 lỗi im lặng so với 24 của ABSTAIN, 265 trả lời so với 260; nhưng CI cụm của Δ lỗi im lặng là [−11,8; +32,0] dòng (−0,0033 [−0,0196; +0,0533]) nên **không phân biệt được**. Kết quả giống nhau với K = 5 và LOCO.

Bảng chính (L2, 600 dòng, số OOF; CI bootstrap theo cụm, B = 10.000, seed 20261014):

| Hệ | Trả lời (độ phủ) | Đúng | Chính xác khi trả lời [CI] (cụm có trả lời) | Lỗi im lặng [CI tỷ lệ] | Δ lỗi im lặng so ABSTAIN [CI cụm] | Δ độ phủ so ABSTAIN [CI cụm] | Phán quyết |
|---|---|---|---|---|---|---|---|
| ABSTAIN (mốc) | 260 (0,433) | 236 | 0,908 [0,829; 0,958] (14) | 24 [0,017; 0,082] | — | — | — |
| RANGE | 291 (0,485) | 265 | 0,911 [0,840; 0,954] (14) | 26 [0,023; 0,088] | +0,0033 [0,000; +0,019] | +0,052 [+0,002; +0,214] | NOT_IMPROVED (26 > 24 lỗi) |
| MARGIN | 267 (0,445) | 239 | 0,895 [0,811; 0,939] (14) | 28 [0,025; 0,097] | +0,0067 [0,000; +0,038] | +0,012 [0,000; +0,061] | NOT_IMPROVED |
| RANGE+MARGIN | 265 (0,442) | 243 | 0,917 [0,825; 0,961] (13) | 22 [0,017; 0,104] | −0,0033 [−0,020; +0,053] | +0,008 [−0,070; +0,198] | **INDISTINGUISHABLE** |
| SCORE-OOF | 259 (0,432) | 237 | 0,915 [0,833; 0,976] (13) | 22 [0,010; 0,070] | −0,0033 [−0,022; 0,000] | −0,002 [−0,079; +0,033] | NOT_IMPROVED (259 < 260 trả lời) |
| RANGE-FIXED | 66 (0,110) | 66 | 1,000 (10) | 0 | −0,040 [−0,082; −0,017] | −0,323 [−0,384; −0,148] | NOT_IMPROVED (độ phủ 0,11) |
| MARGIN-FIXED | 260 (0,433) | 210 | 0,808 [0,760; 0,948] (13) | 50 [0,021; 0,106] | +0,043 [−0,010; +0,061] | 0,000 [−0,027; +0,035] | NOT_IMPROVED |
| RANGE+MARGIN-FIXED | 281 (0,468) | 231 | 0,822 [0,767; 0,954] (13) | 50 [0,021; 0,106] | +0,043 [−0,010; +0,061] | +0,035 [−0,005; +0,123] | NOT_IMPROVED |

LOCO (L2): RANGE 291 / 265 / 26, MARGIN 267 / 239 / 28, RANGE+MARGIN 265 / 243 / 22, SCORE-OOF 258 / 236 / 22 (trả lời / đúng / lỗi im lặng) — gần như trùng K = 5. Độ nhạy bộ lọc: L1 không hệ nào `IMPROVED`; L3 RANGE `INDISTINGUISHABLE` (23 lỗi bằng ABSTAIN, +11 trả lời, CI của Δ độ phủ có cận dưới 0), các hệ khác `NOT_IMPROVED`. Bảng đầy đủ: `tables/t2r2_main.csv`, `t2r2_verdicts.csv`, `t2r2_paired_vs_abstain.csv`.

**Điểm đọc đúng của bảng.**
- Chọn ngoài fold cho điểm vận hành gần ABSTAIN (độ phủ 0,43–0,49, 22–28 lỗi); lưới không tìm được điểm nào tốt hơn rõ rệt. Các fold chọn tham số khá ổn định (RANGE δ = 2 hoặc 10, `gate=False`; MARGIN τ_m 0,8–0,9, τ_s = 1; `t2r2_selection_log.csv`).
- Hai điểm chọn trước theo lý do miền (MARGIN-FIXED, RANGE+MARGIN-FIXED) **tệ hơn** ABSTAIN rõ (50 lỗi): τ_m = 0,6 nhận các dòng đa số yếu mà đường đi qua nhiều phường cũ. Đây là bằng chứng rằng bước "chọn ngoài fold" có giá trị chỉ vì nó kéo ngưỡng về gần ABSTAIN.
- RANGE-FIXED (δ = 2, kiểm cả câu trả lời quyết định) trả lời 66 dòng, **0 lỗi** (10 cụm), ở cả L2 và L3 (48 dòng, 0 lỗi). Đó là điểm có độ chính xác cao, không phải cải thiện theo tiêu chí vì độ phủ 0,11 < 0,433. Với 66 câu đúng liên tiếp, cận trên 95% của tỷ lệ lỗi theo quy tắc ba là ≈ 4,5%; và các nhà trong δ = 2 của một nhà đã gắn nhãn là những hàng xóm gần nhất, nơi rò rỉ hàng xóm cùng đợt sửa OSM rõ nhất (mục 7).
- Các câu trả lời mới so với ABSTAIN (RANGE thêm 31 dòng và không bỏ dòng nào; RANGE+MARGIN thêm 43, bỏ 38) có độ chính xác tương đương, nhưng đi kèm lỗi mới (RANGE 2, MARGIN 4, RANGE+MARGIN 6) trên các dòng mà ABSTAIN từ chối (`GOLD_SEEN_QUERY_OUTSIDE_GOLD_RANGE`: đường có bằng chứng ở hai phường cũ, số nhà nằm ngoài khoảng của phường đúng). Lỗi bị loại của ABSTAIN: RANGE+MARGIN bỏ được 8/24, SCORE-OOF 2/24, RANGE và MARGIN 0/24.

Phân tầng L2 (trả lời / đúng / lỗi im lặng): B (n = 244, 20 cụm) ABSTAIN 102 / 86 / 16, RANGE+MARGIN 126 / 111 / 15, SCORE-OOF 102 / 87 / 15; M (n = 356, 5 cụm) ABSTAIN 158 / 150 / 8, RANGE+MARGIN 139 / 132 / 7, SCORE-OOF 157 / 150 / 7. Theo dạng sáp nhập, "Tách — một phần" (21 dòng, 1 cụm) vẫn hỏng ở mọi hệ: 7 trả lời, 1 đúng, 6 sai (RANGE+MARGIN 6 / 1 / 5; SCORE-OOF 7 / 1 / 6). Bảng đầy đủ ở `tables/t2r2_metrics.csv`.

## 4. Điểm liên tục: đường risk–coverage và AURC

AURC = Σ (độ phủ tăng thêm) × (tỷ lệ sai trên số trả lời) trên mọi ngưỡng; điểm của SCORE-OOF là xác suất hậu nghiệm ngoài fold gộp từ năm (hoặc 23) mô hình, so với xếp hạng bộ ba của A2 trên cùng đáp án đa số.

| Bộ lọc | AURC bộ ba A2 | AURC SCORE-OOF K = 5 | Δ [CI cụm, ghép cặp] | AURC SCORE-OOF LOCO | Δ [CI] |
|---|---|---|---|---|---|
| L1 | 0,2866 | 0,2704 | −0,0162 [−0,0880; +0,0019] | 0,2707 | −0,0159 [−0,0875; +0,0020] |
| **L2** | 0,2865 | **0,2633** | **−0,0232 [−0,0799; −0,0063]** | 0,2628 | −0,0237 [−0,0820; −0,0069] |
| L3 | 0,4100 | 0,3786 | −0,0314 [−0,0755; −0,0040] | 0,3791 | −0,0308 [−0,0826; −0,0045] |

Số lỗi im lặng tại các độ phủ chọn trước để đọc (L2, điểm đầu tiên của mỗi đường có ít nhất ngần ấy câu trả lời; mốc ngẫu nhiên = lỗi của STREET-REV-MAIN × độ phủ):

| Trả lời ≥ | Bộ ba A2: trả lời / lỗi | SCORE-OOF K = 5: trả lời / lỗi | Mốc ngẫu nhiên |
|---|---|---|---|
| 66 | 76 / 9 | 66 / **0** | 29,0 |
| 100 | 144 / 14 | 100 / **0** | 44,0 |
| 144 | 144 / 14 | 144 / **7** | 63,4 |
| 200 | 217 / 16 | 201 / 13 | 88,4 |
| 260 | 260 / 24 | 260 / 22 | 114,4 |
| 300 | 303 / 58 | 300 / 54 | 132,0 |
| 600 | 600 / 308 | 600 / 308 | 264 |

Số trả lời tối đa mà không có lỗi im lặng: **114** với SCORE-OOF (113 với LOCO) so với **4** của bộ ba A2. Đọc đúng: (i) AURC giảm có CI cụm loại trừ 0 ở L2 và L3 (không ở L1: cận trên +0,0019); (ii) mức giảm tập trung ở vùng độ phủ 0,1–0,3, nơi thêm thông tin số nhà phân biệt các dòng cùng "độ thuần 1"; từ độ phủ 0,43 trở lên hai đường gần như trùng (22 so với 24 lỗi); (iii) **các điểm trên đường này là điểm đọc sau khi gộp điểm ngoài fold, không phải ngưỡng chọn ngoài fold** nên chỉ mô tả; điểm vận hành thực sự chọn ngoài fold của SCORE-OOF là dòng SCORE-OOF ở mục 3; (iv) điểm của các fold khác nhau do mô hình khác nhau sinh ra, độ hiệu chuẩn có thể lệch giữa các fold. Đường đầy đủ (1.142 dòng): `tables/t2r2_risk_coverage.csv`; AURC: `t2r2_aurc.csv`.

## 5. Phân tích 24 lỗi im lặng còn lại của ABSTAIN (L2)

Chi tiết từng lỗi (ID_Node, cụm, dạng sáp nhập, số dòng chỉ mục của đáp án và gold trên cùng đường, khoảng số nhà, khoảng cách): `tables/t2r2_error_analysis.csv` (cột `system = T2-REV2-ABSTAIN`; cùng bảng có lỗi của mọi hệ khác, cột `in_abstain_errors`). Số đo:

| Đặc điểm (đếm trên 24) | Số |
|---|---|
| Chỉ một ứng viên có bằng chứng đường (`n_narrowed = 1`) | **24** |
| Phường cũ đúng (gold) có **0 dòng chỉ mục** trên cả đường (mọi chẵn/lẻ, mọi số nhà) | **24** |
| Dạng sáp nhập: Hợp nhất toàn bộ / Tách — nhập chủ yếu / Tách — một phần | 16 / 2 / 6 |
| Cụm: `00004` 14; `09190` 5; `27418`, `09265`, `09187`, `09169`, `00070` mỗi cụm 1 | — |
| Hỗ trợ đúng 1 dòng chỉ mục | 8 |
| Tổng số dòng chỉ mục của cả đường là 1 | 6 (có 3 đường 71–74 dòng và 5 đường 31 dòng) |

Phân nhóm nguyên nhân theo số nhà truy vấn (đo từ chỉ mục):

| Nhóm | Số lỗi | Mô tả đo được |
|---|---|---|
| Số nhà truy vấn không có | 5 | `DiaChi_Moi` không có số nhà → không thể kiểm khoảng |
| Chỉ mục của đáp án không có số nhà cùng chẵn/lẻ | 10 | truy vấn có số nhà, nhưng 0 dòng của phường đáp án mang số nhà cùng tính chẵn/lẻ (6 trong 10 phường đáp án chỉ có đúng 1 dòng, 3 có 6 dòng, 1 có 7 dòng, đều không cùng chẵn/lẻ với truy vấn) |
| Số nhà truy vấn nằm **ngoài** khoảng của đáp án | 9 | cách khoảng 14, 28, 30, 32, 34, 40, 80, 152, 308 số nhà |
| Số nhà truy vấn nằm **trong** khoảng của đáp án | **0** | — |

Hệ quả đo được cho từng hướng đề xuất:
1. **Kiểm khoảng số nhà chỉ bắt được tối đa 9/24** vì 15/24 không có khoảng cùng chẵn/lẻ để so (5 + 10). Có hai điểm chung khác: cả 24 lỗi có đáp án là ứng viên *duy nhất* có bằng chứng và gold *không có dòng nào* trên đường, nên không luật nào chỉ dựa trên chỉ mục này (kể cả margin, vì s2 = 0, và kể cả quét "liên ranh giới" trong phạm vi ứng viên của R6) có thể thấy phường đúng — đúng như cảnh báo ở khối A7.
2. **Cái giá của việc kiểm khoảng** (`t2r2_gate_tradeoff.csv`, các câu trả lời quyết định của ABSTAIN): δ = 2 giữ 42 đúng / 0 sai và loại 194 đúng + 24 sai; δ = 10 giữ 91 / 0 và loại 145 + 24; δ = 25 giữ 124 / 1 và loại 112 + 23; δ = 100 giữ 155 / 7 và loại 81 + 17. Để loại hết 24 lỗi phải bỏ 145–194 câu đúng; vì phần lớn câu trả lời đúng cũng không có số nhà gần trong chỉ mục (chỉ mục thưa: 8.706 dòng cho 4.123 tên đường). Đó là lý do chọn ngoài fold không đẩy tới điểm này (độ phủ < 0,40) và lý do RANGE-FIXED chỉ phủ 0,11.
3. Margin không có tác dụng với 24 lỗi này (s2 = 0, margin = 1): MARGIN không bỏ được lỗi nào của ABSTAIN và tự thêm 4 lỗi mới.

Phần **suy luận** (không đo): nhóm "ngoài khoảng, cách nhiều chục số nhà" gợi ý chỉ mục chỉ thấy một đoạn của trục dài (Lý Thái Tổ, Hoàng Diệu, Lê Hồng Phong, Trần Hưng Đạo ở báo cáo 33); nhóm "đáp án không có số nhà cùng chẵn/lẻ" gợi ý chỉ mục quá thưa chứ không phải ranh giới; việc các lỗi này cần bằng chứng ngoài chỉ mục (nguồn mới, hình học A10) là kết luận từ việc gold có 0 dòng trên đường, không phải đã kiểm.

## 6. Giới hạn

- **Một cụm chiếm phần lớn:** `00004` có 350/600 dòng và 14/24 lỗi; khi nó là fold giữ lại, mô hình chọn chỉ thấy 250 dòng. Câu trả lời của ABSTAIN chỉ đến từ 14/23 cụm; 9 cụm chưa bao giờ có câu trả lời nên số OOF không nói gì về chúng.
- **Rò rỉ hàng xóm:** đã lọc ID, chuỗi, cặp (số nhà, đường) (L2) và toàn bộ tập diff (L3); hàng xóm cùng đường do cùng người gắn nhãn ngoài tập diff vẫn có. Khoảng số nhà càng gần càng nhạy với điều này (RANGE-FIXED δ = 2).
- **Data 07 vòng lặp:** gold là nhãn phường cũ OSM trên chính phần tử, bằng chứng là nhãn phường cũ của phần tử khác trên cùng đường; "đúng" là "khớp nhãn OSM cũ", không phải ranh giới pháp lý (như báo cáo 33).
- **23 cụm:** CI cụm rộng; cận dưới 0,000 ở nhiều Δ là do phân phối bootstrap có nhiều lần lấy mẫu không đổi. Lát M chỉ 5 cụm, "Tách — một phần" 1 cụm.
- **Quy tắc tối thiểu cho chọn ngoài fold:** floor độ phủ 0,40 (hoặc thấp hơn theo ABSTAIN trên phần huấn luyện) là lựa chọn khai báo trước; chọn floor khác sẽ cho điểm vận hành khác (ví dụ không floor sẽ chọn điểm 0 lỗi độ phủ thấp).
- **Chiều đánh giá:** chỉ oracle-segmentation, N2; chưa có điều kiện pipeline. Không có kiểm định bên ngoài Data 07.

## 7. Điểm suy luận thay vì đo

- Giải thích nguyên nhân cho nhóm "ngoài khoảng" và "không có số nhà cùng chẵn/lẻ" (mục 5, đoạn cuối).
- Tác động của rò rỉ hàng xóm lên RANGE-FIXED là dự đoán theo cơ chế, không đo (L3 cho cùng hướng: 48 dòng, 0 lỗi).
- Cận trên 4,5% của RANGE-FIXED là quy tắc ba (giả định độc lập); mẫu thực là 10 cụm không độc lập.

## 8. Tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.91_run_t2_reverse_v2 --out-dir data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1   # thư mục phải chưa tồn tại
python -m unittest tests.test_t2_reverse_v2 -v
python -m unittest discover -s tests
```

Chạy khoảng 1 phút. Chạy lại từ đầu vào thư mục khác: 12/12 file kết quả (`predictions.jsonl`, `metrics.json`, 10 bảng CSV) **trùng SHA-256 từng byte**; chỉ `run_manifest.json` khác ở thời điểm. Bảng CSV: utf-8-sig, không dòng trùng, không dòng lệch cột (`t2r2_main` 36 × 35, `t2r2_metrics` 92 × 35, `t2r2_paired_vs_abstain` 204 × 17, `t2r2_verdicts` 33 × 18, `t2r2_risk_coverage` 1.142 × 10, `t2r2_aurc` 9 × 9, `t2r2_selection_log` 336 × 10, `t2r2_folds` 46 × 5, `t2r2_error_analysis` 222 × 22, `t2r2_gate_tradeoff` 18 × 7).

Test mới: `tests/test_t2_reverse_v2.py`, 19 test (khoảng cùng chẵn/lẻ và khoảng cách, thiếu số nhà, margin và hòa, τ_m = 1 trùng ABSTAIN, gate, cứu bằng khoảng, cảnh báo của từ chối, kích thước lưới, fold không tách cụm và tất định, LOCO, hàm mục tiêu, hồi quy logistic, risk–coverage và AURC tính tay, kiểm manifest và phán quyết của run chính thức, từ chối ghi đè). Bộ test toàn repo (03/11/2026, `~/.venv_dacn`): **826 test, 818 PASS / 8 SKIP / 0 FAIL** (mốc 788 + 19 test của A7 + 19 test của gói A6 chạy song song trong cùng thư mục).
