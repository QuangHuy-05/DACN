# Chuẩn bị trả lời câu hỏi của hội đồng

Nguồn: báo cáo `docs/report/specialized_project` (ch5 = chương thực nghiệm, ch6 = tổng kết, ch2 = cơ sở) và báo cáo Sprint 4, 5 nêu trong ngoặc.

**1. Vì sao từ chối thay vì luôn trả lời?**
Luật mặc định luôn trả lời nên không bao giờ báo mình không chắc: 554 lỗi im lặng trên 600 cặp (benchmark 07) và sai 92/181 dòng ở BIDV. Chế độ M2 chỉ có 3 lỗi im lặng trên BIDV, độ phủ 0,580. Dòng bị từ chối chuyển sang rà soát tay, rẻ hơn một câu sai không cảnh báo. Giá phải trả: 42--45% dòng bị từ chối. (ch5 mục Tính thực tế; Sprint 5 báo cáo 46)

**2. Vì sao chưa có IAA hai người?**
Nhãn test T0/T1 do mô hình ngôn ngữ lớn gợi ý rồi một người duyệt và sửa; trong phép đo đồng thuận, người gán thứ hai cũng là mô hình ngôn ngữ lớn, nên hai phép đo không độc lập hoàn toàn. F1 span trên 30 mẫu là 0,862 so với vòng 2 và 0,902 so với vòng 1; Kappa T1 tương ứng 0,891 và 1,000. Số gộp 49 mẫu (F1 0,923; Kappa 0,937) bị 19 mẫu pilot suy biến kéo lên. Độ ổn định một người qua hai vòng là F1 0,835 và Kappa T1 0,891; các khoảng tin cậy F1 chồng nhau, chưa thể nói phép đo nào cao hơn. Chưa có IAA hai người; gói cho người thứ hai đã chuẩn bị. (ch3 mục đồng thuận; Sprint 5 báo cáo 40, 44)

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
(1) Theo khảo sát của nhóm, chiều mới sang cũ ít được đánh giá; đồ án đo cả lỗi im lặng và tỷ lệ trả lời. Trên cùng các tập ngoài, luật mặc định trả lời mọi dòng và đúng 0,40--0,49; hệ chính trả lời một phường cho khoảng 33--43% dòng, đúng 0,869--0,909 trên phần này. Số 0,077 chỉ thuộc benchmark 07. (2) Hệ trả tập hoặc từ chối; tỷ lệ tập chứa đáp án 0,870--0,967 khi tính cả BIDV, chưa ổn định ở ngưỡng 0,95. (3) Bảng ánh xạ nguyên tử, gazetteer và bảy bộ ngoài độc lập với OSM, trong đó BIDV chỉ chấm mô tả. (4) T0 F1 0,9843 trong miền; T1 luật khai báo trước 0,9219, T1-PIPE 0,969 được chọn hậu nghiệm và chưa phân biệt được với luật (p = 0,25). (5) Báo cáo kết quả âm và sai lệch giao thức duyệt đáp án. (ch1, ch3, ch5, ch6)

**16. Mô hình đề xuất có hơn PhoBERT-CRF không?**
Không đo được: hiệu +0,0022, CI [-0,0091; +0,0137]; ba seed 0,9783 ± 0,0111 so với 0,9787 ± 0,0030. Ràng buộc cấm QuanHuyen có dư địa 0 trên 25 mẫu hệ mới. Giả thuyết H5 không được ủng hộ. Nhóm trình bày đúng như vậy. (ch5 T0)

**17. Giao thức chấm một lần có ý nghĩa gì, có hạn chế không?**
Chống chọn tham số trên tập chấm: khai báo tiêu chí trước, đóng băng câu trả lời kèm SHA-256, chấm một lần. Ba tập đầu được chủ dự án tích từng dòng; ở tập dự trữ, Vietcombank và S3, chủ dự án chỉ xem sơ bộ rồi duyệt cả gói, điều phối viên điền kết quả từng dòng. Khai báo S3 yêu cầu tích từng dòng, nên đây là sai lệch giao thức đã ghi trong báo cáo; BIDV chưa có người duyệt. Mỗi tập ngoài dùng xong thành tập phát triển, nên hiện không còn tập sạch cho hệ mới. (ch3 giao thức; ch5 giới hạn; ch6 bài học)

**18. Công suất thống kê của các tập ngoài?**
Các tập có 59--292 câu đơn; phân biệt 0,87 với 0,90 cần khoảng 670 câu (công suất của 199 câu khoảng 0,35). Vì thế chênh lệch 0,904, 0,909, 0,869 không đọc thành xu hướng. Gộp ba nguồn chưa dùng để phát triển hệ cuối cho 0,894 [0,830; 0,936], khoảng dự báo [0,619; 0,978]. Số gộp sáu nguồn 0,905 chỉ là mô tả hậu nghiệm vì gồm ba nguồn phát triển. Biên không kém hơn 0,85 cũng khai báo hậu nghiệm; "đạt 5/6" không phải tiêu chí định trước. (ch5 mục gộp nguồn; báo cáo 13)

**19. Địa chỉ không có tên đường xử lý ra sao?**
Là điểm yếu chính: độ phủ 0,23--0,25 so với 0,70--0,74 khi có tên đường; 203/875 dòng (23,2%) của tập dự trữ. Các nỗ lực (mốc ngõ 0,836, tên thôn, khôi phục tên đường, định vị đối tượng ẩn) đều trượt cổng khai báo. Hướng tiếp theo cần nguồn dữ liệu mới. (ch5 kết quả âm, phân tích lỗi)


**20. Demo có dùng mô hình đã huấn luyện không?**
Có, ở giao diện web cục bộ. T0 mặc định dùng PhoBERT-CRF đã đóng băng, chạy trong một tiến trình con bền ở môi trường nơ-ron: nạp một lần khoảng 97--105 giây, sau đó mỗi yêu cầu khoảng 22--30 ms; có công tắc đổi sang luật HEUR-JW để so sánh. T1 là T1-PIPE trên span của bộ tách đã chọn; T2 tra bảng hai chiều (câu đơn, tập hoặc từ chối). Khi mô hình chưa nạp hoặc lỗi, demo tự lùi về luật và báo rõ. Demo dòng lệnh vẫn không dùng mô hình nơ-ron. Chế độ M2 đầy đủ (lớp hình học) chưa phục vụ từng yêu cầu. Span qua web trùng 5/5 với script đóng băng trên 5 chuỗi giả định. Máy chủ chỉ localhost, không ghi địa chỉ ra đĩa. (22_demo_readme, mục Giao diện web; src/demo/web_server.py)

## 12 câu hỏi phản biện cần chuẩn bị thêm

**21. Số 0,077 và 0,904 có cùng mẫu số không? Luật đúng bao nhiêu trên tập dự trữ?**
Không. 0,077 là 46/600 trên benchmark 07 khi luật trả lời mọi dòng; 0,904 là 264/292 câu đơn do hệ trả lời trong 875 dòng dự trữ. Bảng so sánh hiện chưa có số luật mặc định đúng trên chính 875 dòng, nên không nêu một con số suy đoán. Trên S3, Vietcombank và BIDV, luật đúng lần lượt 0,404, 0,462 và 0,492 khi trả lời mọi dòng. (ch5 bảng so sánh cùng tập; báo cáo Sprint 5/08, Sprint 4/79, Sprint 5/46)

**22. T1-PIPE 0,969 có phải kết quả hậu nghiệm?**
Có. Hệ được chọn ngày 25/11 sau khi tập test đã được quan sát từ tháng 10. Luật gazetteer khai báo trước đạt 0,9219; chênh 0,047 có McNemar p = 0,25 trên 64 mẫu, nên chưa chứng minh hệ mới hơn luật. Cần tập test mới để xác nhận. (ch5 mục T1; phụ lục C)

**23. Ai duyệt đáp án ba tập lớn và vì sao khác khai báo S3?**
Chủ dự án xem sơ bộ toàn gói dự trữ, Vietcombank và S3 rồi duyệt cả gói; điều phối viên ghi kết quả từng dòng theo quyết định đó. Đây không phải phép kiểm độc lập từng dòng. Khai báo S3 yêu cầu tích từng dòng, nhưng Sửa đổi 2 ngày 21/11 đổi sang cách duyệt gói trước khi chấm; báo cáo vẫn ghi đây là sai lệch giao thức, có nguy cơ bỏ sót lỗi chép. BIDV chưa có người duyệt. (ch3 mục duyệt đáp án; ch5 giới hạn)

**24. Nhãn test có nguy cơ thiên lệch neo và phép đo đồng thuận có độc lập không?**
Có nguy cơ neo: mô hình ngôn ngữ lớn gợi ý nhãn rồi một người sửa. Mô hình gợi ý không đọc dự đoán của các hệ được chấm, nhưng việc người duyệt nhìn thấy gợi ý vẫn có thể ảnh hưởng nhãn. Người gán thứ hai trong phép đo đồng thuận cũng là mô hình ngôn ngữ lớn; vì vậy đây không phải IAA hai người và không hoàn toàn độc lập với quy trình tạo nhãn. Trên 30 mẫu, F1 so với vòng 2 là 0,862 và Kappa T1 là 0,891; so với vòng 1, F1 là 0,902. (ch3 mục ngữ liệu và đồng thuận; Sprint 3/37; Sprint 5/40)

**25. Tập dự trữ cùng tài liệu với NH-2 có còn là tập ngoài?**
Tập dự trữ dùng các trang chưa lấy mẫu của cùng phụ lục với NH-2, đã lọc trùng địa điểm; vì vậy nó độc lập theo trang và đáp án độc lập với OSM, nhưng không độc lập theo tài liệu hay nguồn phát hành. Kết quả có thể tương quan với nguồn phát triển và không đại diện cho dịch chuyển sang loại nguồn khác. (ch5 mục giới hạn; Sprint 4/66)

**26. Tập 2--3 phường lớn nhất theo diện tích hoặc dân số sẽ chứa đáp án bao nhiêu?**
Chưa chạy đối chứng đó trên cùng tập ngoài, nên chưa biết hệ hơn nó bao nhiêu. Tỷ lệ chứa đáp án của hệ là 0,870--0,967 tùy tập, nhưng không thể quy phần này thành lợi ích của từng lớp bằng chứng khi thiếu đối chứng cùng mẫu. Đây là thử nghiệm cần khai báo trước trên tập ngoài mới. (ch5 mục tập ngoài và giới hạn)

**27. Mỗi lớp bằng chứng đóng góp bao nhiêu trên tập ngoài cuối?**
Chưa có ablation từng lớp trên tập ngoài cuối. Báo cáo có chuỗi cải thiện trên benchmark 07 và NH-2, song các cột khác tập và khác phiên bản hệ nên không thể coi là đóng góp nhân quả trên S3 hay BIDV. Muốn trả lời phải đóng băng cùng một tập và lần lượt loại từng lớp, ghi số câu đơn đúng, sai, tập chứa đáp án và từ chối. (ch5 mục chuỗi cải thiện và giới hạn)

**28. Nếu đáp án ngân hàng là ánh xạ mặc định, phép đo nói lên điều gì?**
Đây là nguy cơ phụ thuộc cách ngân hàng lập phụ lục: phép đo có thể phản ánh khả năng tái hiện quy ước của họ, không phải vị trí lịch sử thật của một địa chỉ. Luật mặc định chỉ đúng 0,404--0,492 trên ba tập có số đối chứng, nên đáp án không trùng hoàn toàn với luật đó; tuy nhiên chưa loại trừ các quy ước khác. Cần đối chiếu độc lập với vị trí hoặc hồ sơ nguồn khác. (ch5 bảng so sánh và giới hạn)

**29. F1 T0 0,984 có dự báo hiệu quả trên địa chỉ người dùng thật không?**
Chưa. Tập test lấy từ cùng các bộ sinh với train và nhãn được gợi ý tự động rồi người sửa. F1 0,9843 là kết quả trong miền trên 100 mẫu, không thay cho đánh giá trên địa chỉ người dùng thật hoặc nguồn mới. Repo không sử dụng địa chỉ khách hàng thật; cần tập công khai hợp lệ hoặc dữ liệu được cấp phép riêng để kiểm ngoài. (ch3 mục ngữ liệu; ch5 giới hạn; Sprint 3/49)

**30. Đóng góp nghiên cứu là gì khi DYN không hơn và T2 dùng luật?**
Đóng góp đã kiểm là bộ dữ liệu có nguồn, đo bất đối xứng hai chiều và lỗi im lặng, thiết kế ba loại đầu ra (câu đơn, tập, từ chối), cùng giao thức đóng băng và báo cáo cả tiêu chí trượt. Không nhận mô hình DYN là cải thiện có ý nghĩa; các luật T2 là hệ cơ sở có thể tái lập, cần đối chứng mạnh hơn và tập ngoài mới. (ch1 đóng góp; ch5, ch6)

**31. Vì sao hệ số 9 trong U trùng ngưỡng 0,90?**
Vì hệ số 9 chính là giả định chi phí mã hóa điểm hòa vốn 0,90: U = c₁ − 9(n₁ − c₁) > 0 khi độ chính xác câu đơn > 0,90. Đây không phải hệ số học từ dữ liệu và không là bằng chứng độc lập ủng hộ M2. M2 còn được chọn bằng quyết định sau khi xem kết quả phát triển; BIDV là lần chấm ngoài đầu tiên và chỉ mô tả. (ch5 mục chế độ; Sprint 5/36)

**32. Phân công 100%/100% nghĩa là gì, ai làm từng mục?**
Con số 100% ở bảng phân công có nghĩa mỗi thành viên hoàn thành phần nhiệm vụ được giao, không phải mỗi người làm 100% toàn bộ đồ án. Phụ lục C còn cột phân công chưa điền, nên chưa thể xác nhận ai làm từng công việc; nhóm phải điền và tự xác nhận trước khi nộp. Không tự suy ra từ nhật ký kỹ thuật. (trang phân công; phụ lục C)
