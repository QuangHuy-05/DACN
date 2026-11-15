# 54. Gói A17: sửa pipeline không cần dữ liệu mới (khôi phục đa giác GADM, chuẩn hoá tên đường, ngõ, B1). Khôi phục GADM mở thêm hình học cho 79 dòng Data 07 và thêm 14 câu đúng cho INDEX+GEOM, không có lỗi mới; 24 lỗi im lặng giữ nguyên

**Ngày:** 08/11/2026. **Kế hoạch:** P-1 đến P-5 của báo cáo [53](53_t2_new_to_old_rerun_synthesis.md).
**Mã:** `src/evaluation/t2_a17_fixes.py`, `scripts/102_run_t2_a17_pipeline_fixes.py`, `tests/test_t2_a17_fixes.py` (8 test).
**Run:** `data/processed/evaluation/sprint04/t2_a17_pipeline_fixes_20261108_v1/` (`DEV_EXPERIMENT`, chỉ số đếm). Kết quả theo dòng ở `data/interim/evaluation/a17_pipeline_fixes_20261108/` (gitignored).
**Dữ liệu:**
- Data 07: bộ lọc L2, ngoài fold K = 5. Mỗi cấu hình **dựng lại toàn bộ** A2 → A8 v3 → A12 → A13 và chọn lại tham số.
- TB729: bộ lọc L2-TB, **tập phát triển**.
- A15 không dùng; không tải dữ liệu mới.

## 1. Các sửa đổi

| Mã | Sửa | Đo không nhãn |
|---|---|---|
| P-1 | Khoá cũ chưa khớp GADM được nối với hàng GADM cùng (tỉnh, huyện) có cùng tên khi bỏ chữ loại đơn vị (phường/xã/thị trấn). Tên đó phải duy nhất trong huyện ở cả hai phía, và hàng GADM chưa bị khoá khác dùng | **+280 khoá** (8.014 → 8.294); 1 khoá bị loại vì trùng hàng GADM. Data 07: dòng có hình học dùng được **513 → 592/600**. TB729: không thêm (các khoá thiếu ở TB729 do sáp nhập 2019–2024 hoặc đổi tên) |
| P-2/P-3 | Tên đường của truy vấn không có trong danh mục tên đường OSM thì đổi sang biến thể **duy nhất** có trong danh mục: vị trí dấu thanh, viết tắt "P", số tuyến (Tỉnh lộ/ĐT/TL, Quốc lộ/QL). Không có hoặc có nhiều biến thể thì giữ nguyên | Danh mục: 69.828 tên (64.791 tên đường `highway` ≤ 30/06/2025 và tên đường trong snapshot địa chỉ). Data 07: **0 tên đổi**, 4 tên không có trong OSM. TB729: **3 dòng đổi**, 9 dòng không có trong OSM. A15 (chỉ phần địa chỉ mới, không nhãn): 2 dòng đổi |
| P-5 | Địa chỉ trong ngõ (TB729) dùng hình học của **chính ngõ** nếu OSM có tên ngõ đó. Nếu không, xoá tên phố để phố chính không được trả lời thay | Khoảng 5 dòng tìm được ngõ trong OSM. Lưu ý: bộ đếm trong log cộng hai lần, vì TB729 được tách hai lần mỗi dòng |
| B1 | Tên đơn vị cũ trong chuỗi, cho địa chỉ thôn (từ A16) | 14 dòng TB729 |

**Cấu hình chạy:**
- `none`: không sửa;
- `gadm`: P-1;
- `rewrite`: P-2/P-3;
- `all`: P-1 + P-2/P-3 + P-5.

**Kiểm tái lập:** cấu hình `none` cho **đúng số đã lưu** của A13 (Data 07) và A14 (TB729): 15/15 kiểm tra trong `a17_reproduction.csv`.

## 2. Kết quả Data 07 (ngoài fold K = 5, L2)

Cấu hình `rewrite` không đổi Data 07, vì tên đường của Data 07 lấy từ thẻ OSM nên đã đúng chính tả OSM. Vì vậy `gadm` và `all` cho cùng số trên Data 07.

| Hệ | `none`: trả lời / đúng / lỗi | `gadm` (= `all`) | Δ đúng | Δ lỗi | Số cụm đổi; p đảo dấu |
|---|---|---|---|---|---|
| GEOM | 217 / 212 / 5 | **229 / 226 / 3** | +14 | −2 | 7; 0,64 |
| **INDEX+GEOM** | 378 / 354 / 24 | **392 / 368 / 24** | **+14** | **0** | 5; 0,0625 |
| CONSENSUS | 275 / 267 / 8 | 274 / 268 / 6 | +1 | −2 | 5; 1,0 |
| CONSENSUS+POINT+HN-AXIS | 301 / 293 / 8 | 319 / 311 / 8 | +18 | 0 | 5; 0,25 |
| HN-OVERRIDE | 390 / 366 / 24 | 416 / 390 / 26 | +24 | +2 | 5; 0,0625 |
| VOTE-AXIS | 404 / 380 / 24 | 276 / 261 / 15 | −119 | −9 | 6; 1,0 |
| ABSTAIN (A2, không dùng hình học) | 260 / 236 / 24 | không đổi | 0 | 0 | — |

**Đọc bảng:**
1. **P-1 có tác dụng thật nhưng nhỏ.** INDEX+GEOM thêm 14 câu đúng, không thêm lỗi; độ phủ 0,630 → 0,653. GEOM bớt 2 lỗi.
   - Toàn bộ thay đổi nằm ở **5 cụm**. Với 5 cụm, kiểm định đảo dấu chính xác không thể cho p thấp hơn 2/32 = 0,0625. Vì vậy "không phân biệt được" ở đây là giới hạn của số cụm, không phải dấu hiệu hiệu ứng bằng 0.
2. **24 lỗi im lặng của chỉ mục không đổi.** P-1 chỉ thêm câu trả lời ở những dòng trước đây thiếu đa giác; nó không chạm vào các lỗi do chỉ mục chọn sai.
3. **VOTE-AXIS tụt độ phủ** (404 → 276).
   - Luật và tham số đóng băng không đổi (m = 1).
   - Nhưng khi chọn ngoài fold, có thêm hình học làm một số fold chọn **m = 2**, nghĩa là cần hai lớp đồng ý. Hệ từ chối 163 dòng `VOTE_TOO_FEW`.
   - Đây là hiệu ứng của mục tiêu chọn tham số (ít lỗi nhất với độ phủ ≥ 0,40), không phải luật kém đi. Hệ bớt được 9 lỗi.
4. HN-OVERRIDE thêm 24 câu đúng nhưng cũng thêm 2 lỗi.

## 3. Kết quả TB729 (tập phát triển, L2-TB, 188 dòng)

| Hệ | `none` | `gadm` | `rewrite` | `all` |
|---|---|---|---|---|
| GEOM | 27 / 25 / 2 | không đổi | 30 / 28 / 2 | 26 / 25 / 1 |
| INDEX+GEOM | 34 / 29 / 5 | không đổi | 36 / 31 / 5 | 33 / 29 / 4 |
| INDEX+GEOM+B1 | 48 / 43 / 5 | không đổi | **50 / 45 / 5** | 47 / 43 / 4 |
| VOTE-AXIS | 38 / 33 / 5 | không đổi | 40 / 35 / 5 | 37 / 33 / 4 |
| **VOTE-AXIS+B1** | 52 / 47 / 5 | không đổi | **54 / 49 / 5** | 51 / 47 / 4 |
| ABSTAIN | 10 / 7 / 3 | không đổi | không đổi | 9 / 7 / 2 |

Ghi chú: VOTE-AXIS+B1 ở `none` là 52/47/5, lệch 1 dòng so với 51/47/4 của báo cáo 52 (A16 dùng P2 phủ quyết 1 dòng; A17 không dùng P2).

**Đọc bảng:**
1. **Chuẩn hoá tên đường** thêm 2–3 câu đúng cho mọi hệ dùng hình học, không thêm lỗi.
2. **Lớp ngõ:** bỏ 1 lỗi (lỗi ngõ `p02_r01` của báo cáo 46) nhưng cũng bỏ 2 câu đúng. Lớp này được thiết kế sau khi đã đọc lỗi đó trên TB729, nên kết quả không dùng làm bằng chứng.
3. **P-1 không đổi TB729.**
4. **Hệ tốt nhất trên TB729: VOTE-AXIS+B1 với `rewrite`**, 54 trả lời / 49 đúng / 5 lỗi, độ phủ 0,287 so với 0,202 của VOTE-AXIS gốc. Gần như toàn bộ phần tăng là B1. **Đáp án của 14 dòng B1 đã được người kiểm mù ngày 08/11/2026: 14/14 ĐÚNG** (gói `data/interim/annotation/sprint04/tb729_b1_gold_check_20261108_v1/`, dựng bằng `scripts/96 --ids-file`), nên 14/14 câu đúng của B1 không phải do lỗi chép.

## 4. Kết luận

| Sửa | Đánh giá | Có giữ không |
|---|---|---|
| P-1 khôi phục GADM | Thêm 79 dòng có hình học trên Data 07; INDEX+GEOM +14 đúng, 0 lỗi mới; GEOM −2 lỗi | **Giữ** |
| P-2/P-3 chuẩn hoá tên đường | +2–3 đúng trên TB729, 0 lỗi; không ảnh hưởng Data 07 | **Giữ** (rủi ro thấp; không bao giờ đoán khi có nhiều biến thể) |
| P-5 lớp ngõ | Đổi 2 câu đúng lấy 1 lỗi bớt, trên tập phát triển | **Không làm mặc định** |
| B1 thôn | +14/14 trên TB729; đáp án 14/14 đã người kiểm | **Giữ** (vẫn là tập phát triển; cần tập ngoài có địa chỉ thôn để kết luận) |

Kết quả khớp với chẩn đoán của báo cáo 53. Sửa pipeline tăng độ phủ vài điểm phần trăm (Data 07 +2,3 điểm cho INDEX+GEOM; TB729 +8 điểm, chủ yếu nhờ B1), nhưng **không sửa được lỗi im lặng nào của chỉ mục**. Muốn sửa các lỗi đó cần dữ liệu vị trí cấp nhà (báo cáo 53, mục 6, D-1).

## 5. Bước tiếp theo đề xuất

1. ~~Chủ dự án kiểm mù 14 đáp án B1~~: **xong 08/11/2026, 14/14 đúng.**
2. Đóng băng **hệ A17** = INDEX+GEOM và VOTE-AXIS trên hình học P-1, có chuẩn hoá tên đường, cộng B1. Chấm A15 **một lần** cùng các hệ A14, sau khi kiểm xong 140 dòng A15 và các dòng mới mà hệ A17 trả lời.
3. Nhánh khác của **VOTE-AXIS**: khai báo mục tiêu chọn tham số theo độ phủ cố định, nếu muốn giữ độ phủ khi có thêm hình học.

## 6. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.102_run_t2_a17_pipeline_fixes --prepare
for c in none gadm rewrite all; do python -m scripts.102_run_t2_a17_pipeline_fixes --config $c; done
python -m scripts.102_run_t2_a17_pipeline_fixes --summarise --out-dir data/processed/evaluation/sprint04/t2_a17_pipeline_fixes_20261108_v1
python -m unittest tests.test_t2_a17_fixes -v
```

`--prepare` dựng `data/interim/osm/a17_street_names_v1/` (một lượt đọc file OSM, khoảng 1 phút) và `data/interim/osm/geo_reverse_s4_v4_a17/` (đa giác GADM, không phát hành lại). Hai thư mục này không bị ghi đè nếu đã có.
