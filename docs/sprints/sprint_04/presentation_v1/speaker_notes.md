# Ghi chú người nói: Báo cáo tiến độ Sprint 4

15 slide, khoảng 12–15 phút. Trạng thái chốt ngày 02/11/2026; nếu báo cáo sau ngày này, kiểm lại vòng 2 gán lặp và track. "Nếu hỏi" là số để trả lời, không cần đọc. Nguồn từng số ở `slide_source_map.md`.

## Slide 1. Bìa (30 giây)

Kính thưa thầy, nhóm em gồm Nguyễn Quang Tùng và Nguyễn Quang Huy xin báo cáo tiến độ Sprint 4 của đề tài chuẩn hóa và phân giải địa chỉ tiếng Việt qua thay đổi địa giới hành chính 2025. Bài báo cáo ngắn, ít kỹ thuật, đi theo năm câu hỏi: đã đi tới đâu, làm được gì, kết quả ra sao, gặp khó khăn gì, và sprint tới làm gì. Số liệu chốt đến ngày hai tháng mười một.

## Slide 2. Phân công (30 giây)

Sprint này nhóm giữ cách chia như Sprint 3. Tùng phụ trách dữ liệu và gán nhãn: hai văn bản hành chính, tập ứng viên 562 mẫu, pilot và hướng dẫn gán nhãn, gán lặp, track địa chỉ cơ quan. Huy phụ trách mô hình và thực nghiệm: ánh xạ hai chiều, nhận biết hệ, đo độ tin cậy, các thí nghiệm giả thuyết, cải thiện kết quả, demo, đặc tả so hai địa chỉ và chương kết quả.

## Slide 3. Đề tài trong một ví dụ (50 giây)

Đây là địa chỉ thật lấy từ dữ liệu OpenStreetMap của nhóm. Cùng một căn nhà 12C Hàng Cót, trước tháng 7/2025 thuộc phường Hàng Mã, quận Hoàn Kiếm; sau đó thuộc phường Hoàn Kiếm, không còn cấp quận. Cả hai cách viết đang cùng tồn tại. Vì vậy hệ thống cần bốn bước: tách thành phần, nhận biết hệ, ánh xạ giữa hai hệ, và so hai địa chỉ. Bước cuối chỉ đặc tả ở đồ án này, hiện thực ở đồ án tốt nghiệp.

## Slide 4. Việc đã hoàn thành (50 giây)

Sprint này có ba nhóm việc. Khoa học: lần đầu đo được ánh xạ hai chiều, so các cách nhận biết hệ, huấn luyện lại ba lần, kiểm bảy trong chín giả thuyết. Dữ liệu: trích hai văn bản hành chính, dựng tập 562 mẫu không trùng dữ liệu cũ, pilot và gán lặp vòng một. Sản phẩm: demo, đặc tả, chương kết quả 22 trang. Ngoài kế hoạch, nhóm tận dụng dữ liệu có sẵn để cải thiện kết quả, có một hướng ủng hộ một phần và một kết quả âm.

## Slide 5. Kỹ thuật tách thành phần và nhận biết hệ (60 giây)

Em giới thiệu kiến trúc chính. PhoBERT mã hóa chuỗi địa chỉ, lớp tuyến tính và CRF gán nhãn BIO cho 11 thành phần. Mô hình đề xuất thêm đầu phân loại ba lớp cũ, mới, lai; khi đầu này kết luận hệ mới với ngưỡng 0,7 và biên 0,2 thì giải mã cấm nhãn QuanHuyen. Hệ so sánh gồm luật tra bảng với Jaro-Winkler và CRF đặc trưng thủ công. Nhận biết hệ bằng bảng hành chính lấy thành phần do mô hình tách rồi tra bảng hai bản chụp.

## Slide 6. Kỹ thuật ánh xạ đơn vị hành chính (60 giây)

Từ địa chỉ hệ mới, hệ thống chuẩn hóa tên, tra đồ thị 10.597 cạnh để lấy các phường cũ ứng viên, trung bình 9,07 ứng viên mỗi dòng Data 07. Sau đó tra tên đường trong bản chụp OSM 30/06/2025. Nếu bằng chứng rơi vào đúng một ứng viên thì trả lời, còn lại từ chối kèm cảnh báo. Các địa chỉ đang đánh giá được loại khỏi chỉ mục để tránh rò rỉ. Nếu thầy hỏi: chỉ mục 8.706 dòng, 4.123 tên đường; rò rỉ hàng xóm cùng đường chưa loại hết.

## Slide 7. Tách thành phần (50 giây)

F1 càng gần một càng tốt. Luật và CRF khoảng 0,91, hai mô hình học sâu khoảng 0,98, nên học sâu hơn hẳn. Mô hình đề xuất không phân biệt được với PhoBERT-CRF; đây không phải là tương đương. Nếu hỏi: số đầy đủ 0,9112; 0,9076; 0,9843; 0,9821; hiệu ghép cặp +0,0022, khoảng tin cậy chứa không. Test 100 mẫu, 446 span, đã xem từ Sprint 3 nên là hậu nghiệm. Bốn nhãn hiếm có support bằng không.

## Slide 8. Nhận biết hệ (50 giây)

Đầu phân loại của mô hình đề xuất đạt 0,72, luật đạt 0,92, còn ghép thành phần với bảng hành chính đạt 0,97. Tức là tri thức có cấu trúc đang tốt hơn phần học được. Nếu hỏi: chỉ 64 mẫu, năm mẫu lai, nên chênh 0,97 với 0,92 chưa đủ chắc; hiệu mô hình đề xuất so với luật là −0,203, khoảng tin cậy không chứa không. 0,72 tính cả mẫu bị từ chối; không dùng ngưỡng, ba lần huấn luyện đạt 0,880. Trên tập tổng hợp hai bên đều kém.

## Slide 9. Ánh xạ (55 giây)

Đây là thông điệp chính. Tra bảng với luật mặc định, chiều cũ sang mới đúng 0,965, chiều mới sang cũ chỉ 0,077, và 554 trên 600 trường hợp sai mà không cảnh báo, gọi là lỗi im lặng. Nguyên nhân là cấu trúc: phường Hoàn Kiếm mới nhận từ 14 phường cũ, nên quay ngược rất khó. 95,3% khóa cũ tra được duy nhất, khóa mới chỉ 4,1%. Lưu ý 0,965 phụ thuộc cách lấy mẫu Data 07: đúng 335/335 cặp nhập chủ yếu, sai 21/21 cặp một phần.

## Slide 10. Cải thiện chiều mới sang cũ (50 giây)

Nhóm thử dùng tên đường làm bằng chứng và cho phép hệ thống từ chối khi không chắc. Lỗi im lặng giảm từ 554 xuống 264, rồi xuống 24, đổi lại chỉ trả lời 43% số địa chỉ. Khi trả lời thì đúng 90,8%. Nếu hỏi: cùng độ phủ, từ chối ngẫu nhiên còn khoảng 114 lỗi, nên phần lớn mức giảm nhờ tên đường. Kết quả chỉ đo trên Data 07, không ngoại suy, nên trạng thái chỉ là ủng hộ một phần.

## Slide 11. Độ bền (45 giây)

Khi đổi cách viết, mô hình học sâu giảm rõ. Đảo ngược thứ tự mất khoảng 0,4 F1, bỏ dấu phẩy mất khoảng 0,25, hạ chữ thường mất khoảng 0,06. Nếu hỏi: trung bình ba lần huấn luyện lại trên CPU, đo trên test đã xem trước. Đảo thứ tự so với chuỗi dựng lại (0,984 và 0,986); bỏ phẩy, hạ chữ so với chuỗi gốc (0,979 và 0,978). Hạ chữ hại neural gấp khoảng ba lần CRF.

## Slide 12. Sản phẩm chạy được (45 giây)

Đây là đầu ra thật của demo, đã rút gọn. Nhập một địa chỉ hệ mới, hệ thống tách thành phần, nhận ra hệ mới, rồi trả về đủ 14 phường cũ kèm cảnh báo, không tự chọn. Thiết kế này đến từ con số 554 lỗi im lặng. Đặc tả so hai địa chỉ có bốn kết luận. Chương kết quả 22 trang có 799 số được kiểm nguồn tự động. Nếu hỏi: demo chạy CPU, không dùng neural, chưa dùng tên đường.

## Slide 13. Khó khăn và hướng xử lý (45 giây)

Khó khăn lớn nhất là dữ liệu tổng hợp đánh lừa: luật gỡ tên trùng tăng mạnh trên tập sinh nhưng đổi sai 11/11 mẫu hệ cũ có tên trùng trên test, accuracy từ 0,922 xuống 0,750. Nhóm giữ kết quả âm và dựng dữ liệu thật. Một số nhãn hiếm và quan hệ A, C chưa có dữ liệu nên ghi giới hạn và chuyển sang đồ án tốt nghiệp. Chỗ đĩa từng chặn thí nghiệm neural, nay đã xử lý.

## Slide 14. Kế hoạch Sprint tới (60 giây)

Sprint tới từ 03/11 đến 16/11. Phần dữ liệu: xong vòng 2 gán lặp, gán track theo thứ tự ưu tiên, kiểm chất lượng theo đợt, phân xử, chốt phiên bản dữ liệu. Phần thực nghiệm: đo độ ổn định người gán, đánh giá các hệ trên track, phân tích lỗi trên địa chỉ thật, chạy Deepparse, bổ sung chương kết quả và viết các chương còn lại. Số mẫu track phụ thuộc thời gian gán thực tế.

