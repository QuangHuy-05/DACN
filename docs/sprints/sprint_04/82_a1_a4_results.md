# 82. Kết quả gói A1–A4

**Ngày:** 16/11/2026. Các lượt đã thực hiện: **A2**, **A4**, **A3**, **A1**; mục cuối tổng hợp PRIMARY-v2; theo [khai báo 81](81_a1_a4_declaration.md) và [prompt 81p](prompts/81p_agent_prompt_a1_a4.md). Lượt A4 giữ nguyên kết quả và artifact A2. Không commit.

## A2. Khôi phục khớp tên đường

### Phạm vi và thứ tự

Giữ nguyên tham số PRIMARY từ manifest A24 `_v2`: VOTE-AXIS, v6 và tập X3b. Đối chứng là **PRIMARY+S1**; tập một phường được tính là câu đơn khi chấm. Không thay câu đơn hoặc tập đã có của PRIMARY. Toàn bộ năm bộ đã là **tập phát triển**; đây không phải phép kiểm tra trên dữ liệu sạch.

Đã tiếp tục từ mã có sẵn, bổ sung chặn không dựng lại C1 và kiểm thử tên ngày lễ sau tiền tố loại đường. Các bước: test tổng hợp → gate không nhãn → hoàn tất kiểm tra lớp PRIMARY không nhãn → answers kèm SHA → score kiểm SHA trước khi nối đáp án. Không đổi luật hoặc tham số sau gate.

Dump C1 có sẵn được kiểm SHA và receipt MATCH, không dựng lại. SHA-256: `8f0377d1904bbe08155d6bd94a0e8cdea9ff3035d6c6a75fea86c963ebfdcab8`. Receipt tái lập báo cáo 79 và log phiên dựng trước là nguồn [A2-C].

### Cổng không nhãn

Nguồn: [A2-G], trường `counts`. Cổng dùng số khớp duy nhất, chưa dùng độ đúng. Các tầng dừng ngay khi mơ hồ; phạm vi thứ hai chỉ dùng khi đủ đa giác tất cả ứng viên.

| Bộ | Mục tiêu | Không hình học | Ngoài phường mới | Duy nhất | K1 | K2 | K3 | Phạm vi thứ hai | Mơ hồ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TB729 | 13 | 10 | 3 | 2 | 2 | 0 | 0 | 0 | 0 |
| A15 | 18 | 10 | 8 | 5 | 4 | 1 | 0 | 1 | 3 |
| A19 | 51 | 21 | 30 | 18 | 10 | 7 | 1 | 0 | 1 |
| A24 | 77 | 38 | 39 | 18 | 11 | 6 | 1 | 1 | 1 |
| C1 | 50 | 21 | 29 | 17 | 14 | 3 | 0 | 0 | 2 |
| Gộp | 209 | 100 | 109 | 60 | 41 | 17 | 2 | 2 | 7 |

**GATE_PASS: 60 ≥ 30** theo ngưỡng khai báo 81 [A2-G]. Khớp duy nhất chỉ cho phép chạy lại PRIMARY; không đồng nghĩa sẽ có câu trả lời mới.

Kiểm tra chạy lại bằng chính tên đường gốc, không dùng nhãn, cho kết quả sau [A2-F]:

| Bộ | Dòng kiểm | Lệch PRIMARY |
|---|---:|---:|
| TB729 | 60 | 0 |
| A15 | 234 | 0 |
| A19 | 310 | 0 |
| A24 | 511 | 0 |
| C1 | 296 | 0 |

### Đóng băng và chấm

Câu trả lời không nhãn: `answers_without_gold.json`, **2.476 dòng**, SHA-256:

`5cd8f7259b3c308e734934b9d959897b6abec2dc9bf59d46c7f54816e8a073b5`

Manifest và kết quả chấm ghi cùng SHA [A2-A, A2-S]. Score kiểm hash đầu vào, mã, answers và gate trước khi nạp đáp án. Audit cuối kiểm lại các hash, SHA selfcheck, tính duy nhất của dòng và việc answers không có trường đáp án [A2-V].

Nguồn bảng: [A2-S], `results`. Cột C1–C4 đánh giá các tiêu chí A2 của khai báo 81; hàng gộp quyết định kết luận. Khi không có câu đơn hoặc tập mới, tiêu chí tương ứng không đủ hỗ trợ và không được tính PASS. p là đổi dấu theo cụm mã phường mới, hai phía, seed 20261014; CI cụm trong JSON dùng 10.000 lần lấy mẫu.

| Bộ | Dòng | Đơn mới đúng/tổng | Tập mới trúng/tổng | Δ có thông tin | Cụm có thêm | p | Đổi câu cũ | C1 | C2 | C3 | C4 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| TB729 | 188 | 0/2 | 0/0 | +2 | 1 | 1 | 0 | FAIL | FAIL | FAIL | PASS |
| A15 | 331 | 2/2 | 1/1 | +3 | 3 | 0.25 | 0 | PASS | PASS | FAIL | PASS |
| A19 | 536 | 11/12 | 6/6 | +18 | 18 | 9.999e-05 | 0 | PASS | PASS | FAIL | PASS |
| A24 | 875 | 10/13 | 4/4 | +17 | 16 | 9.999e-05 | 0 | FAIL | PASS | FAIL | PASS |
| C1 | 546 | 11/12 | 4/4 | +16 | 16 | 9.999e-05 | 0 | PASS | PASS | FAIL | PASS |
| Gộp | 2.476 | 34/41 | 15/15 | +56 | 44 | 9.999e-05 | 0 | FAIL | PASS | PASS | PASS |

So sánh số đếm với PRIMARY+S1 [A2-S, trường `systems`; cột `primary` đã tính S1 là đơn]:

| Bộ | Hệ | Đơn | Đúng | Lỗi | U | Tập ≥ 2 | Trúng tập | Có thông tin |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TB729 | PRIMARY+S1 | 72 | 68 | 4 | 32 | 13 | 13 | 85 |
| TB729 | PRIMARY+A2+S1 | 74 | 68 | 6 | 14 | 13 | 13 | 87 |
| A15 | PRIMARY+S1 | 159 | 146 | 13 | 29 | 76 | 73 | 235 |
| A15 | PRIMARY+A2+S1 | 161 | 148 | 13 | 31 | 77 | 74 | 238 |
| A19 | PRIMARY+S1 | 186 | 172 | 14 | 46 | 115 | 112 | 301 |
| A19 | PRIMARY+A2+S1 | 198 | 183 | 15 | 48 | 121 | 118 | 319 |
| A24 | PRIMARY+S1 | 317 | 287 | 30 | 17 | 181 | 175 | 498 |
| A24 | PRIMARY+A2+S1 | 330 | 297 | 33 | 0 | 185 | 179 | 515 |
| C1 | PRIMARY+S1 | 198 | 180 | 18 | 18 | 103 | 96 | 301 |
| C1 | PRIMARY+A2+S1 | 210 | 191 | 19 | 20 | 107 | 100 | 317 |
| Gộp | PRIMARY+S1 | 932 | 853 | 79 | 142 | 488 | 469 | 1420 |
| Gộp | PRIMARY+A2+S1 | 973 | 887 | 86 | 113 | 503 | 484 | 1476 |

Số dòng **mới có thông tin** theo tầng/phạm vi [A2-S; khác số khớp duy nhất ở gate]:

| Bộ | K1 | K2 | K3 | Phạm vi thứ hai |
|---|---:|---:|---:|---:|
| TB729 | 2 | 0 | 0 | 0 |
| A15 | 2 | 1 | 0 | 0 |
| A19 | 10 | 7 | 1 | 0 |
| A24 | 11 | 6 | 0 | 0 |
| C1 | 13 | 3 | 0 | 0 |
| Gộp | 38 | 17 | 1 | 0 |

### Kết luận, lệch đặc tả và giới hạn

**NEGATIVE** theo hàng gộp [A2-S]. C1 FAIL; C2 PASS; C3 PASS; C4 PASS. Không chọn lại ngưỡng theo kết quả này. Chưa ghép hoặc kết luận PRIMARY-v2 trong lượt A2.

Nguyên nhân không đạt: câu đơn mới đúng 34/41, thêm 7 lỗi, dưới ngưỡng độ chính xác 0,90. Tập mới trúng 15/15; thêm 56 dòng có thông tin ở 44 cụm. U của câu đơn giảm từ 142 xuống 113 theo định nghĩa của 81 [A2-S]. Không đề cử A2 vào PRIMARY-v2 theo tiêu chí đã khai báo.

CI cụm của tập mới có trạng thái `DEGENERATE: ALL_UNITS_IDENTICAL`; không diễn giải kết quả trúng toàn bộ mẫu nhỏ thành CI chắc chắn bằng một [A2-S, `set_ci`]. Các CI không suy biến của câu đơn mới và Δ độ phủ được lưu đầy đủ trong JSON.

**Lệch đặc tả:** không đổi cơ chế hoặc ngưỡng của 81. Kiểm tra lớp là bước xác minh bổ sung không nhãn. Giữ nguyên cổng chất lượng hình học của PRIMARY; khớp tên không tự mở lại lớp hình học bị chặn. Lọc rò rỉ dùng lại theo từng bộ; bổ sung dạng tên đường vừa khôi phục vào cặp số nhà–đường bị loại để tránh tái đưa cùng site vào chỉ mục/điểm.

**Giới hạn:** tất cả là dữ liệu phát triển; đáp án ngoài lấy từ văn bản, hình học và bằng chứng địa chỉ từ OSM mốc cũ. Sai số ranh giới v6 và độ thưa OSM còn nguyên. Địa chỉ, tên đường, toạ độ và kết quả từng dòng chỉ ở `data/interim/`. Không làm A4, A3 hoặc A1; không dựng lại dump và không sửa script 103–118.

### Kiểm thử và tái lập

- `python -m unittest tests.test_t2_a1_a4 -v`: **21 PASS** [A2-T].
- `python -m unittest discover -s tests -v`: **1.115 test; 5 FAIL, 14 ERROR, 9 SKIP** [A2-T]. Danh sách 19 lỗi khớp hoàn toàn log `a2_full_tests_final.log` của phiên trước; không có lỗi A2. Các lỗi này thuộc artifact/checkpoint/runtime thiếu hoặc hash của gói cũ trong worktree.
- Python WSL `~/.venv_dacn`; `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`. Các lệnh `python scripts/119_run_t2_a1_a4.py --part a2 --stage gate|answers|score` là ba bước riêng, không ghi đè artifact đã có. Selfcheck dùng `--stage selfcheck`. Không chạy `--build-c1-only`.

Nguồn số và receipt:

- [A2-C]: [receipt C1](../../../data/interim/evaluation/a1_a4_20261116/c1_dump/reproduction.json), [log dựng có sẵn](../../../data/interim/agent_logs/a2_c1_dump_v3.log), [báo cáo 79](79_c1_vcb_external_results.md).
- [A2-G]: [gate.json](../../../data/interim/evaluation/a1_a4_20261116/a2/gate.json), [log gate](../../../data/interim/agent_logs/a2_gate_current.log).
- [A2-F]: [selfcheck.json](../../../data/interim/evaluation/a1_a4_20261116/a2/selfcheck.json).
- [A2-A]: [answers_manifest.json](../../../data/interim/evaluation/a1_a4_20261116/a2/answers_manifest.json).
- [A2-S]: [metrics.json](../../../data/interim/evaluation/a1_a4_20261116/a2/metrics.json), [log score](../../../data/interim/agent_logs/a2_score_current.log).
- [A2-T]: [test A2](../../../data/interim/agent_logs/a2_pure_tests_current.log), [toàn repo](../../../data/interim/agent_logs/a2_full_tests_verified.log), [log đối chiếu có sẵn](../../../data/interim/agent_logs/a2_full_tests_final.log).
- [A2-V]: [audit sau chấm](../../../data/interim/evaluation/a1_a4_20261116/a2/final_audit.json).

## A4. Mốc ngõ B3: NARROW và STRICT

### Phạm vi và trình tự

Lượt này chỉ thực hiện A4. Dùng lại hàm thuần `src/evaluation/t2_lane_bracket.py` và mã trích mốc/chạy từng dòng của script 116; không sửa script 103–118. Đối chứng là PRIMARY+S1 đóng băng của A24, không ghép A2. Tập một phường được giữ như câu đơn và không tính lại là câu đơn mới. Không thực hiện A3, A1 hoặc ghép PRIMARY-v2.

Dùng dump C1 có sẵn; kiểm receipt MATCH và SHA trước gate. Không dựng lại C1. Nguồn [A4-C, A4-G]. Các bộ đều đã là tập phát triển; bốn bộ cũ chỉ mô tả hậu nghiệm cho STRICT. **Kết luận STRICT chỉ dùng C1**, theo 81.

Thứ tự đã chạy: hàm thuần + test tổng hợp → gate không nhãn → answers không nhãn kèm SHA → score kiểm SHA trước khi nạp/nối đáp án. Sau chỉnh metadata `cid` trước answers (bản gate trước giữ ở `a4_preanswers_metadata/`, 12:34:17 UTC, `features_sha256` `8482efb7…` so với `e8bfb029…` của bản chính thức), cổng chạy lại cho số đếm giống lần đầu; audit kiểm điều này [A4-V]. Không đổi tham số theo đáp án.

### Cổng không nhãn

Nguồn [A4-G], trường `counts`. Cặp kẹp là cặp gần nhất cùng chẵn/lẻ, sau lọc trong phường mới ± 50 m, trước kiểm khoảng số/hình học. Cột “qua khoảng số” dùng ngưỡng B3 ≤ 100. STRICT lọc cặp gốc có ít nhất một mốc loại b, không tìm cặp thay thế.

| Bộ | Dòng | Tập PRIMARY ≥ 3 | Kẹp NARROW | Qua khoảng số | Kẹp STRICT có b | Qua khoảng số |
|---|---:|---:|---:|---:|---:|---:|
| TB729 | 188 | 2 | 1 | 1 | 6 | 6 |
| A15 | 331 | 22 | 7 | 6 | 14 | 8 |
| A19 | 536 | 28 | 7 | 4 | 10 | 5 |
| A24 | 875 | 55 | 12 | 11 | 18 | 12 |
| C1 | 546 | 29 | 6 | 4 | 20 | 11 |
| Gộp | 2.476 | 136 | 33 | 26 | 68 | 42 |

**NARROW GATE_PASS: 33 ≥ 15. STRICT GATE_PASS: gộp 68 ≥ 15 và riêng C1 20 ≥ 15** [A4-G]. Qua gate chỉ cho phép sinh answers; chưa nói về độ đúng.

### Đóng băng và SHA

Câu trả lời không nhãn `answers_without_gold.json`: **2.476 dòng**, gồm PRIMARY và hai biến thể A4. SHA-256 [A4-A, A4-S]:

`530f81243c4ed4000748fb1b1a0930811a4e4dc776222799f9c44960c54fbf6a`

Score kiểm hash dump, nguồn mốc, manifest PRIMARY, khai báo 81, mã, gate, cache không nhãn và answers trước khi nạp đáp án. Audit cuối PASS: không trường gold trong answers, không trùng khóa dòng, bảo toàn câu đơn PRIMARY+S1, NARROW luôn là tập con cỡ hai; giữ nguyên SHA answers A2 và dump C1 [A4-V].

### A4-NARROW

Nguồn [A4-S], `branches.narrow.results`. C1: tập sau thu hẹp chứa đáp án ≥ 0,95; C2: cỡ trung bình giảm; C3: không ra câu đơn; C4: giữ câu đơn cũ. Cỡ trung bình trên các dòng thay đổi được ghi bằng tổng cỡ/tổng dòng để giữ số đếm. Hàng gộp quyết định kết luận.

| Bộ | Tập thu hẹp | Chứa đáp án | Cụm | Cỡ trước → sau | C1 | C2 | C3 | C4 |
|---|---:|---:|---:|---|---|---|---|---|
| TB729 | 1 | 1/1 | 1 | 3/1 → 2/1 | PASS | PASS | PASS | PASS |
| A15 | 2 | 2/2 | 1 | 6/2 → 4/2 | PASS | PASS | PASS | PASS |
| A19 | 1 | 0/1 | 1 | 3/1 → 2/1 | FAIL | PASS | PASS | PASS |
| A24 | 2 | 2/2 | 2 | 6/2 → 4/2 | PASS | PASS | PASS | PASS |
| C1 | 1 | 1/1 | 1 | 3/1 → 2/1 | PASS | PASS | PASS | PASS |
| Gộp | 7 | 6/7 | 6 | 21/7 → 14/7 | FAIL | PASS | PASS | PASS |

**NEGATIVE:** tập mới chứa đáp án 6/7, dưới ngưỡng 0,95. Cỡ trung bình giảm từ 21/7 xuống 14/7, không phát sinh câu đơn. Một dòng A19 mất đáp án khi thu hẹp; tổng tập chứa đáp án gộp giảm từ 469 xuống 468 [A4-S]. Không đề cử NARROW vào PRIMARY-v2.

### A4-STRICT

Nguồn [A4-S], `branches.strict.results`. Bảng báo các câu đơn mới so PRIMARY+S1. Các hàng bốn bộ cũ và gộp chỉ mô tả; không dùng tỷ lệ gộp để cứu tiêu chí của bộ C1.

| Bộ | Đơn mới | Đúng | Lỗi | Cụm có câu mới | Vai trò |
|---|---:|---:|---:|---:|---|
| TB729 | 2 | 2 | 0 | 2 | Mô tả hậu nghiệm |
| A15 | 3 | 3 | 0 | 3 | Mô tả hậu nghiệm |
| A19 | 2 | 2 | 0 | 2 | Mô tả hậu nghiệm |
| A24 | 4 | 4 | 0 | 4 | Mô tả hậu nghiệm |
| C1 | 3 | 3 | 0 | 2 | Quyết định STRICT |
| Gộp | 14 | 14 | 0 | 10 | Mô tả hậu nghiệm |

| Tiêu chí STRICT, chỉ C1 | Số đếm | Đạt |
|---|---|---|
| Câu đơn mới ≥ 10 | 3 | FAIL |
| Độ chính xác ≥ 0,90 | 3/3 | PASS |
| Giữ câu đơn PRIMARY+S1 | 0 câu bị đổi | PASS |

**NEGATIVE trên C1:** chỉ 3 câu đơn mới, dưới tối thiểu 10. Không kết luận hiệu quả từ 3/3 đúng. Trong 20 dòng C1 qua gate, 11 qua khoảng số; sau các kiểm tra B3 còn 3 câu đơn mới ở 2 cụm [A4-G, A4-S]. Bốn bộ cũ có 11/11 câu mới đúng, chỉ là mô tả hậu nghiệm. Không đề cử STRICT vào PRIMARY-v2.

### Đối chiếu số đếm với PRIMARY+S1

Nguồn [A4-S], trường `systems`. U = đúng − 9 × lỗi. NARROW giữ nguyên số đơn/đúng/lỗi/U của PRIMARY+S1 ở mọi bộ; cột tập trúng cho thấy ảnh hưởng thu hẹp. STRICT gộp ở đây vẫn chỉ mô tả.

| Bộ | PRIMARY đơn/đúng/lỗi/U | NARROW tập trúng/tổng | STRICT đơn/đúng/lỗi/U |
|---|---|---|---|
| TB729 | 72/68/4/32 | 13/13 | 74/70/4/34 |
| A15 | 159/146/13/29 | 73/76 | 162/149/13/32 |
| A19 | 186/172/14/46 | 111/115 | 188/174/14/48 |
| A24 | 317/287/30/17 | 175/181 | 321/291/30/21 |
| C1 | 198/180/18/18 | 96/103 | 201/183/18/21 |
| Gộp | 932/853/79/142 | 468/488 | 946/867/79/156 |

### Lệch đặc tả và giới hạn

Diễn giải vận hành đã ghi **trước gate/chấm** ở mục “Sửa đổi” cuối 81: phường giáp phải có ranh giới chung cắt đường và phải duy nhất trong tập; nếu thiếu/mơ hồ thì giữ PRIMARY; cổng STRICT riêng C1; bảo toàn S1. Giữ nguyên ngưỡng và các lệch B3 ở 75 mục 8, gồm vị trí mốc ngõ và proxy way của mốc b. Không sửa B3 hoặc chọn lại cặp/ngưỡng sau chấm.

NARROW chỉ thật sự thay đổi 7 dòng ở 6 cụm; STRICT trên C1 chỉ có 3 dòng ở 2 cụm [A4-S]. Không diễn giải CI suy biến thành bằng chứng chắc chắn: CI tập NARROW theo từng bộ là SINGLE_CLUSTER hoặc ALL_UNITS_IDENTICAL; CI đơn STRICT là ALL_UNITS_IDENTICAL, không có hai cận số [A4-S]. CI cụm dùng mã phường mới, 10.000 lần lấy mẫu và seed 20261014 theo 81. CI gộp NARROW và các trạng thái chi tiết nằm trong JSON.

Độ thưa mốc OSM, sai lệch biên v6 và cách gọi số ngõ vẫn là giới hạn. Quy tắc giáp không buffer/nối khe hở nên có thể bỏ qua tiếp giáp thực tế khi đa giác lệch. C1 đã được chấm từ trước và nay là tập phát triển; kết quả không phải xác nhận trên tập kiểm tra sạch. Mọi địa chỉ, tên đường, tọa độ và kết quả từng dòng chỉ ở `data/interim/`.

### Kiểm thử và tái lập

- `python -m unittest tests.test_t2_a1_a4 -v`: **35 PASS** [A4-T].
- `python -m unittest discover -s tests -v`: **1.129 test, 5 FAIL, 14 ERROR, 9 SKIP**. Danh sách 19 lỗi khớp hoàn toàn `a2_full_tests_verified.log`; không có lỗi mới [A4-T, A4-V].
- Python WSL `~/.venv_dacn`, `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`. Ba lệnh riêng: `python scripts/119_run_t2_a1_a4.py --part a4 --stage gate`, `--stage answers`, `--stage score`. Script từ chối ghi đè artifact đã có; không chạy lại trực tiếp lên thư mục đã chấm.
- Audit tính toàn vẹn: **PASS** [A4-V]. Không commit; không cập nhật tracker ngoài phạm vi 81p.

Nguồn số và receipt:

- [A4-C]: [receipt C1](../../../data/interim/evaluation/a1_a4_20261116/c1_dump/reproduction.json), [báo cáo 79](79_c1_vcb_external_results.md).
- [A4-G]: [gate.json](../../../data/interim/evaluation/a1_a4_20261116/a4/gate.json), [log gate](../../../data/interim/agent_logs/a4_gate_final.log), [gate trước chỉnh `cid`](../../../data/interim/evaluation/a1_a4_20261116/a4_preanswers_metadata/gate.json).
- [A4-A]: [answers_manifest.json](../../../data/interim/evaluation/a1_a4_20261116/a4/answers_manifest.json), [log answers](../../../data/interim/agent_logs/a4_answers.log).
- [A4-S]: [metrics.json](../../../data/interim/evaluation/a1_a4_20261116/a4/metrics.json), [log score](../../../data/interim/agent_logs/a4_score.log).
- [A4-T]: [test module](../../../data/interim/agent_logs/a4_pure_tests.log), [toàn repo](../../../data/interim/agent_logs/a4_full_tests_final.log), [baseline 19 lỗi](../../../data/interim/agent_logs/a2_full_tests_verified.log).
- [A4-V]: [final_audit.json](../../../data/interim/evaluation/a1_a4_20261116/a4/final_audit.json), [log audit](../../../data/interim/agent_logs/a4_final_audit.log).

## A3. Quét đường ẩn và định vị POI/toà nhà OSM

### Phạm vi và trình tự

Chỉ thực hiện A3. Đối chứng là PRIMARY+S1 đóng băng của A24; giữ nguyên mọi câu đơn/tập đã có. Không ghép A2 hoặc A4 và không thực hiện A1. Dùng dump C1 có sẵn, kiểm receipt MATCH và SHA; không dựng lại C1 [A3-G, A3-V]. Cả năm bộ đều là tập phát triển, không còn tập kiểm tra sạch.

Gate, answers và score đã hoàn tất ngày 16/11/2026. Lượt hoàn tất ngày 17/11/2026 chỉ sửa/chạy audit đọc, viết báo cáo và chạy test. Không chạy lại gate/answers/score. Trình tự phiên gốc: hàm thuần + test tổng hợp → cổng không nhãn → answers không nhãn kèm SHA-256 → kiểm SHA trước khi nối nhãn, chấm. Diễn giải đã ghi trước gate/chấm tại mục Sửa đổi A3 cuối 81. Không đổi tham số sau khi thấy kết quả [A3-G, A3-A, A3-S].

Thời điểm UTC: gate `2026-11-16T12:56:59.785156+00:00` → answers `2026-11-16T12:57:37.028999+00:00` → score `2026-11-16T12:59:42.522149+00:00`. Audit kiểm tăng nghiêm ngặt theo `time_utc` [A3-G, A3-A, A3-S, A3-V].

### Danh mục OSM và cổng không nhãn

Danh mục mốc không sau 30/06/2025: **92.562 đối tượng**, gồm 56.620 node, 35.523 way và 419 relation. Loại ID thuộc X1; audit xác nhận chồng lấn **0** [A3-P, A3-V]. Giữ toàn bộ footprint, không đổi thành tâm điểm. Relation bị loại: 14 không hỗ trợ kiểu/lồng, 22 thiếu way, 11 vòng không khép [A3-P].

Danh mục đã trích hoàn tất trong phiên gốc; các checkpoint nằm ở `data/interim/osm/a3_poi_20261116_v1/`. Lượt này chỉ kiểm lại danh mục có sẵn. SHA-256 danh mục [A3-P]:

`19a9bc15db087fb909c5990257caa234ddbe4562f3a724fb15539591026cd15a`

Nguồn số đếm: [A3-G], trường `counts`. Dòng có cụm đường ẩn được tính theo khai báo; cột khớp hình học là phần hẹp hơn có thể chạy lại PRIMARY. Gate là hợp hai nhánh, không cộng trùng.

| Bộ | Mục tiêu | Có cụm đường ẩn | Khớp đường duy nhất + hình học | POI duy nhất | POI mơ hồ | Hợp qua cổng |
|---|---:|---:|---:|---:|---:|---:|
| TB729 | 78 | 7 | 0 | 0 | 0 | 7 |
| A15 | 37 | 16 | 14 | 9 | 1 | 20 |
| A19 | 124 | 56 | 29 | 8 | 0 | 61 |
| A24 | 203 | 67 | 43 | 7 | 1 | 73 |
| C1 | 132 | 65 | 34 | 9 | 1 | 69 |
| Gộp | 574 | 211 | 120 | 33 | 3 | 230 |

**GATE_PASS: 230 ≥ 30** theo 81 mục A3 [A3-G]. Khớp ở gate chưa đồng nghĩa có câu trả lời mới.

**Hai lần gate, đều không nhãn.** Bản đầu được giữ ở `data/interim/evaluation/a1_a4_20261116/a3_gate_diagnostic_v0/`. Log `codex_a3_20261116.log` ghi bộ quét nhận nhầm “phố” trong “thành phố”; đã sửa và thêm test trước answers/chấm. Khi lưu bản chẩn đoán, log ghi rõ `Preserved unlabeled diagnostic gate; no answers/score existed.`. Sau đó mới chạy gate chính thức [A3-D].

Nguồn bảng: [A3-D, A3-G], `counts.pooled` và `time_utc`.

| Bản gate | time_utc | Cụm đường ẩn | Khớp đường duy nhất + hình học | POI duy nhất | Hợp | Trạng thái |
|---|---|---:|---:|---:|---:|---|
| Chẩn đoán v0 | 2026-11-16T12:54:47.595045+00:00 | 296 | 91 | 33 | 305 | GATE_PASS |
| Chính thức | 2026-11-16T12:56:59.785156+00:00 | 211 | 120 | 33 | 230 | GATE_PASS |

`features_sha256` chẩn đoán: `e12f1f18f9d6818e7cc185a7e4b025f81bd78dd7d0e2d339a2f4048eb9a86921` [A3-D].

`features_sha256` chính thức: `91872e58f3c3fb7c93edecb231bbd95504aea48e268a6dc34d6f4fa5f9ef7931` [A3-G].

Hai hash khác vì đặc trưng và danh mục đường được dựng lại sau khi sửa bộ quét; không phải hai cache tương đương. Audit xác nhận cả hai cache không có trường gold; thư mục chẩn đoán không có answers, manifest answers hoặc metrics. Không câu trả lời A3 nào được nối đáp án trước gate chính thức, theo log lưu bản chẩn đoán, thứ tự receipt và nhánh score kiểm hash trước lần nạp gold. Đây là bằng chứng của quy trình đã lưu, không chứng minh mọi thao tác ngoài log [A3-D, A3-V, A3-I].

### Đóng băng và chấm

Answers không nhãn: **2.476 dòng**, SHA-256 [A3-A, A3-S, A3-V]:

`855d7e44d0e8e22812b341ad0c9ede3a9db1bf8435a841bb973571116ac573f4`

Score kiểm SHA của nguồn, mã, cache gate, gate và answers trước lần truy cập đáp án. Audit xác nhận không có trường gold trong answers/cache đặc trưng, không trùng ID dòng, không đổi câu trả lời PRIMARY đã có [A3-V].

Nguồn bảng: [A3-S], `results`. Ngưỡng theo 81 mục A3: C1 độ chính xác đơn mới ≥ 0,90; C2 tập mới chứa đáp án ≥ 0,95; C3 Δ có thông tin ≥ 15; C4 thêm thông tin trải ≥ 5 cụm; C5 bảo toàn câu trả lời cũ. Không có mẫu mới không được tính là PASS.

| Bộ | Dòng | Đơn mới đúng/tổng | Lỗi mới | Tập mới trúng/tổng | Δ có thông tin | Cụm có thêm | Đổi câu cũ | C1 | C2 | C3 | C4 | C5 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| TB729 | 188 | 0/0 | 0 | 0/0 | +0 | 0 | 0 | FAIL | FAIL | FAIL | FAIL | PASS |
| A15 | 331 | 8/11 | 3 | 6/6 | +17 | 15 | 0 | FAIL | PASS | PASS | PASS | PASS |
| A19 | 536 | 12/15 | 3 | 14/15 | +30 | 30 | 0 | FAIL | FAIL | PASS | PASS | PASS |
| A24 | 875 | 24/28 | 4 | 14/17 | +45 | 43 | 0 | FAIL | FAIL | PASS | PASS | PASS |
| C1 | 546 | 13/17 | 4 | 15/15 | +32 | 32 | 0 | FAIL | PASS | PASS | PASS | PASS |
| Gộp | 2.476 | 57/71 | 14 | 49/53 | +124 | 103 | 0 | FAIL | FAIL | PASS | PASS | PASS |

CI cụm 95% lấy từ [A3-S], `single_ci`, `set_ci`, `delta_info_fraction_ci`; chỉ làm tròn khi hiển thị. CI là tỷ lệ. Cột Δ là tỷ lệ dòng tăng thêm thông tin.

| Bộ | CI đơn mới | Cụm đơn mới | CI tập mới chứa đáp án | CI Δ có thông tin |
|---|---|---:|---|---|
| TB729 | Không có mẫu | 0 | Không có mẫu | Suy biến: ALL_UNITS_IDENTICAL |
| A15 | [0.4545; 1.0000] | 11 | Suy biến: ALL_UNITS_IDENTICAL | [0.0272; 0.0784] |
| A19 | [0.6000; 1.0000] | 15 | [0.8000; 1.0000] | [0.0378; 0.0754] |
| A24 | [0.7143; 0.9655] | 26 | [0.6471; 1.0000] | [0.0369; 0.0672] |
| C1 | [0.5294; 0.9412] | 17 | Suy biến: ALL_UNITS_IDENTICAL | [0.0400; 0.0795] |
| Gộp | [0.6957; 0.9000] | 62 | [0.8519; 0.9815] | [0.0406; 0.0602] |

ALL_UNITS_IDENTICAL không có hai cận số trong JSON. Số cụm gộp được tính lại theo mã phường, không cộng các hàng [A3-S].

So sánh số đếm với PRIMARY+S1 [A3-S, `systems`]. U = đúng − 9 × lỗi theo 81 mục 0:

| Bộ | Hệ | Đơn | Đúng | Lỗi | U | Tập ≥ 2 | Trúng tập | Có thông tin |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TB729 | PRIMARY+S1 | 72 | 68 | 4 | 32 | 13 | 13 | 85 |
| TB729 | PRIMARY+A3+S1 | 72 | 68 | 4 | 32 | 13 | 13 | 85 |
| A15 | PRIMARY+S1 | 159 | 146 | 13 | 29 | 76 | 73 | 235 |
| A15 | PRIMARY+A3+S1 | 170 | 154 | 16 | 10 | 82 | 79 | 252 |
| A19 | PRIMARY+S1 | 186 | 172 | 14 | 46 | 115 | 112 | 301 |
| A19 | PRIMARY+A3+S1 | 201 | 184 | 17 | 31 | 130 | 126 | 331 |
| A24 | PRIMARY+S1 | 317 | 287 | 30 | 17 | 181 | 175 | 498 |
| A24 | PRIMARY+A3+S1 | 345 | 311 | 34 | 5 | 198 | 189 | 543 |
| C1 | PRIMARY+S1 | 198 | 180 | 18 | 18 | 103 | 96 | 301 |
| C1 | PRIMARY+A3+S1 | 215 | 193 | 22 | -5 | 118 | 111 | 333 |
| Gộp | PRIMARY+S1 | 932 | 853 | 79 | 142 | 488 | 469 | 1420 |
| Gộp | PRIMARY+A3+S1 | 1003 | 910 | 93 | 73 | 541 | 518 | 1544 |

Dòng mới có thông tin theo nguồn [A3-S, `new_by_source`; khác số ở gate]:

| Bộ | HIDDEN_ROAD (A2 → PRIMARY) | POI |
|---|---:|---:|
| TB729 | 0 | 0 |
| A15 | 11 | 6 |
| A19 | 24 | 6 |
| A24 | 39 | 6 |
| C1 | 28 | 4 |
| Gộp | 102 | 22 |

### Kết luận, lệch đặc tả và giới hạn

**NEGATIVE** theo hàng gộp [A3-S]. Đơn mới 57/71 đúng, thêm 14 lỗi; tập mới trúng 49/53; thêm 124 dòng có thông tin ở 103 cụm. Không chọn lại luật hoặc ngưỡng sau kết quả. Chưa ghép hoặc kết luận PRIMARY-v2.

C1 FAIL ở mọi bộ: TB729 không có câu đơn mới nên thiếu bằng chứng; các bộ còn lại đều dưới ngưỡng chính xác 0,90. Gộp cũng trượt C2 (ngưỡng 0,95); C3, C4, C5 PASS theo 81. U gộp giảm từ 142 xuống 73. Không đề cử A3 vào PRIMARY-v2 [A3-S].

Giữ diễn giải A3 đã ghi trước ở 81: tên đầy đủ K1–K2, duy nhất theo ID trong phường mới không buffer; yêu cầu đủ đa giác ứng viên; câu đơn phải nằm trọn một đa giác, chạm 2–3 trả tập, không dùng đa số diện tích X1. Đường ẩn dùng đúng tầng/phạm vi A2 và cổng chất lượng PRIMARY. Không suy số nhà từ tầng/lô/toà nhà. Bộ lọc rò rỉ cho chỉ mục/điểm dùng lại A2; văn bản phía cũ chỉ được dùng để loại bằng chứng trùng, không cấp đáp án cho luật mới.

**Lệch đặc tả:** sửa bộ quét là chỉnh lỗi triển khai trước answers/chấm, không đổi ngưỡng. Gate thực tế chạy hai lần với hash và số đếm khác nhau; bản đầu chỉ là chẩn đoán. Chỉ gate chính thức được manifest answers tham chiếu. Mục 2 của Sửa đổi A3 trong 81 được bổ sung loại “thành phố” sau gate chẩn đoán v0 (không nhãn), trước gate chính thức; SHA của 81 tại v0 là `3fccacdb…`, tại gate chính thức là `de21d07e…` (bổ sung sau review, 18/11). Lượt hoàn tất này không sửa mã suy luận, khai báo 81 hoặc artifact đã chấm [A3-D, A3-A, A3-V].

Giới hạn: OSM có thể thưa hoặc lệch mốc, footprint và đa giác v6 có sai số. Hai ID cùng tên/vị trí vẫn bị coi là mơ hồ; tên viết ngắn, không dấu hoặc footprint vượt phường mới bị bỏ qua. Way hở giữ hình học đường; relation không lắp được bị loại. Mọi kết quả là phát triển; cần tập kiểm tra ngoài mới để xác nhận. CI cụm dùng 10.000 lần lấy mẫu, seed 20261014 theo 81 mục 0; không diễn giải trúng toàn bộ mẫu nhỏ thành chắc chắn. Địa chỉ, tên đường, toạ độ và kết quả từng dòng chỉ lưu ở `data/interim/` [A3-P, A3-S, A3-I].

### Kiểm thử và tái lập

- Chạy lại ngày 17/11/2026: `python -m unittest tests.test_t2_a1_a4 -v`: **55 PASS** [A3-T].
- `python -m unittest discover -s tests -v`: **1.149 test; 5 FAIL, 14 ERROR, 9 SKIP**. Đối chiếu tên từng lỗi: toàn bộ 19 lỗi khớp hoàn toàn baseline A4; không có lỗi mới [A3-T, A3-V].
- Audit toàn vẹn: **PASS** [A3-V]. SHA answers A2/A4 giữ đúng manifest cũ; C1 giữ receipt MATCH. Không commit và không cập nhật tracker ngoài phạm vi 81p.
- Python WSL `~/.venv_dacn`, `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`. Audit: `python data/interim/agent_logs/a3_final_audit.py` từ gốc worktree. Dùng `importlib.util.spec_from_file_location`; lấy gốc repo từ thư mục làm việc để tránh junction `data/interim` dẫn sang checkout khác. Script chỉ đọc và in JSON; stdout lưu riêng trong `agent_logs`. Log test mới cũng lưu riêng để giữ hash log gốc [A3-V, A3-T].
- Trình tự tái lập gốc của script 119: `--part a3 --stage gate`, `--stage answers`, `--stage score`, với danh mục và dump C1 có sẵn. Đây chỉ là mô tả; lượt này không chạy lại các bước đó. Script từ chối ghi đè artifact [A3-I]. Không commit, không stash.

Nguồn số và receipt:

- [A3-P]: [manifest POI](../../../data/interim/osm/a3_poi_20261116_v1/manifest.json), [trạng thái cache](../../../data/interim/osm/a3_poi_20261116_v1/state.json), [log trích](../../../data/interim/agent_logs/a3_poi_extract.log).
- [A3-G]: [gate.json](../../../data/interim/evaluation/a1_a4_20261116/a3/gate.json), [log gate](../../../data/interim/agent_logs/a3_gate.log).
- [A3-A]: [answers_manifest.json](../../../data/interim/evaluation/a1_a4_20261116/a3/answers_manifest.json), [log answers](../../../data/interim/agent_logs/a3_answers.log).
- [A3-S]: [metrics.json](../../../data/interim/evaluation/a1_a4_20261116/a3/metrics.json), [log score](../../../data/interim/agent_logs/a3_score.log).
- [A3-T]: [test module 17/11](../../../data/interim/agent_logs/a3_pure_tests_20261117.log), [toàn repo 17/11](../../../data/interim/agent_logs/a3_full_tests_20261117.log), [baseline A4](../../../data/interim/agent_logs/a4_full_tests_final.log).
- [A3-V]: [audit JSON 17/11](../../../data/interim/agent_logs/a3_final_audit_20261117.json), [script audit đọc](../../../data/interim/agent_logs/a3_final_audit.py).
- [A3-D]: [cổng thử đã loại trước answers/chấm](../../../data/interim/evaluation/a1_a4_20261116/a3_gate_diagnostic_v0/gate.json), [log gate](../../../data/interim/agent_logs/a3_gate_diagnostic_v0.log), [log phiên gốc](../../../data/interim/agent_logs/codex_a3_20261116.log) (dòng 6477, 7103–7105).
- [A3-I]: [script 119](../../../scripts/119_run_t2_a1_a4.py), [module luật](../../../src/evaluation/t2_a1_a4.py).

## A1. Hạ cấp câu đơn rủi ro bằng logit có hiệu chỉnh

**Trạng thái: đã xong gate/answers/score.** Kết luận gộp: **NEGATIVE** [A1-S]. Test và audit đã hoàn tất. Phiên 17/11/2026 (giờ VN, UTC+7; gate lúc 16/11 17:52 UTC) chỉ thực hiện A1. PRIMARY+S1 là hệ nền; không ghép A2/A3/A4 vì đều NEGATIVE. Năm bộ là tập phát triển đã dùng, không phải kiểm tra ngoài.

### Phạm vi, diễn giải và cổng không nhãn

Diễn giải vận hành đã ghi cuối [81](81_a1_a4_declaration.md) trước gate chính thức và answers: tám đặc trưng, tách chỉ mục theo dòng, logit ràng buộc dấu và hệ số tên dự án, fold lồng 5×4 theo mã phường mới, nhiệt độ và ngưỡng chỉ chọn trong fold trong. Không phát câu đơn mới. Ngoại lệ LAC không hợp lệ giữ câu nền. ECE L1 sửa thiên lệch bằng bootstrap cụm plug-in; tiêu chí 5 gồm cả đối chứng M0 và quá tự tin ở vùng câu đơn.

**Không có cổng số, chỉ receipt** (`RECEIPT_ONLY_NO_NUMERIC_GATE`), đúng mục A1 của 81. Nguồn: [A1-G], `counts`.

| Bộ | Dòng chính | Đơn PRIMARY+S1 | Trong đó S1 | Dòng có bằng chứng | Đơn có cỡ C≥3 | Không bằng chứng |
|---|---:|---:|---:|---:|---:|---:|
| TB729 | 188 | 72 | 3 | 110 | 72 | 78 |
| A15 | 331 | 159 | 10 | 297 | 139 | 34 |
| A19 | 536 | 186 | 12 | 415 | 167 | 121 |
| A24 | 875 | 317 | 25 | 677 | 281 | 198 |
| C1 | 546 | 198 | 11 | 422 | 179 | 124 |
| Gộp | 2.476 | 932 | 61 | 1921 | 838 | 555 |

Tất cả 932 câu đơn có bằng chứng; 94 câu có |C|=2 không có tập LAC hợp lệ theo điều kiện |S|≤|C|−1. C1 giữ receipt MATCH và dump cũ. Dựng x5 cho 546 dòng C1 bằng DEFAULT-MAIN từ ứng viên vì dump thiếu trường default_key; không sửa dump. Ba dòng TB729 |C|=0 dùng mã phường mới metadata văn bản cho cụm, vẫn giữ từ chối, không học/ECE [A1-G].

Hai lần kiểm gate trước đó dừng do trường thiếu, chưa tạo cache/gate/answers/score. Log được giữ tại [A1-D]. Cách xử lý đã ghi ở mục Sửa đổi A1 của 81 trước gate chính thức. Không xem kết quả A1 để sửa luật.

Gate chính thức: `2026-11-16T17:52:46.546834+00:00` UTC [A1-G]. SHA-256 gate.json:

`de788b7f9fcddb143482d891d7bebe9e05f6e855c33211118705e034b7968c74`

SHA-256 cache đặc trưng không nhãn [A1-G]:

`462dde6da419c383c766c077ad1f429f48136f35ba5109648a72845d3abc875c`

### Đóng băng và chấm

Answers đã đóng băng 2.476 dòng lúc `2026-11-16T17:54:15.273877+00:00` UTC [A1-A]. Đây là học có giám sát ngoài fold, có dùng nhãn phần huấn luyện; không gọi là suy luận không nhãn. SHA-256 `answers_oof.json`:

`35a819ddd550614de8f6668af81c1c05d543442e86448c8c4494747be3e412da`

SHA-256 receipt fold:

`4a14bf8a2089443afaa0cef87af513714fa3c94f4fd67f35ef5b1bd45439f331`

Score đã kiểm SHA và ghi metrics lúc `2026-11-16T17:55:43.428095+00:00` UTC [A1-S]. Thứ tự gate → answers → score tăng nghiêm ngặt; audit xác nhận [A1-V]. Không chạy lại trực tiếp lên artifact đã có. Mỗi stage từ chối ghi đè receipt tương ứng.

### Năm tiêu chí theo bộ và gộp

Nguồn: [A1-S], `results`. Δ so PRIMARY+S1. Cụm lỗi bớt tính bằng mã phường mới, gộp xuyên nguồn; không cộng số cụm của các hàng.

| Bộ | Hạ cấp | Trúng tập hạ cấp | Bớt đơn đúng | Δ lỗi đơn | Cụm lỗi bớt | ΔU | Δ thông tin |
|---|---:|---:|---:|---:|---:|---:|---:|
| TB729 | 7 | 6/7 | 6 | −1 | 1 | +3 | 0 |
| A15 | 37 | 35/37 | 33 | −4 | 4 | +3 | 0 |
| A19 | 26 | 22/26 | 21 | −5 | 5 | +24 | 0 |
| A24 | 61 | 60/61 | 45 | −16 | 15 | +99 | 0 |
| C1 | 27 | 27/27 | 21 | −6 | 6 | +33 | 0 |
| Gộp | 158 | 150/158 | 126 | −32 | 29 | +162 | 0 |

C1: Δ lỗi≤−6 và trải ≥5 cụm. C2: ΔU>0. C3: tập hạ cấp chứa đáp án≥0,95. C4: không giảm thông tin. C5: ECE trừ thiên lệch≤0,05, không hơn M0 và mọi nhóm câu đơn giữ lại có conf−acc≤0,03, theo Sửa đổi A1 đã ghi trước answers ở 81.

| Bộ | C1 | C2 | C3 | C4 | C5 | Kết luận theo bộ |
|---|---|---|---|---|---|---|
| TB729 | FAIL | PASS | FAIL | PASS | FAIL | NEGATIVE |
| A15 | FAIL | PASS | FAIL | PASS | PASS | NEGATIVE |
| A19 | FAIL | PASS | FAIL | PASS | FAIL | NEGATIVE |
| A24 | PASS | PASS | PASS | PASS | FAIL | NEGATIVE |
| C1 | PASS | PASS | PASS | PASS | FAIL | NEGATIVE |
| Gộp | PASS | PASS | FAIL | PASS | FAIL | NEGATIVE |

### Hiệu chỉnh và CI cụm

Nguồn: [A1-S], `calibration`, `m0_calibration`, `max_single_bin_overconfidence`. ECE trên p_top của argmax logit; vùng câu đơn dùng xác suất của khóa thực tế được phát. Cả hai đều ngoài fold. Năm nhóm cùng số dòng, chỉ trên dòng có bằng chứng; không gộp 555 dòng không bằng chứng vào ECE.

| Bộ | Dòng ECE | ECE thô | Bias ước lượng | ECE đã trừ bias | ECE M0 đã trừ bias | max(conf−acc) vùng đơn |
|---|---:|---:|---:|---:|---:|---:|
| TB729 | 110 | 0,0955 | 0,0107 | 0,0847 | 0,0164 | −0,0050 |
| A15 | 297 | 0,0353 | 0,0268 | 0,0085 | 0,0515 | −0,0047 |
| A19 | 415 | 0,0797 | 0,0038 | 0,0760 | 0,0657 | 0,0262 |
| A24 | 677 | 0,0415 | 0,0086 | 0,0329 | 0,0098 | 0,0241 |
| C1 | 422 | 0,0481 | 0,0071 | 0,0409 | 0,0070 | 0,0551 |
| Gộp | 1921 | 0,0371 | 0,0049 | 0,0322 | 0,0280 | 0,0104 |

C5 gộp trượt vế so M0, dù hai vế còn lại đạt. TB729/A19 trượt cả ngưỡng ECE và so M0; A24 trượt so M0; C1 trượt so M0 và quá tự tin vùng đơn. Không đổi cách chia nhóm hoặc công thức sửa bias sau khi chấm.

CI 95% theo cụm, B=10.000 seed 20261014; nguồn [A1-S]. Δ lỗi và ΔU bên dưới đã chia tổng dòng bộ tương ứng; không phải CI số đếm. CI ECE là percentile bootstrap plug-in đã trừ bias cố định ước lượng; công thức xấp xỉ được khai báo trước ở 81.

| Bộ | CI Δ lỗi / n | CI ΔU / n | CI hit tập hạ cấp | CI ECE đã trừ bias |
|---|---|---|---|---|
| TB729 | [−0,0166; 0,0000] | [−0,0529; 0,1270] | [0,5714; 1,0000] | [0,0389; 0,1573] |
| A15 | [−0,0253; −0,0028] | [−0,0883; 0,1303] | [0,8684; 1,0000] | [0,0000; 0,0786] |
| A19 | [−0,0184; −0,0019] | [−0,0215; 0,1268] | [0,6923; 0,9630] | [0,0413; 0,1200] |
| A24 | [−0,0279; −0,0096] | [0,0349; 0,2007] | [0,9444; 1,0000] | [0,0155; 0,0704] |
| C1 | [−0,0206; −0,0036] | [−0,0093; 0,1469] | ALL_UNITS_IDENTICAL | [0,0180; 0,0831] |
| Gộp | [−0,0178; −0,0085] | [0,0260; 0,1086] | [0,9097; 0,9811] | [0,0208; 0,0560] |

Hit C1 là 27/27 ở 23 cụm nên CI suy biến, không có hai cận số. Δ thông tin bằng 0 trên từng dòng ở mọi bộ, nên CI mang trạng thái ALL_UNITS_IDENTICAL, không gán khoảng chắc chắn. Gộp có 860 cụm; tập hạ cấp trải 86 cụm, trong đó 29 cụm có lỗi đơn bớt [A1-S].

### So PRIMARY+S1 và A1

Nguồn: [A1-S], `systems`. U=đúng−9×lỗi. Không có câu đơn mới; mọi thay đổi là đơn→tập.

| Bộ | Hệ | Đơn | Đúng | Lỗi | U | Tập≥2 | Trúng tập | Có thông tin |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TB729 | PRIMARY+S1 | 72 | 68 | 4 | 32 | 13 | 13 | 85 |
| TB729 | A1 | 65 | 62 | 3 | 35 | 20 | 19 | 85 |
| A15 | PRIMARY+S1 | 159 | 146 | 13 | 29 | 76 | 73 | 235 |
| A15 | A1 | 122 | 113 | 9 | 32 | 113 | 108 | 235 |
| A19 | PRIMARY+S1 | 186 | 172 | 14 | 46 | 115 | 112 | 301 |
| A19 | A1 | 160 | 151 | 9 | 70 | 141 | 134 | 301 |
| A24 | PRIMARY+S1 | 317 | 287 | 30 | 17 | 181 | 175 | 498 |
| A24 | A1 | 256 | 242 | 14 | 116 | 242 | 235 | 498 |
| C1 | PRIMARY+S1 | 198 | 180 | 18 | 18 | 103 | 96 | 301 |
| C1 | A1 | 171 | 159 | 12 | 51 | 130 | 123 | 301 |
| Gộp | PRIMARY+S1 | 932 | 853 | 79 | 142 | 488 | 469 | 1420 |
| Gộp | A1 | 774 | 727 | 47 | 304 | 646 | 619 | 1420 |

### Bỏ nguồn — chỉ mô tả

Nguồn: [A1-S], `leave_source_out`; quyết định đã cùng được băm trước score [A1-A]. Xóa cả cụm phường mới xuất hiện trong nguồn giữ khỏi phần học/chọn. Giữ lần lượt TB729, A15, A19+A24, C1. Đây là kiểm tra dịch chuyển nguồn trên phát triển; không dùng để chọn lại mô hình hoặc kết luận.

| Nhóm giữ | Đơn | Đúng | Lỗi | Rủi ro đơn | Tập trúng/tổng | Hit tập |
|---|---:|---:|---:|---:|---:|---:|
| TB729 | 58 | 56 | 2 | 0,0345 | 26/27 | 0,9630 |
| A15 | 127 | 117 | 10 | 0,0787 | 104/108 | 0,9630 |
| A19+A24 | 391 | 372 | 19 | 0,0486 | 383/408 | 0,9387 |
| C1 | 167 | 156 | 11 | 0,0659 | 126/134 | 0,9403 |

TB729 đạt hai mức mô tả của 73a e′ (rủi ro≤0,15; hit tập≥0,90). Khi giữ A19+A24, chỉ còn 103 dòng có bằng chứng để học sau loại cụm giao nhau [A1-A]; kết quả nhạy với quần thể nguồn. Không diễn giải như kiểm tra ngoài mới.

### Kết luận, lệch đặc tả và giới hạn

**NEGATIVE.** C1/C2/C4 gộp đạt: lỗi đơn 79→47, bớt 32 ở 29 cụm; U 142→304; thông tin giữ 1420 dòng. Đổi lại hạ cấp 126 câu đơn đúng. C3 trượt: 150/158=0,949367…<0,95, không làm tròn lên để cho đạt. C5 trượt: ECE đã trừ bias 0,032215…>M0 0,027960…. Không đổi λ, t, công thức ECE hoặc phạm vi sau khi thấy kết quả; không đề cử A1 vào PRIMARY-v2 [A1-S].

Các diễn giải đều được ghi vào cuối 81 trước answers: giữ câu nền nếu LAC không hợp lệ, lưới/nguyên tắc hòa, λ theo tầng, công thức ECE, M0, kiểm bỏ nguồn, cụm metadata TB729 và dựng x5 C1. Đây là các lựa chọn vận hành bổ sung, trong đó giữ câu nền khi LAC không hợp lệ là ngoại lệ được nêu rõ cho mệnh đề “p_top<t_d thì hạ cấp”. Hai lần gate dừng là sửa tính tương thích dump trước answers, không phải chọn lại luật sau chấm [A1-D, A1-G].

145 câu đơn có p_top dưới ngưỡng nhưng được giữ vì không có LAC hợp lệ/λ đạt. Có 81 câu đơn nền bất đồng với argmax logit; không thay khóa đơn bằng argmax. Vì vậy ECE p_top và hiệu chỉnh khóa đơn thực tế được báo riêng. ECE sửa bias là xấp xỉ bootstrap, không có bảo đảm bất thiên lệch hữu hạn mẫu. Tập LAC được chọn bằng độ phủ thực nghiệm trong fold, không tuyên bố bảo đảm conformal cho nguồn mới. Baseline dùng tham số A24 đã đóng băng theo yêu cầu, không chọn lại trong fold. Thiên lệch do nhiều lần dùng tập phát triển vẫn còn; cần tập kiểm tra ngoài mới để kết luận chuyển giao. Mọi địa chỉ, tên đường, tọa độ, xác suất và quyết định từng dòng chỉ ở data/interim.

### Kiểm thử và nguồn

- `python -m unittest tests.test_t2_a1_a4 -v`: **72 PASS** [A1-T]; gồm khôi phục logit/nhiệt độ, ràng buộc, LAC, không đọc nhãn fold ngoài, không chia cụm, kiểm SHA trước chấm.
- `python -m unittest discover -s tests -v`: **1166 test: 1138 PASS / 5 FAIL / 14 ERROR / 9 SKIP**. Tên cả 19 lỗi khớp hoàn toàn baseline A3, không có lỗi mới [A1-T, A1-V].
- Audit **PASS**: tái tính 3842 vector xác suất/quyết định ngoài fold và bỏ nguồn từ 36 mô hình đã lưu; sai khác xác suất lớn nhất 7,8×10⁻¹⁶; 0 giao cụm; hash 44 file mã cũ, answers A2/A3/A4 và C1 giữ nguyên [A1-V].
- Python WSL `~/.venv_dacn`, `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`. Ba lệnh stage riêng của script 119: `--part a1 --stage gate`, `--stage answers`, `--stage score`. Không cài dependency, không commit, không stash, không cập nhật tracker ngoài quyền ghi 81p.
- [A1-G]: [gate.json](../../../data/interim/evaluation/a1_a4_20261116/a1/gate.json), [log gate](../../../data/interim/agent_logs/a1_gate.log).
- [A1-D]: [dừng do thiếu code](../../../data/interim/agent_logs/a1_gate_initial_missing_code.log), [kiểm cụm không nhãn](../../../data/interim/agent_logs/a1_cluster_inspection.log), [dừng do thiếu default_key](../../../data/interim/agent_logs/a1_gate_initial_missing_default.log).
- [A1-T]: [test module](../../../data/interim/agent_logs/a1_pure_tests.log), [toàn repo](../../../data/interim/agent_logs/a1_full_tests.log), [baseline A3](../../../data/interim/agent_logs/a3_full_tests_20261117.log).
- [A1-A]: [answers_manifest.json](../../../data/interim/evaluation/a1_a4_20261116/a1/answers_manifest.json), [fold_receipts.json](../../../data/interim/evaluation/a1_a4_20261116/a1/fold_receipts.json), [log answers](../../../data/interim/agent_logs/a1_answers.log).
- [A1-S]: [metrics.json](../../../data/interim/evaluation/a1_a4_20261116/a1/metrics.json), [log score](../../../data/interim/agent_logs/a1_score.log).
- [A1-V]: [audit JSON](../../../data/interim/agent_logs/a1_final_audit.json), [script audit đọc](../../../data/interim/agent_logs/a1_final_audit.py).

## PRIMARY-v2 so PRIMARY+S1

**PRIMARY-v2 = PRIMARY+S1.** A2, A4, A3 và A1 đều NEGATIVE, không ghép gói nào. Đây là lựa chọn theo tiêu chí đã khai báo trên tập phát triển; chưa có kiểm tra ngoài mới. Bảng dưới áp dụng đồng thời cho hai hệ; mọi Δ giữa PRIMARY-v2 và PRIMARY+S1 đều bằng 0 [A1-S, A1-V].

| Bộ | Dòng | Đơn | Đúng | Lỗi | U | Tập≥2 | Trúng tập | Có thông tin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TB729 | 188 | 72 | 68 | 4 | 32 | 13 | 13 | 85 |
| A15 | 331 | 159 | 146 | 13 | 29 | 76 | 73 | 235 |
| A19 | 536 | 186 | 172 | 14 | 46 | 115 | 112 | 301 |
| A24 | 875 | 317 | 287 | 30 | 17 | 181 | 175 | 498 |
| C1 | 546 | 198 | 180 | 18 | 18 | 103 | 96 | 301 |
| Gộp | 2.476 | 932 | 853 | 79 | 142 | 488 | 469 | 1420 |

Tóm tắt bốn gói theo bộ. Cột gate là số đếm từng bộ; PASS của A2/A3 và NARROW A4 xét gộp, STRICT A4 xét cả gộp và C1, không áp ngưỡng riêng cho từng hàng. “NEGATIVE” là kết luận chính của gói, không suy ra mỗi bộ đều trượt mọi tiêu chí. A4 ghi N=NARROW, S=STRICT; chỉ C1 quyết định kết luận STRICT. Số chính là đúng/tổng của câu mới hoặc hit/tổng của tập thay đổi; A1 là tập hạ cấp. Nguồn: [A2-G, A2-S, A4-G, A4-S, A3-G, A3-S, A1-G, A1-S].

| Gói | Bộ | Gate (số đếm) | Số chính | Kết luận gói |
|---|---|---|---|---|
| A2 | TB729 | 2; PASS gộp | Đơn mới 0/2; tập 0/0; Δ thông tin +2 | NEGATIVE |
| A2 | A15 | 5; PASS gộp | Đơn mới 2/2; tập 1/1; Δ thông tin +3 | NEGATIVE |
| A2 | A19 | 18; PASS gộp | Đơn mới 11/12; tập 6/6; Δ thông tin +18 | NEGATIVE |
| A2 | A24 | 18; PASS gộp | Đơn mới 10/13; tập 4/4; Δ thông tin +17 | NEGATIVE |
| A2 | C1 | 17; PASS gộp | Đơn mới 11/12; tập 4/4; Δ thông tin +16 | NEGATIVE |
| A2 | Gộp | 60≥30; PASS | Đơn mới 34/41; tập 15/15; Δ thông tin +56 | NEGATIVE |
| A4 | TB729 | N=1, S=6; PASS gộp/C1 | N trúng 1/1; S đơn mới 2/2 (mô tả) | NEGATIVE |
| A4 | A15 | N=7, S=14; PASS gộp/C1 | N trúng 2/2; S đơn mới 3/3 (mô tả) | NEGATIVE |
| A4 | A19 | N=7, S=10; PASS gộp/C1 | N trúng 0/1; S đơn mới 2/2 (mô tả) | NEGATIVE |
| A4 | A24 | N=12, S=18; PASS gộp/C1 | N trúng 2/2; S đơn mới 4/4 (mô tả) | NEGATIVE |
| A4 | C1 | N=6, S=20; PASS gộp/C1 | N trúng 1/1; S đơn mới 3/3 (<10) | NEGATIVE |
| A4 | Gộp | N=33≥15, S=68≥15; C1 S=20≥15 | N trúng 6/7; S đơn mới 14/14 (mô tả) | NEGATIVE |
| A3 | TB729 | 7; PASS gộp | Đơn mới 0/0; tập 0/0; Δ thông tin 0 | NEGATIVE |
| A3 | A15 | 20; PASS gộp | Đơn mới 8/11; tập 6/6; Δ thông tin +17 | NEGATIVE |
| A3 | A19 | 61; PASS gộp | Đơn mới 12/15; tập 14/15; Δ thông tin +30 | NEGATIVE |
| A3 | A24 | 73; PASS gộp | Đơn mới 24/28; tập 14/17; Δ thông tin +45 | NEGATIVE |
| A3 | C1 | 69; PASS gộp | Đơn mới 13/17; tập 15/15; Δ thông tin +32 | NEGATIVE |
| A3 | Gộp | 230≥30; PASS | Đơn mới 57/71; tập 49/53; Δ thông tin +124 | NEGATIVE |
| A1 | TB729 | Receipt: 72 đơn, không cổng số | Hạ cấp trúng 6/7; Δ lỗi −1; ΔU +3 | NEGATIVE |
| A1 | A15 | Receipt: 159 đơn, không cổng số | Hạ cấp trúng 35/37; Δ lỗi −4; ΔU +3 | NEGATIVE |
| A1 | A19 | Receipt: 186 đơn, không cổng số | Hạ cấp trúng 22/26; Δ lỗi −5; ΔU +24 | NEGATIVE |
| A1 | A24 | Receipt: 317 đơn, không cổng số | Hạ cấp trúng 60/61; Δ lỗi −16; ΔU +99 | NEGATIVE |
| A1 | C1 | Receipt: 198 đơn, không cổng số | Hạ cấp trúng 27/27; Δ lỗi −6; ΔU +33 | NEGATIVE |
| A1 | Gộp | Receipt: 932 đơn, không cổng số | Hạ cấp trúng 150/158; Δ lỗi −32; ΔU +162 | NEGATIVE |

Không phát hành một hệ hợp mới hoặc chạy chấm lại các gói A2–A4. Các artifact và nguồn nhãn đã đóng băng được giữ nguyên; chỉ kết quả A1 và bảng tổng hợp số đếm được bổ sung trong lượt này.
