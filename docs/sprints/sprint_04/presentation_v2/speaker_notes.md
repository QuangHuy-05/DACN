# Ghi chú người nói: Báo cáo cuối Sprint 4

15 slide, khoảng 12–15 phút. Trạng thái chốt ngày 16/11/2026. Mọi số có nguồn ở `slide_source_map.md`; "R-xx" là báo cáo số xx trong `docs/sprints/sprint_04/`, "83" là `83_sprint4_final_summary_for_slides.md`. Phần "Nếu hỏi" là số để trả lời, không cần đọc. Mã gói nội bộ chỉ xuất hiện ở đây và ở bản đồ nguồn.

## Slide 1. Bìa (30 giây)

Kính thưa thầy, nhóm em gồm Nguyễn Quang Tùng và Nguyễn Quang Huy xin báo cáo kết quả cuối Sprint 4 của đề tài chuẩn hóa và phân giải địa chỉ tiếng Việt qua thay đổi địa giới hành chính 2025. Bài báo cáo đi theo năm câu hỏi: bài toán là gì, đã làm được gì, kết quả ra sao, gặp khó khăn gì và Sprint 5 làm gì. Trọng tâm là ánh xạ địa chỉ mới về địa chỉ cũ. Số liệu chốt đến ngày 16 tháng 11 năm 2026.

## Slide 2. Phân công nhiệm vụ Sprint 4 (30 giây)

Sprint 4 nhóm em chia việc như sau. Bạn Tùng phụ trách dữ liệu và gán nhãn: nguồn văn bản hành chính, tập ứng viên 562 mẫu, pilot và hướng dẫn, gán lặp, track địa chỉ cơ quan, và chép, kiểm các bộ đánh giá ngoài từ phụ lục ngân hàng. Em phụ trách mô hình và thực nghiệm: ánh xạ hai chiều, nhận biết hệ, đo độ tin cậy, thí nghiệm giả thuyết, hệ mới sang cũ cùng đánh giá ngoài, demo, đặc tả và chương kết quả.

Nguồn: nội dung như bản giữa Sprint (slide phân công) cộng hai mục bổ sung theo yêu cầu của chủ dự án 16/11 (phụ lục ngân hàng = A15, A19, A24, C1; hệ mới→cũ = A2–A24).

## Slide 3. Bối cảnh và bài toán nghiên cứu (50 giây)

Từ ngày 01/07/2025 cấp huyện bị bỏ, nhiều xã và phường cũ gộp thành một đơn vị mới, nên từ địa chỉ hệ mới cần khôi phục đơn vị hành chính cũ. Ví dụ lấy từ dữ liệu OpenStreetMap công khai: số nhà 12C phố Hàng Cót, sau 01/07/2025 chỉ ghi phường Hoàn Kiếm, không còn quận; bài toán là xác định địa chỉ này thuộc phường cũ nào trong các phường đã gộp — ở đây là phường Hàng Mã — và khôi phục quận Hoàn Kiếm. Hệ thống gồm bốn bước: tách thành phần, nhận biết hệ, ánh xạ cũ và mới, so hai địa chỉ. Bước cuối chỉ đặc tả ở đồ án này; Sprint 4 tập trung vào ánh xạ chiều mới sang cũ.

Nguồn: ví dụ là dòng 3 của Data 07 (cùng ví dụ bản giữa Sprint, đảo theo chiều mới→cũ); 83 mục 1.

## Slide 4. Tổng quan công việc đã hoàn thành (60 giây)

Hai nhóm việc. Thực nghiệm: chuẩn so sánh hai chiều, hệ mới sang cũ trả lời một phường, một tập hai đến ba phường hoặc từ chối, kiểm tra cuối trên hai tập ngoài mới, baseline Deepparse không huấn luyện. Dữ liệu: năm bộ ngoài, tập ứng viên 562 mẫu, hướng dẫn gán nhãn phiên bản một đến ba, hai văn bản hành chính, đa giác phường cũ mốc 2025.

Nguồn: 83 mục 1 (R-27, R-30, R-38, R-21, R-25, R-64). Chương kết quả, đặc tả T3 và demo (R-20, R-22) không còn trên slide; nếu hỏi thì có hoàn thành.

## Slide 5. Độ phủ thông tin chiều mới sang cũ (75 giây)

Độ phủ thông tin là tỷ lệ dòng nhận một phường hoặc một tập hai đến ba phường. Luật mặc định luôn trả lời nhưng chỉ đúng 0,077. Thêm chỉ mục địa chỉ OSM và cơ chế từ chối, lỗi im lặng giảm từ 554 xuống 24 trên Data 07, độ phủ 0,433. Thêm hình học đường giao đa giác phường cũ lên 0,630. Hệ chính đạt 0,569 trên tập dự trữ và 0,551 trên tập Vietcombank. Lưu ý các cột thuộc những tập khác nhau; đây là chuỗi cải thiện, không phải so sánh trực tiếp.

Nguồn: R-14, R-33, R-42, R-58, R-66, R-79 (83 mục 2). Cột 1–3 là hệ trước (chỉ mục A2; INDEX+GEOM A8; hệ A18 trên A19), cột 4–5 là hệ chính PRIMARY (A24, C1).

## Slide 6. Độ chính xác câu trả lời đơn (80 giây)

Hai cột đầu là hệ trước, hai cột sau là hệ chính. Trên tập dự trữ hệ chính trả lời đơn 292 dòng, đúng 264, sai 28, độ chính xác 0,904; trên Vietcombank 187 dòng, đúng 170, sai 17, độ chính xác 0,909. So với hệ trước, tập dự trữ thêm 128 dòng có thông tin, 48 câu đúng, 4 lỗi; Vietcombank thêm 86 dòng, 42 câu đúng, không thêm lỗi. Tập hai đến ba phường chứa đáp án trong 0,93 đến 0,97 số trường hợp. Tập dự trữ đạt 5/5 tiêu chí khai báo trước, Vietcombank 4/5.

Nếu hỏi: Vietcombank trượt tiêu chí tập (0,932 so với ngưỡng 0,95) (R-79). Hệ đúng ở 157/292 câu đơn mà luật mặc định sai, ngược lại 11 (R-70). Độ chính xác câu đơn trên Data 07 (354/378) cao hơn vì tập khác và nhãn đến từ OSM (số suy ra, không đưa lên slide). Hai tập cuối chỉ được xác nhận sơ bộ.

## Slide 7. Kết quả theo tầng (65 giây)

Phân tầng trên tập Vietcombank. Tầng xã có 42 câu đơn, cả 42 đúng, nhưng độ phủ thông tin chỉ 0,357. Tầng phường 0,635. Địa chỉ có tên đường đạt 0,699, không có tên đường chỉ 0,228. Địa chỉ cấp xã chỉ chiếm 30,8% tập nên tập chưa đại diện cho nông thôn; trên tập dự trữ có 23% địa chỉ không có tên đường. Kết luận: câu trả lời ở xã đáng tin nhưng hiếm, và nơi thiếu bằng chứng nhất cần nguồn dữ liệu mới.

Nguồn: R-79 (bảng phân tầng), R-72 (23%), 83 mục 2 và mục 4. Mẫu số tầng xã 168 dòng (30,77%) theo R-79.

## Slide 8. Bộ dữ liệu đánh giá độc lập (65 giây)

Năm bộ dữ liệu có đáp án không lấy từ OSM, người kiểm đối chiếu mù. Bảng trụ sở xã phường mới kiểm 41 trên 41; phụ lục ngân hàng thứ nhất 152 trên 152; thứ hai 266 trên 266; tập dự trữ 600 trên 600 và Vietcombank 670 trên 670. Hai bộ cuối chỉ ở mức xác nhận sơ bộ toàn bộ, không đối chiếu từng dòng. Mỗi bộ chấm một lần rồi trở thành tập phát triển. Các phụ lục ngân hàng cùng loại nguồn và nghiêng về địa chỉ đô thị.

Nguồn: R-46 (TB729), R-49 (A15), R-58 (A19), R-66 (A24), R-79 (C1); 83 mục 1. Chiều dài thanh tỷ lệ với số dòng.

## Slide 9. Tách thành phần và nhận biết hệ (60 giây)

Ở tách thành phần, PhoBERT-CRF đạt F1 0,9843, luật 0,9112. Mô hình đề xuất không phân biệt được với PhoBERT-CRF qua ba lần huấn luyện lại: 0,9783 cộng trừ 0,0111 và 0,9787 cộng trừ 0,0030; không phân biệt được không có nghĩa là tương đương. Deepparse không huấn luyện chỉ đạt F1 0,3051, đây là số đo của cấu hình cộng ánh xạ khóa, không đánh giá Deepparse nói chung. Ở nhận biết hệ, luật tra bảng đạt 0,9219; luật từ chối khi tên trùng hai hệ không giúp trên dữ liệu thật.

Nguồn: AGENTS mục 9, R-14, R-35, R-40; 83 mục 1. Số đo hậu nghiệm trên test đã xem từ Sprint 3.

## Slide 10. Kỹ thuật ánh xạ mới sang cũ (80 giây)

Bài toán khó vì một phường mới nhận nhiều phường cũ: chỉ 4,1% khóa mới ánh xạ tất định tới một đích, so với 95,3% khóa cũ. Hệ chính lấy phường cũ ứng viên theo bảng sáp nhập, rồi dùng bốn lớp bằng chứng: bỏ phiếu giữa chỉ mục địa chỉ OSM và hình học đường giao đa giác cũ; tên đơn vị cũ còn trong chuỗi, có chặn tên dự án; vị trí đối tượng có tên; thu nhỏ tập theo tỷ lệ độ dài đường. Đầu ra là một phường, tập hai đến ba phường hoặc từ chối.

Nguồn: R-14 (95,3%; 4,1%), R-80 mục 1; 83 mục 3. Lớp 1 = INDEX+GEOM, 2 = B1-BLOCK, 3 = vị trí đối tượng (X1), 4 = tập X3b. Ví dụ Hoàn Kiếm lấy từ Data 07.

## Slide 11. Phương pháp đánh giá (70 giây)

Quy trình có năm bước. Khai báo tiêu chí trước khi chấm. Đóng băng câu trả lời kèm mã băm, hệ chỉ đọc địa chỉ mới. Người kiểm đối chiếu đáp án mù. Chấm một lần với khoảng tin cậy bootstrap theo cụm phường mới. Tập đã dùng trở thành tập phát triển, nên hệ mới cần tập ngoài khác. Bốn thước đo: độ chính xác câu đơn, tỷ lệ tập chứa đáp án, độ phủ thông tin và lỗi im lặng. Kết quả âm được ghi lại cùng kết quả dương.

Nguồn: 83 mục 3 (slide kỹ thuật 2); R-66, R-79 (khai báo trước, mã băm, kiểm mù).

## Slide 12. Hạn chế và các hướng tiếp cận chưa đạt (85 giây)

Năm khó khăn. Mốc ngõ hẻm theo quy định đánh số nhà cho câu mới đúng 0,836, dưới ngưỡng 0,90, nên là kết quả âm. Mô hình xác suất hiệu chỉnh trượt cổng khả thi, chọn đúng chỉ 33 đến 60%. Dùng tên thôn làm điểm neo trượt cổng, dưới 30 dòng. Ghép đa giác theo nghị quyết cải thiện một phần với 74 trường hợp, các tỉnh khác chưa chép. Quần thể đánh giá lệch đô thị, tầng xã mới 30,8%. Các thử nghiệm khác cũng không tăng kết quả, nên giới hạn chủ yếu do dữ liệu.

Nguồn: R-76 (B3), R-77 (N1), R-72 (N10b), R-64 (X6b), R-74a, R-79; kết quả âm khác R-41, 44, 45, 52, 62 (83 mục 4).

## Slide 13. Kế hoạch Sprint 5 (65 giây)

Sprint 5 tập trung vào ánh xạ và dữ liệu hành chính: bốn cải thiện không cần nguồn mới, đã khai báo trước và đang thực hiện (khôi phục khớp tên đường, dùng đối tượng và tòa nhà trong OSM, mốc ngõ chế độ chặt, hạ cấp câu đơn rủi ro cao); bảng nghị quyết các tỉnh còn lại; danh mục thôn sang xã cũ; tập kiểm tra ngoài có địa chỉ nông thôn, cần được cho phép.

Nguồn: 83 mục 5; R-81 (A1–A4). Chưa có ngày cụ thể trong nguồn nên slide không ghi mốc thời gian.

## Slide 14. Phân công nhiệm vụ Sprint 5 (30 giây)

Đây là đề xuất phân công Sprint 5, chờ nhóm xác nhận. Bạn Tùng phụ trách dữ liệu và gán nhãn: tìm và chép nguồn có địa chỉ nông thôn kèm đáp án, chép bảng nghị quyết các tỉnh còn lại, danh mục thôn sang xã cũ, hoàn tất gán track và đo đồng thuận hai người. Em phụ trách mô hình và thực nghiệm: bốn cải thiện mới sang cũ đã khai báo, mô hình xác suất hiệu chỉnh cho tập trả lời, đánh giá trên tập kiểm tra ngoài mới, cập nhật chương kết quả và slide bảo vệ.

Lưu ý: mô hình xác suất hiệu chỉnh từng trượt cổng khả thi ở Sprint 4 (slide 12), nên ở Sprint 5 là thử lại với thiết kế khác, không phải kết quả đã có. Nguồn: yêu cầu của chủ dự án 16/11; 83 mục 5.

## Slide 15. Kết luận (60 giây)

Ánh xạ mới sang cũ đạt độ chính xác câu đơn khoảng 0,90 và trả lời có thông tin cho khoảng 55 đến 57% địa chỉ trên hai tập kiểm tra ngoài. Đóng góp vững nhất là trả lời dạng tập hai đến ba phường, chứa đáp án trong 0,93 đến 0,97 số trường hợp. Giới hạn chủ yếu do dữ liệu: thiếu điểm neo số nhà và địa chỉ nông thôn không có tên đường. Lưu ý: hai tập cuối được xác nhận sơ bộ, cùng loại nguồn, nghiêng về đô thị. Nhóm em xin cảm ơn thầy.

Nguồn: 83 mục 6 (R-66, R-79).
