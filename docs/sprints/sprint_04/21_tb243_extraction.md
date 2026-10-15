# 21. G2-2 — Trích Phụ lục II của TB243 (TP.HCM) làm document group `doc_hcm_tb243`

**Ngày:** 15/10/2026. **Trạng thái gói: PASS** (trích văn bản và loại bỏ; không gán nhãn, không tạo gold, không đưa gì vào corpus, không nhóm site/split — việc của G2-4).
Kết quả thực chất: **161 đơn vị có địa chỉ dùng được (165 dòng), không phải 168**. Bản PDF đã tải chỉ có 162 đơn vị; 6 xã cũ Bà Rịa-Vũng Tàu vắng mặt. Trong 161 đơn vị có một dòng khôi phục từ PDF (Phường Xuân Hòa, `tb243_r006`, xem §2 và §4).

Đầu ra chính thức: `data/interim/annotation/sprint04/tb243_candidates_20261016_v3/` (`candidates.csv`, `rejected.csv`, `unit_reconciliation.csv`, `run_manifest.json`). Ba phiên bản, không ghi đè nhau: `v1` = bản đầu (160 đơn vị / 164 dòng; Xuân Hòa bị loại; trước khi sửa theo review); `v2` = sau sửa review (thêm cột `phone_token_inside_address`, ghi chú `tb243_m01`; vẫn 160 / 164, chưa khôi phục Xuân Hòa); `v3` = **bản dùng chính thức**, thêm khôi phục Xuân Hòa (cột `restored_from_pdf`) → 161 / 165. `v1` và `v2` là bản trước khôi phục.
Thư mục nằm dưới `data/interim/` nên bị `.gitignore` bỏ qua; muốn commit phải `git add -f` (chủ dự án quyết).

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.76_extract_tb243_candidates          # từ chối ghi đè (mã 3); dùng --out-dir ..._v4 để chạy lại
python -m unittest tests.test_tb243_extraction -v
```

Chỉ dùng thư viện chuẩn, chạy trong runtime chính. Quyền sử dụng (theo `source_manifest.json`): `local_research` và `annotation` APPROVED; `cloud_upload`, `redistribution` PENDING; phạm vi dự án chỉ nội bộ trường ([24](24_owner_decisions_20261015.md) mục 1). Script từ chối chạy nếu hai quyền đầu không còn APPROVED. **Lưu ý:** decision log v2 (`source_use_decisions.csv`) *không có dòng* cho TB243; quyền nằm ở `source_manifest.json` và quyết định 1 của [24](24_owner_decisions_20261015.md). Nên bổ sung dòng vào decision log v3 khi mở lại.

## 1. Tái lập số "đo 15/10"

| Số điều phối | Tái lập | Ghi chú |
|---|---|---|
| `pl2_utf8.txt` 23.009 byte | **khớp** (23.009) | SHA-256 trong `run_manifest.json` |
| ~162 dòng bắt đầu bằng "Phường/Xã/Đặc khu" (regex thô) | **khớp** (162) | Sau khi bỏ tiêu đề: 162 dòng cột 1, mỗi đơn vị đúng một lần |
| TP.HCM 167 mã phường mới trong `edges.csv` + Đặc khu Côn Đảo (phi nguyên tử) = 168 | **khớp** (167 tên/167 mã; Côn Đảo trong `non_atomic_transitions.csv`) | Chỉ để đối chiếu tên |
| Dòng hỏng: cột 1 lệch phường trong địa chỉ; phần cuối thiếu địa chỉ | **khớp một nửa** | Cột 1 lệch: có (18 dòng). "Dòng thiếu địa chỉ cuối file": **không đúng** — Vũng Tàu, Tam Thắng, Phước Thắng, Rạch Dừa, Long Sơn, Côn Đảo **đều có địa chỉ**; chỉ thiếu số điện thoại (PDF: ô điện thoại trống) |

Hai điểm khác `source_manifest.json` (không sửa file nguồn): PDF có **17 trang** (manifest ghi 10); "khoảng 166 dòng địa chỉ theo mẫu số điện thoại" chỉ là ước lượng thô.

## 2. Bảng đếm

| Đại lượng | Số |
|---|---|
| Đơn vị tham chiếu (167 phường/xã HCM + Côn Đảo) | 168 |
| Đơn vị có mặt trong văn bản (cột 1) | **162** |
| Bản ghi địa chỉ (đóng bằng `phường/xã/đặc khu <tên>` trong địa chỉ) | 166 (162 + 4 điểm tiếp nhận phụ của Chánh Hưng, Phú Định) |
| **Candidates hợp lệ (dòng)** | **165** (Phường 116, Xã 48, Đặc khu 1), trong đó 1 dòng khôi phục từ PDF |
| **Đơn vị có ít nhất một candidate** | **161** (112 phường, 48 xã, Côn Đảo) |
| Bị loại / nghi ngờ (2 `row_id`, 3 dòng lý do) | `WARD_NOT_IN_REFERENCE` 1, `ORDER_MISMATCH` 1 (cùng dòng `r128`), `MISSING_ADDRESS` 1 (`m01`, dòng tổng hợp) |
| Đơn vị chỉ có dòng bị loại / không có candidate | Phường Thới Hòa (lỗi chính tả trong nguồn). Phường Xuân Hòa **không còn** trong nhóm này: khôi phục ở v3 |
| Đơn vị vắng trong văn bản | 6: Xã Bàu Lâm, Bình Châu, Hòa Hiệp, Hòa Hội, Hồ Tràm, Xuyên Mộc |
| Đơn vị trùng / ngoài danh sách tham chiếu | 0 / 0 (ngoài "Thời Hòa" là chính tả sai của Thới Hòa) |

**Số cuối (v3): 161 dùng được, 162 có mặt, 168 đích** (không phải 166/167/168). Cách tính: 168 − 6 vắng = 162 có mặt; 162 − Thới Hòa = 161. Ở v1/v2 là 160 vì Xuân Hòa chưa khôi phục.

Cờ trong `candidates.csv` (165 dòng): `ward_mismatch` 18 (cột 1 lệch trên cùng dòng; thứ tự cột vẫn khớp, nên giữ), `phone_removed` 90, `phone_token_inside_address` 2 (`tb243_r023`, `tb243_r024`), `restored_from_pdf` 1 (`tb243_r006`), `has_old_number_note` 7, `multi_point` 6 (Chánh Hưng 3, Phú Định 3), `missing_address` 0, `text_layer_suspect` 1 (cũng là `r006`: văn bản thô vẫn nghi ngờ dù đã khôi phục; các dòng nghi ngờ khác nằm ở `rejected.csv`).

**Dòng khôi phục `tb243_r006` (Phường Xuân Hòa).** Text layer viết hỏng từ "phường" ở cuối địa chỉ (tách thành "phươ" + ǹ + "g", ký tự U+01F9); PDF trang 1 hiển thị bình thường. Theo quyết định của chủ dự án (chuyển qua phiên điều phối 15/10/2026): `address_raw` **giữ nguyên chuỗi hỏng**, `address_no_phone` là chuỗi đọc đúng, cờ `restored_from_pdf` = True. Cách làm trong script: danh sách cho phép `PDF_VERIFIED_RESTORATIONS` (chỉ đúng `tb243_r006`), chỉ thay đúng từ hỏng đó bằng "phường", từ chối nếu còn ký tự hỏng khác; không có quy tắc chung nên không dòng nào khác bị sửa. Bằng chứng: ảnh trang 1 PDF đọc bằng mắt (phiên 15/10/2026, và reviewer đã xem). `pdftotext` **không** là kiểm độc lập vì dùng cùng text layer hỏng. Chưa có bản PDF gốc ký số để đối chiếu thêm. Vết kiểm toán nằm trong `candidates.csv` (cờ + hai cột văn bản) và `pdf_verified_restorations` của manifest; `r006` không còn ở `rejected.csv`.

**Cho người gán nhãn (G2-4): dùng `address_no_phone`, không dùng `address_raw`.** Ở `r023` và `r024` số điện thoại của dòng kế bị text layer chèn vào giữa địa chỉ (`<SDT>` nằm trước phần cuối địa chỉ), nên `address_raw` bị cắt đôi bởi mặt nạ; cờ `phone_token_inside_address` đánh dấu đúng hai dòng này. `address_no_phone` đã nối lại đúng.

**Dòng `tb243_m01` (Phường Thới Hòa) là dòng tổng hợp**, không phải bản ghi nguồn: cột 1 nêu Thới Hòa nhưng địa chỉ thật tồn tại và bị loại ở dòng `tb243_r128` (ward ghi sai chính tả trong chính nguồn). Script không gán `r128` cho Thới Hòa vì đó là suy đoán; vì vậy Thới Hòa ở trạng thái `MISSING_ADDRESS` còn Xuân Hòa ở `ONLY_REJECTED`. `reason_detail` của `m01` nêu rõ điều này và trỏ tới `r128`. Hai trạng thái khác nhau do một bên có ward khớp danh sách (Xuân Hòa), một bên không (Thời Hòa); số 160 đơn vị / 164 dòng không đổi.

## 3. Quy tắc trích (và lý do)

- **Đơn vị lấy từ phường trong địa chỉ**, không lấy cột 1. Cột 1 chỉ để kiểm (cờ `ward_mismatch`, kiểm thứ tự bằng `difflib`) và tìm đơn vị thiếu địa chỉ. Text layer đẩy cột 1 lệch với địa chỉ ở 18 dòng; PDF thật thẳng hàng (xem §4), nên lệch là lỗi lớp văn bản, không phải lỗi của tài liệu.
- Bản ghi đóng khi văn bản kết thúc bằng `phường|xã|đặc khu <tên thuộc danh sách tham chiếu>`; tên bị ngắt dòng ("phường Chánh" / "Hưng;") được nối. Điểm tiếp nhận nhiều dòng ("- Trụ sở chính: …") tách thành từng bản ghi, cờ `multi_point`.
- **Số điện thoại:** thay bằng `<SDT>` trong `address_raw` và bỏ hẳn trong `address_no_phone`; chữ số số điện thoại không bao giờ ghi ra file (kiểm bằng test: mọi số điện thoại trong nguồn không xuất hiện ở bất kỳ file đầu ra nào, và không có chuỗi ≥ 9 chữ số liền). Số trang in trong khe cột (2…17) cũng bỏ.
- `address_raw` là văn bản nguồn chuẩn hóa Unicode NFC, gộp khoảng trắng, **không sửa chính tả**: giữ nguyên chữ hoa/thường lạ, dấu thanh kiểu cũ (hoà), dấu chấm cuối và các lỗi gõ của nguồn (test kiểm bằng các mảnh ngắn). Việc đặt dấu thanh (hoà/hòa) chỉ dùng để so khớp, không ghi ra.
- **Loại chứ không sửa:** ký tự không thuộc tiếng Việt (ǹ), tên phường không thuộc danh sách tham chiếu hoặc sai loại (phường/xã), thứ tự cột không khớp, đoạn không đóng bằng phường, đơn vị có ở cột 1 mà không có địa chỉ. Ngoại lệ duy nhất là dòng khôi phục `r006` ở §2 (danh sách cho phép, đã kiểm PDF). Không bổ sung địa chỉ từ nguồn khác.

## 4. Kiểm chéo với PDF

Script **không** có bước đọc PDF (runtime chính không có pypdf/fitz/pdfminer; không gọi công cụ hệ thống), nên `run_manifest.json` ghi `NOT_DONE_IN_SCRIPT`. Kiểm bằng mắt trong phiên (đọc ảnh các trang PDF):

- **20 dòng mẫu ngẫu nhiên, seed 42** (danh sách trong `pdf_crosscheck_sample_seed42` của manifest; kết quả từng dòng ở §4.1). **20/20 khớp** địa chỉ trong PDF, kể cả số nhà có chữ/gạch chéo và dấu chấm cuối dòng.
- Xem thêm trang 12 và 16 (không thuộc mẫu): khớp.
- Cột 1 trong PDF **thẳng hàng với địa chỉ** ở mọi trang đã xem (ví dụ trang 2: các dòng quanh Chợ Quán/Xóm Chiếu); các dòng "lệch" chỉ có trong text layer.
- Trang 12 xác nhận **lỗi chính tả có trong nguồn**: cột 1 "Phường Thới Hòa", địa chỉ ghi "phường Thời Hòa". Giữ ở `rejected.csv` (`r128`).
- Trang 1 cho thấy phường của dòng `r006` hiển thị bình thường; ký tự ǹ chỉ có trong text layer. Dòng này được khôi phục ở v3 theo quyết định của chủ dự án (§2).
- Trang 16–17: bảng kết thúc ở Đặc khu Côn Đảo sau **6 hàng trống** (3 ở trang 16, 3 ở trang 17; một hàng chỉ có dấu ";" và một số điện thoại). Số hàng trống trùng số 6 đơn vị vắng, nhưng tài liệu không ghi tên nên **không** gán tên cho hàng trống; việc vắng 6 xã là kết quả đếm từ text layer (toàn bộ) và các trang PDF đã xem.
- Chưa xem bằng mắt: trang 5, 8, 9, 10 (nội dung đã đối chiếu qua text layer và thứ tự cột).

### 4.1 Kết quả từng dòng mẫu (seed 42)

Cột "Trang" là trang PDF (= trang text layer). Kết quả "khớp" nghĩa là cột địa chỉ của hàng tương ứng trong ảnh trang PDF giống `address_no_phone`; không ghi số điện thoại.

| row_id | Trang | Đơn vị | Kết quả | Ghi chú |
|---|---|---|---|---|
| tb243_r008 | 1 | Phường Vĩnh Hội | khớp |  |
| tb243_r009 | 2 | Phường Khánh Hội | khớp | cột 1 text layer lệch, PDF thẳng hàng |
| tb243_r010 | 2 | Phường Xóm Chiếu | khớp | cột 1 text layer lệch |
| tb243_r024 | 3 | Phường Chánh Hưng | khớp | điểm tiếp nhận thứ hai; `phone_token_inside_address` |
| tb243_r025 | 3 | Phường Bình Đông | khớp |  |
| tb243_r028 | 3 | Phường Phú Định | khớp | điểm thứ hai, dấu chấm cuối |
| tb243_r030 | 3 | Phường Hòa Hưng | khớp |  |
| tb243_r037 | 4 | Phường Trung Mỹ Tây | khớp | số nhà có số 0 đầu |
| tb243_r057 | 6 | Phường Đức Nhuận | khớp |  |
| tb243_r059 | 6 | Phường Cầu Kiệu | khớp |  |
| tb243_r061 | 6 | Phường Tân Sơn Nhất | khớp | số nhà có gạch chéo và gạch nối |
| tb243_r064 | 6 | Phường Tân Bình | khớp |  |
| tb243_r072 | 7 | Xã Bình Chánh | khớp |  |
| tb243_r110 | 11 | Phường Chánh Hiệp | khớp |  |
| tb243_r132 | 13 | Xã Trừ Văn Thố | khớp |  |
| tb243_r142 | 14 | Xã Thường Tân | khớp |  |
| tb243_r146 | 14 | Xã Xuân Sơn | khớp | chữ thường đầu dòng |
| tb243_r154 | 15 | Phường Tân Hải | khớp | dấu chấm cuối |
| tb243_r157 | 15 | Xã Đất Đỏ | khớp |  |
| tb243_r166 | 17 | Đặc khu Côn Đảo | khớp | ô điện thoại trống |

## 5. Giới hạn

- Bản tải là bản lưu trên trang Sở Văn hóa và Thể thao, không phải cổng ban hành; thiếu 6 xã có thể do bản này, chưa đối chiếu bản ký gốc ([source_manifest.json](../../data/interim/annotation/sprint04/source_tb243_20261013_v1/source_manifest.json) `limits`). Muốn đủ 168 cần bản gốc — nguồn mới, không tự tải.
- Địa chỉ chỉ có hệ mới, dạng số nhà/đường (hoặc ấp, thôn, tổ) + phường/xã; **không có tên tỉnh/thành** (0/165 dòng chứa "Hồ Chí Minh"), không có quận/huyện. Mẫu rất đồng dạng (một mẫu cho cả 161 đơn vị) và là một document group; 165 dòng không tương đương 164 mẫu độc lập (điểm phụ của Chánh Hưng, Phú Định cùng một tòa nhà/đơn vị).
- 1 dòng (`tb243_r161`) còn ghi thêm phường cũ dạng số trong chuỗi địa chỉ, trước phường mới (giữ nguyên).
- `phone_removed` nghĩa là "một số điện thoại nằm trên dòng nguồn của bản ghi"; cột điện thoại bị lệch trong text layer nên **không** đồng nghĩa số đó thuộc bản ghi này.
- Không có gán nhãn span, không tách site/split, không so với corpus Sprint 3 (G2-4). Bản trích chưa qua kiểm gần-trùng với corpus.

## 6. Kiểm thử

`tests/test_tb243_extraction.py`: 30 test PASS — hàm thuần (khôi phục từ PDF chỉ áp dụng cho dòng trong danh sách cho phép và chỉ sửa từ hỏng, mặt nạ điện thoại và số nhà không bị nhầm, dấu thanh chỉ đổi ở âm tiết mở, ký tự hỏng, số trang, tên cột 1 dài nhất, trạng thái đuôi phường), một văn bản tổng hợp nhỏ (tiêu đề, ngắt dòng tên phường, cột 1 lệch, lỗi chính tả bị loại không sửa, đơn vị thiếu địa chỉ), và dữ liệu thật (số đếm 165/161/6 vắng, dòng khôi phục `r006` giữ chuỗi hỏng ở `address_raw`, không số điện thoại trong bất kỳ file đầu ra, cờ `phone_token_inside_address`, hợp đồng CSV utf-8-sig, chạy hai lần cho CSV giống từng byte, từ chối ghi đè). **Hằng số trong test chỉ là dữ liệu tổng hợp** (số điện thoại `028.0000000x`, địa chỉ "Đường Mẫu"); các test dữ liệu thật đọc nguồn lúc chạy. Đã grep: không còn số điện thoại thật nào trong `tests/`, `scripts/76*` và tài liệu này.
Toàn bộ bộ test sau gói: 539 test, 531 PASS / 8 SKIP / 0 FAIL (mốc ban đầu đo lại: 484 test, 476 PASS / 8 SKIP / 0 FAIL). (mốc ban đầu đo lại: 484 test, 476 PASS / 8 SKIP / 0 FAIL). Số tăng gồm 30 test của gói này và 25 test của phiên G3-3 (`tests/test_demo_pipeline.py`).
