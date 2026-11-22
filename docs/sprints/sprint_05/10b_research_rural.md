# W2: địa chỉ không đường, điểm neo nông thôn (research, 21/11/2026)

Phạm vi: chỉ đọc web, không tải dữ liệu. Quy ước: [F] = trang đã được mở và đọc; [S] = chỉ thấy trong kết quả tìm kiếm, chưa mở. Con số tác động ở mục 4 là ước lượng của người viết, chưa đo.

## 1. Bảng nguồn tên thôn/ấp và điểm neo

| Nguồn | Phủ | Mốc | License | Gắn xã cũ? | URL |
|---|---|---|---|---|---|
| GeoNames VN | Lớp P: 41.977 mục (PPL 40.540; PPLA2 545; PPLQ 301; PPLX 242; PPLA3 12) [F]. | Trang thống kê không ghi ngày | CC BY | Có thể có admin3 trong VN.zip, chưa kiểm. Mức đầy đủ chưa biết. | https://www.geonames.org/statistics/vietnam.html ; https://geonames.org/export/ |
| OSM `place=hamlet/village` | Chưa tìm thấy số liệu độ phủ cho VN. Quy ước gắn thẻ VN không thống nhất: có thời kỳ phường gắn `place=city`, xã gắn `place=town` để dành `village` cho thôn/ấp [S]. | Liên tục | ODbL | Không có `is_in`. Gắn xã bằng điểm-trong-đa giác. Cần ranh giới xã cũ. | https://wiki.openstreetmap.org/wiki/Vietnam_Mapping_Guide ; https://www.openstreetmap.org/user/Kiharu1410/changeset_comments |
| Wikidata | Chỉ thấy lớp "commune of Vietnam" (Q2389082). Không thấy số lượng thôn/ấp [S]. | Liên tục | CC0 | Chưa rõ | https://www.wikidata.org/wiki/Q2389082 |
| Overture Addresses | VN không nằm trong 41 nước [F] | n/a | Nhiều license | Không | https://docs.overturemaps.org/guides/addresses/ |
| Overture Places | Có điểm POI có `addresses.country`. Chưa có số VN. Chưa kiểm VN. | Bản phát hành mới nhất | Theo nguồn | Địa chỉ tự do, thường rỗng ở nông thôn | https://docs.overturemaps.org/guides/places |
| Mã bưu chính 2025 (QĐ 2334/QĐ-BKHCN, hiệu lực 24/8/2025) | Mã theo phường/xã mới [S] | 2025 | Văn bản nhà nước | Không có xã cũ. Chỉ là nhãn xã mới. Giá trị thấp. | https://viettelstore.vn/tin-tuc/tra-cuu-ma-buu-chinh |
| Điểm Bưu điện Văn hóa xã | Quảng Ngãi có bộ mở theo xã (tên, mã, địa chỉ) [S]. Tây Ninh có danh sách điểm bưu chính đến 6/2022, CSV [S]. Không thấy bộ quốc gia. | 2022 trở về trước | Cổng mở tỉnh | Trước sáp nhập, nên địa chỉ là xã cũ. Rất hữu ích nếu cổng tỉnh nào có. Chưa kiểm số dòng/cột. | https://opendata.quangngai.gov.vn/km/dataset/danh-sach-buu-di-n-di-n-van-hoa-t-i-cac-xa-tren-d-a-ban-t-nh-qu-ng-ngai/resource/a249e4c3-e53a-4bfb-a492-7a25e65a7224 ; https://data.tayninh.gov.vn/gl/dataset/danh-sach-di-m-ph-c-v-buu-chinh/resource/d27d2c19-6edd-4f59-bb21-7883b501ecbd |
| TCTK / Bộ Tài chính, danh mục đơn vị hành chính | Mã và tên đến cấp xã. Không thấy cấp thôn [S]. Số thôn/tổ dân phố chỉ là chỉ tiêu đếm của Bộ Nội vụ (tổng 89.574 theo báo Lao Động). | 2025 | Công khai | Không | https://thuvienphapluat.vn/cong-van/Bo-may-hanh-chinh/Cong-van-1027-CTK-CSCL-2025-thong-bao-ma-so-va-ten-don-vi-hanh-chinh-cap-xa-moi-665444.aspx ; https://news.laodong.vn/thoi-su/ca-nuoc-co-89574-thon-to-dan-pho-nhieu-noi-chua-dat-tieu-chi-quy-mo-ho-1706765.ldo |
| Trường học (Bộ GD), trạm y tế (Bộ Y tế) | Không tìm thấy danh sách theo xã công khai [S]. Chưa kiểm. | n/a | n/a | n/a | n/a |

Nhận xét:
- GeoNames có 41.977 mục P so với 89.574 thôn/tổ dân phố. Độ phủ tối đa khoảng một nửa, và phần lớn là điểm cũ không rõ năm. Đây là ước tính thô.
- Không nguồn nào cho danh mục thôn → xã cũ đầy đủ. Nguồn khả dĩ nhất là ranh giới cấp xã cũ kết hợp điểm địa danh (OSM, GeoNames).

## 2. Toà nhà và mật độ dân cư (trọng số cho đường qua nhiều phường)

| Nguồn | VN, độ phân giải, mốc | License | URL |
|---|---|---|---|
| Google Open Buildings 2.5D Temporal | Có VN (VNM trong FAQ) [F]. Raster 2016–2023, hiệu dụng khoảng 4 m (tệp 50 cm). Có ô hiện diện, đếm, chiều cao. | CC BY 4.0 hoặc ODbL | https://sites.research.google/gr/open-buildings/temporal |
| Google Open Buildings V3 (đa giác) | Chưa kiểm được VN có trong bản đa giác không. | Chưa kiểm | https://blog.google/innovation-and-ai/technology/research/open-buildings-ai-powered-maps-for-a-changing-world/ |
| Microsoft GlobalMLBuildingFootprints | Chưa kiểm được số toà nhà VN. Dữ liệu theo quốc gia. | ODbL | https://github.com/microsoft/globalmlbuildingfootprints |
| WorldPop VNM 100 m | UN-adjusted 2020; tệp VNM_ppp_v2b_2020_UNadj.tif khoảng 166 MB (vượt 20 MB) [S]; có bản R2025A theo tuổi/giới 2020–2024 [S]. | CC BY 4.0 (chưa kiểm trang license) | https://data.worldpop.org/GIS/Population/Individual_countries/VNM/Viet_Nam_100m_Population_metadata.html |
| Meta HRSL VN | Có trang HDX VN. Khoảng 30 m, mốc chưa kiểm [S]. | CC BY (chưa kiểm) | https://data.humdata.org/m/dataset/vietnam-high-resolution-population-density-maps-demographic-estimates |
| GHSL GHS-POP | 100 m, đang được Esri dùng cho VN [S]. Chưa kiểm license. | Chưa kiểm | https://doc.esri.com/en/arcgis-data/latest/esri-demographics/vietnam.html |

Cách dùng làm trọng số (target-density weighting): với đường đi qua các phường cũ P1..Pk, cắt đường theo ranh giới phường cũ rồi lấy trọng số w_i = tổng ô toà nhà/dân trong vùng đệm 50–100 m quanh đoạn đường nằm trong P_i. Xếp hạng ứng viên theo w_i. Dùng như tiên nghiệm thay cho chọn ngẫu nhiên hoặc chọn phường đa số. Cần ranh giới phường cũ. Dự án đã có đa giác dẫn xuất từ GADM, chỉ để ở `data/interim/`.

Hạn chế: mật độ đo kích thước phần đường, không phải xác suất địa chỉ nằm ở đó. Số nhà mới vẫn là tín hiệu mạnh nhất khi có. Mật độ chỉ là fallback khi thiếu số nhà.

## 3. Tài liệu geocoding địa chỉ nông thôn/không chuẩn

1. Singh et al., "Geo-Spatially Informed Models for Geocoding Unstructured Addresses", COLING 2025 (industry). Địa chỉ Ấn Độ, thưa tham chiếu. https://aclanthology.org/2025.coling-industry.19 [S]
2. Bui, Tran, "A Novel Conditional Random Fields Aided Fuzzy Matching in Vietnamese Address Standardization", SoICT 2019. Fuzzy matching lấy ứng viên rồi dùng NER chọn. https://ngocbh.github.io/assets/pdf/soict19.pdf [S]
3. "GeoLLM: Extracting Geospatial Knowledge from LLMs", 2023 (arXiv 2310.06213). Thêm POI lân cận vào prompt cải thiện dự đoán. https://alphaxiv.org/abs/2310.06213v2 [S]
4. "ALIGN" (arXiv 2511.06316). LLM + mô hình thị giác kiểm chứng ứng viên bằng landmark/đường cao tốc. Tin tai nạn Bangladesh, không phải địa chỉ nông thôn. https://arxiv.org/pdf/2511.06316 [S]
5. "Subnational Geocoding of Global Disasters Using LLMs" (arXiv 2511.14788). Khớp gazetteer phân cấp: admin1 trước, admin2 giới hạn theo cha, độ giống mờ. https://arxiv.org/pdf/2511.14788 [S]
6. "Addressing the Invisible: Street Address Generation for Developing Countries" (arXiv 1811.07769). https://arxiv.org/pdf/1811.07769 [S]

Chưa tìm được tài liệu về Indonesia. Chưa đọc kỹ nội dung 1–6, chỉ dùng tóm tắt trong kết quả tìm kiếm. Mục 3 và 6 chưa ghi tác giả và năm chính xác, cần xác minh trước khi trích dẫn.

## 4. Phương án cải thiện

Điều kiện chung: mọi phương án dùng điểm neo chỉ được hiệu chỉnh trên tập phát triển, và mỗi tập kiểm tra ngoài chỉ chấm một lần (quy tắc dự án).

**P1. Gazetteer thôn từ GeoNames + OSM, gắn xã cũ bằng điểm-trong-đa giác.**
- Cơ chế: tên thôn trong địa chỉ mới → tra gazetteer → xã cũ chứa điểm đó. Chỉ chấp nhận khi tên khớp duy nhất trong xã mới.
- Dữ liệu: VN.zip GeoNames (vài chục MB, cần cho phép tải), trích OSM `place` từ bản đã có (chưa cần tải), đa giác xã cũ dẫn xuất sẵn.
- Tác động: có thể tăng độ phủ ở dòng không đường nông thôn. Phần lớn rủi ro là A2/A3 đã âm với điểm neo tên thôn từ tập phát triển và POI OSM có tên, nên kỳ vọng thấp. Ước tính: +0 đến +5 điểm phần trăm độ phủ trên dòng không đường. Chưa đo.
- Chi phí: thấp (1–2 ngày). Cần cho phép tải (GeoNames).

**P2. Trọng số mật độ cho đường qua ≥2 phường cũ.**
- Cơ chế: mục 2. Chọn phường cũ theo tổng mật độ đoạn đường.
- Dữ liệu: Google Open Buildings 2.5D (CC BY/ODbL, nhưng tải theo ô, có thể lớn) hoặc WorldPop 166 MB (vượt 20 MB, cần cho phép). Có thể thử trước trên một tỉnh.
- Tác động: chỉ trên 17% dòng đường qua nhiều phường. Cải thiện so với chọn ngẫu nhiên có thể đáng kể, so với đa số thì chưa rõ. Ước tính: chưa đo, thử trên tập phát triển.
- Chi phí: trung bình (3–5 ngày), cần ranh giới phường cũ chính xác.

**P3. Điểm Bưu điện Văn hóa xã và điểm bưu chính từ cổng dữ liệu mở tỉnh làm gazetteer địa chỉ xã cũ.**
- Cơ chế: BĐVHX có địa chỉ xã cũ và tên thôn. Dùng làm bảng thôn → xã cũ ở những tỉnh có công bố.
- Dữ liệu: Quảng Ngãi, Tây Ninh (đã thấy), các tỉnh khác chưa kiểm. Dữ liệu nhỏ, CSV.
- Tác động: hẹp theo tỉnh. Phụ thuộc vào tỉnh trùng với tập dự trữ A24 và C1. Ước tính: không đánh giá được khi chưa có số.
- Chi phí: thấp để thử (vài giờ). Cần cho phép tải, và kiểm license cổng tỉnh.

**P4. LLM kết hợp tìm ứng viên (GeoLLM-style) có xác minh bằng gazetteer.**
- Cơ chế: đưa tên thôn, xã mới, danh sách xã cũ ứng viên và tên địa danh lân cận vào prompt, buộc chọn từ ứng viên và khai báo bỏ trống khi không chắc.
- Dữ liệu: không cần dữ liệu mới. Có thể dùng cho P1 làm khâu chọn.
- Tác động: rủi ro lỗi im lặng cao. Chỉ nên làm với nhánh bỏ trống bắt buộc.
- Chi phí: trung bình, tốn token. Không cần cho phép tải.

Thứ tự đề xuất: P3 (rẻ, kiểm nhanh khả thi) → P1 → P2. P4 chỉ sau khi P1 có gazetteer.

## 5. Điều chưa kiểm được

- Có admin3 trong VN.zip của GeoNames không, và mốc từng mục P.
- Số nút OSM `place=hamlet/village` ở VN và tỷ lệ có tên đúng thôn.
- Số thôn VN trong Wikidata, Overture Places VN, Microsoft footprints VN, Google V3 đa giác VN.
- Tên và license của bộ GHSL và HRSL VN. Số trang đã mở là ít, phần lớn nguồn là [S].
- Có cổng dữ liệu tỉnh nào ngoài Quảng Ngãi và Tây Ninh công bố BĐVHX, trường, trạm y tế.
- Liệu danh mục thôn → xã cũ có tồn tại ở cấp Bộ (Nội vụ) không công khai.
- Mọi con số tác động ở mục 4 là ước lượng chưa kiểm.
