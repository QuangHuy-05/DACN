# 73. Tổng hợp thiết kế N1 (điểm rủi ro hiệu chỉnh + tập conformal) cho T2 mới → cũ

**Ngày:** 15/11/2026. **Người viết:** phiên điều phối (Claude Opus 5.5, medium). **Nguồn:** đề bài [73p](prompts/73p_brief_n1_calibrated_risk.md); báo cáo độc lập [73a](73a_n1_design_opus.md) (Opus 5.5 high) và [73b](73b_n1_design_gemini.md) (Gemini 4 Argon High); phản biện chéo [73c](73c_critique_opus_on_gemini.md) (Opus về 73b) và [73d](73d_critique_gemini_on_opus.md) (Gemini về 73a). Quyết định 21, 22 của [24](24_owner_decisions_20261015.md).

**Tính chất:** tổng hợp thiết kế, chưa phải khai báo trước. Chưa chạy gì. Mọi dự báo là SUY LUẬN.

**Giới hạn của quy trình:** Gemini chỉ thấy đề bài và các tài liệu đã commit, không mở được báo cáo gốc [R-xx] chưa commit; mọi trích dẫn trong 73b, 73d ghi CHƯA KIỂM. Opus đọc được báo cáo gốc và kiểm tồn tại trích dẫn qua tóm tắt, chưa đọc toàn văn.

## 1. Kết luận

1. **Hai phiên hội tụ về thiết kế:** logit có điều kiện (softmax trên tập ứng viên), hệ số ràng buộc dấu, phạt L2 cố định, hiệu chỉnh nhiệt độ; fold lồng 5 × 4 theo cụm mã phường mới; tập LAC theo tầng bằng chứng (Mondrian), ép cỡ 2 ≤ |S| ≤ min(3, |C| − 1); viết bằng `numpy`.
2. **Hai phiên hội tụ về dự báo sau phản biện:** so với **PRIMARY+S1** (tập 1 phường tính là câu đơn) ở cùng rủi ro, N1 thêm khoảng +8 đến +9 câu đúng đơn (73a: 0 đến +20, trung vị +8; 73d sửa 73b: +4 đến +16, trung vị +9). Xác suất đạt ngưỡng +15 khoảng 20–25%.
3. **Lý do:** N1 dùng cùng bằng chứng với hệ luật. Quy luật của chuỗi gói vẫn đúng: tăng thật chỉ đến từ bằng chứng mới [R-67b mục 1].
4. **Giá trị khả dĩ của N1:** xác suất có hiệu chỉnh, tập gọn hơn (cỡ trung bình 2,30 → khoảng 2,10–2,25 theo 73a), cách trình bày rủi ro cho người dùng. Đây là đóng góp phương pháp cho đồ án, không phải bước tăng số.
5. **Khuyến nghị thứ tự:** B3 trước (bằng chứng mới, quyết định 22). N1 chỉ chạy **cổng** G1–G5 trước; hiện thực đầy đủ chỉ khi G2 và G3 qua. Nếu G3 trượt, làm nhánh "tập + hiệu chỉnh" (khoảng 1 ngày theo 73a).

## 2. Ba bẫy so sánh (cả hai phiên đồng ý)

| Bẫy | Mô tả | Cách chặn |
|---|---|---|
| 1. Tập 1 phường | PRIMARY không tính tập 1 phường là câu đơn. N1 trả các dòng này dạng câu đơn thì được cộng không công: +47 đúng / +3 lỗi trên tập gộp (tập phát triển cũ 25/24 [68p dòng 108], A24 25/23 [R-66]) | So với PRIMARY+S1; N1 không có tập 1 phường |
| 2. Dư địa rủi ro | PRIMARY gộp chạy ở rủi ro khoảng 0,085 (58/684 [R-70]); so ở "rủi ro ≤ 0,10" cho N1 tiêu thêm khoảng 10 lỗi | Chọn ngưỡng t ở **cùng rủi ro** với PRIMARY+S1 ngoài fold (≈ 0,083 theo 73c, sẽ đo lại) |
| 3. Quần thể khác nhau | So tập của hai hệ trên hai nhóm dòng khác nhau | So trên nhóm dòng cố định `R_set` = dòng PRIMARY đang trả tập ≥ 2 |

## 3. Thiết kế chốt cho khai báo (đề xuất)

- **Mô hình:** theo 73a mục 3, cộng các sửa của 73c mục 6 (ràng buộc hệ số tên dự án ≤ hệ số tên thường; bỏ ý "gần cross-conformal").
- **Đặc trưng:** 73a và 73d khác nhau ở cách tách chỉ mục "có / không có hình học xác nhận": 73a tách theo **dòng**, 73d tách theo **từng ứng viên** (đoạn đường có nằm trong đa giác ứng viên k không). **Chốt trước khi chạy** bằng một phép đếm không nhãn: số dòng mà hai cách cho giá trị khác nhau. Nếu < 5% dòng có chỉ mục, dùng cách của 73a (ít tham số); nếu không, dùng cách của 73d. Ghi kết quả đếm vào khai báo.
- **Cổng không bằng chứng (73b, 73d):** dòng chỉ có tiên nghiệm phường cũ chính, không có đường, chỉ mục, B1 hay PLACE thì từ chối, không đưa vào huấn luyện hay ECE.
- **Quyết định:** 73a mục 5.1–5.3 (t ở cùng rủi ro PRIMARY+S1; λ chọn để tập chứa đáp án ≥ 0,96 trên dòng phát tập; bản chứng nhận Learn-then-Test một dòng mỗi cụm là phụ).
- **Đối chứng:** PRIMARY+S1 (cho a′), M0 = hiệu chỉnh luật hiện tại theo loại câu trả lời (cho c′), PRIMARY gốc (mô tả, giữ mạch với kế hoạch 69).

## 4. Tiêu chí (thay mục B2 của kế hoạch 69)

Dùng bảng 73a mục 7, cộng hai bổ sung của 73c:

| Mã | Nội dung tóm tắt |
|---|---|
| (a′) | So PRIMARY+S1 ở cùng rủi ro: Δ câu đúng đơn ≥ +15, đổi dấu theo cụm p < 0,05, hiệu ứng ở ≥ 5 cụm; Δ lỗi ≤ max(2; 0,10 × Δ đúng). Thêm vế so ở cùng số câu đơn và kiểm định phụ trên hiệu dụng `đúng − 9 × lỗi` theo cụm (73b, 73c). |
| (b1′) | Trên `R_set`: N1 đúng (đơn đúng hoặc tập chứa đáp án) ≥ 0,95; cỡ trung bình ≤ PRIMARY; từ chối ≤ 5%. |
| (b2′) | Mọi tập ≥ 2 của N1: chứa đáp án ≥ 0,95, cận dưới CI cụm ≥ 0,90. |
| (c′) | ECE trừ thiên lệch trên 5 nhóm cùng số dòng ≤ 0,05; ở vùng ra câu đơn, `conf − acc ≤ 0,03`; ECE của N1 ≤ M0. Chỉ tính trên dòng có bằng chứng. |
| (d′) | Δ độ phủ thông tin gộp ≥ −0,005; từng nhóm nguồn, cận dưới CI cụm của Δ ≥ −0,04. |
| (e′) | Bỏ nguồn TB729: rủi ro đơn ≤ 0,15, tập ≥ 2 chứa đáp án ≥ 0,90. Trượt thì N1 không vào PRIMARY-v2. |

**Luật kết luận (73a):** "N1 đạt" khi (a′)–(e′) cùng đạt. "N1 đạt phần tập và hiệu chỉnh" khi mọi tiêu chí trừ (a′) đạt; khi đó PRIMARY-v2 giữ câu đơn của PRIMARY+S1 và thay tập X3b bằng tập LAC.

## 5. Cổng trước khi hiện thực (73a mục 8, cộng 73c)

| Cổng | Đếm | Dừng khi |
|---|---|---|
| G0 | B0 tái lập A24 | **Đã qua** (0 dòng lệch [R-70]) |
| G1 | Dòng `|C| ≥ 2` có đặc trưng ngoài tiên nghiệm khác nhau giữa ứng viên, theo tầng | < 50% dòng có đường |
| G2 | Bể tranh chấp: dòng PRIMARY trả tập có ≥ 1 tín hiệu phân biệt ứng viên; trải ≥ 10 cụm | < 60 dòng hoặc < 10 cụm |
| G3 | Trong `R_set`, có nhóm ≥ 30 dòng với top-1 ≥ 0,90 theo vài phép chia khai báo trước | Không có: bỏ nhánh câu đơn mới |
| G4 | Lỗi PRIMARY có dấu hiệu rủi ro (chỉ mục không hình học, tên dự án, PLACE mờ, đa giác khớp tên); trải ≥ 10 cụm | < 10 lỗi |
| G5 | Phân bố cỡ cụm sau gộp | Một cụm > 5% dòng |
| G6 | Trích được nguồn gốc đa giác cho ≥ 95% ứng viên có đa giác v6 | < 95%: chỉ bỏ đặc trưng đa giác khớp tên |

G3 và G4 dùng đáp án của tập phát triển, nên chỉ là cổng khả thi, không phải kết quả.

## 6. Điểm còn bất đồng hoặc chưa kiểm

- Cách tách chỉ mục theo dòng hay theo ứng viên (mục 3; chốt bằng đếm).
- 73d coi "rủi ro PRIMARY+S1 ≈ 0,0855" (674/63); 73c tính 0,083 (673/61). Hai số đều là cộng tay hai bộ; số ngoài fold trên tập gộp sẽ đo lại.
- Không bài nào trong hai phiên tìm được kết quả lý thuyết về hiệu chỉnh trên dữ liệu theo cụm; phần cụm dựa vào bootstrap và rút một dòng mỗi cụm.
- 73a, 73b đều dẫn sai một chỗ của báo cáo 55 và 67b: arXiv 2306.09335 là gom **lớp**, không phải gom quan sát theo cụm (73a; điều phối đã ghi nhận).

## 7. Việc tiếp theo (chờ chủ dự án)

1. Sau B3: giao Codex chạy G1–G6 (không hiện thực mô hình), cùng phép đếm chốt đặc trưng ở mục 3.
2. Nếu G2, G3 qua: viết khai báo N1 (từ mục 3–4 của tài liệu này), rồi hiện thực.
3. Nếu G3 trượt: khai báo bản rút gọn "tập + hiệu chỉnh".
