# 48. S4-BIDV: phân tích lỗi của M2 (gói E1)

**Ngày:** 03/12/2026. **Theo:** [45](45_s4_bidv_declaration.md), [46](46_s4_bidv_results.md). **Mã:** `scripts/143_bidv_error_analysis.py`. **Số đếm:** `data/processed/evaluation/sprint05/bidv_error_analysis_20261203_v1/bidv_error_analysis_counts.json` (kèm `manifest.json` có SHA-256 đầu vào và đầu ra). Không có địa chỉ, tên đường hay tên đơn vị.

BIDV đã chấm một lần và nay là tập phát triển, nên được xem đáp án. Gói này chỉ chẩn đoán. Không chỉnh hệ, không chấm lại, không đề xuất tham số tune trên BIDV. Dòng dữ liệu có địa chỉ chỉ nằm ở `data/interim/sprint05/s4_bidv/` (gitignored).

## 1. Kết luận ngắn

- 3 lỗi im lặng đều ở lớp STREET, đều là cạnh N-1 "hợp nhất toàn bộ", đáp án luôn nằm trong tập ứng viên. Nguyên nhân khả dĩ có bằng chứng: lệch ranh giới đa giác (2 dòng) và đường cùng tên nằm ở phường khác (1 dòng).
- 6 tập sai (40/46): 3 dòng đáp án ở xa đường trong đa giác, 3 dòng đáp án có chạm đường nhưng bị luật thu hẹp bỏ. Cả 6 thuộc tỉnh mới gộp nhiều tỉnh cũ, nhưng yếu tố này không giải thích được khoảng cách với 0,962.
- Từ chối 76/181: 27 dòng thiếu đường trong OSM, 15 dòng không có tên đường, 18 dòng tên đường chỉ có ở nơi khác, 10 dòng thiếu đa giác ứng viên, 6 dòng có đường gần nhưng bằng chứng không thu hẹp.
- Nông thôn (xã cũ): 14/16 bị từ chối. Không dòng nào có tên đường tìm thấy trong OSM.

## 2. Lỗi im lặng (3 câu đơn sai trên 59)

Số câu đơn là 59: 56 đúng, 3 sai (khớp [46](46_s4_bidv_results.md)). Gồm 52 câu lớp STREET, 4 lớp PLACE, 3 tập một phường.

| Mục | E1 | E2 | E3 |
|---|---|---|---|
| Lớp bằng chứng quyết định | STREET | STREET | STREET |
| H1/H2 tham gia | không | không | không |
| Quan hệ cạnh đáp án | B (N-1), hợp nhất toàn bộ | B, hợp nhất toàn bộ | B, hợp nhất toàn bộ |
| Phường mới gộp bao nhiêu phường cũ (K) | 8 | 3 | 3 |
| Số quận/huyện cũ trong phường mới | 1 | 1 | 1 |
| Đáp án nằm trong tập ứng viên | có | có | có |
| Số đoạn đường cùng tên trong OSM | trên 100 | 1 đến 20 | 21 đến 100 |
| Tên đường có ở cả địa chỉ cũ | có | có | có |
| Chẩn đoán hình học | đáp án chỉ chạm đường trong vùng đệm 50 m | đáp án chỉ chạm đường trong vùng đệm 50 m | đáp án cách đường xa hơn 50 m |
| Đáp án mặc định (DEFAULT-MAIN) | sai | sai | sai |

Nguồn: `silent_errors`, `single_answers`. Cả ba là phường mới (phường cũ). Quan hệ cạnh 1-1, 1-N và M-N không xuất hiện ở lỗi im lặng.

**Đọc kết quả.**

- E1, E2: đường chạy sát ranh giới phường đáp án. Ở vùng đệm 0 m chỉ phường khác chạm đường; ở 50 m phường đáp án chạm đủ 30 m. Nguyên nhân khả dĩ: ranh giới đa giác (GADM) lệch so với thực địa, hoặc đường nằm trên ranh giới thật. Hệ chọn phường chạm đường ở vùng đệm 0.
- E3: đường trong OSM nằm hoàn toàn trong một phường khác, cách đa giác đáp án hơn 50 m. Địa chỉ cũ nói đường có ở phường đáp án. Khả năng: tên đường trùng ở nhiều chỗ, hoặc OSM chỉ có một đoạn của đường dài chạy qua nhiều phường cũ.
- Tỷ lệ sai lớp STREET theo K: K = 2: 0/4; K = 3: 2/21; K từ 4 đến 5: 0/13; K từ 6 đến 8: 1/12; K từ 9: 0/2. Mẫu quá nhỏ, không thấy xu hướng theo K.

Kiểm bằng dữ liệu: chẩn đoán hình học là **xấp xỉ**. Đa giác phường mới được thay bằng hợp các đa giác phường cũ (đa giác v6). Không dựng lại đúng lớp STREET đóng băng. Chẩn đoán chỉ xác nhận hướng giải thích, không phải bằng chứng nhân quả.

## 3. Sáu tập ≥ 2 không chứa đáp án (40/46 = 0,8696)

| Lớp tạo tập | Tập | Sai |
|---|---:|---:|
| X3B_SET (thu hẹp theo độ dài đường, τ = 0,15) | 38 | 5 |
| H2_SET45 (tập 4 đến 5 phường) | 7 | 1 |
| PLACE_SET | 1 | 0 |

| Ca | Lớp | Cỡ tập | K | Quan hệ cạnh đáp án | Chẩn đoán hình học | Phần của đáp án so với phường chạm nhiều nhất (50 m) |
|---|---|---:|---:|---|---|---|
| S1 | X3B | 3 | 9 | B | đáp án xa đường | dưới 0,15 |
| S2 | X3B | 2 | 3 | B | đáp án chạm đường | dưới 0,15 |
| S3 | X3B | 2 | 5 | B | đáp án chạm đường | dưới 0,15 |
| S4 | H2 | 4 | 7 | M (M-N, tách một phần) | đáp án xa đường | dưới 0,15 |
| S5 | X3B | 2 | 8 | B | đáp án xa đường | dưới 0,15 |
| S6 | X3B | 2 | 3 | B | đáp án chạm đường | từ 0,15 trở lên (xem giới hạn) |

Nguồn: `set_misses`. Cả 6 đều có tên đường trong văn bản mới, trừ S6 (đường do H1 tách từ văn bản).

**Vì sao bước thu hẹp mất đáp án.**

- S1, S4, S5: đáp án xa đường (như E3). Bước thu hẹp chỉ giữ phường chạm đường, nên loại phường đáp án.
- S2, S3: đáp án có chạm đường nhưng ngắn hơn 15% phường chạm nhiều nhất, nên luật τ = 0,15 loại nó. Đây là hệ quả của luật đã đóng băng, không phải lỗi dữ liệu.
- S6: xấp xỉ cho thấy đáp án trên ngưỡng, nhưng tập thật loại nó. Xấp xỉ dùng hợp đa giác cũ thay đa giác phường mới, nên kết quả khác. Không kết luận nguyên nhân.
- S4 (cạnh M-N): phường cũ chia cho nhiều phường mới, một phần đường có thể ở phần khác.

**So với 0,962 của năm nguồn phát triển** ([36](36_modes_results.md), 580/603):

| Nhóm tập | BIDV chứa / tổng | Phát triển chứa / tổng |
|---|---:|---:|
| Tỉnh mới gộp nhiều tỉnh cũ | 25/31 = 0,806 | 427/446 = 0,957 |
| Tỉnh mới không gộp | 15/15 = 1,000 | 153/157 = 0,975 |
| K = 3 | 11/13 = 0,846 | 152/154 = 0,987 |
| K từ 4 đến 8 | 20/23 = 0,870 | 343/361 = 0,950 |
| Một quận/huyện cũ trong phường mới | 37/43 = 0,860 | 469/491 = 0,955 |

Nguồn: `set_factor_bidv`, `set_factor_dev_five_sources`. "Tỉnh gộp" tính từ bảng nguồn: tỉnh mới có từ 2 tỉnh cũ.

- Cả 6 lỗi thuộc tỉnh gộp, nhưng tập tỉnh gộp chiếm 31/46 = 0,67 ở BIDV và 446/603 = 0,74 ở phát triển. Phát triển cũng chủ yếu là tỉnh gộp mà vẫn đạt 0,957. Vậy loại tỉnh không phải nguyên nhân chính của khoảng cách.
- Mất đáp án rải ở K từ 3 đến 9, không tập trung ở K lớn. Về loại đơn vị: 4/6 ở phường mới, 2/6 ở xã mới. Cả 6 có đáp án không chạm đủ đường.
- CI của BIDV là [0,7674; 0,9583] ([46](46_s4_bidv_results.md)); cận trên chỉ thấp hơn 0,962 một chút. Có 6 lỗi nên không tách được nguyên nhân theo tỉnh hay theo phường/xã. Kết luận: khoảng cách chỉ mô tả, chưa giải thích được.

## 4. Từ chối (76/181 = 0,420)

Phân loại theo thứ tự ưu tiên, mỗi dòng một lý do (`rejections`). R2 và R3 gộp trong cột "thiếu đường OSM".

| Lý do | Số dòng | Ghi chú |
|---|---:|---|
| R1. Không có tên đường trong văn bản mới và PhoBERT-CRF không tách được tên đường | 15 | thiếu đầu vào |
| R2. Có tên đường trong văn bản, tên không có trong OSM | 8 | thiếu OSM |
| R3. Tên đường do PhoBERT-CRF tách, không có trong OSM | 19 | thiếu OSM |
| R4. Thiếu đa giác của ít nhất một phường cũ ứng viên | 10 | thiếu đa giác nguồn |
| R5. Tên đường có trong OSM nhưng không gần phường mới | 18 | tên đường chỉ có ở nơi khác |
| R6. Đường gần phường mới nhưng bằng chứng không thu hẹp được | 6 | giới hạn của luật |

Theo loại đơn vị cũ (từ chối / dòng): phường 35/112 = 0,31; thị trấn 27/53 = 0,51; xã 14/16 = 0,875. Có tên đường trong văn bản: 36 dòng từ chối, không có: 40. H1 đã thử rồi vẫn từ chối: 6 dòng. Theo K: K = 2: 7; K = 3: 25; K từ 4 đến 5: 28; K từ 6 đến 8: 8; K từ 9: 8.

R3 (19) và R1 (15) cho thấy 34 dòng không có đường dùng được ngay từ văn bản. Tổng thiếu đường trong OSM là 27 (R2 + R3).

## 5. Nông thôn: 16 dòng xã cũ, độ phủ 0,125 (2/16)

Nguồn: `rural_vs_urban`.

| Chỉ số | Phường cũ | Thị trấn cũ | Xã cũ |
|---|---:|---:|---:|
| Số dòng | 112 | 53 | 16 |
| Có thông tin (câu đơn + tập) | 77 | 26 | 2 |
| Có tên đường trong văn bản mới | 91 | 32 | 2 |
| Tên đường (kể cả do PhoBERT tách) tìm thấy trong OSM | 96 | 39 | 0 |
| K trung bình | 5,66 | 3,76 | 3,50 |
| Phường mới gộp ít nhất 2 quận/huyện cũ | 10 | 3 | 1 |
| Thiếu đa giác của ít nhất một ứng viên | 17 | 6 | 2 |

Xã cũ bị từ chối vì (14 dòng): R1 không có tên đường 7; R2 đường không có trong OSM 2; R3 đường PhoBERT tách không có trong OSM 5. Không có dòng nào ở R4, R5, R6.

- **Thiếu đường:** 14/16 địa chỉ xã không có tên đường trong văn bản (chỉ 2 có). Địa chỉ nông thôn thường gọi tên thôn, xóm, không có đường đặt tên.
- **Thiếu OSM:** 0/16 tên đường (văn bản hoặc PhoBERT) tìm thấy trong OSM. Với xã, bước thu hẹp theo đường vô dụng.
- **Xã gộp nhiều xã cũ:** K trung bình 3,50, có 5 dòng K từ 4. Không phải nguyên nhân chính. Đa giác thiếu ở 2/16 dòng.
- Hai dòng có thông tin: 1 câu đơn, 1 tập (đều không dùng đường trong OSM tìm thấy).

Kết luận: khả năng nông thôn của M2 chưa được chứng minh; 16 dòng chỉ đủ để mô tả. Giới hạn nằm ở dữ liệu đầu vào và OSM, không phải ở K.

## 6. Nhóm lỗi: giới hạn dữ liệu mở hay hướng cho ĐATN

| Nhóm | Số đếm | Loại | Ghi chú |
|---|---:|---|---|
| Tên đường không có trong OSM (R2, R3) | 27 | Giới hạn dữ liệu mở, không sửa được trong ĐACN | OSM chưa phủ hết đường |
| Không có tên đường (R1), xã nông thôn | 15 (xã: 7) | Giới hạn dữ liệu đầu vào | Địa chỉ không nêu đường |
| Thiếu đa giác phường cũ (R4) | 10 | Giới hạn nguồn đa giác (GADM 4.1 cấm phát hành lại) | Cần nguồn đa giác khác, phải xin phép |
| Lệch ranh giới đa giác (E1, E2) | 2 lỗi im lặng | Giới hạn nguồn đa giác | Đường sát ranh giới |
| Tên đường trùng ở nơi khác (R5, E3, S1, S4, S5) | 18 từ chối + 1 lỗi + 3 tập sai | **Gợi ý hướng ĐATN** | Khử trùng tên bằng ngữ cảnh quận/huyện hoặc cụm đường |
| Luật thu hẹp bỏ đáp án chạm ngắn (S2, S3) | 2 tập sai | **Gợi ý hướng ĐATN** | Ngưỡng tương đối của τ |
| Đường gần nhưng bằng chứng không thu hẹp (R6) | 6 | **Gợi ý hướng ĐATN** | Cần thêm bằng chứng không chỉ độ dài đường |

Quy tắc: hai nhóm "gợi ý hướng ĐATN" là giả thuyết sinh từ BIDV. Không chỉnh hệ hay tham số trên BIDV. Muốn kiểm phải dùng tập ngoài khác chưa từng dùng để phát triển; BIDV nay là tập phát triển. Không có tập ngoài sạch lúc này (xem AGENTS.md mục 9), nên bước tiếp cần nguồn mới.

## 7. Giới hạn

- Đáp án BIDV chưa được chủ dự án kiểm mù ([46](46_s4_bidv_results.md)). Một vài "lỗi" có thể do đáp án trích sai; chưa phát hiện.
- Mẫu nhỏ: 3 lỗi im lặng, 6 tập sai. Mọi so sánh nhóm chỉ để mô tả, không có kiểm định.
- Chẩn đoán hình học xấp xỉ (mục 2); đa giác phường mới được thay bằng hợp đa giác cũ.
- Lý do từ chối (mục 4) được dựng lại từ dữ liệu (đường có trong OSM không, gần phường không, đa giác có không), không phải nhật ký của hệ. Là phân loại có thứ tự, nhiều dòng thuộc nhiều lý do, ghi theo lý do đầu tiên.
- Mã đọc dữ liệu dòng có địa chỉ trong `data/interim/`; chạy lại cần các file này. Chưa chạy toàn bộ bộ test repo (gói chỉ thêm một script đọc, không đổi `src/`).
