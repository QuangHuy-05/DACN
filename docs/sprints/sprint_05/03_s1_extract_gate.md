# S1: trích nghị quyết và cổng đếm không nhãn

**Kết quả: GATE_PASS.** Có **75 dòng riêng biệt** thuộc điều kiện thiếu đa giác hoặc khớp tên có cờ rủi ro. Tổng hai nhánh là **76**, gồm **1 dòng trùng**. Có **44 dòng** trong nhóm này hiện chưa được PRIMARY+S1 trả đơn hoặc tập. Nguồn: [GATE], trường `total`, `a_plus_b` và `status`.

Đã dừng sau cổng. Chưa dựng đa giác, chưa chấm hệ mới. Không đọc hoặc chạy hệ trên tập S3. Không tải nguồn, cài thư viện, sửa nguồn gốc, commit hoặc stash.

## Nguồn số

- [EXT]: `data/interim/sprint05/s1/extraction_v1.json`. Có SHA-256 của từng PDF, bảng nguồn, bảng trích và bảng kiểm điều khoản.
- [TABLE]: `data/interim/sprint05/s1/layer2_provinces_v1.csv` và file `.sha256` kèm theo.
- [AUDIT]: `data/interim/sprint05/s1/clause_audit_v1.json`, `excluded_clauses_v1.json` và `partial_adjustments_v1.csv`.
- [QA]: `data/interim/sprint05/s1/manual_review_v1.json`. Mẫu gốc ở `manual_sample_v1.json`; ảnh đối chiếu ở `manual_review_images/`.
- [GATE]: `data/interim/sprint05/s1/gate_v1/gate.json`. Dấu vết theo dòng ở `gate_v1/rows.csv`. Chỉ file `gate.json` là kết quả cuối; file có chữ `draft` là bản nháp.
- [TEST]: `data/interim/sprint05/s1/test_results_v1.json`. Log riêng: `data/interim/agent_logs/s5_s1_pure_tests_20261120.log`. Log toàn repo: `data/interim/agent_logs/s5_s1_full_tests_final_20261120.log`.
- [CAT]: `data/interim/sprint05/s1/resolution_catalog.csv`; [LOG]: `data/raw/sprint05_s1_resolutions/download_log.csv`.
- Quy tắc: [kế hoạch](00_sprint5_plan.md), [dò nguồn](01a_s1_scouting.md), [A23/X6b](../sprint_04/64_a23_x6b_more_resolutions.md), cùng mã hiện hành của script `109`, `111`, `113`, `119`.

Các file chứa tên đơn vị, văn bản điều khoản và ảnh chỉ nằm ở thư mục trung gian nội bộ. Báo cáo công khai này chỉ có tên tỉnh, số hiệu văn bản và số đếm.

## Bảng nghị quyết

Đã đọc lớp chữ của **18 bản Công báo**, thuộc **10 tỉnh ưu tiên** theo tỉnh mới. Có **187 điều khoản nhập toàn bộ hợp lệ**, tương ứng **187 khóa kết quả khác nhau**. Cả **187 khóa** khớp chính xác bảng hành chính tại mốc trước cải cách. Nguồn: [EXT], `selected_sources`, `layer_rows`, `duplicate_keys`; [GATE], `whole_keys`, `whole_keys_in_edges`.

Bảng giữ các cột lớp nghị quyết hiện có: `province`, `district_2025`, `ward_2025`, `components`, `resolution`, `source`, `form`. Có thêm điều/khoản/điểm, trang PDF, tên file và SHA-256. Tên giữ dấu và loại đơn vị. Thành phần của trường hợp nhập vào một đơn vị có sẵn bao gồm cả đơn vị nhận. Không áp dụng bí danh tự sinh.

| Tỉnh mới ưu tiên | Nghị quyết UBTVQH15 | Nhập toàn bộ hợp lệ | Điều khoản cấp xã bị loại do một phần/phần còn lại | Kiểm mẫu khớp | Nguồn |
|---|---|---:|---:|---:|---|
| Hải Phòng | 1232, 1250 | 56 | 5 | 3/3 | [EXT], [QA] |
| Đà Nẵng | 1251, 1241 | 16 | 3 | 3/3 | [EXT], [QA] |
| Bắc Ninh | 1255, 1191 | 19 | 2 | 3/3 | [EXT], [QA] |
| Gia Lai | 1195, 1257 | 3 | 2 | 3/3 | [EXT], [QA] |
| Quảng Ninh | 1199 | 6 | 0 | 3/3 | [EXT], [QA] |
| Vĩnh Long | 1203, 1237, 1277 | 12 | 0 | 3/3 | [EXT], [QA] |
| Thanh Hóa | 1238 | 10 | 4 | 3/3 | [EXT], [QA] |
| Nghệ An | 1243 | 40 | 3 | 3/3 | [EXT], [QA] |
| Phú Thọ | 1282, 1287 | 25 | 0 | 3/3 | [EXT], [QA] |
| Cà Mau | 1252, 1254 | 0 | 4 | 3/3 | [EXT], [QA] |
| **Tổng** | | **187** | **23** | **30/30** | [EXT], [QA] |

Chi tiết theo tỉnh của văn bản, trước sáp nhập tỉnh:

| Tỉnh trong văn bản | Số nghị quyết UBTVQH15 | Nhập toàn bộ hợp lệ | Điều khoản cấp xã bị loại | Nguồn |
|---|---|---:|---:|---|
| Hải Phòng | 1232 | 29 | 4 | [EXT], `by_source_province` |
| Hải Dương | 1250 | 27 | 1 | [EXT], `by_source_province` |
| Đà Nẵng | 1251 | 8 | 3 | [EXT], `by_source_province` |
| Quảng Nam | 1241 | 8 | 0 | [EXT], `by_source_province` |
| Bắc Ninh | 1255 | 4 | 0 | [EXT], `by_source_province` |
| Bắc Giang | 1191 | 15 | 2 | [EXT], `by_source_province` |
| Gia Lai | 1195 | 1 | 2 | [EXT], `by_source_province` |
| Bình Định | 1257 | 2 | 0 | [EXT], `by_source_province` |
| Quảng Ninh | 1199 | 6 | 0 | [EXT], `by_source_province` |
| Vĩnh Long | 1203 | 5 | 0 | [EXT], `by_source_province` |
| Bến Tre | 1237 | 6 | 0 | [EXT], `by_source_province` |
| Trà Vinh | 1277 | 1 | 0 | [EXT], `by_source_province` |
| Thanh Hóa | 1238 | 10 | 4 | [EXT], `by_source_province` |
| Nghệ An | 1243 | 40 | 3 | [EXT], `by_source_province` |
| Phú Thọ | 1282 | 12 | 0 | [EXT], `by_source_province` |
| Vĩnh Phúc | 1287 | 13 | 0 | [EXT], `by_source_province` |
| Cà Mau | 1252 | 0 | 3 | [EXT], `by_source_province` |
| Bạc Liêu | 1254 | 0 | 1 | [EXT], `by_source_province` |

Đếm lại sau chuẩn hóa Unicode cho thấy **199** lần xuất hiện cụm “nhập toàn bộ”; cả **199** đều được truy vết tới điều khoản. Đây là số cụm từ, không phải số trường hợp được phép ghép. Bản dò nguồn ghi **198** và đã nêu đây là ước lượng chưa kiểm tay. Số mới lấy trực tiếp từ lớp chữ đã chuẩn hóa. Nguồn: [EXT], `phrase_reconciliation`; [01a](01a_s1_scouting.md), mục đếm cụm từ.

Loại riêng **23 điều khoản cấp xã** có một phần lãnh thổ hoặc phần còn lại sau điều chỉnh. Bảng kiểm còn giữ **4 điều khoản nhập cấp huyện** và **1 điều khoản điều chỉnh một phần cấp huyện**; chúng không vào bảng hợp đa giác cấp xã. Nguồn: [AUDIT], trường `form`. Chỉ thay loại đơn vị mà không nhập cũng không được tính là điều khoản nhập toàn bộ. Luật này theo [A23/X6b](../sprint_04/64_a23_x6b_more_resolutions.md).

SHA-256 của [TABLE]:

```text
99992366f0114e309aaca150b886ec60aff9b0960fdf2ad7ffdc6477e32abbdd
```

## PDF bỏ qua

Các bản ký số UBTVQH15 sau không có lớp chữ điều khoản: **1191, 1195, 1199, 1203, 1232, 1237, 1238, 1241, 1243, 1250, 1251, 1252, 1254, 1255, 1257, 1277, 1282, 1287**. Đã bỏ qua **18 file** này và dùng bản Công báo tương ứng có lớp chữ. Không OCR hoặc đọc ảnh để chép bản quét. Nguồn: [EXT], `inventory`, đối chiếu [LOG].

Ngoài phạm vi đợt này, **10 bản UBTVQH14** đã tải cũng không có lớp chữ điều khoản: **786, 788, 813, 828, 831, 856, 859, 860, 868, 872**. Bản **863/UBTVQH14** có chữ nhưng thuộc đợt cũ nên không trích. Nguồn: [EXT], `inventory`; [CAT], `period`.

## Kiểm tay mẫu

Chọn **3 điều khoản mỗi tỉnh ưu tiên**, bằng seed **20261120**, trên danh sách đã sắp xếp theo số nghị quyết và điều khoản. Tổng **30 mẫu**, gồm **24 nhập toàn bộ** và **6 điều khoản loại trừ**. Cà Mau không có điều khoản nhập toàn bộ hợp lệ nên mẫu của tỉnh này là các điều khoản loại trừ. Nguồn: [QA], `seed`, `forms`, `by_priority`.

Implementer đối chiếu trực quan ảnh trang PDF với bản trích. Đã kiểm tên tỉnh, huyện, đơn vị kết quả, thành phần, điều/khoản/điểm, trang và việc loại điều chỉnh một phần. Các dòng nhập toàn bộ còn được đối chiếu với dòng CSV tương ứng. Kết quả cuối **30/30 khớp**, **0 sai khác còn mở**. Đây là kiểm của implementer, chưa phải kiểm độc lập của chủ dự án. Nguồn: [QA], từng bản ghi và SHA-256 ảnh đối chiếu.

## Cổng không nhãn

Dùng lại dump phát triển và đường đọc của script `119`. Bỏ ngay các trường chấm điểm cũ. Chỉ giữ các trường đầu vào được phép và mặt nạ tập chính đã đóng băng. Không nối đáp án, không đọc bảng kiểm nhãn, không gọi scorer hoặc thay đổi tập mẫu.

Tập ứng viên được dựng lại bằng mã đơn vị mới đã suy ra từ địa chỉ mới, rồi tra mọi cạnh nguyên tử tương ứng trong bảng sáp nhập. Tập này khớp ứng viên trong dump ở toàn bộ **2.476 dòng**, **0 sai khác**. Nguồn: [GATE], `total.rows`, `candidate_reconstruction`, `candidate_mismatches` và SHA-256 các dump/bảng nguồn.

Mỗi nhánh chỉ đếm một lần cho mỗi dòng:

- **(a):** tồn tại ứng viên là kết quả nhập toàn bộ trong [TABLE], nhưng không có đa giác `RESOLVED`/`BUILT_VALID` có WKB trong danh mục v6.
- **(b):** tồn tại ứng viên như trên có đa giác v6 với `cause=AT_RISK`. Cờ này do đường khớp tên của script `109` tạo; không phải bằng chứng đa giác chắc chắn sai.
- **Chưa trả:** PRIMARY không trả đơn và tập rỗng. Tập có một phần tử được tính là đã có thông tin, như PRIMARY+S1 hiện hành.

Chỉ chạy lại luật PRIMARY đã đóng băng trên dump phát triển để đếm trạng thái đầu ra. Không dùng đúng/sai, đáp án hoặc mức tăng độ chính xác.

| Bộ | Dòng tập chính | (a) thiếu | (b) AT_RISK | Cả hai | Hợp riêng biệt | PRIMARY+S1 chưa trả, toàn bộ | Chưa trả trong hợp | Nguồn |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| TB729 | 188 | 0 | 0 | 0 | 0 | 103 | 0 | [GATE], `by_dataset.tb729` |
| A15 | 331 | 5 | 5 | 0 | 10 | 96 | 5 | [GATE], `by_dataset.a15` |
| A19 | 536 | 8 | 9 | 0 | 17 | 235 | 12 | [GATE], `by_dataset.a19` |
| A24 | 875 | 23 | 7 | 0 | 30 | 377 | 18 | [GATE], `by_dataset.a24` |
| C1 | 546 | 13 | 6 | 1 | 18 | 245 | 9 | [GATE], `by_dataset.c1` |
| **Tổng** | **2.476** | **49** | **27** | **1** | **75** | **1.056** | **44** | [GATE], `total` |

Theo tỉnh mới ưu tiên. Các cách ghi tên tỉnh được gộp theo tên chính thức của mã đơn vị mới trong bảng hành chính.

| Tỉnh mới | Dòng tập chính | (a) | (b) | Cả hai | Hợp riêng biệt | Chưa trả, toàn tỉnh | Chưa trả trong hợp | Nguồn |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Hải Phòng | 109 | 14 | 8 | 1 | 21 | 70 | 18 | [GATE], `by_province` |
| Đà Nẵng | 83 | 8 | 0 | 0 | 8 | 19 | 0 | [GATE], `by_province` |
| Bắc Ninh | 66 | 7 | 0 | 0 | 7 | 35 | 1 | [GATE], `by_province` |
| Gia Lai | 61 | 0 | 11 | 0 | 11 | 19 | 6 | [GATE], `by_province` |
| Quảng Ninh | 67 | 0 | 0 | 0 | 0 | 34 | 0 | [GATE], `by_province` |
| Vĩnh Long | 50 | 1 | 8 | 0 | 9 | 34 | 4 | [GATE], `by_province` |
| Thanh Hóa | 49 | 1 | 0 | 0 | 1 | 41 | 1 | [GATE], `by_province` |
| Nghệ An | 53 | 11 | 0 | 0 | 11 | 31 | 11 | [GATE], `by_province` |
| Phú Thọ | 73 | 7 | 0 | 0 | 7 | 38 | 3 | [GATE], `by_province` |
| Cà Mau | 34 | 0 | 0 | 0 | 0 | 22 | 0 | [GATE], `by_province` |

Các tỉnh còn lại có **0 dòng** thuộc hợp điều kiện. Phân tổ giao giữa bộ dữ liệu và tỉnh được giữ đầy đủ ở `by_dataset_province`. Nguồn: [GATE].

Ngưỡng khai báo là **30 dòng**. Tổng **49 + 27 = 76** vượt ngưỡng. Để tránh đếm trùng, script còn áp ngưỡng lên hợp **75 dòng riêng biệt** và vẫn PASS. Nguồn: [GATE], `threshold`, `a_plus_b`, `gate_count`. Đây chỉ là cổng tiềm năng dữ liệu. Chưa xác minh có dựng được đa giác hoặc cải thiện được câu trả lời cho các dòng này.

## Mã và kiểm thử

Mã mới: `scripts/120_s1_resolution_layer.py`, `src/evaluation/s5_resolution_layer.py`, `tests/test_s5_resolution_layer.py`. Chỉ có trích và cổng đếm. CSV được xuất UTF-8-sig; khóa kết quả không trùng. Nguồn: [TABLE], [EXT].

Lệnh trích trên Python Windows:

```powershell
python -I -B scripts/120_s1_resolution_layer.py --extract
```

Lệnh trong môi trường WSL đã chỉ định:

```bash
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python scripts/120_s1_resolution_layer.py --gate
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_s5_resolution_layer -v
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

`--extract` tái tạo bảng và danh sách mẫu cần kiểm. Biên bản kiểm tay được lưu riêng. `--gate` từ chối ghi đè kết quả cổng đã có.

| Kiểm tra | Kết quả | Nguồn |
|---|---|---|
| Test hàm thuần riêng | **11/11 PASS** | [TEST], `pure` |
| Toàn repo trong `~/.venv_dacn` | **1.177 test; 5 FAIL / 14 ERROR / 9 SKIP** | [TEST], `full` |
| Đối chiếu lỗi giữa hai lần chạy trong phiên | Không thêm mã lỗi; cùng **19** lỗi | [TEST], `same_known_failure_ids_as_first_run` |

Toàn repo không xanh. Cơ cấu lỗi đúng mức môi trường đã được cho phép trong yêu cầu. Danh sách tên test và traceback nằm trong [TEST] và log; không sửa môi trường hoặc các file ngoài phạm vi để xử lý chúng.

Trạng thái bàn giao: bảng nghị quyết và cổng đếm đã xong. Dừng tại đây theo phạm vi giao việc.
