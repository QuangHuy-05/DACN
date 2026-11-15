# 73d. Phản biện của Gemini đối với 73a

**Ngày:** 15/11/2026. **Vai:** Phiên nghiên cứu (Gemini). **Căn cứ:** So sánh đối chiếu nguyên văn `73a` (Opus) và `73b` (Gemini) tại commit `8d522ed`. Mọi trích dẫn bài báo khoa học dưới đây đều ghi `[CHƯA KIỂM]`.

---

## 1. Chỗ trùng nhau giữa 73a và 73b

Hai bản thiết kế độc lập hội tụ gần như tuyệt đối ở 5 trụ cột phương pháp:
1. **Mô hình Tầng 1:** Cùng chọn **Conditional Logit** (McFadden, 1974 [CHƯA KIỂM]; Train, 2001/2009 [CHƯA KIỂM]) — tức softmax trên tập ứng viên $C_i$ có kích thước biến thiên — với **$d = 8$ đặc trưng mức ứng viên**, **ràng buộc dấu** và **phạt $L_2$**, giải bằng Projected Newton-Raphson trong `numpy` thuần.
2. **Hiệu chỉnh Tầng 2:** Cùng dùng **Temperature Scaling** (1 tham số nhiệt độ $T > 0$, Guo et al., 2017 [CHƯA KIỂM]) khớp ngoài fold làm bộ hiệu chỉnh chính để bảo toàn thứ hạng; cùng xếp Isotonic Regression (Zadrozny & Elkan, 2002 [CHƯA KIỂM]) làm đối chứng phụ vì số lỗi nhỏ (~58 lỗi) gây bậc nhảy thô.
3. **Giao thức Nested OOF 5×4 theo cụm:** Cùng chia $K = 5$ fold ngoài theo cụm `MaPhuongXaMoi`, cross-fit 4 fold trong để lấy logit sạch chọn $(T, \text{ngưỡng})$, và lấy trung bình 4 mô hình con khi suy diễn lên fold ngoài mà không huấn luyện lại (Vovk, 2015 [CHƯA KIỂM]; Barber et al., 2019 [CHƯA KIỂM]).
4. **Đo ECE và Mondrian theo tầng bằng chứng:** Cùng dùng **5 nhóm đồng đều cỡ mẫu (Equal-Mass Bins)** kèm xử lý chệch mẫu hữu hạn (Roelofs et al., 2020 [CHƯA KIỂM]) và ràng buộc độ lệch tự tin $\le 0,03$ tại bin quyết định đơn. Cùng bác bỏ Conformal Risk Control chuẩn (Angelopoulos et al., 2022 [CHƯA KIỂM]) do tỷ lệ lỗi chọn lọc không đơn điệu theo ngưỡng. Cùng chia **3 nhóm Mondrian theo tầng bằng chứng** (có đường + hình học / có đường thiếu hình học / không đường) thay vì theo nguồn để chuyển giao sang tập nông thôn C1 (Vovk et al., 2005 [CHƯA KIỂM]; Tibshirani et al., 2019 [CHƯA KIỂM]).
5. **Chẩn đoán 3 lỗi của Tiêu chí Kế hoạch 69:** Cùng chỉ ra: (i) dư địa rủi ro từ $0,0848$ lên $0,10$ cho phép tăng câu đúng giả tạo; (ii) hiệu ứng chọn lọc ở tiêu chí (b) khi rút tập 2 phường dễ thành câu đơn làm phần còn lại khó hơn (cùng sửa bằng cách đo trên **tập dòng cố định $R_{\text{set}}$** của `PRIMARY`); (iii) nhiễu rời rạc ở tiêu chí (d) trên các bộ thành phần nhỏ.

---

## 2. Chỗ khác nhau và đánh giá bên nào đúng

1. **Cổng bằng chứng rỗng (`No-Evidence Gate` của 73b) vs. Đưa tiên nghiệm phường chính (`main_ik`, $x_5$ của 73a) vào mọi dòng:**
   - *Khác biệt:* `73a` đưa `main_ik` vào mọi dòng và tính ECE trên toàn bộ dòng $|C_i| \ge 2$. `73b` chặn ~41% dòng không có bằng chứng ở `No-Evidence Gate` ($S_i = \emptyset$) và chỉ tính ECE trên tập có bằng chứng $\mathcal{I}_{\text{ev}}$.
   - *Đánh giá:* **73b đúng về vùng tính ECE và cổng chặn; 73a chỉ đúng nếu giới hạn `main_ik` trong $\mathcal{I}_{\text{ev}}$.** Trên ~800 dòng không có bằng chứng đường/đối tượng/tên cũ, `main_ik` chỉ đạt $0,351\text{--}0,485$ [R-58] nên không bao giờ đủ ngưỡng đơn $0,90$ hay tập $\ge 0,95$. Nếu đưa ~800 dòng này vào mô hình và tính ECE như `73a`, xác suất $\hat{p}_{\text{top}} = \frac{e^{\beta_5}}{e^{\beta_5} + |C_i| - 1}$ sẽ lấp đầy 2 bin thấp nhất của ECE, làm loãng $\text{ECE}_5$ và che khuất sai số hiệu chỉnh trên ~1.120 dòng có bằng chứng thật.
2. **Tương tác xác nhận hình học ở mức dòng ($M_i$ của 73a) vs. mức ứng viên ($x_3$ của 73b):**
   - *Khác biệt:* `73a` tách chỉ mục theo cờ mức dòng $M_i \in \{0, 1\}$ (`geometry_measurable`). `73b` dùng chỉ báo xác nhận ở mức ứng viên $x_3 = \mathbb{I}[\text{cnt\_idx}_{i,c} > 0 \wedge \text{geom\_len}_{i,c} > 0]$.
   - *Đánh giá:* **73b đúng về bản chất vật lý của tương tác tại ứng viên $c$, còn 73a đúng khi tách riêng dòng thiếu đa giác ($M_i = 0$).** Cần ghép cả hai (xem Mục 3.1 và Mục 6).
3. **Cách dựng tập dự đoán: LAC + chặn $|S_i| \le |C_i| - 1$ (73a) vs. APS + biên độ $\delta_{\text{margin}}$ (73b):**
   - *Khác biệt:* `73a` dùng LAC $\{k : p_{i,k} \ge \lambda\}$ (Sadinle et al., 2016/2019 [CHƯA KIỂM]) và bắt buộc $|S_i| \le \min(3, |C_i| - 1)$. `73b` dùng tổng tích lũy APS (Romano et al., 2020 [CHƯA KIỂM]) và thêm điều kiện $\tilde{p}_{(1)} - \tilde{p}_{(2)} \ge 0,15$ cho câu đơn.
   - *Đánh giá:* **73a đúng hơn ở cả hai điểm.** Thứ nhất, khi $\tilde{p}_{(1)} \ge t \ge 0,75$ thì $\tilde{p}_{(1)} - \tilde{p}_{(2)} \ge 2t - 1 \ge 0,50$, nên $\delta_{\text{margin}} = 0,15$ của `73b` là thừa. Thứ hai, với $|C_i| \in \{2, 3\}$, xuất tập $|S_i| = |C_i|$ không giảm chút mơ hồ nào ($g = \log_2(|C_i|/|S_i|) = 0$); ràng buộc $|S_i| \le |C_i| - 1$ của `73a` chặn triệt để lỗi phồng độ phủ này.
4. **Trọng số cụm và kiểm định đổi dấu:**
   - *Khác biệt:* `73b` dùng trọng số cụm $w_i = 1/\sqrt{n_g}$ trong hàm mục tiêu, phân vị cụm (Barber et al., 2023 [CHƯA KIỂM]) và kiểm định đổi dấu trên điểm thưởng phạt lỗi $U_g = \text{đúng}_g - 9\cdot\text{lỗi}_g$. `73a` giữ trọng số đều theo dòng, kiểm định đổi dấu trên $\Delta(\text{đúng})$ kèm trần số đếm $\Delta(\text{lỗi}) \le \max(2; 0,10\cdot\Delta\text{đúng})$ (Canay et al., 2017 [CHƯA KIỂM]).
   - *Đánh giá:* **Cách của 73a ở tiêu chí (a′) đơn giản và khớp quy ước C4 [R-66] hơn**, nhưng hàm $U_g$ của `73b` nên giữ làm chỉ số phụ khi hai hệ lệch nhau 1–3 lỗi do bước nhảy rời rạc của lưới ngưỡng $t$.

---

## 3. Số hoặc lập luận trong 73a sai hoặc thiếu căn cứ

1. **Lỗi ánh xạ số liệu `[R-60]` vào công thức đặc trưng $x_3, x_4$ (Mục 3.2 của 73a):**
   - `73a` định nghĩa $x_3 = \text{log1p}(\text{support}_{i,k}) \cdot M_i$ (dẫn `93/95` [R-60]) và $x_4 = \text{log1p}(\text{support}_{i,k}) \cdot (1 - M_i)$ (dẫn `27/31` [R-60]), trong đó $M_i = 1$ nếu dòng đo được hình học (`geometry_measurable`, tức phường mới có đủ đa giác cũ v6).
   - **Vì sao sai:** Trong `[R-60]`, sự khác biệt giữa `93/95` (98%) và `27/31` (87%) là việc **tên đường của dòng đó có hình học đường (way) giao với đa giác ứng viên hay không (`lengths[50] > 0`)**, chứ không phải dòng đó có bị thiếu đa giác v6 ($M_i = 0$) hay không! Phần lớn các dòng trong `27/31` vẫn thuộc các phường có đủ đa giác ($M_i = 1$), nhưng con đường chỉ có điểm địa chỉ (`support > 0`) mà không có way hình học (`lengths[50] == 0`). Với công thức của `73a`, mọi dòng này đều có $M_i = 1$ nên bị gộp chung vào $x_3$ cùng với nhóm `93/95`, làm mất hoàn toàn khả năng chiết khấu "chỉ mục không hình học" (thay thế X2) mà `73a` nhắm tới.
2. **Suy luận "cụm nhỏ nên phụ thuộc trong cụm yếu" và đề xuất rút 1 dòng/cụm (Mục 2.1, 4, 5.3 của 73a):**
   - Dựa trên trung bình $1.055/511 = 2,06$ và $875/533 = 1,64$ dòng/cụm, `73a` kết luận phụ thuộc trong cụm nhẹ, hệ số thiết kế gần 1, và đề xuất rút 1 dòng/cụm (Dunn et al., 2018 [CHƯA KIỂM]) cho bản chứng nhận tập mà "mất ít dòng".
   - **Vì sao thiếu căn cứ:** Trung bình thấp là do hàng trăm cụm chỉ có 1 dòng, trong khi các dòng tranh chấp (`MULTI` / tập $\ge 2$) tập trung dày đặc ở một số ít cụm đô thị lớn (chính `[R-44, R-54]` ghi nhận hiệu ứng toàn bộ thường dồn vào $\le 3\text{--}5$ cụm). Nếu rút 1 dòng/cụm trên các cụm phát tập, hệ sẽ cắt bỏ đa số dòng ở các cụm đô thị lớn và làm chệch mẫu hiệu chỉnh về phía các cụm dễ cỡ 1.
3. **Mâu thuẫn khi loại bỏ tín hiệu số nhà / trục đường khỏi mô hình chính M1 (Mục 2.2 vs 3.2 của 73a):**
   - Ở Mục 2.2, `73a` chứng minh rất đúng rằng trên 91 dòng `MULTI`, tỷ lệ độ dài một mình chỉ đạt top-1 `0,53–0,60` [R-60, R-62], nên muốn có câu đơn mới bắt buộc phải nhờ điểm chỉ mục và điểm địa chỉ/chẵn lẻ (15/91 dòng). Nhưng ở Mục 3.2, `73a` lại bỏ hẳn điểm khớp dải số nhà trên trục đường (`VOTE-AXIS` / `hn_axis`) và đẩy điểm chẵn/lẻ sang bản mở rộng phụ `M1+H`.

---

## 4. Điểm 73a có mà 73b thiếu

1. **Phát hiện "Bẫy 1" (`PRIMARY+S1`):** Chỉ ra việc `PRIMARY` chưa tính tập-1 X3b (25 dòng / 23 đúng ở A24 [R-66]; 28 dòng / 25 đúng ở dev v4 [R-62]) vào câu đơn, nên mọi mô hình gộp tập-1 vào câu đơn sẽ được cộng không công ~48 câu đúng nếu so với `PRIMARY` gốc.
2. **Mô hình đối chứng `M0` (Hiệu chỉnh bảng theo loại câu trả lời của luật):** Bắt buộc có `M0` (Gupta et al., 2020 [CHƯA KIỂM]) để tách bạch lợi ích của "học trọng số kết hợp" so với việc chỉ gắn xác suất thực nghiệm cho từng nhánh luật sẵn có.
3. **Kiểm tra chuyển giao "Bỏ-một-nguồn" (giữ TB729 làm tập thử — Tiêu chí `e′`):** Thử nghiệm sát nhất để kiểm tra độ bền của N1 trước khi áp lên tập nông thôn C1.
4. **Chi tiết hóa loại `PLACE` và nguồn gốc đa giác khớp tên (`namematch_k`):** Tách 5/5 lỗi `PLACE` ở nhóm `quarter/suburb/residential` [R-62] và 7/8 lỗi mới của X6 ở đa giác khớp tên [R-63, R-69] chính xác hơn nhiều so với cờ `AT_RISK` thô (443/963 đa giác [R-64]) trong `73b`.
5. **Tách cờ thiếu đa giác $M_i = 0$ (`WARD_INCOMPLETE_OLD_POLYGONS`) và Cổng G0:** Chặn rủi ro đọc nhầm "thiếu đa giác" thành `geom_len = 0` và nhắc điều kiện tiên quyết B0 [R-70].

---

## 5. Những điểm 73b rút lại hoặc sửa đổi (Đặc biệt về dự báo +16 đến +24 câu đúng)

1. **Đính chính dự báo `+16 đến +24 câu đúng đơn` khi so với `PRIMARY+S1`:**
   - Trong Mục 7.3 của `73b`, dự báo tăng **+16 đến +24 câu đúng** (từ 626 lên ~642–650 câu) được tính so với `PRIMARY` gốc (626 đúng / 58 lỗi), trong đó nguồn tăng lớn nhất được chúng tôi ghi rõ là nạp ~55–60 dòng **tập 1 phường X3b (~48 đúng)** để bù cho việc hạ ~25–30 dòng đơn yếu xuống tập 2 phường (mất ~18–22 đúng, giảm ~7–10 lỗi).
   - **Hoàn toàn đồng ý với 73a:** Tập 1 phường thực chất là câu trả lời đơn. Khi đối chiếu công bằng với **`PRIMARY+S1`** (đã cộng sẵn ~48 đúng và ~5 lỗi của tập-1 vào nền, tức nền ~674 đúng / 63 lỗi ở rủi ro $\approx 0,0855$), khoản +48 câu đúng từ tập-1 bằng 0.
   - Khi đó, tại **cùng mức rủi ro với `PRIMARY+S1`**, N1 chỉ còn lãi ròng từ phép hoán đổi: hạ ~25 dòng đơn rủi ro cao (`B1-BLOCK`, `PLACE` mờ, chỉ mục 1 điểm thiếu hình học, tập-1 X3b tỷ lệ thấp) xuống tập 2 phường để tiết kiệm **~6–9 lỗi** (mất ~16–20 câu đúng), rồi dùng ngân sách 6–9 lỗi đó nâng cấp các dòng tập $\ge 2$ phường có đồng thuận `geom + idx/hn_axis/B1` và vài dòng `b1_project` có đường phụ trợ lên câu đơn (thu về **~24–34 câu đúng** ở độ chính xác biên ~0,82–0,85).
   - **Dự báo đã sửa của 73b (so với `PRIMARY+S1` ở cùng rủi ro):** $\Delta(\text{câu đúng đơn})$ nằm ở **+4 đến +16 câu (trung vị +9 câu)**; xác suất đạt ngưỡng $\ge +15$ của `(a′)` chỉ khoảng **20–25%** (thống nhất với mức $0\text{ đến }+20$, trung vị $+8$, xác suất 25% của `73a`).
2. **Rút lại 2 chi tiết kỹ thuật trong 73b:**
   - Rút lại quy tắc cho phép mở rộng tập dự đoán sang toàn bộ $C_i$ khi $|C_i| \le 3$ (Mục 4.1 của `73b`); áp dụng ràng buộc $|S_i| \le \min(3, |C_i| - 1)$ của `73a`.
   - Rút lại biến phạt `AT_RISK` thô ($x_8$ của `73b`); thay bằng biến phạt đa giác khớp tên `namematch_k` (`M1+P` của `73a`) và tách loại `PLACE` mờ (`M1+F` của `73a`).

---

## 6. Đề xuất cuối cho bản tổng hợp (73c)

1. **Hệ đối chứng chuẩn:** So sánh bắt buộc với cả **`PRIMARY+S1`** (chuẩn chính cho tiêu chí `a′`) và **`M0`** (chuẩn chính cho hiệu chỉnh `c′`); báo cáo thêm độ lệch so với `PRIMARY` gốc để giữ mạch số liệu với Kế hoạch 69.
2. **Cổng `No-Evidence Gate` + Bộ 9 đặc trưng thống nhất ($\beta \in \mathbb{R}^9$, có ràng buộc dấu và phạt $L_2$):**
   - Giữ `No-Evidence Gate` của `73b`: dòng chỉ có tiên nghiệm `main_ik` mà không có đường/chỉ mục/`B1`/`PLACE` thì từ chối ngay, không đưa vào huấn luyện hay tính ECE.
   - Trên tập có bằng chứng $\mathcal{I}_{\text{ev}}$, hợp nhất bảng đặc trưng của hai bên và **sửa lỗi $M_i$ của 73a** như sau:
     - $x_1 = \text{share}_{i,k} \cdot M_i$ (tỷ lệ độ dài đường); $x_2 = \text{touched}_{i,k} \cdot M_i$ (chạm $\ge 30\text{ m}$).
     - $x_3 = \ln(1 + \text{support}_{i,k}) \cdot \mathbb{I}[\text{len}_{i,k} > 0] \cdot M_i$ (chỉ mục **có hình học đường xác nhận tại ứng viên $k$** — đúng chuẩn 93/95 [R-60]).
     - $x_4 = \ln(1 + \text{support}_{i,k}) \cdot \mathbb{I}[\text{len}_{i,k} = 0] \cdot M_i$ (chỉ mục **không có hình học đường tại $k$** dù đủ đa giác — đúng chuẩn 27/31 [R-60]).
     - $x_5 = \ln(1 + \text{support}_{i,k}) \cdot (1 - M_i)$ (chỉ mục khi dòng thiếu đa giác v6).
     - $x_6 = \text{hn\_axis}_{i,k}$ (điểm khớp dải số nhà / trục đường hoặc điểm cùng chẵn/lẻ từ `L`).
     - $x_7 = \text{name\_clean}_{i,k}$ (`b1_block`); $x_8 = \text{name\_proj}_{i,k}$ (`b1 \ b1_block`, ràng buộc $0 \le \beta_8 \le \beta_7$).
     - $x_9 = \text{place\_clean}_{i,k}$ (`PLACE` loại trừ `quarter/suburb/residential`).
3. **Quy tắc quyết định và Tiêu chí nghiệm thu:**
   - Dùng Nested 5×4 OOF theo cụm `MaPhuongXaMoi` toàn cục + Temperature Scaling $T$.
   - Câu đơn khi $\tilde{p}_{i,(1)} \ge t$ (chọn $t$ ở cùng rủi ro với `PRIMARY+S1`); tập LAC $S_i = \{k : \tilde{p}_{i,k} \ge \lambda_{m(i)}\}$ theo 3 tầng Mondrian bằng chứng, ép $2 \le |S_i| \le \min(3, |C_i| - 1)$.
   - Nghiệm thu theo bộ tiêu chí `(a′), (b1′), (b2′), (c′), (d′), (e′)` của `73a` (với `(c′)` chỉ tính trên $\mathcal{I}_{\text{ev}}$ như `73b`). Chạy cổng đếm trước `G0–G5`; nếu `(a′)` không qua nhưng `(b′)–(e′)` đạt, đóng băng `PRIMARY-v2` gồm câu đơn của `PRIMARY+S1` ghép với xác suất hiệu chỉnh và tập LAC của N1.
