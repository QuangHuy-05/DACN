# A5 — T3 bản luật: kết quả

Ngày 22/11/2026. Khai báo: [20](20_a5_declaration.md) (kèm mục "Sửa đổi"). Đây là phép đo thăm dò trên các tập đã dùng, chạy một lần, không tinh chỉnh luật. Số liệu: `data/processed/evaluation/sprint05/a5_t3_rules_20261122_v1/` (`metrics.csv`, `pair_counts.csv`, `by_pair_kind.csv`, `by_source_kind.csv`, `reasons.csv`, `run_manifest.json`). Cặp và kết quả từng dòng (có địa chỉ) chỉ ở `data/interim/sprint05/a5/`.

## 1. Bộ cặp

Seed `20261122`. Không dòng nào thiếu chuỗi cũ hoặc mới (`dropped_missing_text` rỗng).

| Nguồn | Dương | a | b | c | d |
|---|---:|---:|---:|---:|---:|
| TB729 | 188 | 42 | 34 | 6 | 0 |
| A15 | 331 | 134 | 108 | 44 | 146 |
| A19 | 536 | 188 | 94 | 44 | 174 |
| A24 | 875 | 323 | 202 | 78 | 369 |
| C1 | 546 | 172 | 76 | 2 | 166 |
| S3 | 468 | 186 | 116 | 50 | 190 |
| **Tổng** | **2944** | **1045** | **630** | **224** | **1045** |

Nguồn: `pair_counts.csv`. Âm tổng 2944, cân bằng với dương. Sức chứa b chỉ 630 và c chỉ 224 (`run_manifest.json`, `capacity`), nên phần thiếu của b, c được chuyển sang a và d theo thứ tự khai báo; không thiếu tổng (`shortfall` = 0). TB729 không có loại d vì địa chỉ cũ của bộ này không tra được phường cũ (thiếu tỉnh).

## 2. Thước đo

KHỚP là lớp dương. FN gồm mọi cặp dương không dự đoán KHỚP (nguồn: `metrics.csv`).

| Nhóm | n | TP | FP | FN | Precision | Recall | F1 | KHÔNG XÁC ĐỊNH |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toàn bộ | 5888 | 972 | 0 | 1972 | 1,000 | 0,330 | 0,496 | 0,619 |
| TB729 | 270 | 0 | 0 | 188 | — | 0,000 | 0,000 | 1,000 |
| A15 | 763 | 60 | 0 | 271 | 1,000 | 0,181 | 0,307 | 0,801 |
| A19 | 1036 | 271 | 0 | 265 | 1,000 | 0,506 | 0,672 | 0,445 |
| A24 | 1847 | 421 | 0 | 454 | 1,000 | 0,481 | 0,650 | 0,491 |
| C1 | 962 | 4 | 0 | 542 | 1,000 | 0,007 | 0,015 | 0,993 |
| S3 | 1010 | 216 | 0 | 252 | 1,000 | 0,462 | 0,632 | 0,437 |

Trên cặp dương (2944): KHỚP 972 (0,330), KHÔNG KHỚP nhầm 129 (0,044), KHÔNG XÁC ĐỊNH 1843 (0,626). Trên cặp âm (2944): khớp nhầm 0, tách đúng 1142 (0,388), KHÔNG XÁC ĐỊNH 1802 (0,612).

Precision 1,000 có mẫu số 972 và FP = 0 trên 2944 cặp âm; luật bảo thủ nên precision cao, nhưng cặp âm là tổng hợp (mục 5).

## 3. Lỗi theo loại cặp âm

Nguồn: `by_pair_kind.csv`.

| Loại | n | Khớp nhầm | Tách đúng | Không xác định |
|---|---:|---:|---:|---:|
| a (khác phường mới) | 1045 | 0 | 374 (0,358) | 671 (0,642) |
| b (cùng phường, khác đường) | 630 | 0 | 255 (0,405) | 375 (0,595) |
| c (cùng đường, khác số nhà) | 224 | 0 | 110 (0,491) | 114 (0,509) |
| d (cùng phường mới, phường cũ khác) | 1045 | 0 | 403 (0,386) | 642 (0,614) |

Không có khớp nhầm ở loại nào, kể cả d. Mất mát nằm ở KHÔNG XÁC ĐỊNH, không ở sai nhầm.

## 4. Nguyên nhân KHÔNG XÁC ĐỊNH và lỗi trên cặp dương

Nguồn: `reasons.csv`. Cặp dương: thiếu thành phần 1205 (0,409), không tra được phường cũ 382, nhiều đích cũ → mới 194, phường mới không phân giải 62. Cặp âm có cùng cơ cấu: thiếu thành phần chiếm 1184/1802 (a 403, b 287, c 86, d 408).

Thiếu thành phần là do HEUR-JW không ra đủ năm trường (tỉnh, quận/huyện, phường, đường, số nhà) mỗi phía; luật đòi cả đường lẫn số nhà. Theo nguồn:

- TB729: 188/188 thiếu thành phần. Chuỗi TB729 không có tỉnh ở phía cũ (186/188) và phía mới (188/188).
- C1: 289 không tra được phường cũ, 231 thiếu thành phần; chỉ 4/546 KHỚP. Mẫu C1 thiên về xã nông thôn, nhiều dòng không có đường hoặc số nhà (đường thiếu 121 cũ / 115 mới, số nhà 192 / 186).
- A15: 143 thiếu thành phần trên 331 dòng.

129 cặp dương bị tách sai (KHÔNG KHỚP): A15 24, A19 17, A24 20, S3 68. Nguyên nhân mã là `FIELD_DIFFERENCE`; chưa phân tách trường nào khác (đường hay số nhà hay phường). S3 chiếm 68/129, chưa kiểm từng dòng.

## 5. Giới hạn

- Cặp dương lấy từ phụ lục ngân hàng và TB729: đều là cặp cùng địa điểm theo nguồn, địa chỉ đơn giản, không phải cặp người dùng thật.
- Cặp âm tổng hợp bằng cách ghép địa chỉ cũ dòng i với địa chỉ mới dòng j cùng nguồn. Loại a, d ghép được nhiều nên 1045 mỗi loại là chia lại phần thiếu của b, c (không phải mục tiêu chia đều 736). Loại b, c ít (630, 224) do cùng phường mà khác đường hoặc số nhà hiếm trong một nguồn.
- Nhãn là cùng/khác theo cách dựng (`latent_truth`), không phải bốn nhãn của đặc tả T3. Không suy ra chất lượng `SAME_CONDITIONAL`, `DIFFERENT`, `UNDETERMINED` từ phép đo này.
- Các tập đã dùng cho các gói T2; kết quả này là hệ cơ sở cho ĐATN, không phải test ngoài mới.
- Precision 1,000 và FP = 0 chỉ có nghĩa trên cặp âm dựng như trên; ghép khó hơn (cùng tòa nhà, cùng đường khác phường cũ có tên tương tự) chưa được thử.
- HEUR-JW khóa nạp từ repo chính vì worktree có JSON gazetteer bị đổi CRLF (mục "Sửa đổi" 4 của [20](20_a5_declaration.md)).
- Chưa có phép so ghép cặp hay khoảng tin cậy; chỉ báo số đếm.

## 6. Kiểm thử

`tests/test_s5_t3_rules.py`: 6 test đạt (luật quyết định, đếm và thước đo, loại cặp độc quyền, chia chỉ tiêu, chọn mỗi neo một cặp mỗi lượt, loại cặp trùng chuỗi dương). Toàn repo: 1217 test, 5 FAIL, 14 ERROR, 9 SKIP, đúng 19 lỗi môi trường đã biết.
