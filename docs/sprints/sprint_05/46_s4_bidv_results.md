# 46. S4-BIDV: kết quả chấm một lần (T2 mới → cũ, chế độ M2)

**Ngày:** 30/11/2026. **Theo:** [45](45_s4_bidv_declaration.md). **Kết luận:** M2 đạt tiêu chí khai báo (độ chính xác câu đơn ≥ 0,90): 56/59 = 0,9492. Kết quả **chỉ mô tả**: cỡ mẫu nhỏ, CI rộng, không đủ công suất NI (cần khoảng 283). Tỷ lệ tập ≥ 2 chứa đáp án là 40/46 = 0,8696, thấp hơn 0,962 của năm nguồn phát triển. Run đã chấm một lần; S4-BIDV thành tập phát triển.

Nguồn số: `data/processed/evaluation/sprint05/s4_bidv_20261130_v1/metrics.json` (SHA-256 `d60bbdb1d1891e62f061d0c6c0beaa45ec9449f4ad4b02a7f7596571a7c24bba`), `tables/s4_bidv_systems.csv`, `run_manifest.json` (SHA-256 `46a6d1ffd8a3b705fa456980b573329b9de919cf56d707818cd5c76671431c16`). Chỉ số đếm; không có địa chỉ. SHA câu trả lời đóng băng trước khi chấm: `cb1dda9b03d74a355b735f25df9e438c96f9589515d080c9c04faea67183badf` (đã ghi ở 45; mã từ chối chấm nếu thiếu).

## Dữ liệu và kiểm tra đáp án

- 9 file HTML BIDV, 199 cặp, 0 UNCLEAR (`extract_check.json`).
- Bộ chính 181 dòng, 122 cụm theo mã phường mới. Loại 18: ADDRESS_CHANGED 12, GOLD_NOT_IN_TABLE 3, GOLD_NO_WARD 1, OVERLAP_USED_SET 2 (`prepared_v1/label_free_counts.json`).
- Kiểm tự động 100%: 199/199 chuỗi cũ và mới có trong văn bản gốc; 181/181 chuỗi xã/phường cũ của đáp án có trong văn bản gốc; 181/181 xã mới là đích của xã cũ theo bảng nguồn.
- **Chưa có kiểm mù của chủ dự án.** Sai trích chưa phát hiện có thể làm sai đáp án.
- Cổng ≥ 30 dòng: GATE_PASS.

## Bảng tổng (181 dòng, cụm = mã phường mới, B = 10.000, seed 20261014)

| Hệ | Câu đơn: trả lời / đúng / lỗi | Chính xác đơn [CI] | Tập ≥ 2: chứa / tổng | Phủ thông tin [CI] | U |
|---|---:|---|---:|---|---:|
| **M2** | 59 / 56 / 3 | 0,9492 [0,8727; 1,0000] | 40 / 46 = 0,8696 [0,7674; 0,9583] | 105/181 = 0,5801 [0,5000; 0,6548] | 29 |
| V6 (hệ nền) | 54 / 51 / 3 | 0,9444 [0,8600; 1,0000] | 29 / 33 = 0,8788 [0,7632; 0,9722] | 87/181 = 0,4807 [0,3875; 0,5674] | 24 |
| DEFAULT-MAIN | 181 / 89 / 92 | 0,4917 [0,4000; 0,5926] | 0 / 0 | 1,0000 | −739 |

Câu đơn gồm tập 1 phường. Mức thu hẹp g trung bình của tập M2: 1,113 (V6: 1,202). Nguồn: `metrics.json`.

- **Tiêu chí:** độ chính xác câu đơn ≥ 0,90. M2 = 0,9492: `PASS_DESCRIPTIVE`. Cận dưới CI 0,8727 nằm dưới 0,90, nên không loại trừ độ chính xác thấp hơn.
- **Độ nhạy cụm theo tài liệu** (9 cụm, chỉ tham khảo): chính xác đơn 0,9492 [0,8689; 1,0000]; phủ 0,5801 [0,4970; 0,6740].
- **Lỗi im lặng:** 3 câu đơn sai (V6 cũng 3). Cả ba ở đơn vị mới là phường: NINHBINH 1, VINHLONG 2.
- **M2 so V6:** thêm 18 dòng có thông tin (87 → 105), thêm 5 câu đúng (51 → 56), không thêm lỗi đơn. H1 thêm 11 dòng, trong đó 5 câu đơn mới, cả 5 đúng; H2 thêm 7 dòng, 6 tập chứa đáp án. Tập ≥ 2 tăng 33 → 46; chứa đáp án 29 → 40 (tập sai: V6 4, M2 6). Không có ghép cặp kiểm định (cỡ nhỏ).

## Theo tài liệu (M2; V6 trong ngoặc ở cột phủ)

| Tài liệu | Dòng | Phủ M2 (V6) | Câu đơn: trả lời / đúng | Tập ≥ 2: chứa / tổng |
|---|---:|---:|---:|---:|
| ANGIANG | 23 | 0,826 (0,783) | 13 / 13 | 4 / 6 |
| CAMAU | 14 | 0,643 (0,429) | 2 / 2 | 5 / 7 |
| DONGTHAP | 23 | 0,652 (0,652) | 10 / 10 | 5 / 5 |
| HUNGYEN | 20 | 0,600 (0,550) | 6 / 6 | 6 / 6 |
| NGHEAN | 9 | 0,667 (0,667) | 4 / 4 | 2 / 2 |
| NINHBINH | 31 | 0,452 (0,387) | 10 / 9 | 3 / 4 |
| QUANGNINH | 28 | 0,571 (0,500) | 7 / 7 | 9 / 9 |
| THANHHOA | 9 | 0,444 (0,000) | 0 / 0 | 4 / 4 |
| VINHLONG | 24 | 0,417 (0,208) | 7 / 5 | 2 / 3 |

Tài liệu nhỏ (9 đến 14 dòng) chỉ để mô tả. VINHLONG có 2 trong 3 lỗi đơn. Nguồn: `metrics.json` mục `strata`.

## Theo loại đơn vị (đô thị / nông thôn), có/không đường (M2; V6 trong ngoặc ở cột phủ)

| Tầng | Dòng | Phủ M2 (V6) | Đơn: trả lời / đúng | Chính xác đơn | Tập ≥ 2: chứa / tổng |
|---|---:|---:|---:|---:|---:|
| Phường mới | 112 | 0,670 (0,562) | 36 / 33 | 0,917 | 35 / 39 |
| Xã mới | 65 | 0,431 (0,338) | 21 / 21 | 1,000 | 5 / 7 |
| Đặc khu mới | 4 | 0,500 (0,500) | 2 / 2 | 1,000 | 0 / 0 |
| Phường cũ | 112 | 0,688 (0,580) | 38 / 35 | 0,921 | 35 / 39 |
| Thị trấn cũ | 53 | 0,491 (0,377) | 20 / 20 | 1,000 | 4 / 6 |
| Xã cũ | 16 | 0,125 (0,125) | 1 / 1 | 1,000 | 1 / 1 |
| Có đường | 125 | 0,712 (0,656) | 50 / 47 | 0,940 | 34 / 39 |
| Không đường | 56 | 0,286 (0,089) | 9 / 9 | 1,000 | 6 / 7 |

Xã cũ chỉ 16 dòng và phủ 0,125: khả năng ở nông thôn **không** được xác nhận. Xã mới (65) phủ thấp hơn phường (0,431 so 0,670) nhưng câu đơn đúng 21/21. Tầng nhỏ chỉ mô tả.

## So mô tả với S3, C1 và phát triển

| Tập | Hệ | Câu đơn: trả lời / đúng / lỗi | Chính xác đơn | Phủ thông tin | Dòng | Nguồn |
|---|---|---:|---:|---:|---:|---|
| S4-BIDV | M2 | 59 / 56 / 3 | 0,949 | 0,580 | 181 | bảng trên |
| S3 | PRIMARY-v3 (không H1/H2) | 199 / 173 / 26 | 0,869 | 0,677 | 468 | [08](08_s3_results.md) |
| C1 Vietcombank | PRIMARY | 187 / 170 / 17 | 0,909 | 0,551 | 546 | [79](../sprint_04/79_c1_vcb_external_results.md) |
| Năm nguồn phát triển | M2 | n/a | 0,914 | 0,633 | 2.476 | [36](36_modes_results.md) |

Tập khác cỡ, khác hệ, khác cách chọn: so sánh mô tả, không phải kiểm định chuyển giao. Độ phủ BIDV (0,580) thấp hơn S3 (0,677) và phát triển (0,633). Khoảng chênh khoảng 5 điểm so với phát triển nằm trong CI của BIDV ([0,500; 0,655]), nên không kết luận.

## Giới hạn

- Cỡ mẫu: 59 câu đơn, 46 tập ≥ 2. CI rộng. Không đủ công suất NI (~283 dòng).
- Đáp án trích tự động từ HTML, chỉ có kiểm tự động; chưa kiểm mù. Ngân hàng có thể tự ánh xạ theo đích mặc định [R4-47].
- Nguồn cùng loại ngân hàng như S3, A15, A19, A24, C1; 112/181 phường mới. Nông thôn (xã cũ 16 dòng) gần như chưa được kiểm chứng.
- Tập ≥ 2 chứa đáp án 0,870, dưới mức 0,95 của tiêu chí phát triển ([35](35_modes_declaration.md)). Sáu tập sai trên 46. Không có tiêu chí khai báo cho tập ở S4-BIDV, nên ghi nhận như số mô tả.
- Mã PhoBERT-CRF `pcrf_seed42` đóng băng; chạy một lần, không chọn lại hệ hay tham số sau khi xem kết quả.

## Kiểm thử và artifact

- `python -m unittest tests.test_s5_s4_bidv`: 8/8 đạt (HTML giả, tên giả).
- Tái lập: v6 dựng lại lệch 0 dòng so với đường chạy C1; cổng phát triển `MATCH_NO_GOLD` đạt.
- Row-level (có địa chỉ) ở `data/interim/sprint05/s4_bidv/` (gitignored). Chưa chạy toàn bộ bộ test repo.
- Mã: `scripts/141_s4_bidv.py`, `scripts/141a_s4_bidv_pcrf_spans.py`, `src/evaluation/s5_s4_bidv.py`, `tests/test_s5_s4_bidv.py`.
