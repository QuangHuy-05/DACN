# Nhiệm vụ research để cải thiện kết quả

Mỗi nhiệm vụ giao cho một phiên agent riêng: dán **Khối chung** + đúng **một** khối R. Thứ tự theo ưu tiên. Đây là việc tìm hiểu, không phải thu dữ liệu.

## Khối chung (dán vào đầu mọi prompt)

```text
Bạn nghiên cứu cho đồ án chuẩn hóa và phân giải địa chỉ tiếng Việt qua cải cách hành chính 2025, repository D:\DACN.
Đọc trước: AGENTS.md; docs/sprints/sprint_04/34_sprint4_summary_for_slides.md; docs/sprints/sprint_04/24_owner_decisions_20261015.md.

Ràng buộc:
1. Chỉ tìm hiểu và đánh giá. KHÔNG tải dataset, KHÔNG crawl, KHÔNG tạo tài khoản, KHÔNG gửi yêu cầu hay tin nhắn cho ai, KHÔNG đưa dữ liệu vào repo, KHÔNG sửa mã.
2. Chỉ tạo đúng một file báo cáo trong docs/sprints/sprint_04/research/ theo tên ở khối nhiệm vụ. Không commit, không push.
3. Không ghi địa chỉ cá nhân hay số điện thoại vào báo cáo; ví dụ địa chỉ lấy từ nguồn công khai của cơ quan, doanh nghiệp, chỉ trích ngắn, repo đang công khai.
4. Mỗi nguồn dữ liệu phải có: URL, đơn vị công bố, ngày, định dạng, cỡ ước lượng (ghi rõ đã đo hay ước lượng), giấy phép hoặc điều khoản sử dụng trích được từ chính nguồn (không suy đoán),
   có chứa dữ liệu cá nhân không, độ tin cậy, công sức khai thác, và trả lời trực tiếp: dùng được cho đồ án nội bộ trường không.
5. Mỗi kỹ thuật phải có: bài báo hoặc tài liệu gốc (tác giả, năm, nơi công bố, link), ý tưởng một đoạn, điều kiện áp dụng, cách áp vào đồ án (mã nguồn nào, dữ liệu nào), rủi ro, công sức.
   Không trích dài; tối đa một câu trích dưới 15 từ cho mỗi nguồn, còn lại diễn giải.
6. Phân biệt rõ: ĐÃ KIỂM (đọc tận nguồn), SUY LUẬN, KHÔNG TÌM THẤY. Không có nguồn thì ghi không tìm thấy, không bịa link hay số liệu.
7. Cuối báo cáo: bảng xếp hạng đề xuất, ba việc nên làm trước, điều cần chủ dự án duyệt.
Báo cáo bằng tiếng Việt, ngắn gọn, có link.
```

---

## Ưu tiên cao: thiếu dữ liệu đang làm kết quả thấp

### R1. Nguồn địa chỉ `Lai` do người viết

```text
VẤN ĐỀ: mọi mẫu địa chỉ lai hiện do một bộ sinh tạo; luật tốt trên chúng nhưng sai trên địa chỉ thật (báo cáo 31). Cần địa chỉ thật viết trộn hệ cũ và mới, ví dụ phường mới kèm quận cũ.
TÌM: nguồn công khai sau 01/07/2025 của cơ quan, doanh nghiệp, trường học, bệnh viện, ngân hàng, chi nhánh, bưu chính, tin tuyển dụng công ty, thông báo đổi địa chỉ trụ sở; dữ liệu đăng ký kinh doanh công khai nếu có.
ĐÁNH GIÁ: nguồn nào có khả năng chứa địa chỉ lai tự nhiên; ước lượng tỷ lệ bằng cách đọc vài trang mẫu; cách nhận biết mà không ghép footer với địa chỉ cũ (cấm theo protocol §4); quyền sử dụng.
BÁO CÁO: docs/sprints/sprint_04/research/R1_real_hybrid_addresses.md
```

### R2. Bảng phân định phường, xã bị tách

```text
VẤN ĐỀ: với phường bị chia cho nhiều đơn vị mới, bảng sáp nhập không cho biết phần nào về đâu; T2 sai 21/21 cặp "một phần" (báo cáo 09).
TÌM: nghị quyết của Ủy ban Thường vụ Quốc hội về sắp xếp đơn vị cấp xã 2025 theo tỉnh, đề án của tỉnh, phụ lục, bản đồ kèm theo; có nêu thôn, tổ dân phố, khu phố, đoạn đường, ranh giới hay chỉ nêu diện tích và dân số; bắt đầu với Hà Nội, TP.HCM, Bắc Ninh.
ĐÁNH GIÁ: tỉnh nào có mức chi tiết dưới cấp xã; định dạng (PDF ảnh, văn bản); tỷ lệ cạnh M-N có thể phân định; lược đồ bảng đề xuất (đơn vị cũ, đơn vị mới, thành phần dưới xã, nguồn, trang); công sức trích tay.
Đối chiếu bảng data/reference/administrative_units/vietnam-sap-nhap-phuong-xa.csv (chỉ đọc, KHÔNG mở bằng Excel).
BÁO CÁO: docs/sprints/sprint_04/research/R2_split_ward_delimitation.md
```

### R3. Dữ liệu ranh giới và tọa độ

```text
VẤN ĐỀ: T2 và T3 chỉ dựa trên tên; không có hình học để xác định địa chỉ thuộc phần nào của phường bị tách.
TÌM: ranh giới cấp xã Việt Nam trước và sau 01/07/2025: GADM, geoBoundaries, OCHA HDX, OSM admin_level, cổng dữ liệu quốc gia, GSO, các repo mở; geocoder mở dùng được cho tiếng Việt.
ĐÁNH GIÁ: có bản trước 2025 và sau 2025 không, độ phân giải, ngày cập nhật, giấy phép; OSM có đủ tọa độ cho địa chỉ Data 07 không (đọc data/processed/benchmark/07_bidirectional_pairs_verified.csv, chỉ đọc); phương án point-in-polygon và sai số biên.
BÁO CÁO: docs/sprints/sprint_04/research/R3_boundaries_geocoding.md
```

### R4. Dữ liệu địa chỉ có nhãn hiếm và benchmark tiếng Việt có sẵn

```text
VẤN ĐỀ: ToaNha/CanHo, MocDinhVi, HuongDi, GhiChu có support 0 trên test, H4 không kết luận được.
TÌM: (a) trang công khai có địa chỉ kèm tòa nhà, tầng, phòng, mốc, chỉ dẫn đường đi: đại học, bệnh viện, cơ quan, trung tâm thương mại; (b) bộ dữ liệu địa chỉ tiếng Việt đã có nhãn: VLSP, Shopee Code League, GitHub, Hugging Face, Kaggle, các bài báo NER địa chỉ tiếng Việt.
ĐÁNH GIÁ: có nhãn nào ánh xạ được sang 11 nhãn của đồ án; giấy phép; có thể dùng làm tập kiểm tra ngoài không.
BÁO CÁO: docs/sprints/sprint_04/research/R4_rare_labels_and_datasets.md
```

---

## Ưu tiên cao: kỹ thuật cải thiện

### R5. Tăng độ bền của mô hình tách địa chỉ

```text
VẤN ĐỀ: đảo thứ tự làm F1 neural giảm 0,38–0,46, bỏ phẩy 0,24–0,26, hạ chữ 0,06 (báo cáo 32).
TÌM: kỹ thuật tăng dữ liệu cho sequence labeling và address parsing: hoán đổi trường, bỏ dấu câu, đổi hoa thường, bỏ dấu tiếng Việt, mixup, consistency training; kết quả đã công bố ở libpostal, Deepparse, AddressBERT, NER tiếng Việt; việc khôi phục dấu câu trước khi tách.
ĐÁNH GIÁ: kỹ thuật nào khả thi trên CPU với 240 mẫu train; mức tăng đã công bố; cách kiểm không làm giảm F1 trên chuỗi chuẩn; đề xuất thiết kế thí nghiệm chọn trên dev, không chọn bằng test Sprint 3.
BÁO CÁO: docs/sprints/sprint_04/research/R5_robust_address_parsing.md
```

### R6. Dự đoán có từ chối và hiệu chỉnh

```text
VẤN ĐỀ: T2 mới→cũ cần biết khi nào nên từ chối (24 lỗi im lặng ở độ phủ 43%, báo cáo 33); đầu T1 của mô hình đề xuất phụ thuộc ngưỡng cố định.
TÌM: selective prediction, risk-coverage, conformal prediction, calibration (temperature scaling), xử lý trên ít cụm; ứng dụng trong entity linking, geocoding.
ĐÁNH GIÁ: phương pháp nào áp được khi chỉ có 23 cụm; cách chọn ngưỡng không khớp quá mức; cách báo cáo đúng chuẩn học thuật; có bảo đảm thống kê gì.
BÁO CÁO: docs/sprints/sprint_04/research/R6_selective_prediction.md
```

---

## Ưu tiên trung bình

### R7. Dữ liệu OSM mới và dữ liệu cho E2, T2 loại A, C

```text
VẤN ĐỀ: E2 cần đơn vị cũ có ≥ 2 đích quan sát; T2 không có dòng quan sát cho loại A, C (báo cáo 19, 23).
TÌM: bản OSM Việt Nam mới nhất, mức độ cập nhật địa chỉ theo hệ mới, số thẻ addr:* đã đổi sau 07/2025; thẻ addr:hamlet, addr:subdistrict; nguồn cặp địa chỉ cũ–mới công khai khác; tốc độ tăng theo tháng.
ĐÁNH GIÁ: tải lại OSM sau bao lâu thì đủ dữ liệu; điều kiện ODbL; không crawl, chỉ đọc thống kê công khai.
BÁO CÁO: docs/sprints/sprint_04/research/R7_osm_updates.md
```

### R8. Phân giải thực thể theo thời gian và thay đổi địa giới

```text
VẤN ĐỀ: phục vụ đặc tả T3 và chương tổng quan.
TÌM: gazetteer lịch sử, temporal entity resolution, liên kết địa danh qua thay đổi hành chính; kinh nghiệm cải cách hành chính ở các nước (Nhật Bản sáp nhập thời Heisei, Hàn Quốc, Pháp, Đức, Trung Quốc); hệ thống mã bưu chính, Master Address File.
ĐÁNH GIÁ: mô hình dữ liệu khoảng hiệu lực; cách họ xử lý tách/nhập một phần; metric đánh giá; điều gì áp dụng được cho ĐATN.
BÁO CÁO: docs/sprints/sprint_04/research/R8_temporal_gazetteers.md
```

### R9. Chênh lệch dữ liệu tổng hợp và dữ liệu thật

```text
VẤN ĐỀ: luật và mô hình tốt trên dữ liệu sinh nhưng kém trên dữ liệu thật (báo cáo 31, 12).
TÌM: phương pháp sinh địa chỉ thực tế hơn (mô hình lỗi người viết, học từ corpus), weak supervision, domain adaptation, cách kiểm mức chân thực của dữ liệu tổng hợp; cách phân lớp ít mẫu cho lớp hiếm.
ĐÁNH GIÁ: có giúp được lớp `Lai` khi chỉ có vài chục mẫu thật không; thiết kế kiểm tra tránh tự lừa.
BÁO CÁO: docs/sprints/sprint_04/research/R9_synthetic_to_real.md
```

### R10. Baseline và thư viện tương đương

```text
VẤN ĐỀ: Deepparse không huấn luyện chỉ đạt F1 khoảng 0,30; cần biết baseline nào đáng thử.
TÌM: thư viện địa chỉ Việt Nam: vietnamadminunits, vietnam-provinces, underthesea, VnCoreNLP, các mô hình NER tiếng Việt mới, PhoBERT v2, ViSoBERT, ViT5; cách fine-tune Deepparse với tag tùy biến; dữ liệu bản cập nhật sau 07/2025.
ĐÁNH GIÁ: giấy phép, độ mới theo cải cách 2025, chi phí chạy trên CPU; có nên làm DP-FT-FT không.
BÁO CÁO: docs/sprints/sprint_04/research/R10_baselines_libraries.md
```

---

## Ưu tiên thấp

### R11. Bản gốc Phụ lục II Thông báo 243/TB-UBND

```text
VẤN ĐỀ: bản PDF đang có thiếu 6 xã cũ Bà Rịa-Vũng Tàu; chưa tìm thấy bản gốc trên cổng chính thức.
TÌM: cổng UBND TP.HCM, cơ sở dữ liệu văn bản, trang các sở; chỉ ghi URL và ngày, KHÔNG tải.
BÁO CÁO: docs/sprints/sprint_04/research/R11_tb243_original.md
```

### R12. Chuẩn báo cáo độ ổn định người gán

```text
VẤN ĐỀ: chỉ một người gán, IAA không đo được; cần cách diễn giải chỉ số intra-annotator.
TÌM: tiêu chuẩn báo cáo intra-rater cho span annotation, Kappa cho NER, khuyến nghị về cỡ mẫu và khoảng cách thời gian; cách trình bày giới hạn khi chỉ có một người gán.
BÁO CÁO: docs/sprints/sprint_04/research/R12_intra_annotator_reporting.md
```
