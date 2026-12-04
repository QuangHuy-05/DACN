# Chuẩn bị trả lời câu hỏi của hội đồng

Nguồn: báo cáo `docs/report/specialized_project` (ch5 = chương thực nghiệm, ch6 = tổng kết, ch2 = cơ sở) và báo cáo Sprint 4, 5 nêu trong ngoặc.

**1. Vì sao từ chối thay vì luôn trả lời?**
Luật mặc định luôn trả lời nên không bao giờ báo mình không chắc: 554 lỗi im lặng trên 600 cặp (benchmark 07) và sai 92/181 dòng ở BIDV. Chế độ M2 chỉ có 3 lỗi im lặng trên BIDV, độ phủ 0,580. Dòng bị từ chối chuyển sang rà soát tay, rẻ hơn một câu sai không cảnh báo. Giá phải trả: 42--45% dòng bị từ chối. (ch5 mục Tính thực tế; Sprint 5 báo cáo 46)

**2. Vì sao chưa có IAA hai người?**
Nhãn T0 do một người gán. Đã đo hai thứ thay thế: độ ổn định một người qua hai vòng (F1 span 0,835, Kappa T1 0,891, 30 mẫu) và đồng thuận người--mô hình (F1 0,923, Kappa T1 0,937, 49 mẫu), không thấp hơn độ ổn định một người. Đây không thay được IAA hai người; gói gán nhãn cho người thứ hai đã chuẩn bị (49 mẫu), nằm trong kế hoạch ĐATN. (Sprint 5 báo cáo 40, 44)

**3. Vì sao các tập ngoài nghiêng về đô thị?**
Nguồn có cặp địa chỉ cũ/mới công khai chủ yếu là phụ lục ngân hàng, tập trung ở đô thị: xã cũ chỉ 14/468 (S3) và 16/181 (BIDV). Nhóm ghi rõ đây là giới hạn và không tuyên bố hiệu quả ở nông thôn. (ch5 Giới hạn; báo cáo 08, 46)

**4. Dữ liệu nông thôn thì sao?**
Chưa có bằng chứng. BIDV: 14/16 dòng xã cũ bị từ chối, độ phủ 0,125, không dòng nào có tên đường tìm thấy trong OSM. Vietcombank tầng xã: độ chính xác 42/42 nhưng độ phủ chỉ 0,357. Các cách thử (tên thôn làm điểm neo) trượt cổng 30 dòng. Cần nguồn mới: danh mục thôn theo xã cũ, tập ngoài có địa chỉ nông thôn. (ch5; báo cáo 48)

**5. BIDV chỉ 59 câu đơn, có đáng tin không?**
Không kết luận mạnh: 56/59 = 0,949, CI [0,873; 1,000], cận dưới dưới 0,90; cần khoảng 283 dòng cho kiểm không kém hơn. Đáp án chỉ qua kiểm tự động, chưa kiểm mù. Nhóm chỉ kết luận hệ không sụp đổ trên một nguồn doanh nghiệp mới; tập chứa đáp án 40/46 = 0,870 còn thấp hơn mức 0,962 của tập phát triển. (ch5 mục BIDV)

**6. Vì sao không dùng mô hình ngôn ngữ lớn làm mặc định?**
Đã thử LLM 7 tỷ tham số cục bộ: tri thức riêng chọn đúng 0,320--0,378; có truy xuất 0,778 (105/135). Phần thêm của chế độ độ phủ cao chỉ đúng 69/88 = 0,784, làm U giảm 134 xuống 32 và hai nguồn xuống dưới 0,90. Ngoài ra tốn khoảng 10 giây mỗi lượt. LLM lớn hơn dành cho ĐATN. (báo cáo 32, 36)

**7. Khác gì công cụ tra bảng hiện có?**
Các công cụ tập trung chiều cũ sang mới, chọn một đích mặc định, tài liệu không công bố lỗi im lặng hay độ chính xác trên tập độc lập. Đồ án đo chiều mới sang cũ, trả một phường/tập 2--3/từ chối, báo cáo lỗi im lặng, độ phủ và CI. Nhưng nhóm chưa chạy các công cụ trên cùng tập nên không tuyên bố "hơn"; chúng hơn đồ án về độ phủ, API, tốc độ. (ch2 mục công cụ; báo cáo 11)

**8. Giấy phép GADM?**
GADM 4.1 cấm phát hành lại. Đa giác phường cũ dẫn xuất chỉ lưu nội bộ (không đưa lên kho công khai), dùng nội bộ trường; slide và báo cáo chỉ nêu số đếm. Đây cũng là lý do nhóm ghi nguồn đa giác là điểm yếu (lệch mốc 30/06/2025). (ch3, ch6; quyết định chủ dự án Sprint 4)

**9. T3 recall thấp (0,369), có ý nghĩa gì?**
T3 mới là hệ cơ sở bằng luật, bảo thủ: precision 1,000, recall 0,330 (luật), 0,369 (kết hợp PhoBERT-CRF và ánh xạ số nhà); 62,6% cặp dương "không xác định" do thiếu số nhà hoặc tên đường. Cặp âm dựng tổng hợp, chưa có cặp khó thật. Mô hình học cho T3 thuộc ĐATN. (báo cáo 21, 38, 43)

**10. Thời gian chạy và khả năng triển khai?**
CPU i7-12700H, không GPU: T0 22,1 ms/địa chỉ (p95 26,9), nạp 97 giây một lần, 1,36 GB; T1-PIPE 0,038 ms; demo không nơ-ron 0,148 ms. T2 mới sang cũ M2 chạy theo lô 181 dòng khoảng 200 giây (1,1 giây/dòng), khoảng 185 giây là dựng hình học; chưa lưu bộ đệm nên chưa đo độ trễ từng yêu cầu. Có demo dòng lệnh và giao diện web cục bộ; chưa có API. Giao diện web: nạp PhoBERT-CRF một lần khoảng 97--105 giây, mỗi yêu cầu khoảng 22--30 ms. (báo cáo 47; 22_demo_readme, mục Giao diện web)

**11. Vì sao chọn M2 làm mặc định?**
Luật khai báo trước (chọn theo độ phủ gộp) sẽ chọn M3 (0,668), nhưng phần thêm của M3 chỉ đúng 0,784 và U giảm 134 xuống 32. M2: độ phủ 0,633, độ chính xác 0,914, 83 lỗi, U 134; M1 (an toàn) U 142 nhưng độ phủ 0,601. Chủ dự án chọn M2 và ghi lại sự lệch khỏi luật. Số này là bằng chứng phát triển; BIDV là lần chấm ngoài đầu tiên của M2. (báo cáo 36)

**12. Vì sao T1-PIPE thay vì mô hình học?**
Đầu T1 của DYN chỉ đạt 0,719, không nhận đúng mẫu lai nào (0/5); lặp lại ở ba seed (0,740 ± 0,092). Huấn luyện lại không khả thi: chỉ 16 mẫu lai (13 phân biệt được) dưới ngưỡng 20. T1-PIPE (span mô hình + luật gazetteer) đạt 0,969, macro-F1 0,982, nhưng so với HEUR-JW chỉ hơn 0,047, McNemar p = 0,25: chưa phân biệt được trên 64 mẫu. (ch5; báo cáo 19, 39)

**13. Hệ số 9 trong tiện ích U lấy ở đâu?**
Là giả định chi phí: một lỗi im lặng đắt gấp chín lần lợi ích một câu đúng. Biến đổi cho U > 0 khi và chỉ khi độ chính xác câu đơn > 0,90, tức hệ số 9 mã hóa mức hòa vốn 0,90. Không phải số đo thực nghiệm; U chỉ so sánh trên cùng tập dòng. (ch5 phương trình tiện ích; báo cáo 35)

**14. ĐACN khác ĐATN thế nào?**
ĐACN: dữ liệu, gazetteer, hệ cơ sở và hệ mới sang cũ đo nghiêm ngặt. ĐATN: chuyển từ "đo được" sang "bảo đảm được": tập trả lời có đảm bảo (conformal theo tầng), đối chiếu với đa giác 3.321 đơn vị mới, nguồn nông thôn, T3 mô hình học, tầng hai với LLM, IAA hai người, API và so sánh định lượng với công cụ hiện có. (ch6 bảng ĐACN--ĐATN)

**15. Đóng góp chính là gì?**
(1) Đo lần đầu chiều mới sang cũ bằng giao thức ngoài: luật mặc định 0,077, hệ đạt câu đơn 0,904 và 0,909 trên hai tập ngoài, gộp sáu nguồn 0,905. (2) Hệ biết từ chối và trả tập: tập chứa đáp án 0,93--0,97 (gộp 0,952). (3) Dữ liệu và gazetteer: bảng ánh xạ nguyên tử, đa giác cũ, sáu tập ngoài độc lập OSM. (4) Hệ cơ sở T0/T1 (F1 0,9843; 0,969). (5) Báo cáo trung thực kết quả âm. (ch1 mục Đóng góp)

**16. Mô hình đề xuất có hơn PhoBERT-CRF không?**
Không đo được: hiệu +0,0022, CI [-0,0091; +0,0137]; ba seed 0,9783 ± 0,0111 so với 0,9787 ± 0,0030. Ràng buộc cấm QuanHuyen có dư địa 0 trên 25 mẫu hệ mới. Giả thuyết H5 không được ủng hộ. Nhóm trình bày đúng như vậy. (ch5 T0)

**17. Giao thức chấm một lần có ý nghĩa gì, có hạn chế không?**
Chống chọn tham số trên tập chấm: khai báo tiêu chí trước, đóng băng câu trả lời kèm SHA-256, người kiểm mù, chấm một lần. Giá phải trả: mỗi tập ngoài dùng xong thành tập phát triển, nên hiện không còn tập sạch; cần nguồn mới cho hệ mới. Kiểm mù ở ba tập lớn mới là xác nhận sơ bộ. (ch3 giao thức; ch6 bài học)

**18. Công suất thống kê của các tập ngoài?**
Mỗi tập khoảng 200--300 câu đơn; phân biệt 0,87 với 0,90 cần khoảng 670 câu (công suất của 199 câu khoảng 0,35). Vì thế chênh lệch 0,904, 0,909, 0,869 không đọc thành xu hướng; nhóm gộp sáu nguồn (0,905, I² = 0,07) và dùng kiểm không kém hơn với biên 0,85 (đạt 5/6 nguồn, S3 cận dưới 0,825). (báo cáo 13)

**19. Địa chỉ không có tên đường xử lý ra sao?**
Là điểm yếu chính: độ phủ 0,23--0,25 so với 0,70--0,74 khi có tên đường; 203/875 dòng (23,2%) của tập dự trữ. Các nỗ lực (mốc ngõ 0,836, tên thôn, khôi phục tên đường, định vị đối tượng ẩn) đều trượt cổng khai báo. Hướng tiếp theo cần nguồn dữ liệu mới. (ch5 kết quả âm, phân tích lỗi)


**20. Demo có dùng mô hình đã huấn luyện không?**
Có, ở giao diện web cục bộ. T0 mặc định dùng PhoBERT-CRF đã đóng băng, chạy trong một tiến trình con bền ở môi trường nơ-ron: nạp một lần khoảng 97--105 giây, sau đó mỗi yêu cầu khoảng 22--30 ms; có công tắc đổi sang luật HEUR-JW để so sánh. T1 là T1-PIPE trên span của bộ tách đã chọn; T2 tra bảng hai chiều (câu đơn, tập hoặc từ chối). Khi mô hình chưa nạp hoặc lỗi, demo tự lùi về luật và báo rõ. Demo dòng lệnh vẫn không dùng mô hình nơ-ron. Chế độ M2 đầy đủ (lớp hình học) chưa phục vụ từng yêu cầu. Span qua web trùng 5/5 với script đóng băng trên 5 chuỗi giả định. Máy chủ chỉ localhost, không ghi địa chỉ ra đĩa. (22_demo_readme, mục Giao diện web; src/demo/web_server.py)
