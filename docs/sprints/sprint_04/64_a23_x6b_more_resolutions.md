# 64. Gói A23 (X6b): chép thêm nghị quyết, đánh dấu đơn vị đổi ranh giới, mở rộng luật khớp tên

**Ngày:** 10/11/2026.

**Mã:**
- `src/evaluation/t2_x6_polygons.py` v2 (8 test);
- `scripts/109_run_t2_x6_old_polygons.py --build-v6` (dựng v6 và v6s), `--polygons v6|v6s --dump …`.

**Nơi lưu:** đa giác ở `data/interim/osm/geo_reverse_s4_v6_x6b/` và `…_v6s_x6b/`. Các bảng ở `data/interim/x6/`:
- `merges_x6_v2.csv`: 74 trường hợp nhập toàn bộ;
- `changed_x6_v2.csv`: 27 đơn vị đổi ranh giới.

**Tính chất:** tập phát triển gộp TB729 + A15 + A19, ngoài fold. Đây là chẩn đoán, không phải kiểm tra ngoài.

## 1. Đã làm

**Chẩn đoán 56 dòng còn bị chặn sau X6:**
- **Lỗi ghép tên:**
  - tỉnh đổi tên ("Thừa Thiên Huế" → "Huế");
  - GADM ghi tên huyện kèm hậu tố ("Cao Lãnh (Thành phố)", "Cai Lậy (Thị xã)");
  - xã lên phường (Thủy Nguyên).
- **Sáp nhập thật năm 2024:** Hà Nội (NQ 1286), Đà Nẵng ("Hải Châu" = Hải Châu I + II)…

**Luật mới của lớp 1 (không nhãn):**
- bí danh tỉnh;
- bỏ hậu tố trong ngoặc ở tên huyện;
- khớp bỏ loại đơn vị trong cùng huyện;
- ghép tên có hậu tố số;
- ghép tên kép ("A B" = A + B).

**Lớp 2 (nghị quyết):**
- Thêm 42 trường hợp nhập toàn bộ ở **Hà Nội**, chép từ toàn văn NQ 1286/NQ-UBTVQH15 đăng trên tapchitoaan.vn: Ba Vì, Chương Mỹ, Mê Linh, Mỹ Đức, Phú Xuyên, Phúc Thọ, Quốc Oai, Thạch Thất, Thanh Oai, Thường Tín, Ứng Hòa, Gia Lâm, Đống Đa, Hà Đông, Hai Bà Trưng, Thanh Xuân, Ba Đình, Sơn Tây.
- Tổng cộng 74 trường hợp, cả 74 dựng được.

**Đánh dấu đơn vị đã đổi ranh giới** (yêu cầu của chủ dự án):
- **Theo nghị quyết:** 27 đơn vị có "điều chỉnh một phần". Các đơn vị này bị **loại hẳn khỏi mọi đa giác**, kể cả đa giác cũ ở v4.
  - Hà Nội:
    - Cầu Giấy: Quan Hoa, Nghĩa Tân, Yên Hòa, Dịch Vọng, Nghĩa Đô, Dịch Vọng Hậu;
    - Đống Đa: Khương Thượng, Thịnh Quang, Phương Liên - Trung Tự, Kim Liên;
    - Hai Bà Trưng: Bách Khoa, Thanh Nhàn;
    - Long Biên: Phúc Đồng, Phúc Lợi.
  - TP.HCM:
    - Quận 6: phường 1, 2, 9, 10, 11, 13, 14;
    - Bình Thạnh: 5, 7, 11, 13;
    - Gò Vấp: 14, 15.
  - Đây cũng là lý do luật ghép tên kép **không được** áp cho "Phương Liên - Trung Tự": phường này chỉ nhận một phần Trung Tự.
- **Theo dấu hiệu không nhãn (cờ AT_RISK):** đa giác khớp tên mà giáp một phường GADM không còn khoá 2025 nào trong cùng huyện (có thể đã bị nhập vào). 443/963 đa giác khớp tên có cờ này.
  - Biến thể **v6s** loại các đa giác có cờ.
  - Biến thể **v6** giữ lại và ghi cờ ở cột `cause`.

## 2. Đa giác dựng được

| | v4 (A17) | v5 (X6) | v6 | v6s |
|---|---|---|---|---|
| Khoá có đa giác (trên 10.035) | 8.294 | 9.158 | 9.302 | 8.859 |

**Cách dựng v6:**
- lớp 2: 74 trường hợp;
- lớp 1, khớp tên: 935;
- lớp 1, khớp bỏ loại đơn vị: 28;
- lớp 1, ghép hậu tố số: 1;
- trừ 30 đa giác cũ bị thay thế hoặc bị loại vì đổi ranh giới.

## 3. Kết quả (VOTE-AXIS + B1-BLOCK + lớp vị trí, ngoài fold)

| | v5 | v6 | v6s |
|---|---|---|---|
| Gộp: đơn (trả lời / đúng / lỗi) | 394 / 362 / 32 | **392 / 362 / 30** | 367 / 339 / 28 |
| Gộp: tập ≥ 2 phường (chứa đáp án) | 196 (194) | 202 (200) | 186 (185) |
| Gộp: độ phủ thông tin | 0,559 | **0,563** | 0,524 |
| A19: đơn / độ phủ thông tin | 173 / 160 / 13 · 0,532 | 174 / 161 / 13 · 0,539 | 159 / 148 / 11 · 0,491 |
| A15 | 154 / 141 / 13 · 0,680 | 149 / 136 / 13 · 0,677 | 142 / 129 / 13 · 0,641 |
| TB729 | 67 / 61 / 6 · 0,426 | 69 / 65 / 4 · 0,431 | 66 / 62 / 4 · 0,415 |
| Cộng tập X3b: độ phủ thông tin gộp | 0,586 | 0,589 | 0,552 |

**So ghép cặp (kiểm định đổi dấu theo cụm):**
- **v6 so với v5:** số câu đúng không đổi, lỗi −2 (p = 0,69).
  - Lỗi giảm ở TB729 (6 → 4); ở A15 mất 5 câu đúng vì đã loại các phường quận 6, Bình Thạnh, Gò Vấp có điều chỉnh một phần.
  - Số dòng bị chặn vì thiếu đa giác tăng 56 → 69, cũng vì loại 27 đơn vị đổi ranh giới. Đây là đánh đổi có chủ ý: không dùng đa giác biết là sai.
- **v6s so với v6:** −23 câu đúng (p = 0,0005), chỉ −2 lỗi (p = 0,69).
  - Cờ AT_RISK quá thô: giáp một phường biến mất không có nghĩa là đã nhập phường đó (nhiều phường biến mất được nhập vào phường khác).
  - Kết luận: **không dùng v6s**.

## 4. Kết luận

1. Nghị quyết cho thông tin mà luật tên không thể có: biết đơn vị nào **chỉ nhận một phần**. Nhờ vậy loại được 27 đa giác sai và tránh được một luật ghép tên sai ("Phương Liên - Trung Tự").
2. Trên tập phát triển, v6 ngang v5 về số câu đúng và bớt 2 lỗi; độ phủ thông tin 0,563 (cộng X3b: 0,589).
3. Dấu hiệu AT_RISK không nhãn không dùng được (mất 23 câu đúng để bớt 2 lỗi).
4. Còn thiếu: nghị quyết sắp xếp 2019–2021 của nhiều tỉnh, và giai đoạn 2023–2025 của Huế, Đồng Tháp, Ninh Bình… Các đơn vị đó vẫn dựa vào lớp 1 cộng cổng chất lượng.
5. **Lựa chọn cho kiểm tra cuối:** theo luật khai báo ở [65](65_a24_final_reserve_declaration.md) (nhiều câu đúng hơn trong các biến thể rủi ro ≤ 0,10), chọn **v6**.

## 5. Tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.109_run_t2_x6_old_polygons --build-v6
for v in v6 v6s; do for ds in tb729 a15 a19; do python -m scripts.109_run_t2_x6_old_polygons --polygons $v --dump $ds; done; done
python data/interim/evaluation/a23_logs/eval_compare.py   # so ghép cặp v5 / v6 / v6s
```
