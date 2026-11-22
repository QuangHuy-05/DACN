# 10a. Research W1: nguồn ranh giới cấp xã VN gần mốc 30/06/2025

**Ngày:** 21/11/2026. **Phạm vi:** chỉ research, không tải dữ liệu, không sửa file khác. Nguồn là kết quả tìm kiếm và trang web đọc ngày 21/11/2026. Mức tin cậy ghi ở từng dòng. Số tác động ở mục 4 là **giả thuyết**, chưa đo.

## 1. Kết luận ngắn

- Không tìm thấy nguồn công khai nào có đa giác cấp xã VN ở mốc gần 30/06/2025 (khoảng 10.000 đơn vị). Đã kiểm 9 nguồn (bảng 2).
- Có đa giác xã **mới** (3.321 đơn vị) trên GitHub cộng đồng. Giấy phép chưa rõ.
- GADM 4.1 vẫn là nguồn công khai duy nhất có đa giác cấp xã toàn quốc trước sáp nhập. Hệ hiện tại đã dùng nó.
- Hướng khả thi nhất không cần tải: dựng đa giác cũ từ chính file OSM full-history đã có (quan hệ `admin_level=8` ở mốc trước 07/2025). Chưa kiểm độ phủ.

## 2. Bảng nguồn

Cột "Phù hợp": CAO / TB / THẤP cho mục tiêu "đa giác xã cũ gần 30/06/2025".

| # | Nguồn | Vintage | Số đơn vị cấp xã | License | Định dạng | Phù hợp | URL |
|---|---|---|---|---|---|---|---|
| 1 | HDX/OCHA COD-AB Viet Nam | Công bố: mức 0-1 (v02); một bản liệt kê khác ghi ADM0-ADM2. **Không thấy admin3.** Bản hiện hành chỉ 34 tỉnh | 0 (chưa thấy cấp xã) | Chưa đọc được (trang trả 403) | SHP, GDB | THẤP | https://data.humdata.org/m/dataset/cod-ab-vnm |
| 2 | geoBoundaries gbOpen VNM | ADM1 năm 2008 (64 tỉnh); ADM2 năm 2020 (708 huyện). **Không có ADM3.** API trả về ADM0-2 | 0 | ADM1 Public Domain; ADM2 CC BY 3.0 IGO | GeoJSON | THẤP | https://www.geoboundaries.org/api/current/gbOpen/VNM/ALL/ |
| 3 | GADM (v2.8 năm 2015 và v4.1 năm 2022) | v4.1 là nguồn hiện dùng | Cấp 3 gồm xã, phường, thị trấn; hệ cũ đã khớp 9.302 khóa của 10.035 | Cấm phát hành lại (theo AGENTS.md); học thuật/phi thương mại | SHP, GPKG | CAO (đã dùng) | https://geodata.lib.utexas.edu/catalog/stanford-dk039bc2779 |
| 4 | OSM `admin_level=8` (full-history) | Theo thời điểm; cộng đồng đang sửa liên tục sau 2025 (nhật ký Cao Bằng: 199 → 161 xã năm 2020, 56 năm 2025) | Chưa đếm | ODbL (cho dùng, chia sẻ giống nhau) | .osh.pbf (đã có cục bộ) | TB-CAO, **chưa kiểm phủ** | https://www.openstreetmap.org/relation/16013135 ; https://api.openstreetmap.org/user/Ducminhduongcb/diary |
| 5 | Overture Maps divisions | Nguồn gốc là OSM và geoBoundaries. Wiki nói các subtype dưới county "thường thưa". Tài liệu không nhắc VN và không nói về lịch sử | Chưa kiểm | ODbL (vì có OSM) | GeoParquet | THẤP (chỉ phái sinh từ OSM, không có lịch sử) | https://docs.overturemaps.org/guides/divisions |
| 6 | `thanglequoc/vietnamese-provinces-database` (GitHub) | Mới (sau 07/2025). Dựng từ bản đồ sapnhap.bando.com.vn. v5.2.0, tháng 9 | 3.321 xã mới + 34 tỉnh | **Không nêu license** | GeoJSON, SQL, Mongo | CAO cho câu hỏi 2, THẤP cho đa giác cũ | https://github.com/ThangLeQuoc/vietnamese-provinces-database/releases |
| 7 | `nguyenduy1133/Free-GIS-Data` | Pre-2025: chỉ tỉnh (63). Post-2025: **điểm** trụ sở 3.321 xã + 34 tỉnh | 3.321 điểm; 34 phường Thủ Đức (đa giác) | Không nêu; "dùng công khai, ghi nguồn" | SHP, GeoJSON | THẤP | https://github.com/nguyenduy1133/Free-GIS-Data |
| 8 | `vietnamadminunits` (đã có ở `third_party/`) | Bảng 63 tỉnh ↔ 34 tỉnh | Không có đa giác | MIT theo repo (chưa đọc lại) | CSV/SQLite | THẤP (chỉ bảng tên) | https://github.com/tranngocminhhieu/vietnamadminunits |
| 9 | GeoPostcodes | Không rõ vintage; ghi 9.236 xã (không khớp mốc nào) | ~9.236 | **Trả phí** | SHP | THẤP | https://www.geopostcodes.com/en-GB/country/vietnam/shapefile/ |
| 10 | Esri Demographics (MBR 2022/2024/2026) | Theo năm phát hành; Esri ghi 10.602 xã | 10.602 | Thương mại | Thương mại | THẤP | https://doc.arcgis.com/en/esri-demographics/latest/regional-data/Vietnam.htm |
| 11 | Cục Đo đạc, Bản đồ và Thông tin địa lý VN (VNSDI, Bộ NN&MT) | Bản đồ hành chính 34 tỉnh (2025). Cấp cho địa phương làm dữ liệu gốc chỉnh lý ranh giới xã | 3.321 (mới) | Chưa rõ; không thấy cổng tải công khai | Không rõ | TB (phía mới); cũ **chưa kiểm** | https://mae.gov.vn/bo-nong-nghiep-va-moi-truong-cung-cap-ban-do-goc-de-cac-dia-phuong-chinh-ly-cap-nhat-dia-gioi-18885.htm |
| 12 | data.gov.vn | Chưa kiểm được | Chưa kiểm | Chưa kiểm | Chưa kiểm | **Chưa kiểm** | https://data.gov.vn |

Ghi chú:

- Dòng 1: hai bản liệt kê mâu thuẫn về cấp (0-1 hay 0-2). Phải mở trang HDX bằng trình duyệt. WebFetch bị 403.
- Dòng 2: file API `current` không có ADM3 cho VNM. Nếu có bản khác (`gbHumanitarian`, `gbAuthoritative`) thì chưa kiểm.
- Dòng 6: README của repo nói dữ liệu theo Quyết định 19/2025/QĐ-TTg. Hình học phát hành "dựng từ bản đồ sapnhap.bando.com.vn" (v4.0.0). Chủ sở hữu bản đồ gốc có thể có điều khoản riêng. Chưa kiểm.
- Dòng 3: Amazon Location báo gộp 10.310 → 3.321 xã (https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-location-service-new-admin-boundaries-vietnam). Con số 10.310 gần 10.035 của `edges.csv` nhưng không trùng. Chưa rõ lý do (mốc tính khác nhau).

## 3. Phương pháp học thuật

Nguyên tắc chung: khi chỉ có ranh giới mới và bảng quan hệ cũ ↔ mới, dùng bảng quan hệ làm ràng buộc, dùng dữ liệu phụ (điểm, dân cư, đường) để phân bổ.

| Tài liệu | Năm | Ý chính | Cách áp dụng cho hệ này | URL |
|---|---|---|---|---|
| Schroeder, "Improving TIGER, Hidden Costs: The Uncertain Correspondence of 1990 and 2010 U.S. Census Geography" (AutoCarto) | 2016 | Biên giới đúng nhưng được vẽ lại chính xác hơn tạo ra "giao cắt giả" khi overlay hai vintage. Đề xuất dùng quan hệ topo đã biết để ràng buộc | Đây chính là lỗi "23/58 lỗi ở đa giác khớp tên nhưng ranh giới đổi". Bảng sáp nhập (`edges.csv`) đóng vai quan hệ topo đã biết. Cắt đa giác GADM bằng đa giác mới, nhưng chỉ nhận mảnh thuộc các xã cũ mà bảng nói là thành phần | https://cartogis.org/docs/proceedings/2016/Schroeder.pdf |
| Schroeder (NHGIS), mô hình nội suy hybrid: trọng số mật độ đích kết hợp binary dasymetric | 2017 (theo bản tóm tắt tìm được; chưa đọc bản gốc) | Phân bổ theo khối nhỏ có đếm dân, chuyển trọng số tùy tốc độ đổi | Thay "dân" bằng điểm địa chỉ OSM hoặc toà nhà. Mỗi điểm địa chỉ mới có `addr:*` cũ là một "block" | https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703 (trang tìm được; chưa đọc được nội dung do CAPTCHA, nên **chưa xác nhận** tác giả/năm) |
| Ferrara, Testa, Zhou, "New Area- and Population-Based Geographic Crosswalks for U.S. Counties and Congressional Districts, 1790-2020" (NBER WP 32206) | 2024 | Crosswalk theo diện tích và theo dân. Theo dân cho kết quả lệch đáng kể so với theo diện tích | Crosswalk có trọng số cho các ô M-N: thay vì cắt theo diện tích, cắt theo mật độ toà nhà/điểm | https://nber.org/system/files/working_papers/w32206/w32206.pdf |
| Alani, "Voronoi-based region approximation for geographical information retrieval with gazetteers" (IJGIS) | 2001 | Dựng vùng từ điểm bằng Voronoi, dùng cho vùng hành chính hoặc vùng mơ hồ, cả hiện tại và lịch sử | Voronoi từ điểm địa chỉ OSM có nhãn xã cũ, cắt trong đa giác xã mới | https://eprints.soton.ac.uk/255705/1/Alani_IJGIS2001.pdf (trang trả 403; tiêu đề từ kết quả tìm kiếm, **chưa xác nhận**) |
| CHGIS temporal data model (Harvard) | (đã trích ở báo cáo 50) | Mỗi đơn vị có khoảng hiệu lực, quan hệ cha-con theo thời gian | Mô hình dữ liệu cho bảng quan hệ cũ ↔ mới. Đã có `edges.csv` | https://chgis.fas.harvard.edu/work/docs/papers/v2_chgis_data_model.pdf |

Ghi chú:

- Không tìm thấy bài nào dựng ranh giới hành chính lịch sử **từ điểm địa chỉ bằng Voronoi** (kết quả tìm kiếm ghi rõ không thấy). Đó là cách ghép, cần tự kiểm chứng.
- Bài về địa chỉ điểm làm dữ liệu dasymetric: nghiên cứu Ohio, hiệu quả nhất ở vùng thưa dân. Chưa lấy được tên bài. Không dùng làm tài liệu trích dẫn.
- Hai tên nguồn có URL nhưng chưa đọc nội dung (PMC, Alani). Cần xác nhận trước khi đưa vào báo cáo.

## 4. Phương án cải thiện

Nền: hệ hiện tại có 9.391 khóa có đa giác (v7) trên 10.035 khóa. Khoảng 6,4% khóa còn thiếu. Chỉ số "20% dòng thiếu" nghĩa là ở mức dòng, không phải khóa.

### PA-1. OSM-HIST-ADM8: đa giác xã cũ từ OSM full-history cục bộ

- **Cơ chế:** từ `.osh.pbf` đã có, lấy phiên bản quan hệ `boundary=administrative`, `admin_level=8` có hiệu lực tại 30/06/2025. Dựng đa giác từ các way thành viên ở cùng mốc. So khớp với khóa cũ bằng tên + huyện + tỉnh. Đo IoU với đa giác GADM. Nếu IoU thấp (ranh giới đổi), ưu tiên OSM.
- **Dữ liệu cần:** file đã có. Cần cổng chất lượng: đa giác đóng, diện tích hợp lý, không chồng lấn.
- **Tác động (giả thuyết):** bù một phần khóa thiếu và một phần lỗi lệch mốc. Độ phủ OSM toàn quốc chưa đo. Không có số tin cậy. Rủi ro: OSM sau 2025 sửa dần sang xã mới. Mốc 30/06/2025 phải lấy đúng phiên bản.
- **Chi phí:** vừa. Một script dùng `osmium` (đã có). Chạy lâu và tốn RAM theo AGENTS.md. Cần thiết kế cổng độc lập với nhãn đáp án.
- **Cần phép tải:** **Không.** Cần phép chạy lại trích xuất trên file lớn.
- **Cảnh báo độc lập:** hệ hiện đã dùng đường OSM làm bằng chứng. Nếu đa giác cũng từ OSM thì hai lớp bằng chứng không còn độc lập. Phải ghi rõ và chấm thử với hai cấu hình.

### PA-2. CROSSWALK-TOPO: ràng buộc topo bằng bảng sáp nhập + đa giác mới

- **Cơ chế:** theo Schroeder 2016. Với mỗi xã mới W, các xã cũ thành phần theo `edges.csv` phải phủ W. Lấy đa giác GADM của các xã cũ, cắt trong W (hoặc hợp với W) để bỏ lệch biên. Phần W không được GADM phủ chia cho xã cũ thiếu đa giác. Với W chỉ có đúng một xã cũ thiếu đa giác, đa giác xã cũ = W trừ phần GADM đã phủ. Với nhiều xã thiếu: dùng PA-3.
- **Dữ liệu cần:** đa giác xã mới (nguồn 6 hoặc VNSDI), `edges.csv`, GADM đã có.
- **Tác động (giả thuyết):** nhắm vào nhóm "thiếu đa giác" khi chỉ thiếu một thành phần. Với nhóm "lệch mốc", chỉ sửa được khi ranh giới ngoài của W đổi. Không sửa được biên giữa các xã cũ trong cùng W.
- **Chi phí:** thấp tới vừa (hình học thuần). Kiểm chéo bằng 5 chuyển đổi không nguyên tử.
- **Cần phép tải:** **Có** nếu dùng nguồn 6 (đa giác mới, license chưa rõ, nguồn gốc là bản đồ cổng sapnhap). Trước đó cần chủ dự án quyết định về license. Có thể thay bằng đa giác phía mới dựng từ hợp các đa giác GADM (không cần tải), nhưng khi đó vòng lặp, không có kiểm độc lập.

### PA-3. ADDR-VORONOI: Voronoi / dasymetric từ điểm địa chỉ OSM có nhãn xã cũ

- **Cơ chế:** lấy node/way OSM có `addr:subdistrict` (hoặc `addr:ward`) ở mốc ≤ 30/06/2025, nhóm theo xã cũ. Dựng Voronoi (hoặc k-NN có trọng số) từ các điểm này, cắt trong xã mới W. Gán phần chia cho các xã cũ thành phần theo `edges.csv`. Dùng làm lớp bù cho khóa thiếu và làm kiểm chéo cho khóa GADM lệch.
- **Dữ liệu cần:** `.osh.pbf` đã có. Số điểm có tag xã cũ chưa đếm (rất có thể thưa ngoài đô thị).
- **Tác động (giả thuyết):** có thể giúp ở vùng đô thị, nơi OSM nhiều điểm địa chỉ. Ở nông thôn dự kiến thưa. Không có bài nào kiểm Voronoi cho mục đích này, nên chỉ thử trên tập phát triển.
- **Chi phí:** vừa-cao. Cần đo số điểm trước. Ngưỡng dừng: nếu số điểm có nhãn xã cũ quá thưa (đặt ngưỡng trước khi chạy), dừng.
- **Cần phép tải:** Không.
- **Cảnh báo:** nhãn tag trên điểm OSM thường do người dùng tự điền, có thể sai. Phải loại các điểm trùng đường đã dùng làm bằng chứng để tránh vòng lặp.

### PA-4. Xin/tải nguồn ranh giới chính thức (B1 trong báo cáo 80)

- **Cơ chế:** hỏi Cục Đo đạc, Bản đồ và Thông tin địa lý, hoặc tìm bộ dữ liệu cấp xã cũ ở Sở TN&MT từng tỉnh. Nếu có, thay GADM làm đa giác cũ.
- **Dữ liệu cần:** chưa biết nguồn nào công khai. Không thấy cổng tải công khai nào (mục 2, dòng 11-12).
- **Tác động (giả thuyết):** lớn nhất nếu có, vì xử lý được cả thiếu lẫn lệch mốc. Xác suất có được: chưa kiểm.
- **Chi phí:** thấp về kỹ thuật, cao về thời gian và thủ tục. Có thể kéo dài.
- **Cần phép tải:** **Có.** Chủ dự án phải đồng ý, và ghi lại license. Dữ liệu chỉ nội bộ trường.

### Thứ tự đề xuất

1. PA-1 (đo độ phủ trước, không tải).
2. PA-3 chỉ đếm điểm trước, rồi mới quyết.
3. PA-2 với nguồn không cần tải.
4. PA-4 song song như hướng dài hạn.

Mỗi phương án phải dùng tập phát triển. Theo quy tắc hiện hành, không còn tập kiểm tra sạch, nên không chấm mới trên test.

## 5. Chưa kiểm được

- HDX COD-AB: trang trả 403. Cấp hành chính thật sự (0-1 hay 0-2), license và ngày chưa xác nhận.
- geoBoundaries: chỉ API `current/gbOpen`. Chưa kiểm các bản khác (`gbHumanitarian`, `gbAuthoritative`).
- Độ phủ `admin_level=8` của OSM trước 07/2025: chưa đếm. Không có thống kê quốc gia công khai.
- Overture divisions: chưa lọc `country='VN'`. Chưa có số đơn vị.
- data.gov.vn, VNSDI: không có kết quả tìm kiếm trực tiếp cho tập đa giác xã cũ.
- License của repo `vietnamese-provinces-database` và nguồn bản đồ sapnhap.bando.com.vn: không nêu.
- Ba tài liệu học thuật: PMC3956703 (nội dung), Alani 2001 (nội dung), Schroeder 2017 (bản gốc). Chỉ có tiêu đề và tóm tắt thứ cấp. Bài AutoCarto 2016 và NBER 32206 đã mở được PDF và đọc trang đầu.
- Số 10.310 (Amazon) so với 10.035 (`edges.csv`) khác nhau. Chưa giải thích.
- Mọi ước tác động ở mục 4 là giả thuyết.

## 6. Nguồn

- https://data.humdata.org/m/dataset/cod-ab-vnm
- https://www.geoboundaries.org/api/current/gbOpen/VNM/ALL/
- https://geodata.lib.utexas.edu/catalog/stanford-dk039bc2779
- https://github.com/ThangLeQuoc/vietnamese-provinces-database/releases
- https://github.com/nguyenduy1133/Free-GIS-Data
- https://github.com/tranngocminhhieu/vietnamadminunits
- https://docs.overturemaps.org/guides/divisions
- https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-location-service-new-admin-boundaries-vietnam
- https://mae.gov.vn/bo-nong-nghiep-va-moi-truong-cung-cap-ban-do-goc-de-cac-dia-phuong-chinh-ly-cap-nhat-dia-gioi-18885.htm
- https://api.openstreetmap.org/user/Ducminhduongcb/diary
- https://www.geopostcodes.com/en-GB/country/vietnam/shapefile/
- https://doc.arcgis.com/en/esri-demographics/latest/regional-data/Vietnam.htm
- https://cartogis.org/docs/proceedings/2016/Schroeder.pdf
- https://nber.org/system/files/working_papers/w32206/w32206.pdf
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703
- https://eprints.soton.ac.uk/255705/1/Alani_IJGIS2001.pdf
- https://chgis.fas.harvard.edu/work/docs/papers/v2_chgis_data_model.pdf
