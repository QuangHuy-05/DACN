# 57. Gói A19, khai báo trước chấm: tập kiểm tra ngoài thứ ba (phụ lục VietinBank và Sacombank) để chấm hệ A18 một lần

**Ngày khai báo:** 09/11/2026. Khai báo được ghi trước khi chép bất kỳ dòng nào, trước khi chạy hệ và trước khi đọc đáp án.
**Phép tải:** quyết định 19 của [24](24_owner_decisions_20261015.md).
**Hệ được chấm:** A18 (báo cáo [56](56_a18_coverage_results.md)).

## 1. Nguồn (đã tải; `data/raw/bank_notices_a19/`, gitignored)

| Mã | Nguồn | Dạng | Quy mô | SHA-256 |
|---|---|---|---|---|
| V | VietinBank, "Phụ lục thay đổi địa chỉ trụ sở CN, PGD, VPĐD, ĐVSN sau sắp xếp đơn vị hành chính", đính kèm QĐ …/QĐ-TGĐ-NHCT-NS1 tháng 06/2025; thông báo ngày 03/07/2025 ghi rõ "không phát sinh thay đổi địa điểm" ([trang](https://www.vietinbank.vn/vietinbank-thong-bao-ve-viec-thay-doi-dia-chi-tru-so-cac-don-vi-mang-luoi-sau-sap-xep-don-vi-hanh-chinh-20250703100538-00-html)) | PDF scan 70 trang, chia theo 34 tỉnh mới. Cột: tên đơn vị, "Địa chỉ trụ sở (hiện tại)", "Địa chỉ trụ sở (mới)" | Khoảng 1.000 dòng | `9840bb27…c5bd8` |
| S | Sacombank, phụ lục "Danh sách chi nhánh, phòng giao dịch thay đổi địa chỉ" kèm NQ 95/2025/NQ-HĐQT ngày 04/07/2025; cột "Địa chỉ thay đổi (không thay đổi địa điểm)" ([trang](https://www.sacombank.com.vn/trang-chu/tin-tuc/thong-bao/2025/thong-bao-thay-doi-dia-chi-cac-diem-giao-dich.html)) | PDF scan 56 trang (bảng ở trang 3–56). Cột: STT, tên gọi, "Địa chỉ hiện hữu", "Địa chỉ thay đổi" | 536 dòng (STT 00–535) | `9fc7f82a…cd61c`* |

\*SHA-256 đầy đủ: V `9840bb2727dace86b7d7af97a5670b714d6920dec482c1a845f05543547c5bd8`, S `9fc7f82a5e9b587e62172158b6f602f612525b77b81fffe35fb25b45b22cd61c`.

**Đã xem trước khai báo:** trang 1–2 và 70 của V; trang 1, 3, 4 và 56 của S. Mục đích là kiểm định dạng (khoảng 60 dòng). Chưa hệ nào chạy trên các dòng này.

**Nguồn bị loại:**
- BIDV Gia Định: đổi phường tháng 02/2025, chưa phải cải cách 07/2025.
- Đà Nẵng TB 73: không có địa chỉ cũ.
- Sacombank NQ 0153.2026: địa chỉ "hiện hữu" đã thuộc hệ mới.

## 2. Mẫu trang (máy không có OCR; chép bằng đọc ảnh nên lấy mẫu)

- **Cách chọn:** `random.Random(20261109)`. Lấy 24 trang của V trong 1–70, rồi 26 trang của S trong 3–56.
  - **V:** 1, 7, 11, 12, 14, 18, 20, 21, 24, 28, 30, 32, 38, 42, 48, 53, 54, 55, 56, 57, 59, 63, 69, 70.
  - **S:** 5, 8, 11, 13, 14, 15, 16, 19, 22, 23, 25, 28, 29, 32, 33, 39, 40, 42, 43, 44, 45, 47, 48, 49, 51, 53.
- **Ước lượng:** khoảng 360 + 260 = 620 dòng thô. Sau bộ lọc của A15 còn khoảng 500 dòng chính, đủ để hệ chính trả lời > 150 dòng (SUY LUẬN theo độ phủ đơn 0,33 trên A15).
- Chép **mọi dòng** của các trang đã chọn. Phương pháp `AI_VISUAL_TRANSCRIPTION`, như Techcombank ở A15.
- **Luật bổ sung** (ghi lúc 09/11/2026, sau khi chép trang V1 và V7, trước khi chạy hệ hay đọc đáp án):
  - Số dòng mỗi trang V khác nhau nhiều (V7 chỉ có 4 dòng). Nếu 50 trang trên cho < 600 dòng thô, rút **thêm trang** bằng cách tiếp tục chuỗi `random.Random(20261109)` đã dùng.
  - Thứ tự rút: xen kẽ, mỗi lượt lấy `sample` 1 trang của V chưa chọn rồi 1 trang của S chưa chọn.
  - Dừng khi đạt ≥ 600 dòng thô.
  - Luật chỉ dựa trên số dòng, không đọc đáp án.

## 3. Tách địa chỉ, đáp án, bộ lọc (không đổi so với A15)

- **Bộ tách:** dùng `src/evaluation/t2_external_bank.py` như lúc khai báo (SHA-256 `b232263e…7cb4`), cùng luật đáp án và bộ lọc của báo cáo 48 và Sửa đổi 1:
  - đáp án RESOLVED;
  - SAME_SITE;
  - có phường mới;
  - phường mới nhất quán với đáp án;
  - ≥ 2 ứng viên;
  - mỗi địa điểm một dòng.
- **Sửa bộ tách:** nếu cần sửa cho định dạng mới, phải ghi thành sửa đổi trong file này **trước khi chạy hệ**, đếm không nhãn và không đọc đáp án.
  - **Sửa đổi 1 (09/11/2026, ghi sau khi chép xong 612 dòng thô, trước khi chạy hệ và trước khi đọc đáp án):** ở trang V42, phụ lục VietinBank viết `"Tỉnh Thanh Hoá"` (dấu kiểu mới `oá`) ở 11 dòng cột địa chỉ mới, trong khi bảng chuẩn viết `"Tỉnh Thanh Hóa"` (`óa`). Hàm `parse_old_gold` của `t2_external_bank.py` đã thử `tone_variants(province)`, nhưng `X.new_candidates` và `table.match_new` chỉ thử `tone_variants(ward)`. Khi tra phường mới cho A19, thử thêm `tone_variants(q.province)` (giữ nguyên `src/evaluation/t2_external_bank.py` ở SHA-256 `b232263e…7cb4`). Đếm không nhãn trên 612 dòng thô: số dòng khớp phường mới tăng từ 598 lên 609 (còn 2 dòng `NO_MATCH` là `Xã Đăk Đoa`, `Xã Đắk Hà` và 1 dòng `NON_ATOMIC` là `Đặc khu Côn Đảo`).
- **Loại trùng với các tập đã dùng:** dòng có cùng (phường mới, số nhà, tên đường) với một dòng của A15 hoặc TB729 thì bỏ khỏi bộ chính. Đây là phép đếm không nhãn.
- **Cụm:** mã phường mới.

## 4. Hệ (đóng băng)

- **Cấu hình `full` của A18:**
  - nền A17: khôi phục GADM bỏ loại đơn vị và chuẩn hoá tên đường;
  - chọn tham số theo mục tiêu "nhiều câu trả lời nhất với rủi ro ≤ 10%" trên Data 07;
  - dựng đa giác phường mới bằng phép hợp (H2);
  - B1 cho địa chỉ không có đường;
  - trả lời dạng tập: 2–3 phường cũ mà đường chạm, dải 50 m, chiều dài ≥ 30 m, chỉ khi hệ từ chối.
- **Tham số đóng băng** dựng lại tất định từ Data 07, như ở `data/interim/evaluation/a18_coverage_20261109/full_bank.json` (SHA-256 `a4da43a4…8fce`).
- **Mã lúc khai báo:**
  - `src/evaluation/t2_a18_coverage.py`: `c55338c1…9c2c`;
  - `scripts/103_run_t2_a18_coverage.py`: `900ab191…b106`.
- **Hệ báo cáo:**
  - **VOTE-AXIS+B1 (hệ chính, ưu tiên độ phủ)**;
  - CONSENSUS (an toàn);
  - GEOM;
  - INDEX+GEOM+B1;
  - mỗi hệ cả câu trả lời đơn lẫn câu trả lời dạng tập.
- **Đối chiếu:** cấu hình `ref` (A17, mục tiêu chọn cũ, không H2), chỉ để mô tả.
- Không chọn hay chỉnh gì trên A19.

## 5. Thước đo và tiêu chí (khai báo trước)

**Thước đo cho mỗi hệ:**
- **Câu trả lời đơn:** số trả lời / đúng / lỗi im lặng, độ phủ, độ chính xác khi trả lời kèm CI cụm (bootstrap B = 10.000, seed 20261014).
- **Câu trả lời dạng tập:**
  - số dòng có tập;
  - **tỷ lệ tập chứa đáp án** kèm CI cụm;
  - kích thước tập trung bình;
  - **độ phủ thông tin** = (đơn + tập) / số dòng;
  - tỷ lệ đúng tính cả đơn lẫn tập.

**Tiêu chí cho hệ chính VOTE-AXIS+B1:**

| Mã | Phát biểu | Đạt khi |
|---|---|---|
| H-A19-1 | Độ chính xác khi trả lời đơn chấp nhận được | Cận dưới CI cụm ≥ 0,80 |
| H-A19-2 | Câu trả lời dạng tập đáng tin | Tỷ lệ tập chứa đáp án ≥ 0,95 (ước lượng điểm) và cận dưới CI cụm ≥ 0,90 |
| H-A19-3 | Độ phủ thông tin đủ cao | ≥ 0,45 |
| H-A19-4 (so với Data 07) | Chênh lệch Data 07 − A19 của độ chính xác khi trả lời đơn | Báo `DATA07_HIGHER` / `NOT_DISTINGUISHABLE` / `A19_HIGHER` (bootstrap cụm hai mẫu như A14b); `UNDERPOWERED` nếu < 150 câu trả lời đơn |

## 6. Thứ tự bắt buộc

1. Chép các trang đã chọn, rồi đếm không nhãn.
2. Chạy hệ **chỉ trên địa chỉ mới**, chưa đọc đáp án.
3. **Kiểm mù:** mọi dòng có câu trả lời đơn **hoặc câu trả lời dạng tập** của ít nhất một hệ đã khai báo, cộng 20 dòng ngẫu nhiên (seed 20261109). Dòng chủ dự án ghi SAI thì sửa bản chép trước khi chấm.
4. Chấm **một lần**. Lỗi mã phát hiện sau đó thì chạy v2 có ghi lý do, giữ v1.

**Ghi chú thực hiện (09/11/2026):**
- Chủ dự án kiểm mù xong 266/266 dòng, cả 266 dòng DUNG.
- Lần chạy chấm đầu bị dừng tay trước khi tạo thư mục kết quả và trước khi tính số nào. Lý do: đọc mã thấy `scripts/104` lấy `single_accuracy` và `set_hit_rate` từ `A.set_metrics`, nhưng hàm này chỉ trả số đếm, nên sẽ lỗi `KeyError`.
- Đã sửa bằng hàm `with_rates` trong script 104 (đúng/trả lời và tập trúng/số tập). Không sửa module đã khai báo `t2_a18_coverage.py` (SHA-256 vẫn `c55338c1…`), không đổi hệ, tham số hay tiêu chí.
- v1 là lần chấm đầu tiên có số.

## 7. Giới hạn đã biết

- Chi nhánh ngân hàng nằm trên trục chính, nên trùng loại địa chỉ với A15.
- Phường mới do ngân hàng tự ánh xạ.
- Bản chép đọc ảnh cần người kiểm.
- Chỉ mẫu trang, không phải toàn bộ.
- A19 sẽ là tập kiểm tra ngoài **sạch cuối cùng** hiện có. Sau khi chấm, nó cũng thành tập phát triển.
