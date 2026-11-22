# 11. Khảo sát công cụ hiện có cho chuyển đổi địa chỉ sau sắp xếp 01/07/2025

Ngày khảo sát: 21/11/2026. Quy ước nguồn:
- [F] đã mở trang và kiểm nội dung tận nơi (qua WebFetch).
- [S] chỉ thấy trong kết quả tìm kiếm, chưa mở được hoặc trang không tải được.

Lưu ý phương pháp. Công cụ đóng (web, API trả phí) chỉ kiểm được qua tài liệu công khai, chưa chạy thử. Cột "đa đích" và "đánh giá" ghi đúng những gì trang nói. Chỗ trang không nói được ghi "không nêu", không suy đoán.

## 1. Bảng công cụ

| # | Tên / đơn vị | URL | Loại | Chiều | Cấp độ | Đa đích | Tách địa chỉ tự do | Nhận biết hệ cũ/mới/lai | Đánh giá công bố | Giấy phép / phí | Nguồn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Công cụ chuyển đổi địa chỉ, Bưu điện Việt Nam (VNPost) | https://diachi.vnpost.vn (qua bài viettimes) | Web, app My Vietnam Post, Excel, API | Cả hai (bài nêu hai chiều) | Chọn tỉnh/huyện/xã từ danh sách; trả mã bưu chính | Bài không nêu | Không (chọn từ danh sách) | Không nêu | Không có tỷ lệ chính xác. Chỉ nêu CSDL hơn 23 triệu địa chỉ | Không nêu phí | Bài [F] https://viettimes.vn/cach-de-dang-de-tim-xac-dinh-don-vi-hanh-chinh-moi-tu-dia-chi-cu-post187150.html ; trang gốc [S] (chỉ lấy được tiêu đề) |
| 2 | Bản đồ tra cứu đơn vị hành chính, sapnhap.bando.com.vn (NXB Tài nguyên - Môi trường và Bản đồ VN, Bộ Nông nghiệp và Môi trường) | https://sapnhap.bando.com.vn/ | Web bản đồ | Không rõ trên trang đã tải | Danh mục đơn vị và bản đồ cấp xã mới | Không nêu | Không | Không | Không | Phi thương mại (theo trang) | [F] (trang vẫn đang tải, chức năng tra cứu cũ/mới không thấy được) |
| 3 | VietMap Migrate Address API v3 (VietMap) | https://maps.vietmap.vn/docs/migrate-address/migrate-address-docs/ | API | Cả hai: `migrate_type=1` cũ→mới, `=2` mới→cũ | Có tách số nhà + đường (`name`) và đơn vị hành chính (`boundaries`). Một địa chỉ mỗi lần gọi | Trả một kết quả, không thấy cơ chế liệt kê ứng viên. Mới→cũ bắt buộc `focus` (toạ độ gần) | Có (nhận văn bản tự do) | Nhận cả định dạng cũ và mới | Không có số đo | Cần khoá API, giá không có trong trang | [F] ; trang tổng quan https://maps.vietmap.vn/docs/migrate-address/migrate-address/ [F] |
| 4 | VietMap công cụ chuyển đổi web/Excel (VietMap) | bài giới thiệu: https://viblo.asia/p/chuyen-doi-dia-chi-hanh-chinh-co-san-qua-dinh-dang-moi-sau-17-thach-thuc-va-giai-phap-AoJe8wlp41j | Web | Cũ→mới (bài mô tả) | Văn bản tự do, nhập càng chi tiết càng chính xác | Bài không đề cập tách phường | Có | Không nêu | Không có số đo | Miễn phí dưới 10.000 địa chỉ, không đăng nhập (theo bài); bộ danh mục đơn vị JSON/CSV trên GitHub | [F] (bài trên Viblo; bản thân công cụ chưa mở) |
| 5 | TrackAsia Address Convert API v2 (TrackAsia) | https://docs.track-asia.com/api-integration/convert/v2/ | API | Cả hai: `old_to_new`, `new_to_old` | Ví dụ có số nhà, tên đường. Tham số `latlng` tuỳ chọn "để chính xác hơn" | Trả mảng `results`; trang không nói khi nào có nhiều phần tử, không có điểm tin cậy | Có (tham số `text`) | Không nêu | Chỉ một ca doanh nghiệp ẩn danh: đơn giao sai "gần bằng không" | Dùng thử với `public_key`; giá theo liên hệ | [F] ; bài giới thiệu https://track-asia.com/en/news/news/trackasia-address-convert-api-a-practical-solution-for-the-administrative-transition-era [F] |
| 6 | Giao Hàng Nhanh: đơn hàng với địa chỉ mới (GHN) | https://ghn.vn/blogs/tin-tuc-ghn/giaohangnhanh-huong-dan-khach-hang-tao-don-hang-khi-ap-dung-don-vi-hanh-chinh-moi-vao-dia-chi-lay-giao-tra | Web, app, API đặt đơn | Hỗ trợ song song hai hệ; không phải công cụ tra cứu độc lập | Tỉnh→xã (mới), tỉnh→huyện→xã (cũ) | Bài không nêu cách xử lý phường tách | Excel: tự nhận diện; đơn lẻ: người dùng bật/tắt chế độ địa chỉ mới | Excel tự nhận diện cũ/mới; API cần khai báo bằng một trường mới | Không | Chỉ dùng khi là khách hàng GHN | [F] |
| 7 | `vietnamadminunits` (tranngocminhhieu) | https://github.com/tranngocminhhieu/vietnamadminunits | Thư viện Python + bộ dữ liệu | Cũ→mới (README không mô tả chiều ngược). Có `parse_address` cho cả hai hệ (`FROM_2025`, `LEGACY`) | Cấp xã. Có giữ đường nếu đủ dấu phẩy. Nếu có số nhà/đường, dùng geopy lấy toạ độ rồi khớp đa giác xã mới (theo CHALLENGES.md) | Chọn một đích mặc định `isDefaultNewWard` (đa giác chứa điểm, không thì gần nhất). Không liệt kê tập ứng viên | Có, khớp từ khoá, giả định thứ tự "đường, xã, huyện, tỉnh" | Có hai chế độ parse, không có nhãn "lai" | Không có số đo | MIT | [F] README + https://github.com/tranngocminhhieu/vietnamadminunits/blob/main/CHALLENGES.md [F] |
| 8 | `underthesea.convert_address` / HF `undertheseanlp/address` (Underthesea) | https://huggingface.co/undertheseanlp/address/blob/main/README.md ; https://undertheseanlp.github.io/underthesea/docs/api/convert-address | Thư viện Python + `mapping.json` 10.602 bản ghi | Chỉ cũ→mới | Tỉnh và xã (huyện bị bỏ) | 1.033 bản ghi loại "divided": chọn một xã mặc định. README tự ghi cần geocoding để chọn đúng, thuộc "cải tiến sau" | Có (tách theo dấu phẩy từ phải sang trái, mở rộng viết tắt) | Không | Chỉ 13 unit test, không có số đo độ chính xác | README ghi Apache-2.0; dữ liệu lấy từ `vietnamadminunits` v1.0.4 (MIT). Trang tài liệu API không nêu giấy phép | [F] |
| 9 | `vietnamadminunits-update` (fork), `onflow-location-platform`, `vietnam-address-converter` (PyPI) | https://pypi.org/project/vietnamadminunits-update/ ; https://pypi.org/project/onflow-location-platform/ ; https://pypi.org/project/vietnam-address-converter/ | Thư viện Python | Theo mô tả tìm kiếm: bản fork có `convert_address_to_old`; `onflow-location-platform` có `convert_address_new_to_old` | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | [S] cả ba. Trang PyPI không tải được qua công cụ, nên toàn bộ ô "chưa kiểm". Cần mở thủ công trước khi trích dẫn |
| 10 | `vietnamese-provinces-database` (ThangLeQuoc) | https://github.com/ThangLeQuoc/vietnamese-provinces-database/releases | Bộ dữ liệu (SQL, JSON, GeoJSON…) | Không phải công cụ chuyển đổi. Danh mục 34 tỉnh, 3.321 xã, ghi thay đổi theo từng bản phát hành | Cấp xã | Không áp dụng | Không | Không | Không | Trang không nêu giấy phép | [F] |
| 11 | `qox/vn-address-normalizer` (Hugging Face) | https://huggingface.co/qox/vn-address-normalizer | Mô hình seq2seq ký tự (khoảng 6,6 triệu tham số theo metadata) | Chuẩn hoá về dạng chính tắc sau 2025 (tương đương cũ→mới) | Gợi ý tỉnh/xã (`province`, `ward_hint`); bản độc lập không dùng luật FST | Không nêu. Từ chối phường đánh số ("Phường 14") và trả rỗng. Có trường `valid`, `confidence` | Có (chuỗi thô, có hoặc không dấu) | Không | Chỉ ghi "phủ 79,3% biến thể"; tự nhận không đầy đủ. Số liệu nội bộ chưa rõ tập đánh giá | MIT | [F] |
| 12 | `open-thienhang-com/viet-address-v2` (Hugging Face) | https://huggingface.co/open-thienhang-com/viet-address-v2 | Mô hình PhoBERT token classification (21 nhãn BIO) | Không áp dụng (chỉ tách) | Tách số nhà, đường, phường, huyện, tỉnh… | Không áp dụng | Có | Không nêu | Macro F1 0,766 (thẻ mô hình tự mâu thuẫn ở vài mục) | Apache-2.0 | [F] |
| 13 | `erax-ai/EraX-GEO-V1.5-Spectrum` (EraX) | https://huggingface.co/erax-ai/EraX-GEO-V1.5-Spectrum | LLM 8B tinh chỉnh từ Llama-3.1 | Làm sạch địa chỉ bẩn; prompt dùng danh sách 63 tỉnh, không xử lý hệ 2025 theo thẻ | Chuỗi chuẩn + bản dịch tiếng Anh | Không nêu | Có | Không nêu | Không số đo (chỉ nêu hạn chế) | Llama 3.1, tải có điều kiện | [F] |
| 14 | libpostal (openvenues) | https://github.com/openvenues/libpostal | Thư viện C, ràng buộc nhiều ngôn ngữ | Không áp dụng | Tách địa chỉ toàn cầu | Không áp dụng | Có | Không | 99,45% toàn chuỗi (dữ liệu giữ lại, không riêng Việt Nam). README không liệt kê tiếng Việt rõ ràng | MIT | [F] |
| 15 | Google Maps (Google) | https://news.laodong.vn/cong-nghe/google-maps-tung-buoc-hoan-tat-cap-nhat-dia-gioi-sau-sap-nhap-1674122.ldo (tin) | Ứng dụng bản đồ, Geocoding API | Hiển thị theo đơn vị mới; bản đồ hiện cả tên cũ (theo tin) | Cấp xã | Không nêu | Geocoding có | Không nêu | Không | Trả phí theo API | [S] (tin báo chí trong kết quả tìm kiếm: đầu 2026 vẫn tên cũ, 24/3 mới hiện ranh giới xã mới) |
| 16 | Vietmap Live (VietMap) | https://vnexpress.net/vietmap-live-cap-nhat-ban-do-hanh-chinh-moi-4913420.html | App dẫn đường | Hiển thị trước/sau sáp nhập, chuyển được giữa hai bản đồ | Cấp xã | Không nêu | Không nêu | Không | Chỉ lời hãng "đầy đủ, chính xác" | Miễn phí cho người dùng cuối (không kiểm) | [F] (bài 15/07/2025) |

Các hạng mục tìm nhưng không tìm thấy công cụ chuyển đổi: Goong, Map4D, J&T, Viettel Post, GHTK. GHTK chỉ có blog tĩnh liệt kê xã phường cũ/mới và bưu cục [S] (https://ghtk.vn/blog/ha-noi-sau-sap-nhap/). Viettel Post chỉ có API theo dõi vận đơn của bên thứ ba [S]. Tổng cục Thuế có trang tra cứu mã số thuế (tracuunnt.gdt.gov.vn) mà một bài của Thư viện Pháp luật nhắc tới [S]; chưa kiểm xem có chuyển đổi địa chỉ không. Mã bưu chính mới theo Quyết định 2334/QĐ-BKHCN, tra tại mabuuchinh.vn hoặc postcode.vnpost.vn [S] (https://viettelstore.vn/tin-tuc/tra-cuu-ma-buu-chinh). Các trang cộng đồng và báo (thuvienphapluat, thuviennhadat, muaban, chogia, fptshop, nhathuoclongchau) có trang "tra cứu địa chỉ mới" [S]; không kiểm cách xử lý đa đích. Thư viện Pháp luật có bài lẫn tên tỉnh sai trong kết quả tìm kiếm (trang Bình Phước nói về Đồng Nai, Bình Định nói về Gia Lai) [S], nên không dùng làm nguồn dữ liệu.

## 2. Nhận xét chung

Làm tốt:
- Có sẵn bảng ánh xạ cấp xã cũ↔mới, tên đã chuẩn hoá và mã bưu chính (VNPost, VietMap, GHN, vietnamadminunits, underthesea).
- Phục vụ nhanh: API, Excel hàng loạt, ứng dụng, chọn danh sách đổ xuống, tích hợp vào đặt đơn (VNPost, VietMap, TrackAsia, GHN).
- Cập nhật nhanh theo nghị quyết (vietnamese-provinces-database có bản phát hành sau mỗi đợt).
- Vài công cụ đã nghĩ tới bài toán tách phường: vietnamadminunits dùng geopy + đa giác (theo CHALLENGES.md); TrackAsia và VietMap cho nhận toạ độ gợi ý.

Chưa làm hoặc chưa công bố:
- Chiều mới→cũ ở mức dưới phường. Chỉ VietMap (bắt buộc `focus`), TrackAsia (`latlng` tuỳ chọn) và VNPost (theo bài) nêu có chiều này. Không trang nào mô tả mới→cũ khi một phường mới gộp nhiều phường cũ. Đây là điều tài liệu chưa nói, chưa phải bằng chứng là công cụ không làm.
- Đa đích. Nơi có nói thì chọn một đích mặc định (vietnamadminunits `isDefaultNewWard`, underthesea `is_default`). Không công cụ nào trả tập 2–3 ứng viên có kèm lý do, hay từ chối. underthesea tự ghi chọn đúng cần geocoding và chưa làm.
- Lỗi im lặng. Không thấy công cụ nào nêu tỷ lệ trả sai không cảnh báo. Mô hình qox có `valid`/`confidence`, và từ chối khi chưa chắc; nhưng không có số đo tương ứng.
- Đánh giá công khai. Chỉ thấy: 13 unit test (underthesea), "phủ 79,3%" (qox), macro F1 0,766 (viet-address-v2), một ca doanh nghiệp ẩn danh (TrackAsia). Không có tập kiểm tra độc lập và không có độ chính xác theo từng loại ánh xạ.
- Địa chỉ nhiễu và tự do. vietnamadminunits và underthesea giả định thứ tự và dấu phẩy chuẩn; underthesea ghi chưa hỗ trợ chuỗi hoàn toàn không dấu. qox và EraX nhắm tới chuỗi bẩn nhưng không có đánh giá kèm.
- Nhận biết hệ cũ/mới/lai. Không công cụ nào có nhãn "lai". VietMap nhận cả hai hệ, vietnamadminunits có hai chế độ parse, GHN nhận diện theo Excel. Đều là điều kiện đầu vào, chưa phải phân loại có đo.
- Dữ liệu nguồn tin cậy. vietnamadminunits làm giàu toạ độ xã cũ bằng Google Geocoding (CHALLENGES.md [F]), nên độ chính xác ranh giới phụ thuộc nguồn đó. Cần thận trọng khi so sánh số.

## 3. Điểm khác biệt của ĐACN, và chỗ công cụ hiện có hơn

Khác biệt (dựa trên số đo của đồ án):
- Đo thật chiều mới→cũ ở mức dưới phường, trên tập ngoài có đáp án độc lập. Câu đơn đúng khoảng 0,90 với độ phủ khoảng 55–57%. Luật mặc định chỉ đúng 0,077. Số 0,077 so với 0,90 cho thấy "chọn đích mặc định" của các thư viện (mục 2) rất dễ sai ở chiều này, nhưng chưa chạy các thư viện đó trên tập của đồ án nên chưa so được trực tiếp.
- Hệ có ba kiểu trả lời: một phường, tập 2–3 phường, từ chối. Từ chối và tập ứng viên là điều không công cụ nào trong bảng mô tả.
- Báo cáo lỗi im lặng và độ phủ, không chỉ độ chính xác.
- Dùng bằng chứng truy xuất được: chỉ mục địa chỉ OSM, hình học đường giao đa giác phường cũ, tên đơn vị cũ trong chuỗi.
- Có T0 (11 nhãn), T1 (cũ/mới/lai) đo được, có đặc tả T3.

Chỗ công cụ hiện có hơn đồ án (trung thực):
- Độ phủ và tốc độ: VNPost, VietMap, TrackAsia trả kết quả cho mọi địa chỉ; đồ án chỉ trả lời được khoảng 55–57%, phần còn lại từ chối.
- Chiều cũ→mới ở cấp xã: đã là bảng tra phủ toàn quốc (ví dụ 10.602 bản ghi của underthesea). Đồ án tập trung mới→cũ.
- Giao diện, Excel hàng loạt, API sản phẩm, app. Đồ án mới có demo dòng lệnh.
- Dữ liệu: VNPost nêu CSDL hơn 23 triệu địa chỉ; Google và VietMap có chỉ mục địa điểm rộng hơn chỉ mục OSM của đồ án. Với VietMap, tác giả không biết cơ chế bên trong, nên chưa thể nói họ kém hơn ở mức dưới phường.
- Cập nhật nghị quyết: các bộ dữ liệu cộng đồng cập nhật liên tục, còn gazetteer của đồ án đóng băng theo từng bản.
- Tách địa chỉ T0: PhoBERT-CRF của đồ án (F1 0,984 trên test) cao hơn macro F1 0,766 của mô hình cộng đồng, nhưng tập test khác nhau nên không so trực tiếp được.

Chưa chạy các công cụ trên cùng tập kiểm tra. Đây là hạn chế lớn của khảo sát này.

## 4. Hướng ĐATN

Đối chiếu đề cương mục 6 (cột ĐATN) và kế hoạch mục 4 của `10_project_review_and_improvement_plan.md`:

| Hạng mục | Đề cương, ĐATN | Kế hoạch 10, mục 4 | Khác công cụ hiện có |
|---|---|---|---|
| T0 | Mô hình đề xuất hai adapter; mở rộng quy mô, thêm tập ngoài miền | Mốc LLM cho T0 (C3) chỉ làm so sánh | Thư viện hiện có tách theo dấu phẩy, mô hình cộng đồng thiếu đánh giá. ĐATN có số đo F1 theo nhãn trên tập đã khoá |
| T1 | Tinh chỉnh, phân loại ở cấp trường | A4 làm sạch nhãn Lai | Không công cụ nào có nhãn lai; ĐATN đo được lớp này |
| T2 mới→cũ | Mô hình phân giải dùng ngữ cảnh; tầng 2 LLM + RAG + chuỗi geocoder | A2 tập trả lời có đảm bảo (conformal, cận Clopper–Pearson); B1 crosswalk topo với đa giác xã mới; B2 mật độ toà nhà; B3 QĐ 612 và nguồn tỉnh; C2 tập ngoài đủ công suất cho tuyên bố "không kém hơn" | Công cụ hiện có trả một đích mặc định. ĐATN hướng tới tập ứng viên có đảm bảo xác suất, từ chối khi chưa đủ bằng chứng, và đo trên tập ngoài |
| T3 | Hiện thực đầy đủ | A5 T3 bản luật làm baseline | Không công cụ nào trong khảo sát có đối sánh hai địa chỉ qua mốc thời gian. Sprint 5 10d ghi chưa có bộ cặp địa chỉ theo thời gian |
| Hệ thống | API FastAPI/Docker | Chưa có mục riêng | Thu hẹp khoảng cách về giao diện/API với VietMap, TrackAsia, VNPost. Chỉ khác ở trả lời có tập ứng viên và lý do |
| Tầng 2 LLM | LLM + RAG + chuỗi geocoder | C3 | EraX là LLM làm sạch địa chỉ, không có RAG hay số đo. ĐATN gắn LLM sau tầng 1 có gazetteer và geocoder, đo lại trên cùng tập |

Điểm nên làm đối với ĐATN, rút từ khảo sát:
1. Chạy thử TrackAsia (`new_to_old`) và VietMap (`migrate_type=2`) bằng khoá dùng thử trên tập ngoài đã dùng xong, ghi rõ coi như phát triển. Tập đã chấm một lần không được dùng làm tập kiểm tra mới. Cần xin phép chủ dự án trước. Nếu được, đây là so sánh công khai hiếm hoi.
2. Chạy `vietnamadminunits` và underthesea (cũ→mới) trên tập T2 chiều cũ→mới để đối chiếu với bảng tra của đồ án. Cài thư viện mới cần xin phép riêng.
3. Mở thủ công các mục [S] (PyPI fork, `onflow-location-platform`, diachi.vnpost.vn, tracuunnt, mabuuchinh.vn) trước khi trích dẫn vào báo cáo.
4. Không tuyên bố "hơn" công cụ thương mại khi chưa chạy cùng tập. Chỉ nên tuyên bố những gì tài liệu của họ không nêu (đa đích, từ chối, lỗi im lặng, đánh giá).
