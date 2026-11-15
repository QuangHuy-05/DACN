# 60. T2 mới → cũ: tổng hợp các gói, chẩn đoán điểm yếu, research hướng mới và kế hoạch thử nghiệm

**Ngày:** 09/11/2026.

**Phạm vi:**
- Tổng hợp các gói từ WP1 đến A20.
- Chạy chẩn đoán mới theo từng dòng trên A19 (`scripts/106_diagnose_t2_new_to_old.py`; đầu ra `data/interim/evaluation/t2_diag_a19_20261109_v1/`, chỉ có mã và số).
- Research các hướng chưa thử.
- Lập kế hoạch thử nghiệm.

**Chưa hiện thực hướng nào trong báo cáo này.**

**Mức kiểm** (như báo cáo 43):
- ĐÃ KIỂM: đã mở nguồn.
- TÓM TẮT: chỉ đọc tóm tắt của công cụ tìm kiếm.
- SUY LUẬN: suy ra từ số liệu, chưa đo.

## 1. Các gói đã làm: kết quả, điểm yếu, nguyên nhân

| Gói (báo cáo) | Làm gì | Kết quả chính | Điểm yếu | Nguyên nhân gốc |
|---|---|---|---|---|
| WP1 (09) | Tra bảng mặc định | Data 07 đúng 0,077 | Mỗi phường mới có nhiều phường cũ; luật "phường cũ chính" gần như vô dụng trên Data 07 | Bản chất bài toán; Data 07 lệch (mục 3, W7) |
| A2 (33) | Chỉ mục địa chỉ OSM + từ chối | 260 đúng / 24 lỗi, độ phủ 0,433 | Chỉ mục quyết bằng rất ít điểm | OSM chỉ có 26.962 điểm địa chỉ trước 30/06/2025 trên cả nước |
| A7 (41) | Chọn ngưỡng ngoài fold | Kết quả âm | Ngưỡng không sửa được lỗi | Ở 24/24 lỗi, phường đúng không có điểm nào trên đường |
| A8 v3 (42) | Hình học đường ∩ đa giác cũ GADM | Độ phủ 0,433 → 0,630, cùng 24 lỗi | Phụ thuộc cụm `00004`; nhiều phường thiếu đa giác | GADM là bản 2022, thiếu các đơn vị sắp xếp 2023–2025; biên lệch > 20 m |
| A12 (44) | Kết hợp lớp INDEX, GEOM, POINT, HN | Kết quả âm; LEN-SHARE giảm lỗi 24 → 8 bằng cách từ chối | Mọi mức giảm lỗi đến từ từ chối | Thiếu điểm cấp nhà |
| A13 (45) | Trục đường cho lớp HN | Kết quả âm | HN chỉ chạy được 47 dòng | Nút thắt là điểm số nhà, không phải hình học |
| P1 (36) | Đa giác phường mới, ORACLE cũ → mới | Khớp 599/600 | Chỉ là độ khớp nội bộ | Nhãn và đa giác cùng nguồn OSM |
| A14/A14b (46) | Kiểm ngoài bằng TB729 | 41 câu trả lời, 6 sai | Thiếu mẫu; độ phủ 14–20% | 53% dòng là thôn/xóm không có đường; OSM thưa ở ngoại thành |
| A15 (49) | Kiểm ngoài bằng phụ lục ngân hàng (Techcombank, VIB) | Không phân biệt với Data 07, thiếu mẫu; GEOM 43/43 | Mọi lỗi đến từ chỉ mục; độ phủ 0,335 | 32% dòng thiếu đa giác cũ |
| A16 (52) | Lớp chẵn/lẻ → bên đường; B1 | P2 âm; B1 đúng 14/14 trên TB729 | P2 không đủ điểm; B1 chỉ đúng với tên thôn | Đường cắt ngang; tên dự án |
| A17 (54) | Sửa pipeline: GADM bỏ loại đơn vị, chuẩn hoá tên đường, ngõ | Data 07 +14 đúng; dữ liệu ngoài chỉ +1–3 | Lợi ích nhỏ trên dữ liệu thật | Phần sửa được bằng pipeline chỉ khoảng 5–10% số dòng |
| A18 (56) | Ưu tiên độ phủ: H3, H4 (trả lời dạng tập), H2 | Tập chứa đáp án gần 100% | H3 tăng chủ yếu ở cụm `00004`; chọn tham số trên Data 07 | Tập chọn tham số lệch phân bố |
| A19 (58) | Kiểm ngoài lần ba (VietinBank, Sacombank) | Đơn 0,920; tập 77/77; độ phủ thông tin 0,401 < 0,45; thiếu mẫu | Không đạt độ phủ; B1 sai 5/12 | Mục 2 |
| A20 (59) | Luật loại tên dự án cho B1 | Không đạt: 30/6 → 16/0 | Mất 14 câu đúng để bỏ 6 lỗi | Tên dự án nằm đúng phường cùng tên 70% số lần; B1 chỉ dựa vào tên, không dựa vào vị trí |

**Điểm yếu chung của cả chuỗi:**
1. **Chọn tham số trên một tập lệch.**
   - Data 07: một cụm chiếm 58%; nhãn và chỉ mục cùng từ OSM.
   - DEFAULT-MAIN: 0,077 trên Data 07, so với 0,351–0,485 trên ba bộ ngoài.
2. **Mỗi bộ ngoài chỉ chấm được một lần, và cả ba đều thiếu mẫu** (< 150 câu trả lời).
3. **Các lớp là luật cứng, không có xác suất hiệu chỉnh.** Không biết câu trả lời nào chắc hơn câu nào, nên chỉ có hai cách: trả lời hoặc từ chối.

## 2. Chẩn đoán mới trên A19

A19 nay là tập phát triển. Bộ chính 536 dòng, hệ chính VOTE-AXIS+B1, cấu hình `full`.

### 2.1 Mỗi dòng đi đâu

| Nhóm | Dòng | % | Ghi chú |
|---|---|---|---|
| Trả lời đúng | 127 | 23,7 | đường 120, B1 7 |
| Trả lời sai | 11 | 2,1 | B1 5, chỉ mục đường 6 |
| **Không có tên đường** | **134** | **25,0** | 63 thôn/ấp/khu phố, 40 khác, 14 toà nhà, 12 khu đô thị/KCN, 5 lô |
| **Thiếu đa giác phường cũ** | **107** | **20,0** | Đa giác của phường đáp án thiếu ở 88/107 dòng; mỗi dòng thiếu 2–4 đa giác |
| Đường qua ≥ 2 phường cũ (`MULTI`) | 91 | 17,0 | 77 dòng có tập 2–3 phường (77/77 chứa đáp án), 14 dòng chạm ≥ 4 phường |
| Không có hình học đường / đường không nằm trong phường mới | 37 | 6,9 | OSM thiếu tên đường hoặc lệch tên |
| Phường mới thiếu đa giác | 25 | 4,7 | P1 không phủ kín, không có đa giác |
| Khác | 4 | 0,7 | — |

### 2.2 Phát hiện

- **F1. Thiếu đa giác cũ là đòn bẩy độ phủ lớn nhất trên dữ liệu thật.**
  - Tỷ lệ dòng bị chặn: A19 20%, A15 32%, TB729 14%.
  - Trên dòng có đường và hình học dùng được (228 dòng A19), hệ trả lời đơn 42% (đúng 94/96) và trả lời tập 34%.
  - Nếu dựng được đa giác cho 107 dòng thiếu, ước tăng khoảng 45 câu đơn và 36 tập. Độ phủ thông tin A19 sẽ đi từ 0,40 lên khoảng 0,55 (SUY LUẬN, giả định tỷ lệ như trên).
  - Các tỉnh tập trung dòng thiếu: TP.HCM 33, Huế 10, Đồng Tháp 9, Ninh Bình 8, Hà Nội 6, Tây Ninh 6.
- **F2. Lỗi của chỉ mục dồn vào câu trả lời không có hình học xác nhận.**
  - VOTE_1 khi đường không chạm phường nào (không có hình học): 27 đúng / **4 sai** (0,87).
  - Khi có hình học: 93 đúng / 2 sai (0,98).
  - Một luật "chỉ mục không được quyết một mình khi thiếu hình học" sẽ bỏ 4/6 lỗi đường, đổi lấy 27 câu đúng (SUY LUẬN trên tập phát triển; phải kiểm ngoài fold trên Data 07).
- **F3. Dòng không có đường không giải được bằng tên trong chuỗi.**
  - 134 dòng (25%); B1 trả lời 12, sai 5.
  - Luật "phường cũ chính" đúng 39/63 ở dòng thôn/ấp: đây là tiên nghiệm khá mạnh, nhưng không đủ cho câu trả lời đơn.
  - Muốn giải nhóm này cần **vị trí** của thôn hoặc dự án, không phải tên.
- **F4. Ở đường qua nhiều phường cũ, độ dài đường không đủ để chọn một phường.**
  - Phường có đoạn đường dài nhất là đáp án ở 48/91 dòng (0,53).
  - Có ≥ 1 điểm OSM nằm trên đường: 43/91 dòng; có ≥ 2 điểm cùng chẵn/lẻ: 15/91 dòng.
  - 90/91 dòng có số nhà, nên **thiếu điểm neo, không thiếu số nhà**.
- **F5. Tập trả lời luôn đúng (77/77, 119/119, 47/48), có thể quá rộng.** Kích thước trung bình 2,3–2,7. Chưa thử thu nhỏ tập.
- **F6. Lỗi theo địa phương:** Hải Phòng có độ phủ đơn thấp nhất (9/41); 5/11 lỗi ở TP.HCM.

## 3. Điểm yếu tổng hợp

| # | Điểm yếu | Tỷ lệ dòng (A19 / A15 / TB729) | Loại | Đã thử |
|---|---|---|---|---|
| W1 | Thiếu đa giác phường cũ mốc 2025 | 20% / 32% / 14% | Dữ liệu | A17 khôi phục GADM bỏ loại đơn vị (+280 khoá); phần còn lại là sắp xếp 2023–2025 |
| W2 | Địa chỉ không có tên đường | 25% / 15% / 53% | Kiểu địa chỉ | B1 (A16), luật loại tên dự án (A20) |
| W3 | Đường qua ≥ 2 phường cũ, thiếu điểm cấp nhà | 17% / 19% / 11% | Dữ liệu + bản chất bài toán | HN, P2, POINT đều âm; tập trả lời (A18) |
| W4 | Chỉ mục quyết một mình khi thiếu hình học | 4/6 lỗi đường A19 | Pipeline | A7 (ngưỡng thuần, âm) |
| W5 | Thiếu tên hoặc hình học đường trong OSM | 7% / 11% / 7% | Dữ liệu | A17 chuẩn hoá tên |
| W6 | Phường mới thiếu đa giác | 5% / 11% / 6% | Dữ liệu | A18 H2 (hợp đa giác) |
| W7 | Chọn tham số trên Data 07 lệch phân bố; bộ ngoài nhỏ và dùng một lần | — | Đánh giá | — |

## 4. Research hướng mới

### R1. Đa giác phường cũ mốc 2025 (cho W1)

- **Không có bộ đa giác cấp xã mở nào ở mốc 2024–2025:**
  - HDX COD-AB Việt Nam chỉ có ADM0–ADM2 ([HDX](https://data.humdata.org/m/dataset/cod-ab-vnm), TÓM TẮT).
  - Các bộ ADM3 khác đều là GADM 2015/2022.
- **Cách khả thi nhất:** đơn vị cũ mốc 2025 là hợp của 2–3 xã/phường năm 2022, theo các **nghị quyết UBTVQH về sắp xếp cấp xã giai đoạn 2023–2025**. Các nghị quyết ban hành theo từng tỉnh: số 1237–1257, 1286 (Hà Nội), …; ví dụ 1247/NQ-UBTVQH15 cho Kiên Giang. Có báo cáo tổng hợp của Bộ Nội vụ tính đến 31/12/2024 ([LuatVietnam](https://luatvietnam.vn/co-cau-to-chuc/bao-cao-8677-bc-bnv-cua-bo-noi-vu-ve-tinh-hinh-va-ket-qua-thuc-hien-sap-xep-don-vi-hanh-chinh-cap-huyen-cap-xa-giai-doan-2023-2025-tinh-den-ngay-31-12-2024-384556-d6.html), TÓM TẮT).
- **Ưu tiên lập bảng** theo số dòng bị chặn: TP.HCM, Huế, Đồng Tháp, Ninh Bình, Hà Nội, Tây Ninh. Không cần cả nước.
- **Cần phép:** mở và chép văn bản pháp luật công khai, có người kiểm bảng.

### R2. Vị trí của thôn, khu đô thị, khu công nghiệp trong OSM sẵn có (cho W2 và lỗi B1)

- **Ý tưởng:** thay B1 "tên có trong chuỗi" bằng **vị trí của đối tượng có tên đó**, lấy từ file OSM đã có (`data/raw/osm/vietnam-internal.osh.pbf`, ở mốc ≤ 30/06/2025). Đối tượng gồm:
  - điểm `place=hamlet|village|neighbourhood|quarter`;
  - vùng `landuse=residential|industrial|commercial` có tên.
- **Cách trả lời:**
  - Đối tượng nằm trọn trong một phường cũ (GADM) → trả lời đơn.
  - Đối tượng vắt qua nhiều phường cũ → trả lời tập.
- **Ăn khớp với lỗi đã thấy:** đúng loại lỗi của B1 trên A19 (khu đô thị lớn tràn sang phường bên). Ví dụ "KCN Tân Tạo" vắt qua Tân Tạo và Tân Tạo A thì phải trả tập, không trả một phường.
- **Không cần tải.** Hướng dẫn gắn thẻ của OSM cho `landuse=industrial` và hướng dẫn Việt Nam có tồn tại ([OSM wiki](https://wiki.openstreetmap.org/wiki/Tag:landuse%3Dindustrial), [Vietnam Mapping Guide](https://wiki.openstreetmap.org/wiki/Vietnam_Mapping_Guide), TÓM TẮT).
- **Chưa có số liệu độ phủ** của thôn hay KCN trong OSM Việt Nam. Phải đo bằng cổng không nhãn trước.

### R3. Điểm địa chỉ độc lập với OSM (cho W3)

- **Overture `places`:**
  - có trường `addresses[].freeform`, `locality` ([Overture docs](https://docs.overturemaps.org/guides/places/), ĐÃ KIỂM ở báo cáo 55);
  - không có số liệu độ phủ địa chỉ cho Việt Nam; phải tự đếm sau khi tải ([Addresses guide](https://docs.overturemaps.org/guides/addresses/), TÓM TẮT);
  - theme `addresses` không có Việt Nam.
- **Lý thuyết nội suy số nhà:**
  - sai số tăng theo độ dài đoạn đường;
  - giả định nhà cách đều thường sai;
  - điểm nhà thật tốt hơn nội suy

  ([IJHG 2010](https://ij-healthgeographics.biomedcentral.com/track/pdf/10.1186/1476-072X-9-10), TÓM TẮT). Vì vậy nội suy chỉ nên dùng khi có ≥ 2 điểm neo cùng chẵn/lẻ ở hai phía biên. A19 hiện chỉ có 15/91 dòng như vậy (F4).
- **Cần phép tải;** cắt theo hộp bao các tỉnh.

### R4. Đa giác phường mới chính thức (cho W6)

- Repo `vietnamese-provinces-database` (ThangLeQuoc) có `wards-gis` cho 3.321 xã mới (từ v4.0.0, 06/2026), dựng từ bản đồ tham chiếu sapnhap.bando.com.vn ([releases](https://github.com/ThangLeQuoc/vietnamese-provinces-database/releases), ĐÃ KIỂM).
- **Không ghi giấy phép.** Cần chủ dự án quyết định trước khi dùng, kể cả khi chỉ dùng nội bộ.
- **Không có bản đa giác trước sáp nhập**, nên không giải được W1.

### R5. Tập trả lời có hiệu chỉnh theo cụm (cho F5 và W7)

- Conformal theo nhóm cho tập hẹp hơn khi gom các nhóm có phân bố điểm giống nhau. Ví dụ SAGCCI, ICML 2025 ([ICML](https://icml.cc/virtual/2025/poster/45471)) và phân nhóm thích nghi ([arXiv 2408.08990](https://arxiv.org/pdf/2408.08990)), TÓM TẮT.
- Với dữ liệu cụm và ít dữ liệu hiệu chỉnh, bảo đảm chỉ xấp xỉ.
- **Dùng được:** điểm không phù hợp = 1 − tỷ lệ độ dài đường trong phường cũ. Ngưỡng hiệu chỉnh trên tập phát triển gộp, theo cụm.
- **Mục tiêu:** tỷ lệ tập chứa đáp án ≥ 0,95 với kích thước trung bình nhỏ hơn 2,3.

### R6. Đánh giá: tập kiểm tra dự trữ có sẵn (cho W7)

- Phụ lục VietinBank và Sacombank còn **74 trang chưa chép** (46 + 28): ước khoảng 960 dòng thô, khoảng 840 dòng bộ chính và khoảng 216 câu đơn của hệ chính (SUY LUẬN theo tỷ lệ A19).
- Như vậy **vượt ngưỡng 150 mà không phải tải gì thêm**, vì quyết định 19 đã cho tải hai file này.
- Chưa hệ nào chạy trên các trang đó. Có 4 trang đã xem trước để kiểm định dạng (V2, S3, S4, S56) nhưng chưa chép.
- **Hạn chế:** cùng nguồn với A19, nên đây là kiểm tra giữ lại, không phải nguồn độc lập.
- **Đổi tập chọn tham số:** gộp TB729 + A15 + A19 (1.055 dòng; tối đa khoảng 680 cụm, ít hơn nếu các bộ trùng phường mới) làm tập phát triển, chọn tham số bằng kiểm định chéo theo cụm, **thay cho Data 07**. Data 07 giữ làm số đối chiếu.

## 5. Kế hoạch thử nghiệm

**Nguyên tắc chung:**
- Mọi lựa chọn làm trên **tập phát triển gộp** (TB729 + A15 + A19), kiểm định chéo theo cụm. Data 07 chỉ để đối chiếu.
- Hệ cuối cùng chấm **một lần** trên tập dự trữ (giai đoạn 3), khai báo trước.

### Giai đoạn 0: sửa giao thức đánh giá (không cần phép, khoảng 0,5 ngày)

- **X0. Dựng tập phát triển gộp và khung chọn tham số theo cụm.**
  - Kiểm tái lập: chấm lại hệ A18 `full` cho đúng số của báo cáo 54, 56, 58.
  - Báo đường risk–coverage trên tập gộp.

### Giai đoạn 1: không cần tải (khoảng 3–4 ngày)

| Mã | Thử nghiệm | Nhắm vào | Cổng trước khi chấm | Tiêu chí (khai báo trước) |
|---|---|---|---|---|
| X1 | Lớp vị trí đối tượng có tên (R2): thôn, khu dân cư, KĐT, KCN từ OSM có sẵn | W2, lỗi B1 | Đếm không nhãn: số dòng không có đường trên tập gộp có tên khớp đúng một đối tượng trong phường mới. Dừng nếu < 40 | Trên tập gộp: ≥ +15 câu đúng (đơn hoặc tập) với độ chính xác đơn ≥ 0,90 và không tăng lỗi so với B1-BLOCK |
| X2 | Chặn chỉ mục quyết một mình khi thiếu hình học, hoặc chỉ dựa trên 1 điểm (F2, P-6 của báo cáo 53) | W4 | — | Ngoài fold trên tập gộp: lỗi đơn giảm ≥ 30% với độ phủ thông tin giảm ≤ 0,02 (vì câu bị chặn chuyển thành tập khi có thể) |
| X3 | Thu nhỏ tập trả lời bằng ngưỡng tỷ lệ độ dài, hiệu chỉnh theo cụm (R5) | F5 | — | Tỷ lệ tập chứa đáp án ≥ 0,95 ngoài fold; kích thước trung bình giảm ≥ 0,3 |
| X4 | Xếp hạng trong tập (phường có xác suất cao nhất trước) theo độ dài và tiên nghiệm "phường cũ chính" | F4 | — | Chỉ báo cáo top-1 trong tập; không đổi câu trả lời đơn |
| X5 | Đa giác phần bù cho dòng thiếu đúng một đa giác cũ (14 dòng A19); kiểm vì sao A8 v2 chưa nhận | W1 (phần nhỏ) | Đếm không nhãn | Không tăng lỗi |

### Giai đoạn 2: cần phép (khoảng 3–6 ngày tuỳ phạm vi)

| Mã | Thử nghiệm | Cần phép | Dư địa ước tính (SUY LUẬN) |
|---|---|---|---|
| X6 | Đa giác phường cũ mốc 2025 = hợp đa giác GADM 2022 theo nghị quyết UBTVQH 2023–2025 (R1), ưu tiên các tỉnh của F1 | Mở và chép nghị quyết; người kiểm bảng ghép | A19 độ phủ thông tin 0,40 → khoảng 0,55; A15 dư địa còn lớn hơn (32% dòng) |
| X7 | Đa giác phường mới chính thức (R4) | Quyết định về giấy phép | 5–11% dòng |
| X8 | Điểm địa chỉ từ Overture `places` (R3), cổng đếm điểm trên các đường `MULTI` | Tải Overture cắt theo tỉnh | Chưa biết; cổng đếm quyết định |

### Giai đoạn 3: kiểm tra cuối (tập dự trữ, R6)

- **Khai báo trước** (tài liệu mới): hệ đã chọn, thước đo, tiêu chí, gồm cả ngưỡng 0,45 độ phủ thông tin của A19.
- Chép 74 trang còn lại, chạy hệ chỉ trên địa chỉ mới, chủ dự án kiểm mù (ước 300–400 dòng), rồi chấm một lần.
- **Công của chủ dự án:** kiểm khoảng 300–400 dòng, tương đương lần A19 (266 dòng).

### Thứ tự đề xuất

X0 → X2 → X1 → X3 → X4 → X5 → (X6 nếu được phép) → giai đoạn 3.

Lý do: X2 và X3 rẻ và dùng dữ liệu sẵn có. X1 nhắm thẳng vào nhóm lớn nhất (25%) và vào lỗi B1. X6 có dư địa lớn nhất nhưng cần phép.

## 6. Quyết định cần chủ dự án

1. Có đồng ý **đổi tập chọn tham số** sang tập phát triển gộp (TB729 + A15 + A19), giữ Data 07 làm đối chiếu không?
2. Có cho chạy **giai đoạn 1** (X0–X5, không tải) không?
3. Có cho **mở và chép các nghị quyết UBTVQH 2023–2025** của các tỉnh ưu tiên (X6) không?
4. Về **`wards-gis`** (không ghi giấy phép) và **Overture `places`**: dùng hay không?
5. Có dành **74 trang còn lại** của hai phụ lục làm tập kiểm tra cuối, và chấp nhận kiểm mù khoảng 300–400 dòng không?

## 7. Tái lập chẩn đoán

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.106_diagnose_t2_new_to_old --out-dir data/interim/evaluation/t2_diag_a19_20261109_v1
```

Chạy khoảng 13 phút. Cần các thư mục của A17, A18, A19 trong `data/interim`.
