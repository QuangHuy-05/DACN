# Review độc lập — gói track Sprint 4 (`track_package_20261020_v1`) và guideline `s4-span-v3`

**Ngày:** 21/10/2026. **Người review:** phiên review độc lập (Opus 5.5), chỉ đọc; file duy nhất được tạo là file này.
**Đối tượng:** `data/interim/annotation/sprint04/track_package_20261020_v1/` (`track_import.json`, `label_config.xml`, `id_mapping.csv`, `tb729_image_check.csv`, `track_manifest.json`), [30c_guideline_s4_v3.md](../30c_guideline_s4_v3.md), quyết định 9 ở [24_owner_decisions_20261015.md](../24_owner_decisions_20261015.md).
**Hợp đồng dùng để chấm:** [27_candidate_pool.md](../27_candidate_pool.md) §2 điểm 6 (thứ tự track), `pool_manifest.json`, quyết định 9 của file 24, và yêu cầu kiểm của phiên điều phối. Gói được dựng thủ công, không có script hay test riêng, nên bước 2, 3 và 8 không áp dụng.

Mọi script kiểm nằm trong scratchpad của phiên, ngoài repo. Chúng đọc thẳng CSV/JSON bằng thư viện chuẩn và không dùng mã của gói. Báo cáo này không chứa địa chỉ, chỉ có ID, hạng ưu tiên và số đếm.

## 1. Phán quyết

**CHẤP NHẬN CÓ ĐIỀU KIỆN.** Nội dung gói đúng: 516 task khớp đúng các mẫu `TRACK` theo `priority_rank`, text giữ nguyên văn, mọi hash đều khớp, không lọt mẫu pilot hay mẫu gán lặp, ảnh TB729 khớp. Chủ dự án có thể bắt đầu gán ngay. Còn hai điều kiện, không cái nào làm hỏng gold đã gán, nhưng cả hai phải xử lý trước lần QA export đầu tiên hoặc trước vòng 2:
- **Q1:** converter Sprint 3 (`scripts/17`, mà `scripts/84` gọi lại) từ chối control `khac_type`.
- **Q2:** 14 mẫu track là nửa còn lại (phần mới/cũ) của cùng dòng nguồn với 14 trong 30 mẫu gán lặp. Phần lớn sẽ được gán trước khi vòng 2 mở.

## 2. Bảng 8 bước

| Bước | Kết quả | Bằng chứng ngắn |
|---|---|---|
| 1. Phạm vi file | **Đạt** | Gói có đúng 5 file, mtime 20/10 11:30. Cả 5 bị `.gitignore:12 data/interim/` bỏ qua (`git check-ignore -v`, git Windows). `git status` không có file nào của gói. Các file `M` hiện có (AGENTS.md, README, docs/report…) thuộc phiên khác, không thuộc gói. 4/4 hash output trong `track_manifest.json` khớp. `source_pool_manifest_sha256` khớp `pool_manifest.json`. 4/4 hash output và 9/9 hash input của `pool_manifest.json` khớp file hiện tại. |
| 2. Bộ test | Không áp dụng | Gói không có test hay script. |
| 3. Tái lập | Đạt (bằng dẫn xuất độc lập) | Không có script để chạy lại. Toàn bộ nội dung `track_import.json`, `id_mapping.csv` và `tb729_image_check.csv` được dựng lại từ `samples.csv` và `tb729_candidates_20261019_v2/candidates.csv`, khớp 516/516 và 366/366. |
| 4. Tính đúng của số | **Đạt** | Mục 4. |
| 5. Rò rỉ, thiết kế | **Đạt một phần** | Không có predictions, không lộ `sample_id` gốc hay metadata, 0 trùng với pilot, gán lặp hay Sprint 3. Có Q2 (tiếp xúc với mẫu anh em của tập gán lặp trước vòng 2). |
| 6. Đối chiếu hợp đồng | **Đạt một phần** | Đúng thứ tự §2.6 của 27 và quyết định 9. `label_config.xml` chỉ khác cấu hình cũ ở header và khối `khac_type`. Nhưng pipeline QA không đọc được `khac_type` (Q1), và config không ép `khac_type` bắt buộc, trong khi R8 của guideline đòi bắt buộc (N1). |
| 7. Diễn giải (guideline) | **Đạt một phần** | v3 khác v2 đúng ở R8, R9 và quy trình bước 4. R9 nhất quán với `s3-span-v1.1` §3.8 và dòng 12. Có vài chỗ lệch nhỏ trong nội bộ tài liệu (N2). |
| 8. Mã nguồn | Không áp dụng | Không có mã mới. |

## 3. Phát hiện

### CHẶN
Không có.

### QUAN TRỌNG

**Q1 — Converter/QA hiện có ném lỗi khi gặp `khac_type`, nên chưa QA được export track nào có span `Khac`.**
- Vị trí: `scripts/17_convert_span_annotation_batch.py` hàm `convert_annotation`, nhánh `else: raise ValueError(... unknown annotation control ...)` (khoảng dòng 220). `scripts/84_qa_pilot_export.py:628,644` gọi lại hàm này.
- Tái lập (ĐÃ KIỂM, `~/.venv_dacn`): gọi `convert_annotation` với result tổng hợp gồm `span_label=Khac` + `span_system` + `khac_type=duoi_cap_xa`. Kết quả: `ValueError: x: unknown annotation control 'khac_type'`. Bỏ `khac_type` đi thì chạy qua.
- Kỳ vọng: QA track đọc được `khac_type`, giữ nó trong bản chuyển đổi, và kiểm: (a) mỗi span `Khac` có đúng một `khac_type`, cùng `id`/offset với span; (b) không span nào khác `Khac` mang `khac_type`. Điều (b) là nghi vấn chưa kiểm trên UI: nếu người gán đổi nhãn một span từ `Khac` sang nhãn khác, kết quả `khac_type` per-region có thể vẫn còn trong export.
- Ảnh hưởng: không làm sai gold, vì export thô vẫn giữ `khac_type` và lỗi ném ra rõ ràng. Nhưng toàn bộ QA của track (offset, overlap, hệ) bị chặn tới khi sửa, và phân tích `duoi_cap_xa` (lý do của "Cách 2") phụ thuộc vào việc trường này được giữ.
- Sửa đề xuất: một bản QA/converter cho track (phiên hiện thực, không phải sửa ngược `scripts/17` của Sprint 3) nhận control `khac_type` và thực hiện các kiểm (a) và (b). Làm trước lần export track đầu tiên.

**Q2 — 14/30 mẫu gán lặp có "mẫu anh em" (nửa còn lại của cùng dòng nguồn TB729) trong track, phần lớn ở đầu thứ tự, nên sẽ được gán trước khi vòng 2 mở.**
- Tái lập (ĐÃ KIỂM): mẫu `TRACK` có `source_row_id` trùng với một mẫu `REPEAT_TRAIN_DEV` nằm ở 14 hạng ưu tiên: 5, 53, 131, 157, 158, 190, 228, 253, 264, 287, 335, 419, 423, 478. Không mẫu track nào chung dòng nguồn với pilot.
  - Đo SequenceMatcher (bỏ dấu, bỏ dấu câu) giữa track và mẫu gán lặp: không cặp nào ≥ 0,9. Có 8 cặp trong khoảng 0,80–0,87, đều là mẫu anh em hoặc cùng site group, ví dụ hạng 53 ≈ 0,868 với phần mới của cùng dòng.
  - Ngoài ra, `tb729_image_check.csv` của mẫu anh em trỏ tới cùng ảnh và cùng bbox của dòng nguồn. Khi đối chiếu ảnh, người gán nhìn thấy cả phần đang được dùng trong tập gán lặp.
- Theo lịch (vòng 1 đóng 20/10, vòng 2 sớm nhất khoảng 27/10, track khoảng 3 giờ/ngày từ 21/10), các hạng ≤ khoảng 250–300 rất có thể được gán trước vòng 2. Đây là ước lượng, chưa đo tốc độ gán track. Như vậy khoảng 8–10 mẫu gán lặp sẽ bị "nhắc lại" gián tiếp.
- Ảnh hưởng: protocol §6 ([02](../02_s4_protocol_v1.md) dòng 104) yêu cầu "báo … khả năng nhớ mẫu". Cổng 168 giờ vẫn đúng, nhưng giả định "không tiếp xúc lại giữa hai vòng" thì không còn đúng với các mẫu này. Agreement vòng 2 có thể bị đẩy lên. Theo R7 ("cùng chuỗi con cùng nhãn ở phần mới và phần cũ"), việc gán mẫu anh em còn có thể là luyện trực tiếp đúng các chuỗi con sẽ xuất hiện ở vòng 2.
- Sửa đề xuất (chủ dự án chọn một trong ba):
  - (a) Tạm hoãn 14 task này, gán sau khi vòng 2 đóng. Thứ tự đóng băng không đổi, chỉ ghi các hạng bị hoãn vào sổ, vì "track = phần đầu đã gán" sẽ có lỗ.
  - (b) Giữ nguyên, nhưng khi chấm vòng 2 thì đánh dấu 14 mẫu "có tiếp xúc anh em" và báo agreement riêng cho hai nhóm.
  - (c) Giữ nguyên, ghi là giới hạn.
  
  (b) rẻ nhất và giữ được thứ tự.

### NHỎ

**N1 — `khac_type` không có `required="true"`, trong khi R8 bắt buộc.** `label_config.xml` dòng 26 (`<Choices name="khac_type" … perRegion="true" choice="single">`), so với `span_system` cùng file có `required="true"`. Người gán có thể Submit một span `Khac` không có loại mà UI không báo. Chưa thử `required` trong một `View` có điều kiện, vì chưa mở UI. Sửa: để QA ở Q1 bắt lỗi thiếu, hoặc thêm `required` nếu thử trên UI thấy không vướng khi khối bị ẩn. Nếu đổi config thì cần version gói mới, không sửa `_v1`.

**N2 — Lệch nhỏ trong nội bộ 30c:**
- (i) Tiêu đề cột bảng §1 vẫn là "Quy tắc `s4-span-v1`".
- (ii) §2 bước 2 ghi "R2–R7", chưa nhắc R8/R9, trong khi bước 4 đã có R8.
- (iii) Câu "Vòng 1 gán lặp (G2-5) chỉ bắt đầu sau khi khóa" chép lại từ v2 và không áp dụng cho v3 (track).
- (iv) R8 định nghĩa `khu_chuc_nang` gồm "khu đô thị, khu công nghiệp, cụm công nghiệp, khu tập thể", nhưng không nói rõ các cụm đó luôn là `Khac`. Đọc theo câu chữ, R8 chỉ phân loại span đã là `Khac`, trong khi `s3-span-v1.1` không có quy tắc cho "khu đô thị" (có thể bị cân nhắc giữa `ToaNha/CanHo` và `MocDinhVi`). Pilot và vòng 1 chưa có tiền lệ (0 span chứa "khu đô thị"). Track có 6 mẫu chứa "khu đô thị", 0 "khu tập thể", 0 "khu công nghiệp".

Không có mâu thuẫn nào làm đổi nhãn. Nên làm rõ (iv) bằng một câu trong `s4-span-v4`, hoặc ghi vào sổ ca khó khi gặp.

**N3 — Trích Luật 72/2025/QH15 Điều 1 là trích rút gọn trong ngoặc kép.** Nội dung đúng với hiểu biết của reviewer (Điều 1 khoản 2: xã, phường, đặc khu trực thuộc cấp tỉnh, gọi chung là cấp xã). Theo trí nhớ của reviewer, văn bản gốc có cụm "(sau đây gọi chung là cấp xã)". Mức CHƯA KIỂM so với văn bản gốc: không gọi mạng, repo không có bản luật. Không ảnh hưởng quy tắc. Nếu giữ ngoặc kép thì nên chép đúng nguyên văn hoặc ghi "trích ý".

**N4 — `track_manifest.json` không ghi thời điểm dựng và không ghi cách dựng** (không có script/hash mã). Nội dung đã được dẫn xuất lại độc lập, khớp hoàn toàn, nên tái lập được từ pool. Chỉ cần ghi một dòng "dựng thủ công bởi phiên điều phối ngày 20/10 từ `samples.csv`" nếu sau này cần truy vết. Ngoài ra `label_config.xml` của track dùng CRLF, cấu hình cũ dùng LF. LabelInterface vẫn đọc được, nên vô hại.

## 4. Bảng đối chiếu số

| Mục | Khai báo (manifest, 27, 24, 30c) | Reviewer tự tính | Khớp |
|---|---|---|---|
| Số task | 516 (TB729 366, TB243 150) | 516; TB729 366 (NEW 184, OLD 182, SINGLE 0), TB243 150 | khớp |
| `priority_rank` của `TRACK` | 1…516 liền nhau | liền nhau. 0 mẫu không phải `TRACK` có rank | khớp |
| Task ↔ mẫu theo thứ tự | `t001…t516` theo rank tăng | 516/516: `data.sample_id = t%03d = display_id`, `sample_id` gốc, rank, `document_group`, `site_group` và text khớp `samples.csv` | khớp |
| Cấu trúc task | chỉ `{sample_id, text}`, không predictions | khóa cấp ngoài chỉ `data` (516/516), `data` chỉ `{sample_id, text}`. 0 `predictions`/`annotations`. 0 chuỗi `s4c` trong JSON | khớp |
| Text nguyên văn, NFC | — | 516/516 NFC. 0 rỗng, 0 khoảng trắng mép, 0 ký tự điều khiển. TB729: `address_block[start:end] == text` 366/366. TB243: `address_no_phone == text` 150/150 | khớp |
| Mapping một-một | — | 516 dòng, 516 `display_id` khác nhau, 516 `sample_id` khác nhau, mọi mẫu được map đều có role `TRACK` | khớp |
| Lọt mẫu vai trò khác | không PILOT/REPEAT/EXCLUDED | 0 theo ID. 0 text trùng với text thật của `pilot_import.json` (19), `round1_import.json` (30), `round2_import.json` (30). 0 trùng exact với corpus Sprint 3 (400 chuỗi). 1 text track trùng một mẫu `EXCLUDED_INTERNAL_DUPLICATE` (`p04_r02_o` hạng 259 là mẫu được giữ, `p04_r03_o` là bản bị loại), đúng thiết kế của 27 | khớp |
| `tb729_image_check.csv` | 366 dòng TB729 | 366 dòng, 366 ID duy nhất, đúng tập task TB729. page/row_position/bbox/image_path/image_sha256 khớp `tb729_candidates_20261019_v2` 366/366. 18 ảnh tồn tại, SHA-256 khớp. Không có cột text | khớp |
| Hash gói | 4 output | 4/4 khớp | khớp |
| Hash nguồn | `source_pool_manifest_sha256` | khớp. Pool: 4/4 output, 9/9 input khớp | khớp |
| Site group | 267 (TB729 119, TB243 148) | 267 (119 / 148). Mỗi group xuất hiện trong đúng một đoạn liền, trong group sắp theo `sample_id` | khớp |
| Xen kẽ | group-by-group, bắt đầu TB729 | mẫu doc theo group: `HCHC…`. 29 cặp group liên tiếp cùng doc, toàn bộ ở đuôi (30 group TB243 cuối, hạng 487–516). Hạng cuối của TB729 là 486 | khớp với 27 §2.6 |
| "205/562 mẫu ứng viên có thôn" (30c R8) | 205 | 205 (track 196) | khớp |
| Cờ `REPEAT_SITE_TRAIN_DEV` trên track | 40 (27 §3) | 40 | khớp |
| Control trong config | như cũ + `khac_type` | diff (bỏ CR) với pilot neutral, pilot v1, round1, round2: chỉ khác header dòng 2 và khối `View` `khac_type` (8 dòng) | khớp |

**Cân đối khi dừng sớm** (ĐÃ KIỂM; "đủ điều kiện holdout" = không mang cờ `REPEAT_SITE_TRAIN_DEV`/`PILOT_SITE`):

| Dừng ở | TB729 / TB243 (mẫu) | % TB729 | Site group TB729 / TB243 | Đủ điều kiện holdout (mẫu TB729/TB243; site group) | `QUANHUYEN_SURFACE` |
|---|---|---|---|---|---|
| 50 | 40 / 10 | 80% | 11 / 10 | 33/10; 10/10 | 19 |
| 100 | 76 / 24 | 76% | 25 / 24 | 68/23; 23/23 | 38 |
| 150 | 113 / 37 | 75% | 38 / 37 | 100/36; 34/36 | 56 |
| 200 | 150 / 50 | 75% | 51 / 50 | 132/49; 45/49 | 74 |
| 250 | 186 / 64 | 74% | 64 / 64 | 164/63; 56/63 | 90 |
| 300 | 224 / 76 | 75% | 77 / 76 | 195/75; 66/75 | 108 |
| 350 | 263 / 87 | 75% | 88 / 87 | 233/85; 76/85 | 127 |
| 516 | 366 / 150 | 71% | 119 / 148 | 327/141; 103/141 | 180 |

Nhận xét:
- Xen kẽ cân đối ở mức **site group**: số group hai document gần bằng nhau ở mọi mốc.
- Ở mức **mẫu**, phần đầu luôn khoảng 75% TB729, vì một group TB729 có 1–7 mẫu (60 group có 4 mẫu) còn TB243 gần như 1 mẫu/group. Đây là hệ quả đúng của thiết kế 27 §2.6, không phải lỗi.
- Từ 100 mẫu trở lên, phần đầu thỏa cổng holdout của A3 (≥ 50 mẫu, ≥ 20 site group, ≥ 2 document group). Dừng ở 50 thì chỉ có 43 mẫu đủ điều kiện, dưới ngưỡng 50.
- Nếu sau này holdout cần cân theo document, TB243 chỉ có 37 mẫu ở mốc 150 và 64 mẫu ở mốc 250. Chủ dự án nên biết trước điều này.
- NEW/OLD của TB729 cân ở mọi mốc (ví dụ 57/56 ở 150).

## 5. Những gì CHƯA kiểm

- **UI Label Studio thật:** chưa mở server. Theo yêu cầu không chạm `~/.local/share/label-studio`; mtime của thư mục này không đổi trước và sau lần kiểm. Đã kiểm bằng `label_studio_sdk.LabelInterface` trong `~/.venv_labelstudio311`, chạy trong thư mục tạm có `LABEL_STUDIO_BASE_DATA_DIR`/`XDG_DATA_HOME` trỏ ra thư mục tạm:
  - parse được 6 control, `khac_type` là `ChoicesTag` perRegion với 3 lựa chọn;
  - `validate()` không lỗi, `validate_task(task[0])` đạt;
  - một region `khac_type` hợp lệ cho `True`, lựa chọn lạ cho `False`.
  
  Việc "`khac_type` chỉ hiện khi chọn span `Khac`" dựa trên **ĐỌC MÃ** cấu hình (`visibleWhen="region-selected" whenTagName="span_label" whenLabelValue="Khac"`, cú pháp có trong tài liệu Label Studio), chưa thấy trên UI. Hành vi khi đổi nhãn một span từ `Khac` sang nhãn khác (kết quả `khac_type` có bị bỏ không) cũng chưa kiểm.
- **Nguyên văn Luật 72/2025/QH15:** chưa đối chiếu (N3).
- **Text khớp ảnh:** chưa kiểm text track có khớp nội dung ảnh TB729 không (kiểm chép tay). Ngoài phạm vi, đã do G2-2b/G2-4a làm. Chỉ kiểm metadata ảnh và hash.
- **Rò rỉ sang file đã commit:** đã quét mọi file văn bản do git theo dõi hoặc chưa bị ignore để tìm 146 mảnh chuỗi track (mảnh dài ≥ 18 ký tự, có chữ số). Không file nào của gói hay file mới/sửa trong phiên này chứa mảnh nào. Có 4 lượt trùng trong 3 file **đã commit từ trước, ngoài phạm vi gói**: `configs/annotation/sprint04/pilot_candidates_20261008_v1.json`, `…_v2.json` và `docs/sprints/sprint_04/reviews/review_g2_2_20261015.md`. Đây là địa chỉ trụ sở cơ quan từ văn bản công khai, không phải địa chỉ cá nhân. Chỉ ghi nhận, không đánh giá lại.
- **Tốc độ gán track:** chưa đo, nên số mẫu anh em ở Q2 bị gán trước vòng 2 chỉ là ước lượng.

## 6. Bước tiếp theo đề xuất

1. **Gán track được bắt đầu ngay** với `track_package_20261020_v1`. Không cần dựng lại gói.
2. **Chủ dự án quyết Q2** (a, b hoặc c). Reviewer khuyến nghị (b): giữ thứ tự, ghi 14 hạng 5, 53, 131, 157, 158, 190, 228, 253, 264, 287, 335, 419, 423, 478 là "anh em của mẫu gán lặp" và báo agreement vòng 2 tách hai nhóm. Nếu chọn (a), cần ghi sổ các hạng bị hoãn.
3. **Gửi phiên hiện thực** (trước lần QA export track đầu tiên): bản QA/converter cho track nhận `khac_type` và kiểm (a)/(b) của Q1, bắt thiếu `khac_type` (N1). Không sửa `scripts/17` của Sprint 3 theo cách làm đổi hành vi với export cũ.
4. Gom N2–N4 vào lần sửa guideline kế tiếp (`s4-span-v4`) hoặc ghi chú trong sổ ca khó. Không cần version mới chỉ vì các điểm này.
