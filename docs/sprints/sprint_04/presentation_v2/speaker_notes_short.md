# Lời thuyết trình: Báo cáo cuối Sprint 4 (bản vừa)

Khớp `DACN_11_16_23.pdf` (15 slide). Khoảng 12–14 phút. Số và nguồn đầy đủ ở `speaker_notes.md` và `slide_source_map.md`.

**Slide 1. Bìa**
Kính thưa thầy, nhóm em gồm Nguyễn Quang Tùng và Nguyễn Quang Huy xin báo cáo kết quả cuối Sprint 4 của đề tài chuẩn hoá và phân giải địa chỉ tiếng Việt qua đợt thay đổi địa giới hành chính năm 2025. Bài báo cáo đi qua năm nội dung: bài toán là gì, nhóm đã làm được gì, kết quả ra sao, còn khó khăn gì và Sprint 5 sẽ làm gì. Trọng tâm của sprint này là ánh xạ từ địa chỉ mới về địa chỉ cũ.

**Slide 2. Phân công Sprint 4**
Trong Sprint 4, nhóm em chia việc theo hai mảng. Bạn Tùng phụ trách dữ liệu và gán nhãn. Bạn thu thập văn bản hành chính TB729, TB243, dựng tập ứng viên 562 mẫu, chạy pilot, viết hướng dẫn gán nhãn, đo độ ổn định khi gán lặp, và chép, kiểm các bộ đánh giá ngoài từ phụ lục ngân hàng. Em phụ trách mô hình và thực nghiệm: ánh xạ hai chiều, nhận biết hệ, đo độ tin cậy, kiểm các giả thuyết, xây hệ mới sang cũ và đánh giá ngoài, cùng demo và chương kết quả.

**Slide 3. Bối cảnh và bài toán**
Từ ngày 01/07/2025, cấp huyện bị bỏ và nhiều xã, phường cũ được gộp thành một đơn vị mới. Ví dụ trên slide lấy từ OpenStreetMap: địa chỉ 12C Hàng Cót, sau sáp nhập chỉ còn ghi phường Hoàn Kiếm, thành phố Hà Nội, không còn quận. Từ địa chỉ mới đó, hệ phải trả lời địa chỉ thuộc phường cũ nào trong các phường đã gộp, ở đây là phường Hàng Mã, rồi khôi phục quận Hoàn Kiếm. Hệ thống tổng thể có bốn bước: tách thành phần, nhận biết hệ cũ/mới/lai, ánh xạ giữa hai hệ, và so hai địa chỉ. Bước cuối mới dừng ở đặc tả. Sprint này tập trung vào bước ánh xạ chiều mới sang cũ, vì đây là chiều khó nhất.

**Slide 4. Tổng quan công việc**
Công việc đã hoàn thành chia thành hai nhóm. Về thực nghiệm, nhóm em có chuẩn so sánh cho cả hai chiều ánh xạ. Hệ mới sang cũ có thể trả lời một phường, một tập 2–3 phường, hoặc từ chối khi không đủ bằng chứng. Hệ đã được kiểm tra cuối trên hai tập ngoài mới. Tổng cộng có 7/9 giả thuyết được kiểm, và có thêm baseline Deepparse không huấn luyện. Về dữ liệu, nhóm có năm bộ đánh giá ngoài với đáp án độc lập với OSM, tập ứng viên 562 mẫu không trùng corpus cũ, và hướng dẫn gán nhãn qua ba phiên bản. Độ ổn định khi một người gán lặp đạt F1 0,835, Kappa 0,891. Nhóm cũng có hai văn bản hành chính và đa giác phường cũ mốc 2025 cho 9.302 khoá.

**Slide 5. Độ phủ thông tin**
Thước đo chính ở đây là độ phủ thông tin: tỷ lệ dòng được trả lời bằng một phường hoặc một tập 2–3 phường. Luật mặc định trả lời mọi dòng nhưng chỉ đúng 7,7%, vì phường mới thường gồm nhiều phường cũ. Khi dùng chỉ mục địa chỉ OSM và cho phép từ chối, lỗi im lặng trên Data 07 giảm từ 554 xuống 24, độ phủ đạt 0,433. Thêm hình học đường đối chiếu với đa giác phường cũ, độ phủ lên 0,630. Trên tập ngân hàng thứ hai, hệ trước chỉ đạt 0,401. Hệ chính đạt 0,569 trên tập dự trữ và 0,551 trên tập Vietcombank. Các cột thuộc những tập khác nhau, nên đây là chuỗi cải thiện qua các phiên bản, không phải so sánh trực tiếp.

**Slide 6. Độ chính xác**
Sang độ chính xác. Trên tập dự trữ, hệ chính trả lời đơn 292 dòng, đúng 264, độ chính xác 0,904. Trên tập Vietcombank, hệ trả lời 187 dòng, đúng 170, độ chính xác 0,909. Như vậy độ chính xác ổn định quanh 0,90 trên cả hai tập ngoài. So với hệ trước trên tập dự trữ, hệ chính có thêm 128 dòng có thông tin, 48 câu đúng và chỉ 4 lỗi. Trên Vietcombank, hệ thêm 42 câu đúng mà không thêm lỗi nào. Câu trả lời dạng tập chứa đáp án trong 93–97% trường hợp. Tập dự trữ đạt cả 5 tiêu chí khai báo trước. Vietcombank đạt 4/5, trượt tiêu chí tập chứa đáp án: 0,932, dưới ngưỡng 0,95.

**Slide 7. Theo loại đơn vị và cấu trúc địa chỉ**
Khi phân tích sâu hơn trên tập Vietcombank, câu trả lời ở tầng xã đúng 42/42, nhưng độ phủ chỉ 0,357. Tầng phường đạt 0,635. Khác biệt rõ nhất nằm ở cấu trúc địa chỉ: có tên đường thì độ phủ 0,699, không có tên đường chỉ 0,228. Địa chỉ cấp xã chỉ chiếm 30,8% tập, nên tập này chưa đại diện cho nông thôn. Tóm lại, câu trả lời ở xã đáng tin nhưng hiếm. Địa chỉ không có tên đường là nơi hệ thiếu bằng chứng nhất, và cần nguồn dữ liệu mới.

**Slide 8. Bộ dữ liệu đánh giá độc lập**
Để kiểm tra hệ ngoài dữ liệu dùng khi xây dựng, nhóm em dựng năm bộ đánh giá có đáp án lấy từ văn bản hành chính và phụ lục ngân hàng, không lấy từ OSM. Mọi dòng được kiểm đều khớp đáp án: 41/41 dòng ở bảng trụ sở, 152/152 và 266/266 ở hai phụ lục ngân hàng, 600/600 ở tập dự trữ, 670/670 ở Vietcombank. Ba bộ đầu được kiểm mù từng dòng; hai bộ cuối mới xác nhận sơ bộ. Mỗi bộ chỉ chấm một lần rồi chuyển thành tập phát triển, nên hệ mới cần một tập ngoài khác. Hạn chế là các phụ lục ngân hàng cùng loại nguồn và nghiêng về địa chỉ đô thị.

**Slide 9. Tách thành phần và nhận biết hệ**
Ở hai bước phía trước của pipeline: với tách thành phần, PhoBERT-CRF đạt F1 0,9843, cao hơn luật 0,9112. Mô hình đề xuất không phân biệt được với PhoBERT-CRF qua ba lần huấn luyện lại, 0,978 so với 0,979. Không phân biệt được không có nghĩa là tương đương. Deepparse không huấn luyện chỉ đạt 0,305, nhưng đây là số đo của một cấu hình cụ thể, không phải đánh giá Deepparse nói chung. Với nhận biết hệ, luật tra bảng vẫn tốt nhất với độ chính xác 0,92, còn luật từ chối khi tên trùng hai hệ không giúp trên dữ liệu thật. Kết luận là học sâu phù hợp cho tách thành phần, còn ở nhận biết hệ thì tri thức hành chính có cấu trúc vẫn mạnh hơn.

**Slide 10. Phương pháp ánh xạ mới sang cũ**
Bài toán khó vì một phường mới nhận nhiều phường cũ. Như phường Hoàn Kiếm mới gồm Hàng Mã, Hàng Bạc, Hàng Đào, Hàng Bồ và nhiều phường khác. Theo bảng sáp nhập, 95,3% khoá cũ chỉ có đúng một đích, nhưng ở chiều ngược lại chỉ 4,1% khoá mới như vậy. Hệ chính bắt đầu từ các phường cũ ứng viên theo bảng sáp nhập, rồi dùng bốn lớp bằng chứng. Một là bỏ phiếu giữa chỉ mục địa chỉ OSM và hình học đường giao đa giác phường cũ. Hai là tên đơn vị cũ còn trong chuỗi, có chặn tên dự án. Ba là vị trí các đối tượng có tên trong OSM. Bốn là thu nhỏ tập theo tỷ lệ độ dài đường. Mỗi bước thêm một loại bằng chứng. Địa chỉ không đủ bằng chứng thì hệ từ chối thay vì đoán.

**Slide 11. Quy trình đánh giá**
Để kết quả đáng tin, nhóm em theo một quy trình cố định gồm năm bước. Khai báo tiêu chí trước khi chấm. Đóng băng câu trả lời kèm mã băm, và hệ chỉ được đọc địa chỉ mới. Người kiểm đối chiếu đáp án mà không thấy câu trả lời của hệ. Chấm một lần, với khoảng tin cậy bootstrap theo cụm phường. Tập đã dùng thì chuyển thành tập phát triển. Bốn thước đo là: độ chính xác câu đơn, tỷ lệ tập chứa đáp án, độ phủ thông tin và lỗi im lặng. Kết quả âm cũng được ghi lại đầy đủ. Nhờ vậy, số trên tập ngoài đáng tin hơn số trên tập phát triển.

**Slide 12. Hạn chế và hướng chưa đạt**
Đây là các khó khăn chính và những cách nhóm em đã thử. Với đường đi qua nhiều phường cũ, nhóm thử dùng mốc ngõ hẻm theo quy định đánh số nhà, nhưng câu mới chỉ đúng 0,836, dưới ngưỡng 0,90. Mô hình xác suất hiệu chỉnh trượt ngay cổng khả thi, chỉ chọn đúng 33–60%. Dùng tên thôn làm điểm neo cũng trượt cổng vì dưới 30 dòng. Ghép đa giác theo nghị quyết chỉ cải thiện một phần, vì các tỉnh khác chưa chép. Cuối cùng, quần thể đánh giá còn lệch về đô thị. Thay ngưỡng, kết hợp phiếu, dùng trục đường hay chặn chỉ mục đều không tăng kết quả. Vì vậy giới hạn hiện nay chủ yếu do dữ liệu, không do tinh chỉnh.

**Slide 13. Kế hoạch Sprint 5**
Về kế hoạch Sprint 5: nhóm em đã khai báo trước bốn cải thiện không cần nguồn mới. Đó là khôi phục khớp tên đường, dùng vị trí đối tượng và toà nhà trong OSM, mốc ngõ ở chế độ chặt, và hạ cấp câu đơn rủi ro cao thành tập. Bốn cải thiện này đã chạy xong trên tập phát triển và đều cho kết quả âm, càng khẳng định giới hạn nằm ở dữ liệu. Vì vậy hướng chính của Sprint 5 là nguồn hành chính: bảng nghị quyết sắp xếp của các tỉnh còn lại, danh mục thôn sang xã cũ, và một tập kiểm tra ngoài có địa chỉ nông thôn. Các việc cần nguồn mới chỉ bắt đầu khi được phép.

**Slide 14. Phân công Sprint 5**
Phân công dự kiến cho Sprint 5 như sau. Bạn Tùng tìm và chép nguồn có địa chỉ nông thôn kèm đáp án, chép bảng nghị quyết các tỉnh còn lại, dựng danh mục thôn sang xã cũ, và hoàn tất gán track cùng đo đồng thuận hai người. Em tiếp tục cải thiện hệ ánh xạ mới sang cũ trên nguồn mới, thử lại mô hình xác suất hiệu chỉnh với thiết kế khác, đánh giá trên tập kiểm tra ngoài mới, và cập nhật chương kết quả cùng slide bảo vệ.

**Slide 15. Kết luận**
Tóm lại, có ba ý chính. Thứ nhất, hệ ánh xạ mới sang cũ đạt độ chính xác câu đơn khoảng 0,90 và trả lời có thông tin cho khoảng 55–57% địa chỉ trên hai tập kiểm tra ngoài. Thứ hai, đóng góp vững nhất là trả lời dạng tập 2–3 phường, chứa đáp án trong 93–97% trường hợp. Thứ ba, giới hạn chủ yếu do dữ liệu: thiếu điểm neo số nhà, và địa chỉ nông thôn thường không có tên đường. Muốn tăng tiếp thì cần nguồn dữ liệu mới. Lưu ý là hai tập kiểm tra cuối mới được xác nhận sơ bộ, cùng loại nguồn và nghiêng về đô thị. Nhóm em xin cảm ơn thầy đã lắng nghe và góp ý.
