# 63. Gói A22 (X6): dựng đa giác phường cũ mốc 2025 còn thiếu trong GADM

**Ngày:** 10/11/2026.

**Phép làm:** chủ dự án cho mở X6 (báo cáo [60](60_t2_new_to_old_review_research_plan.md), mục 5), tức mở và chép nghị quyết sắp xếp đơn vị hành chính.

**Mã:**
- `src/evaluation/t2_x6_polygons.py` (luật, có test);
- `scripts/109_run_t2_x6_old_polygons.py`.

**Nơi lưu:** đa giác ở `data/interim/osm/geo_reverse_s4_v5_x6/` (điều khoản GADM cấm phát hành lại); bảng sáp nhập ở `data/interim/x6/`.

Phần **khai báo** (mục 1–3) được ghi trước bước `--evaluate`. Kết quả ở mục 4.

## 1. Chẩn đoán trước khi làm (không nhãn, tập phát triển gộp)

- 332 dòng bị chặn vì thiếu đa giác cũ cần 364 khoá phường cũ (tính theo trọng số dòng: 1.056 lượt).
- So với GADM 4.1:

| Nhóm | Khoá | Nguyên nhân |
|---|---|---|
| Quận có trong GADM, phường không có tên khớp | 216 | Tên ghi khác: GADM viết "Phường Phường 19", "Yên Hoà"/"Yên Hòa", "Thuỷ"/"Thủy". Hoặc phường lập mới do sáp nhập 2020–2025 |
| Tên phường có ở quận khác cùng tỉnh | 53 | Quận đổi tên hoặc lập mới (TP Thủ Đức gồm Quận 2, 9, Thủ Đức) |
| Quận không có trong GADM, phường có ở nơi khác | 46 | Quận đổi tên hoặc khác cách viết ("Qui Nhơn", "Thuỷ Nguyên"; TP Hoa Lư; Huế) |
| Quận và phường đều không có | 49 | Đơn vị lập mới (Huế: quận Thuận Hóa, Phú Xuân) |

- GADM của TP.HCM là bản trước năm 2020 (Quận 3 vẫn còn phường 6, 7, 8 chưa thành phường Võ Thị Sáu).

## 2. Hai lớp (khai báo)

**Lớp 1, khớp tên chuẩn hoá (không nhãn):**
- **Chuẩn hoá tên** ở cả hai phía:
  - bỏ loại đơn vị bị lặp;
  - đặt dấu thanh theo một kiểu (oà→òa, uỷ→ủy…);
  - "qui"→"quy";
  - bỏ số 0 đầu.
- **Khớp:** trước tiên trong cùng quận; nếu không có thì khớp **duy nhất trong tỉnh** với cùng loại đơn vị.
- **Không dùng lại** một hàng GADM đã có khoá khác.

**Lớp 2, ghép theo nghị quyết** (bảng chép tay `merges_x6_v1.csv`):
- Phường lập bằng cách **nhập toàn bộ** các phường năm 2022 thì lấy hợp đa giác GADM của các phường thành phần.
- Đợt này chỉ làm TP.HCM, nơi có nhiều dòng bị chặn nhất (442/1.056 lượt). 32 phường, gồm:
  - **NQ 1278/NQ-UBTVQH15** (hiệu lực 01/01/2025): các trường hợp nhập toàn bộ ở Quận 3, 4, 5, 8, 10, 11, Bình Thạnh, Gò Vấp, Phú Nhuận. Hai nguồn tóm tắt khớp nhau (thuviennhadat.vn và tuoitre.vn/plo).
  - **NQ 1111/NQ-UBTVQH14** (hiệu lực 01/01/2021): Võ Thị Sáu = 6 + 7 + 8 (Quận 3); Thủ Thiêm = Thủ Thiêm + An Khánh cũ; An Khánh mới = Bình Khánh + Bình An; Phường 2 Quận 10 = 2 + 3 (dòng cuối chỉ có một nguồn).
- **Loại khỏi bảng:**
  - các phường có **điều chỉnh một phần**: Quận 6 phường 2, 9, 11, 14; Bình Thạnh 5, 7, 11; Gò Vấp 14, 15;
  - Phường 1 Quận 6, vì hai nguồn lệch nhau.
- Bảng chép **từ nguồn tóm tắt thứ cấp**, chưa phải văn bản gốc. Có ghi nguồn cho từng dòng.

**An toàn:** đa giác chỉ là một phần của đơn vị 2025 (ví dụ phường cùng tên nhưng đã nhận thêm phường khác) vẫn phải qua các cổng chất lượng của A8 trước khi hệ được dùng:
- phủ kín phường mới;
- chồng lấn giữa các đa giác cũ;
- khớp diện tích.

## 3. Đánh giá (khai báo)

- **Cách chạy:** dựng lại ba bộ phát triển với đa giác v5 (`--dump`), rồi chạy đúng bước đánh giá của A21 (ngoài fold trên tập gộp). Tham số đóng băng trên Data 07 có thể đổi vì Data 07 cũng được thêm đa giác, nên không áp kiểm tái lập theo số A18.
- **Đạt** nếu cả hai điều kiện sau thoả:
  - hệ đề xuất của A21 (VOTE-AXIS + B1-BLOCK + lớp vị trí) tăng **độ phủ thông tin ≥ 0,03** trên tập gộp so với A21;
  - **độ chính xác đơn ≥ 0,90** và rủi ro ≤ 0,10.
- **Báo thêm:**
  - số dòng không còn bị chặn vì thiếu đa giác;
  - số dòng chuyển sang lý do chặn khác (ví dụ phường mới không được phủ kín).

## 4. Kết quả

**Run:** `data/processed/evaluation/sprint04/t2_a22_x6_20261110_v1/` (chỉ số đếm). Đa giác v5 ở `data/interim/osm/geo_reverse_s4_v5_x6/` (`build_report.json`, `x6_detail.csv`).

### 4.1 Dựng đa giác

- Khoá phường cũ có đa giác trên cả nước: **8.294 → 9.158** (trên 10.035).
- Thêm 864 khoá:
  - lớp 2, ghép theo nghị quyết: 32 khoá, cả 32 dựng được;
  - lớp 1, cùng quận: 536 khoá;
  - lớp 1, duy nhất trong tỉnh: 296 khoá.
- Lớp 1 từ chối:
  - 830 không tìm thấy;
  - 22 mơ hồ;
  - 21 hàng GADM đã có khoá khác;
  - 4 bị hai khoá cùng muốn.
- **Trên tập phát triển gộp:** các dòng có đường mà bị chặn vì thiếu đa giác cũ giảm **272 → 56**. Các dòng bị cổng "phường mới không phủ kín" chặn tăng 31 → 38: cổng an toàn đã loại vài đa giác chỉ là một phần đơn vị.

### 4.2 Hệ đề xuất của A21 (VOTE-AXIS + B1-BLOCK + lớp vị trí), ngoài fold

| Bộ | A21: đơn (trả lời / đúng / lỗi) | X6: đơn | A21: độ phủ thông tin | X6: độ phủ thông tin |
|---|---|---|---|---|
| TB729 | 63 / 57 / 6 | 67 / 61 / 6 | 0,404 | 0,426 |
| A15 | 114 / 103 / 11 | **154 / 141 / 13** | 0,489 | **0,680** |
| A19 | 144 / 136 / 8 | **173 / 160 / 13** | 0,416 | **0,532** |
| **Gộp** | 321 / 296 / 25 | **394 / 362 / 32** | 0,437 | **0,559** |

**Theo tiêu chí khai báo: ĐẠT.**
- Độ phủ thông tin +0,122 (cần ≥ 0,03).
- Độ chính xác đơn 362/394 = 0,919 (cần ≥ 0,90); rủi ro 0,081 (cần ≤ 0,10).

**So ghép cặp từng dòng (A21 → X6):**
- **Không câu trả lời cũ nào đổi:** 296 câu đúng vẫn đúng, 24 câu sai vẫn sai.
- Trên các dòng trước đó bị từ chối: **+66 câu đúng, +8 lỗi, +57 tập** (tập vẫn chứa đáp án gần như luôn: 66/67).
- Độ chính xác của các câu trả lời mới là 66/74 = 0,89.

**Đa giác của phường đáp án ở 66 câu đúng mới lấy từ đâu:**
- lớp 1, cùng quận: 42;
- lớp 1, duy nhất trong tỉnh: 5;
- lớp 2, ghép theo nghị quyết: 7;
- đa giác cũ (v4): 12. Ở các dòng này phường đáp án đã có đa giác, chỉ thiếu đa giác của phường ứng viên khác.

**8 lỗi mới:**
- 7 lỗi có đa giác của phường đáp án lấy từ lớp 1 (khớp tên).
- Phân bố: Quận 8 TP.HCM (2), Quy Nhơn, Hoa Lư, Cầu Giấy, Vũng Tàu, Trà Vinh, Đông Hà.
- **Giả thuyết** (chưa kiểm): hàng GADM cùng tên nhưng ranh giới đã đổi sau năm 2020 (đơn vị bị điều chỉnh, không chỉ đổi tên). Đây là giới hạn của lớp 1: lớp này giả định cùng tên nghĩa là cùng lãnh thổ.

**Lớp vị trí (X1)** cũng hưởng lợi vì có thêm đa giác: đơn 48/52 đúng (A21: 45/50), tập 4/4.

**Kết hợp thêm tập X3b (mô tả):**
- độ phủ thông tin gộp 0,586, A19 0,552, A15 0,713;
- tập ≥ 2 phường chứa đáp án 196/201;
- tập 1 phường 22/23.

### 4.3 Kiểm tái lập và tham số

- Tham số đóng băng trên Data 07 không đổi với VOTE-AXIS. Nhưng vì Data 07 cũng được thêm đa giác, số của A18 không còn áp được: VOTE-AXIS+B1 với tham số Data 07 nay là TB729 58/53/5, A15 151/139/12, A19 166/149/17. Đây là thay đổi do dữ liệu, không phải do mã.
- Chọn tham số ngoài fold trên tập gộp vẫn cho cùng tham số như Data 07 với VOTE-AXIS (rủi ro 0,083).

## 5. Kết luận

1. **X6 là bước tăng độ phủ lớn nhất của chuỗi T2 mới → cũ trên dữ liệu thật:** độ phủ thông tin 0,437 → 0,559 trên tập gộp; A15 0,49 → 0,68; A19 0,42 → 0,53. Độ chính xác đơn giữ trên 0,90.
2. **Phần lớn lợi ích đến từ lớp 1 (khớp tên chuẩn hoá):** đây là lỗi ghép tên giữa GADM và bảng 2025, không cần nghị quyết. Lớp 2 (32 phường TP.HCM) thêm 7 câu đúng.
3. **Rủi ro còn lại:** lớp 1 giả định cùng tên là cùng lãnh thổ; 7/8 lỗi mới nằm ở đây. Muốn giảm thì phải mở rộng bảng nghị quyết, để biết đơn vị nào đã đổi ranh giới, và đánh dấu các hàng GADM đó là "đã đổi".
4. **Còn 56 dòng thiếu đa giác** (thiếu ≥ 2 phường ở 32 dòng). Muốn mở tiếp cần chép nghị quyết của Huế, Đồng Tháp, Hà Nội, Ninh Bình… (báo cáo 63 mục 1).
5. **Tất cả vẫn là tập phát triển.** Hệ đề xuất cho kiểm tra cuối nay là VOTE-AXIS + B1-BLOCK + lớp vị trí + tập X3b, chạy trên đa giác v5.

## 6. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.109_run_t2_x6_old_polygons --build
python -m scripts.109_run_t2_x6_old_polygons --dump tb729   # tương tự a15, a19
python -m scripts.109_run_t2_x6_old_polygons --evaluate --out-dir data/processed/evaluation/sprint04/t2_a22_x6_20261110_v1
```

- Cần `data/interim/x6/merges_x6_v1.csv` (bảng sáp nhập) và các bản dump của A21 (dùng chung file đối tượng OSM).
- So ghép cặp với A21: `data/interim/evaluation/a22_x6_20261110/paired_descriptive.py`.
