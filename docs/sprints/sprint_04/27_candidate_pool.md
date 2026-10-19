# 27. G2-4a — Nhóm site/document, kiểm trùng và đóng băng tập ứng viên địa chỉ cơ quan

**Ngày:** 19/10/2026. **Trạng thái gói: PASS** (nhóm, kiểm trùng, đóng băng; không gán nhãn, không gợi ý nhãn, không chạy mô hình trên ứng viên). Review độc lập 19/10 ([review](reviews/review_g2_4a_20261019.md)): chấp nhận có điều kiện; Q1, N1–N3 đã sửa trong tài liệu, dữ liệu không chạy lại.

Đầu ra: `data/interim/annotation/sprint04/candidate_pool_20261020_v1/` gồm `samples.csv` (562 dòng × 16 cột), `dedupe_decisions.csv` (10 × 11), `repeat_set.csv` (30 × 3, chỉ `display_order, display_id, text` để đưa người gán), `repeat_mapping_round1.csv` (30 × 10), `pool_manifest.json`. Thư mục nằm dưới `data/interim/` nên bị `.gitignore` bỏ qua. Tài liệu này không chứa địa chỉ, chỉ ID và số đếm.

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.82_freeze_candidate_pool                     # từ chối ghi đè (mã 3); dùng --out-dir ..._v2 để chạy lại
python -m unittest tests.test_candidate_pool -v
```

Chỉ dùng thư viện chuẩn và `leak_guard` có sẵn, runtime chính, khoảng 9 giây. Mã thoát: 0 đạt, 1 kiểm pool thất bại, 2 lỗi đầu vào (thiếu file/cột, hash lệch manifest), 3 từ chối ghi đè. Bốn CSV giống từng byte giữa các lần chạy (đã chạy ba lần vào ba thư mục mới, SHA-256 trùng); `pool_manifest.json` chỉ khác ở mốc thời gian và `out_dir`.

## 1. Tái lập số "đo 19/10"

| Số điều phối | Tái lập |
|---|---|
| Mốc test 630 / 622 PASS / 8 SKIP / 0 FAIL | **không đo riêng ở đầu gói**; suy từ lần chạy sau gói (§5) trừ 17 test mới |
| TB729 v2: 199 dòng × 31 cột, 126 đơn vị | **khớp** |
| `has_old_address` True 198 / False 1; legibility CLEAR 199; `multi_location` True 146 | **khớp** |
| `old_gazetteer_check`: MATCH 188, NOT_PARSED 6, DISTRICT_MISMATCH 2, WARD_NOT_FOUND 2, NO_OLD_ADDRESS 1 | **khớp** |
| 7 dòng trùng mẫu pilot (`matches_pilot_sample_id`) | **khớp** (`p02_r01`…`p02_r07`, mỗi dòng hai mẫu a/b) |
| TB243 v3: 165 dòng × 17 cột, 161 đơn vị | **khớp** |
| `ward_mismatch` 18, `has_old_number_note` 7, `text_layer_suspect` 1, `restored_from_pdf` 1 | **khớp** |
| Pilot đã tách một dòng TB729 thành phần mới + phần cũ, cùng site group | **khớp** (offset của 14/14 mẫu pilot trùng offset do script tính) |
| "19 mẫu pilot (14 TB729 + 5 QH-KT)" | **khớp**. Hàng đợi `source_review_queue.json` có 20 mục, nhưng pilot hiệu lực là 19 |

`s4_pilot_qh06` (nguồn `qhkt_notice_2024`) bị **BLOCKED** cho annotation và đã bị loại khỏi pilot theo decision log v2 (04 §3). Mẫu này **không được gán**. Pool không có mẫu nào từ qh06. Chuỗi của nó chỉ được đọc như một tín hiệu loại trừ bảo thủ, dùng để kiểm trùng và chặn phường nó nêu khỏi tập gán lặp. Tín hiệu này không đổi kết quả: phường của qh06 trùng phường của `s4_pilot_qh01`, và reviewer đã chạy lại khi bỏ qh06, đầu ra giống hệt. Manifest ghi `rows_in.pilot` = 20 vì đó là số mục của hàng đợi, không phải số mẫu pilot.

## 2. Quyết định thiết kế (đã chốt bởi điều phối) và cách hiện thực

1. **Đơn vị mẫu.** Mỗi dòng TB729 có `(địa chỉ cũ:` tường minh cho hai mẫu: phần mới (`part=NEW`, hậu tố `_n`) và phần cũ (`OLD`, `_o`). Script tự cắt lại theo offset trong `address_block` (cùng quy tắc với `split_old_address` của scripts/80) và dừng nếu kết quả không trùng `new_address_part`/`old_address_part`. Dòng `p12_r03` (ngoặc không có cụm "địa chỉ cũ", `NO_MARKER_PAREN`) không tách: một mẫu `SINGLE` là cả khối. Mỗi dòng TB243 cho một mẫu `SINGLE` từ `address_no_phone` (không dùng `address_raw`), offset 0…độ dài. Không đưa khối "mới (địa chỉ cũ: …)" thành một mẫu. Trace: TB729 `page`, `row_position`, `image_sha256`, `bbox`; TB243 `text_layer_page`, dòng nguồn. Tổng cộng 198×2 + 1 + 165 = **562 mẫu**.
2. **Site group bảo thủ** = phường/xã MỚI: `site_ward_<mã>` (TB729 theo `reference_ward_code`; TB243 theo `unit_by_address` tra mã trong `edges.csv` s3_v2 của TP.HCM, Đặc khu Côn Đảo tra trong `non_atomic_transitions.csv`; 165/165 tra được). Group nối thêm bằng union-find theo quyết định MERGE_GROUP ở bước 3; tên group là mã nhỏ nhất của thành phần. `building_key` = `normalize_for_overlap(text)`, chỉ để báo cáo. Document group: `doc_hanoi_tb729`, `doc_hcm_tb243`.
3. **Kiểm trùng** exact, normalized (`normalize_for_overlap`) và near-duplicate (SequenceMatcher ≥ 0,9 trên chuỗi bỏ dấu của `normalize_text` ở scripts/18, cùng cách cắt theo chênh độ dài) giữa mọi cặp trong pool, với 6 mục QH-KT của hàng đợi pilot (5 mẫu hiệu lực và chuỗi của `qh06` bị BLOCKED), và với corpus Sprint 3 `corpus_v1_release2` (train 240, dev 60, test 100; hash kiểm qua `load_corpus_records`). Luật quyết định viết trong mã trước khi chạy:
   - trong pool: cùng phường → MERGE_GROUP (không đổi gì); khác document (Hà Nội vs TP.HCM) → KEEP_SEPARATE; còn lại → MERGE_GROUP. Trùng exact/normalized thì mẫu sau bị loại (`EXCLUDED_INTERNAL_DUPLICATE`, cờ `DUP_OF=`); mẫu pilot luôn là mẫu giữ;
   - với pilot QH-KT: MERGE_GROUP vào site pilot (cờ `PILOT_SITE`);
   - với Sprint 3: mọi loại trùng với test → loại (`EXCLUDED_S3_TEST`); exact/normalized với train/dev → loại; near với train/dev → giữ, cờ không vào holdout, không vào tập gán lặp.
   Mọi dòng `dedupe_decisions.csv` có `reviewed_by = RULE_PREDECLARED (owner review pending)`: chủ dự án chưa duyệt.
4. **Pilot.** 14 mẫu TB729 trùng pilot giữ `role=PILOT`, không vào track, không có `priority_rank`. Các group sau bị loại khỏi tập gán lặp: site group của 14 mẫu này, và phường mới mà 5 mẫu QH-KT hiệu lực nêu tên. Phường do `qh06` (BLOCKED) nêu cũng bị loại, nhưng trùng với phường của qh01. Mẫu khác trong các group này có cờ `PILOT_SITE`.
5. **Tập gán lặp 30 mẫu**: chia đều 15/15 cho hai document; trong mỗi document chia theo tỷ lệ cỡ tầng (document | part | HARD/PLAIN), tầng nào có mẫu thì được ít nhất 1, phần dư chia theo largest remainder; tối đa 2 mẫu/site group và 1 mẫu/dòng nguồn (không lấy cả phần mới lẫn phần cũ của cùng một dòng). Ca khó: TB729 `multi_location`, `old_gazetteer_check ≠ MATCH` (chỉ phần cũ/SINGLE); TB243 `ward_mismatch`, `has_old_number_note`. Trong tầng: sắp theo `sample_id`, xáo bằng `random.Random(42)`, lấy lần lượt. `display_id` = `r1_01`…`r1_30` theo thứ tự sau một lần xáo seed 42 riêng. `repeat_set.csv` chỉ có ID hiển thị và chuỗi; mapping riêng ở `repeat_mapping_round1.csv`. Site group của tập gán lặp thuộc train/dev: các mẫu cùng group trong track mang cờ `REPEAT_SITE_TRAIN_DEV` và không được vào holdout sau này.
6. **Thứ tự track**: trong từng document, site group (của mẫu `TRACK`) được sắp rồi xáo seed 42; xen kẽ group-by-group, bắt đầu bằng TB729; trong group theo `sample_id`. `priority_rank` 1…516 liền nhau. Không cắt cỡ.
7. **Thống kê**: §3. `QUANHUYEN_SURFACE` là đặc trưng bề mặt (phần cũ TB729 chứa "quận/huyện/thị xã"), **không phải nhãn T1 hay nhãn span**.

## 3. Bảng đếm

| Vai trò | Mẫu | Site group | Document group |
|---|---|---|---|
| `PILOT` | 14 (TB729 7 NEW + 7 OLD) | 6 | 1 |
| `REPEAT_TRAIN_DEV` | 30 (TB729 7 NEW + 7 OLD + 1 SINGLE; TB243 15) | 29 (TB729 14, TB243 15) | 2 |
| `TRACK` (có `priority_rank`) | 516 (TB729 184 NEW + 182 OLD; TB243 150) | 267 (TB729 119, TB243 148) | 2 |
| `EXCLUDED_INTERNAL_DUPLICATE` | 2 (TB729 OLD: `p02_r09_o`, `p04_r03_o`) | 2 | 1 |
| `EXCLUDED_S3_TEST` / `EXCLUDED_S3_TRAIN_DEV_DUPLICATE` | 0 / 0 | – | – |
| **Tổng** | **562** = 14 + 30 + 516 + 2 | 284 sau nối (287 phường trước nối) | 2 |

Số site group theo vai trò chồng lên nhau vì một group có thể vừa có mẫu pilot/gán lặp vừa có mẫu track. Theo document: TB729 123 site group (126 phường, 3 lần nối), TB243 161.

**Kiểm trùng (10 cặp, đều trong nội bộ TB729):**

| Phạm vi | Loại | Quyết định | Số cặp |
|---|---|---|---|
| INTERNAL | EXACT | MERGE_GROUP (khác phường; mẫu sau bị loại) | 1 (`p04_r02_o` ~ `p04_r03_o`) |
| INTERNAL | NORMALIZED | MERGE_GROUP (khác phường; mẫu sau bị loại) | 1 (`p02_r01_o` pilot ~ `p02_r09_o`) |
| INTERNAL | NEAR | MERGE_GROUP, cùng phường (không đổi) | 7 |
| INTERNAL | NEAR | MERGE_GROUP, khác phường (nối group) | 1 (`p18_r11_o` ~ `p19_r02_o`, ratio 0,9091) |
| Với pilot QH-KT | mọi loại | – | 0 |
| Với Sprint 3 train/dev/test | mọi loại | – | **0** |

Hai cặp trùng exact/normalized chính là hai cặp G2-2b đã ghi trong tài liệu 25 §2. Vì `p02_r01` là pilot, group của `p02_r09` thành pilot site. **0 trùng chưa xử lý với Sprint 3** (`unresolved_s3_overlap` = 0), 0 trùng giữa hai document.

**Tập gán lặp theo tầng** (538 mẫu đủ điều kiện). "Xác suất" ở đây là **tỷ lệ chọn danh nghĩa của tầng** (đã chọn / đủ điều kiện), không phải xác suất bao gồm thật của từng mẫu. Luật ≤ 1 mẫu/dòng nguồn ràng tầng OLD với tầng NEW của TB729, mà tầng NEW được duyệt trước, nên xác suất thật của một mẫu OLD khác tỷ lệ này.

| Tầng | Đủ điều kiện | Phân bổ | Đã chọn | Xác suất |
|---|---|---|---|---|
| TB729 NEW HARD | 141 | 5 | 5 | 0,0355 |
| TB729 NEW PLAIN | 48 | 2 | 2 | 0,0417 |
| TB729 OLD HARD | 142 | 5 | 5 | 0,0352 |
| TB729 OLD PLAIN | 46 | 2 | 2 | 0,0435 |
| TB729 SINGLE HARD | 1 | 1 | 1 | 1,0000 |
| TB243 SINGLE HARD | 24 | 3 | 3 | 0,1250 |
| TB243 SINGLE PLAIN | 136 | 12 | 12 | 0,0882 |

Cờ trong 30 mẫu gán lặp: `MULTI_LOCATION` 11, `QUANHUYEN_SURFACE` 6, `WARD_MISMATCH` 2, `MULTI_POINT` 2, `HAS_OLD_NUMBER_NOTE` 1, `OLD_GAZ_NOT_PARSED` 1, `SPLIT_UNCLOSED` 1, `NO_MARKER_PAREN`/`OLD_GAZ_NO_OLD_ADDRESS` 1 (mẫu SINGLE). Không cần lượt bổ sung (mọi tầng lấy đủ phân bổ dưới giới hạn site/dòng).

**Khác:** `QUANHUYEN_SURFACE` 195 phần cũ (PILOT 7, REPEAT 6, TRACK 180, loại trùng 2), khớp con số 195/198 của tài liệu 25. `PILOT_SITE` trên 9 mẫu không phải pilot (TB729 4, TB243 5); `REPEAT_SITE_TRAIN_DEV` trên 40 mẫu track. Mẫu track không thuộc pilot site hay site gán lặp (kho cho split về sau, chỉ để tham khảo): TB729 327 mẫu / 103 site group, TB243 141 / 141.

## 4. Giới hạn và điểm suy luận

- **Site group theo phường là bảo thủ có chủ đích**, không phải bằng chứng địa lý: hai trụ sở khác tòa của cùng phường chung group; ngược lại hai phường khác nhau chỉ được nối khi chuỗi trùng/gần trùng (không có tọa độ). Ngưỡng 0,9 có thể bỏ sót cùng tòa nhà viết khác hẳn.
- **Cặp gần trùng ngay dưới ngưỡng (0,85–0,9), khác site group** (reviewer đo, chuỗi bỏ dấu và bỏ dấu câu): `p18_r08_o`~`p19_r04_o` (≈ 0,87), `p18_r08_o`~`p18_r11_o` (≈ 0,86), `p17_r08_o`~`p18_r03_o` (≈ 0,85), `p05_r07_o`~`p05_r08_o` (≈ 0,85), `tb243_r114`~`tb243_r123` (≈ 0,87), `tb243_r019`~`tb243_r020` (≈ 0,86). Đây chỉ là ghi nhận cho người gán và chủ dự án, **không đổi group**: hợp đồng chỉ đòi quyết định ở mức ≥ 0,9. Lý do vẫn nên xem: phần cũ của hai phường mới có thể cùng trỏ về một trụ sở cũ, như cặp exact `p04_r02_o`~`p04_r03_o`. Chủ dự án nên xem nhanh 6 cặp này trước khi chia holdout.
- **Cỡ tập gán lặp:** 30 chỉ đúng công thức protocol §6, `min(N, 60, max(30, ceil(0,15 N)))`, khi N_train_dev ≤ 200. Track hiện có 516 mẫu và chưa cắt cỡ. Nếu train/dev chốt sau pilot vượt 200 mẫu thì phải bổ sung mẫu gán lặp (cùng luật tầng, seed mới ghi rõ) hoặc ghi amendment.
- **Ánh xạ pilot QH-KT sang phường TP.HCM là suy luận**: script giả định văn bản QH-KT thuộc TP.HCM, tìm cụm "phường/xã/đặc khu X" và tra tên phường mới trước, rồi tra tên phường cũ (`s4_pilot_qh03`, `s4_pilot_qh06`) qua `edges.csv`. 5 phường TB243 bị chặn khỏi tập gán lặp do quy tắc này. Nếu một văn bản QH-KT không thuộc TP.HCM, quy tắc chỉ loại thừa chứ không bỏ sót.
- Cờ ca khó `multi_location` phủ 73% dòng TB729, nên tầng HARD của TB729 phần lớn là "đơn vị có hai trụ sở", không nhất thiết khó cho T0. Đó là định nghĩa của prompt; giữ nguyên.
- Mẫu SINGLE `p12_r03` có xác suất chọn 1,0 do quy tắc "ít nhất 1 mỗi tầng".
- Giới hạn ≤ 1 mẫu/dòng nguồn là luật thêm của gói này (tránh người gán thấy phần mới và phần cũ của cùng một địa điểm trong tập gán lặp); không đổi các ràng buộc của prompt.
- Không có quyết định nào được chủ dự án duyệt (`reviewed_by` ghi rõ). Hai mẫu bị loại vì trùng chuỗi vẫn nằm trong `samples.csv` để truy vết.
- Tập gán lặp lấy từ ứng viên trước khi có split; `REPEAT_TRAIN_DEV` là cam kết vai trò (train/dev), không phải split đã chốt. Vòng 2 cần xáo `display_id` lại (không thuộc gói này).
- Track không phải holdout đại diện (A3 §3 điểm 2). Phần cũ TB729 có thể là mẫu `cu`; T1 vẫn chưa được đo trên track.

## 5. Kiểm thử

`tests/test_candidate_pool.py`: 17 test — 15 test trên dữ liệu tổng hợp (tên "Mẫu", số giả): cắt offset ba trạng thái, mẫu NEW/OLD/SINGLE và cờ, lệch offset bị chặn, TB243 dùng `address_no_phone` và cần đơn vị tra được, pilot lệch offset bị phát hiện, ánh xạ phường cũ→mới cho pilot QH-KT, bốn luật kiểm trùng nội bộ, pilot là mẫu giữ, ba luật Sprint 3 và đếm trùng chưa xử lý, phân bổ tầng, tập gán lặp 30 (≤ 2/site, ≤ 1/dòng, không chạm pilot site, có tầng khó), thứ tự track liền nhau và theo group, tất định, pool nhỏ cho ít hơn 30, script chạy hai lần giống từng byte + từ chối ghi đè + hash lệch là lỗi đầu vào. Thêm 2 test đọc pool thật (tự bỏ qua nếu thiếu `data/interim`), chỉ kiểm số đếm và hash, không chứa địa chỉ.

Toàn bộ bộ test sau gói (19/10, `~/.venv_dacn`): **647 test, 639 PASS / 8 SKIP / 0 FAIL**; trừ 17 test mới là 630 / 622 / 8, đúng mốc điều phối.
