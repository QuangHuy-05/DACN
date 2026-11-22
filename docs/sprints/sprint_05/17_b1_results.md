# B1 — Dựng v8 và cổng không nhãn

**Ngày:** 22/11/2026. Kết luận **NEGATIVE trên dữ liệu phát triển**, vững với cả hai khả năng đúng/sai của ba dòng S3 chưa được rà soát gold. Ba dòng không được gán nhãn mới; các tỷ lệ phụ thuộc chúng chỉ có khoảng giá trị, không phải số chính xác. Các tập này đã được sử dụng, không phải kiểm tra ngoài.

## Dựng v8

Nguồn và diễn giải ghép mã được sửa đổi tại [16](16_b1_declaration.md). `v8/build_report.json` ghi các số sau:

| Chỉ số | Số lượng |
|---|---:|
| Mã trong bảng sáp nhập / mã feature | 3.321 / 3.321 |
| Mã khớp / mã bảng không khớp / mã feature không khớp | 3.321 / 0 / 0 |
| Mã có cạnh nguyên tử trong gazetteer | 3.316 |
| Đa giác cũ bị cắt mất trên 1% diện tích | 4.881 |
| Đa giác lớp 1 bị loại do tỷ lệ diện tích nhỏ hơn 0,5 | 28 |
| Phường cũ được bù | 424 |
| Phường cũ còn thiếu và không bù được | 337 |
| Đa giác cũ hợp lệ v6 / v8 | 9.302 / 9.698 |

Năm mã không có cạnh nguyên tử thuộc các chuyển tiếp phi nguyên tử. Số cắt và số loại có thể giao nhau; một phường bị loại có thể được bù. Số chưa bù được đếm phường cũ duy nhất còn thiếu trong đồ thị; các lý do được thống kê theo phường mới và không cộng trực tiếp thành số phường cũ: 148 phường mới thiếu nhiều thành phần, 39 trường hợp thành phần thiếu bị tách, 9 trường hợp phần dư quá nhỏ hoặc không hợp lệ. Còn 2.696 phường mới không thiếu thành phần. Phần dư được tính sau cắt và loại, không dùng kết quả bù tiếp theo để bù dây chuyền.

SHA-256 `v8/old_wards.csv`: `09f11f1327926f9bcda629b69d677534ff2459a17e3fa1020d9c4e54dac43d9f`. SHA-256 `v8/build_report.json`: `5c9c76a5f60ef0650eb1f5c7a5115a16ea451d36dac3042111e1f347b91609e8`. `v8/sha256.json` lưu SHA của đa giác, audit và báo cáo; hình học và audit chỉ ở `data/interim/`.

## Cổng không nhãn

`gate.json` đếm mỗi dòng đủ điều kiện một lần nếu có ít nhất một ứng viên thuộc tập phường cũ bị cắt trên 1%, bị loại hoặc được bù. Kết quả **PASS**: 2.449/2.944 dòng, so với ngưỡng tối thiểu 30.

| Nguồn | Dòng đủ điều kiện | Dòng bị ảnh hưởng |
|---|---:|---:|
| TB729 | 188 | 147 |
| A15 | 331 | 275 |
| A19 | 536 | 443 |
| A24 | 875 | 728 |
| C1 | 546 | 478 |
| S3 | 468 | 378 |
| Tổng | 2.944 | 2.449 |

Năm nguồn đầu dùng projection không nhãn của dump và kiểm tập ứng viên khớp đồ thị. S3 dùng riêng các cột ID, cờ `main` và mã cụm từ tệp chuẩn bị; tập ứng viên lấy từ đồ thị theo mã. Kết quả cổng chỉ đo phạm vi bị ảnh hưởng, không đo độ đúng.

## Kiểm thử và trạng thái

`python -m unittest tests.test_s5_crosswalk -v`: 7 kiểm thử đạt. Toàn repository: 1.205 kiểm thử, 14 lỗi, 5 thất bại, 9 bỏ qua; log `data/interim/sprint05/b1/unittest_all_retry.log` cho thấy các lỗi gồm hash corpus/gazetteer và tài nguyên môi trường. Không khẳng định toàn bộ nguyên nhân đã được xác minh. Chưa thay raw, gold hay split; chưa commit.

Ranh giới mới là dữ liệu cộng đồng, độ chính xác hình học chưa được kiểm độc lập. Phần bù dựa trên giả định hợp các thành phần cũ bằng phường mới; giả định có thể sai khi điều chỉnh một phần lãnh thổ.

## Tiến độ lượt tiếp theo

Đã tái lập v6 khớp câu trả lời đóng băng trên cả sáu nguồn: TB729 188, A15 331, A19 536, A24 875, C1 546 và S3 468 dòng, đều 0 lệch. SHA từng tệp đối chiếu và kết quả được lưu trong `data/interim/sprint05/b1/answers_v1/`. SHA nguồn S1 là `8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893`; SHA nguồn S3 là `683fad623b0a26fac044f3f0dd15b67469730185e0d8de9356a5622be20bf47f`.

Lượt v8 đầu dừng trước khi đóng băng câu trả lời do lỗi phép chiếu; xử lý được khai báo trong mục Sửa đổi của [16](16_b1_declaration.md). Đã chạy lại và đóng băng sáu nguồn trước khi đọc gold. Không thể tách riêng tác động các bước 2–4 từ hai hệ đầu/cuối; ghi **chưa tách**.

## Tiêu chí và giới hạn gold

Cổng chấm đầy đủ dừng vì 3/468 dòng S3 có câu trả lời v8 nhưng không nằm trong 337 dòng gold đã rà soát. Ba dòng trước đó đều abstain; v8 có một câu đơn và hai tập. Không mở lại nhãn. Các khoảng dưới đây xét lần lượt cả ba sai và cả ba đúng; đó là giả định biên, không phải kết quả gán nhãn. Năm nguồn đầu dùng toàn bộ gold hiện có. Với S3 và gộp, các giá trị trong khoảng không xác định chính xác từ gold đã duyệt.

| Nguồn | Dòng | C1 đúng/câu đơn mới | C2 chứa/tập mới | C3 Δ thông tin; cụm tăng | C4 lỗi mới/sửa |
|---|---:|---:|---:|---:|---:|
| TB729 | 188 | 1/1 | 1/1 | +2; 1 | 0/0 |
| A15 | 331 | 0/2 | 1/2 | −3; 1 | 2/0 |
| A19 | 536 | 2/3 | 4/4 | +2; 3 | 1/0 |
| A24 | 875 | 3/6 | 6/6 | +6; 6 | 2/0 |
| C1 | 546 | 4/5 | 6/6 | +4; 4 | 0/0 |
| S3 | 468 | 0–1/1 | 0–2/2 | +1; 2 | 0/0 |
| **Gộp** | **2.944** | **10–11/18** | **18–20/21** | **+12; 8** | **5/0** |

Gộp: C1 tối đa 11/18 = 61,1%, không đạt 90%; C2 nằm trong 85,7–95,2%, chưa xác định đạt hay không; C3 +12 < +15 dù trải 8 cụm; C4 5 lỗi mới > 0 lỗi sửa. Do C1, C3 và C4 đều không đạt ngay ở biên thuận lợi, kết luận **NEGATIVE** không phụ thuộc ba nhãn thiếu. C4 theo quy ước S1 đã ghi tại mục Sửa đổi.

Bootstrap theo cụm mã xã mới, B=10.000, seed 20261014: CI 95% của C1 là [31,6%; 76,9%] ở biên tất cả sai và [35,7%; 80,0%] ở biên tất cả đúng; C2 tương ứng [77,8%; 100%] và [89,7%; 100%]. CI của chênh lệch tỷ lệ dòng có thông tin là [−0,66; +1,56] điểm phần trăm. Đây là các CI theo kịch bản giả định, không xác lập đúng/sai ba gold.

## Mô tả hệ v6 và v8

Mỗi ô ghi `câu đơn/đúng/lỗi; tập từ 2/chứa; có thông tin / tổng`. Số trong khoảng phụ thuộc ba gold S3 chưa rà soát. Tập một phần tử tính là câu đơn; các tập từ hai phần tử tách riêng.

| Nguồn | v6 | v8 |
|---|---|---|
| TB729 | 72/68/4; 13/13; 85/188 (45,2%) | 73/69/4; 14/14; 87/188 (46,3%) |
| A15 | 159/146/13; 76/73; 235/331 (71,0%) | 157/142/15; 75/71; 232/331 (70,1%) |
| A19 | 186/172/14; 115/112; 301/536 (56,2%) | 186/171/15; 117/114; 303/536 (56,5%) |
| A24 | 317/287/30; 181/175; 498/875 (56,9%) | 319/286/33; 185/180; 504/875 (57,6%) |
| C1 | 198/180/18; 103/96; 301/546 (55,1%) | 199/180/19; 106/100; 305/546 (55,9%) |
| S3 | 203/178/25; 107/100; 310/468 (66,2%) | 202/176–177/25–26; 109/100–102; 311/468 (66,5%) |
| **Gộp** | **1.135/1.031/104; 595/569; 1.730/2.944 (58,8%)** | **1.136/1.024–1.025/111–112; 606/579–581; 1.742/2.944 (59,2%)** |

## SHA và lưu vết

SHA-256 từng câu trả lời v8, thứ tự TB729, A15, A19, A24, C1, S3:

```text
c02974174b69757f5306f206be98447b14b6de2851806d30df4233fea54b17ad
9afdceb584f5146b91529684fda57f3285d6236e767bb908e27d10d88e0aa3fb
38de1a8079488fd0f994ec1554b7e48babb80f77074b9e3f3b3e587eaf3664d1
428cfbd5c5151a72647e9f4a4d2a43b03f6e7a3aa43677ca2e7bc23c453e7065
7f9dd67429555db2e717d9e0bf52e89ce4af59f489aa947263797387ca915e97
9940b3fd83e463783d5ff20f72631e5837a94d813d6662689f0bbe61e7ef7690
```

Tệp chỉ số đếm `data/processed/evaluation/sprint05/b1_crosswalk_20261122_v1/sensitivity_metrics.json` có SHA-256 `0ef8e32dc98e704d9cb19cb27098a1f0d14fab439820bc477d6d13e5af504f86`. Phần `results` của S3/gộp loại ba dòng, còn `scenarios` là hai biên giả định đủ 468/2.944 dòng. Phân tích này không thay thế kết quả chính xác trên gold đã rà soát; log cổng dừng nằm ở `data/interim/sprint05/b1/score.log`.
