# 55. Research: hướng mở rộng T2 mới → cũ theo ưu tiên độ phủ

**Ngày:** 08/11/2026. **Phạm vi:** research và đo không nhãn trên các run đã có; không hiện thực, không tải dữ liệu.
**Mức kiểm** như báo cáo 43: ĐÃ KIỂM (đã mở nguồn) / TÓM TẮT (chỉ đọc tóm tắt của công cụ tìm kiếm) / SUY LUẬN.
**Điểm xuất phát:** hệ ưu tiên độ phủ hiện tại là VOTE-AXIS+B1 (A17). Độ phủ: Data 07 0,67; TB729 0,29; A15 0,335 với độ chính xác khi trả lời 0,91 (báo cáo [49](49_a15_bank_external_results.md)).

## 1. Độ phủ đang mất ở đâu (đo trên A15, bộ chính 331 dòng, hệ INDEX+GEOM bản A17)

| Lý do từ chối | Dòng | Tỷ lệ | Nguyên nhân | Hướng mở |
|---|---|---|---|---|
| Phường thiếu đa giác cũ (`WARD_INCOMPLETE_OLD_POLYGONS`) | **105** | **32%** | Khoá cũ năm 2025 không có trong GADM 2022, chủ yếu do đợt sắp xếp cấp xã **2023–2025**, nhất là các phường đánh số ở nội thành TP.HCM | **H1** |
| Đường đi qua ≥ 2 phường cũ (`GEOM_MULTI_CANDIDATE`) | 62 | 19% | Thiếu vị trí cấp nhà | **H3, H4, H5** |
| Phường mới không phủ kín hoặc không có đa giác (P1) | 37 | 11% | OSM thiếu quan hệ cấp tỉnh/xã ở vài tỉnh (Bắc Ninh, Quảng Ninh, Đồng Nai; báo cáo 36) | **H2** |
| Không tìm thấy hình học đường | 35 | 11% | OSM thiếu tên đường; địa chỉ không có đường | H6, H5 |
| Không có tên đường (khu phố, ấp, KDC) | 50 trong 331 | 15% | Kiểu địa chỉ | **H6** (B1 đã giải 10) |
| Chỉ mục địa chỉ OSM có bằng chứng | 74 / 331 | — | OSM thưa điểm có số nhà | **H5** |

Trên TB729 (tập phát triển), 53% dòng không có tên đường. Vì vậy H6 quan trọng nhất ở đó; trên A15 thì H1 quan trọng nhất.

## 2. Các hướng mở rộng

### H1. Dựng đa giác phường cũ năm 2025 cho các đơn vị sau đợt sắp xếp 2023–2025 — **lợi ích lớn nhất trên A15**

- **Cách làm:** mỗi đơn vị cũ năm 2025 không có trong GADM 2022 thường là **hợp của 2–3 phường/xã năm 2022** (sắp xếp nguyên khối). Dựng đa giác của nó bằng `unary_union` các đa giác GADM tương ứng. Kiểm bằng cổng diện tích và cổng phủ kín phường mới, như A8 v3. Danh sách "đơn vị 2025 = hợp các đơn vị 2022" lấy từ các **nghị quyết UBTVQH về sắp xếp cấp xã giai đoạn 2023–2025**, theo từng tỉnh.
- **Nguồn:**
  - Nghị quyết UBTVQH 2023–2025: văn bản công khai; phải lập bảng từ văn bản, nên cần **phép mở/tải** và có người kiểm.
  - Không tìm thấy bộ đa giác cấp xã mở nào ở mốc 2024–2025:
    - HDX COD-AB Việt Nam: khoảng thời gian ghi tới 04/2024, nhưng chưa xác minh có ADM3 hay mốc nào (trang trả 403; TÓM TẮT).
    - Các bộ ADM3 khác đều là GADM 2015/2022.
    - Free-GIS-Data chỉ có đa giác cấp tỉnh và 3.321 điểm trụ sở xã mới (ĐÃ KIỂM).
  - **sapnhap.bando.com.vn** (Cục Đo đạc, Bản đồ và Thông tin địa lý) hiển thị đơn vị cũ trước sáp nhập trên bản đồ (TÓM TẮT). Đây là nguồn ranh giới chính thức nhưng **chưa rõ điều khoản dùng dữ liệu**; không được crawl khi chưa có phép và chưa kiểm điều khoản.
- **Kỳ vọng (SUY LUẬN):**
  - Mở 105 dòng A15. Với tỷ lệ trả lời trên dòng có hình học của A15 hiện nay (INDEX+GEOM trả lời khoảng 85 trên 153 dòng có hình học), có thể thêm khoảng 30–55 câu trả lời. Độ phủ A15 tăng khoảng 9–17 điểm phần trăm.
  - Lớp hình học trên A15 chưa sai dòng nào (GEOM 43/43).
- **Rủi ro:** sắp xếp có tách một phần thì không dựng bằng phép hợp được. Phải loại các đơn vị đó, không đoán.

### H2. Đa giác phường mới đầy đủ (bù chỗ thiếu của P1)

- **Cách làm:** lấy đa giác 34 tỉnh / 3.321 xã mới từ nguồn chính thức. Hoặc bù bằng phép hợp các đa giác cũ đã có, theo bảng sáp nhập 2025: phường mới = hợp các phường cũ khi tất cả đều nhập toàn bộ.
- **Nguồn:**
  - Cách hợp đa giác cũ **không cần tải**: dùng bảng sáp nhập 2025 + GADM + H1.
  - Bản đồ chính thức sapnhap.bando.com.vn **cần phép và kiểm điều khoản**.
- **Kỳ vọng:** mở tối đa 37 dòng A15 (11%), một phần do bù được bằng phép hợp.
- **Rủi ro:** phép hợp chỉ đúng cho đơn vị nhập toàn bộ; đơn vị "tách một phần" vẫn thiếu.

### H3. Đổi mục tiêu chọn tham số: "độ phủ tối đa với rủi ro ≤ r" thay cho "ít lỗi nhất với độ phủ ≥ 0,40" — **không cần dữ liệu**

- **Lý do:** mục tiêu hiện tại đẩy hệ về phía thận trọng. A17 cho thấy khi thêm hình học, việc chọn ngoài fold chuyển VOTE-AXIS sang m = 2 và độ phủ tụt từ 0,67 xuống 0,46 (báo cáo 54).
- **Cách làm:** khai báo mức rủi ro mục tiêu (ví dụ r = 8% hoặc 10% lỗi trong số câu trả lời) rồi chọn ngoài fold tham số cho độ phủ lớn nhất. Báo cáo kèm đường risk–coverage.
  - Khung lý thuyết: selective classification (Geifman & El-Yaniv 2017) và conformal risk control (Angelopoulos et al. 2024; báo cáo 50 S1).
  - Với 23 cụm, bảo đảm thống kê rất lỏng (báo cáo 50 S2), nên chỉ dùng để **chọn**, không hứa bảo đảm.
- **Kỳ vọng (SUY LUẬN):** Data 07 lên khoảng 0,67–0,70 (mức của VOTE m = 1 và HN-OVERRIDE, rủi ro 6–9%); A15 thêm vài câu. Đây là cách rẻ nhất, nhưng nó **đổi an toàn lấy độ phủ**, không thêm bằng chứng.

### H4. Trả lời dạng tập: "một phường cũ" nếu chắc, "tập nhỏ 2–3 phường cũ" nếu không chắc — **không cần dữ liệu**

- **Lý do:** từ chối hoàn toàn bỏ phí thông tin. Đường đi qua 2 phường cũ vẫn loại được 4–12 ứng viên còn lại (A15: trung vị 4 ứng viên; Data 07: 10–14).
- **Cách làm:**
  - Tập trả lời = các phường cũ mà đường thật sự chạm, với dải ε. Nếu tập có 1 phần tử thì đó là câu trả lời đơn; nếu 2–3 thì trả **tập**; nếu lớn hơn thì từ chối.
  - Đây là quyết định hai ngưỡng: trả lời đơn / trả lời tập / từ chối, như trong "conformal abstention" của [arXiv 2502.06884](https://arxiv.org/pdf/2502.06884) (TÓM TẮT).
  - Hiệu chỉnh kích thước tập theo cụm: clustered conformal ([arXiv 2306.09335](https://ar5iv.labs.arxiv.org/html/2306.09335), TÓM TẮT). Bảo đảm mẫu hữu hạn yếu khi ít dữ liệu hiệu chỉnh ([arXiv 2505.21147](https://arxiv.org/pdf/2505.21147), TÓM TẮT).
  - Hợp với chính sách `AMBIGUOUS` kèm danh sách ứng viên của quyết định 13: chỉ thu hẹp danh sách đó.
- **Thước đo mới:**
  - độ phủ thông tin (tỷ lệ dòng có câu trả lời đơn hoặc tập ≤ 3);
  - tỷ lệ tập chứa đáp án đúng;
  - kích thước tập trung bình.
- **Kỳ vọng (SUY LUẬN):** phần lớn 62 dòng `GEOM_MULTI_CANDIDATE` của A15 (19%) và 161 dòng của Data 07 có tập 2–3 phường. Độ phủ thông tin có thể vượt 0,50 trên A15.
- **Rủi ro:** đổi định nghĩa bài toán. Phải báo tách bạch với độ chính xác của câu trả lời đơn.

### H5. Điểm địa chỉ độc lập với OSM: POI có địa chỉ dạng chữ (Overture `places`, Foursquare OS Places)

- **Nguồn:**
  - **Overture `places`** có trường `addresses[].freeform`, `locality`, `region`, `postcode`. Nguồn chính là Meta (khoảng 60/88 triệu điểm), **không chứa dữ liệu OSM**. Giấy phép CDLA-Permissive-2.0 hoặc Apache-2.0 tuỳ nguồn ([docs](https://docs.overturemaps.org/guides/places/), ĐÃ KIỂM).
  - Theme `addresses` của Overture **không có VN** (báo cáo 47, ĐÃ KIỂM).
  - **Foursquare OS Places:** có trường địa chỉ, nhưng nay phải đăng ký mới tải được ([Hugging Face](https://huggingface.co/datasets/foursquare/fsq-os-places), TÓM TẮT). Giấy phép Apache-2.0 mới thấy ở bản sao của bên thứ ba, chưa xác minh.
- **Ý tưởng mới (SUY LUẬN):** nhiều trang doanh nghiệp tạo trước 07/2025 ghi địa chỉ **theo hệ cũ** (có phường cũ và quận). Một POI có toạ độ, số nhà, tên đường và phường cũ trong chuỗi là **một điểm địa chỉ có nhãn phường cũ, độc lập với OSM**. Từ đó dựng "chỉ mục thứ hai" (đường, số nhà) → phường cũ, và có thêm điểm neo cho nội suy số nhà (P1) và cho lớp chẵn/lẻ (P2, báo cáo 52).
- **Kỳ vọng:** chưa đo được độ phủ ở VN (không có số công bố; TÓM TẮT). Cần **cổng không nhãn** trước khi chấm: đếm số POI có địa chỉ cũ trên các tuyến đường của Data 07, TB729 và A15.
- **Rủi ro:**
  - Địa chỉ POI do người dùng nhập, có thể sai phường.
  - Toạ độ POI có thể lệch.
  - Cần lọc theo độ tin của Overture.
  - Cần phép tải; chỉ cắt theo hộp bao các tỉnh trong benchmark.

### H6. Lớp cho địa chỉ không có tên đường (mở rộng B1)

- **Cách làm:**
  - B1 (tên xã cũ trong chuỗi): đã có; A15 9/10 đúng, TB729 14/14.
  - Thêm **danh mục thôn/ấp/khu phố → xã cũ**:
    - điểm `place=hamlet|village|neighbourhood` của OSM, đã có trong file OSM;
    - GeoNames `VN.zip` (CC-BY 4.0, cần phép);
    - phụ lục nghị quyết HĐND về thôn, tổ dân phố, ở mốc ≤ 30/06/2025 (cần phép).
- **Kỳ vọng:** trên TB729, 100 dòng không có tên đường (53%), B1 mới giải 14. Trên A15 còn 40 dòng.
- **Rủi ro:** thôn trùng tên giữa các xã cũ; thôn cũng đang bị sắp xếp năm 2025–2026.

### H7. Công cụ chính thức chỉ giúp cấp đơn vị, không giúp cấp nhà (để tham khảo)

- **diachi.vnpost.vn** (VNPost) chuyển đổi hai chiều theo **đơn vị hành chính**, có API cho đối tác, chưa có tài liệu công khai ([viettimes](https://viettimes.vn/cach-de-dang-de-tim-xac-dinh-don-vi-hanh-chinh-moi-tu-dia-chi-cu-post187150.html), TÓM TẮT).
- Không tìm thấy bằng chứng công cụ nào dùng số nhà hay tên đường để phân giải chiều mới → cũ. Điều này khớp với báo cáo 43. Hai công cụ này không thay được H1–H6, nhưng có thể dùng để **kiểm chéo** bảng sáp nhập.

## 3. Xếp hạng (ưu tiên độ phủ)

| Hạng | Hướng | Độ phủ kỳ vọng thêm (A15) | Rủi ro lỗi | Cần phép | Công sức |
|---|---|---|---|---|---|
| 1 | **H3** đổi mục tiêu chọn sang độ phủ tối đa với rủi ro ≤ r | nhỏ đến vừa (Data 07 rõ hơn) | tăng có kiểm soát | Không | 0,5 ngày |
| 2 | **H4** trả lời dạng tập 2–3 phường | +15–20 điểm "độ phủ thông tin" | không đổi với câu trả lời đơn | Không | 1–1,5 ngày |
| 3 | **H1** đa giác phường cũ sau sắp xếp 2023–2025 | +9–17 điểm | thấp (GEOM 43/43) | **Có**: nghị quyết UBTVQH, hoặc kiểm điều khoản bản đồ chính thức | 2–3 ngày, có người kiểm bảng |
| 4 | **H2** đa giác phường mới bù bằng phép hợp | tối đa +11 điểm | thấp | Không (phần hợp) | 1 ngày |
| 5 | **H6** danh mục thôn → xã cũ | +3–12 điểm (TB729 lớn hơn) | thấp–vừa | Một phần | 1–2 ngày |
| 6 | **H5** POI địa chỉ hệ cũ (Overture) | chưa biết; có thể lớn ở đô thị | vừa (nhiễu do người dùng nhập) | **Có** | 2–4 ngày |

**Lộ trình đề xuất:**
- **Gói A18, không cần tải:** H3 + H4 + H2 (phần hợp).
- **Gói A19, cần phép:** H1 (nghị quyết 2023–2025), rồi H5 nếu được tải Overture.

## 4. Đánh giá: phải có tập kiểm tra ngoài mới

- **A15 đã dùng** (báo cáo 49). Mọi hệ mới chỉ được chọn trên Data 07, và chẩn đoán trên TB729 và A15 như **tập phát triển**.
- **Kiểm tra ngoài sạch** cần nguồn mới cùng kiểu "đổi địa chỉ, không đổi địa điểm":
  - phụ lục đổi địa chỉ của ngân hàng khác (VietinBank, BIDV, Sacombank…);
  - thông báo trụ sở xã của tỉnh khác (Đà Nẵng, Quảng Ninh) để có thêm địa chỉ thôn.

  Cả hai **cần phép**. Mục tiêu ≥ 150 câu trả lời mỗi hệ (báo cáo 48).
- **H4 cần khai báo thước đo mới trước khi chấm:** độ phủ thông tin, tỷ lệ tập đúng, kích thước tập.
- **Cảnh báo phân bố:** Data 07 lệch về các địa chỉ ngoài phường cũ chính (DEFAULT-MAIN 0,077 so với 0,351 ở cả hai bộ ngoài). Mục tiêu chọn của H3 trên Data 07 có thể không tối ưu cho dữ liệu thật. Nên báo cả đường risk–coverage trên TB729 và A15 (chẩn đoán).

## 5. Quyết định cần chủ dự án

1. Có mở **gói A18** (H3 + H4 + H2 phần hợp, không tải) không? Có chấp nhận mức rủi ro mục tiêu r = 10% cho hệ ưu tiên độ phủ không?
2. Có cho **mở/tải các nghị quyết UBTVQH về sắp xếp cấp xã 2023–2025** (cho H1) không? Có cho kiểm điều khoản dữ liệu của **sapnhap.bando.com.vn** không?
3. Có cho **tải Overture `places`** cắt theo các tỉnh trong benchmark (H5) không?
4. Có cho **tải phụ lục ngân hàng hoặc thông báo trụ sở mới** làm tập kiểm tra ngoài sau A15 không?

## 6. Nguồn

- Overture Maps, places guide: https://docs.overturemaps.org/guides/places/ (ĐÃ KIỂM)
- Foursquare OS Places: https://huggingface.co/datasets/foursquare/fsq-os-places (TÓM TẮT)
- Free-GIS-Data (nguyenduy1133): https://github.com/nguyenduy1133/Free-GIS-Data (ĐÃ KIỂM)
- HDX COD-AB Việt Nam: https://data.humdata.org/m/dataset/cod-ab-vnm (TÓM TẮT; trang chính trả 403)
- sapnhap.bando.com.vn, qua hướng dẫn tra cứu: https://lsvn.vn/tra-cuu-dia-gioi-sau-sap-nhap-qua-ban-do-dien-tu-a160199.html (TÓM TẮT)
- VNPost diachi.vnpost.vn: https://viettimes.vn/cach-de-dang-de-tim-xac-dinh-don-vi-hanh-chinh-moi-tu-dia-chi-cu-post187150.html (TÓM TẮT)
- Conformal abstention hai ngưỡng: https://arxiv.org/pdf/2502.06884 (TÓM TẮT)
- Clustered conformal prediction: https://ar5iv.labs.arxiv.org/html/2306.09335 (TÓM TẮT)
- Conformal với tập hiệu chỉnh nhỏ: https://arxiv.org/pdf/2505.21147 (TÓM TẮT)
- Selective classification và conformal risk control: báo cáo 50, S1
