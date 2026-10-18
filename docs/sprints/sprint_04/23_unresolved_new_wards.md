# 23. G2-7a — Kiểm 298 dòng OSM "tên phường mới không nhận ra"

**Ngày:** 18/10/2026. **Trạng thái gói: PASS; kết luận E2: `NEEDS_NEW_SOURCE`** (kết quả âm, ghi theo quyết định 2–3 của [24](24_owner_decisions_20261015.md)). Chỉ đọc dữ liệu có sẵn; **chỉ đề xuất alias, không áp dụng**: `src/data/administrative_alias.py`, bảng nguồn và OSM không bị sửa, không dựng cặp nào, không tạo gold.
Đầu ra: `data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1/` (thư mục được chọn theo prompt; ngày chạy thật là 18/10).

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.78_audit_unresolved_new_wards   # từ chối ghi đè (mã 3); thiếu đầu vào mã 2; số G2-6 lệch mã 4
python -m unittest tests.test_unresolved_new_wards -v
```

## 1. Tái lập số của G2-6 (`reproduction_check.csv`)

6/6 khớp: 1.631 dòng; ELIGIBLE 773; `NEW_TARGET_UNRESOLVED` 414 trong đó **298** `NEW_WARD_NOT_A_KNOWN_UNIT`; `OLD_KEY_NOT_IN_SOURCE` 253; bị loại vì tên hành chính **667** (414 + 253); tổng dòng không ELIGIBLE là 858 (còn 188 đổi số nhà/đường và 3 đích không là cạnh). 298 ID trùng đúng tập `SubReason = NEW_WARD_NOT_A_KNOWN_UNIT` trong `data_feasibility_20261016_v3/osm_row_audit.csv` (có test). Script dùng lại hàm lọc của script 74, nên hai báo cáo cùng thứ tự lọc từng dòng.

## 2. Phân loại 298 dòng (`class_summary.csv`, `row_classification.csv`, `tag_groups.csv`)

| Lớp | Dòng | Đơn vị cũ xác định được | E2 chạy được không |
|---|---|---|---|
| **(i)** Thiếu alias, **nguồn tự kiểm chứng được** | **115** (38,6%) | 10 | Chỉ qua alias, xem §4: vẫn không đủ |
| **(ii)** Nhãn không phải đơn vị mới (còn mang tên quận/phường cũ) | **158** (53,0%) | 26 | Không: không có đích hợp lệ để quan sát |
| **(iii)** Đơn vị hợp lệ nhưng bảng nguồn thiếu | **0** | 0 | — |
| **(iv)** Chưa phân loại được | **25** (8,4%) | 3 | Không đánh giá được |

Dòng-con (tổng 298): (i) thêm tiền tố trong `QuanHuyen_Moi` 106, thêm tiền tố trong `PhuongXa_Moi` 8, lệch vị trí dấu thanh (Hoà/Hòa) 1; (ii) nhãn là quận/huyện cũ 132, nhãn là phường/xã cũ không còn là đơn vị mới 26; (iv) ứng viên nhưng khóa cũ không xác định 14, loại đơn vị khác nhau (Phường ↔ Xã/Thị trấn) 8, không khớp gì 2, ứng viên không là đích của đơn vị cũ 1.

Cách phân loại (khai trước trong `run_manifest.json`): nhãn mới chỉ được thêm tiền tố loại đơn vị khi tên trần; tiền tố tường minh không bao giờ bị đổi (Phường không thành Xã); nhãn toàn số không khớp; yêu cầu khớp duy nhất trong tỉnh mới; trường cũ để trống không được điền. **Lớp (i) yêu cầu thêm:** đơn vị ứng viên phải là đích của đúng đơn vị cũ của dòng đó trong bảng cạnh nguồn (kiểm chứng bằng CSV nguồn, không bằng chính tag OSM).

**Ví dụ được yêu cầu**
- `Quận 3 | Phường Võ Thị Sáu` → `Xuân Hòa` (nằm ở `QuanHuyen_Moi`, `PhuongXa_Moi` trống): 105 dòng mang nhãn `Xuân Hòa` (99 dòng cùng chuỗi + 2 viết hoa khác + 4 biến thể khác). Alias `xuân hòa → Phường Xuân Hòa` được bảng nguồn xác nhận (Võ Thị Sáu → Phường Xuân Hòa). Dù vậy **đơn vị cũ này chỉ có một cạnh** (một đích Xuân Hòa, fan-out gazetteer 1), nên 99 dòng không tạo đa đích: đây là artefact alias, không phải đơn vị nhiều đích bị bỏ sót. 103 dòng thuộc lớp (i) (101 khóa cũ khớp đúng + 2 chỉ khớp sau khi thêm tiền tố), 2 dòng lớp (iv) (một dòng thiếu tỉnh cũ, một dòng `Quan 3 | Phuong 8`).
- `Long Hồ | Hòa Phú | Phú Hưng`: 6 dòng nhưng chỉ **1** thuộc 298 (tỉnh mới `Vĩnh Long`); 5 dòng còn lại có tỉnh `Long Hồ` (tên huyện nhập vào trường tỉnh) nên bị loại vì `NEW_PROVINCE_UNRESOLVED`, không thuộc 298. Dòng trong 298 có tỉnh cũ cũng là `Long Hồ` nên khóa cũ không xác định → lớp (iv), không kiểm chứng được.
- `Hà Nội | Hoàng Mai | Giáp Bát` (3 dòng): đây là đơn vị **duy nhất** thật sự đa đích; xem §4.

## 3. Alias đề xuất (không áp dụng) — `proposed_aliases.csv`

9 alias, 115 dòng, `Applied = False`. Alias có phạm vi theo trường và tỉnh mới (cùng tên trần có thể là đơn vị khác ở tỉnh khác).

| Trường | Nhãn | Tỉnh mới | Đề xuất | Dòng | Mức khớp |
|---|---|---|---|---|---|
| `QuanHuyen_Moi` | xuân hòa | Hồ Chí Minh | Phường Xuân Hòa | 103 | thêm tiền tố |
| `PhuongXa_Moi` | hoàng liệt | Hà Nội | Phường Hoàng Liệt | 3 | thêm tiền tố |
| `PhuongXa_Moi` | định công | Hà Nội | Phường Định Công | 2 | thêm tiền tố |
| `QuanHuyen_Moi` | tương mai | Hà Nội | Phường Tương Mai | 2 | thêm tiền tố |
| `PhuongXa_Moi` | phường hoà hưng | Hồ Chí Minh | Phường Hòa Hưng | 1 | vị trí dấu thanh |
| `PhuongXa_Moi` | thanh liệt / tân định / từ liêm | Hà Nội / HCM / Hà Nội | Phường Thanh Liệt / Tân Định / Từ Liêm | 1 + 1 + 1 | thêm tiền tố |
| `QuanHuyen_Moi` | kim liên | Hà Nội | Phường Kim Liên | 1 | thêm tiền tố |

Bảng khớp `proposed_aliases.csv`: 9 alias / 115 dòng. Dòng `Quận Gò Công Đông` (way:1138058259, tag quận lặp lại huyện cũ của chính dòng) thuộc lớp (ii), không phải alias đề xuất; đọc theo S3 nó cũng không đổi số đơn vị ≥ 2 đích (vẫn 1 đơn vị, 3 dòng).

Lưu ý: `xuân hòa` đã có trong `WARD_ALIASES` nhưng không được áp cho `QuanHuyen_Moi` (cột "ExistingWardAliasChangesLabel = True"); nên sửa là *áp bảng alias phường cho cả `QuanHuyen_Moi` khi trường phường trống*, không phải thêm mục mới. 103/115 dòng của lớp (i) chỉ nhờ alias này. Đề xuất chỉ đi tiếp khi chủ dự án cho phép sửa `administrative_alias.py` (ngoài phạm vi gói này).

## 4. E2 sau alias: ước lượng (không áp dụng thật, chỉ chồng trong bộ nhớ) — `e2_scenarios.csv`, `e2_units_after_alias.csv`

Ngưỡng của G2-6 (kế thừa, không đổi): ≥ 10 đơn vị và ≥ 30 dòng có ≥ 2 đích hợp lệ khớp cạnh gazetteer.

| Kịch bản | Dòng ELIGIBLE | Đơn vị cũ hợp lệ | Đơn vị ≥ 2 đích | Dòng trong đó |
|---|---|---|---|---|
| S0 hiện hành | 773 | 50 | **0** | 0 |
| S1 alias (chỉ khi khóa cũ đã khớp đúng) | 875 | 52 | **0** | 0 |
| S2 = S1 + chuẩn hóa tiền tố khóa cũ (cận trên của đề xuất) | 888 | 60 | **1** | 2 |
| S3 độ nhạy: nhãn lặp lại quận cũ của dòng được đọc như phường đích | 938 | 66 | **1** | 3 |

Đơn vị duy nhất là `Hà Nội | Quận Hoàng Mai | Phường Giáp Bát` (gazetteer M-N, 3 đích: Định Công, Hoàng Mai, Tương Mai): S2 quan sát 2 đích (Định Công qua Đường Giải Phóng, Tương Mai qua Phố Kim Đồng, tên đường tách được hai đích nhưng chỉ 2 dòng), S3 thêm đích Hoàng Mai (Ngõ 897 Giải Phóng) thành 3/3, 3 dòng. S3 **không thuộc đề xuất**: nó đọc nhãn "Hoàng Mai" ở trường quận như phường, điều mà 50 dòng mơ hồ ở §5 mới có thể làm; S3 chỉ để đo độ nhạy.

**Kết luận E2: `NEEDS_NEW_SOURCE`.** Cận trên tốt nhất là 1 đơn vị / 2–3 dòng, còn thiếu 9 đơn vị và 27–28 dòng so với ngưỡng; S0/S1 âm với mọi ngưỡng dương, S2/S3 chỉ đạt ngưỡng nếu `min_units` ≤ 1 (khi đó chỉ đủ cho ca định tính). Việc sửa alias giải 115 dòng nhưng chủ yếu cho **một đơn vị một đích**; lớp (ii)/(iv) không có đích hợp lệ để quan sát; lớp (iii) = 0 (danh sách phường mới của `third_party/vietnamadminunits`, 3.321 đơn vị, trùng tuyệt đối với bảng nguồn: 3.321/3.321, nên không cho ý kiến độc lập).

## 5. Giới hạn và điểm suy luận thay vì đo

- **147 dòng** (146 thuộc lớp (ii), 1 thuộc lớp (iv)) có nhãn ở `QuanHuyen_Moi` chỉ lặp lại quận cũ của chính dòng; **50 dòng** trong đó còn trùng tên với một phường đích hợp lệ của đơn vị cũ (ví dụ "Tây Hồ" ↔ Phường Tây Hồ). Việc xếp chúng là "nhãn quận chưa cập nhật" là **suy luận quy tắc**, không bằng chứng cấp dòng; S3 cho thấy đọc ngược lại cũng không đủ để mở E2.
- Lớp (iv) có 14 dòng ứng viên nhưng khóa cũ không xác định (trường cũ trống/lệch): chưa kiểm chứng được; chưa xét đoán đây là alias đúng.
- Khóa cũ "VARIANT" (thêm tiền tố/dấu) dùng cho S2/S3 và cho xác minh 13 dòng lớp (i) là suy luận cơ học có điều kiện khớp duy nhất, không phải alias đã duyệt ở `administrative_alias.py`.
- Danh sách phường mới bên thứ ba không độc lập với bảng nguồn (trùng hoàn toàn): lớp (iii) = 0 nghĩa là "không phát hiện", không phải "chứng minh bảng nguồn đủ".
- Ước lượng S1–S3 không dựng cặp mới và không ghi vào kho; số liệu chỉ để quyết định có xin nguồn mới hay không.
- Ngưỡng 10/30 kế thừa từ G2-6 (chọn sau khi đã thấy 0 đơn vị đa đích); với mọi ngưỡng dương, S0/S1 vẫn âm.

## 6. Việc tiếp theo (cho chủ dự án quyết)

1. E2 cần nguồn quan sát nhiều đích mới (G2-7), không thể thoát bằng alias.
2. Nếu muốn lợi ích phụ: sửa áp alias phường cho `QuanHuyen_Moi` khi `PhuongXa_Moi` trống (+102 dòng ELIGIBLE, tập Data 07 sẽ rộng hơn, nhưng đa số thuộc một đơn vị một đích).

## 7. File

`scripts/78_audit_unresolved_new_wards.py`, `tests/test_unresolved_new_wards.py`, thư mục đầu ra (`row_classification.csv` 298 dòng, `tag_groups.csv` 88 nhóm, `class_summary.csv`, `proposed_aliases.csv`, `e2_scenarios.csv`, `e2_units_after_alias.csv`, `reproduction_check.csv`, `metrics.json`, `run_manifest.json` có SHA-256 đầu vào/mã/đầu ra), và báo cáo này. Tái lập: chạy lại vào thư mục mới cho 8/8 file đầu ra giống từng byte (trừ manifest).

## 8. Kiểm thử

`tests/test_unresolved_new_wards.py` 32 test (khớp tên, phân loại từng lớp, chồng alias, mã thoát 2/3, số thật, tái lập byte-for-byte với thư mục chính thức). Bộ đầy đủ trong `~/.venv_dacn` (18/10/2026): 571 test, 563 PASS / 8 SKIP / 0 FAIL (539 mốc + 32 mới).
