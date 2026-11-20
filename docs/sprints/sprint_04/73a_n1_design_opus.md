# 73a. Thiết kế N1 cho T2 mới → cũ: điểm rủi ro hiệu chỉnh và tập conformal (phiên Opus)

**Ngày:** 15/11/2026. **Đề bài:** [73p](prompts/73p_brief_n1_calibrated_risk.md). **Vai:** Opus (Claude Opus 5.5, high), viết độc lập; không đọc `73b`.
**Tính chất:** chỉ thiết kế. Không chạy mã, không đọc `data/raw`, `data/interim`, gold.

**Mức kiểm:**
- [R-xx]: số của báo cáo xx trong `docs/sprints/sprint_04/`.
- ĐÃ KIỂM (mã): phiên này đã mở file mã trong repo.
- ĐÃ KIỂM (bài): đã mở bản ghi bài (tên, tác giả, năm, mã) qua academic-search ngày 15/11/2026. Nội dung dùng chỉ lấy từ tóm tắt bài, trừ chỗ ghi SUY LUẬN.
- SUY LUẬN: nhận định hoặc ước lượng của phiên này, chưa đo.

Ký hiệu: đơn = trả lời / đúng / lỗi. `C` = tập ứng viên của dòng. "Tập-1" = tập X3b chỉ còn một phường.

---

## 1. Tóm tắt

1. **Mô hình:** logit có điều kiện theo dòng (softmax trên `C`), 8 hệ số không âm, phạt L2 cố định, viết bằng `numpy`. Thêm một nhiệt độ T. Không chọn đặc trưng theo dữ liệu.
2. **Đặc trưng:** chỉ ở mức ứng viên. Độ tin của dòng (có hình học hay không) đi vào qua tương tác, vì đặc trưng mức dòng bị triệt tiêu trong softmax.
3. **Quyết định:** đơn nếu `p_top ≥ t`. Không thì tập LAC `{k : p_k ≥ λ}`, ép cỡ ≥ 2, chỉ phát khi `2 ≤ |S| ≤ min(3, |C| − 1)`. Còn lại từ chối. **Không còn tập-1.**
4. **Giao thức:** fold ngoài K = 5 theo cụm. Trong mỗi fold ngoài, cross-fit 4 fold trong. Xác suất của fold ngoài = trung bình logit của 4 mô hình trong. Chọn T, t, λ trên xác suất ngoài fold trong.
5. **Phát hiện cấu trúc 1 (quan trọng nhất):** so với PRIMARY, N1 được cộng không công khoảng 45–50 câu đơn đúng chỉ vì tập-1 của PRIMARY (A24: 25 dòng, 23 đúng [R-66]) không được tính là câu đơn. Tiêu chí (a) của 69 vì vậy đạt mà không cần học gì. Phải so với **PRIMARY+S1** (tập-1 tính là đơn).
6. **Phát hiện cấu trúc 2:** PRIMARY chạy dưới mức rủi ro 0,10 (gộp khoảng 0,085, SUY LUẬN từ [R-64, R-66]). So "ở rủi ro ≤ 0,10" cho N1 tiêu thêm khoảng 10 lỗi dư địa. Phải so **ở cùng rủi ro**.
7. **Phát hiện cấu trúc 3:** tiêu chí (b) so thống kê tập giữa hai quần thể dòng khác nhau. N1 rút các dòng dễ khỏi tập, phần còn lại khó hơn. Phải so trên **tập dòng cố định**.
8. **Dự báo (SUY LUẬN):** so PRIMARY+S1 ở cùng rủi ro, Δ câu đúng đơn từ 0 đến +20, trung vị khoảng +8. Xác suất đạt tiêu chí (a) đã sửa khoảng 25%. Tập và hiệu chỉnh nhiều khả năng đạt. N1 nhiều khả năng cho **xác suất có hiệu chỉnh và tập gọn hơn**, không cho nhiều câu đơn mới.
9. **Cổng khả thi:** 6 cổng (mục 8). Cổng quyết định là G3: trong tập của PRIMARY có nhóm ≥ 30 dòng đạt top-1 ≥ 0,90 không. Không có thì bỏ nhánh "đơn mới", chỉ làm tập + hiệu chỉnh (khoảng 1 ngày).

---

## 2. Điểm xuất phát và giới hạn cấu trúc

### 2.1 Số dùng trong thiết kế

| Mục | Tập phát triển gộp cũ (1.055 dòng, 511 cụm) | A24 (875 dòng, 533 cụm) |
|---|---|---|
| Đơn | 392 / 362 / 30 [R-64] | 292 / 264 / 28 [R-66] |
| Rủi ro đơn | 30/392 = 0,077 [R-64] | 28/292 = 0,096 [R-66] |
| Tập ≥ 2 (chứa đáp án) | 202 (200) [R-64] | 181 (175), cỡ TB 2,30 [R-66] |
| Tập-1 (chứa đáp án) | v4: 28 (25) [R-62]; v6 chưa báo | 25 (23) [R-66] |
| Độ phủ thông tin | 0,563; cộng X3b 0,589 [R-64] | 0,569 [R-66] |

Số dòng mỗi cụm: 1.055/511 = 2,06 và 875/533 = 1,64 [R-64, R-66]. Cụm nhỏ. Phụ thuộc trong cụm yếu hơn ở Data 07 (một cụm chiếm 58% [R-53, qua R-67b]). SUY LUẬN.

### 2.2 N1 có thể thêm câu đúng ở đâu

N1 không thêm bằng chứng. Nó chỉ cân lại bằng chứng đã có. Có ba nguồn:

| Nguồn | Dư địa | Giới hạn đã đo |
|---|---|---|
| (A) Dòng đang nhận tập → câu đơn | 383 tập ≥ 2 gộp hai bộ [R-64, R-66] | Top-1 theo độ dài 0,60, theo phường chính 0,58 [R-62]. Phường có đoạn dài nhất đúng 0,53 ở dòng `MULTI` [R-60]. Chỉ 43/91 dòng `MULTI` có ≥ 1 điểm, 15/91 có ≥ 2 điểm cùng chẵn/lẻ [R-60]. |
| (B) Bớt lỗi trong câu đơn hiện có → giải phóng rủi ro | 58 lỗi gộp [R-64, R-66] | Chỉ mục không hình học 27/31 so với 93/95 [R-60]; PLACE `quarter`/`suburb`/`residential` 5 lỗi [R-62]; B1 trên tên dự án 14/20 [R-59]; 7/8 lỗi mới của X6 ở đa giác khớp tên [R-63, qua R-69]. Lọc cứng thì mất nhiều câu đúng [R-62, R-64]. |
| (C) Dòng từ chối không có tập → câu đơn | Lớn về số dòng | Chỉ còn tiên nghiệm phường chính: đúng 39/63 ở dòng thôn/ấp [R-60]; DEFAULT-MAIN 0,351–0,485 [R-58]. Không đủ cho độ chính xác 0,90. |

**Giới hạn của (A):** X3b đã biến dòng có tỷ lệ độ dài trội (các phường khác < τ = 0,15) thành tập-1. Tập-1 chỉ đúng 0,82–0,89 [R-62]. Nghĩa là **tỷ lệ độ dài một mình, ở vùng trội nhất, vẫn dưới 0,90**. Câu đơn mới từ (A) cần tín hiệu khác: chỉ mục, điểm cùng chẵn/lẻ, tên. Các tín hiệu đó có ở chưa tới một nửa dòng `MULTI` [R-60]. SUY LUẬN.

**Giới hạn của (C):** gần như bằng 0. SUY LUẬN.

**Kết luận:** dư địa thật của N1 là (B) rồi tiêu phần rủi ro giải phóng vào (A). Đó là phân bổ lại, không phải bằng chứng mới. Khớp với kết luận "độ phủ bị giới hạn bởi bằng chứng" [R-62].

### 2.3 Ba bẫy so sánh

**Bẫy 1: tập-1.** PRIMARY tính tập-1 vào độ phủ thông tin, không vào câu đơn [R-62, R-66 Sửa đổi 1]. N1 không có tập-1: dòng đó thành câu đơn hoặc tập ≥ 2. Nếu N1 chỉ đổi tập-1 thành câu đơn, A24 cho thêm 23 đúng / 2 lỗi [R-66]. Cộng phần tương ứng của tập phát triển (v4: 25/3 [R-62]), Δ câu đúng khoảng +48 mà không học gì. SUY LUẬN.
→ **Hệ đối chiếu phải là PRIMARY+S1.** Trên A24: (264 + 23) / (292 + 25) = 287/317, lỗi 30, rủi ro 0,095 [tính từ R-66].

**Bẫy 2: dư địa rủi ro.** Gộp hai bộ: 684 câu đơn, 58 lỗi, rủi ro 0,085 [cộng R-64, R-66; số ngoài fold trên tập gộp mới sẽ khác]. Ở mức 0,10 còn dư 0,10 × 684 − 58 ≈ 10 lỗi. Tiêu dư địa với độ chính xác biên 0,5 cho +10 đúng mà không học gì. SUY LUẬN.
→ **So ở cùng rủi ro** với PRIMARY+S1 trên cùng dòng, cùng fold.

**Bẫy 3: thành phần quần thể.** N1 rút dòng tập dễ thành câu đơn. Tập còn lại khó hơn, nên tỷ lệ chứa đáp án giảm và cỡ có thể tăng dù N1 tốt hơn. SUY LUẬN.
→ **So trên tập dòng cố định** (dòng PRIMARY đang trả tập).

---

## 3. Mô hình

### 3.1 Lựa chọn

| Mô hình | Ưu | Nhược | Quyết định |
|---|---|---|---|
| **M1. Logit có điều kiện theo dòng, hệ số không âm** | Đúng cấu trúc bài toán: chọn một trong `C`, `|C|` thay đổi (trung vị 4 ở A15, 10 ở Data 07 [R-55, R-09]). Xác suất tự cộng bằng 1 trên `C`. Ít tham số. Ràng buộc dấu chống lật dấu ở tín hiệu hiếm. | Đặc trưng mức dòng bị triệt tiêu; phải dùng tương tác. | **Chính** |
| M0. Hiệu chỉnh hệ luật theo loại câu trả lời (gom theo nguồn: STREET có/không hình học, PLACE, B1-BLOCK, tập) | Không học trọng số; là chuẩn "hiệu chỉnh không thêm gì". Binning có hiệu chỉnh đo được [Gupta 2020]. | Không tạo câu đơn mới. | **Đối chứng bắt buộc** |
| Đẳng trương trên một điểm số | Không giả định dạng | Cần nhiều dữ liệu; với ~60 lỗi, bậc thang thô [Kumar 2019, Niculescu-Mizil 2005]. Không xử lý `|C|` thay đổi. | Chỉ dùng để vẽ đường tin cậy |
| Logistic nhị phân "câu trả lời của luật có đúng không" | Đơn giản | Không cho xác suất từng ứng viên, nên không dựng được tập. | Không dùng |

Cơ sở logit có điều kiện: mô hình lựa chọn rời rạc, utility tuyến tính, xác suất là softmax trên tập lựa chọn của từng quan sát [Train 2001]. Ở đây "tập lựa chọn" = `C` của dòng.

### 3.2 Đặc trưng (khai báo trước, không đổi sau khi xem kết quả)

Ký hiệu: dòng `i`, ứng viên `k ∈ C_i`. `M_i = 1` nếu hình học đo được (`geometry_measurable` ở dải 50 m; ĐÃ KIỂM (mã) `t2_geo_combo.py`). Mọi tham số lớp **cố định** (dải 50 m, độ dài tối thiểu 30 m, như `SET_BUFFER`, `SET_MIN_LEN` của script 108), không lấy tham số đã chọn ngoài fold.

| # | Đặc trưng `x_ik` | Nguồn trong dump (ĐÃ KIỂM (mã)) | Dấu | Lý do |
|---|---|---|---|---|
| x1 | `share_ik · M_i`: tỷ lệ độ dài đường trong `k` trên tổng các phường chạm | `L.ge.lengths[50]` | ≥ 0 | X3, X4 [R-62] |
| x2 | `touched_ik · M_i`: độ dài ≥ 30 m | `touched_keys` | ≥ 0 | Tập chạm chứa đáp án 200/202 [R-64] |
| x3 | `log1p(support_ik) · M_i`: số điểm chỉ mục khi có hình học | `L.ev.support[k]` | ≥ 0 | 93/95 [R-60] |
| x4 | `log1p(support_ik) · (1 − M_i)`: chỉ mục khi không có hình học | như trên | ≥ 0 | 27/31 [R-60]; hệ số riêng thay cho chặn cứng X2 |
| x5 | `main_ik`: `k` là phường cũ chính | `default_key` | ≥ 0 | 39/63 ở thôn/ấp [R-60] |
| x6 | `name_ik`: tên `k` trong chuỗi, không sau dấu hiệu dự án | `b1_block` | ≥ 0 | 16/16 [R-59] |
| x7 | `name_proj_ik`: tên `k` chỉ khớp sau dấu hiệu dự án | `b1` trừ `b1_block` | ≥ 0 | 14/20 [R-59]; hệ số riêng thay cho chặn cứng |
| x8 | `place_ik`: đối tượng có tên định vị trong `k` (SINGLE = 1; SET = 1/|S|) | `r["place"]`, `place_kinds` | ≥ 0 | 45/50 [R-62] |

**8 hệ số.** Mở rộng khai báo trước, chỉ chạy nếu cổng tương ứng qua, mỗi mở rộng so một lần với M1:
- **M1+F** (x9 = `place_ik` khi loại là `quarter`, `suburb`, `landuse=residential`; khi đó x8 = 0). Lý do: 5/5 lỗi PLACE ở các loại này [R-62].
- **M1+P** (x10 = `share_ik · M_i · namematch_k`, dấu ≤ 0). Cần bước trích nguồn gốc đa giác từ v6 (đề bài mục 2). Lý do: [R-63, qua R-69].
- **M1+H** (x11 = điểm địa chỉ cùng chẵn/lẻ gần nhất nằm trong `k`, từ `L.pe`). Lý do: 15/91 dòng có ≥ 2 điểm [R-60].

**Không dùng:** AT_RISK làm đặc trưng chính (443/963 đa giác có cờ, quá thô [R-64]); có thể thay bằng x10. Không dùng mã tỉnh, mã nguồn dữ liệu (không chuyển giao sang tập nông thôn).

**Thiếu khác 0:** ứng viên không có đa giác thì `share`, `touched` không đo được. Khi một ứng viên thiếu đa giác, cổng chất lượng đã đặt `M_i = 0` cho cả dòng (`WARD_INCOMPLETE_OLD_POLYGONS`, ĐÃ KIỂM (mã) script 108 hàm `x5`). Như vậy x1, x2 không bao giờ đọc "0" thay cho "thiếu". Implementer phải kiểm điều này trên dump.

### 3.3 Bao nhiêu đặc trưng là an toàn

- Dữ liệu: khoảng 1.930 dòng, 58 lỗi đơn của PRIMARY [R-64, R-66]. Dòng có ít nhất một tín hiệu ngoài x5: chưa đếm (cổng G1).
- Với logit có điều kiện, mỗi dòng đóng góp một "lựa chọn". 8 hệ số trên khoảng 1.000 dòng có tín hiệu là tỷ lệ > 100 dòng mỗi hệ số. Phương sai ước lượng không phải vấn đề chính. SUY LUẬN.
- Vấn đề chính là **hệ số của tín hiệu hiếm** (x7: 20 dòng [R-59]; x9: khoảng 10 dòng [R-62]). Ràng buộc dấu và phạt L2 giữ chúng không lật dấu. Không thêm đặc trưng nào có < 15 dòng khác 0.
- Vấn đề thứ hai là **tập phát triển đã dùng nhiều lần** (A20–A23 chọn trên TB729 + A15 + A19 [R-73p]). Danh sách đặc trưng ở 3.2 đã được viết sau khi đọc các báo cáo lỗi. Thiên lệch này không đo được trên tập phát triển; chỉ C1 đo được.
- **Trần:** ≤ 8 hệ số cho M1, ≤ 11 cho mở rộng lớn nhất. Không có vòng chọn đặc trưng.

### 3.4 Ước lượng bằng `numpy`

- Mảng đệm: `X` cỡ `(n, Kmax, d)`, mặt nạ `mask` cỡ `(n, Kmax)`, chỉ số đáp án `y` cỡ `(n,)`. Ứng viên đệm có utility `−inf`.
- Utility `u_ik = β · x_ik`. `p_ik = softmax_k(u_ik / T)` trên ứng viên thật.
- Hàm mục tiêu: `−Σ_i log p_i,y_i + (ρ/2)‖β‖²`, với ρ = 1 cố định (đặc trưng không chuẩn hoá để giữ nghĩa của dấu).
- Gradient: `−Σ_i (x_i,y_i − Σ_k p_ik x_ik) + ρβ`. Hessian: `Σ_i Cov_p(x_i) + ρI`. Lồi.
- Ràng buộc dấu: Newton chiếu. Mỗi vòng: tập biến tự do = `{j : β_j > 0}` ∪ `{j : β_j = 0 và gradient < 0}`; bước Newton trên biến tự do; chiếu `β_j ← max(β_j, 0)` (x10: `min(β_j, 0)`); tìm bước lùi theo hàm mục tiêu. Dừng khi chuẩn gradient chiếu < 1e-6 hoặc 100 vòng.
- Nhiệt độ T: lưới `{0,5; 0,6; …; 3,0}`, chọn T nhỏ nhất NLL trên xác suất ngoài fold trong (mục 5). β cố định khi chọn T.
- Dòng bị loại khỏi huấn luyện: `|C| = 1`, đáp án không thuộc `C` (đã lọc ở bộ chính [R-66]).
- Test tổng hợp (Codex): (1) khôi phục β trên dữ liệu sinh từ logit có điều kiện; (2) β_j = 0 khi đặc trưng vô ích và có ràng buộc dấu; (3) khôi phục T đã biết; (4) tập LAC trên dữ liệu trao đổi được có độ phủ ≈ 1 − α; (5) không cụm nào bị chia giữa hai fold.

---

## 4. Hiệu chỉnh: đo và kiểm khi dữ liệu theo cụm

- **Biến được hiệu chỉnh:** `p_top` của mỗi dòng có `|C| ≥ 2` (kể cả dòng từ chối). Thêm một lần đo cho mọi cặp (dòng, ứng viên) để kiểm xác suất của tập.
- **Nhóm:** 5 nhóm **cùng số dòng** theo `p_top` ngoài fold. Nhóm cùng số dòng ít thiên lệch hơn nhóm cùng độ rộng [Roelofs 2020].
- **Ước lượng:** `ECE = Σ_b (n_b/n) |acc_b − conf_b|`, kèm bản trừ thiên lệch kiểu Brocker / Ferro–Fricker mà Roelofs khuyên [Roelofs 2020]. Hiệu chỉnh của phép co giãn (Platt, nhiệt độ) có thể kém hơn báo cáo và khó đo [Kumar 2019]; vì vậy đo bằng binning, không tin vào đường cong của mô hình.
- **Cụm:** CI của từng `acc_b − conf_b` và của ECE bằng bootstrap theo cụm (mã phường mới), B = 10.000, seed 20261014 như các gói trước [R-66]. Cụm nhỏ (trung bình < 2,1 dòng [R-64, R-66]) nên hệ số thiết kế gần 1. SUY LUẬN.
- **Độ nhạy:** với khoảng 390 dòng mỗi nhóm, sai số chuẩn của `acc_b` ở 0,7 là khoảng 0,023. Chênh 0,05 phát hiện được. SUY LUẬN (công thức nhị thức).
- **Theo bộ (để xem dịch chuyển):** ECE riêng TB729, A15, A19+A24 (A19 và A24 cùng nguồn [R-66]). Chỉ mô tả.
- **M0 đối chứng:** ECE của M0 (độ chính xác thực nghiệm theo loại câu trả lời) đo cùng cách. Nếu M1 không hiệu chỉnh tốt hơn M0, phần "học trọng số" không thêm gì cho hiệu chỉnh.

---

## 5. Quy tắc quyết định và bảo đảm

### 5.1 Quy tắc

Cho dòng `i` với xác suất ngoài fold `p_ik`:
1. **Đơn** nếu `p_top ≥ t`.
2. Nếu không: `S = {k : p_ik ≥ λ}` (LAC, tập nhỏ nhất theo kỳ vọng cho độ phủ biên cho trước [Sadinle 2016]). Nếu `|S| < 2`, lấy hai ứng viên cao nhất. **Phát tập** khi `2 ≤ |S| ≤ min(3, |C_i| − 1)`.
3. Còn lại **từ chối**.

Ghi chú:
- Không còn tập-1 (bước 2 ép cỡ ≥ 2). Hết bẫy 1 về phía N1.
- `|S| ≤ |C| − 1` cấm "tập" bằng toàn bộ ứng viên, vốn không loại được mơ hồ nào.
- Ở dòng chỉ có x5, xác suất trải đều, `S` lớn, nên tự từ chối. SUY LUẬN.
- Báo thêm `g = log2(|C|/|S|)` của 67b mục 3.7 (câu sai tính `g = 0`).

### 5.2 Chọn `t`

- **Bản chính (cùng cách PRIMARY):** lưới `t ∈ {0,50; 0,52; …; 0,98}`. Mục tiêu: nhiều câu đơn nhất với rủi ro ngoài fold trong ≤ `r`. Dùng lại `coverage_operating_point` (ĐÃ KIỂM (mã) `t2_a18_coverage.py`).
- **`r` của bản so sánh = rủi ro của PRIMARY+S1 trên cùng dòng ngoài fold** (bẫy 2). Bản vận hành dùng `r = 0,10`, chỉ mô tả.
- **Bản có chứng nhận (phụ):** chọn lọc có bảo đảm rủi ro theo xác suất cao, cận nhị thức trên rủi ro chọn lọc [Geifman 2017]; hoặc Learn-then-Test với kiểm định dãy cố định trên lưới `t` đi từ chặt đến lỏng [Angelopoulos 2021]. δ = 0,10. Với khoảng 700 câu đơn, cận trên Clopper–Pearson một phía cộng khoảng 0,013 vào rủi ro 0,085, nên chỉ chứng nhận được khi rủi ro thực nghiệm ≲ 0,087. SUY LUẬN (xấp xỉ chuẩn).

### 5.3 Chọn `λ`

- **Vấn đề:** conformal tách (split) cho độ phủ **biên** trên mọi dòng [Lei 2016]. Nhưng tiêu chí đo độ phủ **trên các dòng được phát tập**. Dòng được phát tập là dòng có `p_top < t` và `|S|` nhỏ, tức tập con chọn sau. Độ phủ biên không suy ra độ phủ trên tập con đó. SUY LUẬN.
- **Mondrian:** chia theo thứ tự phân loại chỉ phụ thuộc `x` thì có độ phủ theo từng nhóm [Vovk 2005; Vovk 2012]. Nhóm hợp lệ: `{p_top < t}` × tầng bằng chứng (có đường và hình học / có đường không hình học / không đường). Nhưng điều kiện `|S| ≤ 3` phụ thuộc `λ`, nên không đưa vào thứ tự phân loại được.
- **Bản chính:** coi đây là bài toán kiểm soát rủi ro trên tập con. Lưới `λ ∈ {0,02; 0,04; …; 0,30}`. Chọn `λ` lớn nhất (tập nhỏ nhất) mà **tỷ lệ chứa đáp án trên dòng phát tập** ngoài fold trong ≥ 0,96 (biên 0,01 trên 0,95 để bù dịch chuyển). Giống cách chọn τ của X3 (ĐÃ KIỂM (mã) `choose_tau`).
- **Bản có chứng nhận (phụ):** Learn-then-Test, mỗi `λ` là một giả thuyết "tỷ lệ trượt trên dòng phát tập > 0,05", p-value nhị thức, kiểm định dãy cố định từ `λ` nhỏ đến lớn [Angelopoulos 2021]. Tỷ lệ trượt có điều kiện không đơn điệu theo `λ`; LTT không cần đơn điệu, còn conformal risk control cần hàm mất mát đơn điệu [Angelopoulos 2022]. Vì vậy dùng LTT, không dùng CRC, cho vế này. SUY LUẬN về việc áp dụng.
- **Cụm trong bản chứng nhận:** lấy **một dòng mỗi cụm** (rút đơn, seed cố định) để p-value đúng dưới trao đổi được theo cụm [Dunn 2018]. Mất ít dòng vì cụm nhỏ. Với khoảng 300 cụm phát tập, tỷ lệ trượt thực nghiệm phải ≲ 0,03 mới chứng nhận được 0,05. PRIMARY đang ở 8/383 = 0,021 [R-64, R-66]. SUY LUẬN.

### 5.4 Giả định trao đổi được có vỡ không

| Nguồn vỡ | Mức | Cách xử lý |
|---|---|---|
| Phụ thuộc trong cụm (cùng phường mới, cùng đa giác, cùng đường) | Nhẹ: < 2,1 dòng/cụm [R-64, R-66] | Fold theo cụm; bootstrap theo cụm; rút một dòng mỗi cụm cho chứng nhận [Dunn 2018]. Trao đổi được theo tầng cho dữ liệu phân cấp [Lee 2023]. |
| Dịch chuyển tỷ lệ tầng (nông thôn nhiều dòng không đường; TB729 53% [R-60]) | Lớn với C1 | Mondrian theo tầng bằng chứng. Tầng của C1 biết trước khi có nhãn, nên có thể dùng conformal có trọng số theo tỷ lệ tầng [Tibshirani 2019]; giả định là P(đáp án \| đặc trưng) không đổi trong từng tầng. |
| Dịch chuyển trong tầng (nông thôn ít điểm OSM, đa giác GADM lệch mốc hơn) | Chưa đo, có thể lớn | Không có bảo đảm. Mất độ phủ bị chặn bởi khoảng cách biến phân toàn phần giữa hai phân phối [Barber 2022]; phương pháp bền trong quả cầu f-divergence [Cauchois 2020] cần ước lượng mức dịch chuyển. Thực tế: dùng biên 0,96 và đo chênh lệch ở kiểm tra bỏ-một-nguồn (5.5). |
| Tập phát triển dùng lại | Thiên lệch lạc quan chưa đo [R-66 mục 8] | Không xử lý được trên tập phát triển. Chỉ C1. |

**Kết luận:** Mondrian theo tầng áp được và nên dùng. Mondrian theo bộ dữ liệu không dùng được cho tập mới (không có dữ liệu hiệu chỉnh của nguồn mới). Mọi "bảo đảm" chỉ là bảo đảm có điều kiện trên tập phát triển; trên C1 chỉ là mục tiêu.

### 5.5 Kiểm tra bỏ-một-nguồn (chẩn đoán dịch chuyển)

- Ba nhóm nguồn: TB729 (Hà Nội, nhiều thôn), A15 (Techcombank, VIB), A19+A24 (VietinBank, Sacombank; cùng nguồn [R-66]).
- Mỗi lần giữ một nhóm làm tập thử; huấn luyện, chọn T, t, λ trên hai nhóm còn lại (vẫn theo cụm).
- TB729 là đại diện gần nhất cho C1 nông thôn. TB729 có khoảng 188 dòng (1.055 − 331 − 536 [R-49, R-60]), nên CI rộng.

---

## 6. Giao thức ngoài fold

1. **Cụm** = mã phường mới, gộp toàn cục giữa bốn bộ (không ghép tiền tố tên bộ). B0 đếm lại số cụm [R-69].
2. **Fold ngoài:** `cluster_folds(K = 5, seed = 20261110)` (ĐÃ KIỂM (mã) `t2_a21_dev.py`), chia lại trên tập gộp mới. PRIMARY và PRIMARY+S1 chạy trên **cùng** fold, tham số luật chọn ngoài fold như `oof_indices` của script 108.
3. **Trong fold ngoài f:** bốn fold còn lại là fold trong.
   - Với mỗi fold trong j: huấn luyện β trên ba fold trong còn lại, dự báo logit cho fold j. Thu được logit ngoài fold trong cho toàn bộ dữ liệu huấn luyện của f.
   - Chọn T, rồi t, rồi λ trên logit ngoài fold trong đó.
   - **Không huấn luyện lại** trên bốn fold. Logit của fold ngoài f = trung bình logit của bốn mô hình fold trong. Mỗi mô hình đều học trên ba fold, nên xác suất lúc chọn ngưỡng và lúc áp dụng cùng phân phối. Đây là cách gần với CV+ / cross-conformal [Barber 2019]. SUY LUẬN về sự tương đương.
4. **Không cần tầng hiệu chỉnh riêng** ngoài cross-fit ở bước 3. Tách thêm một tầng sẽ bỏ đi 20% dữ liệu huấn luyện mà không thêm tính sạch. SUY LUẬN.
5. **Rò rỉ cần chặn:**
   - Đặc trưng tính ở tham số lớp cố định (mục 3.2), không ở tham số đã chọn ngoài fold.
   - Chỉ mục OSM giữ bộ lọc rò rỉ L2 như cũ [R-53, qua R-67b].
   - Không dùng `gold`, `gold_status` ngoài hàm mục tiêu và chấm.
   - Tham số của M1 (ρ, lưới T, t, λ, danh sách đặc trưng) khai báo trong tài liệu khai báo trước khi chạy.
6. **Đầu ra:** `data/processed` chỉ số đếm và mã; xác suất từng dòng ở `data/interim`.

---

## 7. Tiêu chí khai báo trước đã sửa

**Phạm vi:** tập phát triển gộp mới (khoảng 1.930 dòng), ngoài fold. Đây là tiêu chí để **đưa N1 vào PRIMARY-v2**, không phải kết luận khoa học. Kết luận chỉ trên C1 [R-69].

| Mã | Bản 69 | Vấn đề | Bản sửa (đề xuất) |
|---|---|---|---|
| (a) | Ở rủi ro ≤ 0,10: câu đúng đơn ≥ PRIMARY + 15, p < 0,05 | Bẫy 1 cho khoảng +48 không công; bẫy 2 cho thêm dư địa khoảng 10 lỗi (mục 2.3) | **(a′)** So **PRIMARY+S1** ở **cùng rủi ro** (t chọn với `r` = rủi ro ngoài fold của PRIMARY+S1): Δ câu đúng đơn ≥ +15, kiểm định đổi dấu theo cụm p < 0,05, hiệu ứng ở ≥ 5 cụm; **và** Δ lỗi ≤ max(2; 0,10 × Δ đúng), như C4 [R-66]. Báo thêm Δ so với PRIMARY gốc (mô tả). |
| (b) | Tập chứa đáp án ≥ 0,95; cỡ TB không lớn hơn PRIMARY | Bẫy 3: hai quần thể dòng khác nhau | **(b1′)** Trên tập dòng cố định `R_set` = dòng PRIMARY trả tập ≥ 2: tỷ lệ N1 đúng (đơn đúng hoặc tập chứa đáp án) ≥ 0,95; cỡ TB của N1 (đơn = 1) ≤ cỡ TB của PRIMARY trên `R_set`; N1 từ chối ≤ 5% `R_set`. **(b2′)** Mọi tập ≥ 2 của N1: chứa đáp án ≥ 0,95, cận dưới CI cụm ≥ 0,90 (như C2 [R-66]). |
| (c) | Sai số hiệu chỉnh theo 5 nhóm ≤ 0,05 | Chưa nói nhóm gì, biến gì, ước lượng nào; ECE thô thiên lệch dương [Roelofs 2020] | **(c′)** 5 nhóm cùng số dòng theo `p_top` ngoài fold, mọi dòng `|C| ≥ 2`: ECE trừ thiên lệch ≤ 0,05; **và** ở nhóm chứa ngưỡng `t` trở lên, `conf_b − acc_b ≤ 0,03` (không tự tin quá ở vùng ra câu đơn); **và** ECE của M1 ≤ ECE của M0. |
| (d) | Không bộ nào giảm độ phủ thông tin > 0,02 | TB729 khoảng 188 dòng: 0,02 ≈ 4 dòng. Nếu N1 đổi trạng thái 20 dòng ngẫu nhiên, độ lệch chuẩn của Δ khoảng 4,5 dòng (0,024). Tiêu chí trượt oan với xác suất cao. SUY LUẬN | **(d′)** Gộp: Δ độ phủ thông tin ≥ −0,005 (ước tính điểm). Từng nhóm nguồn (TB729, A15, A19+A24): cận dưới CI cụm của Δ ≥ −0,04. Tập-1 của PRIMARY tính vào độ phủ như cũ. |
| (e) mới | — | Chưa có kiểm tra chuyển giao | **(e′)** Bỏ-một-nguồn TB729 (5.5): rủi ro đơn ≤ 0,15 và tập ≥ 2 chứa đáp án ≥ 0,90. Trượt thì N1 **không** vào PRIMARY-v2, dù (a′)–(d′) đạt. |
| (f) mới | — | Phần "học" có thêm gì so với chỉ hiệu chỉnh luật không | **(f′)** Mô tả: risk–coverage của M1, M0, PRIMARY+S1 trên cùng hình; bảng 2×2 so DEFAULT-MAIN [67b mục 3.7]; `g` trung bình; theo tầng có đường / không đường. |

**Luật kết luận:** "N1 đạt" khi (a′), (b1′), (b2′), (c′), (d′), (e′) cùng đạt. "N1 đạt phần tập và hiệu chỉnh" khi mọi tiêu chí trừ (a′) đạt; khi đó PRIMARY-v2 giữ câu đơn của PRIMARY+S1 và thay tập X3b bằng tập LAC. Mở rộng M1+F, M1+P, M1+H mỗi cái so một lần với M1 theo (a′) và (b1′); không xếp chồng mở rộng sau khi xem kết quả.

**Về p đổi dấu:** với số lỗi nhỏ, p nhỏ nhất bị chặn (5 cụm: 0,0625 [R-54, qua R-73p]). Vì vậy (a′) chỉ kiểm định Δ câu đúng; Δ lỗi dùng ngưỡng số đếm, đúng quy ước của 69 [R-69]. Thêm: nếu N1 đổi nhiều dòng theo cả hai chiều, p của Δ +15 có thể > 0,05 dù ước tính điểm đạt (ví dụ +40 / −25 ở 65 cụm khác nhau cho z ≈ 15/8 ≈ 1,9). SUY LUẬN. Đây là đặc tính mong muốn, không phải lỗi tiêu chí.

**Đạt được về cấu trúc không (SUY LUẬN):**
- (a′): có thể nhưng khó. Cần ít nhất khoảng 17 câu đơn mới ở độ chính xác 0,90, hoặc nhiều hơn nếu thấp hơn. Dư địa ở 2.2 cho thấy cần G3 qua.
- (b1′), (b2′): dễ. Tập chạm đã chứa đáp án 0,98 gộp [R-64, R-66]; LAC chỉ thu nhỏ.
- (c′): dễ ở mức gộp với logit + nhiệt độ. Vế "≤ M0" có thể khó vì M0 là binning, vốn hiệu chỉnh tốt theo định nghĩa [Gupta 2020].
- (d′): dễ, trừ khi N1 từ chối nhiều dòng chỉ mục không hình học.
- (e′): khó nhất. TB729 lệch nhiều nhất và nhỏ.

---

## 8. Cổng khả thi đếm trước

Chạy theo thứ tự. Mỗi cổng ghi số vào tài liệu khai báo trước khi hiện thực N1.

| Cổng | Dùng nhãn? | Đếm gì | Dừng khi | Lý do |
|---|---|---|---|---|
| G0 | Có (tái lập) | B0 xong: dump A24 tồn tại; PRIMARY trên A24 tái lập 292 / 264 / 28; 181 / 175; 25 / 23 [R-66] | Không tái lập | B0 đang `BLOCKED_READ_ONLY_INTERIM` [R-70] |
| G1 | Không | Số dòng `|C| ≥ 2` có ít nhất một đặc trưng ngoài x5 **khác nhau giữa các ứng viên**, theo tầng | < 50% dòng có đường | Thay cổng "≥ 3 tín hiệu trên ≥ 80% dòng" của 69: dòng không đường chỉ có x5, x6–x8, nên cổng cũ trượt theo cấu tạo ở mọi tập có nhiều thôn (TB729 53% [R-60]). SUY LUẬN |
| G2 | Không | Bể tranh chấp: dòng PRIMARY trả tập ≥ 2 hoặc tập-1 **và** trong tập có ≥ 1 trong {x3 > 0, x6/x7, x8, x11} phân biệt được ứng viên | < 60 dòng | +15 đúng ở độ chính xác 0,90 cần ≥ 17 dòng chuyển; tỷ lệ chuyển ước khoảng 30% nên cần khoảng 55–60 dòng. SUY LUẬN |
| G3 | Có (chỉ tập phát triển) | Trong `R_set`, với vài phép chia khai báo trước (ví dụ x1 ≥ 0,7 và x3 cao nhất ở cùng ứng viên; x3 ≥ 2 điểm; x8 = 1): có nhóm ≥ 30 dòng với top-1 ≥ 0,90 không | Không có nhóm nào | Cận trên thô cho nhánh (A). Không qua thì bỏ nhánh câu đơn mới, chỉ làm tập + hiệu chỉnh |
| G4 | Có (chỉ tập phát triển) | Lỗi của PRIMARY theo dấu hiệu: chỉ mục không hình học, B1 tên dự án, PLACE mờ, đa giác khớp tên | < 10 lỗi có dấu hiệu | Nhánh (B) không có gì để cân lại |
| G5 | Không | Số cụm sau gộp; phân bố cỡ cụm; cụm lớn nhất chiếm bao nhiêu % dòng | Một cụm > 5% dòng | Bootstrap và đổi dấu theo cụm mất lực [R-44] |
| G6 | Không | Trích được nguồn gốc đa giác cho ≥ 95% ứng viên có đa giác v6 | < 95% | Chỉ chặn M1+P |

**Thời gian:** G1, G2, G5, G6 khoảng 2–3 giờ trên dump đã có. G3, G4 khoảng 2 giờ. Nếu G3 trượt, phạm vi còn khoảng 1 ngày (tập LAC + hiệu chỉnh + M0). SUY LUẬN.

---

## 9. Rủi ro và khi nào N1 chắc chắn không giúp

### 9.1 N1 chắc chắn không giúp khi

1. **Lỗi và câu đúng có cùng vectơ đặc trưng.** Lỗi STREET có hình học xác nhận (2/95 ở A19 [R-60]) không tách được bằng bất kỳ trọng số nào trên đặc trưng 3.2.
2. **Dòng không có tín hiệu ngoài tiên nghiệm.** 235 dòng không đường không khớp đối tượng nào [R-62]. N1 chỉ có x5 ở đó; tiên nghiệm đúng khoảng 0,62 [R-60], nên không ra câu đơn ở mức 0,90.
3. **Dòng thiếu đa giác** (69 dòng tập phát triển [R-64]; A24 43 phường [R-66]). Không có x1, x2; chỉ còn x3, x4, x5.
4. **Khi G3 trượt.** Không có vùng đặc trưng nào đạt 0,90 trong tập, nên nhánh câu đơn mới không tồn tại.

### 9.2 Dự báo định lượng (SUY LUẬN)

Giả định: tập gộp mới khoảng 1.930 dòng; PRIMARY gộp khoảng 684 đơn / 58 lỗi, 383 tập ≥ 2 / 375 chứa đáp án, khoảng 50 tập-1 [cộng R-62 (v4), R-64, R-66]. Số ngoài fold trên tập gộp sẽ khác.

| Đại lượng | Dự báo | Căn cứ |
|---|---|---|
| Δ câu đúng đơn, N1 so PRIMARY gốc | +45 đến +65 | Phần lớn là tập-1 đổi thành đơn (bẫy 1) |
| Δ câu đúng đơn, N1 so PRIMARY+S1, cùng rủi ro | 0 đến +20, trung vị +8 | 2.2: (A) bị chặn bởi top-1 0,53–0,60 và tín hiệu thưa; (B) tối đa khoảng 10–15 lỗi có dấu hiệu |
| Δ lỗi so PRIMARY+S1 | −5 đến +3 | Cùng rủi ro theo thiết kế |
| Xác suất đạt (a′) | khoảng 25% | Cần cả Δ ≥ 15 và p < 0,05 |
| Tập ≥ 2 của N1: chứa đáp án | 0,95–0,97 | Biên 0,96 khi chọn λ |
| Cỡ TB tập ≥ 2 | 2,30 → 2,10–2,25 | Phòng thu nhỏ chỉ từ 3 → 2 phường |
| ECE gộp (5 nhóm) | 0,02–0,05 | Logit + nhiệt độ trên ~1.900 dòng |
| ECE riêng TB729 bỏ-một-nguồn | 0,05–0,12 | TB729 lệch nhất |
| Độ phủ thông tin gộp | −0,01 đến +0,02 | N1 có thể từ chối thêm vài dòng chỉ mục không hình học, bù bằng tập ở dòng `|C|` lớn |

**Kết quả âm có nghĩa gì:** nếu (a′) trượt mà (b′), (c′) đạt, kết luận là "trên bằng chứng hiện có, luật cứng đã gần biên risk–coverage; mô hình xác suất chỉ cho hiệu chỉnh và tập gọn hơn". Kết luận này khớp chuỗi kết quả âm của các gói chỉnh luật [R-41, R-44, R-45, R-62, qua R-69] và đáng ghi vào chương kết quả.

### 9.3 Rủi ro hiện thực

| # | Rủi ro | Giảm thiểu |
|---|---|---|
| K1 | Thiên lệch lạc quan do tập phát triển dùng lại | Không sửa được; chỉ C1. Không tinh chỉnh sau khi xem kết quả. |
| K2 | Đặc trưng tính ở tham số đã chọn ngoài fold, rò rỉ | Tham số lớp cố định (6.5). |
| K3 | "Thiếu" bị đọc thành "0" ở x1, x2 | Kiểm `M_i = 0` khi thiếu đa giác ứng viên (3.2). |
| K4 | Hệ số tín hiệu hiếm (x7, x9) nhiễu | Ràng buộc dấu, L2; không thêm đặc trưng < 15 dòng. |
| K5 | Cụm trùng giữa các bộ không được gộp | Cụm = mã phường mới toàn cục (6.1). |
| K6 | A19 và A24 cùng nguồn làm phóng đại số nhóm nguồn | Gộp A19+A24 trong bỏ-một-nguồn và (d′). |
| K7 | Đổi trạng thái nhiều dòng làm p lớn dù Δ đạt | Chấp nhận; báo số dòng đổi mỗi chiều. |
| K8 | Tập LAC ở dòng chỉ có tiên nghiệm làm phồng độ phủ thông tin | `|S| ≤ |C| − 1`; báo `g`. |
| K9 | Không có bảo đảm trên C1 nông thôn | Mondrian theo tầng; trọng số theo tỷ lệ tầng; (e′). |
| K10 | Mô hình cho xác suất nhưng người đọc hiểu là bảo đảm | Báo cáo ghi rõ "mục tiêu", không ghi "bảo đảm", trừ bản có chứng nhận trên tập phát triển. |

---

## 10. Việc giao (đề xuất cho điều phối)

- **Codex (hàm thuần + test tổng hợp, không đọc dữ liệu thật):** logit có điều kiện có ràng buộc dấu (3.4); chọn nhiệt độ; tập LAC ép cỡ ≥ 2 (5.1); chọn `t`, `λ` theo lưới; p-value nhị thức và kiểm định dãy cố định cho bản chứng nhận; ECE nhóm cùng số dòng và bản trừ thiên lệch; năm test ở 3.4.
- **Phiên đọc dữ liệu (theo quyết định 20 [R-24]):** cổng G0–G6; trích đặc trưng từ dump; chạy giao thức mục 6; ghi số vào `data/processed`.
- **Trước khi chạy:** một tài liệu khai báo trước ghi lại mục 3.2, 5, 6, 7 và số của cổng.

---

## 11. Tài liệu tham khảo

Mọi bài dưới đây: tồn tại **ĐÃ KIỂM (bài)** qua academic-search ngày 15/11/2026 (tên, tác giả, năm, mã khớp). Nội dung dùng trong báo cáo lấy từ tóm tắt bài; chi tiết ngoài tóm tắt ghi SUY LUẬN ở chỗ dùng.

**Selective classification, risk–coverage**
- Geifman Y., El-Yaniv R. (2017). Selective Classification for Deep Neural Networks. arXiv:1705.08500.
- Jin Y., Candès E. J. (2022). Selection by Prediction with Conformal p-values. arXiv:2210.01408. (Tham khảo cho chọn lọc có kiểm soát tỷ lệ chọn sai; không dùng trực tiếp.)

**Conformal prediction sets, conformal risk control**
- Lei J., G'Sell M., Rinaldo A., Tibshirani R. J., Wasserman L. (2016). Distribution-Free Predictive Inference For Regression. arXiv:1604.04173.
- Sadinle M., Lei J., Wasserman L. (2016). Least Ambiguous Set-Valued Classifiers with Bounded Error Levels. arXiv:1609.00451.
- Romano Y., Sesia M., Candès E. J. (2020). Classification with Valid and Adaptive Coverage. arXiv:2006.02544. (APS; phương án thay LAC nếu cần độ phủ có điều kiện tốt hơn.)
- Bates S., Angelopoulos A., Lei L., Malik J., Jordan M. I. (2021). Distribution-Free, Risk-Controlling Prediction Sets. arXiv:2101.02703.
- Angelopoulos A. N., Bates S., Candès E. J., Jordan M. I., Lei L. (2021). Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. arXiv:2110.01052.
- Angelopoulos A. N., Bates S., Fisch A., Lei L., Schuster T. (2022). Conformal Risk Control. arXiv:2208.02814.
- Barber R. F., Candès E. J., Ramdas A., Tibshirani R. J. (2019). Predictive inference with the jackknife+. arXiv:1905.02928. (Có bản K-fold, liên hệ cross-conformal.)

**Clustered / Mondrian conformal, dữ liệu phân cấp**
- Vovk V., Gammerman A., Shafer G. (2005). Algorithmic Learning in a Random World. Springer. DOI:10.1007/b106715. (DOI ĐÃ KIỂM; bản ghi không liệt kê tác giả, tác giả theo hiểu biết của phiên này.)
- Vovk V. (2012). Conditional validity of inductive conformal predictors. arXiv:1209.2673.
- Ding T., Angelopoulos A. N., Bates S., Jordan M. I., Tibshirani R. J. (2023). Class-Conditional Conformal Prediction with Many Classes. arXiv:2306.09335. ("Clustered conformal" ở bài này là gom **lớp**, không phải gom **quan sát theo cụm**; các báo cáo 55, 67b dẫn bài này cho dữ liệu cụm là chưa đúng nghĩa.)
- Dunn R., Wasserman L., Ramdas A. (2018). Distribution-Free Prediction Sets for Two-Layer Hierarchical Models. arXiv:1809.07441.
- Lee Y., Barber R. F., Willett R. (2023). Distribution-free inference with hierarchical data. arXiv:2306.06342.

**Conformal dưới dịch chuyển phân phối**
- Tibshirani R. J., Barber R. F., Candès E. J., Ramdas A. (2019). Conformal Prediction Under Covariate Shift. arXiv:1904.06019.
- Barber R. F., Candès E. J., Ramdas A., Tibshirani R. J. (2022). Conformal prediction beyond exchangeability. arXiv:2202.13415.
- Cauchois M., Gupta S., Ali A., Duchi J. C. (2020). Robust Validation: Confident Predictions Even When Distributions Shift. arXiv:2008.04267.

**Hiệu chỉnh (đẳng trương, Platt, nhiệt độ) và đo sai số hiệu chỉnh**
- Zadrozny B., Elkan C. (2002). Transforming classifier scores into accurate multiclass probability estimates. KDD 2002, 694–699. DOI:10.1145/775047.775151.
- Niculescu-Mizil A., Caruana R. (2005). Predicting good probabilities with supervised learning. ICML 2005, 625–632. DOI:10.1145/1102351.1102430.
- Guo C., Pleiss G., Sun Y., Weinberger K. Q. (2017). On Calibration of Modern Neural Networks. arXiv:1706.04599.
- Kumar A., Liang P., Ma T. (2019). Verified Uncertainty Calibration. arXiv:1909.10155.
- Gupta C., Podkopaev A., Ramdas A. (2020). Distribution-free binary classification: prediction sets, confidence intervals and calibration. arXiv:2006.10564.
- Roelofs R., Cain N., Shlens J., Mozer M. C. (2020). Mitigating Bias in Calibration Error Estimation. arXiv:2012.08668.
- Không tìm được bài nào về hiệu chỉnh **có cụm** đúng nghĩa trong lượt này; phần cụm ở mục 4 dựa trên bootstrap theo cụm (dưới đây). SUY LUẬN.

**Logit có điều kiện, lựa chọn rời rạc**
- Train K. E. (2001). Discrete Choice Methods with Simulation. Cambridge University Press. DOI:10.1017/CBO9780511805271. (Bản in lần 1; bản lần 2 năm 2009 có DOI khác, chưa kiểm.)

**Bootstrap theo cụm, suy luận khi ít cụm**
- Cameron A. C., Gelbach J. B., Miller D. L. (2008). Bootstrap-Based Improvements for Inference with Clustered Errors. Review of Economics and Statistics 90(3), 414–427. DOI:10.1162/rest.90.3.414.
- MacKinnon J. G., Webb M. D. (2017). Wild Bootstrap Inference for Wildly Different Cluster Sizes. Journal of Applied Econometrics 32(2), 233–254. DOI:10.1002/jae.2508.
- Canay I. A., Romano J. P., Shaikh A. M. (2017). Randomization Tests Under an Approximate Symmetry Assumption. Econometrica 85(3), 1013–1030. DOI:10.3982/ECTA13081. (Cơ sở cho kiểm định đổi dấu theo cụm khi ít cụm; `cluster_sign_flip` ĐÃ KIỂM (mã) `t2_transfer_posthoc.py`.)

**Mã đã mở (ĐÃ KIỂM (mã)):** `scripts/108_run_t2_a21_dev_pooled.py` (`_collect`, `Evaluator`, `oof_indices`, `metrics`, `x5`), `src/evaluation/t2_a21_dev.py`, `src/evaluation/t2_a18_coverage.py`, `src/evaluation/t2_transfer_posthoc.py`, `src/evaluation/t2_geo_combo.py` (`RowLayers`, `touched_keys`, `len_share`), `src/evaluation/t2_geo_reverse.py` (`GeoEvidence`), `src/evaluation/t2_reverse_v2.py` (`RowEvidence.support`).

**Báo cáo đã đọc:** 55, 59, 60, 62, 64, 66, 67b (mục 1–5 N5), 69, 70, 71, 73p; dòng 21 của 24.
