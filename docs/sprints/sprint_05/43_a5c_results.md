# A5c: kết quả sửa số nhà PhoBERT-CRF cho T3 bản luật

Ngày 27/11/2026. Khai báo: [42](42_a5c_declaration.md). Chạy một lần trên tập đã dùng (`MEASURED_ONCE_ON_USED_SETS`), không chạy lại mô hình, không chỉnh luật sau khi xem.
Nguồn số: `data/processed/evaluation/sprint05/a5c_t3_fix_20261127_v1/` (`metrics.csv`, `bootstrap_ci.csv`, `by_pair_kind.csv`, `fix_missing_fields.csv`, `ngohem_*.csv`). 2.944 cặp dương, 2.944 cặp âm.

## Cổng không nhãn

1.766 span Ngo/Hem (cần tối thiểu 100): ĐẠT. 1.442 dạng số nhà thuần, 16 dạng "số nhà rồi ngõ", 2 ngõ đứng đầu, 306 dạng khác (`ngohem_totals.csv`).

## So A5, A5b, A5c (toàn bộ, 5.888 cặp)

| Hệ | Precision | Recall (CI 95%) | F1 | Không xác định | TP |
|---|---|---|---|---|---|
| A5 HEUR | 1,000 | 0,330 (0,314-0,348) | 0,496 | 0,619 | 972 |
| A5b PhoBERT | 1,000 | 0,149 (0,136-0,162) | 0,259 | 0,859 | 438 |
| A5b kết hợp | 1,000 | 0,346 (0,330-0,364) | 0,515 | 0,548 | 1.020 |
| A5c PhoBERT (sửa số nhà) | 1,000 | 0,275 (0,260-0,292) | 0,432 | 0,706 | 811 |
| A5c kết hợp | 1,000 | 0,369 (0,352-0,387) | 0,539 | 0,516 | 1.087 |

Khớp nhầm (FP) bằng 0 ở mọi hệ; CI precision 1,0-1,0.

## Theo nguồn (recall / không xác định)

| Nguồn | A5 HEUR | A5b PhoBERT | A5c PhoBERT | A5b kết hợp | A5c kết hợp |
|---|---|---|---|---|---|
| a15 | 0,181 / 0,801 | 0,057 / 0,967 | 0,221 / 0,781 | 0,181 / 0,765 | 0,245 / 0,705 |
| a19 | 0,506 / 0,445 | 0,228 / 0,793 | 0,362 / 0,637 | 0,534 / 0,323 | 0,539 / 0,313 |
| a24 | 0,481 / 0,491 | 0,182 / 0,846 | 0,379 / 0,637 | 0,521 / 0,397 | 0,545 / 0,351 |
| c1 | 0,007 / 0,993 | 0,002 / 0,998 | 0,005 / 0,993 | 0,005 / 0,987 | 0,005 / 0,987 |
| s3 | 0,462 / 0,437 | 0,293 / 0,701 | 0,447 / 0,493 | 0,459 / 0,353 | 0,506 / 0,304 |
| tb729 | 0 / 1,0 | 0 / 1,0 | 0 / 1,0 | 0 / 1,0 | 0 / 1,0 |

## Theo loại âm (số cặp âm được tách đúng / không xác định)

| Loại (n) | A5 HEUR | A5b PhoBERT | A5c PhoBERT | A5b kết hợp | A5c kết hợp |
|---|---|---|---|---|---|
| a (1.045) | 374 / 671 | 94 / 951 | 275 / 770 | 461 / 584 | 515 / 530 |
| b (630) | 255 / 375 | 91 / 539 | 195 / 435 | 319 / 311 | 347 / 283 |
| c (224) | 110 / 114 | 33 / 191 | 86 / 138 | 142 / 82 | 149 / 75 |
| d (1.045) | 403 / 642 | 128 / 917 | 282 / 763 | 484 / 561 | 535 / 510 |

## Kết luận

- Sửa số nhà tăng recall PhoBERT thuần từ 0,149 lên 0,275 (gần gấp đôi); số chuỗi thiếu số nhà ở cặp dương giảm: phía cũ 1.907 -> 1.196, phía mới 1.812 -> 1.095 (`fix_missing_fields.csv`, `a5b.../pcrf_missing_fields.csv`).
- PhoBERT thuần vẫn thấp hơn HEUR (0,275 so 0,330). Cải thiện nằm ở nguồn a15, a19, a24, s3 gần mức HEUR; a15 PhoBERT sửa (0,221) vượt HEUR (0,181).
- Kết hợp A5c đạt recall 0,369, F1 0,539, không xác định 0,516: tốt nhất trong năm hệ, hơn A5b kết hợp 0,023 recall (CI hai hệ chồng nhau một phần, chưa kiểm ghép cặp). Precision vẫn 1,0.
- Phần còn lại nằm ở nơi khác: tb729 (cả 270 cặp không xác định) và c1 (0,993) không đổi; nguyên nhân là thiếu tỉnh ở phía mới (432 cặp dương) và thiếu đường, không phải số nhà.

## Giới hạn

- Tập đã dùng, đo một lần; không dùng làm kiểm tra sạch. Số liệu thăm dò.
- Mẫu số nhà được mở rộng một lần trước khi chấm (ghi ở khai báo 42).
- Span Ngo/Hem đầu tiên dạng số có thể là số ngõ, không phải số nhà (148 span "sau span khác" không có SoNha). Với FP = 0 thì chưa thấy hại, nhưng chưa kiểm riêng.
- 306 span Ngo/Hem dạng khác (tổ, thửa, tòa nhà) bỏ qua.
- Chưa kiểm ghép cặp (McNemar) giữa A5b kết hợp và A5c kết hợp.
- Không đo mức đúng của span số nhà so với nhãn vàng; chỉ đo ảnh hưởng lên quyết định T3.
