# 47. Research và kế hoạch cải thiện T2 mới → cũ sau A13, A14

**Ngày:** 04/11/2026. **Người làm:** phiên review sau gói A13 ([45](45_t2_hn_axis_results.md)) và A14 ([46](46_t2_tb729_external_results.md)). **Mức kiểm** như research [43](43_research_t2_new_to_old.md): ĐÃ KIỂM (đã mở nguồn), TÓM TẮT (chỉ đọc tóm tắt của công cụ tìm kiếm), SUY LUẬN (nhận định của phiên này). Tài liệu này chỉ là đề xuất, chưa chạy gói nào. Mọi việc tải nguồn mới cần chủ dự án cho phép.

## 1. Chẩn đoán: vì sao kết quả A14 yếu

| # | Vấn đề | Số đo | Nguồn |
|---|---|---|---|
| D1 | Rất ít dòng được trả lời | 188 dòng có đáp án, mỗi hệ trả lời 27–38 dòng; **gộp cả 7 hệ có từ chối chỉ 41 dòng** | `a14_rows.csv`, tính lại trong phiên review |
| D2 | Các hệ không độc lập | INDEX+GEOM và CONSENSUS sai đúng cùng 5 dòng; ba hệ có HN sai thêm đúng 1 dòng chung (`p03_r06`). Toàn bộ kết luận dựa trên khoảng **6 dòng sai** | như trên |
| D3 | Cỡ mẫu không đủ | Với 30 câu trả lời, SE của độ chính xác khoảng 0,04–0,06; muốn biên ±0,03 cần khoảng 124 câu (ở mức 0,97) đến 278 câu (ở mức 0,93) | tính xấp xỉ nhị thức |
| D4 | Độ phủ thấp do thôn, xóm | 100/188 dòng không có tên đường; 82/100 bắt đầu bằng "thôn" | `a14_rows.csv`, đếm không nhãn |
| D5 | Luật kết luận lệch một phía | `transfer_verdict` so điểm Data 07 với CI TB729, bỏ qua sai số Data 07. Fisher thô (không tính cụm): HN-OVERRIDE p = 0,035 nhưng nhãn CONSISTENT; CONSENSUS p = 0,005, nhãn LOWER, dù sai đúng các dòng của INDEX+GEOM (p = 0,079, CONSISTENT) | tính lại |
| D6 | Đáp án chưa có người kiểm | Bản chép TB729 là `AI_VISUAL_TRANSCRIPTION`; 1 dòng chép sai trong 6 dòng sai là đủ đổi kết luận | báo cáo 25 |
| D7 | TB729 không còn là tập kiểm tra sạch | Lỗi trên TB729 đã được đọc từng dòng (báo cáo 46, mục 3). Mọi hệ mới thiết kế sau khi đọc các lỗi đó không được chấm lại trên TB729 như kiểm tra ngoài | SUY LUẬN, quy tắc phương pháp |
| D8 | Lớp HN và POINT đã cạn | A12, A13: ở 24/24 lỗi của Data 07, phường đúng không có điểm nào trên đường; HN-VETO 0 lần | báo cáo 44, 45 |

Kết luận chẩn đoán (SUY LUẬN): cải thiện hệ không phải nút thắt đầu tiên. Nút thắt là **thiếu một tập đáp án độc lập đủ lớn**, rồi tới **độ phủ ở địa chỉ không có tên đường**. Thêm biến thể HN/POINT không đáng làm tiếp (D8).

## 2. Nguồn mới tìm được

| # | Nguồn | Mức kiểm | Nội dung | Dùng cho đề tài |
|---|---|---|---|---|
| R1 | Techcombank, quyết định 0418/2025, phụ lục "Danh sách chi nhánh, phòng giao dịch thay đổi địa chỉ nhưng không phát sinh thay đổi địa điểm" ([thông báo](https://techcombank.com/thong-tin/thong-bao/thay-doi-dia-chi-chi-nhanh-phong-giao-dich-truc-thuoc-techcombank-nhung-khong-phat-sinh-thay-doi-dia-diem)) | **ĐÃ KIỂM** (mở trang 2 và 12 của PDF) | PDF scan 20 trang, khoảng 10 dòng/trang (≈ 200 dòng). Mỗi dòng có "Địa chỉ hiện tại" (số nhà, đường, phường, quận cũ, tỉnh cũ) và "Địa chỉ mới" (cùng số nhà, cùng đường, phường mới, tỉnh mới) của **cùng một địa điểm**. Gồm TP.HCM (phường đánh số), Bình Dương, Bà Rịa-Vũng Tàu, Đồng Nai… | **Đáp án mới → cũ cấp nhà, độc lập với OSM, phần lớn có tên đường**, đúng loại TB243 thiếu. Bản scan nên phải chép bằng đọc ảnh rồi người kiểm |
| R2 | VIB, thông báo 04/07/2025, 25 tỉnh thành ([trang](https://www.vib.com.vn/vn/tin-tuc/he-thong/thay-doi-dia-chi-dat-tru-so-cac-chi-nhanh-va-phong-giao-dich-cua-vib-do-sap-xep-cac-don-vi-hanh-chinh-cap-xa-tai-25-tinh-thanh)) | TÓM TẮT (trang đã mở; PDF đính kèm chưa mở) | "Không thay đổi địa điểm"; danh sách địa chỉ mới ở PDF đính kèm. Chưa biết có cột địa chỉ cũ | Ứng viên, cần mở PDF để biết có địa chỉ cũ không |
| R3 | Sacombank, 17 chi nhánh/PGD ([VNBA](https://vnba.org.vn/vi/sacombank-cap-nhat-dia-chi-hanh-chinh-17-chi-nhanh-va-phong-giao-dich-tren-toan-he-thong-21569.htm)) | TÓM TẮT | Bảng có cột địa chỉ hiện hữu và địa chỉ thay đổi, vị trí giữ nguyên | Nhỏ, bổ sung |
| R4 | Vietcombank ([VNBA](https://vnba.org.vn/vi/vietcombank-cap-nhat--dong-bo-dia-chi-hang-loat-chi-nhanh--phong-giao-dich-22360.htm)) | ĐÃ KIỂM (bài báo) | Chỉ đổi "tỉnh" thành "thành phố" ở Bắc Ninh, Quảng Ninh; 2 chi nhánh chuyển địa điểm thật | **Không dùng được**: không có phường cũ hoặc đổi địa điểm |
| R5 | Đà Nẵng TB 73/TB-UBND (27/6/2025), trụ sở 94 phường, xã ([TVPL](https://thuvienphapluat.vn/phap-luat-nha-dat/dia-chi-ubnd-thanh-pho-da-nang-cap-nhat-moi-nhat-2025-9194.html)); Quảng Ninh TB 166/TB-UBND | TÓM TẮT | Có phụ lục địa chỉ trụ sở; chưa biết có ghi "địa chỉ cũ" như TB729 | Nếu có địa chỉ cũ thì cùng loại với TB729 (nhiều thôn, xóm), dùng làm tập kiểm tra cho lớp thôn |
| R6 | Nghị quyết HĐND TP Hà Nội về thành lập, đặt tên thôn, tổ dân phố (30/NQ-HĐND năm 2020, 38/NQ-HĐND năm 2023) ([NQ 30](https://hethongphapluat.com/nghi-quyet-30-nq-hdnd-ve-thanh-lap-dat-ten-thon-to-dan-pho-tren-dia-ban-thanh-pho-ha-noi-nam-2020.html), [NQ 38](https://hethongphapluat.com/nghi-quyet-38-nq-hdnd-thanh-lap-dat-ten-thon-to-dan-pho-tren-dia-ban-thanh-pho-ha-noi-nam-2023.html)) | TÓM TẮT | Phụ lục liệt kê thôn, tổ dân phố theo xã, phường (cũ) | Bảng thôn → xã cũ độc lập với OSM. Chỉ có các đợt thành lập, đổi tên; không chắc có danh mục đầy đủ |
| R7 | Bộ Nội vụ: 89.574 thôn, tổ dân phố cuối 2025; 34/34 tỉnh đã có phương án sắp xếp thôn ([Lao Động](https://news.laodong.vn/thoi-su/ca-nuoc-co-89574-thon-to-dan-pho-nhieu-noi-chua-dat-tieu-chi-quy-mo-ho-1706765.ldo), [Lao Động](https://news.laodong.vn/xa-hoi/hoan-thanh-phuong-an-tong-the-sap-xep-thon-to-dan-pho-tai-34-tinh-thanh-1721166.ldo)) | TÓM TẮT | Không thấy danh mục mở; **thôn cũng đang được sáp nhập** | Rủi ro: tên thôn có mốc thời gian riêng. Bảng thôn → xã cũ phải lấy ở mốc ≤ 30/06/2025 |
| R8 | Overture Maps, theme addresses ([docs](https://docs.overturemaps.org/guides/addresses/)) | ĐÃ KIỂM | 41 quốc gia, **không có VN** | Loại |

## 3. Kế hoạch, xếp theo ưu tiên

### P0. Hoàn thiện A14 để chấp nhận được (không cần nguồn mới, khoảng 1 ngày)

1. **Người kiểm đáp án** của 41 dòng được trả lời, nhất là 6 dòng sai, so với ảnh gốc. **Đã xong 04/11/2026:** kiểm mù, 41/41 ĐÚNG (báo cáo 46, mục 3a; gói `data/interim/annotation/sprint04/tb729_gold_check_20261104_v1/`). D6 đã được giải quyết cho phần dòng được trả lời.
2. **Phụ lục A14b, gắn nhãn hậu nghiệm** (**đã xong 04/11/2026**, báo cáo 46 mục 3b; so hai phía cho cùng nhãn với luật khai báo, chênh lệch của họ CONSENSUS sát ngưỡng):
   - CI của hiệu (Data 07 − TB729) bằng bootstrap cụm hai phía (23 cụm và 124 cụm, B = 10.000).
   - Bảng "hợp của các hệ": 41 dòng, 6 dòng sai.
   - Đường risk–coverage trên TB729.
   - Không đổi kết luận khai báo của A14, chỉ thêm.
3. **Viết lại kết luận chính của báo cáo 46** (**đã xong**):
   - Kết luận vững nhất: LEN-SHARE không chuyển giao (Δ lỗi 0).
   - Bảy hệ chung khoảng 6 dòng sai.
   - "Bằng chứng đầu tiên về vòng lặp OSM" đổi thành "phù hợp với, không tách được khỏi khác biệt quần thể".
4. **Khai báo từ nay** (**đã ghi** ở báo cáo 46 mục 5): TB729 là *tập phát triển ngoài* (D7), không còn là kiểm tra ngoài cho các hệ mới.
5. Chạy bộ test đầy đủ (**đã xong**: worktree 914 test, chỉ 19 lỗi môi trường như mốc cũ; các lớp chứa 19 lỗi đó chạy trong `D:\DACN` cùng commit: 42 test OK).

### P1. Tập kiểm tra ngoài thứ hai từ thông báo ngân hàng (A15; cần cho phép tải R1–R3)

- **Mục tiêu:** giải quyết D1–D3. Lấy ≥ 150 câu trả lời trên địa chỉ có tên đường ngoài OSM, ở nhiều tỉnh.
- **Ước lượng (SUY LUẬN):** R1 khoảng 200 dòng, cộng R2, R3 và các ngân hàng khác nếu có cột địa chỉ cũ, được 300–600 dòng. Với độ phủ 32–45% ở dòng có tên đường (TB729), cỡ này cho khoảng 100–250 câu trả lời. Đô thị phía Nam có chỉ mục OSM dày hơn ngoại thành Hà Nội, nên có thể cao hơn; chưa đo.
- **Thứ tự bắt buộc:**
  1. Đóng băng hệ và tham số đúng như A14 (`a14_frozen_parameters.csv`) **trước khi** chép nguồn.
  2. Chép bằng đọc ảnh, rồi người kiểm.
  3. Kiểm tính nhất quán không nhãn: phường mới của ngân hàng phải là đích hợp lệ của phường cũ trong `edges.csv`; dòng không hợp lệ thì loại (`NOT_IN_TABLE`), không sửa.
  4. Bộ lọc rò rỉ L2: bỏ phần tử OSM của chính chi nhánh.
  5. Chấm **một lần**.
- **Tiêu chí khai báo trước:**
  - CI hai phía của hiệu độ chính xác, gộp theo cụm phường mới.
  - Nếu < 150 câu trả lời thì báo `UNDERPOWERED`, không kết luận chuyển giao.
- **Giới hạn đã biết:**
  - Chi nhánh ngân hàng nằm trên trục chính, nên trùng loại lỗi đường vắt ranh giới (báo cáo 46, mục 3).
  - Phường mới do ngân hàng tự ánh xạ, có thể là đích mặc định ở phường bị tách. Đây là nhiễu đầu vào, ghi riêng.
  - Địa chỉ là của doanh nghiệp, không phải cá nhân. Repo đang PUBLIC nên bản chép chỉ để ở `data/interim` (gitignored), giống TB729.

### P2. Lớp bằng chứng cho địa chỉ thôn, xóm (A16)

Mục tiêu: D4, tức 53% dòng TB729 hiện không lớp nào trả lời được. Có ba nguồn, tăng dần về chi phí:

| Lớp | Nguồn | Cần cho phép | Số đo không nhãn đã có |
|---|---|---|---|
| NAME-IN-TEXT | Tên một phường/xã cũ ứng viên xuất hiện nguyên văn trong phần đầu địa chỉ mới (ví dụ "thôn X" với X trùng tên xã cũ) | Không | **14/100** dòng NO_STREET của TB729 có đúng 1 tên ứng viên, 0 dòng có nhiều tên (đếm trong phiên này, không đọc đáp án) |
| HAMLET-OSM | Nút `place=hamlet|village|neighbourhood` của OSM ở mốc ≤ 30/06/2025, định vị bằng đa giác GADM phường cũ | Không (file OSM full-history đã có) | Chưa đo. Cổng: tỷ lệ tên thôn TB729 tìm thấy trong phường mới tương ứng, đo trước khi chấm |
| HAMLET-OFFICIAL | Phụ lục nghị quyết HĐND về thôn, tổ dân phố (R6) | Có | Chưa đo |

- **Luật đề xuất:**
  - Tên thôn khớp đúng một thôn trong đúng một phường cũ ứng viên thì trả lời.
  - Khớp nhiều phường, hoặc tổ dân phố đánh số ("tổ 5", "TDP số 3") thì từ chối.
- **Đánh giá:**
  - Data 07 gần như không có địa chỉ thôn, nên không dùng được.
  - TB729 dùng làm *phát triển* (D7).
  - Kiểm tra ngoài cần phụ lục trụ sở của tỉnh khác có ghi địa chỉ cũ (R5). Phải xác minh R5 có cột địa chỉ cũ trước khi mở gói.
- **Rủi ro:**
  - Tên thôn trùng giữa các xã cũ; cơ chế từ chối xử lý được.
  - Thôn bị sáp nhập (R7), nên bảng phải đúng mốc thời gian.
  - OSM thưa ở ngoại thành (chỉ mục có bằng chứng ở 12/199 dòng TB729), nên HAMLET-OSM có thể phủ thấp.

### P3. Giảm lỗi im lặng ở đường vắt ranh giới và ngõ (A17)

- **Cơ chế lỗi:**
  - Data 07: 21/24 lỗi là đường đi qua ≥ 2 ứng viên.
  - TB729: 4/5 lỗi là trục chính sát ranh giới, 1 lỗi là địa chỉ trong ngõ (SUY LUẬN, báo cáo 46).
- **BOUNDARY-ABSTAIN:** từ chối khi điểm địa chỉ không định vị được và ≥ x% độ dài đường trong phường mới nằm trong d m quanh ranh giới giữa hai phường cũ ứng viên. Chọn (x, d) ngoài fold trên Data 07, cùng mục tiêu như script 92.
- **LANE-GEOM:** với địa chỉ "ngõ N phố P", tìm way có tên "Ngõ N P" và dùng hình học của ngõ thay cho hình học của phố. Số dòng ngõ của Data 07 chưa đo; đo không nhãn trước khi mở gói.
- **Đánh giá:**
  - Chọn trên Data 07.
  - Kiểm tra ngoài trên tập ngân hàng P1.
  - Không chấm trên TB729 như kiểm tra ngoài, vì cơ chế được rút ra từ chính lỗi của TB729 (D7).
- **Kỳ vọng (SUY LUẬN):** chỉ giảm lỗi bằng cách từ chối, không tăng độ phủ, giống mọi gói trước.

### P4. Trình bày (không đổi số)

- Trả lời mới → cũ kèm "best-fit %" kiểu ONS (S6 của research 43) và đường risk–coverage cho cả Data 07 lẫn tập ngoài.
- Chương kết quả trích hai bộ tách bạch: Data 07 là độ khớp nội bộ OSM, tập ngoài là kiểm tra ngoài.

## 4. Không nên làm

- Chỉnh tham số hay chọn hệ dựa trên TB729.
- Thêm biến thể HN/POINT/trục đường (D8).
- Trọng số theo building OSM: chỉ cụm `00070` đủ mật độ (báo cáo 44).
- Dùng R4 (Vietcombank) hoặc các thông báo chuyển địa điểm thật: địa chỉ cũ và mới không phải cùng một nơi.

## 5. Thứ tự đề xuất và quyết định cần chủ dự án

| Bước | Gói | Quyết định cần có |
|---|---|---|
| 1 | P0 (A14b, sửa 46, kiểm đáp án) | Chủ dự án kiểm 41 dòng |
| 2 | Mở PDF R2, R3, R5 để xác minh có cột địa chỉ cũ (chỉ đọc, không lưu vào repo) | Cho phép đọc các nguồn này |
| 3 | P1 (A15, tập ngân hàng) | Cho phép tải, chép R1–R3 vào `data/interim`; quyền giống quyết định 17 (không phát hành lại) |
| 4 | P2 lớp NAME-IN-TEXT và HAMLET-OSM | Không cần nguồn mới |
| 5 | P3 (A17) | Không cần nguồn mới; chỉ kiểm tra ngoài được sau bước 3 |
| 6 | P2 lớp HAMLET-OFFICIAL | Cho phép tải phụ lục nghị quyết R6 |

Lịch: hạn dữ liệu 16/11 (cứng 23/11) của Amendment A3 áp cho track gán nhãn. Các gói T2 trên không đụng track nhưng tranh thời gian của chủ dự án ở bước kiểm đáp án (P0 khoảng 30 phút; P1 khoảng 200–600 dòng, ước 2–4 giờ nếu kiểm theo mẫu).

## 6. Giới hạn của research này

- Chỉ R1 được mở đến nội dung bảng (2/20 trang). Cỡ "≈ 200 dòng" là ước theo số trang.
- Trong lúc kiểm R1, công cụ đọc web đã tự lưu một bản PDF vào thư mục tạm của phiên (ngoài repo). Không có gì được ghi vào `data/`.
- Chưa xác minh R2, R3, R5, R6 có cột địa chỉ cũ hay danh mục thôn đầy đủ.
- Số 14/100 của NAME-IN-TEXT chỉ đếm khớp chuỗi, chưa biết đúng hay sai. Thôn trùng tên xã cũ không bảo đảm thôn nằm trong xã đó.
