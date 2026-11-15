# 73c. Phản biện của Opus về 73b (thiết kế N1 của Gemini)

**Ngày:** 15/11/2026. **Đọc:** [73b](73b_n1_design_gemini.md), đối chiếu với [73a](73a_n1_design_opus.md), báo cáo gốc 62, 63, 64, 66, 68p, `tracker/t2_tracker.json` và mã đã mở ở 73a.
**Mức kiểm:** [R-xx] = báo cáo xx. ĐÃ KIỂM = phiên này đã mở nguồn (báo cáo, mã, bản ghi bài qua academic-search, hoặc trang web). SUY LUẬN = chưa đo.

## 1. Chỗ trùng với 73a

- Logit có điều kiện theo dòng, softmax trên `C`, ràng buộc dấu, phạt L2, Newton chiếu bằng `numpy`, 8 hệ số.
- Nhiệt độ T chọn theo NLL trên logit ngoài fold.
- Fold theo cụm (mã phường mới). Cross-fit 4 fold trong, chọn T và ngưỡng trên logit ngoài fold trong. Áp lên fold ngoài bằng trung bình 4 mô hình. Trung bình β (73b) và trung bình logit (73a) là một, vì logit tuyến tính theo β.
- Đưa ba tín hiệu bị loại vì lọc cứng vào làm trọng số mềm: chỉ mục không hình học, B1 tên dự án, đa giác rủi ro.
- ECE 5 nhóm cùng số dòng; kiểm riêng vùng ra câu đơn (73b: |Δ_sel| ≤ 0,025 và nhóm B5 ≤ 0,03; 73a: `conf − acc ≤ 0,03` từ ngưỡng t trở lên).
- Bẫy 2 (tiêu dư địa rủi ro, PRIMARY gộp 58/684 = 0,0848) và bẫy 3 (thành phần quần thể của tập). Hai bên tự tìm ra như nhau.
- Mondrian theo tầng bằng chứng thay vì theo bộ dữ liệu.
- CRC chuẩn không áp thẳng được cho rủi ro chọn lọc, vì tỷ lệ này không đơn điệu.

## 2. Chỗ khác và bên nào đúng

| # | Điểm | 73b | 73a | Kiểm | Kết luận |
|---|---|---|---|---|---|
| D1 | Hệ đối chiếu | PRIMARY gốc (626 đúng) | PRIMARY+S1 (tập 1 phường tính là đơn) | Xem 2.1 | **73a đúng.** Dự báo +16 đến +24 của 73b dựa vào nâng tập 1 phường. |
| D2 | Số tập 1 phường của tập phát triển v6 | "khoảng 30–35 dòng, đúng 0,82–0,89" [R-62, R-64] | "v6 chưa báo" | Xem 2.2 | **Cả hai sai.** Số đúng là 25 dòng, 24 chứa đáp án. |
| D3 | "≈ 41% dòng không có bằng chứng" | 1 − 0,589 | Không dùng | Xem 2.3 | **73b sai:** đây là tỷ lệ không có thông tin, không phải không có bằng chứng. |
| D4 | Phường cũ chính (`default_key`) | Loại khỏi đặc trưng | Giữ (x5) | Top-1 trong tập: phường cũ chính 0,58, độ dài 0,60 [R-62] | **73a đúng.** Tiên nghiệm mạnh ngang độ dài khi xếp hạng trong tập. |
| D5 | Đặc trưng HN (`hn_axis_match`) | x4, lấy từ `head` và VOTE-AXIS trong `L` | Chỉ ở mở rộng M1+H, từ `L.pe` | `head` là phần đầu chuỗi địa chỉ, dùng cho B1 (ĐÃ KIỂM `scripts/108`, `_collect`, `_row_features`). HN nằm ở `L.he` (ĐÃ KIỂM `t2_geo_combo.RowLayers`). HN chạy 37–47 dòng trên Data 07 [R-44, R-45] | **73b đọc sai nguồn.** Đặc trưng HN rất thưa, không nên nằm trong 8 đặc trưng chính. |
| D6 | Tập 1 phường | Vẫn cho phép ("giữ làm tập 1 phường hoặc gộp vào đơn") | Bỏ hẳn; ép cỡ ≥ 2 | — | **73a chặt hơn.** Còn tập 1 phường thì bẫy 1 còn, và C1/C3 vẫn mập mờ. |
| D7 | Tập: APS hay LAC | APS Mondrian, α = 0,04 | LAC, chọn λ theo tỷ lệ chứa đáp án trên dòng được phát tập | — | Hai cách đều dùng được. Điểm chính: độ phủ trên dòng **được phát tập** không suy ra từ độ phủ biên. 73b khẳng định "giữ vững độ phủ có điều kiện ≥ 0,95" cho nhóm nông thôn M3. Đó là **khẳng định quá mức**: cần trao đổi được trong tầng, và điều kiện `|S| ≤ 3` là chọn sau. |
| D8 | Trọng số cụm | `w = 1/√n_g` trong huấn luyện; `1/n_g` trong phân vị | Không trọng số; một dòng mỗi cụm cho bản chứng nhận | Cỡ cụm trung bình 2,06 và 1,64 [R-64, R-66] | Khác biệt nhỏ. Gán phân vị trọng số `1/n_g` cho Barber 2023 là sai bài: bài đó dùng phân vị có trọng số cho trôi phân phối (ĐÃ KIỂM, tóm tắt). Gộp CDF theo nhóm là của Dunn 2018. |
| D9 | Chọn ngưỡng đơn | `r_target = 0,088`, UCB 85% bootstrap cụm ≤ 0,10, đơn điệu trên [λ, λ_max] | Cùng rủi ro với PRIMARY+S1; bản chứng nhận bằng Learn-then-Test | PRIMARY+S1 gộp ≈ 0,083 (2.1) | `0,088` vẫn cao hơn rủi ro của PRIMARY+S1, nên còn dư địa để tiêu. UCB 85% là chọn tuỳ ý, không có bảo đảm. |
| D10 | Biên `δ_margin = 0,15` | Có | Không | — | Thêm một quy tắc không chọn ngoài fold. Trùng với `p_top` khi `|C|` nhỏ. Không cần. |
| D11 | Chia fold | Phân tầng theo (bộ nguồn, cỡ cụm) | `cluster_folds` hiện có | Cụm gộp giữa các bộ thì "bộ nguồn chính" mơ hồ | Chấp nhận được, nhưng phải khai báo luật gán bộ cho cụm trùng. |
| D12 | Kiểm tra bỏ một nguồn, đối chứng M0 | Không có | Có | — | 73b thiếu (mục 5 bên dưới là chiều ngược lại). |

### 2.1 Dự báo +16 đến +24 của 73b dựa vào nâng tập 1 phường

- 73b mục 7.3: "nạp ~40 câu tốt nhất từ X3b 1 phường / tập 2 phường lệch mạnh / B1 (~36 đúng + 4 lỗi)", "cắt 8 lỗi + 20 đúng". Ròng: +16 đúng, −4 lỗi, so với 626 đúng của PRIMARY gốc.
- Bể tập 1 phường gộp: 25/24 (tập phát triển, 2.2) + 25/23 (A24 [R-66]) = 50 dòng, 47 chứa đáp án. SUY LUẬN (cộng hai bộ).
- PRIMARY+S1 gộp: 684 + 50 = 734 câu đơn, 626 + 47 = 673 đúng, 58 + 3 = 61 lỗi, rủi ro 0,083. SUY LUẬN.
- Kịch bản giữa của 73b, đặt cạnh PRIMARY+S1: N1 có 684 − 28 + 40 = 696 câu đơn và 642 đúng. Như vậy **kém PRIMARY+S1 khoảng 31 câu đúng**. Kịch bản giữa của 73b là kết quả âm khi dùng đúng hệ đối chiếu. SUY LUẬN.
- Tiêu chí (a1) của 73b có vế "cùng số câu đơn với PRIMARY, lỗi N1 ≤ lỗi PRIMARY". Vế này chặn bẫy 2 nhưng không chặn bẫy 1. Đổi tập 1 phường (đúng 0,94) lấy câu đơn yếu nhất của PRIMARY (chỉ mục không hình học 0,87 [R-60]) đã đủ bớt lỗi. Đó là đổi luật đếm, làm được mà không cần N1.

### 2.2 Số tập 1 phường của tập phát triển v6

- Báo cáo 64 **không** ghi số tập 1 phường (ĐÃ KIỂM, đọc toàn văn). Con số 25/24 nằm ở `68p_handoff_prompt_next_session.md` dòng 108: "cộng X3b 0,589 (tập 204/198, tập 1 phường 25/24)" (ĐÃ KIỂM).
- `tracker/t2_tracker.json` ghi hệ "BLOCK+PLACE+X3b (v6, chọn cho A24)": 392 / 362 / 30, tập ≥ 2 = 204 / 198, độ phủ 0,589 (ĐÃ KIỂM).
- Kiểm chéo: 0,589 × 1.055 = 621 = 392 + 204 + 25. Khớp. SUY LUẬN (phép tính).
- v5: tập 1 phường 22/23 [R-63]. v4 (tổ hợp A21): 28 dòng, 25 đúng; X3a: 34 dòng, 28 đúng [R-62]. Khoảng "0,82–0,89" là số của v4, không phải v6.
- Ước lượng "30–35 dòng" của 73b không có nguồn. Số thật (25) nhỏ hơn, nhưng độ chính xác thật (0,96) cao hơn. Bẫy 1 vì vậy **mạnh hơn** cả hai báo cáo đã ước.

### 2.3 "≈ 41% không có bằng chứng"

- 1 − 0,589 = 0,411 là tỷ lệ dòng **không có câu trả lời** (cả đơn lẫn tập), không phải không có bằng chứng.
- Ví dụ trên A19: 14 dòng `MULTI` chạm ≥ 4 phường có hình học mà vẫn bị từ chối; 107 dòng thiếu đa giác vẫn có thể có điểm chỉ mục; mọi dòng không đường đều có phường cũ chính [R-60].
- Hệ quả: N_ev ≈ 1.120 của 73b không có nguồn. Cổng "bằng chứng rỗng" phải đếm trực tiếp trên dump.

## 3. Số sai hoặc không có nguồn trong 73b

| Chỗ | 73b ghi | Đúng / nguồn |
|---|---|---|
| 7.3 | Tập 1 phường tập phát triển "30–35 dòng, 0,82–0,89" [R-62, R-64] | 25/24 [68p, tracker]; R-64 không có số này |
| 7.3 | "trên A19 lọc ≤ 1 điểm giảm 7 lỗi, mất 26 đúng [R-62]" | Đây là tập gộp TB729 + A15 + A19 (lỗi 20 → 13, đúng −26), không phải riêng A19 [R-62 mục 4] |
| 1, 2.2, 7.1 | ≈ 41% dòng không bằng chứng; N_ev ≈ 1.120 | Không có nguồn; nhầm với 1 − độ phủ thông tin (2.3) |
| 2.2 x4 | `hn_axis_match` từ `head` | `head` là chuỗi; HN ở `L.he` (D5) |
| 4.3 | Phân vị trọng số cụm "Barber et al., 2023" | Sai bài (D8) |
| 5 | Trung bình 4 mô hình "đảm bảo cùng phân phối hữu hạn mẫu theo lý thuyết cross-conformal của Vovk 2015" | Bản arXiv của Vovk kiểm tính hợp lệ **bằng thực nghiệm**, không chứng minh (TÓM TẮT, kết quả tìm web). Không nên viết "đảm bảo" |
| 7.3 | Xác suất 55% / 35% cho hai kịch bản | Không có căn cứ định lượng; chấp nhận được nếu ghi SUY LUẬN (đã ghi) |

Các số khác của 73b (392/362/30, 202/200, 292/264/28, 181/175, 25/23, 27/31, 93/95, 14/20, 16/16, 443/963, −23 đúng p = 0,0005, PLACE 17/20, B1-BLOCK 7/9) khớp báo cáo gốc [R-59, R-60, R-64, R-66] (ĐÃ KIỂM).

## 4. Trích dẫn trong 73b (kiểm tồn tại ngày 15/11/2026)

| Bài | Kết quả |
|---|---|
| Geifman & El-Yaniv 2017, arXiv:1705.08500 | Có (academic-search) |
| El-Yaniv & Wiener 2010, JMLR 11:1605–1641 | Có (jmlr.org, tìm web) |
| Vovk, Gammerman, Shafer 2005, DOI 10.1007/b106715 | Có DOI; bản ghi không liệt kê tác giả |
| Vovk 2015, Cross-conformal predictors, DOI 10.1007/s10472-013-9368-4 | DOI đúng. **arXiv sai:** 1208.0805 là bài khác (mã nhóm). Đúng là arXiv:1208.0806 |
| Sadinle, Lei, Wasserman, JASA 2019, 114(525):223–234, DOI 10.1080/01621459.2017.1395341 | Có, khớp |
| Tibshirani et al. 2019, arXiv:1904.06019 | Có |
| Romano, Sesia, Candès 2020, arXiv:2006.02544 | Có |
| Angelopoulos et al. 2022, arXiv:2208.02814 | Có |
| Barber et al., Ann. Statist. 51(2):816–845, 2023, DOI 10.1214/23-AOS2276 | Có, khớp |
| "Lee, J., Lei, J., Wasserman, L. (2023)", arXiv:2306.06342 | **Sai tác giả.** Đúng là Lee Y., Barber R. F., Willett R. Nhãn "(Clustered Conformal)" do 73b tự thêm |
| Zadrozny & Elkan 2002, DOI 10.1145/775047.775151 | Có |
| Guo et al. 2017, arXiv:1706.04599 | Có |
| Platt 1999 | Không có DOI; không kiểm được bằng academic-search |
| McFadden 1974, Frontiers in Econometrics, 105–142 | Có (tìm web; một số nguồn ghi bản in lại 1973) |
| Train 2009 (2nd ed.), DOI 10.1017/CBO9780511805271 | **DOI và lần in lệch:** DOI này là bản 2001 (lần in 1) |
| Cameron, Gelbach, Miller 2008; Cameron & Miller 2015 (DOI 10.3368/jhr.50.2.317); MacKinnon & Webb 2017 | Có cả ba |

Không có trích dẫn bịa hoàn toàn. Có ba lỗi siêu dữ liệu: arXiv Vovk 2015, tác giả Lee 2023, lần in Train.

## 5. Điểm 73b có mà 73a thiếu, đáng đưa vào tổng hợp

1. **So ở cùng số câu đơn** (vế thứ hai của a1), bên cạnh so ở cùng rủi ro của 73a. Ghép cặp, dễ đọc. Phải áp với PRIMARY+S1.
2. **Kiểm định trên hiệu dụng `U_g = đúng − 9 × lỗi`** theo cụm. Ở trần r₀ = 0,10, một lỗi đổi được 9 câu đúng. Một thống kê kiểm cả hai vế, thay cho cặp "Δ đúng có p + Δ lỗi theo ngưỡng". Nên làm kiểm định phụ, khai báo trước.
3. **Cổng độ trải cụm (G-F4):** bể dòng tranh chấp và lỗi có dấu hiệu phải nằm ở ≥ 10 cụm. 73a có G5 (phân bố cỡ cụm) nhưng không đếm độ trải của chính bể có thể đổi.
4. **Chẩn đoán "một tín hiệu thống trị":** nếu > 92% dòng có bằng chứng chỉ có một đặc trưng khác 0, thì N1 chỉ là biến đổi đơn điệu của luật. Nên báo tương quan hạng giữa `p_top` của N1 và thứ tự ưu tiên của PRIMARY.
5. **Ràng buộc `β(tên dự án) ≤ β(tên thường)`.** Rẻ, đúng hướng với 14/20 so với 16/16 [R-59].
6. **So đẳng trương (PAV) với nhiệt độ bằng Brier ngoài fold**, chỉ để chẩn đoán.

## 6. Sửa trong 73a (ghi ở đây, không sửa 73a)

1. **Tập 1 phường tập phát triển v6 = 25 dòng, 24 chứa đáp án** [68p, tracker], không phải "chưa báo". Tập ≥ 2 kèm X3b = 204 / 198, không phải 202 / 200 (số không có X3b).
2. **Số gộp sửa theo:** tập ≥ 2 = 204 + 181 = 385, chứa đáp án 198 + 175 = 373 (0,969), không phải 383/375 (0,979). Tập 1 phường gộp 50/47. Bẫy 1 = +47 đúng / +3 lỗi. PRIMARY+S1 gộp ≈ 734 / 673 / 61, rủi ro ≈ 0,083. Đây là `r` để so (a′). SUY LUẬN (cộng hai bộ; số ngoài fold trên tập gộp mới sẽ khác).
3. **Cross-fit trong 73a mục 6.3:** bỏ ý "gần với cross-conformal". Cross-conformal được kiểm bằng thực nghiệm, không chứng minh. Bảo đảm K-fold có ở jackknife+ / CV+ [Barber 2019, tóm tắt]. Cách cross-fit của 73a vẫn giữ, nhưng là SUY LUẬN.
4. **Thêm vào tiêu chí (a′):** vế so ở cùng số câu đơn; kiểm định phụ trên `U_g`. Thêm cổng độ trải cụm (≥ 10 cụm) vào G2 và G4; thêm chẩn đoán tương quan hạng (mục 5.4).
5. **Thêm ràng buộc** β(x7) ≤ β(x6) vào 73a mục 3.2.
6. **Tài liệu tham khảo cần bổ sung:** El-Yaniv & Wiener 2010 (JMLR 11); Vovk 2015, DOI 10.1007/s10472-013-9368-4 (arXiv:1208.0806); Sadinle et al. JASA 2019 (bản đăng của arXiv:1609.00451); Cameron & Miller 2015. Barber "beyond exchangeability" ghi Ann. Statist. 2023, DOI 10.1214/23-AOS2276.
7. **Dự báo của 73a không đổi về hướng.** Bẫy 1 mạnh hơn đã ước, nên kết luận "N1 khó vượt PRIMARY+S1" càng vững.
