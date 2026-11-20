# 74a. C1 giai đoạn 1: dò nguồn và chọn tài liệu

**Ngày:** 15/11/2026. Phạm vi: [74p](prompts/74p_agent_prompt_c1_scouting.md), căn cứ [74](74_c1_rural_external_declaration.md). Dừng ở danh mục và chọn mẫu. Chưa chép, chưa chạy hệ, chưa chấm.

## 1. Kết quả

Chọn **Vietcombank**, phụ lục kèm **2221/QĐ-VCB-TCNS ngày 01/07/2025**, toàn bộ **28 trang**, ước tính **448 dòng thô**. Căn cứ là tiêu đề thay đổi địa chỉ do thay đổi địa giới hành chính và hai cột địa chỉ cũ/mới. SAME_SITE và đáp án từng dòng chưa được kiểm. Nguồn: [selection.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/selection.csv), [manifest](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/selection_manifest.json).

Không tài liệu C1-GOV nào được xác nhận có căn cứ xã cũ từ phần tiêu đề đã kiểm. Giữ UNCLEAR, không suy từ nội dung hoặc ghi chú từng dòng. Chưa xác nhận mục tiêu **450 dòng sau lọc**, tỷ lệ xã **40%**, hay cân bằng nguồn theo [74 mục 3](74_c1_rural_external_declaration.md). Chưa có số dòng bộ chính để kết luận UNDERPOWERED.

## 2. Nhật ký và số tài liệu

Đã thực hiện **30 truy vấn**: C1-GOV **14**, C1-BANK **10**, THON **6**. Có **421 lượt URL trả về**; search_log có **424 dòng**, vì giữ một dòng URL rỗng cho mỗi truy vấn không có kết quả (Q04, Q05, Q19). URL tìm kiếm có thể trùng, không phải số tài liệu. Nguồn: [search_log.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/search_log.csv), [search_metadata.json](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/search_metadata.json).

Tìm kiếm theo từng truy vấn, mở riêng các kết quả ứng viên. Không crawl hàng loạt, không vượt human challenge, không bỏ kiểm tra TLS, không cài dependency. Chỉ lưu truy vấn/ngày/URL ngoài raw, không lưu snippet có nội dung dòng dữ liệu.

| Nhóm | DOWNLOADED | NOT_ACCESSED | LISTED_ONLY | Tổng |
|---|---:|---:|---:|---:|
| C1-GOV | 8 | 1 | 1 | 10 |
| C1-BANK | 2 | 3 | 0 | 5 |
| THON | 0 | 1 | 2 | 3 |

Nguồn đếm: [sources.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/sources.csv). DOWNLOADED chỉ tính PDF tài liệu đã lấy được. HTML challenge/vỏ trang có lưu trong raw kèm hash nhưng không được tính là tải được tài liệu. THON chưa tải PDF hay phụ lục nào.

Agribank chưa tìm được danh sách tổng hợp phù hợp qua các truy vấn đã ghi. BIDV chưa mở được nội dung đúng thông báo; một phản hồi là human challenge. LPBank chỉ trả vỏ HTML không có bảng đọc được. MSB là bản quét, chưa xác minh được hàng tiêu đề bảng trong vùng cắt an toàn. Nguồn: truy vấn và basis_note trong các CSV nêu trên.

## 3. Bảng tài liệu

Mọi số/ngày/trang/ước lượng dưới đây lấy từ [sources.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/sources.csv). Dấu — nghĩa là chưa xác định. Căn cứ cũ chỉ phản ánh tiêu đề. Ước lượng gồm cả tài liệu chưa được chọn.

| Mã | Nhóm | Cơ quan | Số hiệu; ngày | Trang | Dòng thô ước tính | Căn cứ cũ | Nguồn |
|---|---|---|---|---:|---:|---|---|
| DANANG-TB73 | C1-GOV | UBND thành phố Đà Nẵng | 73/TB-UBND; 2025-06-27 | 6 | — | UNCLEAR | [nguồn](https://dhplaw.vn/files/73-TB-DA-NANG.pdf) |
| GIALAI-TB264 | C1-GOV | UBND tỉnh Bình Định | 264/TB-UBND; 2025-06-25 | 6 | 60 | UNCLEAR | [nguồn](https://snv.gialai.gov.vn/vi/laws/detail/Thong-bao-cong-khai-dia-chi-tru-so-so-dien-thoai-duong-day-nong-Trung-tam-Phuc-vu-hanh-chinh-cong-tinh-Trung-tam-Phuc-vu-hanh-chinh-cong-Bo-phan-Mot-cua-cap-xa-thuoc-tinh-Gia-Lai-moi-2318/?download=1&id=0) |
| TUYENQUANG-TB78 | C1-GOV | UBND tỉnh Tuyên Quang | 08/TB-UBND; 2025-07-10 | 7 | 134 | UNCLEAR | [nguồn](https://khodulieu.sohoa.tuyenquang.gov.vn/congthongtin/media/c35a0f660895f48402ccfba862c460fc.pdf) |
| LAOCAI-TB01 | C1-GOV | Văn phòng UBND tỉnh Lào Cai | 01/TB-VP; 2025-07-01 | 1 | — | UNCLEAR | [nguồn](https://cdn.thuvienphapluat.vn/uploads/Hoidapphapluat/2025/NTKL/07082025/TB-01-Lao-Cai.pdf) |
| THANHHOA-HOTLINE | C1-GOV | Văn phòng UBND tỉnh Thanh Hóa | 1179/VP-HCKSTTHC; 2025-06-24 | 22 | 158 | UNCLEAR | [nguồn](https://storage-vnportal.vnpt.vn/gov-tha/7361/FileQuanTriTinTuc/%C4%90%C6%B0%E1%BB%9Dng%20d%C3%A2y%20n%C3%B3ng%20TTPV%20HCC%20c%C3%A1c%20c%E1%BA%A5p638870516433811075.pdf) |
| QUANGNGAI-TB257 | C1-GOV | UBND tỉnh Quảng Ngãi | 257/TB-UBND; 2025-10-20 | 7 | 99 | UNCLEAR | [nguồn](https://dakcam.quangngai.gov.vn/upload/2007054/20251022/2__TBUB-Dia_chi_tru_so_va_so_dien_thoai_cua_Trung_tam_PVHCC_cap_tinh__cap_xa_d99f5.pdf) |
| HAIPHONG-HCC | C1-GOV | UBND thành phố Hải Phòng | 190/TB-UBND; 2025-06-27 | 1 | — | UNCLEAR | [nguồn](https://cdn.haiphong.gov.vn/gov-hpg/6326/tintuc/2025/6/thong-bao..signed638868960040785953.pdf) |
| CAMAU-TB380 | C1-GOV | UBND tỉnh Cà Mau | 75/TB-UBND; 2025-06-25 | 1 | — | UNCLEAR | [nguồn](https://files-vnportalcmu.camau.gov.vn/cmu-chinhquyen/2703/tintuc/2025/6/signed-signed-signed-380.nc%20trinh%20ky%20phat%20hanh.638865268345978689.pdf) |
| VCB-QD2221 | C1-BANK | Ngân hàng TMCP Ngoại thương Việt Nam | 2221/QĐ-VCB-TCNS; 2025-07-01 | 28 | 448 | YES | [nguồn](https://www.vietcombank.com.vn/-/media/Project/VCB-Sites/VCB/Tin-tuc/2025/Vietcombank/Vietcombank_202507/Vietcombank_20250701/20250701_Phu-luc-dia-chi-moi-CN-va-PGD-dinh-kem-QD-2221.pdf?ts=20250702093820) |
| MSB-CBTT20251215 | C1-BANK | Ngân hàng TMCP Hàng Hải Việt Nam | —; — | 6 | — | UNCLEAR | [nguồn](https://staticfile.hsx.vn/Uploads/UploadDocuments/2424192/20251512%20-%20MSB%20-%20CBTT%20vv%20thay%20doi%20ten%20va%20dia%20chi%20cac%20Chi%20Nhanh%20va%20PGD%20cua%20MSB%20signed.pdf) |
| VINHLONG-HCC | C1-GOV | UBND tỉnh Vĩnh Long | —; — | — | — | UNCLEAR | [nguồn](https://vinhlong.gov.vn/hanhchinhcong/Default.aspx?ID=291013&tabid=39297) |
| TUYENQUANG-TB78-METADATA | C1-GOV | UBND tỉnh Tuyên Quang | 78/TB-UBND; 2025-06-24 | — | — | UNCLEAR | [nguồn](https://pbgdpl.tuyenquang.gov.vn/DetailView/35815/2/Chu-tich-Uy-ban-nhan-dan-tinh-thong-bao-cong-khai-danh-sach-dia-chi-tru-so-va-duong-day-nong-ho-tro-huong-dan-va-giai-dap-nguoi-dan-doanh-nghiep-ve-giai-quyet-thu-tuc-hanh-chinh-cua-Trung-tam-Phuc-vu-hanh-chinh-cong-cac-cap.html) |
| BIDV-VINHLONG | C1-BANK | Ngân hàng TMCP Đầu tư và Phát triển Việt Nam | —; — | — | — | UNCLEAR | [nguồn](https://bidv.com.vn/bidv/tin-tuc/thay-doi-mang-luoi/thong-bao-thay-doi-dia-chi-dat-tru-so-cac-chi-nhanh-va-cac-phong-giao-dich-tai-tinh-vinh-long) |
| BIDV-HUNGYEN | C1-BANK | Ngân hàng TMCP Đầu tư và Phát triển Việt Nam | —; — | — | — | UNCLEAR | [nguồn](https://bidv.com.vn/bidv/tin-tuc/thay-doi-mang-luoi/thong-bao-thay-doi-dia-chi-dat-tru-so-cac-chi-nhanh-va-cac-phong-giao-dich-tai-tinh-hung-yen) |
| LPBANK-2613 | C1-BANK | Ngân hàng TMCP Lộc Phát Việt Nam | —; — | — | — | UNCLEAR | [nguồn](https://lpbank.com.vn/cham-soc-khach-hang/bai-viet/2613-lpbank-thong-bao-ve-viec-thay-doi-dia-chi-khong-thay-doi-dia-diem-va-su-dung-mau-con-dau-moi-cua-cac-don-vi-truc-thuoc-ngan-hang-tmcp-loc-phat-viet-nam) |
| THON-ND63 | THON | HĐND tỉnh Nam Định | 63/2021/NQ-HĐND; 2021-12-02 | — | — | UNCLEAR | [nguồn](https://hdnd.namdinh.gov.vn/portal/pages/van-ban/v.aspx?uid=1770) |
| THON-QN244 | THON | HĐND tỉnh Quảng Ninh | 244/NQ-HĐND; 2024-12-06 | — | — | UNCLEAR | [nguồn](https://congbao.quangninh.gov.vn/congbao/congbao.nsf/ThuocTinh?ParentUNID=866F6CDC585FC70347258C66002C7557&openForm=) |
| THON-QN89 | THON | HĐND tỉnh Quảng Ninh | 89/NQ-HĐND; 2022-03-31 | — | — | UNCLEAR | [nguồn](https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Nghi-quyet-89-NQ-HDND-2022-thanh-lap-sap-nhap-ten-thon-ban-khu-pho-Quang-Ninh-547696.aspx?ac=emails) |

**Hiệu chỉnh nhận dạng:** mã thư mục TUYENQUANG-TB78 được đặt khi dò ban đầu. PDF thực tế mang số **08/TB-UBND ngày 10/07/2025**; thông báo **78/TB-UBND ngày 24/06/2025** được giữ thành ứng viên riêng, chưa có bảng. Mã CAMAU-TB380 theo tên tệp tải; số hiệu đọc ở đầu văn bản là **75/TB-UBND ngày 25/06/2025**. Không đổi hoặc ghi đè PDF. Nguồn: basis_note trong [sources.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/sources.csv) và phần đầu PDF gốc trong raw.

Đà Nẵng và Lào Cai dùng bản sao công khai do chưa lấy được bản đầy đủ từ cổng tỉnh. Văn bản Gia Lai do UBND tỉnh Bình Định ban hành trước khi vận hành hệ mới; tỉnh mới trong danh mục là Gia Lai. PDF Lào Cai, Hải Phòng, Cà Mau tải được chỉ có trang thông báo, chưa có bảng phụ lục. Nguồn: [sources.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/sources.csv).

Ứng viên THON chỉ là siêu dữ liệu. Chưa xác minh phụ lục theo xã; chưa xác nhận đủ cổng bằng chứng; không phải gold. Chưa tìm được nguồn năm 2025 có phụ lục theo xã được xác nhận qua lần dò này.

## 4. Chọn mẫu và thống kê tập phát triển

Thực thi [115_select_c1_sources.py](../../../scripts/115_select_c1_sources.py). Chỉ nhận tài liệu DOWNLOADED có cả has_old_ward_basis=YES và has_new_address=YES. C1-GOV loại Hà Nội và TP.HCM; C1-BANK loại các ngân hàng đã dùng theo 74; không chọn THON.

C1-GOV giữ mọi tài liệu đủ cổng của tối đa **8 tỉnh**. Nếu vượt: phân tầng Bắc/Trung/Nam theo tỉnh mới, chia suất đều, chuyển suất dư theo thứ tự Bắc/Trung/Nam, rồi rút bằng seed **20261115**. C1-BANK tối đa **2 ngân hàng**, giữ mọi tài liệu đủ cổng của ngân hàng được chọn. Giới hạn/seed theo [74p](prompts/74p_agent_prompt_c1_scouting.md); bảng tỉnh và cách chia suất nằm trong script.

Quy ước kỹ thuật bổ sung: phụ lục trên **50 trang** được coi là dài và rút **25 trang/tài liệu**, reset cùng seed cho từng tài liệu; tài liệu ngắn hơn giữ toàn bộ. 74 chưa quy định ngưỡng/cỡ rút này. Lần hiện tại chỉ chọn tài liệu **28 trang**, nên quy ước không làm thay đổi mẫu.

pooled_summary.json được chỉ định không chứa mã tỉnh/bảng tỉnh. Script chỉ đếm trường tỉnh của các dòng scored trong các dump B0 mà summary dẫn chiếu. Kiểm hash và tổng dòng với summary trước khi dùng. Không dùng địa chỉ hoặc đáp án để thống kê, không xuất mã xã. Bảng mã tỉnh và miền được ghi tường minh trong script. Nguồn: phần development trong [manifest](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/selection_manifest.json).

| Tỉnh mới | Mã tỉnh | Miền | Dòng trong dev | Đã có trong dev |
|---|---|---|---:|---|
| Tuyên Quang | 08 | Bắc | 12 | YES |
| Lào Cai | 15 | Bắc | 15 | YES |
| Hải Phòng | 31 | Bắc | 77 | YES |
| Thanh Hóa | 38 | Trung | 38 | YES |
| Đà Nẵng | 48 | Trung | 62 | YES |
| Quảng Ngãi | 51 | Trung | 21 | YES |
| Gia Lai | 52 | Trung | 39 | YES |
| Vĩnh Long | 86 | Nam | 40 | YES |
| Cà Mau | 96 | Nam | 24 | YES |

Nguồn toàn bộ bảng: [province_dev_counts.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/province_dev_counts.csv). Chỉ báo chồng lấn tỉnh, **không dùng để loại**. Vietcombank có phạm vi nhiều tỉnh; chưa suy các tỉnh thực có trong phụ lục từ nội dung các dòng. Chưa đo tỷ lệ xã hay tầng không có tên đường.

**Mẫu chọn:** VCB-QD2221, Vietcombank, trang **1–28**. Không có tài liệu C1-GOV được chọn. Không cần xổ số tỉnh/ngân hàng trong lần này. Nguồn: [selection.csv](../../../data/interim/annotation/sprint04/c1_rural_s4_v1/selection.csv).

## 5. Ước tính cỡ mẫu và rủi ro

Ước lượng **448 dòng thô** được tính bằng các khoảng giữa đường kẻ ngang ảnh, có khử nghiêng và trừ phần đầu bảng theo quy tắc cố định. Không OCR hay trích ô dữ liệu. Đường kẻ mờ, ô gộp, trang tiếp nối có thể làm đếm thiếu hoặc thừa; đây không phải số dòng đã chép. Nguồn: data/raw/c1_rural_s4_v1/C1-BANK/VCB-QD2221/geometric_estimate.json; công cụ inspect_geometry.py trong thư mục interim C1.

Ước lượng này thấp hơn mục tiêu **450 dòng bộ chính** của [74 mục 3](74_c1_rural_external_declaration.md), và còn chưa lọc. Không dùng số thô để khẳng định đủ lực kiểm định. Manifest ghi NOT_ESTIMABLE_AFTER_FILTER. Chưa xác định cơ cấu GOV/BANK, tỷ lệ xã, tầng không đường hoặc số câu đơn. Lần dò này chưa đủ để tuyên bố đạt luật dừng thu theo cỡ mẫu; cũng không khẳng định đã hết mọi nguồn có thể tồn tại.

Rủi ro: bản quét cần đọc ảnh ở giai đoạn chép; địa chỉ trụ sở có thể chứa tên xã cũ; một cột địa chỉ không bảo đảm có gold; thay đổi hành chính không tự bảo đảm SAME_SITE từng dòng. Chưa đo các hiện tượng này. Nguồn yêu cầu và cổng tiếp theo: [74 mục 3–5](74_c1_rural_external_declaration.md).

## 6. Lệch và hạn chế cần điều phối biết

- **Phơi nhiễm ngoài ý muốn:** ảnh cắt đầu tiên của trang đầu Vietcombank quá cao, làm xuất hiện một phần các hàng dữ liệu trước agent. Đây là lệch ràng buộc chỉ xem tiêu đề. Không chép các ô đó, không dùng nội dung để chọn tài liệu, trang hay ngưỡng. Ảnh nằm trong raw (title_top.png); ảnh xem lại title_header_only.png chỉ giữ tiêu đề. Không thể coi lần này là hoàn toàn chưa từng nhìn thấy dòng dữ liệu.
- **Chưa đủ nguồn GOV:** không nâng UNCLEAR thành YES từ khả năng ghi chú có xã cũ. Bảng Đà Nẵng/MSB chưa được xác minh an toàn; một số PDF chỉ có trang thông báo. Chưa có GOV đủ cổng; chưa đáp ứng được thiết kế nông thôn từ hai nguồn.
- **Đầu vào B0 thiếu mã tỉnh:** dùng dump đã kiểm hash để chỉ đếm, thay vì lấy mã tỉnh từ summary không có trường này. Manifest ghi đường dẫn, hash và số dòng từng nguồn.
- **Quy ước bổ sung:** cách chia suất dư theo miền và ngưỡng/cỡ rút trang ở mục 4. Không có rút ngẫu nhiên thực tế trong lần chọn này.
- **Lỗi đường dẫn đã sửa:** helper ban đầu resolve vị trí interim qua junction nên đặt nhầm báo cáo sang checkout gốc. Đã chuyển báo cáo về đúng worktree và sửa helper lấy gốc từ thư mục làm việc. Không đổi tệp nguồn tải về.
- **Dò có giới hạn:** còn nguồn lỗi truy cập, bản quét chưa kiểm được và phụ lục chưa lấy được; THON chưa xác nhận phụ lục theo xã. Không thay cổng để đạt số lượng.

## 7. Kiểm tra và bàn giao

- Test chọn mẫu trong WSL: **10 test PASS**. Kiểm tái lập/đảo thứ tự, giới hạn tỉnh/ngân hàng, phân tầng/chuyển suất, cổng bằng chứng/truy cập, loại nguồn cấm, seed chọn trang, BOM/schema và đầu vào lỗi. Nguồn: [log](../../../data/interim/agent_logs/c1_selection_tests_20261115.log).
- Hồi quy toàn repo: **1039 test**, **failures=5, errors=14, skipped=9**. Nguồn: [log lần cuối](../../../data/interim/agent_logs/c1_full_tests_20261115_resolved_tmp.log).
- Lần hồi quy đầu thêm một lỗi Kaggle vì TMPDIR đi qua junction: đường dẫn thực và logic khác nhau. Đã đổi TMPDIR sang đường dẫn thực trong cùng vùng được phép và chạy lại. Danh sách lỗi cũ đối chiếu ở data/interim/agent_logs/b0_b1_run5_test_comparison.json. Không sửa mã ngoài C1 để xử lý lỗi cũ.
- Lần cuối có danh sách FAIL/ERROR trùng đúng danh sách B0/B1 nói trên. Đối chiếu tên từng lỗi được lưu trong validation.json; không có lỗi C1 mới trong lần cuối.
- CSV dùng UTF-8-sig. Kiểm không trùng doc_id/URL, schema, hash nguồn và manifest. Kết quả ở validation.json trong thư mục interim C1.
- Mỗi PDF gốc kèm SHA-256 và thông tin tải dưới data/raw/c1_rural_s4_v1/. Các file gốc tải được giữ nguyên. Raw/interim được gitignore. Chỉ bổ sung script, test và báo cáo công khai thuộc danh sách được ghi; không commit, không stash.

**Dừng theo 74p mục 6.** Danh mục và kết quả chọn đã có để điều phối soát. Không tạo bản chép/gold; không chạy inference, chọn ngưỡng hay chấm C1.
