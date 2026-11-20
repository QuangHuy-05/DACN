# 43. Research: cải thiện T2 chiều mới → cũ

**Ngày:** 03/11/2026. **Người làm:** phiên điều phối, bằng công cụ tìm kiếm web và đọc trang. **Mức kiểm:**
- ĐÃ KIỂM: đã mở và đọc trang nguồn;
- TÓM TẮT: chỉ đọc tóm tắt hoặc trích đoạn của công cụ tìm kiếm, chưa đọc toàn văn;
- SUY LUẬN: nhận định của phiên này, không có trong nguồn.

**Bối cảnh:** chiều mới → cũ của Data 07 đang ở mốc A2: 24 lỗi im lặng khi trả lời 43,3% số địa chỉ ([33](33_t2_reverse_results.md)). Gói A7 cho thấy cả 24 lỗi có phường cũ đúng không xuất hiện trong chỉ mục địa chỉ ([41](41_t2_reverse_v2_results.md)). Gói A8 ([17p](prompts/17p_agent_prompt_a8_geo_reverse.md)) đang thử hai hướng đầu tiên dưới đây.

## 1. Các nguồn đã tìm và kết quả

| # | Nguồn | Mức kiểm | Nội dung chính | Dùng cho đề tài |
|---|---|---|---|---|
| S1 | NHGIS geographic crosswalks ([nhgis.org](https://www.nhgis.org/geographic-crosswalks)) | TÓM TẮT | Bảng chuyển đổi dữ liệu điều tra dân số giữa hai phiên bản ranh giới; trọng số nội suy suy từ đặc trưng cấp ô phố, có trọng số riêng theo dân số, hộ | Mô hình chuẩn cho "ánh xạ giữa hai phiên bản ranh giới": mỗi cặp (đơn vị cũ, đơn vị mới) có một **trọng số**, không phải một đáp án duy nhất |
| S2 | Zoraghein & Leyk (2018), *GIScience & Remote Sensing* ([PMC6936759](https://pmc.ncbi.nlm.nih.gov/articles/PMC6936759)) | ĐÃ KIỂM (đọc 100.000/123.000 ký tự đầu) | So sánh areal weighting, target-density weighting (TDW), EM và các bản tinh chỉnh dasymetric; TDW tinh chỉnh bằng **building footprint** cho kết quả tốt nhất; lợi ích nhỏ khi số đếm nhỏ | Trọng số theo **số công trình** trong phần giao phường cũ ∩ phường mới là cách đáng tin nhất để xếp hạng phường cũ ứng viên khi thiếu bằng chứng khác |
| S3 | Schroeder (2007), TDW; Schroeder (2017) mô hình lai ([PMC3956703](https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703), [PDF 2017](https://assets.nhgis.org/schroeder_2017_hybridarealinterpolation.pdf)) | TÓM TẮT | TDW nhìn chung chính xác hơn chia theo diện tích; có thể sai nhiều nơi mật độ thay đổi mạnh hoặc vùng đích lớn hơn nhiều so với phần giao | Cảnh báo: trọng số kém tin ở phường ven đô, nơi dân cư thay đổi nhanh |
| S4 | Bakillah et al. (2014), *IJGIS* 28(9), dasymetric bằng building và POI của OSM ([doi](https://informahealthcare.com/doi/full/10.1080/13658816.2014.909045)); vignette R `dasymetric` ([rdrr.io](https://rdrr.io/github/JaFro96/dasymetric/f/vignettes/Data-Preparation-and-Dasymetric-Maps.Rmd)) | TÓM TẮT | Building của OSM dùng được làm dữ liệu phụ cho phân bổ dân cư; ví dụ hướng dẫn cho sai số giảm rõ khi thêm building so với chia theo diện tích | Building của OSM là nguồn đã được dùng trong nghiên cứu, không phải lựa chọn tùy tiện |
| S5 | Herfort et al. (2023), *Nature Communications* ([PMC10326063](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10326063/)); Biljecki (2020), ISPRS Annals ([link](https://isprs-annals.copernicus.org/articles/VI-4-W1-2020/37/2020/)) | TÓM TẮT | Độ đầy đủ building của OSM rất không đều giữa các đô thị; Đông Nam Á, gồm Việt Nam, thay đổi mạnh theo khu vực | **Rủi ro chính** của S2: thiếu building ở phường nào thì trọng số lệch ở phường đó. Phải đo mật độ building theo cụm trước khi tin trọng số |
| S6 | ONS "best-fit" lookup ([data.gov.uk](https://www.data.gov.uk/dataset/output-area-2011-to-parish-2011-to-lad-december-2011-best-fit-lookup-in-ew)) | TÓM TẮT | Gán vùng nhỏ vào vùng lớn bằng **tâm trọng số dân cư**; kèm chỉ số "best-fit %" cho biết bao nhiêu phần trăm dân cư thật sự nằm trong vùng được gán | Mẫu trình bày tốt: mỗi câu trả lời mới → cũ kèm **tỷ lệ phần trăm khớp** (ví dụ 90% công trình của phần giao thuộc phường cũ này), không chỉ một nhãn |
| S7 | Urban Transition Project, mã hóa địa chỉ lịch sử ([brown.edu](https://s4.ad.brown.edu/Projects/UTP/MapsWithoutED.htm)); Pelias interpolation ([design doc](https://pelias.io/milestones/interpolation/design_doc.html)); tổng quan geocoding 2025 ([arXiv:2503.18888](https://arxiv.org/pdf/2503.18888)) | TÓM TẮT | Đặt địa chỉ lịch sử lên trục đường, rồi đối chiếu với ranh giới của năm cần xét; geocoder tìm điểm nhà trước, không có thì nội suy theo dải số nhà; nội suy giả định nhà cách đều nên có sai số | **Hình học của con đường** vẫn có dù đoạn đó không có địa chỉ nào được gắn, nên giải được đúng chỗ A7 bị chặn |
| S8 | Geifman & El-Yaniv (2017), NeurIPS ([arXiv:1705.08500](https://arxiv.org/abs/1705.08500)); SelectiveNet (2019), ICML ([PMLR](https://proceedings.mlr.press/v97/geifman19a)) | TÓM TẮT | Phân loại có từ chối: chọn ngưỡng để đạt mức rủi ro mục tiêu với xác suất cao; đánh giá bằng đường risk–coverage | Khung lý thuyết đúng cho cơ chế từ chối của A2 và A7. Với 23 cụm, bảo đảm thống kê sẽ rất rộng; dùng để chọn và báo cáo, không hứa con số |
| S9 | CHGIS: mô hình dữ liệu thời gian ([PDF](https://chgis.fas.harvard.edu/work/docs/papers/v2_chgis_data_model.pdf)); Great Britain Historical GIS ([link](https://nkos.dublincore.org/2002workshop/GBHGIS.htm)); GeoLOD Nhật Bản ([abstract](https://dh24-abstracts.netlify.app/assets/kitamoto_asanobu_geolod__a_toponym_platform_to_connect_japan)) | TÓM TẮT | Gazetteer lịch sử ghi mỗi lần đổi tên, đổi ranh giới thành một bản ghi riêng, có quan hệ giữa các bản ghi | Cho thiết kế gazetteer và T3 (đồ án tốt nghiệp); không trực tiếp tăng độ chính xác mới → cũ |
| S10 | Công cụ Nhật Bản: Geolonia community geocoder ([GitHub](https://github.com/geolonia/community-geocoder)) và các API chuẩn hóa | TÓM TẮT | Chiều cũ → mới sau sáp nhập thị trấn được hỗ trợ ở vài dịch vụ; chưa thấy công cụ nào làm chiều ngược | Kinh nghiệm quốc tế cũng tập trung vào chiều cũ → mới |
| S11 | `undertheseanlp/address` ([converter.py](https://huggingface.co/undertheseanlp/address/blob/main/src/converter.py), [README](https://huggingface.co/undertheseanlp/address/blob/main/README.md)) | ĐÃ KIỂM (đọc mã) | Chỉ chuyển cũ → mới; 10.602 bản ghi; phường bị chia thì chọn **đích mặc định**; không dùng tên đường hay số nhà; Apache-2.0 | Công cụ mở hiện có **không làm chiều mới → cũ** và đoán im lặng ở phường bị chia. Chính sách `AMBIGUOUS` của đề tài (quyết định 13) là khác biệt có giá trị |
| S12 | Các trang tra cứu sau sáp nhập (VNPost, Long Châu, muaban.net, bài tổng hợp của einvoice) ([einvoice](https://einvoice.vn/tin-tuc/5-cach-tra-cuu-dia-chi-moi-cua-doanh-nghiep-sau-sap-nhap-2025), [Long Châu](https://nhathuoclongchau.com.vn/tra-cuu/dia-chinh-moi)) | TÓM TẮT | Đều tra cũ → mới theo đơn vị hành chính | Không có nguồn tham chiếu nào cho chiều mới → cũ cấp nhà |

Trong repo: `vietnamadminunits` (third_party) có chiều mới → cũ `NOT_SUPPORTED` ([09](09_t2_baseline_results.md)), khớp với S11 và S12.

## 2. Kết luận của research

1. **Không có công cụ hay bài báo nào giải sẵn bài toán "địa chỉ mới cấp nhà → phường cũ"** cho Việt Nam (S10–S12, ĐÃ KIỂM ở S11). Đây là khoảng trống, nên kết quả của đề tài, kể cả kết quả âm, có giá trị đóng góp.
2. **Cách chuẩn trong địa lý dân số là ánh xạ có trọng số, không phải ánh xạ một đáp án** (S1, S2, S6). Câu trả lời đúng cho chiều mới → cũ là phân phối trên các phường cũ ứng viên kèm độ tin. Điều này khớp với chính sách `AMBIGUOUS` và nhãn `SAME_CONDITIONAL` của đặc tả T3.
3. **Trọng số theo building tốt hơn theo diện tích** (S2, S4), nhưng phụ thuộc mức đầy đủ của building OSM, vốn không đều ở Việt Nam (S5).
4. **Bằng chứng hình học của con đường** là nguồn chưa dùng và nhắm đúng giới hạn A7 tìm ra (S7).
5. **Cơ chế từ chối nên báo theo khung selective classification** (S8): đường risk–coverage, ngưỡng chọn ngoài fold, không hứa bảo đảm khi chỉ có 23 cụm.

## 3. Các hướng áp dụng, xếp theo ưu tiên

| Ưu tiên | Hướng | Từ nguồn | Kỳ vọng | Rủi ro | Trạng thái |
|---|---|---|---|---|---|
| 1 | **Hình học đường ∩ đa giác phường cũ**: đường đi qua đúng một phường cũ ứng viên thì trả lời | S7 | Nhắm thẳng 24 lỗi của A2, nơi đáp án không có trong chỉ mục (SUY LUẬN) | Đa giác phường cũ chỉ dựng được 1.864/2.343 quan hệ, chưa đo độ phủ cho Data 07; đường dài đi qua nhiều phường | **Đang thử** trong A8 (GEOM, INDEX+GEOM) |
| 2 | **Crosswalk theo số building** thay luật "chọn đích chính" khi không có tên đường | S1, S2, S4 | Thay đoán theo thứ tự bằng xác suất có căn cứ; cho đường risk–coverage tốt hơn | Thiếu building (S5); đa giác và nhãn cùng nguồn OSM | **Đang thử** trong A8 (XWALK-SCORE, XWALK-ARGMAX) |
| 3 | **Báo "best-fit %"** cho mỗi câu trả lời, theo kiểu ONS | S6 | Người dùng thấy ngay mức tin, ví dụ "phường cũ X, 92% công trình của phần giao" | Chỉ là cách trình bày, không tăng độ chính xác | Đề xuất cho demo và chương báo cáo |
| 4 | **Nội suy dải số nhà dọc trục đường**, kết hợp hình học | S7 | Phân định khi đường đi qua ≥ 2 phường cũ | A7 cho thấy dải số nhà trong chỉ mục bắt được tối đa 9/24 lỗi; cần hướng số nhà của đường, OSM không có sẵn | Để sau A8; chỉ làm nếu GEOM để lại nhiều trường hợp "đường đi qua ≥ 2 phường" |
| 5 | **Kiểm tra độ đầy đủ building theo cụm** trước khi tin trọng số | S5 | Biết cụm nào trọng số đáng tin | Không có số chuẩn cho Hà Nội, TP.HCM (S5 không nêu riêng) | Nên thêm vào A8 hoặc gói sau |
| 6 | **Khung selective classification** cho mọi cơ chế từ chối T1, T2 | S8 | Thống nhất cách chọn ngưỡng và báo cáo; AURC | 23 cụm nên CI rộng | Đã áp một phần trong A7; đưa vào chương phương pháp |
| 7 | **Mô hình gazetteer theo sự kiện** (mỗi thay đổi một bản ghi) | S9 | Nền cho T3 và gazetteer `s3_v3` | Công sức chuẩn hóa | Đồ án tốt nghiệp |

**Liên hệ với T1 (câu hỏi của chủ dự án ngày 03/11):** hướng 1 cũng giải ca "phường A mới giữ tên phường cũ a, nhưng đường e nằm ở phường cũ b". Nếu hình học hoặc chỉ mục cho thấy đường e không đi qua phường cũ a, thì chuỗi "đường e, Phường A, Quận X" không thể là địa chỉ cũ của a, nên là `Lai` và phường cũ là b. Nên kiểm thêm việc này sau khi A8 có kết quả (SUY LUẬN).

## 4. Giới hạn của research này

- Phần lớn nguồn chỉ đọc qua tóm tắt của công cụ tìm kiếm; chỉ S2 và S11 được mở và đọc trực tiếp.
- Không tìm thấy nghiên cứu nào đo riêng độ đầy đủ building OSM của Hà Nội hay TP.HCM.
- Không tìm thấy nguồn nào về chính sách ánh xạ mới → cũ cấp nhà của cơ quan nhà nước Việt Nam.
- Các hướng 1 và 2 chỉ kiểm được trên Data 07, vốn lấy từ OSM; muốn có kết luận ngoài OSM cần địa chỉ thật có nhãn phường cũ độc lập, ví dụ từ track TB729/TB243 nếu văn bản ghi cả địa chỉ cũ và mới.
