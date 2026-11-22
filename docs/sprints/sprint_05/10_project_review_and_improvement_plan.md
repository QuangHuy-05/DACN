# 10. Duyệt lại dự án: kết quả khả quan, điểm yếu, research và phương án cải thiện

**Ngày:** 21/11/2026. **Yêu cầu:** chủ dự án ngày 21/11 ("duyệt lại toàn bộ dự án, phân tích kết quả khả quan nhất, điểm yếu, research, phương án cải thiện"). Ký hiệu nguồn: `R3-xx`, `R4-xx`, `R5-xx` là báo cáo xx trong `docs/sprints/sprint_03|04|05/`. Research chi tiết: [10a](10a_research_boundaries.md), [10b](10b_research_rural.md), [10c](10c_research_calibration.md), [10d](10d_research_parsing_t1_t3.md).

## 1. Kết quả khả quan nhất

| Mảng | Kết quả | Vì sao đáng tin | Nguồn |
|---|---|---|---|
| **T2 mới → cũ** (đóng góp chính) | Từ luật mặc định đúng 0,077 (Data 07) lên hệ PRIMARY: câu đơn đúng 0,904 (A24, 875 dòng) và 0,909 (C1, 546 dòng); độ phủ thông tin 0,55–0,57 | Ba tập ngoài có đáp án độc lập với OSM, khai báo trước, đóng băng câu trả lời, chấm một lần | R4-66, R4-79 |
| **Trả lời dạng tập** | Tập 2–3 phường chứa đáp án 0,93–0,97 trên bốn tập ngoài | Ổn định qua nguồn: A24 0,967; C1 0,932; S3 0,935 | R4-66, R4-79, R5-08 |
| **Giá trị gia tăng so với luật mặc định** | Trên A24, hệ đúng ở 157/292 câu đơn mà luật mặc định sai; ngược lại 11 | So ghép cặp cùng dòng | R4-70 |
| **T2 cũ → mới** | 0,965; 95,3% khoá cũ có đích tất định | Cấu trúc của cải cách | R4-14 |
| **T0 tách thành phần** | PhoBERT-CRF F1 0,9843 trên test | Đã ổn định qua ba seed (0,9787 ± 0,0030) | R3-49, R4-14 |
| **T1 nhận biết hệ** | Luật tra bảng 0,9219 | Học sâu (0,7188) chưa vượt | R3-49 |
| **Phương pháp đánh giá** | Khai báo trước, mã băm, kiểm mù, CI cụm, ghi cả kết quả âm | Hơn 30 gói có khai báo; kết quả âm được giữ | R4-README |
| **Dữ liệu** | 6 bộ đánh giá ngoài (TB729, A15, A19, A24, C1, S3) độc lập OSM; bảng sáp nhập; đa giác cũ 9.302 khoá; 187 điều khoản nghị quyết của 10 tỉnh | Mọi nguồn có SHA-256 | R4-64, R5-03 |

**Nhận định:** đóng góp vững nhất của đề tài là (1) bài toán T2 mới → cũ được đo lần đầu bằng giao thức kiểm tra ngoài nghiêm ngặt, và (2) hệ biết từ chối và trả lời dạng tập. Mức 0,90 ở câu đơn và độ phủ hơn một nửa là kết quả có thể báo cáo.

## 2. Điểm yếu hiện tại

| Mã | Điểm yếu | Bằng chứng | Hệ quả |
|---|---|---|---|
| **W1** | Đa giác phường cũ thiếu hoặc lệch mốc | Thiếu đa giác cũ là 50/875 dòng A24 (đa giác đáp án thiếu 88/107 dòng ở A19); 23/58 lỗi đơn nằm ở đa giác khớp tên; S1 chỉ phủ 10 tỉnh | Mất độ phủ; lỗi câu đơn ở đô thị lớn | R4-60, R4-72, R4-77, R5-05 |
| **W2** | Địa chỉ không đường và đường qua nhiều phường cũ | Không đường: độ phủ 0,228 (C1) và 0,254 (S3); 203/875 dòng A24. Đường qua ≥ 2 phường: 17% (A19). Mọi thử nghiệm đổi luật trên cùng bằng chứng (mốc ngõ, chẵn/lẻ, trục đường, POI) đều âm | Trần độ phủ khoảng 0,6–0,7 | R4-72, R4-76, R4-82, R5-08 |
| **W3** | Tập trả lời chưa có đảm bảo; kém chuyển giao | Tập chứa đáp án 0,932 và 0,935 < 0,95 (C1, S3); câu đơn 0,869 trên S3; lớp S1b tốt trên tập phát triển nhưng âm trên S3; mô hình xác suất (N1, A1) trượt | Kết quả trên tập phát triển dự báo kém tập mới | R4-77, R4-82, R5-08 |
| **W4** | Quần thể đánh giá hẹp | Mọi tập ngoài sau TB729 là phụ lục ngân hàng, đô thị (xã cũ 6–7% ở S3); hai tập cuối chỉ kiểm mù sơ bộ; không còn tập kiểm tra sạch | Chưa nói được gì cho nông thôn | R4-79, R5-01c, R5-08 |
| **W5** | T1 học sâu yếu; lớp Lai | DYN T1 0,7188, Lai F1 = 0; nhãn Lai của dữ liệu sinh trùng nguyên văn địa chỉ cũ | T1 phụ thuộc luật | R3-49, R4-40 |
| **W6** | Dữ liệu nhãn T0 một người | Track 516 mẫu chưa xong; IAA chưa đo (ổn định một người F1 0,835) | Gold T0 chưa phát hành | R4-38 |
| **W7** | T3 chưa hiện thực | Chỉ có đặc tả | Thiếu một bài toán của đề cương | R4-20 |
| **W8** | Vận hành | Dựng lại hình học mất hơn 1 giờ (shapely `buffer`); lỗi mã hoá khi agent ghi file; bốn runtime | Chậm vòng lặp thử nghiệm | R5-05, AGENTS §9 |

## 3. Research theo điểm yếu

Bốn nhánh research chạy ngày 21/11/2026, chỉ tìm và đọc trang công khai, không tải dữ liệu. Phần lớn nguồn mới được thấy qua kết quả tìm kiếm hoặc trang tóm tắt. Mọi ước tác động trong báo cáo con là giả thuyết, chưa đo.

**W1, ranh giới cũ** ([10a](10a_research_boundaries.md)):
- Không có nguồn công khai nào có đa giác cấp xã ở mốc 30/06/2025. HDX COD-AB không có cấp xã. geoBoundaries VNM chỉ có ADM1 (2008) và ADM2 (2020). GADM vẫn là nguồn duy nhất ở cấp xã trước sáp nhập.
- Có đa giác **3.321 xã mới** trong repo cộng đồng `ThangLeQuoc/vietnamese-provinces-database` (GeoJSON, dựng từ bản đồ sáp nhập chính thức). Repo không ghi license.
- Hướng học thuật phù hợp nhất là crosswalk có ràng buộc topo giữa hai vintage (Schroeder 2016; crosswalk của NHGIS).
- Ghi chú của điều phối: phương án "đa giác cũ từ OSM lịch sử" có giá trị thấp, vì A8 đã đo OSM chỉ có đa giác cho 15,7% phường cũ (R4-42).

**W2, nông thôn và không đường** ([10b](10b_research_rural.md)):
- Không có danh mục thôn → xã cũ cấp toàn quốc.
- GeoNames VN có 41.977 điểm dân cư, so với khoảng 89.574 thôn/tổ dân phố, nên phủ tối đa khoảng một nửa.
- Overture Addresses không có Việt Nam. Mã bưu chính 2025 chỉ gắn xã mới.
- Có nguồn hẹp gắn xã cũ: điểm Bưu điện Văn hoá xã trên cổng dữ liệu mở Quảng Ngãi, Tây Ninh.
- Google Open Buildings (có VN, CC BY 4.0) và WorldPop dùng được làm trọng số mật độ khi đường đi qua nhiều phường.

**W3, đảm bảo và chuyển giao** ([10c](10c_research_calibration.md)):
- Conformal prediction chỉ cần điểm số cố định trước khi hiệu chuẩn. Luật tất định (hạng bằng chứng) dùng làm điểm số được.
- Dịch chuyển giữa các nguồn ngân hàng phá giả định hoán đổi. Cần leave-one-source-out (LOSO) cộng một biên ε.
- **Công suất:** phân biệt 0,90 với 0,87 cần khoảng 670 câu đơn. S3 chỉ có 199, nên công suất khoảng 0,35. Tuyên bố "không kém hơn, biên 0,05" cần khoảng 220 câu đơn.
- Meta-analysis hiệu ứng ngẫu nhiên cần từ 5–6 nguồn trở lên.
- Tài liệu chính: Tibshirani 2019, Angelopoulos 2022 (CRC), Learn-then-Test, Geifman & El-Yaniv 2017, Barber 2023.

**W5–W7, T0/T1/T3 và nhãn** ([10d](10d_research_parsing_t1_t3.md)):
- Không có bộ dữ liệu địa chỉ tiếng Việt công khai nào có nhãn span đáng tin. Model cộng đồng `viet-address-v2` chỉ đạt macro F1 0,766, nên PhoBERT-CRF 0,984 của đề tài là mức cao.
- Chưa có công trình đánh giá LLM cho tách địa chỉ tiếng Việt, và chưa có công trình phân loại địa chỉ cũ/mới/lai. T1 là bài toán mới.
- T3: bi-encoder siamese đạt trên 95% với địa chỉ Bồ Đào Nha (Duarte & Oliveira 2023). Chưa có bộ cặp địa chỉ theo thời gian.
- Đồng thuận với LLM không được gọi là IAA.

## 4. Phương án cải thiện (xếp theo ưu tiên)

### Nhóm A: không cần nguồn mới, làm được ngay

| # | Phương án | Điểm yếu | Cơ chế | Ước tác động | Chi phí |
|---|---|---|---|---|---|
| A1 | **Đánh giá trung thực hơn** | W3, W4 | Đổi tuyên bố chính sang "không kém hơn, biên 0,05". Báo theo nguồn; meta-analysis gộp A24, C1, S3 (đã có câu trả lời đóng băng). Chẩn đoán trong cùng tầng giữa tập phát triển và S3 để tách dịch chuyển đặc trưng khỏi dịch chuyển khái niệm | Không đổi số. Kết luận chuyển giao có căn cứ thống kê | 1–2 ngày, hậu nghiệm và mô tả |
| A2 | **Tập trả lời có đảm bảo** | W3 | Điểm hạng bằng chứng không học, conformal Mondrian theo tầng bằng chứng, hiệu chuẩn LOSO trên 6 bộ (khoảng 3.000 dòng), cộng biên ε. Hạ cấp câu đơn theo cận Clopper–Pearson trên biên giữa ứng viên 1 và 2 | Kéo tập chứa đáp án về ≥ 0,95 trên nguồn mới; đổi lại tập to hơn hoặc từ chối nhiều hơn | 3–5 ngày. Có cổng; rủi ro giống N1 nếu biên không phân biệt |
| A3 | **Tăng tốc hình học** | W8 | Cache `buffer` theo (phường, đường), dùng STRtree, dựng trước một lần mỗi phiên bản đa giác | Vòng thử nghiệm từ hơn 1 giờ xuống vài phút | 1 ngày |
| A4 | **Làm sạch nhãn Lai của T1** | W5 | Tách nhãn Lai của dữ liệu sinh thành "phân biệt được" và "trùng nguyên văn địa chỉ cũ", khai báo trước; đo lại T1 | T1 đo đúng hơn; có thể lộ chỗ học sâu thực sự yếu | 1–2 ngày |
| A5 | **T3 bản luật** | W7 | So hai địa chỉ: chuẩn hoá về cùng hệ bằng gazetteer, blocking theo tỉnh, so trường. Dùng cặp cũ/mới của 6 bộ ngoài làm cặp dương | Có baseline cho bài toán thứ tư của đề cương | 3–4 ngày |

### Nhóm B: cần chủ dự án cho phép tải nguồn

| # | Phương án | Điểm yếu | Cơ chế | Ước tác động | Rủi ro |
|---|---|---|---|---|---|
| B1 | **Crosswalk topo với đa giác 3.321 xã mới** | W1 | Cắt đa giác GADM cũ bằng đa giác xã mới; ràng buộc bằng bảng sáp nhập; gắn cờ đơn vị khớp tên nhưng không nằm trong phường mới tương ứng; thay hợp đa giác ở đơn vị nhập toàn bộ | Nhắm 23/58 lỗi đơn ở đa giác khớp tên và phần đa giác lệch ra ngoài phường mới | Repo không ghi license, nên chỉ dùng nội bộ; độ chính xác ranh giới mới chưa kiểm |
| B2 | **Trọng số mật độ toà nhà** | W2 (đường qua nhiều phường) | Google Open Buildings: chọn phường cũ có nhiều toà nhà dọc đường nhất; chỉ trả câu đơn khi tỷ lệ vượt ngưỡng chọn trên tập phát triển | Nhắm 17% dòng đường qua ≥ 2 phường | Có thể không hơn chọn theo độ dài đường (X3b đã có) |
| B3 | **QĐ 612 và nguồn tỉnh có xã cũ** | W2 (không đường) | Danh sách thôn (QĐ 612, chủ dự án đang tải), điểm Bưu điện Văn hoá xã của Quảng Ngãi, Tây Ninh; khớp tên thôn trong địa chỉ mới | Hẹp theo tỉnh và miền núi | Cổng dưới 30 dòng khả năng cao |
| B4 | **Nghị quyết 39 tỉnh còn lại** | W1 | Mở rộng S1 | Thấp: S1 trên 10 tỉnh âm theo khai báo và không chuyển giao sang S3 | Chi phí chép lớn |

### Nhóm C: cần người hoặc thời gian

| # | Phương án | Điểm yếu | Ghi chú |
|---|---|---|---|
| C1 | Người thứ hai gán lại 10–15% track (khoảng 50–80 mẫu) | W6 | Là cách duy nhất có IAA thật; không cần cài gì |
| C2 | Tập kiểm tra ngoài mới đủ công suất | W4 | Nhắm ≥ 220 câu đơn cho tuyên bố "không kém hơn"; ưu tiên nguồn không phải ngân hàng; có thể xin ranh giới hoặc danh mục chính thức từ Sở/Cục Đo đạc |
| C3 | Mốc LLM cho T0 | W5 | Cần phép dùng API hoặc tải model; chỉ làm mốc so sánh, không thay PhoBERT-CRF |

### Đề xuất thứ tự cho phần còn lại của Sprint 5

1. **A3**, để mọi thử nghiệm sau chạy nhanh.
2. **A1**, để có kết luận chuyển giao trung thực trước khi thêm cơ chế.
3. **A2 và B1** (B1 cần phép), là hai hướng nhắm thẳng W3, W1, tức hai nguyên nhân chính của lỗi.
4. **A4, A5**, để lấp T1 và T3 cho báo cáo đồ án.
5. **C1** chạy song song nếu có người thứ hai.

Không nên làm tiếp: mở rộng S1 (B4); các luật mới trên cùng bằng chứng hiện có (mốc ngõ, chẵn/lẻ, trục đường, POI đã âm ở R4-76, R4-52, R4-45, R4-82); đa giác cũ từ OSM lịch sử (15,7% phủ, R4-42).
