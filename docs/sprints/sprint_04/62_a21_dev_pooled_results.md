# 62. Gói A21: kết quả chọn tham số trên tập phát triển gộp (X0) và năm lớp không cần tải (X1–X5)

**Ngày:** 10/11/2026. Khai báo: [61](61_a21_dev_pooled_declaration.md).

**Run:** `data/processed/evaluation/sprint04/t2_a21_dev_pooled_20261110_v1/` (chỉ số đếm).
- Dữ liệu từng dòng, đối tượng OSM và đa giác chỉ nằm ở `data/interim/evaluation/a21_dev_pooled_20261110/`.
- Mã: `scripts/108_run_t2_a21_dev_pooled.py`, `src/evaluation/t2_a21_dev.py`.

**Tính chất:** tập phát triển gộp TB729 + A15 + A19 (1.055 dòng, 511 cụm phường mới, K = 5 fold theo cụm). Đây là **chẩn đoán, không phải kiểm tra ngoài**.

**Kiểm tái lập: đạt.** Tham số đóng băng của A18 `full` áp lên dữ liệu đã lưu cho lại đúng VOTE-AXIS+B1:
- TB729: 54 / 49 / 5;
- A15: 111 / 101 / 10;
- A19: 138 / 127 / 11.

## 1. Tóm tắt

| Mã | Kết luận theo tiêu chí khai báo | Số chính (tập gộp, ngoài fold) |
|---|---|---|
| X0 | **Không đổi gì với hệ chính.** VOTE-AXIS, CONSENSUS và GEOM chọn đúng tham số như Data 07. Riêng INDEX+GEOM: +13 đúng / +2 lỗi (p = 0,013). Nền ngoài fold được chấp nhận (rủi ro 0,075) | VOTE-AXIS 267 / 247 / 20 ở cả hai cách chọn |
| X1 | **Đạt một phần.** Qua cổng (61 dòng ≥ 40). Thêm ≥ 15 câu đúng và độ chính xác ≥ 0,90 đều đạt, nhưng **thêm 5 lỗi** so với B1-BLOCK, nên không đạt vế "không thêm lỗi" | Lớp vị trí: đơn 45/50 đúng (0,90), tập 3/3. VOTE-AXIS+B1-BLOCK: 283 / 263 / 20 → **321 / 296 / 25** |
| X2 | **Không đạt** (độ phủ thông tin giảm quá 0,02) | Chặn mọi câu: lỗi 20 → 10 (−50%), đúng −60, độ phủ thông tin −0,066. Chặn khi ≤ 1 điểm: lỗi 20 → 13 (−35%), đúng −26, độ phủ thông tin −0,031 |
| X3a | **Không đạt (sát ngưỡng).** Tập ≥ 2 phường: kích thước trung bình 2,38 → 2,08, chứa đáp án 101/103. Nhưng tính cả 34 tập 1 phường (28 đúng) thì tỷ lệ chứa đáp án là 0,942 < 0,95 | τ ngoài fold 0,20–0,25 |
| X3b | **Đạt.** Tỷ lệ chứa đáp án 0,963 (gồm tập 1 phường); độ phủ thông tin 0,398 → 0,422 (+25 dòng) | τ ngoài fold 0,15–0,20 |
| X4 | Chỉ báo cáo | Trong 137 tập: phường có đoạn đường dài nhất là đáp án 82 lần (0,60), phường cũ chính 79 lần (0,58); top-2 chứa đáp án 133 và 131 lần |
| X5 | **Đạt với GEOM, không đạt với INDEX+GEOM.** Chỉ 58/332 dòng thiếu đa giác là thiếu đúng một phường | Nới cổng phần bù: GEOM +6 đúng / 0 lỗi; INDEX+GEOM +6 đúng / +1 lỗi. 274/332 dòng thiếu ≥ 2 đa giác |

## 2. X0: chọn tham số trên tập gộp

- **VOTE-AXIS** chọn m = 1 (luật lỏng nhất của lưới) ở cả 5 fold, giống hệt Data 07. **CONSENSUS** và **GEOM** cũng vậy.
- **INDEX+GEOM** chọn dải 0 m và ngưỡng 100 m (trên Data 07 là tham số khác): +15 trả lời, +13 đúng, +2 lỗi (p đúng = 0,013).
- **Nghĩa là:** độ lệch của Data 07 **không làm sai việc chọn tham số** của các hệ chính. Độ phủ bị giới hạn bởi **bằng chứng**, không bởi ngưỡng.
- Chọn trên tập gộp vẫn đúng hơn về phương pháp nên được giữ làm giao thức. Nhưng phải tìm thêm bằng chứng mới thì độ phủ mới tăng.

## 3. X1: vị trí thôn, khu dân cư, KĐT, KCN từ OSM có sẵn

**Đối tượng:** 20.465 đối tượng có tên ở mốc ≤ 30/06/2025, gồm:
- 6.085 điểm thôn, 5.286 điểm làng, 2.304 khu phố;
- 1.183 vùng KCN, 1.136 vùng khu dân cư, …

Trong đó 16.135 đối tượng có tên đủ dài để khớp.

**Dòng không có đường** (đủ điều kiện, trên tập gộp):
- 61 dòng có tên khớp một đối tượng nằm trong phường mới;
- 235 dòng không khớp;
- 8 dòng khớp nhưng không định vị được.

**Định vị:**
- 50 dòng cho câu trả lời đơn, **45 đúng (0,90)**. 12 làng, 11 khu dân cư, 5 KCN, 5 khu đô thị (suburb)…
- 3 dòng cho câu trả lời tập, cả 3 chứa đáp án.
- 5 lỗi:
  - 2 điểm `place=quarter`;
  - 2 vùng `landuse=residential`;
  - 1 điểm `place=suburb`.

**So với các phương án B1:**

| Hệ (VOTE-AXIS, ngoài fold) | Đơn: trả lời / đúng / lỗi | Độ phủ thông tin |
|---|---|---|
| Không B1 | 267 / 247 / 20 | 0,383 |
| + B1 gốc (A18) | 303 / 277 / 26 | 0,417 |
| + B1-BLOCK (A20) | 283 / 263 / 20 | 0,398 |
| + lớp vị trí | 317 / 292 / 25 | 0,433 |
| **+ B1-BLOCK + lớp vị trí** | **321 / 296 / 25** | **0,437** |
| + B1 gốc + lớp vị trí | 330 / 301 / 29 | 0,443 |

- **B1-BLOCK + lớp vị trí trội hơn B1 gốc:** +19 câu đúng, −1 lỗi.
- So với B1-BLOCK: +33 đúng, +5 lỗi (p lỗi = 0,0625).

Theo bộ:

| Bộ | B1-BLOCK + lớp vị trí | B1-BLOCK |
|---|---|---|
| TB729 | 63 / 57 / 6 | 52 / 47 / 5 |
| A15 | 114 / 103 / 11 | 104 / 95 / 9 |
| A19 | 144 / 136 / 8 | 127 / 121 / 6 |

Trên A19, độ phủ thông tin là 0,416, vẫn dưới 0,45.

## 4. X2: chặn câu trả lời từ đường khi hình học không xác nhận

- **Chặn mọi câu không được xác nhận:**
  - lỗi giảm một nửa (20 → 10);
  - mất 60 câu đúng;
  - các câu bị chặn **không chuyển thành tập được**, vì chúng chủ yếu là dòng thiếu hình học.
- **Chỉ chặn khi chỉ mục dựa trên ≤ 1 điểm:**
  - lỗi 20 → 13 (p = 0,031);
  - mất 26 câu đúng.
- **Không đạt tiêu chí** vì độ phủ thông tin giảm 0,03–0,07.
- Đây vẫn là điểm vận hành "an toàn" hữu ích. Ví dụ CONSENSUS + chặn mọi câu: 157 / 153 / 4 (độ chính xác 0,975). Xác nhận lại phát hiện F2 của báo cáo 60: lỗi của chỉ mục dồn vào câu không có hình học xác nhận.

## 5. X3: thu nhỏ tập trả lời

- **Ngưỡng τ chọn ngoài fold** (tỷ lệ độ dài đường tối thiểu): 0,20–0,25 với X3a, 0,15–0,20 với X3b.
- **X3a (tập ban đầu 2–3 phường):**
  - Tập ≥ 2 phường còn 103, chứa đáp án 101, kích thước trung bình 2,08 (giảm 0,30).
  - 34 tập thu về 1 phường, 28 đúng (0,82).
  - Tính chung, tỷ lệ chứa đáp án là 0,942, thiếu 0,008 so với ngưỡng 0,95.
- **X3b (cho phép tập ban đầu tới 6 phường rồi thu nhỏ):**
  - Mở thêm các dòng đường qua ≥ 4 phường cũ (trước đây bị từ chối).
  - Độ phủ thông tin +25 dòng; tỷ lệ chứa đáp án 0,963.
  - **Đạt.**
- **Tập 1 phường không được tính là câu trả lời đơn** (độ chính xác 0,82–0,89, thấp hơn câu trả lời đơn 0,92).

## 6. X4: xếp hạng trong tập

- Thứ tự theo tỷ lệ độ dài đường đưa đáp án lên đầu 60% số tập; thứ tự "phường cũ chính trước" 58%. Top-2 chứa đáp án 96–97%.
- **Đề xuất trình bày:** trả tập kèm thứ tự theo độ dài. Người dùng xem 2 phường đầu là đủ trong 97% trường hợp.

## 7. X5: đa giác phần bù

- Trên tập gộp có 332 dòng bị chặn vì thiếu đa giác cũ:
  - thiếu đúng 1 đa giác: 58;
  - thiếu 2: 73;
  - thiếu ≥ 3: 201.
- Phần bù của 58 dòng thiếu một đa giác:
  - 41 bị loại vì vỡ mảnh (FRAGMENTED);
  - 4 vì quá nhỏ;
  - 13 hợp lệ nhưng phường vẫn không qua cổng chất lượng vì lý do khác.
- **Nới cổng** (giữ phần bù vỡ mảnh hoặc quá nhỏ):
  - GEOM +6 đúng, 0 lỗi;
  - INDEX+GEOM +6 đúng, +1 lỗi.
- **Lợi ích rất nhỏ** (6 trên 1.055 dòng). 82% dòng thiếu đa giác thiếu ≥ 2 phường, nên chỉ X6 (nghị quyết sắp xếp 2023–2025) mới mở được nhóm này.

## 8. Cấu hình kết hợp (mô tả, **không khai báo trước**)

VOTE-AXIS ngoài fold + B1-BLOCK + lớp vị trí + tập X3b:

| Bộ | Đơn: trả lời / đúng / lỗi | Tập ≥ 2 (chứa đáp án) | Tập 1 phường (đúng) | Độ phủ thông tin | Tỷ lệ đúng (đơn + tập) |
|---|---|---|---|---|---|
| TB729 | 63 / 57 / 6 | 14 (14) | 4 (4) | 0,431 | 0,926 |
| A15 | 114 / 103 / 11 | 46 (44) | 13 (11) | 0,523 | 0,913 |
| A19 | 144 / 136 / 8 | 77 (76) | 11 (10) | **0,433** | 0,957 |
| **Gộp** | **321 / 296 / 25** | 137 (134) | 28 (25) | **0,461** | 0,936 |

**So với A18 `full` (VOTE-AXIS+B1) trên cùng dòng:**
- độ phủ thông tin gộp 0,417 → 0,461; A19 0,401 → 0,433;
- số lỗi đơn 26 → 25.

Nếu thêm chặn chỉ mục ≤ 1 điểm (X2b): lỗi 25 → 18, độ phủ thông tin 0,429.

## 9. Kết luận

1. **Thứ thật sự thêm được câu trả lời là bằng chứng mới, không phải chỉnh ngưỡng.**
   - X0 không đổi gì với hệ chính.
   - X1 (vị trí đối tượng có tên trong OSM) thêm 45 câu đúng cho 5 lỗi.
   - X3b mở 25 dòng bằng tập nhỏ.
2. **Lớp vị trí thay được B1:** B1-BLOCK + vị trí trội hơn B1 gốc (+19 đúng, −1 lỗi). Lỗi còn lại của lớp vị trí nằm ở điểm khu phố (`quarter`, `suburb`) và vùng khu dân cư, những đối tượng có ranh giới mờ.
3. **X2 cho một điểm vận hành an toàn**, nhưng không đạt tiêu chí độ phủ. Nên giữ làm tuỳ chọn cho hệ "ít lỗi".
4. **X5 gần như không có dư địa.** Nhóm thiếu đa giác cũ (31% số dòng bị chặn trên tập gộp) cần X6 (nghị quyết UBTVQH 2023–2025, cần phép).
5. **Hệ đề xuất cho kiểm tra cuối trên tập dự trữ:**
   - VOTE-AXIS + B1-BLOCK + lớp vị trí + tập X3b, tham số chọn trên tập gộp;
   - phương án an toàn: thêm X2b.

   Hệ này được lắp sau khi xem kết quả trên tập phát triển, nên **chỉ tập dự trữ mới cho được kết luận**.

## 10. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.108_run_t2_a21_dev_pooled --dump tb729
python -m scripts.108_run_t2_a21_dev_pooled --dump a15
python -m scripts.108_run_t2_a21_dev_pooled --dump a19
python -m scripts.108_run_t2_a21_dev_pooled --extract-places
python -m scripts.108_run_t2_a21_dev_pooled --evaluate --out-dir data/processed/evaluation/sprint04/t2_a21_dev_pooled_20261110_v1
```

Thời gian chạy:
- dump: TB729 khoảng 2 phút, A15 khoảng 4 phút, A19 khoảng 12 phút;
- trích đối tượng OSM: khoảng 3 phút;
- đánh giá: khoảng 1 phút.

Cấu hình kết hợp ở mục 8 dùng script mô tả `data/interim/evaluation/a21_dev_pooled_20261110/combo_descriptive.py`.
