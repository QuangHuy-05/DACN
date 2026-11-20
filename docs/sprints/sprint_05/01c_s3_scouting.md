# 01c. S3 giai đoạn 0: dò nguồn cho tập kiểm tra ngoài có địa chỉ nông thôn

**Ngày:** 18/11/2026. **Căn cứ:** [00](00_sprint5_plan.md) mục 2–3, khung C1 [R4-74](../sprint_04/74_c1_rural_external_declaration.md), dò cũ [R4-74a](../sprint_04/74a_c1_source_scouting.md), quyết định 27 của [24](../sprint_04/24_owner_decisions_20261015.md).

Phạm vi: danh mục nguồn. Chưa chép dòng, chưa đọc đáp án, chưa chọn. Chỉ số đếm cấu trúc, tên tổ chức, số hiệu.

Nguồn số: [source_catalog.csv](../../../data/interim/sprint05/s3/source_catalog.csv) (26 dòng) và [download_log.csv](../../../data/raw/sprint05_s3_rural/download_log.csv) (URL, SHA-256). Raw và interim bị gitignore.

## 1. Kết quả

**Không nguồn nào đạt tầng xã ≥ 40%.** Các nguồn có cặp địa chỉ cũ/mới đều là ngân hàng thành thị. Tỷ lệ xã trong địa chỉ cũ khoảng 6–7%.

| Chỉ số | Giá trị | Nguồn |
|---|---:|---|
| Tài liệu YES (có tiêu đề cột hoặc nhãn cũ/mới) | 12 (ACB 1, Kienlongbank 1, Shinhan 1, BIDV 9 tỉnh) | catalog, cột `verdict` |
| Đã tải vào raw | 3 (ACB, Kienlongbank, Shinhan) | download_log |
| Chưa tải được | 9 trang BIDV (thử thách chống bot) | catalog, `access_note` |
| Dòng ước tính của các tài liệu YES | khoảng 761 (396 + 134 + 32 + 199) | catalog, `est_rows` |
| Xã trong địa chỉ cũ (ACB, Kienlongbank, BIDV) | 43–49 trên 722 dòng, 6,0–6,8% | catalog, `old_xa_est` |

Cách đếm. ACB: 396 dòng theo cột STT, 18 dòng có địa chỉ cũ bắt đầu bằng xã (tách cột theo toạ độ chữ, đếm bằng chương trình, không lưu nội dung). Kienlongbank: tách được 127 dòng trên 134 đơn vị ở tiêu đề, xã 8–14 tuỳ cách tính, vì dòng gập. BIDV: số dòng và xã lấy qua WebFetch, là ước lượng chưa kiểm tay. Shinhan: 32 mục theo WebFetch, chưa đếm xã cũ.

## 2. Bảng tài liệu

| Mã | Tổ chức | Ngày | Định dạng, cỡ | Cột cũ/mới | Xã cũ ước tính | Tình trạng |
|---|---|---|---|---|---|---|
| ACB-TB-20250717 | Ngân hàng Á Châu, thông báo không số hiệu | 17/07/2025 | PDF 32 trang, 396 dòng | YES (đầu cột ĐỊA CHỈ CŨ / ĐỊA CHỈ MỚI) | 18/396 | đã tải |
| KLB-134DVKD | Ngân hàng Kiên Long, danh sách 134 đơn vị | không ghi, hiệu lực 01/07/2025 | PDF 16 trang | YES (Địa chỉ cũ / Địa chỉ mới kể từ 01/7/2025) | 8–14/127 | đã tải |
| SHINHAN-TB-20250722 | Shinhan Việt Nam, thông báo | 22/07/2025 | HTML, 32 mục | YES (bảng, nhãn cũ/mới) | chưa đếm | đã tải |
| BIDV-* (9 trang) | BIDV, thông báo theo tỉnh | 27–30/06/2025 | HTML, 9–35 mục mỗi tỉnh, tổng 199 | YES (nhãn "Địa chỉ cũ", "Địa chỉ mới") | 17/199 | chưa tải được |

Tỉnh của BIDV (số mục, xã cũ): Hưng Yên 21 (4), Đồng Tháp 25 (2), Cà Mau 16 (2), Quảng Ninh 35 (0), Nghệ An 10 (0), An Giang 24 (1), Ninh Bình 32 (3), Vĩnh Long 27 (5), Thanh Hóa 9 (0). Còn có trang TP.HCM và Cần Thơ, chưa đếm. Shinhan phủ Đồng Nai, Thái Nguyên, Ninh Bình, TP.HCM theo kết quả tìm kiếm. ACB và Kienlongbank phủ nhiều tỉnh, chưa đếm.

Câu "không thay đổi địa điểm": không tài liệu nào có câu này. ACB, Kienlongbank, BIDV, Shinhan đều là thông báo cập nhật địa chỉ theo địa giới, nên SAME_SITE chỉ suy ra từ loại văn bản, chưa được xác nhận từng dòng. Loại SAME_SITE vẫn cần kiểm theo khung R4-74.

### Nguồn loại hoặc chưa rõ

| Nguồn | Kết luận | Lý do |
|---|---|---|
| BHXH, công văn 1521/BHXH-TCCB ngày 09/07/2025 (phụ lục 2) | NO | một cột địa chỉ mới; cột cũ chỉ là tên BHXH cấp huyện (đã xem tiêu đề cột bản Ninh Bình) |
| Blog bưu điện của Giao Hàng Nhanh (khoảng 34 tỉnh) | UNCLEAR | nguồn thứ ba không nêu nguồn; bảng có cột huyện cũ và xã mới; cột địa chỉ không ghi trước hay sau (14/30 dòng đầu có tên xã khác cột xã mới); 97% dòng là xã; đáp án phải suy ra |
| Dữ liệu mở Quảng Ngãi, bưu điện văn hoá xã | NO | một cột địa chỉ, dữ liệu 2023 |
| Lạng Sơn, trụ sở 65 xã | NO | chỉ địa chỉ mới |
| VPBank 01/07/2025 | NO | chỉ hội sở |
| LPBank CBTT 033/2025 | NO | không phải danh sách |
| LPBank bài 2613 | UNCLEAR | tải về chỉ có vỏ trang (như R4-74a) |
| MB Quảng Ninh, quyết định 1172/QĐ-MB-HĐQT | UNCLEAR | 9 đơn vị, quá nhỏ |
| Nam A Bank Diễn Châu | NO | ngày 03/01/2025, là chuyển địa điểm |
| Kho bạc, thông báo 8521/TB-KBNN | UNCLEAR | chưa tìm được bản gốc |
| Agribank | NO | chỉ thông báo rải rác theo chi nhánh, là chuyển địa điểm |
| Ngân hàng Chính sách xã hội, quỹ tín dụng nhân dân | NO | không có danh sách cũ/mới |
| Công văn trạm y tế của BHXH Bình Định, Phú Yên | NO | sáp nhập 2024 |

Không tìm được: Vietnam Post chính thức, Viettel Post, thi hành án, điện lực, trường học. Chưa tìm sâu theo từng tỉnh cho Agribank và ngân hàng chính sách.

## 3. Rủi ro

1. **Cùng loại nguồn ngân hàng.** Cả bốn nguồn là ngân hàng, như TB729 phía ngân hàng, A15, A19, A24. Tập mới độc lập về tổ chức nhưng không độc lập về loại địa chỉ. Điều này nằm trong giới hạn đã ghi ở [R4-66](../sprint_04/66_t2_a24_final_reserve_results.md).
2. **Tầng xã không đạt.** Mục tiêu tầng xã ≥ 40% ([R4-74](../sprint_04/74_c1_rural_external_declaration.md)) không đạt với bốn nguồn này. Với 722 dòng và 6–7% xã, tầng xã khoảng 45 dòng. Quá ít để nói về nông thôn.
3. **Trùng địa điểm với tập phát triển.** Chưa đo. Các ngân hàng khác nhau không chung địa chỉ, nhưng có thể cùng đường, cùng phường ở thành phố lớn. Cần đo chồng lấn theo phường mới và đường trước khi chọn, bằng số đếm.
4. **BIDV không tải được.** Trang chặn bot. Không vượt. Muốn dùng, chủ dự án lưu tay từng trang trong trình duyệt vào `data/raw/sprint05_s3_rural/BIDV/`, rồi ghi SHA-256.
5. **SAME_SITE chưa xác nhận từng dòng** (mục 2).
6. **Số đếm của BIDV và Shinhan là ước lượng WebFetch**, chưa kiểm tay.

## 4. Đề xuất

Chưa chọn. Đề xuất cho chủ dự án quyết định:

- **Phương án A (khuyến nghị tạm):** dùng ACB, Kienlongbank, Shinhan, cộng BIDV nếu chủ dự án lưu tay được, làm tập kiểm tra độc lập thứ năm. Khai báo trước rằng tầng xã chỉ khoảng 6–7%, nên S3 không kiểm chứng nông thôn. Câu hỏi nông thôn dành cho S2 (danh mục thôn → xã cũ) và nguồn khác.
- **Phương án B:** xin phép dùng bảng bưu điện văn hoá xã của blog Giao Hàng Nhanh để có tầng xã 97%. Rủi ro: nguồn thứ ba, đáp án suy ra từ ô địa chỉ, không có kiểm chứng ngoài. Chỉ nên dùng khi có bản gốc của Bưu điện để đối chiếu. Dò thêm trang chính thức của Bưu điện từng tỉnh trước.
- **Phương án C:** dò tiếp theo tỉnh cho Agribank, Bưu điện, ngân hàng chính sách. Chưa có bằng chứng tồn tại danh sách cũ/mới.

**Luật chọn đề xuất (nếu A):** tài liệu YES và chưa dùng đều vào bộ; tài liệu trên 50 trang rút 25 trang bằng seed cố định 20261118, reset theo từng tài liệu. ACB (32 trang), Kienlongbank (16) và BIDV (HTML) dưới ngưỡng nên giữ toàn bộ, không có rút ngẫu nhiên. Khai báo cổng cỡ mẫu (dòng sau lọc SAME_SITE) và tầng xã trước khi chép, theo [R4-74](../sprint_04/74_c1_rural_external_declaration.md) mục 3–5.

## 5. Ghi chú thực hiện

- Tìm kiếm bằng WebSearch và WebFetch, mở từng tài liệu riêng. Không crawl hàng loạt, không vượt chặn bot.
- Chỉ xem tiêu đề cột của PDF quét (BHXH). Không chép, không đọc ô dữ liệu. Các số đếm do chương trình tính trên toạ độ chữ, không lưu nội dung dòng.
- Đã tải thử rồi xoá: trang BIDV (thử thách chống bot), PDF BHXH Ninh Bình, PDF LPBank CBTT 033.
- Không commit, không sửa file khác.
