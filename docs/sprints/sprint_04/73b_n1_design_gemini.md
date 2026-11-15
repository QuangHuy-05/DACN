# 73b. Thiết kế N1 (phiên Gemini)

**Ngày:** 15/11/2026. **Vai:** Phiên nghiên cứu độc lập (Gemini). **Căn cứ:** Đề bài `73p` (commit `392f50e`), quyết định 21 [R-24], N1 [R-67b], B2 [R-69].
**Quy ước nhãn nguồn:** `[R-xx]` = số trích từ báo cáo `xx` trong đề bài `73p` [TÓM TẮT]; `[SUY LUẬN]` = tính toán hoặc suy diễn logic từ số đã cho; `[CHƯA KIỂM]` = bài báo khoa học chắc chắn tồn tại nhưng không mở nguồn trực tiếp trong phiên này.

---

## 1. Chẩn đoán cấu trúc bài toán từ số liệu hiện có

1. **Tổng hợp quy mô và điểm vận hành hiện tại (`PRIMARY`):**
   - Tập TB729 + A15 + A19 có 1.055 dòng, 511 cụm; câu đơn đạt 392 / 362 / 30 (độ chính xác 0,923, rủi ro chọn lọc 0,0765 [SUY LUẬN]); tập $\ge 2$ phường có 202 dòng, chứa đáp án 200 (0,990 [SUY LUẬN]); độ phủ thông tin 0,563 (cộng X3b đạt 0,589) [R-64].
   - Tập A24 có 875 dòng, 533 cụm; câu đơn đạt 292 / 264 / 28 (độ chính xác 0,904 [0,869; 0,936], rủi ro 0,0959 [SUY LUẬN]); tập $\ge 2$ phường có 181 dòng, chứa đáp án 175 (0,967 [SUY LUẬN]); tập 1 phường có 25 dòng, chứa đáp án 23 (0,920 [SUY LUẬN]); độ phủ thông tin 0,569 [R-66].
   - Gộp bốn bộ sau B0 có $1.055 + 875 = 1.930$ dòng [TÓM TẮT]. Tổng câu đơn `PRIMARY` là 684 trả lời / 626 đúng / 58 lỗi (độ chính xác gộp 0,9152, rủi ro gộp 0,0848) [SUY LUẬN từ R-64, R-66].
2. **Vì sao chuỗi luật cứng hiện tại bỏ lỡ cơ hội hoặc mất câu đúng:**
   - Ba tín hiệu kiểm chứng (`idx` thiếu hình học: đúng 27/31 = 0,87 so với 93/95 = 0,98 khi có hình học [R-60]; cờ `AT_RISK` trên 443/963 đa giác [R-64]; dấu hiệu dự án trước `B1`: đúng 14/20 = 0,70 so với 16/16 khi không có dự án [R-59]) đều thất bại khi làm **bộ lọc nhị phân cứng** vì cắt bỏ toàn bộ nhánh (X2 mất 26–60 câu đúng [R-62]; lọc `AT_RISK` mất 23 câu đúng so với 2 lỗi, $p = 0,0005$ [R-64]).
   - Tuy nhiên, nếu đưa vào làm **trọng số mềm trong mô hình xác suất**, một dòng `idx` thiếu hình học hoặc `B1` có tên dự án sẽ bị chiết khấu logit: nếu có thêm bằng chứng phụ trợ hoặc $|C_i|$ nhỏ thì vẫn giữ được câu đơn; nếu yếu hơn sẽ tự động rơi xuống **tập 2–3 phường** thay vì bị loại trắng [SUY LUẬN].

---

## 2. Câu 1: Mô hình xác suất ứng viên và lựa chọn đặc trưng

### 2.1. Kiến trúc mô hình: Conditional Logit có ràng buộc dấu + phạt $L_2$ (Tầng 1) ghép hiệu chỉnh nhiệt độ / Platt (Tầng 2)

Với mỗi dòng $i \in \{1, \dots, N\}$ có tập ứng viên $C_i = \{c_{i,1}, \dots, c_{i,m_i}\}$ ($m_i = |C_i|$, trung vị 4 trên A15 và 10 trên Data 07 [R-55, R-09]):

1. **Cổng bằng chứng rỗng (No-Evidence Gate):**
   Nếu mọi ứng viên $c \in C_i$ đều không có tín hiệu nào từ chỉ mục, hình học đường, `B1` hay `PLACE` ($x_{i,c} = \mathbf{0}, \forall c \in C_i$, chiếm $\approx 41\%$ số dòng [SUY LUẬN từ R-64, R-66]), hệ gán trạng thái `NO_EVIDENCE` và **từ chối ngay** ($S_i = \emptyset$). Tuyệt đối không đưa các dòng rỗng vào mô hình để tránh sinh xác suất giả từ `default_key` hay $1/|C_i|$ [SUY LUẬN].
2. **Mô hình Tầng 1 — Sign-Constrained $L_2$ Conditional Logit (McFadden, 1974 [CHƯA KIỂM]):**
   Trên tập các dòng có bằng chứng $\mathcal{I}_{\text{ev}}$ ($N_{\text{ev}} \approx 1.120$ dòng trên 1.930 dòng [SUY LUẬN]), điểm logit của ứng viên $c \in C_i$ là:
   $$z_{i,c}(\beta) = \beta^\top x_{i,c}, \qquad p_{i,c}(\beta) = \frac{\exp(z_{i,c}(\beta))}{\sum_{c' \in C_i} \exp(z_{i,c'}(\beta))}$$
   **Lý do chọn Conditional Logit có ràng buộc dấu thay vì Logistic nhị phân hay Đẳng trương đơn biến:**
   - *Tương thích kích thước tập ứng viên $|C_i|$ tự nhiên:* Khi chỉ có một ứng viên $c_1$ có bằng chứng $z_{i,c_1} = s > 0$ và $|C_i|-1$ ứng viên còn lại có $z_{i,c} = 0$, công thức softmax cho $p_{i,c_1} = \frac{e^s}{e^s + |C_i| - 1} = \sigma(s - \ln(|C_i|-1))$. Tức là Conditional Logit tự động phạt độ khó theo $\ln(|C_i|-1)$ mà không tốn thêm tham số tự do [SUY LUẬN].
   - *Đầu ra là phân phối xác suất hợp lệ trên $C_i$ ($\sum_{c \in C_i} p_{i,c} = 1$):* Phục vụ trực tiếp cho cả quyết định đơn ($\max_c p_{i,c}$) lẫn dựng tập dự đoán Conformal (tổng tích lũy $\sum_{j=1}^k p_{i,(j)}$) trong cùng một khung toán học [SUY LUẬN].
   - *Ràng buộc dấu ($\beta_k \in \mathcal{B}_k$):* Một số lớp rất thưa (trên A24, `PLACE` chỉ có 20 dòng đơn, `B1-BLOCK` có 9 dòng [R-66]). Ràng buộc dấu ($\beta_k \ge 0$ cho bằng chứng thuận, $\beta_k \le 0$ cho cờ rủi ro) kết hợp phạt ridge $\frac{\lambda}{2}\|\beta\|_2^2$ ngăn chặn hiện tượng đảo dấu trọng số do đa cộng tuyến giữa chỉ mục và hình học [SUY LUẬN].

### 2.2. Số lượng đặc trưng an toàn và bảng 8 đặc trưng thiết kế

- **Trần số đặc trưng an toàn:** Trên 1.930 dòng chỉ có ~1.120 dòng có bằng chứng và **58 lỗi đơn** [SUY LUẬN từ R-64, R-66], phân bố trên vài trăm cụm mà hiệu ứng thường dồn vào $\le 3$ cụm [R-44]. Theo quy tắc cỡ mẫu hiệu dụng cho dữ liệu phân cụm (10–15 sự kiện lỗi trên mỗi bậc tự do), chỉ an toàn khi dùng **$d = 8$ đặc trưng** ($\beta \in \mathbb{R}^8$) với phạt $L_2$ [SUY LUẬN].
- **Danh sách 8 đặc trưng mức ứng viên $x_{i,c} \in \mathbb{R}^8$:**

| Mã | Tên đặc trưng | Định nghĩa từ dump (`_collect`, `v6`, `places.pkl`) | Miền giá trị | Ràng buộc dấu | Lý do chọn & căn cứ thực nghiệm |
|---|---|---|---|---|---|
| $x_1$ | `idx_vote_share` | $\frac{\ln(1 + \text{cnt\_idx}_{i,c})}{\sum_{c' \in C_i} \ln(1 + \text{cnt\_idx}_{i,c'})}$ từ `L` | $[0, 1]$ | $\beta_1 \ge 0$ | Tín hiệu chính của `VOTE-AXIS`; lấy $\ln(1+\cdot)$ để một điểm đơn lẻ (1 điểm) có giá trị thấp hơn nhiều điểm [R-62]. |
| $x_2$ | `geom_len_share` | Tỷ lệ độ dài `lines` giao đa giác ứng viên $c$ trên tổng độ dài giao trong $C_i$ | $[0, 1]$ | $\beta_2 \ge 0$ | Biến liên tục cốt lõi của `VOTE-AXIS` và `X3b` (thay ngưỡng cắt cứng $\tau = 0,15$) [R-62, R-64]. |
| $x_3$ | `idx_geom_confirm` | $\mathbb{I}[\text{cnt\_idx}_{i,c} > 0 \wedge \text{geom\_len}_{i,c} > 0]$ | $\{0, 1\}$ | $\beta_3 \ge 0$ | Tương tác xác nhận: có hình học đạt 93/95 = 0,98 so với 27/31 = 0,87 khi thiếu hình học [R-60]; tránh mất 26–60 câu đúng của X2 [R-62]. |
| $x_4$ | `hn_axis_match` | Điểm khớp dải số nhà / trục đường (`head` / `VOTE-AXIS` trong `L`) cho $c$ | $[0, 1]$ | $\beta_4 \ge 0$ | Phân giải đường đi qua nhiều phường cũ khi cả $x_1, x_2$ đều chia phiếu [R-62]. |
| $x_5$ | `b1_clean` | $\mathbb{I}[c \text{ khớp tên cũ trong } b1 \wedge \neg\text{project\_flag}]$ | $\{0, 1\}$ | $\beta_5 \ge 0$ | Tên đơn vị cũ không có dấu hiệu dự án đạt 16/16 = 1,00 trên tập thử [R-59]. |
| $x_6$ | `b1_project` | $\mathbb{I}[c \text{ khớp tên cũ trong } b1 \wedge \text{project\_flag}]$ | $\{0, 1\}$ | $0 \le \beta_6 \le \beta_5$ | Tên sau dấu hiệu dự án vẫn đúng 14/20 = 0,70 [R-59]; giữ trọng số dương nhỏ để kết hợp với $x_2$ thay vì chặn cứng. |
| $x_7$ | `place_score` | Điểm khớp đối tượng có tên OSM (`PLACE` / X1, trọng số theo loại trong `places.pkl`) | $[0, 1]$ | $\beta_7 \ge 0$ | Tín hiệu `PLACE` đạt 17/20 = 0,85 trên A24 [R-66]; cần trọng số thấp hơn `STREET` (240/263 = 0,913) [R-66]. |
| $x_8$ | `at_risk_penalty` | $\mathbb{I}[\text{AT\_RISK}(c) \wedge \text{cnt\_idx}_{i,c} = 0 \wedge \text{geom\_len}_{i,c} > 0]$ | $\{0, 1\}$ | $\beta_8 \le 0$ | Đa giác khớp tên có cờ `AT_RISK` (443/963 đa giác); phạt nhẹ khi chỉ có hình học mà thiếu chỉ mục để không mất 23 câu đúng [R-64]. |

*(Lưu ý: Không đưa `default_key` làm đặc trưng dương để tránh mô hình đoán mò khi bằng chứng yếu. Cờ `AT_RISK` trích một lần từ `src/evaluation/t2_x6_polygons.py` thành bảng tra `ward_old_key -> is_at_risk` trước khi chạy [TÓM TẮT]).*

### 2.3. Thuật toán huấn luyện bằng `numpy` thuần (Projected Newton-Raphson)

Hàm mục tiêu cực tiểu hóa Negative Log-Likelihood có trọng số cụm ôn hòa $w_i = 1 / \sqrt{n_{g(i)}}$ (ngăn cụm lớn thống trị gradient) và phạt $L_2$:
$$\mathcal{L}(\beta) = -\sum_{i \in \mathcal{I}_{\text{ev}}} w_i \left( \beta^\top x_{i,y_i} - \ln \sum_{c \in C_i} \exp(\beta^\top x_{i,c}) \right) + \frac{\lambda}{2} \|\beta\|_2^2$$
Với $d = 8$, gradient $g(\beta) \in \mathbb{R}^8$ và Hessian $H(\beta) \in \mathbb{R}^{8 \times 8}$ có dạng đóng:
$$g(\beta) = -\sum_{i \in \mathcal{I}_{\text{ev}}} w_i (x_{i,y_i} - \bar{x}_i) + \lambda \beta, \qquad H(\beta) = \sum_{i \in \mathcal{I}_{\text{ev}}} w_i \sum_{c \in C_i} p_{i,c} (x_{i,c} - \bar{x}_i)(x_{i,c} - \bar{x}_i)^\top + \lambda I_8$$
trong đó $\bar{x}_i = \sum_{c \in C_i} p_{i,c} x_{i,c}$. Ở mỗi bước lặp $t = 1, \dots, 25$:
1. Giải hướng Newton $d_t = -\text{np.linalg.solve}(H(\beta_t), g(\beta_t))$.
2. Tìm bước $\eta \in \{1, 0.5, 0.25, \dots\}$ (Armijo backtracking) với phép chiếu $\Pi_{\mathcal{B}}(\beta_t + \eta d_t)$ bằng `np.clip` ($\beta_{1..7} \ge 0$, $\beta_6 \le \beta_5$, $\beta_8 \le 0$).
3. Toàn bộ vòng lặp hội tụ sau $< 20$ bước ($\approx 3$ ms trong `numpy`) [SUY LUẬN].

---

## 3. Câu 2: Đo và kiểm sai số hiệu chỉnh khi dữ liệu theo cụm

1. **Hiệu chỉnh hậu nghiệm Tầng 2 (Post-hoc Calibration):**
   - **Cho toàn phân phối ứng viên $\tilde{p}_{i,c}$:** Khớp một tham số nhiệt độ $T > 0$ (Guo et al., 2017 [CHƯA KIỂM]) trên logit ngoài fold: $\tilde{p}_{i,c} = \text{softmax}_c(z_{i,c} / T)$ bằng tìm kiếm lưới 1D `T = np.linspace(0.25, 4.0, 151)` tối thiểu hóa NLL có trọng số cụm. Vì $T$ là vô hướng dương, thứ hạng ứng viên $\tilde{p}_{i,(1)} \ge \tilde{p}_{i,(2)} \ge \dots$ được bảo toàn tuyệt đối và không bao giờ quá khớp cụm [SUY LUẬN].
   - **Cho xác suất đúng của ứng viên dẫn đầu $\hat{p}_i = \tilde{p}_{i,(1)}$:** So sánh thêm bộ hiệu chỉnh đơn điệu PAV (Pool-Adjacent-Violators Isotonic, Zadrozny & Elkan, 2002 [CHƯA KIỂM]) có làm trơn Laplace $\frac{k + 0.5}{n + 1.0}$ ở từng bậc để kiểm tra độ lệch phi tuyến. Nếu PAV không giảm Brier score ngoài fold có ý nghĩa thống kê so với Temperature Scaling, giữ $\hat{p}_i = \tilde{p}_{i,(1)}$ từ Temperature Scaling làm điểm chính để tránh bậc nhảy rời rạc [SUY LUẬN].
2. **Cách đo và kiểm sai số hiệu chỉnh theo cụm:**
   - **Chỉ tính trên tập dòng có bằng chứng $\mathcal{I}_{\text{ev}}$:** Chia $\hat{p}_i$ ($i \in \mathcal{I}_{\text{ev}}$) thành $M = 5$ nhóm theo phân vị đồng đều cỡ mẫu (**Equal-Mass Quantile Bins** $B_1, \dots, B_5$, mỗi bin $\approx 224$ dòng). Không dùng bin chia đều khoảng $[0, 1]$ vì $\hat{p}_i \ge 1/|C_i|$ khiến các bin dưới gần rỗng [SUY LUẬN].
   - **Hai thước đo ECE song hành:**
     $$\text{ECE}_5^{\text{row}} = \sum_{b=1}^{5} \frac{|B_b|}{N_{\text{ev}}} \left| \bar{I}_{B_b} - \bar{p}_{B_b} \right|, \qquad \text{ECE}_5^{\text{cluster}} = \sum_{b=1}^{5} W_b \left| \frac{\sum_{i \in B_b} \tilde{w}_i I_i}{\sum_{i \in B_b} \tilde{w}_i} - \frac{\sum_{i \in B_b} \tilde{w}_i \hat{p}_i}{\sum_{i \in B_b} \tilde{w}_i} \right|$$
     với $I_i = \mathbb{I}[y_i = \hat{c}_{i,(1)}]$ và trọng số cụm đảo $\tilde{w}_i = 1 / n_{g(i)}$.
   - **Kiểm định độ bất định hiệu chỉnh bằng Cluster Bootstrap:** Lấy mẫu có hoàn lại $G$ cụm ($B = 2.000$ lần). Vì $\text{ECE}_5$ là tổng giá trị tuyệt đối nên bị chệch dương (upward finite-sample bias) khi số lỗi nhỏ; do đó cần báo cáo thêm **Độ lệch có dấu trên vùng chọn đơn** $\Delta_{\text{sel}} = \frac{1}{|S_{\text{single}}|} \sum_{i \in S_{\text{single}}} (\hat{p}_i - I_i)$ kèm khoảng tin cậy 95% theo cụm (yêu cầu $|\Delta_{\text{sel}}| \le 0,025$) [SUY LUẬN].

---

## 4. Câu 3: Quy tắc quyết định, Selective Risk Control và Mondrian Conformal dưới dịch chuyển phân phối

### 4.1. Quy tắc quyết định 3 nhánh (Đơn / Tập 2–3 phường / Từ chối)

Với dòng $i \in \mathcal{I}_{\text{ev}}$, sắp xếp các ứng viên theo xác suất đã hiệu chỉnh giảm dần $\tilde{p}_{i,(1)} \ge \tilde{p}_{i,(2)} \ge \dots \ge \tilde{p}_{i,(m_i)}$:

1. **Nhánh 1 — Trả lời đơn ($|S_i| = 1$):**
   Xuất $S_i = \{\hat{c}_{i,(1)}\}$ nếu thỏa đồng thời ngưỡng tự tin và biên độ:
   $$\tilde{p}_{i,(1)} \ge \lambda_{\text{single}} \quad \text{và} \quad \tilde{p}_{i,(1)} - \tilde{p}_{i,(2)} \ge \delta_{\text{margin}} \quad (\text{mặc định } \delta_{\text{margin}} = 0,15)$$
2. **Nhánh 2 — Trả lời tập 2–3 phường ($2 \le |S_i| \le 3$):**
   Nếu dòng không đạt ngưỡng đơn ($\tilde{p}_{i,(1)} < \lambda_{\text{single}}$), xét tập ứng viên khả dĩ $C_i^+ = \{c \in C_i : x_{i,c} \neq \mathbf{0} \text{ hoặc } \text{geom\_len\_share}_{i,c} \ge 0,05\}$ (nếu $|C_i^+| = 1$ và $|C_i| \le 3$, cho phép mở rộng sang $C_i$).
   Dựng tập dự đoán theo quy tắc **Mondrian Adaptive Prediction Sets (APS)** (Romano et al., 2020 [CHƯA KIỂM]) với ngưỡng nhóm Mondrian $1 - \alpha_{m(i)}$:
   $$k_i^* = \min \left\{ k \in \{1, \dots, |C_i^+|\} : \sum_{j=1}^{k} \tilde{p}_{i,(j)} \ge 1 - \alpha_{m(i)} \right\}$$
   - Nếu $k_i^* = 1$ (nhưng $\tilde{p}_{i,(1)} < \lambda_{\text{single}}$): nếu $|C_i^+| \ge 2$ và $\tilde{p}_{i,(2)} \ge 0,08$, ghép thêm ứng viên thứ hai thành tập 2 phường $\{\hat{c}_{i,(1)}, \hat{c}_{i,(2)}\}$ để bảo đảm độ phủ $\ge 0,95$; ngược lại nếu chỉ có duy nhất 1 ứng viên có bằng chứng ($|C_i^+| = 1$), giữ làm tập 1 phường (hoặc gộp vào đơn nếu ngân sách rủi ro cho phép) [SUY LUẬN].
   - Nếu $k_i^* \in \{2, 3\}$: xuất tập $S_i = \{\hat{c}_{i,(1)}, \dots, \hat{c}_{i,(k_i^*)}\}$.
   - Nếu $k_i^* \ge 4$ (hoặc tổng xác suất trên $C_i^+$ không đạt $1 - \alpha_{m(i)}$ trong $\le 3$ phường): chuyển sang **Nhánh 3 — Từ chối** ($S_i = \emptyset$) vì hệ chỉ cho phép tập tối đa 2–3 phường [TÓM TẮT].

### 4.2. Chọn ngưỡng $\lambda_{\text{single}}$ để rủi ro câu đơn $\le 0,10$ và mức bảo đảm

- **Hàm rủi ro chọn lọc thực nghiệm:** $\hat{R}(\lambda) = \frac{\sum_{i \in \mathcal{I}_{\text{ev}}} \mathbb{I}[\tilde{p}_{i,(1)} \ge \lambda \wedge y_i \neq \hat{c}_{i,(1)}]}{\max(1, \sum_{i \in \mathcal{I}_{\text{ev}}} \mathbb{I}[\tilde{p}_{i,(1)} \ge \lambda])}$.
- **Vì sao Conformal Risk Control (CRC) chuẩn không áp thẳng được cho $\hat{R}(\lambda)$:** Trong CRC chuẩn (Angelopoulos et al., 2022 [CHƯA KIỂM]), hàm mất mát $\ell_i(\lambda)$ phải đơn điệu theo $\lambda$ với mẫu số cố định $N$. Với rủi ro chọn lọc, mẫu số $N(\lambda)$ giảm khi $\lambda$ tăng nên $\hat{R}(\lambda)$ không đơn điệu cục bộ và phụ thuộc theo cụm [SUY LUẬN].
- **Quy tắc chọn ngưỡng an toàn có bảo đảm tiệm cận theo cụm (Monotone Safety Margin + Cluster UCB, dựa trên Geifman & El-Yaniv, 2017 [CHƯA KIỂM]):**
  Trên tập hiệu chỉnh ngoài fold $\mathcal{D}_{\text{cal}}$, chọn $\lambda_{\text{single}}$ nhỏ nhất (để tối đa hóa độ phủ đơn) thỏa đồng thời hai điều kiện:
  $$\forall \lambda' \in [\lambda_{\text{single}}, \lambda_{\max}]: \hat{R}_{\text{cal}}(\lambda') \le r_{\text{target}} = 0,088 \quad \text{và} \quad \text{UCB}_{0,85}^{\text{cluster}}(\hat{R}_{\text{cal}}(\lambda_{\text{single}})) \le 0,100$$
  trong đó $\lambda_{\max}$ là phân vị thứ 90 của $\tilde{p}_{i,(1)}$ (đảm bảo mẫu số $\ge 100$ dòng) và $\text{UCB}_{0,85}^{\text{cluster}}$ là phân vị thứ 85 trên 1.000 mẫu Cluster Bootstrap của $\mathcal{D}_{\text{cal}}$. Đặt $r_{\text{target}} = 0,088$ tạo biên độ đệm $0,012$ trước trần $0,10$ để hấp thụ phương sai giữa các fold [SUY LUẬN].

### 4.3. Clustered / Mondrian Conformal và sự đổ vỡ của giả định trao đổi được (Exchangeability)

1. **Giả định trao đổi được (Exchangeability) CHẮC CHẮN VỠ ở 2 tầng [SUY LUẬN]:**
   - *Tầng trong cụm (Intra-cluster):* Các dòng cùng mã phường mới $g$ dùng chung bộ đa giác cũ v6 và mạng lưới đường OSM; nếu một đa giác bị thiếu hoặc gán lệch, mọi dòng trong cụm $g$ cùng sai theo một hướng (không độc lập/trao đổi được ở mức dòng).
   - *Tầng giữa các bộ dữ liệu (Distribution Shift):* TB729 (trụ sở Hà Nội), ngân hàng đô thị (A15/A19/A24), và tập kiểm tra nông thôn sắp tới khác biệt mạnh về cỡ tập ứng viên $|C_i|$ (trung vị 4 ở A15 so với 10 ở Data 07 [R-55, R-09]) và cấu trúc địa chỉ (đô thị giàu tên đường + số nhà; nông thôn thiếu hình học đường OSM, chủ yếu dựa vào tên xã/thôn cũ trong `B1` hoặc `PLACE`). Do đó trao đổi được ở mức cụm cũng vỡ khi sang tập nông thôn [SUY LUẬN].
2. **Giải pháp bằng Clustered Mondrian Conformal (Vovk et al., 2005; Barber et al., 2023; Lee et al., 2023 [CHƯA KIỂM]):**
   Thay vì hiệu chỉnh gộp toàn cục, chia các dòng vào **3 nhóm Mondrian theo cơ chế bằng chứng** (bất biến hơn nhiều so với nguồn dữ liệu):
   - **Nhóm $M_1$ (`CONFIRMED_STREET`):** Có cả chỉ mục và hình học đường đồng thuận ($x_3 = 1$).
   - **Nhóm $M_2$ (`GEOM_OR_IDX_ONLY`):** Chỉ có hình học đường (X3b) hoặc chỉ có chỉ mục ($x_3 = 0, x_1 + x_2 > 0$).
   - **Nhóm $M_3$ (`TEXT_OR_PLACE`):** Không có đường khớp ($x_1 = x_2 = 0$), chỉ dựa vào `B1` ($x_5, x_6$) hoặc `PLACE` ($x_7$) — đây chính là nhóm đại diện cho địa chỉ nông thôn!
   Trong mỗi nhóm Mondrian $m \in \{M_1, M_2, M_3\}$, tính điểm bất tương thích $V_i = \sum_{j : \tilde{p}_{i,(j)} \ge \tilde{p}_{i,y_i}} \tilde{p}_{i,(j)}$ và lấy phân vị $1 - \alpha_m$ ($\alpha = 0,04$ để đạt độ phủ $\ge 0,95$) với **trọng số cụm đảo** $\tilde{w}_i = 1 / n_{g(i)}$ (Cluster-Weighted Quantile, Barber et al., 2023 [CHƯA KIỂM]). Khi sang tập kiểm tra nông thôn, tỷ trọng nhóm $M_3$ tăng vọt nhưng ngưỡng $1 - \alpha_{M_3}$ đã được hiệu chỉnh riêng cho $M_3$, giữ vững độ phủ có điều kiện $\ge 0,95$ miễn là cơ chế lỗi của `B1`/`PLACE` trong $M_3$ ổn định [SUY LUẬN].

---

## 5. Câu 4: Giao thức ngoài fold (Nested Cross-Conformal OOF) không rò rỉ

- **Đơn vị chia fold:** Cụm = `MaPhuongXaMoi` ($K = 5$ fold [R-62, R-65]). Để tránh lệch phân phối giữa 4 bộ (TB729, A15, A19, A24), gom các cụm theo `(bộ_nguồn_chính, bậc_cỡ_cụm)` rồi chia xoay vòng (stratified group K-fold) vào $F_1, \dots, F_5$.
- **Có cần tách tầng huấn luyện và tầng hiệu chỉnh riêng không?**
  **CÓ**, nhưng không được cắt giảm cứng 50% dữ liệu huấn luyện. Nếu dùng cùng 4 fold $\mathcal{D}_{-k}$ vừa khớp $\beta$, vừa chọn $T$ và $(\lambda_{\text{single}}, \alpha_m)$ in-sample, điểm $\tilde{p}_{i,(1)}$ trên $\mathcal{D}_{-k}$ sẽ bị chệch tự tin (optimism bias), làm ngưỡng $\lambda_{\text{single}}$ thấp giả tạo và vượt rủi ro 0,10 trên fold $k$.
- **Giao thức Nested OOF 2 tầng (Cross-Conformal, chỉ tốn $< 0,2$ giây trong `numpy`):**
  Với mỗi fold kiểm tra ngoài $k \in \{1, \dots, 5\}$:
  1. **Tầng trong (Sinh điểm hiệu chỉnh sạch trên 4 fold $\mathcal{D}_{-k}$):** Duyệt qua 4 fold con $j \in \{1, \dots, 5\} \setminus \{k\}$. Ở mỗi lượt $j$, huấn luyện $\hat{\beta}^{(-k,-j)}$ trên 3 fold còn lại ($\approx 60\%$ tổng dữ liệu — hoàn toàn dư cho $d = 8$ biến có phạt $L_2$) và dự đoán logit ngoài fold $z_{i,c}^{\text{oof}(-k)}$ cho mọi dòng $i \in F_j$.
  2. **Tầng hiệu chỉnh và chọn ngưỡng (trên toàn bộ $\mathcal{D}_{\text{cal}} = \mathcal{D}_{-k}$):** Dùng tập logit sạch $\{z_{i,c}^{\text{oof}(-k)}\}_{i \in \mathcal{D}_{-k}}$ (đủ 80% dữ liệu, 0% rò rỉ in-sample) để khớp nhiệt độ $T^{(-k)}$, ngưỡng đơn $\lambda_{\text{single}}^{(-k)}$ và 3 ngưỡng Mondrian $\alpha_{m}^{(-k)}$.
  3. **Tầng suy diễn lên fold $k$:** Lấy trung bình trọng số của 4 mô hình con $\bar{\beta}^{(-k)} = \frac{1}{4}\sum_{j \neq k} \hat{\beta}^{(-k,-j)}$ (đảm bảo cùng phân phối hữu hạn mẫu với bước 1 theo lý thuyết Cross-Conformal của Vovk, 2015 [CHƯA KIỂM]), áp $T^{(-k)}$, $\lambda_{\text{single}}^{(-k)}$, $\alpha_{m}^{(-k)}$ để xuất kết quả cuối cùng cho fold $k$.

---

## 6. Câu 5: Đánh giá và bảng sửa Tiêu chí khai báo trước (Kế hoạch 69)

### 6.1. Phân tích cấu trúc 4 tiêu chí gốc của Kế hoạch 69

1. **Tiêu chí (a) gốc:** *"Ở rủi ro $\le 0,10$, câu đúng đơn $\ge \text{PRIMARY} + 15$, $p < 0,05$ (đổi dấu theo cụm)."*
   - *Vấn đề 1 (Trượt điểm vận hành):* `PRIMARY` đang ở rủi ro gộp $58/684 = 0,0848$ [SUY LUẬN từ R-64, R-66]. Nếu một hệ chỉ đơn giản hạ ngưỡng để nâng rủi ro từ $0,0848$ lên $0,099$ (nhận thêm ~12 lỗi kèm ~20 câu đúng từ tập 1 phường X3b), nó đạt $+15$ câu đúng chỉ nhờ tiêu hết ngân sách rủi ro $0,10$ chứ không hề xếp hạng tốt hơn `PRIMARY`!
   - *Vấn đề 2 (Cận dưới $p$-value khi ít cụm):* Với 5 cụm khác biệt, $p$ đổi dấu hai phía nhỏ nhất là $0,0625$ [R-54], và hiệu ứng thường dồn vào $\le 3$ cụm [R-44]. Hơn nữa, đổi dấu trên $\Delta(\text{câu đúng})$ không phạt các cụm tăng lỗi.
2. **Tiêu chí (b) gốc:** *"Tập chứa đáp án $\ge 0,95$, cỡ trung bình không lớn hơn PRIMARY."*
   - *Vấn đề (Hiệu ứng chọn lọc — Selection Effect):* Khi N1 nâng cấp các tập 2 phường dễ nhất của `PRIMARY` (nơi 1 ứng viên áp đảo) thành **câu đơn** (cỡ 1), các dòng còn lại ở nhánh tập $\ge 2$ phường sẽ là những dòng khó hơn, khiến cỡ trung bình tính riêng trên nhánh $\ge 2$ có thể tăng nhẹ dù cỡ trung bình trên cùng tập dòng thực tế đã giảm từ 2 xuống 1!
3. **Tiêu chí (c) gốc:** *"Sai số hiệu chỉnh theo 5 nhóm xác suất $\le 0,05$."*
   - *Vấn đề:* Chưa khóa cách chia bin (equal-width sẽ tạo bin rỗng) và tập mẫu tính (nếu gộp ~41% dòng không bằng chứng vào bin 1 sẽ làm loãng ECE giả tạo).
4. **Tiêu chí (d) gốc:** *"Không bộ nào trong bốn bộ giảm độ phủ thông tin quá $0,02$."*
   - *Vấn đề:* Các bộ nhỏ như TB729 hay A15 chỉ có vài trăm dòng; dịch chuyển 4–6 dòng do làm chặt rủi ro đã vượt $0,02$.

### 6.2. Bảng tiêu chí khai báo trước đã sửa

| Mã | Tiêu chí gốc (Kế hoạch 69) | Tiêu chí đã sửa (Đề xuất cho N1) | Lý do sửa đổi về mặt cấu trúc & thống kê |
|---|---|---|---|
| **(a1)** | Ở rủi ro $\le 0,10$, câu đúng đơn $\ge \text{PRIMARY} + 15$ | Ở rủi ro đơn $\le 0,10$, tăng câu đúng đơn $\ge +15$ trên tập gộp 1.930 dòng (hoặc $\Delta\text{Cov}_{\text{correct}} \ge +0,008$ trên tập kiểm tra mới), **VÀ** tại cùng số câu trả lời đơn với `PRIMARY` ($N_{\text{single}} = N_{\text{PRI}}$), số lỗi của N1 $\le$ số lỗi của `PRIMARY`. | Ngăn chặn việc đạt $+15$ câu đúng giả tạo chỉ bằng cách trượt ngưỡng rủi ro từ $0,0848$ lên $0,10$; bắt buộc đường cong risk–coverage của N1 phải trội thực sự tại điểm vận hành của `PRIMARY` [SUY LUẬN]. |
| **(a2)** | $p < 0,05$ (đổi dấu theo cụm) | Kiểm định đổi dấu một phía theo cụm (10.000 hoán vị) trên **điểm thưởng hiệu chỉnh rủi ro** $U_g = \sum_{i \in g} (\mathbb{I}[\text{đúng đơn}] - 9\cdot\mathbb{I}[\text{lỗi đơn}])$ đạt $p < 0,05$ nếu số cụm có thay đổi $G_{\text{diff}} \ge 7$; nếu $G_{\text{diff}} \le 6$, yêu cầu $\ge 85\%$ cụm có $\Delta U_g \ge 0$ và $\text{CI}_{95\%}^{\text{cluster}}(\Delta\text{Correct}) > 0$. | Tại trần rủi ro $r_0 = 0,10$, mỗi lỗi đơn tương đương phạt $-\frac{1-r_0}{r_0} = -9$ câu đúng; kiểm định trên $U_g$ kiểm tra đồng thời cả tăng đúng lẫn giảm sai, và xử lý giới hạn $p_{\min} = 0,0625$ khi $\le 5$ cụm [R-54, R-44]. |
| **(b)** | Tập chứa đáp án $\ge 0,95$, cỡ trung bình $\le \text{PRIMARY}$ | Nhánh tập ($2 \le |S_i| \le 3$) chứa đáp án $\ge 0,95$; cỡ trung bình tính trên **hợp các dòng được trả lời tập của PRIMARY** (gồm cả dòng đã được N1 rút gọn thành câu đơn cỡ 1) $\le$ cỡ trung bình của `PRIMARY`, và cỡ trung bình riêng nhánh tập $2\text{--}3$ phường $\le 2,45$. | Loại bỏ nghịch lý Simpson / hiệu ứng chọn lọc khi các tập 2 phường dễ nhất được N1 rút gọn thành câu đơn (cỡ $2 \to 1$) [SUY LUẬN]. |
| **(c)** | Sai số hiệu chỉnh theo 5 nhóm xác suất $\le 0,05$ | **Equal-Mass 5-bin ECE** tính riêng trên tập dòng có bằng chứng $\mathcal{I}_{\text{ev}}$ đạt $\text{ECE}_5^{\text{row}} \le 0,05$, và độ lệch tuyệt đối tại nhóm đỉnh $B_5$ (vùng quyết định đơn) $|\bar{p}_{B_5} - \bar{I}_{B_5}| \le 0,03$. | Tránh bin rỗng của equal-width và tránh làm nhỏ ECE giả tạo bằng ~41% dòng không có bằng chứng; kiểm soát chặt nhất ở bin quyết định đơn [SUY LUẬN]. |
| **(d)** | Không bộ nào trong 4 bộ giảm độ phủ thông tin quá $0,02$ | Không bộ nào giảm độ phủ thông tin quá $\max(0,02, 5 / N_{\text{bộ}})$; riêng trên tập gộp 1.930 dòng, độ phủ thông tin $\ge \text{PRIMARY}$. | Bảo vệ các bộ thành phần nhỏ khỏi nhiễu rời rạc $\pm 5$ dòng khi cân bằng lại ngưỡng rủi ro giữa các bộ [SUY LUẬN]. |

---

## 7. Câu 6 & 7: Khi nào N1 thất bại, Cổng khả thi đếm trước và Dự báo định lượng

### 7.1. Khi nào N1 chắc chắn không giúp (Cơ chế kết quả âm)

1. **Vùng mù bằng chứng ($\approx 41\%$ số dòng):** Vì N1 dùng chung kho bằng chứng với hệ luật (`L`, `b1`, `place`, `lines`, đa giác v6), N1 **chắc chắn bằng 0** trên mọi dòng không có bằng chứng; N1 không thể nâng trần độ phủ thông tin vượt quá tổng hợp các ứng viên có mặt trong `L + b1 + place + X3b` ($\approx 0,589$ [R-64]) [SUY LUẬN].
2. **Suy biến đơn tín hiệu (Single-Signal Dominance):** Nếu trên $> 92\%$ số dòng có bằng chứng, chỉ có đúng một đặc trưng khác 0 (ví dụ chỉ có $x_2$ hoặc chỉ có $x_7$) và thứ tự độ tin cậy giữa các lớp trùng hoàn toàn với thứ tự ưu tiên cứng của `PRIMARY`, thì hàm softmax $p_{i,c}$ chỉ là phép biến đổi đơn điệu của điểm luật hiện tại. Khi đó đường cong risk–coverage không đổi [SUY LUẬN].
3. **Lỗi bản đồ / đa giác tự tin cao (Irreducible High-Confidence Errors):** Các lỗi đơn trong 58 lỗi hiện tại [SUY LUẬN từ R-64, R-66] sinh ra do OSM gán sai tên đường hoặc đa giác v6 lệch ranh giới thực tế (nhưng có đủ cả chỉ mục lẫn hình học và không mang cờ `AT_RISK`) sẽ nhận $\tilde{p}_{i,(1)} > 0,95$. Không bộ hiệu chỉnh nào tách được các lỗi này khỏi câu đúng [SUY LUẬN].

### 7.2. Bốn cổng khả thi đếm trước (Chạy đọc-chỉ trong 30 phút trước khi hiện thực)

Trước khi bỏ 2–3 ngày viết toàn bộ N1, chạy một script đếm nhanh trên dump `108_run_t2_a21_dev_pooled.py` (1.930 dòng):

| Cổng | Nội dung đếm trước (trên 1.930 dòng tập phát triển) | Ngưỡng qua cổng (Go / No-Go) | Hành động nếu trượt cổng |
|---|---|---|---|
| **G-F1** *(Không nhãn)* | Đếm số dòng có $\ge 2$ đặc trưng trong $\{x_1, \dots, x_8\}$ cùng hoạt động, HOẶC nằm trong vùng biên liên tục của `X3b` ($0,50 \le x_{2,(1)} \le 0,85$). | **$\ge 100$ dòng** trên 1.930 dòng. | Nếu $< 100$ dòng: không cần Conditional Logit 8 biến; chỉ cần bảng tra xác suất 1 biến theo lớp (`lookup_reason` $\times$ $|C_i|$). |
| **G-F2** *(Dùng dev)* | Đếm bể câu đúng tiềm năng ngoài câu đơn `PRIMARY`: tổng số dòng thuộc (tập 1 phường X3b + tập 2 phường X3b có $x_{2,(1)} \ge 0,60$ + dòng `b1_project` bị chặn) mà $\hat{c}_{i,(1)} = y_i$. | **$\ge 30$ câu đúng** tiềm năng. | Nếu $< 25$ câu đúng tiềm năng: tiêu chí (a) `+15 câu đúng đơn` ở rủi ro $\le 0,10$ là bất khả thi về mặt vật lý $\to$ dừng hoặc hạ ngưỡng kỳ vọng xuống $+8$. |
| **G-F3** *(Dùng dev)* | Trong 58 lỗi đơn của `PRIMARY` ($30 + 28$ [R-64, R-66]), đếm bao nhiêu lỗi có ít nhất 1 dấu hiệu rủi ro ($x_3 = 0$ thiếu hình học, $x_8 = 1$ `AT_RISK`, thuộc `PLACE`/`B1-BLOCK`, hoặc $|C_i| \ge 6$). | **$\ge 14 / 58$ lỗi** mang cờ rủi ro. | Nếu $< 10/58$ lỗi mang cờ rủi ro: không thể đẩy lỗi của `PRIMARY` xuống tập 2 phường để giải phóng ngân sách rủi ro. |
| **G-F4** *(Dùng dev)* | Đếm số cụm `MaPhuongXaMoi` khác nhau chứa các dòng trong G-F2 và G-F3. | **$\ge 10$ cụm** độc lập. | Nếu $\le 6$ cụm: kiểm định đổi dấu theo cụm bị chặn bởi sàn $p$ [R-54, R-44] $\to$ bắt buộc dùng nhánh $G_{\text{diff}} \le 6$ của tiêu chí (a2). |

### 7.3. Dự báo định lượng có căn cứ [SUY LUẬN]

Từ số liệu đã biết trên 1.930 dòng:
- **Ngân sách nâng cấp sang câu đơn:** (1) Tập 1 phường X3b trên A24 có 25 dòng với 23 đúng / 2 lỗi (độ chính xác 0,920 [R-66]); trên TB729+A15+A19 có khoảng 30–35 dòng với độ chính xác 0,82–0,89 [R-62, R-64] $\to$ tổng cộng ~55–60 dòng (~48 đúng, ~9 lỗi) [SUY LUẬN]. (2) Các dòng `B1` có dấu hiệu dự án đúng 14/20 = 0,70 [R-59]; những dòng có thêm hình học/chỉ mục phụ trợ đóng góp thêm ~6–8 câu đúng và ~1–2 lỗi [SUY LUẬN].
- **Ngân sách cắt giảm lỗi đơn hiện hữu:** Trên A24, lớp `PLACE` (17/20, rủi ro 0,150) và `B1-BLOCK` (7/9, rủi ro 0,222) có 5 lỗi trên 29 dòng [R-66]; cộng thêm các dòng chỉ mục 1 điểm thiếu hình học trên 4 bộ (trên A19 lọc $\le 1$ điểm giảm 7 lỗi, mất 26 đúng [R-62]). Hạ ~25–30 dòng đơn yếu nhất (nơi $\tilde{p}_{i,(1)} < 0,78$) từ câu đơn xuống **tập 2 phường** sẽ cắt được **~7–10 lỗi đơn** và mất ~18–22 câu đơn đúng (nhưng vẫn giữ đúng trong tập 2 phường!) [SUY LUẬN].
- **Cân bằng tổng thể trên 1.930 dòng ngoài fold [SUY LUẬN]:**
  - Cắt 8 lỗi + 20 đúng từ đuôi yếu của `PRIMARY`, đồng thời nạp ~40 câu tốt nhất từ X3b 1-phường / tập 2-phường lệch mạnh / `B1` có đường phụ trợ (~36 đúng + 4 lỗi):
  - **Dự báo điểm giữa (Kịch bản khả dĩ nhất — xác suất 55%):** Câu đúng đơn tăng **+16 đến +24 câu** (từ 626 lên ~642–650 câu), số lỗi đơn từ 58 giảm hoặc giữ ở **54–59 lỗi** (rủi ro đơn đạt **$0,078\text{--}0,086 \le 0,10$**); độ phủ tập 2–3 phường đạt **$0,965\text{--}0,980$**; $\text{ECE}_5^{\text{row}} \approx \mathbf{0,025\text{--}0,040}$. Tuy nhiên, $p$-value đổi dấu theo cụm dự báo nằm ở vùng biên **$0,025\text{--}0,075$** do hiệu ứng tập trung ở ~12–20 cụm đô thị lớn [SUY LUẬN].
  - **Dự báo kịch bản âm (xác suất 35%):** Ở đúng mức rủi ro của `PRIMARY` ($0,0848$), câu đúng đơn chỉ tăng **+6 đến +12 câu** (không đạt ngưỡng +15 của tiêu chí a1), chứng tỏ chuỗi luật hiện tại đã khai thác gần cạn thông tin của 8 đặc trưng [SUY LUẬN].

---

## 8. Đề cương hiện thực `numpy` (Dành cho Implementer)

1. **File dự kiến:** `src/evaluation/t2_n1_conformal.py` và script `scripts/111_run_t2_n1_conformal.py`.
2. **Các hàm lõi thuần `numpy` (tổng cộng ~220 dòng mã):**
   - `extract_candidate_features(row_dump, at_risk_map, places_map) -> np.ndarray`: trả về ma trận $X_i \in \mathbb{R}^{|C_i| \times 8}$ và cờ `has_evidence`.
   - `fit_constrained_clogit(X_list, y_idx_list, cluster_weights, l2_reg=2.0) -> np.ndarray`: giải Projected Newton-Raphson 8 biến với `np.linalg.solve` và `np.clip`.
   - `fit_temperature(logits_list, y_idx_list, cluster_weights) -> float`: tìm kiếm lưới 1D tối thiểu hóa NLL.
   - `calibrate_mondrian_thresholds(probs_list, strata_list, y_idx_list, cluster_ids, r_target=0.088, alpha_set=0.04) -> dict`: tính $\lambda_{\text{single}}$ có kiểm tra UCB Cluster Bootstrap và 3 ngưỡng $\alpha_{M_1}, \alpha_{M_2}, \alpha_{M_3}$ bằng phân vị có trọng số cụm (`np.argsort` + `np.cumsum`).
   - `run_nested_oof(pooled_rows, n_folds=5) -> DataFrame`: thực thi giao thức Nested Cross-Conformal Mục 5.

---

## 9. Tài liệu tham khảo (Chia theo nhóm từ khóa)

*(Mọi tài liệu dưới đây là các công trình chuẩn mực chắc chắn tồn tại; ghi `[CHƯA KIỂM]` theo đúng quy định vì không mở nguồn trực tiếp trong phiên thiết kế).*

1. **Selective classification, risk–coverage:**
   - El-Yaniv, R., & Wiener, Y. (2010). On the Foundations of Noise-free Selective Classification. *Journal of Machine Learning Research (JMLR)*, 11, 1605–1641. [CHƯA KIỂM]
   - Geifman, Y., & El-Yaniv, R. (2017). Selective Classification for Deep Neural Networks. *Advances in Neural Information Processing Systems (NeurIPS)*, arXiv:1705.08500. [CHƯA KIỂM]
2. **Conformal prediction sets, conformal risk control, clustered / Mondrian conformal, conformal under distribution shift:**
   - Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer, DOI:10.1007/b106715 (Mondrian Conformal & Cross-Conformal). [CHƯA KIỂM]
   - Vovk, V. (2015). Cross-conformal predictors. *Annals of Mathematics and Artificial Intelligence*, 74(1–2), 9–28, arXiv:1208.0805, DOI:10.1007/s10472-013-9368-4. [CHƯA KIỂM]
   - Sadinle, M., Lei, J., & Wasserman, L. (2019). Least Ambiguous Set-Valued Classifiers With Bounded Error Levels. *Journal of the American Statistical Association (JASA)*, 114(525), 223–234, arXiv:1609.00451, DOI:10.1080/01621459.2017.1395341. [CHƯA KIỂM]
   - Tibshirani, R. J., Foygel Barber, R., Candès, E. J., & Ramdas, A. (2019). Conformal Prediction Under Covariate Shift. *Advances in Neural Information Processing Systems (NeurIPS)*, arXiv:1904.06019. [CHƯA KIỂM]
   - Romano, Y., Sesia, M., & Candès, E. J. (2020). Classification with Valid and Adaptive Coverage (APS). *Advances in Neural Information Processing Systems (NeurIPS)*, arXiv:2006.02544. [CHƯA KIỂM]
   - Angelopoulos, A. N., Bates, S., Fisch, A., Lei, L., & Schuster, T. (2022). Conformal Risk Control. arXiv:2208.02814 (ICLR 2024). [CHƯA KIỂM]
   - Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). Conformal Prediction Beyond Exchangeability. *Annals of Statistics*, 51(2), 816–845, arXiv:2202.13415, DOI:10.1214/23-AOS2276. [CHƯA KIỂM]
   - Lee, J., Lei, J., & Wasserman, L. (2023). Distribution-Free Inference with Hierarchical Data (Clustered Conformal). arXiv:2306.06342. [CHƯA KIỂM]
3. **Calibration (isotonic, Platt, temperature) với dữ liệu theo cụm:**
   - Platt, J. (1999). Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods. *Advances in Large Margin Classifiers*, MIT Press, 61–74. [CHƯA KIỂM]
   - Zadrozny, B., & Elkan, C. (2002). Transforming Classifier Scores into Accurate Multiclass Probability Estimates (PAV Isotonic). *Proceedings of the 8th ACM SIGKDD*, 694–699, DOI:10.1145/775047.775151. [CHƯA KIỂM]
   - Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks (Temperature Scaling & ECE). *Proceedings of ICML*, PMLR 70:1321–1330, arXiv:1706.04599. [CHƯA KIỂM]
4. **Conditional logit / discrete choice:**
   - McFadden, D. (1974). Conditional Logit Analysis of Qualitative Choice Behavior. Trong P. Zarembka (Ed.), *Frontiers in Econometrics*, 105–142, Academic Press. [CHƯA KIỂM]
   - Train, K. E. (2009). *Discrete Choice Methods with Simulation* (2nd ed.). Cambridge University Press, DOI:10.1017/CBO9780511805271. [CHƯA KIỂM]
5. **Cluster bootstrap, few-clusters inference:**
   - Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2008). Bootstrap-Based Improvements for Inference with Clustered Errors. *Review of Economics and Statistics*, 90(3), 414–427, DOI:10.1162/rest.90.3.414. [CHƯA KIỂM]
   - Cameron, A. C., & Miller, D. L. (2015). A Practitioner's Guide to Cluster-Robust Inference. *Journal of Human Resources*, 50(2), 317–372, DOI:10.3368/jhr.50.2.317. [CHƯA KIỂM]
   - MacKinnon, J. G., & Webb, M. D. (2017). Wild Bootstrap Inference for Wildly Different Cluster Sizes. *Journal of Applied Econometrics*, 32(2), 233–254, DOI:10.1002/jae.2508. [CHƯA KIỂM]
