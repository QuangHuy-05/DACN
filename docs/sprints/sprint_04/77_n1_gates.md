# 77. Cổng khả thi N1 trên tập phát triển gộp

Ngày: 15/11/2026. Thực hiện theo [77p](prompts/77p_agent_prompt_n1_gates.md), [73 mục 3 và 5](73_n1_design_synthesis.md), [73a](73a_n1_design_opus.md) và [73d](73d_critique_gemini_on_opus.md).

**Kết luận: chỉ nhánh tập + hiệu chỉnh.** G3 trượt cả ba phép chia đã giao. Chưa hiện thực mô hình, chọn ngưỡng hay chạy đánh giá hệ mới. Kết luận này chỉ cho phép chuẩn bị khai báo bản rút gọn; chưa chứng minh nhánh đó hiệu quả.

Nguồn mọi số đếm dưới đây: [`counts.json`](../../../data/interim/evaluation/n1_gates_20261115/counts.json), sinh bởi [`117_gate_t2_n1.py`](../../../scripts/117_gate_t2_n1.py). Các tỷ lệ trong báo cáo là phép chia từ số nguyên trong JSON. JSON lưu tham số PRIMARY và SHA-256 đầu vào; script kiểm lại hash trước khi ghi kết quả.

## Phạm vi và cách đếm

Bộ chính có 1.930 dòng: TB729 188, A15 331, A19 536, A24 875. Sau điều kiện `|C| ≥ 2`, còn 1.927 dòng: TB729 185, các bộ còn lại giữ nguyên (`sources`). Toàn bộ cổng dùng quần thể này. Cụm là mã phường mới, gộp cùng mã xuyên nguồn; có 795 cụm (`G5`). Không thêm tiền tố nguồn vào khóa cụm.

Chỉ đọc dump v6 có sẵn. PRIMARY được giải lại bằng `111.resolve_dump_without_gold`, với tham số A24 từ manifest đã hoàn tất; không chọn lại tham số trên tập gộp. Các trường đáp án và kết quả chấm lưu trong pickle được loại bằng danh sách trường cho phép trước khi gọi resolver. G1, G2, G5, G6 và phép chốt đặc trưng không truy cập đáp án. G3 và G4 đọc riêng đáp án phát triển sau khi đếm xong các cổng không nhãn. Đây là **cổng khả thi trên tập phát triển đã dùng nhiều lần**, không phải kết quả kiểm tra ngoài.

Đặc trưng dùng dải hình học 50 m và điều kiện chạm dài ít nhất 30 m, theo 73a. Tỷ lệ độ dài lấy độ dài trong ứng viên chia tổng độ dài các phường chạm, cùng cách `t2_a21_dev.shrink_set`; không chia theo độ dài đường trong phường mới. Hình học xác nhận chỉ mục ở mức ứng viên khi dòng đo được hình học và độ dài tại ứng viên lớn hơn không, theo 73d. Phép đếm khác biệt dùng số điểm thay `log1p` vì biến đổi đơn điệu giữ nguyên quan hệ bằng nhau và thứ hạng. Tiên nghiệm phường chính không được dùng để làm G1 qua.

B1 được trích riêng cho từng ứng viên bằng luật hiện hữu: tên thường là B1-BLOCK; tên dự án là phần khớp B1 nhưng bị B1-BLOCK bỏ. PLACE được định vị bằng danh mục `places.pkl` và đa giác dump; chỉ giữ kết quả SINGLE/SET của quy tắc hiện hữu. Đặc trưng được đếm cả ở dòng có đường, dù PRIMARY chỉ dùng nhánh B1/PLACE khi đủ điều kiện không đường; N1 xét bằng chứng ở mức ứng viên theo 73a.

## Chốt cách tách chỉ mục

Trên 236 dòng có điểm chỉ mục, 6 dòng cho cách tách khác nhau: **6/236 = 2,54% < 5%** (`feature_split`). Chọn **73a: tách theo dòng**. G1 đã áp dụng lựa chọn này. G2, phép chia G3(ii) và dấu hiệu G4 vẫn dùng xác nhận tại ứng viên vì đó là định nghĩa riêng trong 77p.

## Bảng cổng

| Cổng | Đếm từ JSON | Điều kiện | Kết quả |
|---|---|---|---|
| G1 | Có đường: 1.115/1.391 = 80,16% có đặc trưng phân biệt | Ít nhất 50% dòng có đường | PASS |
| G2 | 433 dòng, 231 cụm; gồm 50 tập một phường | Ít nhất 60 dòng và 10 cụm | PASS |
| G3 | Ba nhóm: 2/6; 5/15; 12/20 top-1 đúng | Có nhóm ít nhất 30 dòng, top-1 ít nhất 0,90 | **FAIL** |
| G4 | 34/58 lỗi đơn có dấu hiệu, trải 30 cụm | Ít nhất 10 lỗi và 10 cụm, theo 77p | PASS |
| G5 | 795 cụm; lớn nhất 17/1.927 = 0,88% dòng | Không cụm nào vượt 5% | PASS |
| G6 | Trích nguồn 8.703/8.838 lượt ứng viên có đa giác = 98,47% | Ít nhất 95% | PASS |

G1 theo tầng (`G1.strata`):

| Tầng | Dòng có đặc trưng phân biệt / số dòng | Tỷ lệ |
|---|---|---|
| Có đường và đo được hình học | 1.020/1.028 | 99,22% |
| Có đường, không đo được hình học | 95/363 | 26,17% |
| Không đường | 106/536 | 19,78% |

G2: tín hiệu phải có giá trị dương cho ít nhất một thành viên tập trả về và khác giữa các ứng viên trong `C`. Cách này cho phép đếm tập một phường như 77p yêu cầu: thành viên tập được phân biệt với ứng viên ngoài tập. Nếu hiểu chặt là chỉ so giữa thành viên trong tập trả về, còn 369 dòng ở 203 cụm; vẫn qua (`G2.strict_within_set_*`). Không cộng tiên nghiệm phường chính vào bể tranh chấp.

G3 chỉ xét PRIMARY trả tập từ hai phường trở lên (`G3.groups`). Không phá hòa bằng thứ tự hay đáp án. Mọi ứng viên được tín hiệu chọn phải nằm trong tập PRIMARY:

| Phép chia đã giao | Dòng | Cụm | Top-1 đúng | Tỷ lệ |
|---|---|---|---|---|
| (i) Độ dài trội ít nhất 0,7 và đứng đầu chỉ mục cùng ứng viên | 6 | 4 | 2 | 33,33% |
| (ii) Đúng một ứng viên có ít nhất hai điểm chỉ mục được hình học xác nhận | 15 | 9 | 5 | 33,33% |
| (iii) B1 khớp đúng một ứng viên trong tập | 20 | 18 | 12 | 60,00% |

Ở (i), cả cực đại độ dài và cực đại chỉ mục phải duy nhất, chỉ mục phải dương. Ở (ii), nếu nhiều ứng viên cùng đạt điều kiện thì không chọn ứng viên. Ở (iii), dùng hợp tên thường và tên dự án, đúng yêu cầu B1. Không thêm phép chia sau khi thấy đáp án.

G4 (`G4.by_sign`): chỉ mục không hình học có ở 9 lỗi; B1 tên dự án 5; PLACE mờ 1; đa giác khớp tên 23. Các dấu hiệu có thể chồng lấn, hợp là 34 lỗi ở 30 cụm. Đây là dấu hiệu **của dòng**: đa giác khớp tên tính khi bất kỳ ứng viên nào có nguồn `X6_CANON_*`, `X6_TYPEFREE` hoặc `X6_NUMERAL_*`; không khẳng định đa giác đó là nguyên nhân sai hay là ứng viên PRIMARY chọn. PLACE mờ chỉ tính loại quarter/suburb/residential có định vị SINGLE/SET. Chỉ mục không hình học tính tại ứng viên có điểm dương nhưng không được hình học xác nhận. Không dùng phép lọc này để sửa PRIMARY.

G5 (`G5.size_distribution`), phân bố số dòng/cụm:

| Cỡ cụm | Số cụm | Cỡ cụm | Số cụm |
|---|---|---|---|
| 1 | 370 | 9 | 7 |
| 2 | 205 | 10 | 5 |
| 3 | 69 | 11 | 1 |
| 4 | 37 | 12 | 1 |
| 5 | 36 | 13 | 1 |
| 6 | 28 | 14 | 2 |
| 7 | 14 | 16 | 1 |
| 8 | 17 | 17 | 1 |

G6 (`G6`): nguồn là `data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv`, nối bằng khóa hành chính cũ đầy đủ, chỉ nhận bản ghi RESOLVED/BUILT_VALID có `basis`. Giữ nguyên `basis` và cờ `cause=AT_RISK` từ đầu ra dựng có sẵn; không dựng lại hoặc suy đoán nguồn còn thiếu. Theo ứng viên duy nhất cũng trích được 2.828/2.886 = 97,99%; còn 58 ứng viên chưa có nguồn khả dụng, tương ứng 135 lượt. Cờ AT_RISK có ở 506 lượt ứng viên đã trích được nguồn; cờ này không đồng nghĩa tự động sai.

| Nguồn đa giác (`G6.basis_counts`) | Lượt ứng viên |
|---|---|
| GADM_EXACT_NAME | 6.693 |
| GADM_TYPE_FREE_UNIQUE | 235 |
| X6_CANON_SAME_DISTRICT | 1.082 |
| X6_CANON_PROVINCE_UNIQUE | 310 |
| X6_TYPEFREE | 23 |
| X6_NUMERAL_UNION | 9 |
| X6_MERGE, nghị quyết 1111 | 36 |
| X6_MERGE, nghị quyết 1278 | 149 |
| X6_MERGE, nghị quyết 1286 | 166 |
| Chưa trích được nguồn | 135 |

## Kiểm tra và giới hạn

Test tổng hợp: [`test_t2_n1_gates.py`](../../../tests/test_t2_n1_gates.py). Lệnh `python -m unittest tests.test_t2_n1_gates -v` trong `~/.venv_dacn`: **13 PASS**, không FAIL/ERROR; receipt [`unittest_target.log`](../../../data/interim/evaluation/n1_gates_20261115/unittest_target.log). Kiểm tra biên ngưỡng, hòa điểm, không bằng chứng, tập một phường, cụm chung xuyên nguồn và không đọc trường đáp án ở bộ đếm không nhãn.

Lệnh đếm: `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python -m scripts.117_gate_t2_n1`, chạy từ worktree trong WSL với `~/.venv_dacn`. Script từ chối ghi đè `counts.json`; không tự chạy bước dựng mốc, đường hoặc đa giác.

Kiểm thử toàn repo trên mã cuối: `python -m unittest discover -s tests -v` chạy 1.076 test, **5 FAIL / 14 ERROR / 9 SKIP**; không có lỗi ở module N1. Receipt: [`unittest_full.log`](../../../data/interim/evaluation/n1_gates_20261115/unittest_full.log). Số FAIL/ERROR/SKIP khớp trạng thái môi trường đã ghi trong AGENTS.md ngày 15/11; các lỗi ngoài phạm vi N1 được giữ nguyên. Lần chạy trước dùng phiên bản test tổng hợp đang sửa được lưu riêng ở `unittest_full_initial.log`; không dùng nó làm kết quả nghiệm thu mã cuối.

Không sửa script 103–116, dump/run có sẵn, dữ liệu nguồn hoặc nhãn. Không ghi chuỗi địa chỉ vào mã/test/báo cáo. Không commit. Phần thay đổi tài liệu quyết định của chủ dự án xuất hiện trong worktree khi đang làm được giữ nguyên, không thuộc gói này.
