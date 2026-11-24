# A5b — T3 bản luật với bộ tách PhoBERT-CRF: kết quả

Ngày 25/11/2026. Khai báo: [37](37_a5b_declaration.md). Phép đo thăm dò trên tập đã dùng, chạy một lần, luật và bộ cặp giữ nguyên A5 ([21](21_a5_results.md)). Số liệu: `data/processed/evaluation/sprint05/a5b_t3_pcrf_20261125_v1/` (`metrics.csv`, `by_pair_kind.csv`, `by_source_kind.csv`, `reasons.csv`, `pcrf_missing_fields.csv`, `bootstrap_ci.csv`, `run_manifest.json`). Chuỗi, span, kết quả từng cặp chỉ ở `data/interim/sprint05/a5b/`.

Suy luận: 5.887 chuỗi khác nhau (cũ và mới của 5.888 cặp), 11.763 lượt dùng chuỗi có trạng thái `ok`, 13 lượt `abstain` (`run_manifest.json`, `span_status`; mỗi cặp dùng hai lượt).

## 1. So với A5 (toàn bộ 5.888 cặp)

Nguồn: `metrics.csv`, `bootstrap_ci.csv` (CI 95%, bootstrap cụm, B = 10.000, seed 20261014).

| Hệ | Precision | Recall (CI) | F1 (CI) | Không xác định (CI) |
|---|---:|---:|---:|---:|
| A5, HEUR-JW | 1,000 | 0,330 (0,314–0,347) | 0,496 (0,477–0,516) | 0,619 (0,601–0,637) |
| A5b, PhoBERT-CRF | 1,000 | 0,149 (0,136–0,162) | 0,259 (0,240–0,278) | 0,859 (0,847–0,872) |
| A5b, kết hợp (PhoBERT, lùi HEUR) | 1,000 | 0,346 (0,330–0,364) | 0,515 (0,496–0,533) | 0,548 (0,529–0,567) |

Precision 1,000 vì FP = 0 ở cả ba hệ (CI suy biến thành 1,000). Thay HEUR bằng PhoBERT làm kết quả tệ hơn rõ: recall giảm từ 0,330 xuống 0,149, không xác định tăng từ 0,619 lên 0,859. Biến thể kết hợp chỉ nhỉnh hơn A5 (recall +0,016, không xác định −0,071); CI chồng nhau một phần ở recall và F1, chưa có phép so ghép cặp.

Theo nguồn (recall / không xác định):

| Nguồn | HEUR | PhoBERT | Kết hợp |
|---|---:|---:|---:|
| TB729 | 0,000 / 1,000 | 0,000 / 1,000 | 0,000 / 1,000 |
| A15 | 0,181 / 0,801 | 0,057 / 0,967 | 0,181 / 0,765 |
| A19 | 0,506 / 0,445 | 0,228 / 0,792 | 0,534 / 0,323 |
| A24 | 0,481 / 0,491 | 0,182 / 0,846 | 0,521 / 0,397 |
| C1 | 0,007 / 0,993 | 0,002 / 0,998 | 0,005 / 0,986 |
| S3 | 0,462 / 0,437 | 0,293 / 0,701 | 0,459 / 0,352 |

## 2. Theo loại cặp âm

Nguồn: `by_pair_kind.csv`. Khớp nhầm = 0 ở mọi loại và mọi hệ.

| Loại | n | HEUR tách / KXĐ | PhoBERT tách / KXĐ | Kết hợp tách / KXĐ |
|---|---:|---:|---:|---:|
| a | 1.045 | 374 / 671 | 94 / 951 | 461 / 584 |
| b | 630 | 255 / 375 | 91 / 539 | 319 / 311 |
| c | 224 | 110 / 114 | 33 / 191 | 142 / 82 |
| d | 1.045 | 403 / 642 | 128 / 917 | 484 / 561 |

Trên 2.944 cặp dương: KHỚP 972 (HEUR), 438 (PhoBERT), 1.020 (kết hợp); KHÔNG KHỚP nhầm 129, 44, 234; không xác định 1.843, 2.462, 1.690. Biến thể kết hợp tăng số tách nhầm trên cặp dương từ 129 lên 234 (chưa phân tách trường gây sai).

## 3. Nguyên nhân không xác định còn lại

Nguồn: `reasons.csv`, `pcrf_missing_fields.csv`.

| Mã lý do | PhoBERT, dương | PhoBERT, âm | Kết hợp, dương | Kết hợp, âm |
|---|---:|---:|---:|---:|
| MISSING_COMPONENT | 2.242 | 2.460 | 875 | 693 |
| NO_MATCH (không tra được phường cũ) | 115 | 62 | 466 | 392 |
| AMBIGUOUS_OLD_TO_NEW | 95 | 52 | 268 | 315 |
| NEW_UNIT_UNRESOLVED | 10 | 24 | 81 | 138 |

Thiếu thành phần vẫn là nguyên nhân chính, và ở PhoBERT nó nặng hơn HEUR (HEUR dương 1.205, âm 1.184 theo A5). Trường PhoBERT bỏ trống nhiều nhất trên các cặp dương: số nhà phía cũ 1.907 và phía mới 1.812 trên 2.944 cặp; tỉnh phía mới 432; đường phía cũ 238 và phía mới 290. Số nhà thiếu ở khoảng 65% chuỗi mỗi phía, cũng tương tự trên cặp âm.

Nhãn của PhoBERT: `SoNha` 2.189 span, `Ngo/Hem` 1.766 span trên 5.887 chuỗi (đếm lại từ `pcrf_spans.jsonl`). Một số chuỗi dạng "Số n" được gán `Ngo/Hem`, mà luật chỉ nhận `SoNha` (khai báo 37). Chưa kiểm từng dòng nên chưa gán chắc nguyên nhân; đây là giả thuyết cần kiểm trước khi đổi ánh xạ ở một lượt đo mới.

Sau khi bổ sung bằng HEUR, các lý do còn lại là lỗi tra bảng (không tra được, nhiều đích), tức ngoài phạm vi bộ tách.

## 4. Giới hạn

- Cặp dương, cặp âm và nhãn như A5: cùng/khác theo cách dựng, không phải bốn nhãn của đặc tả T3. Không thay thế bộ tách đã thử ngoài PhoBERT-CRF `pcrf_seed42`.
- Ánh xạ span → trường là lựa chọn của gói này (chỉ `SoNha` thành số nhà). Một ánh xạ khác (ví dụ nhận `Ngo/Hem`) sẽ cho kết quả khác; không thử theo khai báo.
- PhoBERT-CRF được huấn luyện cho T0 trên địa chỉ có nhãn 11 lớp, không phải cho đủ năm trường của luật. Điểm T0 cao (F1 0,9843, `docs/sprints/sprint_03/49_sprint3_final_results.md`) không dẫn tới recall T3 cao.
- Cụm bootstrap là nguồn + dòng cũ; cặp âm chung neo cũ với cặp dương cùng dòng. Chưa có so sánh ghép cặp giữa các hệ.
- Hai hệ HEUR và kết hợp dùng chung trường HEUR đã lưu từ A5 (chạy từ repo chính); không tách lại.
- Tập đã dùng cho các gói T2; kết quả là số tham khảo cho đồ án, không phải test ngoài mới.

## 5. Kiểm thử

`tests/test_s5_t3_pcrf.py`: 4 test đạt (ánh xạ nhãn theo offset, trường thiếu và nhãn khác bỏ trống, span cuối thắng, kết hợp chỉ điền trường rỗng). Chạy từ script: `136_t3_pcrf.py prepare`, `136a_t3_pcrf_spans.py` (runtime neural, khoảng 3 phút cho 5.887 chuỗi), `136_t3_pcrf.py score`.
