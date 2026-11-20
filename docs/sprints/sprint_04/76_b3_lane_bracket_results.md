# 76. B3 — Mốc ngõ/hẻm và luật kẹp giữa

**Kết luận: `NEGATIVE`.** D2 trượt: LANE đúng 56/67 câu mới, độ chính xác 0,8358, dưới 0,90. D1, D3, D4 đạt. Không đưa B3 vào PRIMARY-v2 cho C1 theo luật 75. Nguồn: `data/interim/evaluation/b3_lane_bracket_20261115/metrics.json`, `results.pooled`.

## Ghi trước khi nối đáp án

Áp dụng [75](75_b3_lane_bracket_declaration.md) và [75p](prompts/75p_agent_prompt_b3.md). Giữ các tham số đã khai báo. Chưa chấm trong giai đoạn này.

Hàm thuần và test tổng hợp được viết, chạy trước runner không nhãn. Bằng chứng: `data/interim/agent_logs/b3_pure_tests.log`. Test cả runner, ngăn truy cập `gold`, `gold_status`, `outcomes`, nằm trong `b3_targeted_tests.log` cùng thư mục.

Chi tiết hình học được ghi trước chấm: hợp các đường cùng khóa từ các dump, bỏ hình học trùng, chiếu theo hệ mét cục bộ. Dùng đường nối liên thông duy nhất giữa hai điểm chiếu. Không nối qua chỗ đứt, không gom hai làn đường bằng khoảng cách. Khi có nhiều điểm chiếu gần nhất hoặc nhiều đường nối, **dừng dòng đó** và giữ PRIMARY; không tự chọn đoạn thuận lợi. Đây là phần đặc tả chưa có luật phân xử. Ghi riêng số dòng dừng trong manifest không nhãn và bảng loại. Sai số tính toán hình học chỉ dùng để nhận lại cùng đỉnh; không phải ngưỡng ghép đường.

Hai mốc hòa số giữ thứ tự nguồn của B1: way trước, điểm số nhà sau. Hai điểm cùng nằm trong nhiều đa giác mà kiểm đoạn vẫn không phân giải được thì dừng dòng. Điểm đại diện way của mốc số nhà giữ đúng quy ước B1. Không suy thêm đa giác thiếu.

Danh sách được ghi của 75p không cho sửa khai báo 75, tracker hoặc `tests/test_data_pipeline.py`. Vì vậy phần làm rõ và mọi giới hạn được ghi tại báo cáo này; test mới chỉ nằm trong module được cho phép. Không thay đổi dữ liệu benchmark, split hoặc nhãn.

## Kết quả

**Ghi sau đóng băng, trước nối đáp án:** `answers_manifest.json` ghi thời điểm `2026-11-15T05:32:13.110170+00:00`. Có 1.930 dòng; LANE có 67 câu mới. SHA-256 `lane_answers.csv`: `f0aa732f02effa85a8e4e97a151adb497f7e12579d465e6e66e26966dc5f040f`. Nguồn: `data/interim/evaluation/b3_lane_bracket_20261115/answers_manifest.json` và `lane_answers.csv`.

**Phần chưa có luật trong khai báo, đã dừng trước chấm:** 5 dòng có nhiều đường nối (`STEP3_AMBIGUOUS_ROAD_PATH`), 2 dòng đường đứt (`STEP3_DISCONNECTED_ROAD`). Giữ PRIMARY cho cả hai nhóm. Không thử cách nối khác, không đổi tham số. Không có dòng `AMBIGUOUS_PROJECTION` hoặc `AMBIGUOUS_POLYGON`. Nguồn: trường `geometry_stops` của manifest và CSV không nhãn nêu trên. Báo cáo kết quả phải hiểu có giới hạn này; chưa thể gọi đây là kết quả của một luật chọn đường chưa được khai báo.

Bản báo cáo trước chấm được giữ tại `pre_score_report.md`, hash tại `pre_score_notes.json` cùng thư mục run. Chỉ sau khi tạo hai file này mới gọi `--score`. Thời điểm ghi kết quả chấm là `2026-11-15T05:32:54.490505+00:00`, sau thời điểm đóng băng nêu trên. Nguồn: `metrics.json`, `pre_score_notes.json`.

Trong các bảng dưới đây, **RUN** là `data/interim/evaluation/b3_lane_bracket_20261115/`. Mọi câu trả lời là dẫn xuất bằng luật từ OSM và đa giác v6; không phải quan sát trực tiếp địa chỉ cũ. Đáp án dùng lại từ các dump phát triển, chỉ nối ở bước chấm.

### D1–D6 trên tập gộp

Nguồn D1–D5: `RUN/metrics.json`, `results.pooled`; bảng máy đọc `RUN/tables/d1_d6.csv`. D6 đã sửa theo review, nguồn riêng: `RUN/posthoc/d6_b3_s1.csv`; không sửa bảng hay metrics cũ.

| Mã | Kết quả | Đánh giá theo 75 |
| --- | --- | --- |
| D1 | 56 câu mới đúng, trong 67 câu LANE; 11 sai | Đạt ngưỡng ≥20 |
| D2 | 0,8358; CI cụm 95% [0,7465; 0,9206] | Trượt ngưỡng điểm ≥0,90 |
| D3 | 0 câu đơn PRIMARY bị đổi | Đạt |
| D4 | Câu mới đúng ở 43 mã phường mới | Đạt ngưỡng ≥5 |
| D5 | 1 CONFLICT; tập → đơn 47, từ chối → đơn 20; trong 47 có 3 tập một phường | Mô tả |
| D6 | B3+S1 so PRIMARY+S1: Δ câu đơn +64, Δ đúng +53, Δ lỗi +11; 3 câu LANE trùng tập một phường | Mô tả, xem bảng đối chiếu đã sửa bên dưới |

CI lấy mẫu lại toàn cụm mã phường mới trong các dòng LANE, B=10.000, seed=20261014, percentile, α=0,05. Có 47 cụm LANE; mỗi mẫu lặp giữ mọi dòng thuộc cụm được rút. D2 xét ước lượng điểm theo khai báo; không dùng cận CI để thay tiêu chí. Nguồn: `RUN/metrics.json`, `D2_cluster_ci`, và `scripts/116_run_t2_b3_lane_bracket.py::summarize`.

### Theo bộ

Nguồn: `RUN/metrics.json`, `results` và `RUN/tables/d1_d6.csv`. Số cụm đúng không cộng được giữa các bộ vì có mã trùng. Cột D6 dưới đây là phép so cũ giữa hai nhóm dòng khác nhau, giữ để truy nguyên; dùng bảng D6 sửa ở phần đối chiếu để diễn giải.

| Bộ | Dòng chính | LANE mới | Đúng | Sai | D2 | CI cụm 95% | D3 đổi đơn cũ | D4 cụm đúng | D5 CONFLICT | D6 Δ đúng / Δ lỗi |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| TB729 | 188 | 6 | 6 | 0 | 1,0000 | Không ước lượng: DEGENERATE | 0 | 6 | 0 | +3 / 0 |
| A15 | 331 | 15 | 13 | 2 | 0,8667 | [0,6922; 1,0000] | 0 | 12 | 0 | +3 / +2 |
| A19 | 536 | 18 | 15 | 3 | 0,8333 | [0,6667; 1,0000] | 0 | 15 | 0 | +4 / +2 |
| A24 | 875 | 28 | 22 | 6 | 0,7857 | [0,6250; 0,9286] | 0 | 17 | 1 | −1 / +4 |
| Gộp | 1.930 | 67 | 56 | 11 | 0,8358 | [0,7465; 0,9206] | 0 | 43 | 1 | +9 / +8 |

TB729 có mọi đơn vị chấm LANE cùng đúng. Hàm bootstrap hiện có trả `DEGENERATE/ALL_UNITS_IDENTICAL`, cận CI là null; không thay bằng [1;1]. Nguồn: `RUN/metrics.json`, `results.tb729.D2_cluster_ci`.

Tập gộp có 795 **mã phường mới**. Trường `cluster` sẵn có trong dump có 796 giá trị, vì có dòng TB729 thiếu mã và dùng khóa dự phòng. Riêng toàn bộ 67 dòng LANE có mã; `cluster == code` ở cả 67 dòng, ứng với 47 mã. CI D2 và D4 dùng đúng mã phường mới, không bị nhóm dự phòng chi phối. Nguồn: `RUN/metadata_audit.json` và `data/interim/evaluation/b0_dev_pooled_v2_20261112/pooled_summary.json`. Không sửa dump hoặc khóa cụm đã đóng băng.

### Dòng dừng theo thứ tự

Mỗi dòng chỉ ghi **điều kiện đầu tiên không đạt**. `CONFLICT` nằm trong bước 4, không cộng lại lần nữa. Nguồn: `RUN/tables/steps.csv` và `RUN/metrics.json`, `D5_steps`.

| Điều kiện | TB729 | A15 | A19 | A24 | Gộp |
| --- | ---: | ---: | ---: | ---: | ---: |
| PRIMARY đã có đơn: giữ nguyên | 69 | 149 | 174 | 292 | 684 |
| Không tên đường | 79 | 37 | 126 | 211 | 453 |
| Không tách được số truy vấn | 4 | 0 | 1 | 0 | 5 |
| Đủ đầu vào để xét bước 1 | 36 | 145 | 235 | 372 | 788 |
| Bước 1: không có kẹp cùng chẵn/lẻ | 22 | 109 | 192 | 304 | 627 |
| Bước 2: khoảng số >100 | 1 | 11 | 15 | 16 | 43 |
| Bước 3: hai điểm không cùng đa giác cũ | 6 | 9 | 9 | 18 | 42 |
| Bước 3: đường đứt | 1 | 0 | 0 | 1 | 2 |
| Bước 3: nhiều đường nối, dừng phần chưa có luật | 0 | 1 | 1 | 3 | 5 |
| Bước 3: tỷ lệ đoạn <90% | 0 | 0 | 0 | 1 | 1 |
| Bước 4: CONFLICT với tập PRIMARY | 0 | 0 | 0 | 1 | 1 |
| Bước 4: ngoài tập ứng viên | 0 | 0 | 0 | 0 | 0 |
| LANE được trả lời | 6 | 15 | 18 | 28 | 67 |

Tổng loại ở bước 1–4 lần lượt là **627, 43, 50, 1**; 788 − 627 − 43 − 50 − 1 = 67. Bước 3 đã tách cả kiểm điểm, kiểm đoạn và hình học chưa xác định được đoạn. Nguồn: bảng `steps.csv` nêu trên.

**Lưu ý nhãn bước loại:** theo [75, mục 8, lệch 4](75_b3_lane_bracket_declaration.md#8-sửa-đổi-1--ghi-lệch-đặc-tả-15112026-điều-phối-ghi-theo-review), bước 3 chỉ xét đa giác ứng viên, nên trường hợp ngoài tập ứng viên đã bị tính ở bước 3. Vì vậy nhãn `STEP4_NOT_CANDIDATE` (dòng “Bước 4: ngoài tập ứng viên”) luôn bằng 0; `CONFLICT` vẫn có thể xảy ra và lần này bằng 1. Không hiểu mọi loại ở bước 4 đều bằng 0.

| Nguồn câu LANE | TB729 | A15 | A19 | A24 | Gộp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tập → đơn, gồm tập một phường | 4 | 11 | 13 | 19 | 47 |
| Trong đó tập một phường | 0 | 1 | 0 | 2 | 3 |
| Từ chối → đơn | 2 | 4 | 5 | 9 | 20 |

Nguồn: `RUN/tables/d1_d6.csv`, các cột `D5_from_set`, `D5_from_set1`, `D5_from_refusal`.

Mốc way sau kiểm thời điểm/tên có 9.784 way; xác định được miệng ngõ cho 9.754 way, gồm 7.318 mốc ≤30 m được giữ và 2.436 mốc >30 m bị loại; 30 way không tìm được đường chính. Đây là số mốc toàn phạm vi khóa đường, **trước** lọc phường mới ±50 m cho từng truy vấn; không phải số dòng được trả lời. Nguồn: `RUN/answers_manifest.json`, `anchor_counts`. Không đổi cổng B1 để khớp số B3.

### Đối chiếu PRIMARY+S1

**D6 sửa theo review:** áp dụng S1 ở cả hai vế. B3+S1 dùng câu cuối đã đóng băng của B3; nếu câu đó trống thì lấy phần tử duy nhất của tập PRIMARY. PRIMARY+S1 dùng câu đơn PRIMARY, nếu trống thì lấy tập một phường. Không cộng hai lần các câu LANE trùng tập một phường. Script tự tính từ câu trả lời đóng băng, kiểm SHA của cả hai CSV và toàn bộ nguồn trước khi đọc đáp án; không chạy lại `--answers-only` hoặc `--score`. Nguồn: `RUN/posthoc/d6_b3_s1.csv`, kiểm chứng tại `RUN/answers_manifest.json`.

| Hệ | Câu đơn | Đúng | Sai |
| --- | ---: | ---: | ---: |
| B3+S1 | 798 | 726 | 72 |
| PRIMARY+S1 | 734 | 673 | 61 |
| Chênh | +64 | +53 | +11 |

Có **3 câu LANE trùng tập một phường** (TB729: 0, A15: 1, A19: 0, A24: 2), nên 67 câu LANE chỉ thêm 64 câu đơn so PRIMARY+S1. Không diễn giải kết quả này thành cải thiện đạt yêu cầu rủi ro.

| Bộ | B3+S1: đơn / đúng / lỗi | PRIMARY+S1: đơn / đúng / lỗi | Δ đơn / đúng / lỗi | LANE trùng tập một phường |
| --- | --- | --- | --- | ---: |
| TB729 | 78 / 74 / 4 | 72 / 68 / 4 | +6 / +6 / 0 | 0 |
| A15 | 173 / 158 / 15 | 159 / 146 / 13 | +14 / +12 / +2 | 1 |
| A19 | 204 / 187 / 17 | 186 / 172 / 14 | +18 / +15 / +3 | 0 |
| A24 | 343 / 307 / 36 | 317 / 287 / 30 | +26 / +20 / +6 | 2 |
| Gộp | 798 / 726 / 72 | 734 / 673 / 61 | +64 / +53 / +11 | 3 |

**Số cũ +9 đúng / +8 lỗi so hai nhóm dòng khác nhau:** PRIMARY+B3 chỉ có 751 câu đơn (682 đúng, 69 lỗi), còn PRIMARY+S1 có 734 (673 đúng, 61 lỗi). Vế B3 không coi các tập một phường chưa qua LANE là câu đơn, còn vế S1 có. Vì vậy phép trừ cũ không đo phần tăng thêm của B3 khi đã áp dụng S1. Giữ nguyên `metrics.json`, `tables/d1_d6.csv`, `tables/systems.csv` để truy nguyên; số D6 mới chỉ nằm trong `posthoc`.

## Hậu nghiệm (chỉ mô tả)

Tự tính bằng `--posthoc-d6` trên **67 câu LANE đã đóng băng**, nguồn `RUN/posthoc/by_dataset_source.csv`. Chỉ dùng hai CSV câu trả lời và đáp án trong dump, kiểm SHA trước khi đọc đáp án; không dựng lại mốc. Các hàng theo hai chiều phân nhóm cùng 67 câu, không cộng chéo chiều.

| Chiều | Nhóm | Câu LANE | Đúng | Lỗi |
| --- | --- | ---: | ---: | ---: |
| Bộ | TB729 | 6 | 6 | 0 |
| Bộ | A15 | 15 | 13 | 2 |
| Bộ | A19 | 18 | 15 | 3 |
| Bộ | A24 | 28 | 22 | 6 |
| Nguồn câu | Từ chối → đơn | 20 | 19 | 1 |
| Nguồn câu | Tập → đơn (gồm tập một phường) | 47 | 37 | 10 |

Theo reviewer (chạy lại có ghi mốc, scratchpad), 11/11 lỗi đến từ cặp hai mốc ngõ (11/55); cặp có điểm số nhà đúng 12/12; mẫu quá nhỏ.

Đây là phân tích sau khi biết kết quả trên tập phát triển đã dùng nhiều lần. **Không dùng các nhóm này để chỉnh luật/ngưỡng rồi báo lại trên cùng tập.** Không suy ra luật mới từ việc 12 câu có điểm số nhà đều đúng. Kết luận B3 vẫn là `NEGATIVE`; D1–D4 và quyết định không đưa B3 vào PRIMARY-v2 cho C1 giữ nguyên.

## Kiểm thử và phạm vi ghi

**Sửa theo review ngày 15/11/2026:** `python -m unittest tests.test_t2_b3_lane_bracket -v` chạy qua WSL với `~/.venv_dacn`: **24 test PASS**. Hai test mới kiểm S1 cho cả hai vế (giữ tập một phường chưa có LANE, ưu tiên câu cuối B3, không đếm trùng) và chặn đọc đáp án khi SHA sai ở chế độ hậu nghiệm. Không chạy lại hai chế độ tạo/chấm trên run hiện có, không sửa metrics, không commit. Các số kiểm thử bên dưới là lịch sử lần chạy ban đầu.

Nguồn kiểm thử: `data/interim/agent_logs/b3_pure_tests.log`, `b3_targeted_tests.log`, `b3_full_tests.log`; đối chiếu và kiểm file ở `RUN/validation.json`.

- Hàm thuần: 14 test PASS, chạy trước khi viết/chạy runner không nhãn.
- Lệnh nghiệm thu ba module của 75p: 52 test PASS. Module B3 có 21 test, bao gồm toàn tuyến `--answers-only` với đối tượng từ chối truy cập nhãn, từ chối hash sai trước khi nạp đáp án, D6 tính S1, hình học lỗ/nhánh/đứt/đa lộ trình và biên ngưỡng.
- Toàn repo: 1.060 test; 5 FAIL, 14 ERROR, 9 SKIP. Danh sách đầy đủ 19 tên lỗi **khớp từng tên** với `b0_b1_run5_test_comparison.json`; không có lỗi B3 mới. Đây là lỗi môi trường/hiện vật và hash đã biết trong worktree, không báo toàn repo PASS.
- Kiểm SHA-256, schema, UTF-8 BOM và khóa dòng duy nhất: PASS. Hai CSV câu trả lời có 1.930 dòng mỗi file, không trùng khóa `(dataset,row_id)`. Các bảng chỉ chứa mã và số liệu.
- Kiểm hash 579 file mã/tài liệu/cấu hình có sẵn ngoài danh sách được sửa: không thay đổi. SHA-256 các dump, OSM thô, snapshot và chỉ mục điểm cũng được kiểm lại từ manifest. Nguồn: `RUN/validation.json`, `answers_manifest.json`.
- Kiểm độc lập trên từng dòng: đơn cũ không đổi; `final_answer = lane_answer` nếu có LANE, ngược lại giữ đơn PRIMARY; LANE thuộc tập ứng viên và tập PRIMARY nếu đang có tập. PASS. Nguồn: `RUN/metadata_audit.json`.

Không commit, không stash. Không cập nhật tracker, README hoặc file được bảo vệ vì nằm ngoài danh sách được ghi. Những thay đổi có sẵn trước phiên được giữ nguyên.

## Giới hạn và lệch đặc tả

Tập phát triển đã dùng nhiều lần. Đây là chẩn đoán trên tập phát triển; không phải kết quả kiểm tra ngoài mới. Không đổi tham số sau khi xem nhãn, không thử thêm biến thể để cứu D2. Giữ mọi câu trả lời và manifest đã đóng băng.

Đối chiếu [75, mục 8 — Sửa đổi 1](75_b3_lane_bracket_declaration.md#8-sửa-đổi-1--ghi-lệch-đặc-tả-15112026-điều-phối-ghi-theo-review), có bốn lệch đặc tả:

1. Chưa có luật chọn đoạn khi nhiều đường nối hoặc đường đứt: dừng 7 dòng (5 nhiều đường nối, 2 đứt), giữ PRIMARY. Điểm chiếu mơ hồ và nhiều đa giác đạt đồng thời cũng dừng, nhưng lần này không gặp.
2. Mốc loại a dùng điểm trên way ngõ gần đường chính nhất, chưa chiếu lên đường chính như mục 2 khai báo; lệch tối đa 30 m. Kiểm hai điểm thuộc đa giác chịu ảnh hưởng; kiểm đoạn vẫn dùng điểm chiếu. Lệch này do review phát hiện, chưa có trong ghi chú trước chấm.
3. Khi số nhà trống và loại `STREET_LANE`, lấy số ngõ trong chuỗi làm số truy vấn; 1 câu LANE dùng cách này. Review phát hiện lệch này.
4. Ngoài tập ứng viên được tính ở bước 3, nên nhãn ngoài ứng viên ở bước 4 luôn 0; không đổi câu trả lời.

Mục 8 do điều phối ghi sau review; không coi cả bốn lệch đều đã được ghi trong `pre_score_report.md`. Bằng chứng trước chấm và giới hạn ghi nhận từng lệch theo mục 8 được giữ nguyên. Không hiện thực thêm luật để cứu D2.

Tên ngõ có thể không tuân quy ước số nhà. Mốc số nhà giữ điểm đại diện way như B1. Đa giác v6 và OSM có thể lệch biên. Không coi kiểm đoạn đạt là chứng minh đáp án hành chính đúng. Các hạn chế nguồn dữ liệu của [75](75_b3_lane_bracket_declaration.md) vẫn áp dụng.

## Tái lập

Để tính các bảng hậu nghiệm, đã chạy `python -m scripts.116_run_t2_b3_lane_bracket --posthoc-d6` trong WSL. Chế độ này giữ nguyên CSV đã có nếu nội dung trùng, từ chối nếu khác. Kiểm SHA hai CSV câu trả lời và các dump trước khi nạp đáp án; không đọc PBF, snapshot hoặc chỉ mục mốc. Giữ kiểm hash mã luật và script nguồn, miễn script 116 và test B3 được phép sửa theo review; không thay manifest gốc. `posthoc/audit.json` và `lane_descriptive.csv` là hiện vật lần trước, không phải đầu ra lần này. Không chạy lại các lệnh lịch sử tạo/chấm dưới đây trên run hiện có.

Chạy trong WSL, tại worktree, dùng `~/.venv_dacn`, đặt `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1`. Không cài dependency. Các lệnh đã chạy, theo thứ tự:

```bash
python -m unittest tests.test_t2_b3_lane_bracket -v
python -m unittest tests.test_t2_b3_lane_bracket tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve -v
python -u -m scripts.116_run_t2_b3_lane_bracket --answers-only
# Kiểm/lưu ghi chú trước chấm; sau đó mới nối nhãn:
python -u -m scripts.116_run_t2_b3_lane_bracket --score
python -m unittest discover -s tests -v
```

Kiểm thử toàn repo thực tế chạy song song với `--answers-only`, sau khi test hàm thuần và nhóm nghiệm thu đã PASS. Nó không nối đáp án B3. Log mỗi lệnh ở `data/interim/agent_logs/b3_*.log`. Kiểm cuối dùng `b3_validate.py` và `b3_metadata_audit.py` cùng thư mục log; chỉ ghi kiểm chứng trong RUN.

Runner từ chối ghi đè thư mục câu trả lời hoặc kết quả chấm đã có. Không xóa run này để chạy lại. Để kiểm hiện vật hiện có, chạy hai script kiểm chứng ở thư mục log. Manifest lưu hash mã, test, dump, nguồn mốc và cấu hình PRIMARY A24 đã đóng băng. Không chọn lại tham số khi tái lập. Danh sách file tạo mới chính:

- `src/evaluation/t2_lane_bracket.py`
- `scripts/116_run_t2_b3_lane_bracket.py`
- `tests/test_t2_b3_lane_bracket.py`
- `docs/sprints/sprint_04/76_b3_lane_bracket_results.md`
- `RUN/lane_answers.csv`, `primary_answers.csv`, `answers_manifest.json`, `metrics.json`
- `RUN/tables/d1_d6.csv`, `steps.csv`, `systems.csv`
- `RUN/pre_score_notes.json`, `pre_score_report.md`, `validation.json`, `metadata_audit.json`
