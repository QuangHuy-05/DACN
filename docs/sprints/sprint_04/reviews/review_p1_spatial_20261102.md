# Review độc lập gói P1: đối chiếu đa giác phường mới trên Data 07 (02/11/2026)

Hợp đồng: [17m](../prompts/17m_agent_prompt_spatial_t2.md) + Khối chung của [07](../prompts/07_agent_prompts_group1.md); quyết định 13 của [24](../24_owner_decisions_20261015.md). Quy trình 8 bước theo [07b](../prompts/07b_reviewer_prompt_group1.md) và [17b](../prompts/17b_reviewer_prompt_group2_group3.md). Người review chỉ đọc, chỉ tạo file này. Không gọi mạng, không cài gì, dùng git của Windows. Script kiểm tra nằm ngoài repo (scratchpad của phiên review).

## 1. Phán quyết

**CHẤP NHẬN CÓ ĐIỀU KIỆN.** Mọi con số chấm điểm chính đều được tái lập bằng một đường độc lập dựng lại đa giác từ file `.osh.pbf` thô, không import mã của gói: 599/600, 21/21, dòng lệch `way:1350645039` cách biên 51,4 m, đường độ nhạy buffer khớp từng số. Bộ test PASS. Điều kiện: sửa tiêu đề và kết luận. Bằng chứng mới cho thấy nhãn phường mới của cả 21 dòng "Tách — một phần" được gán trong **một changeset duy nhất, hai ngày sau lần sửa cuối của đa giác `00004`**. Ngoài ra lát cắt này chỉ có một đáp án, nên 21/21 gần như là phép kiểm vòng lặp. Cụm "giải quyết điểm yếu … về mặt khả thi" phải bỏ. Báo cáo cũng cần ghi rõ việc v1, v2 đã bị xoá.

Số phát hiện: **0 CHẶN, 2 QUAN TRỌNG, 5 NHỎ.**

## 2. Bảng 8 bước

| Bước | Kết quả | Bằng chứng ngắn |
|---|---|---|
| 1. Phạm vi file | Đạt một phần | Git của Windows: file mới đúng danh sách gói (cộng các file loại trừ đã nêu); không file tracked nào bị sửa ngoài hai file slide. SHA-256 hiện tại của Data 07, `edges.csv`, file tham chiếu, `osm_old_snapshot_full.csv` và file OSM khớp `input_sha256`. `data/interim/` đã gitignore. **Lệch hợp đồng:** đầu ra là `_v3`/`boundaries_s4_v3`, còn hợp đồng ghi `_v1`/`boundaries_s4_v1`; v1, v2 đã xoá (Q2) |
| 2. Bộ test | Đạt | ĐÃ KIỂM: `Ran 759 tests … OK (skipped=8)` = 751 PASS / 8 SKIP / 0 FAIL; `tests.test_t2_spatial` có 32 test, OK. Test dùng hình tự dựng và file `.osm` tổng hợp, không có địa chỉ thật. Guard từ chối ghi đè: tôi chạy lại script vào `_v3`, script dừng với `exit=3` trước khi ghi gì |
| 3. Tái lập | Đạt (bằng đường độc lập) | Tôi không chạy lại script của gói vào thư mục tạm. Thay vào đó tôi tự dựng lại toàn bộ (51 giây, RSS 2,9 GB) và được cùng số chấm (mục 4) |
| 4. Tính đúng của con số | Đạt | Mục 4. McNemar tính tay khớp. Mẫu số 600 gồm cả dòng từ chối |
| 5. Rò rỉ, thiết kế | Đạt một phần | Đường suy luận đọc toạ độ OSM, không đọc `MaPhuongXaMoi`; CAND đọc đích của khoá cũ từ văn bản (đúng định nghĩa). Không dùng test Sprint 3. Vòng lặp OSM: Q1. Luật bước 6 đổi sau khi thấy v1: Q2 |
| 6. Đối chiếu hợp đồng | Đạt một phần | Đủ hệ, buffer, lát cắt, ghép cặp, khả thi, ODbL. Thiếu: version ghi trong hợp đồng và bản khai báo bất biến (Q2) |
| 7. Diễn giải | Không đạt (sửa được) | Tiêu đề và kết luận nói quá: Q1 |
| 8. Mã nguồn | Đạt | Không thấy lỗi làm sai kết quả; có N2 (thiên lệch diện tích do dùng mặt cầu) và N4 (role `subarea` không được kiểm) |

## 3. Phát hiện

### CHẶN

Không có.

### QUAN TRỌNG

**Q1. Tiêu đề và kết luận diễn giải 599/600 và 21/21 quá mức. Bằng chứng mới cho thấy nhãn của 21 dòng "một phần" nhiều khả năng được gán theo chính đa giác này.**
- Vị trí: `docs/sprints/sprint_04/36_t2_spatial_results.md` dòng 1 (tiêu đề "… giải thích 599/600 …") và dòng 5 ("Kết quả này **giải quyết điểm yếu "Tách — một phần" trên Data 07 về mặt khả thi**").
- Tái lập (ĐÃ KIỂM, bằng chứng phụ của người review, chưa phải kết quả của gói): đọc lịch sử của 21 phần tử "Tách — một phần" và của quan hệ `19331652` (đa giác `00004`) từ `vietnam-internal.osh.pbf`, tìm phiên bản đầu tiên có thẻ `addr:*` bằng tên phường mới của `00004`.
- Quan sát:
  - Cả 21/21 phần tử nhận thẻ đó trong **cùng một changeset `181072745`**, lúc 2026-04-08T23:18:18Z.
  - Quan hệ `19331652` tạo ngày 2025-07-07 (v1); phiên bản cuối là v13 ngày **2026-04-06**, tức hai ngày trước changeset trên.
  - Data 07 không có dòng nào của Đội Cấn hay Kim Mã mang đích khác `00004`: 19/19 Đội Cấn và 2/2 Kim Mã đều là `00004`. Lát cắt vì vậy không kiểm được khả năng phân biệt hai đích của một phường bị tách; nó chỉ cho thấy các điểm này nằm trong `00004`.
- Kỳ vọng: báo cáo có nêu vòng lặp ở kết luận (ii) và ở mục 6, nên phần giới hạn là đạt. Nhưng tiêu đề chỉ ghi "không phải hệ triển khai", không nhắc vòng lặp. Kết luận lại nói "giải quyết", trong khi bằng chứng ít vòng lặp nhất có trong repo (dấu thời gian) cho thấy 21/21 gần như là hệ quả của cách gán nhãn.
- Ảnh hưởng: phát biểu "đa giác giải quyết Tách — một phần" có thể bị chép sang chương report hoặc slide.
- Cách sửa: đổi tiêu đề, ví dụ "Đa giác OSM khớp 599/600 nhãn T2 của Data 07 (21/21 dòng "Tách — một phần"); nhãn và đa giác cùng nguồn OSM nên đây là độ khớp nội bộ, không phải kiểm chứng". Bỏ chữ "giải quyết". Thêm một đoạn ở mục 4.3 hoặc mục 6 về changeset chung và về việc lát cắt chỉ có một đáp án; ghi nguồn là review, hoặc để phiên hiện thực tự đo lại và dán nhãn phụ. Nên giữ câu "Không có kết quả âm nào ở bước đo", nhưng thêm rằng độ khớp không chứng minh được giá trị ngoài OSM.

**Q2. v1, v2 đã bị xoá: lệch hợp đồng, mất bằng chứng; bản khai báo trước khi chấm không còn tồn tại như một file riêng.**
- Vị trí: `36_t2_spatial_results.md` dòng 3 và mục 2 (gạch cuối); `scripts/88_run_t2_spatial.py` dòng 36–42 (`VERSION_REASON`) và dòng 468–477 (`manifest.update(... "stage": "completed")` ghi đè file `run_manifest.json` đã ghi ở giai đoạn `DECLARED_BEFORE_SCORING`); docstring dòng 5 vẫn ghi `_v1`.
- Quan sát:
  - Hợp đồng 17m giao thư mục `t2_spatial_20261102_v1/` và `boundaries_s4_v1/`. Nó yêu cầu "nếu buộc phải đổi thì tăng version run và ghi lý do", tức là giữ bản cũ. Tiền lệ của dự án ([19](../19_data_feasibility_g2_6.md) dòng 4) giữ v1, v2 và "không ghi đè".
  - Trong `_v3/run_manifest.json` cuối cùng, `stage` = `completed`. Bằng chứng còn lại cho "khai báo trước" chỉ là `created_at` 07:34:53Z, sớm hơn mọi file bảng (07:36:25Z), cộng với thứ tự gọi trong `execute()` (ĐỌC MÃ: `write_declared_manifest` chạy trước `build`, `quality`, `score`).
  - Khai báo ở v3 có trước phần chấm của v3, nhưng có **sau** khi v1 đã được chấm và xem.
  - Luật đa giác phường cũ ở bước 6 đổi sau khi thấy đầu ra v1 (147 quan hệ, không có Đội Cấn/Kim Mã). Con số 53,5% ở mục 4.3 chỉ có được nhờ luật "rộng" chọn sau đó.
- Phần không kiểm được: nội dung của v1, v2 và tuyên bố "mọi bảng chấm điểm giống từng byte" (đã xoá, không còn hash ở đâu). Thư mục ghi chú chung của phiên cũng trống.
- Giảm nhẹ (ĐÃ KIỂM + ĐỌC MÃ):
  - Buffer 10 m và 0/5/20/50 m, ngưỡng 10%/25% đều do 17m quy định, agent không tự chọn. Agent chỉ tự chọn ngưỡng chồng nhau 5% và láng giềng 20 m, và hai ngưỡng này không đổi kết quả (600/600 dòng `GOLD_QUALIFIED` và `LOCAL_QUALIFIED`).
  - `score()` không dùng `old_wards`. Way và node đọc thêm cho phường cũ không đổi giá trị toạ độ của phần tử khác.
  - Phép dựng độc lập của tôi cho cùng số chấm.
  - Vậy việc đổi luật bước 6 không ảnh hưởng tới chấm.
- Cách sửa: trong 36, ghi rõ v1, v2 đã xoá và tuyên bố "giống từng byte" chỉ do phiên hiện thực tự kiểm, review không kiểm được. Ghi rằng luật "rộng" của bước 6 được chọn sau khi thấy v1 (hậu nghiệm, chỉ cho phép đếm khả thi) và giữ báo cả hai luật như hiện nay. Lần sau giữ các version cũ và ghi khai báo vào một file bất biến (hoặc giữ khối `declared` riêng trong manifest). Sửa docstring `_v1`. Chủ dự án quyết định có chấp nhận việc xoá hay không; tôi không đề nghị chạy lại.

### NHỎ

**N1. Hơn một phần ba trong 290 đơn vị "lệch > 10%" nhiều khả năng do cột diện tích tham chiếu, không phải do đa giác.**
- Vị trí: 36 mục 3.1 ("Không điều tra nguyên nhân …").
- Tái lập (ĐÃ KIỂM, đọc `polygon_quality_units.csv` và file tham chiếu bằng pandas):
  - Đơn vị có tên duy nhất: 116/2.719 lệch > 10% (4,3%).
  - Đơn vị có tên trùng giữa các tỉnh: 174/532 (32,7%).
  - Trong 246 tên trùng, **100 tên có cùng một giá trị diện tích cho mọi đơn vị cùng tên**. 122/290 đơn vị lệch > 10% thuộc nhóm này.
  - Tỉnh của các đơn vị này (cha và đa giác tỉnh đồng ý) không mâu thuẫn, nên dấu hiệu nghiêng về việc cột diện tích được ghép theo tên ở bảng nguồn. Đây là suy luận.
- Ảnh hưởng: không ảnh hưởng Data 07: 22/23 mã có tên duy nhất; `27169` trùng tên nhưng lệch −0,8%. Có ảnh hưởng nếu sau này dùng cổng chất lượng cho E2 (52 đơn vị).
- Cách sửa: ghi số này vào mục 3.1 và `data_quality.md`; coi cổng diện tích của đơn vị tên trùng là không đáng tin.

**N2. Diện tích tính trên mặt cầu authalic nhưng dùng vĩ độ trắc địa, nên lớn hơn diện tích trên ellipsoid khoảng +0,3% đến +0,4% một cách hệ thống.**
- Vị trí: `src/data/osm_boundaries.py` (`laea_project`).
- Toán của test đúng: mũ cầu bán kính 100 km có tỷ số trong 5·10⁻⁴; hộp kinh–vĩ ở ngoài tâm chiếu khớp công thức mặt cầu. Test chỉ kiểm tính đẳng diện trên mặt cầu, không kiểm sai khác so với ellipsoid WGS84.
- Tái lập: tôi tính diện tích trên ellipsoid bằng vĩ độ authalic với bán kính R_q.
  - `00004`: −1,02% (của tôi) so với −0,75% (của gói).
  - Trên 2.742 mã chung: trung vị |chênh| 0,31%, lớn nhất 3,7%.
  - Số lệch > 10%: 118 (của tôi) so với 117 (của gói).
- Không đơn vị nào của Data 07 đổi hạng. Cách sửa: thêm một câu vào 36 mục 2 (không cần sửa mã).

**N3. Mục 1 của 36 ghi "3.299 quan hệ phường mới còn hiệu lực".** Thực tế có 3.421 relation `admin_level=6` còn hiệu lực (tôi đếm lại); 3.299 là số relation có tên khớp tham chiếu. 122 relation không khớp tên không được nêu. Cách sửa: sửa câu và thêm số 122.

**N4. Quan hệ tỉnh cha lấy từ mọi member kiểu `r`, không kiểm role `subarea`, trong khi manifest và báo cáo ghi "thành viên `subarea`".**
- Vị trí: `scripts/88_run_t2_spatial.py` dòng 280–282.
- Không thấy ảnh hưởng: ở mọi đơn vị tên trùng được phân giải, tỉnh cha và tỉnh theo đa giác đều đồng ý.
- Cách sửa: kiểm role, hoặc sửa mô tả.

**N5. Mục 4.3 (Đội Cấn 53,5% về `00004`) thiếu hai chi tiết.**
- Số đúng (ĐÃ KIỂM bằng phép dựng của tôi):
  - Đội Cấn: `00004` 0,5351 / `00008` 0,4649.
  - Kim Mã: `00008` 0,4616 / `00025` 0,4247 / `00004` 0,1135.
  - Diện tích 0,410 và 0,471 km².
- Diễn giải "chưa xác định nguyên nhân" và nhãn suy luận (e) là đúng mức. Hai chi tiết còn thiếu:
  - Đa giác cũ là phiên bản quan hệ ngày 2024-11-23 (phiên bản `administrative` cuối cùng trước khi đổi sang `historic`), ghép với way ở góc nhìn ≤ 30/06/2025, nên các phần lấy từ hai thời điểm khác nhau.
  - Tỷ lệ 53/47 gần chia đôi, nằm trong mức sai số hợp lý của một ranh không chính thức. Vì vậy chưa đủ để nói bảng nguồn mâu thuẫn với OSM.
- Cách sửa: thêm hai ý đó. Nên đề xuất thêm phép kiểm theo dân số hoặc theo văn bản nghị quyết nếu muốn kết luận.

## 4. Bảng đối chiếu số

"Tôi tính" là phép dựng độc lập: polygonize thay cho linemerge; diện tích trên ellipsoid; điểm của way theo `representative_point` và cả centroid; phân giải tên duy nhất cộng hộp giới hạn Hà Nội/TP.HCM cho tên trùng; chấm trên **cả 600 dòng** (không chỉ mẫu 60 + 21).

| Con số trong gói | Gói | Tôi tính | Khớp |
|---|---|---|---|
| Relation `admin_level=6` còn hiệu lực | (17m: 3.421) | 3.421 | khớp |
| Relation có tên khớp tham chiếu / dựng được / thiếu way | 3.299 / 3.298 / 1 | 3.299 / 3.298 / 1 | khớp |
| Đơn vị có đa giác hợp lệ / phủ | 3.255 / 98,0% | 3.255/3.321 = 98,01% (từ bảng của gói) | khớp (số học) |
| Toạ độ Data 07 có được | 600/600 | 600/600; chênh tối đa với điểm của gói 0,08 m; 202 node trùng `HinhHoc` của snapshot (chênh 0 m) | khớp |
| ORACLE-ANY đúng | 599/600 | 599/600 (theo cả representative_point lẫn centroid) | khớp |
| "Tách — một phần" | 21/21 | 21/21 | khớp |
| Dòng lệch | `way:1350645039`, nhãn `00190`, điểm `00235`, 51,4 m | cùng dòng, cùng mã, 51,42 m | khớp |
| Buffer 0/5/10/20/50: trả lời | 600/599/597/590/557 | 600/599/597/590/557 | khớp |
| Buffer: đúng | 599/598/596/589/556 | 599/598/596/589/556 | khớp |
| Buffer: phủ "một phần" | 21/21/21/19/19 | 21/21/21/19/19 | khớp |
| `00004` diện tích / tham chiếu | 2,948 / 2,97 km² (−0,75%) | 2,940 km² (−1,02%, ellipsoid) | khớp trong mức thiên lệch N2 |
| Phường liền kề của `00004` | 8, đều đạt | 8 (`00008`, `00025`, `00070`, `00082`, `00097`, `00103`, `00190`, `00226`), sai số −2,9% … +2,0% | khớp |
| 23 mã Data 07 đạt QUALIFIED, sai số −1,7% … +4,4% | có | 23/23 trong ±4%, gồm `27169` (−0,8%) | khớp |
| Đơn vị lệch > 10% / > 25% (n = 3.251) | 290 / 200 | không dựng lại toàn quốc (bỏ 528 relation tên trùng); trên 2.742 mã chung: 117 (gói) và 118 (tôi) | khớp phần kiểm được |
| Đội Cấn → `00004` / `00008` | 53,5% / 46,5% | 53,51% / 46,49% | khớp |
| Kim Mã → `00004` / `00008` / `00025` | 11,4 / 46,2 / 42,5% | 11,35 / 46,16 / 42,47% | khớp |
| Relation 15971819 "Đội Cấn" ngoài Hà Nội | 34,3 km² | 34,2 km², ngoài hộp Hà Nội | khớp |
| McNemar ANY so với DEFAULT-MAIN (21/1) | 1,1·10⁻⁵ | 46/2²² = 1,097·10⁻⁵ | khớp |
| McNemar "một phần" (21/0) | 9,5·10⁻⁷ | 2/2²¹ = 9,54·10⁻⁷ | khớp |
| McNemar B10 (21/4) | 9,1·10⁻⁴ | 2·15.276/2²⁵ = 9,11·10⁻⁴ | khớp |
| DEFAULT-MAIN | 579/600 | bằng mốc báo cáo 09 (0,965) | khớp |
| Bộ test | 759; 751 PASS / 8 SKIP | 759; OK (skipped=8) | khớp |
| Ngưỡng E2 | ≥ 10 đơn vị và ≥ 30 dòng | 19 dòng 31: ≥ 10 đơn vị và ≥ 30 dòng | khớp |

## 5. Các điểm kiểm riêng

1. **Khai báo trước, version.** Xem Q2. Khai báo nằm trong mã trước bước dựng và bước chấm (ĐỌC MÃ). Dấu thời gian còn lại nhất quán. Bản khai báo riêng đã bị ghi đè; v1, v2 không còn nên không kiểm được.
2. **Tự tính lại.** Đạt (mục 4). Phần toàn quốc chỉ kiểm được trên tập tên duy nhất.
3. **Độc lập.** Báo cáo có nêu vòng lặp ở kết luận (ii), mục 6 và mục 7(c), nhưng tiêu đề không nêu và kết luận dùng chữ "giải quyết" (Q1). Phép kiểm ít vòng lặp hơn mà repo cho phép (dấu thời gian thẻ `addr` so với dấu thời gian đa giác) đã được người review thử. Kết quả **ủng hộ giả thuyết vòng lặp** (một changeset, sau lần sửa cuối của đa giác). Đề xuất, không làm thành kết quả chính:
   - (a) mở rộng phép kiểm dấu thời gian cho cả 600 dòng: tỷ lệ nhãn mới được gán sau phiên bản cuối của đa giác tương ứng, số changeset khác nhau;
   - (b) báo riêng các dòng có nhãn gán trước khi đa giác tồn tại;
   - (c) đối chiếu diện tích tham chiếu đã làm ở bước 3, nhưng nó chỉ kiểm độ lớn chứ không kiểm vị trí ranh.
4. **Đội Cấn 53,5%.** Số đúng; diễn giải đúng mức; xem N5.
5. **Khả thi E2.** ĐỌC MÃ: `feasibility()` chỉ đếm, không ghi cặp. `feasibility_type_a.csv` chỉ có mã thực thể và số đếm. Báo cáo giữ E2 `NEEDS_NEW_SOURCE`, loại A `NOT_FEASIBLE`, loại C `NEEDS_NEW_SOURCE`. Ngưỡng đúng như 19. Con số 52 đơn vị / 2.894 dòng **CHƯA KIỂM độc lập**, chỉ đọc mã và metrics. Lưu ý thêm: N1 làm cổng chất lượng của đơn vị tên trùng không đáng tin, nên nếu sau này dùng 52 đơn vị này thì cần lọc lại.
6. **ORACLE.** Tên hệ, tiêu đề bảng và manifest đều giữ `ORACLE`. Bảng 4 có dòng in đậm cảnh báo không so ngang hàng. Ghép cặp gọi `t2_scorer.paired_comparison` → `stats.mcnemar_exact`/`stats.paired_bootstrap_delta`. `t2_scorer.py`, `stats.py`, `t2_lookup.py` không đổi (git của Windows sạch; commit cuối `e199299`). CI cụm 23 mã, B = 10.000, seed 20261014.
7. **Quy tắc dữ liệu.** `data/processed/.../_v3` không chứa chuỗi địa chỉ (chỉ `ID_Node`), không có WKB/toạ độ, không có đường dẫn máy (grep `/mnt/`, `/home/`, `D:\`, `C:\` không ra kết quả). 9 CSV đều có BOM utf-8-sig, không trùng khoá. Script từ chối ghi đè (exit 3). Raw, Data 07, gazetteer, `edges.csv` không đổi hash. Test của phép chiếu đúng về toán (N2 chỉ là phạm vi của test).

## 6. Những gì CHƯA kiểm

- Nội dung v1, v2 và tuyên bố "giống từng byte" (đã xoá).
- 52 đơn vị / 2.894 dòng khả thi E2 và kết quả loại A (19 dòng: 18/1): chỉ đọc mã.
- Đa giác phường cũ toàn quốc (2.343/1.864; 147/145): chỉ kiểm hai quan hệ Đội Cấn, Kim Mã và quan hệ trùng tên 15971819.
- Khe hở, lỗ khép kín (1.451 km²), chồng nhau tối đa 0,05%, tỷ lệ đa giác tỉnh/tham chiếu: không tính lại.
- Giá trị khoảng tin cậy bootstrap: không tính lại, vì chúng do `t2_scorer`/`stats` nguyên trạng sinh ra. Đã kiểm ước lượng điểm và số cụm 23.
- Toàn quốc với các đơn vị tên trùng: phép dựng của tôi bỏ 528 relation tên trùng ngoài Hà Nội/TP.HCM.

## 7. Việc điều phối phải làm khi commit (không thuộc gói)

- `AGENTS.md` mục 5: thêm `scripts/88_run_t2_spatial.py`, `src/data/osm_boundaries.py`, `src/evaluation/t2_spatial.py`, `tests/test_t2_spatial.py`, `data/interim/osm/boundaries_s4_v3/` (gitignored, dẫn xuất ODbL). Mục 9: dòng trạng thái P1 với tên ORACLE và câu về vòng lặp OSM; bộ test 759 test, 751 PASS / 8 SKIP / 0 FAIL (02/11/2026).
- `README`: nhắc gói P1 và lệnh tái lập; ghi nguồn © OpenStreetMap contributors, ODbL.
- `docs/data_quality.md`:
  - đa giác dẫn xuất chỉ ở `data/interim`, không phải benchmark;
  - phủ 98,0%, ba tỉnh thiếu quan hệ cấp tỉnh;
  - N1 (100 tên trùng cùng diện tích trong cột diện tích tham chiếu);
  - N2 (thiên lệch +0,3–0,4% do dùng mặt cầu).
- `docs/sprints/sprint_04/README.md`: mục lục thêm 17m, 36 và file review này.
- Chương report (`docs/report/`): nếu đưa P1 vào, để thành mục ORACLE riêng, không đặt cùng bảng với baseline văn bản. Dùng tiêu đề đã sửa theo Q1. Chạy lại `scripts/79_check_report_numbers.py`.
- Ghi vào 36 (hoặc điều phối ghi trong commit message) việc v1, v2 đã bị xoá (Q2).

## 8. Bước tiếp theo đề xuất

Gửi lại phiên hiện thực một danh sách sửa **chỉ ở tài liệu**: Q1 (tiêu đề, kết luận, đoạn về changeset chung và lát cắt một đáp án), Q2 (ghi chú việc xoá v1, v2 và luật hậu nghiệm của bước 6; sửa docstring), N1–N5. Không cần chạy lại run: số chấm đã được tái lập độc lập. Chủ dự án quyết định một điểm: chấp nhận việc xoá v1, v2 như đã xảy ra (ghi nhận trong 36), hay yêu cầu từ nay về sau giữ mọi version của run.
