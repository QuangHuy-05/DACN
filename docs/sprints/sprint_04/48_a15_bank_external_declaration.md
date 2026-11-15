# 48. Gói A15 — khai báo trước chấm: bộ kiểm tra ngoài thứ hai cho T2 mới → cũ từ phụ lục đổi địa chỉ chi nhánh ngân hàng

**Ngày khai báo:** 04/11/2026, trước khi trích bản chép, chạy hệ hay đọc đáp án. Tài liệu này được commit trước mọi bước đó; commit là mốc thời gian của khai báo. **Kế hoạch gốc:** P1 của research [47](47_research_t2_external_plan.md). **Phép tải nguồn:** quyết định 18 của [24](24_owner_decisions_20261015.md).

## 1. Câu hỏi

Các hệ T2 mới → cũ đã đóng băng ở A14 có giữ được độ chính xác khi trả lời trên một bộ địa chỉ thứ hai không lấy từ OSM, có tên đường, ở nhiều tỉnh, và lớn hơn TB729 không? Đầu lọc LEN-SHARE có chuyển giao không?

TB729 không còn dùng được làm kiểm tra ngoài, vì lỗi của nó đã được đọc từng dòng (báo cáo 46, mục 5). A15 là bộ kiểm tra ngoài sạch đầu tiên sau A14.

## 2. Nguồn

| Mã | Nguồn | Dạng | Dùng |
|---|---|---|---|
| S1 | Techcombank, QĐ 0418/2025, phụ lục "Danh sách chi nhánh, phòng giao dịch thay đổi địa chỉ nhưng không phát sinh thay đổi địa điểm" | PDF scan, 20 trang | Có |
| S2 | VIB, "Danh sách địa chỉ các chi nhánh và phòng giao dịch của VIB tại 25 tỉnh, thành" từ 01/07/2025 | PDF có lớp chữ, 27 trang | Có |
| — | Techcombank, thông báo PGD tại Hà Nội | 3 điểm, đổi phường trong hệ cũ, không phải cải cách 2025 | Loại |
| — | Sacombank, NQ 0153.2026 | Địa chỉ "hiện hữu" đã thuộc hệ mới; số nhà đổi | Loại |
| — | VPBank | Chỉ có hội sở | Loại |
| — | Vietcombank | Chỉ đổi "tỉnh" thành "thành phố", hoặc chuyển địa điểm thật | Loại |

File, SHA-256 và URL ghi trong `data/raw/bank_notices/SOURCE.md` (gitignored).

**Đã xem trước khai báo:** định dạng của S1 (trang 2 và 12) và S2 (trang 1), khoảng 26 dòng. Không hệ nào được chạy trên các dòng này, và không tham số nào được chọn: mọi tham số đã đóng băng ở A14.

## 3. Trích bản chép

- **S2:** trích bằng máy từ lớp chữ (PyMuPDF), không sửa tay. Cột "Địa chỉ đầy đủ hiện tại" là `old_text`, cột "Địa chỉ đầy đủ từ 1/7/2025" là `new_text`.
- **S1:** đọc ảnh (`AI_VISUAL_TRANSCRIPTION`, như TB729). Cột "ĐỊA CHỈ HIỆN TẠI" là `old_text`, cột "ĐỊA CHỈ MỚI" là `new_text`.
- **Mỗi dòng gồm:** `row_id`, `source`, `page`, `stt`, `unit_name`, `old_text`, `new_text`, `extraction_method`.
- **Nơi lưu:** `data/interim/annotation/sprint04/bank_branches_s4_v1/` (gitignored).

## 4. Đầu vào của hệ và đáp án (luật khai báo, không sửa tay)

- **Đầu vào của hệ:** chỉ `new_text`.
  - Tỉnh mới là đơn vị cấp tỉnh cuối cùng ("tỉnh X", "thành phố X", "TP. X").
  - Phường mới là cụm "phường|xã|đặc khu <tên>" cuối cùng trước tỉnh.
  - Số nhà và tên đường lấy từ phần đầu, theo bộ tách của A14 (`parse_new`).
  - Chữ viết tắt được mở rộng theo một bảng cố định ghi trong mã: TP./Tp. → Thành phố, Q. → Quận, P. → Phường, TX. → Thị xã.
  - Tên toà nhà, tầng, "một phần diện tích…" ở đầu được bỏ, nếu sau đó có cụm "số <nhà> <đường>".
- **Đáp án:** từ `old_text` lấy phường/xã cũ cuối cùng, quận/huyện/thị xã/thành phố thuộc tỉnh cũ đứng ngay sau, và tỉnh cũ cuối cùng. Ba trường phải khớp **đúng một** đơn vị cũ trong `edges.csv` ở N2 (có thử dấu thanh kiểu kia như A14). Nếu không thì `NOT_RESOLVED`, loại và đếm.
- **Bộ lọc dữ liệu chấm**, áp đều cho mọi hệ và đếm số dòng bị loại:
  1. `SAME_SITE`: số nhà và tên đường (sau chuẩn hoá) của `old_text` và `new_text` phải giống nhau. Khác nhau thì là `ADDRESS_CHANGED`, ra khỏi bộ chính.
  2. Phường mới tra được trong bảng; không tra được thì `NO_NEW_WARD`.
  3. Đáp án phải nằm trong tập phường cũ ứng viên của phường mới; không thì `NEW_WARD_INCONSISTENT`, tức ngân hàng ghi phường mới không khớp bảng hoặc chép sai.
  4. **Bộ chính:** dòng có ≥ 2 phường cũ ứng viên. Dòng chỉ có 1 ứng viên là hiển nhiên, báo riêng ở độ nhạy.
- **Cụm:** mã phường mới.
- **Trùng địa điểm:** cùng (phường mới, số nhà, tên đường) xuất hiện ở cả hai ngân hàng thì giữ dòng đầu theo `row_id` trong bộ chính; độ nhạy giữ cả hai.

## 5. Hệ và tham số (đóng băng)

- **Tám hệ của A14, đúng tham số** trong `t2_tb729_external_20261104_v1/tables/a14_frozen_parameters.csv`: DEFAULT-MAIN, ABSTAIN, GEOM, INDEX+GEOM, CONSENSUS, CONSENSUS+POINT+HN-AXIS, VOTE-AXIS, INDEX+GEOM+HN-OVERRIDE.
- **SHA-256 lúc khai báo:**
  - `a14_frozen_parameters.csv`: `d7fbe8723e8d92db53b68ae34ea87281e86f4622960d50bf692fe12c47c0bb64`
  - `scripts/95_run_t2_tb729_external.py`: `be25ffda40b937dd51f1f1fac5b57cb6d1c38bd47212f9e6f1592038985c32ad`
- Không thêm hệ, không chỉnh tham số, không chọn gì trên A15.
- **Lớp dữ liệu:**
  - Chỉ mục OSM, điểm láng giềng và đa giác phường mới P1: như A14.
  - Đa giác phường cũ GADM: như A8 v3.
  - Hình học đường: dựng cho các tên đường của A15 như cách dựng của TB729, mốc ≤ 30/06/2025, ở `data/interim/osm/bank_streets_s4_v1/`.
- **Rò rỉ:**
  - L1 bỏ phần tử snapshot có chuỗi trùng `old_text`/`new_text`.
  - L2 (chính) bỏ thêm phần tử trùng cặp (số nhà, tên đường) của chính điểm giao dịch.
  - Như A14.

## 6. Thứ tự bắt buộc

1. **Trích bản chép**, rồi đếm không nhãn: số dòng, tách được phường mới, có tên đường, số ứng viên. Bước này **chưa đọc đáp án**.
2. **Chạy tám hệ chỉ trên `new_text`.** Ghi câu trả lời, chưa chấm.
3. **Gói kiểm mù cho chủ dự án** (như P0), gồm:
   - mọi dòng có ít nhất một hệ biết từ chối trả lời;
   - 20 dòng ngẫu nhiên trong số còn lại (seed 20261104).

   Gói không hiển thị câu trả lời của hệ. Dòng nào chủ dự án ghi SAI thì sửa bản chép theo ghi chú, trước khi chấm.
4. **Chấm một lần.** Lỗi mã phát hiện sau đó thì chạy v2 có ghi lý do, giữ v1.

## 7. Chỉ số và tiêu chí

- **Mỗi hệ:**
  - số trả lời, số đúng, số lỗi im lặng, độ phủ;
  - độ chính xác khi trả lời, kèm CI cụm (bootstrap B = 10.000, seed 20261014).
- **Tiêu chí chính, chuyển giao:** chênh lệch Data 07 − A15 bằng bootstrap cụm hai mẫu (cách của A14b).
  - Kết luận là `DATA07_HIGHER`, `NOT_DISTINGUISHABLE` hoặc `A15_HIGHER`.
  - Hệ trả lời dưới 150 dòng của bộ chính thì ghi thêm `UNDERPOWERED`.
- **Giả thuyết khai báo:**
  - **H-A15-1, LEN-SHARE không chuyển giao:** CI ghép cặp của Δ lỗi im lặng, CONSENSUS so với INDEX+GEOM, chứa 0. Bác bỏ nếu CI nằm hẳn dưới 0.
  - **H-A15-2, độ chính xác khi trả lời thấp hơn Data 07:** đánh giá cho INDEX+GEOM. Ủng hộ nếu kết luận là `DATA07_HIGHER`; không kết luận nếu `NOT_DISTINGUISHABLE`.
- **Độ nhạy:** L1; tất cả dòng (kể cả 1 ứng viên); theo nguồn (S1, S2); giữ cả dòng trùng địa điểm; theo tỉnh có ≥ 30 dòng.
- **Bối cảnh, không kết luận:** so A15 với TB729.

## 8. Giới hạn đã biết khi khai báo

- Chi nhánh ngân hàng nằm trên trục chính và ở đô thị, như trụ sở của TB729. Loại lỗi "đường vắt ranh giới" dự kiến vẫn còn.
- Phường mới do ngân hàng tự ánh xạ. Phường bị tách có thể bị ghi theo đích mặc định; bộ lọc 3 bắt một phần.
- S1 là bản scan, đọc bằng ảnh, nên cần bước 3 (người kiểm).
- Chỉ mục, điểm và đường vẫn từ OSM; chỉ đáp án là độc lập.

## 9. Sửa đổi 1 (08/11/2026): thêm hệ A17, khai báo trước khi đọc đáp án A15

**Bối cảnh:** gói A17 (báo cáo [54](54_a17_pipeline_fixes_results.md)) được làm sau khai báo gốc. Đến thời điểm ghi sửa đổi này, **chưa hệ nào được chấm trên A15**. Người kiểm mù đã xong 140/140 dòng ở giai đoạn 3 (cả 140 ĐÚNG), nhưng kết quả đó chỉ là kiểm bản chép, không phải chấm hệ.

1. **Hệ A17 thêm vào A15:**
   - Gồm các hệ của bảng TRANSFER (A14), chạy với hai sửa đổi đã giữ ở báo cáo 54:
     - khôi phục đa giác GADM bỏ loại đơn vị (P-1);
     - chuẩn hoá tên đường theo danh mục tên OSM (P-2/P-3).
   - Cộng thêm **INDEX+GEOM+B1** và **VOTE-AXIS+B1**: B1 trả lời dòng thôn khi đúng một tên đơn vị cũ ứng viên có trong chuỗi.
   - Không dùng lớp ngõ (P-5) và lớp chẵn/lẻ (P2).
   - Tham số đóng băng **lại** trên Data 07 đã dựng với các sửa đổi (`scripts/102` `rebuild_data07`), cùng mục tiêu chọn của A14. Không chọn gì trên A15.
   - Mã: `scripts/99_run_t2_bank_external.py --system-set a17`. Bộ A14 chạy như khai báo gốc (`--system-set a14`).
2. **Không đổi so với khai báo gốc:**
   - dòng, đáp án, bộ lọc (kể cả SAME_SITE so bản chép gốc, không so tên đã chuẩn hoá);
   - bộ chính, cụm, bộ lọc rò rỉ (cộng cặp số nhà + tên đường đã chuẩn hoá vào L2);
   - tiêu chí hai phía, ngưỡng `UNDERPOWERED` 150.
3. **Kiểm mù bổ sung:**
   - Danh sách: các dòng mà một hệ A17 biết từ chối (hoặc B1) trả lời nhưng chưa nằm trong 140 dòng đã kiểm. Chọn không nhãn, ghi một lần vào `check_rows_a17_supplement.csv`.
   - Chủ dự án kiểm bằng gói như giai đoạn 3.
   - Bước chấm từ chối chạy khi kết quả kiểm chưa phủ đủ cả hai danh sách.
4. **Chấm:**
   - Bộ A14 và bộ A17 chấm **một lần mỗi bộ**, sau khi kiểm bổ sung xong.
   - Kết luận chuyển giao báo riêng cho từng bộ.
   - So A17 với A14 trên A15 là so ghép cặp **mô tả**: A17 được thiết kế sau A14, nên không có kết luận "cải thiện" khai báo trước.
5. **Sửa đổi luật tách địa chỉ sau khai báo gốc** (ghi lại để minh bạch). Các luật dưới đây được thêm sau khi xem bản chép, nhưng trước khi có câu trả lời của bất kỳ hệ nào; chúng chỉ ảnh hưởng việc dòng nào được chấm:
   - tách chữ dính ("phườngX", "Số125", "thành phố. X");
   - nhận "184 A" là số nhà;
   - giữ "(Số 124)" thành một đoạn;
   - so "Lũy"/"Luỹ" như nhau trong SAME_SITE;
   - thêm "khu phố"/"KP N" vào danh sách bỏ qua khi tìm tên đường;
   - lấy tên đường đứng sau "và số …".
6. **SHA-256 lúc ghi sửa đổi:** ghi trong bảng dưới.

| File | SHA-256 |
|---|---|
| `scripts/99_run_t2_bank_external.py` | `754193b87827add4e0bc262530fd5cae3d1ff9e3e4274f664835764f88aac020` |
| `scripts/102_run_t2_a17_pipeline_fixes.py` | `d2ff0c8dec2da635a7c2d19397f1cf7d11301bb661d4ded50d2120909262fcb2` |
| `src/evaluation/t2_a17_fixes.py` | `97b22a565f49e86b852083e3ce4ec20bbd39d3acb8f872656b2455910ffe6ec5` |
| `src/evaluation/t2_external_bank.py` | `b232263e613ea00794cf3da76a9b99b5acde47d72ac306a4516b421cd1157cb4` |
