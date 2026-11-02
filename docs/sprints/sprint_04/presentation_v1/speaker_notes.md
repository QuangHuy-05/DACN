# Ghi chú người nói: Báo cáo tiến độ Sprint 4

15 slide, khoảng 12–15 phút. Trạng thái chốt ngày 02/11/2026; nếu báo cáo sau ngày này, kiểm lại vòng 2 gán lặp và track. "Nếu hỏi" là số để trả lời, không cần đọc. Nguồn từng số ở `slide_source_map.md`.

## Slide 1. Bìa (30 giây)

Kính thưa thầy, nhóm em gồm Nguyễn Quang Tùng và Nguyễn Quang Huy xin báo cáo tiến độ Sprint 4 của đề tài chuẩn hóa và phân giải địa chỉ tiếng Việt qua thay đổi địa giới hành chính 2025. Bài báo cáo ngắn, ít kỹ thuật, đi theo năm câu hỏi: đã đi tới đâu, làm được gì, kết quả ra sao, gặp khó khăn gì, và sprint tới làm gì. Số liệu chốt đến ngày hai tháng mười một.

## Slide 2. Phân công (30 giây)

Sprint này nhóm giữ cách chia như Sprint 3. Tùng phụ trách dữ liệu và gán nhãn: hai văn bản hành chính, tập ứng viên 562 mẫu, pilot và hướng dẫn gán nhãn, gán lặp, track địa chỉ cơ quan. Huy phụ trách mô hình và thực nghiệm: ánh xạ hai chiều, nhận biết hệ, đo độ tin cậy, các thí nghiệm giả thuyết, cải thiện kết quả, demo, đặc tả so hai địa chỉ và chương kết quả.

## Slide 3. Đề tài trong một ví dụ (50 giây)

Đây là địa chỉ thật lấy từ dữ liệu OpenStreetMap của nhóm. Cùng một căn nhà 12C Hàng Cót, trước tháng 7/2025 thuộc phường Hàng Mã, quận Hoàn Kiếm; sau đó thuộc phường Hoàn Kiếm, không còn cấp quận. Cả hai cách viết đang cùng tồn tại. Vì vậy hệ thống cần bốn bước: tách thành phần, nhận biết hệ, ánh xạ giữa hai hệ, và so hai địa chỉ. Bước cuối chỉ đặc tả ở đồ án này, hiện thực ở đồ án tốt nghiệp.

## Slide 4. Tiến độ (50 giây)

So với đề cương, năm trong tám hạng mục đã xong; tách thành phần gần xong vì còn Deepparse; dữ liệu và báo cáo đang làm. Không còn hạng mục nào chưa bắt đầu. Về lịch, tuần 8 xong phần thí nghiệm nền, tuần 9 xong pilot và gói cải thiện, hiện nhóm ở cuối tuần 10. Mốc tới là chốt dữ liệu ngày 16/11. Nếu hỏi: Deepparse có giấy phép MIT theo trả lời upstream, chưa kiểm model card, chưa chạy.

## Slide 5. Việc đã hoàn thành (50 giây)

Sprint này có ba nhóm việc. Khoa học: lần đầu đo được ánh xạ hai chiều, so các cách nhận biết hệ, huấn luyện lại ba lần, kiểm bảy trong chín giả thuyết. Dữ liệu: trích hai văn bản hành chính, dựng tập 562 mẫu không trùng dữ liệu cũ, pilot và gán lặp vòng một. Sản phẩm: demo, đặc tả, chương kết quả 22 trang. Ngoài kế hoạch, nhóm tận dụng dữ liệu có sẵn để cải thiện kết quả, có một hướng ủng hộ một phần và một kết quả âm.

## Slide 6. Tách thành phần (50 giây)

F1 càng gần một càng tốt. Luật và CRF khoảng 0,91, hai mô hình học sâu khoảng 0,98, nên học sâu hơn hẳn. Mô hình đề xuất không phân biệt được với PhoBERT-CRF; đây không phải là tương đương. Nếu hỏi: số đầy đủ 0,9112; 0,9076; 0,9843; 0,9821; hiệu ghép cặp +0,0022, khoảng tin cậy chứa không. Test 100 mẫu, 446 span, đã xem từ Sprint 3 nên là hậu nghiệm. Bốn nhãn hiếm có support bằng không.

## Slide 7. Nhận biết hệ (50 giây)

Đầu phân loại của mô hình đề xuất đạt 0,72, luật đạt 0,92, còn ghép thành phần với bảng hành chính đạt 0,97. Tức là tri thức có cấu trúc đang tốt hơn phần học được. Nếu hỏi: chỉ 64 mẫu, năm mẫu lai, nên chênh 0,97 với 0,92 chưa đủ chắc; hiệu mô hình đề xuất so với luật là −0,203, khoảng tin cậy không chứa không. 0,72 tính cả mẫu bị từ chối; không dùng ngưỡng, ba lần huấn luyện đạt 0,880. Trên tập tổng hợp hai bên đều kém.

## Slide 8. Ánh xạ (55 giây)

Đây là thông điệp chính. Tra bảng với luật mặc định, chiều cũ sang mới đúng 0,965, chiều mới sang cũ chỉ 0,077, và 554 trên 600 trường hợp sai mà không cảnh báo, gọi là lỗi im lặng. Nguyên nhân là cấu trúc: phường Hoàn Kiếm mới nhận từ 14 phường cũ, nên quay ngược rất khó. 95,3% khóa cũ tra được duy nhất, khóa mới chỉ 4,1%. Lưu ý 0,965 phụ thuộc cách lấy mẫu Data 07: đúng 335/335 cặp nhập chủ yếu, sai 21/21 cặp một phần.

## Slide 9. Cải thiện chiều mới sang cũ (50 giây)

Nhóm thử dùng tên đường làm bằng chứng và cho phép hệ thống từ chối khi không chắc. Lỗi im lặng giảm từ 554 xuống 264, rồi xuống 24, đổi lại chỉ trả lời 43% số địa chỉ. Khi trả lời thì đúng 90,8%. Nếu hỏi: cùng độ phủ, từ chối ngẫu nhiên còn khoảng 114 lỗi, nên phần lớn mức giảm nhờ tên đường. Kết quả chỉ đo trên Data 07, không ngoại suy, nên trạng thái chỉ là ủng hộ một phần.

## Slide 10. Độ bền (45 giây)

Khi đổi cách viết, mô hình học sâu giảm rõ. Đảo ngược thứ tự mất khoảng 0,4 F1, bỏ dấu phẩy mất khoảng 0,25, hạ chữ thường mất khoảng 0,06. Nếu hỏi: trung bình ba lần huấn luyện lại trên CPU, đo trên test đã xem trước. Đảo thứ tự so với chuỗi dựng lại (0,984 và 0,986); bỏ phẩy, hạ chữ so với chuỗi gốc (0,979 và 0,978). Hạ chữ hại neural gấp khoảng ba lần CRF.

## Slide 11. Tổng kết giả thuyết (50 giây)

Trong chín giả thuyết và thí nghiệm, bảy mục đã kiểm. Hai mục được ủng hộ: mô hình phụ thuộc thứ tự trường, và ánh xạ bất đối xứng. Hai mục ủng hộ một phần. H5 không được ủng hộ ở mô hình đề xuất; ý lai khó nhất thì chưa kết luận được. Hai mục chưa kết luận vì thiếu dữ liệu. H1 và E4 chưa kiểm được. Năm mục đề cương giao cho học kỳ này đều đã có kết luận. Nhóm đã chấp nhận kết quả âm; nhóm xin thầy xác nhận thêm điều này.

## Slide 12. Dữ liệu mới và gán nhãn (50 giây)

Nguồn mới là hai văn bản hành chính của Hà Nội và TP.HCM, cho 562 mẫu ứng viên. Pilot 19 mẫu đã xong, đo được khoảng 1,55 phút mỗi mẫu (trung vị, cận trên). Gán lặp 30 mẫu đã xong vòng một; vòng hai phải cách ít nhất bảy ngày để người gán không nhớ bài. Vòng hai và track 516 mẫu chưa xong, nên độ ổn định và kết quả trên track chưa có số. Track là địa chỉ cơ quan, chưa phải dữ liệu vàng đã phát hành.

## Slide 13. Sản phẩm chạy được (45 giây)

Đây là đầu ra thật của demo, đã rút gọn. Nhập một địa chỉ hệ mới, hệ thống tách thành phần, nhận ra hệ mới, rồi trả về đủ 14 phường cũ kèm cảnh báo, không tự chọn. Thiết kế này đến từ con số 554 lỗi im lặng. Đặc tả so hai địa chỉ có bốn kết luận. Chương kết quả 22 trang có 799 số được kiểm nguồn tự động. Nếu hỏi: demo chạy CPU, không dùng neural, chưa dùng tên đường.

## Slide 14. Khó khăn và cách xử lý (55 giây)

Khó khăn lớn nhất: luật gỡ tên trùng nâng tỷ lệ bắt mẫu lai từ 0,295 lên 0,903 trên dữ liệu tổng hợp, nhưng sai cả 11/11 mẫu hệ cũ có tên trùng trên test; accuracy giảm từ 0,922 còn 0,750. Nhóm giữ nguyên kết quả âm. Track kiểm được mẫu cũ và mới, chưa có lai thật. Nếu hỏi: bản chép có cận trên khoảng 4,8% trên cả 63 dòng, khoảng 11% nếu chỉ tính 27 dòng ngẫu nhiên; chưa có người duyệt hết.

## Slide 15. Kế hoạch và cảm ơn (45 giây)

Đến 16/11, nhóm hoàn tất vòng hai gán lặp, chấm độ ổn định, gán track và chạy năm hệ: luật, CRF, PhoBERT-CRF, mô hình đề xuất có và không ràng buộc. Tuần 13 và 14 viết các chương còn lại, ghép báo cáo và dựng slide bảo vệ. Tuần 15 rà soát và tập trình bày. Deepparse giấy phép đã rõ, chờ quyết định chạy. Nhóm em xin cảm ơn thầy đã lắng nghe và mong nhận góp ý của thầy.
