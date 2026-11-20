# 08. S3: kết quả chấm một lần T2 mới → cũ

**Ngày:** 21/11/2026. Theo [02](02_s3_declaration.md), mục 5, Sửa đổi 1 và 2. **Kết luận:** PRIMARY-v3 không đạt đủ năm tiêu chí: C1, C3, C5 PASS; C2, C4 FAIL. Run đã chấm một lần; S3 trở thành tập phát triển.

Nguồn số chung: `data/processed/evaluation/sprint05/t2_s3_bank_external_20261121_v1/metrics.json` và các bảng `tables/` trong cùng run, trừ nơi dẫn nguồn khác. Manifest SHA-256 `81033a6c84a4de24844050080c87a829d929518cee778d41f8b4aef3f84755cd`; `metrics.json` SHA-256 `4fa9ae5ee6bd31681d5e73c2b7749d3f0b2c5cdb9737c5b9885dd098aaceffb5`. Manifest chứa SHA các bảng và metrics. Không công bố địa chỉ hoặc tên chi nhánh.

## Dữ liệu, bộ lọc và kiểm mù

Ba nguồn ACB/KLB/SHB: 565 dòng chép; đáp án lấy từ địa chỉ cũ trong nguồn, không lấy từ OSM. Bộ chính 468 dòng, 292 cụm mã phường mới; đạt mục tiêu ≥ 450 dòng. Sau lọc MAIN 472 dòng, loại 4 trùng địa điểm. Theo thứ tự bộ lọc: GOLD_NOT_IN_TABLE 26, GOLD_NOT_PARSED 2, GOLD_NO_PROVINCE 1, GOLD_NO_WARD 12, GOLD_AMBIGUOUS 1, ADDRESS_CHANGED 35, NO_NEW_WARD 4, NEW_WARD_INCONSISTENT 1, SINGLE_CANDIDATE 2, OVERLAP_USED_SET 9. OVERLAP so cả hai phía với TB729, A15, A19, A24, C1. Chi tiết số trùng hai phía ở [07](07_s3_label_free.md), nguồn `prepared_v1/label_free_counts.json`.

Danh sách kiểm mù gồm 317 dòng thuộc hợp câu đơn/tập của hai hệ chính và 20 dòng ngẫu nhiên còn lại, tổng 337. Chủ dự án **xác nhận sơ bộ** cả gói; điều phối điền `DUNG` 337/337, không tick từng dòng; không có bản sửa. Đây là cách kiểm được duyệt theo quyết định 31 và [02 mục 9](02_s3_declaration.md), có nguy cơ sai chép chưa phát hiện. SHA kết quả kiểm `d5b29bcf3eb553e165cb53566fe535218e65d0c78b3f2e854d682ecca8bb6011`, danh sách `a1caf8631e4117a662fd69ef4b5da79534fae6d5a8bffd24e7057ba8392e72f8`. Trước khi đọc đáp án đã kiểm SHA candidates `b9a8cb7fc2848f16d5aa93fd1b2932b216e6373a12eea629aafc5152d510ae7a`, parsed `5682da4f3aa1bfc8d7fb73a0a44371b84837e76b19d80c8535345846b5497a24`, frozen answers `683fad623b0a26fac044f3f0dd15b67469730185e0d8de9356a5622be20bf47f`, các file prepared/answers khác và gazetteer; chi tiết SHA trong manifest và [07](07_s3_label_free.md).

## Tiêu chí

| Tiêu chí | Kết quả | Kết luận |
|---|---|---|
| C1 | 173/199 = 0,8693; CI [0,8220; 0,9149], cận dưới ≥ 0,80 | PASS |
| C2 | 100/107 = 0,9346; CI [0,8780; 0,9808]; dưới 0,95 và cận dưới dưới 0,90 | FAIL |
| C3 | 317/468 = 0,6774 ≥ 0,45 | PASS |
| C4 | +7 dòng có thông tin, p = 0,03125; Δ đúng −5, Δ lỗi +1: không đạt điều kiện lỗi | FAIL |
| C5 | 199 câu đơn ≥ 150 | PASS |
| C3-S1 | 306/468 = 0,6538, không tính 11 tập một phường | Mô tả |

CI bootstrap theo mã phường mới, B = 10.000, seed `20261014`; C2 dùng `multi_set_ci_units` của script 110 v1.2: tử và mẫu chỉ tính tập ≥ 2. Phủ C3 gồm tập một phường; 11/11 tập một phường chứa đáp án. C4: kiểm định đổi dấu hai phía theo cụm, tối đa 100.000 mẫu hoặc liệt kê chính xác, seed `20261014`. Đối chứng là PRIMARY+S1 (`v6`), trong đó tập một phường tính là câu đơn. Độ tăng thông tin có ý nghĩa theo kiểm định đã khai báo, nhưng số đúng giảm và số lỗi tăng, nên C4 không đạt.

## Bảng hệ

| Hệ | Đơn: trả lời / đúng / lỗi | Chính xác đơn | Tập ≥ 2: chứa / tổng | Tập 1: chứa / tổng | Phủ thông tin |
|---|---:|---:|---:|---:|---:|
| PRIMARY-v3 | 199 / 173 / 26 | 0,8693 | 100 / 107 | 11 / 11 | 0,6774 |
| PRIMARY+S1 | 203 / 178 / 25 | 0,8768 | 100 / 107 | 0 / 0 | 0,6624 |
| DEFAULT-MAIN | 468 / 189 / 279 | 0,4038 | 0 / 0 | 0 / 0 | 1,0000 |
| REF-A18 | 140 / 119 / 21 | 0,8500 | 58 / 59 | 0 / 0 | 0,4252 |

Nguồn `tables/s3_systems.csv`; CI và số cụm trong cùng bảng. Tập 1 của PRIMARY+S1 được quy thành câu đơn, không tính hai lần.

## So ghép cặp và B0

PRIMARY-v3 so PRIMARY+S1 trên 468 dòng: Δ thông tin +7 (p 0,03125); Δ câu đơn −4 (p 0,50989); Δ đúng −5 (p 0,33667); Δ lỗi +1 (p 1). Nguồn `tables/s3_comparison.csv`.

B0: g trung bình / g chuẩn hoá trung bình của PRIMARY-v3 0,9286 / 0,4742; PRIMARY+S1 0,9011 / 0,4619; DEFAULT-MAIN 0,7158 / 0,4038; REF-A18 0,5716 / 0,2894. Câu sai hoặc từ chối có g = 0; g đúng bằng log2(số ứng viên / số đơn vị trả về). Nguồn `tables/s3_ambiguity.csv`.

Bảng 2×2 chỉ trên câu đơn, cột là đúng/đúng, đúng/sai, sai/đúng, sai/sai so DEFAULT-MAIN: PRIMARY-v3 71/102/9/17; PRIMARY+S1 75/103/8/17; DEFAULT-MAIN 189/0/0/279; REF-A18 46/73/4/17. Nguồn `tables/s3_value_added.csv`; các số g và bảng 2×2 theo từng tầng ở `tables/s3_b0_strata.csv`.

## Phân tầng (mô tả)

Bảng dưới cho PRIMARY-v3; "Đơn" là trả lời / đúng, tỷ lệ là độ chính xác trong số đã trả lời, phủ tính cả tập 1. Nguồn `tables/s3_subsets.csv`; cùng bảng chứa CI và kết quả của bốn hệ.

| Tầng | Dòng | Đơn / đúng | Chính xác | Phủ thông tin |
|---|---:|---:|---:|---:|
| ACB | 348 | 151 / 129 | 0,8543 | 0,7040 |
| KLB | 90 | 31 / 28 | 0,9032 | 0,5667 |
| SHB | 30 | 17 / 16 | 0,9412 | 0,7000 |
| Phường cũ | 396 | 180 / 155 | 0,8611 | 0,7197 |
| Xã cũ | 14 | 4 / 3 | 0,7500 | 0,3571 |
| Thị trấn cũ | 58 | 15 / 15 | 1,0000 | 0,4655 |
| Phường mới | 396 | 178 / 153 | 0,8596 | 0,7172 |
| Xã mới | 70 | 19 / 18 | 0,9474 | 0,4429 |
| Đặc khu mới | 2 | 2 / 2 | 1,0000 | 1,0000 |
| Có đường | 405 | 184 / 161 | 0,8750 | 0,7432 |
| Không đường | 63 | 15 / 12 | 0,8000 | 0,2540 |

Tầng nhỏ chỉ để mô tả, đặc biệt xã cũ 14 dòng. ACB chiếm 348/468 = 74,36% bộ chính.

## So mô tả và giới hạn

A24: PRIMARY 292/264/28, phủ 0,569 trên 875 dòng; C1 Vietcombank: PRIMARY 187/170/17, phủ 0,551 trên 546 dòng; S3: PRIMARY-v3 199/173/26, phủ 0,6774 trên 468 dòng. Nguồn A24 và C1: [79 mục 7](../sprint_04/79_c1_vcb_external_results.md); S3: `tables/s3_systems.csv`. Đây là so sánh mô tả giữa các tập và hệ khác nhau, không phải kiểm định chuyển giao.

- Cả ba nguồn S3 cùng loại ngân hàng, chủ yếu đô thị, ACB chiếm 74,36%. Không xác nhận hiệu quả ở nông thôn hay ở loại nguồn khác.
- Ngân hàng có thể tự ánh xạ theo đích mặc định.
- Kiểm mù chỉ xác nhận sơ bộ; sai chép còn sót có thể làm sai đáp án.
- S1b được chọn hậu nghiệm trên tập phát triển; S2 chưa vào hệ.
- Không chọn lại hệ, tham số hay nhãn sau khi xem kết quả; không chạy lại score.

## Kiểm thử và lệch

Test `tests.test_t2_s3`: 6/6 PASS, gồm từ chối khi SHA lệch và C2 chỉ tính tập ≥ 2. Toàn repo 1.188 test, 5 FAIL / 14 ERROR / 9 SKIP; 19 tên FAIL/ERROR trùng log mốc C1, không có lỗi mới trong test S3. Log `data/interim/sprint05/s3/score_full_tests_v1.log`; bộ test toàn repo chưa xanh. Hậu kiểm chỉ đọc: SHA toàn bộ file trong manifest khớp; 7 CSV có BOM UTF-8, cột chỉ chứa số, tên hệ, mã/nhãn tầng; không có cột địa chỉ.

Lệch ghi nhận:
- `s3_comparison.csv` và `metrics.json` ghi nhãn cột hệ là `PRIMARY` do dùng hàm so sánh của C1; số trong dòng thực tế là PRIMARY-v3 so PRIMARY+S1, theo tham số và thứ tự của script 121 và manifest. Không sửa artifact sau khi đã ghi metrics.
- Manifest chấm ghi SHA script 121 và test S3, nhưng không liệt kê đầy đủ các module bắc cầu như manifest C1. SHA gazetteer được kiểm với bản chuẩn bị trước khi chấm nhưng không chép riêng vào manifest run. SHA câu trả lời, các tệp đầu vào đóng băng và bảng vẫn có trong manifest.
- Báo cáo 07 có đoạn về gói kiểm mù bị lỗi mã hoá từ trước; số và SHA dùng ở đây đối chiếu trực tiếp với tệp gói kiểm mù.
- Bản đầu của báo cáo này mất dấu tiếng Việt do ghi qua PowerShell; điều phối viết lại bằng UTF-8 ngày 21/11/2026, giữ nguyên mọi số, SHA và đường dẫn.
