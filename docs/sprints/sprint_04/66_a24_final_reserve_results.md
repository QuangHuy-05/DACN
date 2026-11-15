# 66. Gói A24: chấm một lần hệ T2 mới → cũ trên 74 trang dự trữ (VietinBank + Sacombank)

**Ngày chấm:** 12/11/2026, một lần, theo khai báo [65](65_a24_final_reserve_declaration.md) (gồm Sửa đổi 1, mục 7).

**Run chính thức:** `data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2/` (750 giây, mã thoát 0). Script `scripts/110_run_t2_a24_final_reserve.py` v1.2.

**Run `_v1` bị thay** (giữ nguyên thư mục, không xoá): CI cụm của tỷ lệ tập chứa đáp án (C2) vượt 1 (PRIMARY [1,029; 1,169]). Nguyên nhân là lỗi trong phần tính CI, không ở hệ (mục 6). Mọi bảng khác của `_v1` và `_v2` trùng từng byte.

**Nơi lưu dữ liệu:** bản chép và địa chỉ chỉ ở `data/interim/` và `data/raw/` (gitignored). `data/processed` chỉ chứa số đếm và mã phường. Báo cáo này không có địa chỉ.

## 1. Dữ liệu chấm

**Kiểm đầu vào trước khi chạy (12/11/2026):** SHA-256 của 6 file khớp với số đã ghi khi đóng băng:

| File | SHA-256 |
|---|---|
| `transcription.csv` | `3c9541fc…191f` |
| `candidates.csv` | `5a161c65…8190` |
| `frozen_outcomes_without_gold.json` | `240fb1ff…396e` |
| `check_rows.csv` | `d4094451…8720` |
| `gold_check_v1/review.html` | `05b513da…284e` |
| `bank3_gold_check_result.csv` | `122107e0…e4e9` |

Script tính lại câu trả lời của 4 hệ trên 972 dòng và dừng nếu khác bản đóng băng. Bước này qua ở cả hai run.

**Nguồn:** 972 dòng thô, chép bằng đọc ảnh từ toàn bộ 74 trang chưa vào mẫu A19 (46 trang VietinBank = 693 dòng; 28 trang Sacombank = 279 dòng).

**Kiểm mù đáp án:** 600 dòng (580 dòng có câu trả lời đơn hoặc tập của ít nhất một hệ khai báo + 20 dòng ngẫu nhiên, seed 20261110). Kết quả **600/600 ĐÚNG**.
- **Cách kiểm khác A15 và A19.** Chủ dự án kiểm sơ bộ gói kiểm mù, rồi xác nhận toàn bộ đúng và nhờ agent điền file kết quả. Mỗi dòng có ghi chú nói rõ điều đó. A15 (152/152) và A19 (266/266) được tick từng dòng.
- Không có dòng SAI, KHÔNG RÕ. Không có file `transcription_corrections.csv`; manifest ghi `corrections_file: null`.

**Lọc theo luật của A19** (`tables/a24_gold_and_filters.csv`):
- Đáp án giải được 931 dòng. Bị loại: 28 dòng phường cũ không có trong bảng (`GOLD_NOT_IN_TABLE`), 10 dòng không ghi phường (`GOLD_NO_WARD`), 3 dòng không tách được (`GOLD_NOT_PARSED`).
- Bỏ 42 dòng đổi số nhà hoặc tên đường (`ADDRESS_CHANGED`).
- Bỏ 1 dòng không có phường mới (`NO_NEW_WARD`), 1 dòng phường mới không khớp (`NEW_WARD_INCONSISTENT`), 1 dòng phường mới chỉ có một phường cũ (`SINGLE_CANDIDATE`).
- Bỏ 3 dòng trùng địa điểm với A15, TB729 hoặc A19 (`OVERLAP_USED_SET`).
- Còn 883 dòng (`MAIN`); giữ một dòng mỗi địa điểm: **bộ chính 875 dòng ở 533 phường mới (cụm)**.
- Theo nguồn: VietinBank 642, Sacombank 233.
- Bộ chính lớn gấp 1,6 lần A19 (536 dòng / 365 cụm, báo cáo 58).

## 2. Tiêu chí khai báo (hệ chính PRIMARY, L2-TB, bộ chính 875 dòng)

| Mã | Đạt khi | Kết quả | Kết luận |
|---|---|---|---|
| C1 | Cận dưới CI cụm của độ chính xác câu đơn ≥ 0,80 | 292 / 264 / 28: **0,904 [0,869; 0,936]** | **ĐẠT** |
| C2 | Tập ≥ 2 phường chứa đáp án ≥ 0,95 và cận dưới CI ≥ 0,90 | 175/181 = **0,967 [0,938; 0,990]** | **ĐẠT** |
| C3 | Độ phủ thông tin ≥ 0,45 | (292 + 181 + 25) / 875 = **0,569** | **ĐẠT** |
| C3-S1 | Mô tả (Sửa đổi 1): độ phủ khi không tính tập 1 phường | 0,541; tập 1 phường 25 dòng, 23 chứa đáp án | Chỉ mô tả |
| C4 | So với REF-A18: dòng có thông tin tăng (đổi dấu theo cụm, p < 0,05) và Δ lỗi ≤ 10% Δ đúng | Δ dòng có thông tin **+128** (p < 0,0001); Δ đúng +48, Δ lỗi +4 ≤ 4,8 | **ĐẠT** |
| C5 | ≥ 150 câu đơn | 292 | **ĐẠT** (C1, C4 không gắn `UNDERPOWERED`) |

**Kết luận: đạt cả năm tiêu chí khai báo.**

**Ghi chú:**
- p hiển thị là 0,0000 trong `a24_compare.csv`. Hàm `cluster_sign_flip` dùng 100.000 lần lấy mẫu có hiệu chỉnh +1, nên p thật < 0,0001.
- C4 sát ngưỡng ở vế lỗi: Δ lỗi +4 so với giới hạn 4,8. Riêng Δ lỗi không có ý nghĩa thống kê (p = 0,34).
- CI cụm theo mã phường mới, B = 10.000, seed 20261014.

## 3. Bốn hệ khai báo (L2-TB, bộ chính 875 dòng, 533 cụm)

| Hệ | Đơn: trả lời / đúng / lỗi | Độ chính xác [CI cụm] | Tập ≥ 2: dòng / chứa đáp án [CI] (cỡ TB) | Tập 1 phường: dòng / chứa | Độ phủ thông tin | C3-S1 |
|---|---|---|---|---|---|---|
| **PRIMARY** (v6) | **292 / 264 / 28** | 0,904 [0,869; 0,936] | 181 / 175 = 0,967 [0,938; 0,990] (2,30) | 25 / 23 | **0,569** | 0,541 |
| REF-A18 (v4) | 240 / 216 / 24 | 0,900 [0,859; 0,937] | 130 / 129 = 0,992 [0,974; 1,000] (2,29) | 0 / 0 | 0,423 | 0,423 |
| REF-A21 (v4) | 250 / 224 / 26 | 0,896 [0,855; 0,933] | 136 / 131 = 0,963 [0,927; 0,992] (2,24) | 20 / 18 | 0,464 | 0,441 |
| SAFE (v6 + X2b) | 282 / 256 / 26 | 0,908 [0,872; 0,940] | 181 / 175 = 0,967 [0,938; 0,990] (2,30) | 25 / 23 | 0,558 | 0,529 |

Cả bốn hệ đủ mẫu (`ADEQUATE`, ≥ 150 câu đơn). L1-TB cho gần như cùng số, ví dụ PRIMARY 297 / 269 / 28 (`a24_subsets.csv`).

## 4. So PRIMARY với từng hệ đối chiếu (ghép cặp, đổi dấu theo cụm)

| So với | Δ dòng có thông tin (p) | Δ câu đơn (p) | Δ đúng (p) | Δ lỗi (p) |
|---|---|---|---|---|
| REF-A18 | +128 (< 0,0001) | +52 (< 0,0001) | +48 (< 0,0001) | +4 (0,34) |
| REF-A21 | +92 (< 0,0001) | +42 (< 0,0001) | +40 (< 0,0001) | +2 (0,73) |
| SAFE | +10 (0,008) | +10 (0,008) | +8 (0,031) | +2 (0,50) |

**Đọc:**
- **v6 so với v4 (PRIMARY so với REF-A21, cùng luật):** +40 câu đúng, +2 lỗi, độ phủ thông tin 0,464 → 0,569. Đây là phần đóng góp của đa giác cũ X6 (báo cáo 63, 64).
- **SAFE so với PRIMARY:** chặn chỉ mục ≤ 1 điểm bớt 2 lỗi nhưng mất 8 câu đúng. Lặp lại kết luận của X2 trên tập phát triển (báo cáo 62).

## 5. Tách nhỏ (PRIMARY, chỉ mô tả)

**Theo nguồn:**

| Nguồn | Dòng / cụm | Đơn | Độ chính xác [CI] | Tập ≥ 2 | Độ phủ thông tin |
|---|---|---|---|---|---|
| VietinBank | 642 / 433 | 211 / 189 / 22 | 0,896 [0,853; 0,935] | 123 / 118 | 0,544 |
| Sacombank | 233 / 187 | 81 / 75 / 6 | 0,926 [0,862; 0,976] | 58 / 57 | 0,640 |

Sacombank `UNDERPOWERED` (81 < 150).

**Theo tỉnh có ≥ 30 dòng** (mọi tỉnh đều `UNDERPOWERED`):

| Tỉnh | Dòng / cụm | Đơn | Độ chính xác [CI] | Tập ≥ 2 | Độ phủ thông tin |
|---|---|---|---|---|---|
| TP.HCM | 196 / 91 | 91 / 79 / 12 | 0,868 [0,792; 0,934] | 61 / 60 | 0,806 |
| Hà Nội | 120 / 47 | 55 / 46 / 9 | 0,836 [0,717; 0,922] | 23 / 22 | 0,658 |
| Bắc Ninh | 40 / 23 | 17 / 15 / 2 | 0,882 | 3 / 2 | 0,500 |
| Quảng Ninh | 39 / 21 | 10 / 10 / 0 | 1,000 | 8 / 8 | 0,487 |
| Đà Nẵng | 32 / 17 | 11 / 9 / 2 | 0,818 | 14 / 14 | 0,844 |
| Nghệ An | 32 / 21 | 5 / 5 / 0 | 1,000 | 4 / 4 | 0,281 |
| Phú Thọ | 32 / 19 | 3 / 3 / 0 | 1,000 | 10 / 10 | 0,406 |

- TP.HCM và Hà Nội chiếm 316/875 dòng nhưng 21/28 lỗi đơn.
- Tỉnh ngoài hai thành phố có ít câu đơn, độ phủ thấp (Nghệ An 0,28; Phú Thọ 0,41).

**Theo lớp trả lời** (`a24_by_source.csv`, tính trên bộ chính):

| Lớp | PRIMARY | REF-A18 |
|---|---|---|
| STREET (VOTE-AXIS) | 263 / 240 / 23 | 219 / 199 / 20 |
| B1-BLOCK / B1 | 9 / 7 / 2 | 21 / 17 / 4 |
| PLACE (X1) | 20 / 17 / 3 | — |
| Tập theo đường (X3b; REF-A18: tập A18), mọi cỡ | 198 / 191 | 130 / 129 |
| Tập theo đối tượng có tên | 8 / 7 | — |

Hai dòng tập cuối gộp cả tập 1 phường: 198 + 8 = 181 tập ≥ 2 + 25 tập 1 phường.

**Độ phủ đa giác** (`a24_wards_v6.csv`, `a24_wards_v4.csv`; 579 phường mới có trong 972 dòng thô):
- Phường dùng được (`QUALIFIED` + `QUALIFIED_COMPLEMENT`): v6 505, v4 415.
- Phường bị chặn vì thiếu đa giác cũ (`INCOMPLETE_OLD_POLYGONS`): v6 43, v4 130.
- Phường ứng viên có đa giác: v6 2.208 / 2.349, v4 1.863 / 2.349.

## 6. Sự cố kỹ thuật và cách xử lý

- **Triệu chứng (`_v1`):** `set_hit_ci_low` = 1,029 và `set_hit_ci_high` = 1,169 cho PRIMARY; REF-A21 cũng vượt 1. Ước tính điểm 175/181 = 0,967 đúng.
- **Nguyên nhân:** khi dựng đơn vị bootstrap cho C2, mẫu số là tập ≥ 2 phường nhưng tử số lấy `set_hit` của mọi dòng, gồm cả 23 tập 1 phường chứa đáp án. Tâm của CI sai là (175 + 23) / 181 = 1,094.
- **Sửa (v1.2):** tách hàm `multi_set_ci_units`, chỉ tính câu trúng của tập ≥ 2 phường ở cả tử và mẫu. Thêm test `TestT2A24SetHitCiUnits`.
- **Phạm vi:** chỉ đổi 2 cột CI của C2 trong `a24_main.csv`, `a24_subsets.csv`, `a24_criteria.csv`; `metrics.json` và `run_manifest.json` khác theo (CI, thời gian chạy, phiên bản, mã băm script). Hệ, tham số, câu trả lời đóng băng và đáp án không đổi. Các bảng `a24_compare`, `a24_by_source`, `a24_gold_and_filters`, `a24_wards_v6`, `a24_wards_v4` trùng từng byte giữa `_v1` và `_v2`. Trong `source_sha256` của hai manifest, chỉ mã băm script 110 khác (v1.1 `fa9abfd8…40b7`, v1.2 `1d5cc92f…c789`).
- **Kết luận C2 không đổi** (ĐẠT ở cả hai run), nhưng ở `_v1` kết luận dựa trên một cận dưới vô nghĩa (1,029). Khai báo 65 mục 3 đã định nghĩa C2 trên tập ≥ 2 phường, nên chỉ có một cách sửa đúng. Ghi lệch này được ghi thành Sửa đổi 2 ở báo cáo 65, mục 8.
- Lỗi không có ở chỗ khác: script 104 dùng cùng điều kiện `set_size > 0` cho tử và mẫu, nhất quán với ước tính điểm của nó; script 103, 108, 109 không tính CI cho tập. Không số nào đã báo cáo trước đây bị sai vì lỗi này.

**Một điểm Sửa đổi 1 không nói rõ:** C4 có tính tập 1 phường không. Mã tính vào (dòng có thông tin = đơn hoặc tập bất kỳ cỡ). Nếu bỏ tập 1 phường, Δ dòng có thông tin so với REF-A18 còn +103 (473 so với 370; REF-A18 không có tập 1 phường). Chưa tính p cho trường hợp này; kết luận C4 theo con số khai báo.

## 7. So mô tả với tập phát triển và A19

| | Đơn: trả lời / đúng / lỗi | Độ chính xác | Độ phủ thông tin |
|---|---|---|---|
| Tập phát triển gộp, v6, ngoài fold (báo cáo 64) | 392 / 362 / 30 | 0,923 | 0,563; cộng X3b 0,589 |
| **A24, PRIMARY** | 292 / 264 / 28 | 0,904 | 0,569 (gồm X3b) |
| A19, VOTE-AXIS+B1 A18 `full` (báo cáo 58) | 138 / 127 / 11 | 0,920 | 0,401 |
| **A24, REF-A18** (cùng hệ A19) | 240 / 216 / 24 | 0,900 | 0,423 |

- Độ chính xác câu đơn trên A24 thấp hơn tập phát triển khoảng 0,02, nằm trong CI của A24. Độ phủ thông tin 0,569 so với 0,589 ở tập phát triển (cùng có X3b).
- REF-A18 trên A24 gần A19 (0,900 so với 0,920; độ phủ 0,423 so với 0,401). Hệ đã chấm ở A19 cho kết quả tương tự trên phần dự trữ của cùng nguồn.
- So sánh này không có kiểm định khai báo trước.

## 8. Giới hạn

1. **Cùng nguồn với A19.** Cùng hai phụ lục ngân hàng. Đây là kiểm tra trên phần giữ lại, không phải nguồn độc lập.
2. **Hệ được lắp sau nhiều vòng phát triển** (A20–A23) trên TB729 + A15 + A19. Chỉ A24 là kiểm tra ngoài cho hệ này. Số trên tập phát triển có thiên lệch lạc quan chưa đo.
3. **Kiểm mù là xác nhận sơ bộ.** Chủ dự án kiểm sơ bộ rồi xác nhận toàn bộ 600 dòng đúng; không tick từng dòng như A15, A19. Nếu có dòng chép sai chưa phát hiện, đáp án của dòng đó sai theo.
4. **Bảng sáp nhập X6** chép từ nguồn tóm tắt và toàn văn trên báo pháp luật, chưa đối chiếu Công báo.
5. **Quần thể lệch đô thị:** chi nhánh ngân hàng, TP.HCM và Hà Nội chiếm 36% bộ chính. Địa chỉ thôn, ấp nông thôn gần như chưa được đánh giá.
6. **Bộ lọc `ADDRESS_CHANGED`** bỏ 42 dòng đổi số nhà hoặc tên đường; hệ chưa được chấm trên loại địa chỉ này.
7. **C4 sát ngưỡng ở vế lỗi** (+4 so với giới hạn 4,8).
8. Tập 1 phường đúng 23/25 (0,92) được tính vào C3 theo Sửa đổi 1, không tính vào C1.

## 9. Kết luận

1. **Hệ PRIMARY (VOTE-AXIS + B1-BLOCK + vị trí X1 + tập X3b, đa giác v6) đạt cả năm tiêu chí khai báo** trên 875 dòng / 533 cụm của tập dự trữ, với đáp án qua kiểm mù sơ bộ (chủ dự án xác nhận toàn bộ, không tick từng dòng): độ chính xác câu đơn 0,904 [0,869; 0,936], tập ≥ 2 phường chứa đáp án 0,967 [0,938; 0,990], độ phủ thông tin 0,569, hơn hệ A18 128 dòng có thông tin với +4 lỗi.
2. **Tiêu chí độ phủ thông tin (≥ 0,45) đạt trên phần giữ lại cùng nguồn với A19.** Ở A19, hệ A18 trượt tiêu chí này (0,401, báo cáo 58). C3 là ước tính điểm, không có CI.
3. Phần tăng chủ yếu đến từ đa giác cũ v6 (so với REF-A21: +40 đúng, +2 lỗi).
4. Kết luận chỉ áp cho quần thể địa chỉ chi nhánh ngân hàng, chủ yếu đô thị, cùng nguồn với A19.
5. **Tập dự trữ nay đã dùng.** Từ nay A24 là tập phát triển. Hệ mới cần tập kiểm tra ngoài khác, nên có địa chỉ nông thôn.

## 10. Tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.110_run_t2_a24_final_reserve --out-dir data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2
```

**Điều kiện:**
- Cần `data/interim/annotation/sprint04/bank3_reserve_s4_v1/` với `candidates.csv`, `check_rows.csv`, `frozen_outcomes_without_gold.json` và `bank3_gold_check_result.csv` (SHA-256 ở mục 1).
- Cần dump tập phát triển `data/interim/evaluation/a21_dev_pooled_20261110/` (gồm `places.pkl`), `a23_x6b_v6_20261110/`, đa giác `data/interim/osm/geo_reverse_s4_v6_x6b/`.
- Script từ chối ghi đè thư mục kết quả đã có.

**SHA-256 đầu ra `_v2`** (đủ trong `run_manifest.json`):
- `metrics.json`: `c8d420fb…bb36`;
- `tables/a24_criteria.csv`: `1bc1df0c…34cb`;
- `tables/a24_main.csv`: `057f0322…8407`;
- `scripts/110_run_t2_a24_final_reserve.py` v1.2: `1d5cc92f…c789`.
