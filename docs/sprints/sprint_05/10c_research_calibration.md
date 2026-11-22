# 10c. Research W3: đảm bảo độ phủ và chuyển giao cho T2 mới → cũ

Ngày: 21/11/2026. Chỉ research; chưa thay hệ, chưa chạm tập chấm. Số của dự án lấy từ [08](08_s3_results.md), [77](../sprint_04/77_n1_gates.md). Tài liệu đánh số [1]–[10] ở mục 6; ID arXiv đã tra lại tiêu đề.

## 1. Tóm tắt và nhận định chính

- Hiệu chuẩn conformal chỉ bảo đảm độ phủ khi dòng hiệu chuẩn và dòng mới **hoán đổi được** [1, 3]. Dịch chuyển giữa các ngân hàng phá giả định này. Không phương pháp nào tránh được điều đó mà không thêm giả định hoặc chừa biên.
- Luật tất định **dùng được** làm điểm số. Tính hợp lệ chỉ cần điểm số cố định trước khi nhìn dữ liệu hiệu chuẩn; không cần mô hình học [3, 10]. Cái cần: điểm số có thứ tự đủ mịn (xử lý hòa).
- Lệch +28/−5 → −5/+1 giữa tập phát triển và S3 có hai nguyên nhân chưa tách được: (a) chọn lớp cải thiện trên chính tập phát triển (thiên lệch chọn); (b) dịch chuyển nguồn. Cách chữa khác nhau (Mục 4, P3 và P2). Đây là việc chẩn đoán đầu tiên.
- Mục tiêu "tập chứa đáp án ≥ 0,95" trên 107 tập ≥ 2 của S3 không kiểm được ở mức tin cậy: sai số chuẩn khoảng 0,024 (Mục 5). Mục tiêu "câu đơn ≥ 0,90" phân biệt với 0,87 cần khoảng 700 câu đơn (một mẫu) hoặc 1.400 mỗi nhóm (hai mẫu độc lập).
- Đề xuất thực dụng: đổi tuyên bố từ "đạt ≥ 0,90/0,95" sang **không kém hơn có biên** (Mục 5) và hiệu chuẩn bằng **LTT với chừa biên dịch chuyển đo bằng leave-one-source-out**.

## 2. Bảng phương pháp

"Điểm tất định" = có áp được khi điểm số là luật thứ tự trên bằng chứng (chỉ mục, hình học, tên, vị trí đối tượng), không mô hình học.

| Phương pháp | Giả định | Dữ liệu cần | Điểm tất định | Phù hợp với T2? |
|---|---|---|---|---|
| Split conformal [3, 10] | Hoán đổi được; phủ biên ≥ 1−α, sai lệch cỡ O(1/√n) quanh đích | n ≥ ⌈1/α⌉−1 (α=0,05 → n ≥ 19); thực tế hàng trăm | Có (điểm = hạng của đáp án trong thứ tự luật) | Nền tảng. Phủ trung bình, không có điều kiện theo nguồn/tầng |
| Mondrian / class-conditional [1, 4] | Hoán đổi được trong từng tầng | Mỗi tầng vài chục dòng; tầng nhỏ cho tập rất lớn | Có | Tốt cho tầng bằng chứng (có chỉ mục, có đường, chỉ có tên). Tầng nhỏ phải gộp |
| Theo nhóm có bảo đảm điều kiện [9] | Nhóm cho trước hữu hạn; phủ điều kiện nhóm | Mỗi nhóm đủ lớn; có thể chồng lấn | Có | Phù hợp theo tỉnh/tầng. Theo **nguồn** thì chỉ bảo đảm cho nguồn đã thấy, không cho nguồn mới |
| Weighted conformal, covariate shift [2] | P(Y\|X) không đổi giữa nguồn; biết hoặc ước được tỷ số mật độ w(x) | Hiệu chuẩn + đặc trưng **không nhãn** của đích | Có, nếu X là đặc trưng rời rạc (tầng) thì w = tỷ lệ tầng, không cần bộ phân loại | Hợp: đặc trưng không nhãn của tập đích đã có trước khi chấm (quy trình mù hiện hành). Vô hiệu nếu dịch chuyển là khái niệm (cách ghi địa chỉ của ngân hàng) |
| Conformal ngoài hoán đổi [5] | Biết/ước được độ lệch TV giữa các nguồn; phủ ≥ 1−α − tổng trọng số·TV | Hiệu chuẩn + ước TV | Có | Cho cận trên có thể báo cáo về mất phủ; thường bảo thủ |
| Conformal risk control [6] | Hoán đổi được; hàm mất đơn điệu theo λ, bị chặn | n hiệu chuẩn; kỳ vọng rủi ro ≤ r + B/(n+1) | Có (λ = ngưỡng trên điểm thứ tự) | Cho rủi ro **kỳ vọng** (trung bình qua hiệu chuẩn), không phải "với xác suất cao". Hợp để chọn k tập hoặc ngưỡng hạ cấp |
| Learn-then-Test / RCPS [7, 8] | Hoán đổi được; kiểm giả thuyết đa trùng, p-giá trị nhị thức (Clopper–Pearson/Hoeffding–Bentkus) | n hiệu chuẩn; chuỗi cố định λ để khỏi trả giá bội | Có | Hợp nhất: bảo đảm P(R(λ) ≤ r) ≥ 1−δ trên tập nhỏ. Sửa được cả vấn đề chọn nhiều lớp cải thiện (Mục 4, P3) |
| Selective classification SGR [4'] | i.i.d.; cận nhị thức cho rủi ro vùng chọn | n hiệu chuẩn; rủi ro mục tiêu r, độ tin δ | Có (điểm tin cậy = biên giữa ứng viên 1 và 2) | Chính là bài toán hạ cấp câu đơn. LTT là dạng tổng quát hơn [7] |
| Conformal cho dữ liệu cụm [8'] | Hoán đổi được **ở mức cụm** (hai tầng: cụm → dòng) | Số cụm đủ lớn (~ trăm trở lên) | Có | Hợp: ~900 cụm mã phường mới; ~1,6 dòng/cụm. Bắt buộc ở mức tách và chọn |
| Conformal thích nghi [Gibbs–Candès 2021, arXiv:2106.00170] | Chuỗi thời gian, cập nhật α | Dòng liên tục | Có | Không hợp: không có dòng chảy thời gian, mỗi tập chấm một lần |

Hạn chế chung: mọi bảo đảm trên là **biên** (trung bình trên rút mẫu hiệu chuẩn) trừ LTT/RCPS (có xác suất 1−δ) [7, 8]. Nguồn mới độc lập không nằm trong "phân phối" của hiệu chuẩn; chỉ có thể ước độ lệch từ ít nguồn đã thấy.

## 3. Chọn ngưỡng với rủi ro ≤ r và xác suất cao trên tập nhỏ

- SGR [4']: chọn ngưỡng nhỏ nhất sao cho cận trên nhị thức (Clopper–Pearson [11]) của rủi ro vùng chọn ≤ r với xác suất ≥ 1−δ. Cận Hoeffding rộng hơn Clopper–Pearson khi p nhỏ; Hoeffding–Bentkus trong LTT chặt hơn Hoeffding [7].
- Số lượng cần (tính nhanh bằng xấp xỉ chuẩn, δ = 0,05 một phía, chỉ để lấy cỡ; tính chính xác bằng nhị thức khi hiện thực): chứng nhận rủi ro ≤ 0,10 trên vùng chọn có rủi ro thật 0,07 cần khoảng 200 dòng độc lập; có rủi ro thật 0,08 cần khoảng 500. Vùng chọn càng sạch càng rẻ. Với 3.000 dòng ở ~900 cụm, "dòng độc lập" thực chất ≈ số cụm: dùng **một dòng đại diện mỗi cụm** hoặc n hiệu dụng = n/deff (deff = 1+(m̄−1)ρ, m̄ ≈ 1,6; ρ chưa đo).
- Quét ngưỡng: dùng **chuỗi cố định** (từ chặt nhất đến lỏng nhất) để kiểm đa trùng không mất công suất [7]. Nếu quét tự do trên 24 gói cải thiện, phải chỉnh Bonferroni hoặc dùng cùng chuỗi.
- N1/A1 đã thử một dạng của việc này: cổng trượt, chọn đúng 33–60% ([77], [82]). Kết luận cho kế hoạch mới: điểm số học (xác suất hiệu chuẩn) trên 3.000 dòng phân biệt không đủ; thử điểm số không học (Mục 4, P1) trước, vì ít tham số hơn thì ít sai lệch chuyển giao hơn.

## 4. Bốn phương án cải thiện

Điều kiện chung: không mở lại nhãn, không tune trên S3 (nay là tập phát triển, nhưng đã chấm một lần), mọi chọn tham số trên tách theo cụm.

### P1. Điểm không phù hợp theo hạng bằng chứng, Mondrian theo tầng (trả lời câu hỏi 4)

- **Cơ chế.** Với dòng x và ứng viên y (phường cũ), định nghĩa vectơ bằng chứng tất định e(x,y): có/không chỉ mục địa chỉ trùng; tỷ lệ độ dài đường nằm trong y (cùng cách `shrink_set`); tên y có trong chuỗi; vị trí đối tượng có tên nằm trong đa giác y. Sắp thứ tự từ điển (lexicographic) theo độ tin cậy lịch sử của từng họ bằng chứng (thứ tự cố định bằng quy tắc, không khớp tham số). Điểm không phù hợp s(x,y) = hạng của y trong thứ tự này (hòa: tie-break ngẫu nhiên có seed, như conformal ngẫu nhiên [3]). Tập trả lời = các y có hạng ≤ k̂_tầng.
- **Hiệu chuẩn trên ~3.000 dòng.** Tầng = tổ hợp họ bằng chứng hiện diện (khoảng 4–6 tầng; tầng < 30 cụm thì gộp). k̂_tầng = lượng tử bậc ⌈(n_c+1)(1−α)⌉/n_c của hạng đáp án trong tầng [1, 3], tính theo **cụm** (mỗi cụm một đại diện hoặc trọng số 1/m cụm). α = 0,05 cho tập; nếu k̂ > 3 thì từ chối (đây là lợi thế: tầng yếu bằng chứng tự động từ chối).
- **Tác động ước tính.** Tập chứa đáp án trong phần được trả lời: bảo đảm biên 0,95 trên phân phối phát triển; trên nguồn mới kỳ vọng thấp hơn mức dịch chuyển (xem P2). Hiện 0,932–0,967 → kỳ vọng tập đáp 0,93–0,95 trên nguồn mới với độ phủ trả lời giảm vài điểm phần trăm (tầng yếu bị từ chối). Độ chính xác câu đơn: tăng khi bỏ câu đơn thuộc tầng có k̂ ≥ 2. Chưa ước được số; cần chạy trên dump v6 (chỉ đọc).
- **Rủi ro.** (i) Thứ tự từ điển chọn tay là tham số ẩn: cố định trước bằng quy tắc, không thử nhiều thứ tự. (ii) Tầng nhỏ → k̂ không ổn. (iii) Bảo đảm phủ là biên theo tầng, không phải điều kiện theo dòng. (iv) Điểm hòa nhiều làm tập quá lớn → từ chối nhiều.

### P2. Hiệu chuẩn mạnh theo nguồn: leave-one-source-out + chừa biên dịch chuyển + trọng số tầng

- **Cơ chế.** Nguồn hiện có: TB729, A15, A19, A24, C1, S3 (S3 gồm ba ngân hàng ACB/KLB/SHB, nên có thể tách thành 3 nguồn con nếu đủ dòng). (a) Chạy LOSO: hiệu chuẩn trên các nguồn còn lại, đo độ phủ/độ chính xác trên nguồn bị bỏ; ε = phân vị cao của độ lệch (phủ_hiệu_chuẩn − phủ_nguồn_bị_bỏ). (b) Hiệu chuẩn mục tiêu cuối α' = α − ε (hoặc r' = r − ε) cho nguồn mới. (c) Nếu độ lệch giải thích được bởi tỷ lệ tầng, dùng trọng số w = p_đích(tầng)/p_phát_triển(tầng) từ đặc trưng không nhãn của đích [2]; đo bằng LOSO xem w có giảm ε không. Không có bộ phân loại tỷ số mật độ: tầng rời rạc, trọng số cắt tại 10 để giữ phương sai.
- **Hiệu chuẩn trên ~3.000 dòng.** LOSO chỉ cần dữ liệu có sẵn; 6 (hoặc 8 nếu tách ngân hàng) nguồn → ε ước từ ít điểm, rất nhiễu. Dùng giá trị lớn nhất hoặc ước bằng khoảng dự đoán (Mục 5), không dùng trung bình.
- **Tác động ước tính.** Không tăng độ chính xác tuyệt đối; **làm báo cáo trung thực** và kéo tập ≥ 2 từ 0,935 lên gần mục tiêu bằng cách mở rộng tập (tăng k) khi ε lớn. Cận bảo thủ: nếu ε ≈ 0,03 (khoảng chênh C1/S3 so với mục tiêu), tập phải được đặt ở α ≈ 0,02, tức tập lớn hơn hoặc nhiều từ chối hơn. Nếu trọng số tầng giải thích được phần lớn ε thì còn nhẹ hơn; nếu không (dịch chuyển khái niệm) thì w vô tác dụng, và đó cũng là chẩn đoán có giá trị.
- **Rủi ro.** (i) Chỉ 6–8 nguồn, không đủ ước phân phối của ε. (ii) Trọng số lớn phá phương sai. (iii) Nếu dịch chuyển là khái niệm theo ngân hàng, P2 chỉ che lỗi bằng biên rộng, không sửa.

### P3. Hiệu chuẩn LTT có kiểm soát chọn nhiều ứng viên và tách theo cụm

- **Cơ chế.** Mọi quyết định "bật lớp cải thiện / hạ cấp / ngưỡng" thành giả thuyết rủi ro H_λ: R(λ) > r, kiểm bằng p-giá trị nhị thức (Hoeffding–Bentkus) trên **dữ liệu cụm** (một đại diện mỗi cụm hoặc cụm làm đơn vị tính trong n) và **chuỗi cố định** [7]. Chỉ chấp nhận λ nếu bác bỏ H_λ. Gói A1–A24 trở thành họ ứng viên có thứ tự cố định (theo lịch sử dự án) hoặc chỉnh Bonferroni.
- **Hiệu chuẩn trên ~3.000 dòng.** Tập phát triển chia đôi theo cụm (seed cố định): nửa 1 chọn λ, nửa 2 chứng nhận bằng LTT; hoán đổi vai để báo cáo (không dùng lại nửa cho hai việc cùng lúc). Cỡ mỗi nửa ~450 cụm.
- **Tác động ước tính.** Giải thích và ngăn lặp lại việc "+28/−5 trên phát triển, −5/+1 trên S3": nếu thiên lệch chọn là nguyên nhân, LTT sẽ loại lớp đó vì chứng nhận chỉ trên nửa độc lập. Không tăng độ chính xác bằng bản thân nó; nó **giảm tỷ lệ chấp nhận cải thiện giả**. Kỳ vọng loại phần lớn các gói chỉ lợi nhuận biên vài dòng.
- **Rủi ro.** Công suất thấp: có thể không chứng nhận được gì (kết quả âm cũng là kết luận hợp lệ). Hai nửa nhỏ làm cận rộng.

### P4. Hạ cấp câu đơn bằng cận SGR/LTT trên biên giữa ứng viên 1 và 2

- **Cơ chế.** Điểm tin cậy c(x) = chênh lệch hạng bằng chứng giữa ứng viên 1 và ứng viên 2 (từ P1, không học). Chọn ngưỡng λ nhỏ nhất sao cho cận trên Clopper–Pearson của rủi ro các câu đơn có c ≥ λ là ≤ r = 0,10 với δ = 0,05 [4', 7, 11]. Các câu đơn c < λ hạ thành tập 2–3 phường hoặc từ chối.
- **Hiệu chuẩn.** Trên các câu đơn của tập phát triển (số dòng theo [77] cho bộ chính 1.927; đếm lại theo cụm). Chỉ một tham số λ nên công suất cao.
- **Tác động ước tính.** Trên phát triển, câu đơn còn lại có rủi ro ≤ 0,10 (đáng tin) nhưng số câu đơn giảm. Chuyển nguồn: đã có tín hiệu xấu (S3 0,869) nên cần cộng ε từ P2 (r' = r − ε). N1 đã không đạt tập hạ cấp 0,949 [73, 77]; P4 khác ở chỗ điểm số không học và bảo đảm theo cận nhị thức trên cụm, nhưng cùng nguy cơ: nếu c không phân biệt tốt, không cắt được rủi ro mà không hy sinh phủ.
- **Rủi ro.** (i) Rủi ro ngưỡng λ theo phát triển không chuyển giao (cần P2). (ii) Độ phủ trả lời có thể giảm dưới ngưỡng C3 (≥ 0,45; S3 đạt 0,677). Cần báo cáo đường rủi ro–phủ (risk–coverage) chứ không một điểm.

Thứ tự thực hiện đề xuất: P3 (chẩn đoán chọn lệch, rẻ) → P2 phần LOSO (chẩn đoán dịch chuyển, rẻ) → P1 (điểm thứ tự + Mondrian) → P4. P1 và P4 chung đặc trưng; P2 và P3 là hạ tầng đánh giá.

## 5. Kế hoạch đánh giá

### 5.1 Công suất (tính xấp xỉ chuẩn, một phía α = 0,05, công suất 0,80; xác nhận bằng mô phỏng nhị thức khi lên kế hoạch cuối)

| Câu hỏi | Cỡ cần (câu đơn hoặc tập ≥ 2) | Ghi chú |
|---|---|---|
| Một mẫu: p = 0,87 so với tham chiếu 0,90 | ≈ 670 câu đơn | Với deff 1,2 → ≈ 800 |
| Hai mẫu độc lập: 0,90 vs 0,87 | ≈ 1.400 mỗi nhóm | Không khả thi cho nguồn nhỏ |
| Không kém hơn, biên 0,05 (cận dưới CI ≥ 0,85, thật 0,90) | ≈ 220 câu đơn | S3 có 199 câu đơn, cận dưới 0,822: đúng bắt trúng điểm này |
| Công suất thực của S3 để bác 0,87 vs 0,90 | ≈ 0,35 | SE = 0,024 trên 199 câu đơn |
| Tập ≥ 2: cận dưới CI ≥ 0,90 khi thật 0,95 | ≈ 120 tập | S3 có 107 tập, thật 0,935 |
| Tập ≥ 2: cận dưới CI ≥ 0,90 khi thật 0,935 | ≈ 300 tập | Cần ≈ 1.300 dòng chính nếu 23% là tập ≥ 2 |

Hệ quả: phân biệt 0,90 với 0,87 trên **một** nguồn nhỏ là không thể. Nên đổi tuyên bố.

### 5.2 Giao thức đề xuất cho tập kiểm tra tiếp theo

1. **Khai báo trước.** Chỉ số chính: (a) độ chính xác câu đơn, kiểm không kém hơn với biên 0,05 và (b) phủ tập ≥ 2 với cận dưới ≥ 0,90. Ngưỡng 0,90/0,95 giữ làm mục tiêu, không làm tiêu chí đạt/trượt.
2. **Cỡ.** ≥ 250 câu đơn và ≥ 130 tập ≥ 2 trên bộ chính (≈ 600 dòng sau lọc nếu tỷ lệ như S3). Nếu không đủ, báo cáo cận chứ không nói "đạt".
3. **Thiết kế ghép cặp.** So hệ mới với PRIMARY-v3 trên **cùng dòng**, McNemar chính xác hoặc hoán vị theo cụm ([82], [08] đã dùng). Công suất cao hơn nhiều so với hai mẫu độc lập, vì chỉ dòng bất đồng đếm.
4. **Đơn vị cụm.** Mọi CI/kiểm định theo cụm mã phường mới; một dòng đại diện mỗi cụm cho cận nhị thức (Clopper–Pearson).
5. **Báo cáo theo nguồn.** Bảng riêng từng ngân hàng/nguồn; không gộp che bất đồng.
6. **Meta-phân tích nhiều tập ngoài.** Mô hình hiệu ứng ngẫu nhiên trên logit tỷ lệ (DerSimonian–Laird [12]) với hiệu chỉnh Hartung–Knapp, tính **khoảng dự đoán cho nguồn kế tiếp**: t với k−2 bậc tự do. Với k = 3 tập ngoài hệ số t ≈ 12,7: khoảng dự đoán vô ích. Với k = 6, t ≈ 2,78. Kết luận: cần ≥ 5–6 nguồn độc lập trước khi khẳng định "ổn định giữa nguồn"; mỗi nguồn nhỏ vẫn có ích.
7. **Tập tách dùng một lần.** Quy tắc hiện hành giữ nguyên: mỗi tập ngoài chấm một lần, sau đó thành tập phát triển. LOSO trên các tập đã thành phát triển là công cụ chẩn đoán, không phải chấm ngoài.
8. **Chẩn đoán dịch chuyển trước khi đề xuất sửa.** So độ chính xác trong cùng tầng giữa phát triển và S3. Giống nhau → covariate shift (trọng số có tác dụng). Khác nhau → dịch chuyển khái niệm (quy ước ghi địa chỉ theo ngân hàng); khi đó chỉ ghi giới hạn, không hiệu chuẩn sửa được. Chưa có số này trong tài liệu hiện có; phải tính (chỉ đọc).

## 6. Tài liệu

1. Vovk, V., Gammerman, A., Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer. DOI 10.1007/b106715. (conformal, Mondrian, p-giá trị ngẫu nhiên.)
2. Tibshirani, R. J., Barber, R. F., Candès, E., Ramdas, A. (2019). Conformal Prediction Under Covariate Shift. NeurIPS. arXiv:1904.06019.
3. Angelopoulos, A. N., Bates, S. (2021). A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification. arXiv:2107.07511.
4. Vovk, V. (2012). Conditional validity of inductive conformal predictors. ACML. arXiv:1209.2673. (Mondrian; điều kiện theo huấn luyện.)
4'. Geifman, Y., El-Yaniv, R. (2017). Selective Classification for Deep Neural Networks. NeurIPS. arXiv:1705.08500. (SGR.)
5. Barber, R. F., Candès, E. J., Ramdas, A., Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. Ann. Statist. arXiv:2202.13415.
6. Angelopoulos, A. N., Bates, S., Fisch, A., Lei, L., Schuster, T. (2022). Conformal Risk Control. ICLR 2024. arXiv:2208.02814.
7. Angelopoulos, A. N., Bates, S., Candès, E. J., Jordan, M. I., Lei, L. (2021). Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. arXiv:2110.01052.
8. Bates, S., Angelopoulos, A., Lei, L., Malik, J., Jordan, M. (2021). Distribution-Free, Risk-Controlling Prediction Sets. J. ACM. arXiv:2101.02703.
8'. Dunn, R., Wasserman, L., Ramdas, A. (2022). Distribution-Free Prediction Sets for Two-Layer Hierarchical Models. JASA. arXiv:1809.07441.
9. Gibbs, I., Cherian, J. J., Candès, E. J. (2023). Conformal Prediction With Conditional Guarantees. arXiv:2305.12616.
10. Gentle introduction (mục 3): xem [3]; điểm số tùy ý, tính hợp lệ độc lập với mô hình.
11. Clopper, C. J., Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. Biometrika 26, 404–413. DOI 10.1093/biomet/26.4.404.
12. DerSimonian, R., Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7, 177–188. DOI 10.1016/0197-2456(86)90046-2.

Ghi chú nguồn: các phép tính công suất ở Mục 5.1 và cỡ ở Mục 3 do tác giả báo cáo tính từ công thức xấp xỉ chuẩn; không lấy từ tài liệu. Các tuyên bố "bảo đảm" tương ứng [2, 5, 6, 7]. Ước tác động ở Mục 4 là dự đoán chưa kiểm; chưa chạy dữ liệu nào.
