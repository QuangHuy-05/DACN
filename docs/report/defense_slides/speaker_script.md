# Kịch bản thuyết trình bảo vệ Đồ án Chuyên ngành

Đề tài: Chuẩn hóa và phân giải địa chỉ tiếng Việt qua ranh giới thời gian hành chính. Bộ slide: `slides.tex` / `slides.pdf` (24 slide). Thời lượng ước tính: khoảng 19 phút (tốc độ nói khoảng 3,5 tiếng mỗi giây; cột "Giây" là ước lượng). Mọi con số lấy từ báo cáo `docs/report/specialized_project` và các báo cáo Sprint 4, 5; nguồn từng số ghi trong comment `% nguồn:` của `slides.tex`.

Quy ước: người nói chỉ cần đọc phần trong ngoặc kép; phần in nghiêng là gợi ý thao tác. Ví dụ địa chỉ trên slide là địa chỉ giả định.

| Slide | Nội dung | Giây |
|---|---|---|
| 1 | Bìa | 15 |
| 2 | Mục lục (phần 1) | 8 |
| 3 | Bối cảnh và bài toán | 65 |
| 4 | Bất đối xứng hai chiều | 70 |
| 5 | Công cụ hiện có | 60 |
| 6 | Khoảng trống và định vị | 60 |
| 7 | Mục lục (phần 3) | 8 |
| 8 | Dữ liệu và bảng ánh xạ nguyên tử | 60 |
| 9 | T0 và T1 (phương pháp) | 65 |
| 10 | Hệ T2 mới sang cũ, bốn lớp bằng chứng | 75 |
| 11 | Chế độ M2 và giao thức chấm một lần | 65 |
| 12 | Mục lục (phần 4) | 8 |
| 13 | Kết quả T0 và T1 | 65 |
| 14 | T2 hai chiều và chuỗi cải thiện | 65 |
| 15 | Kiểm tra ngoài | 75 |
| 16 | Chế độ vận hành và đánh đổi | 60 |
| 17 | T3 và thời gian chạy | 60 |
| 18 | Phân tích lỗi | 60 |
| 19 | Mục lục (phần 5) | 8 |
| 20 | Tính thực tế | 60 |
| 21 | Kết quả âm và giới hạn | 70 |
| 22 | Mục lục (phần 6) | 8 |
| 23 | Kết luận và đóng góp | 65 |
| 24 | Đồ án tốt nghiệp, hướng phát triển, cảm ơn | 55 |
| | Tổng | khoảng 1.145 giây, tức khoảng 19 phút |

---

## Slide 1. Bìa

"Kính thưa Quý Thầy Cô và Hội đồng. Nhóm chúng em xin trình bày đồ án chuyên ngành với đề tài chuẩn hóa và phân giải địa chỉ tiếng Việt qua ranh giới thời gian hành chính, do thầy Quản Thành Thơ hướng dẫn. Nhóm gồm Nguyễn Quang Tùng và Nguyễn Quang Huy."

## Slide 2. Mục lục

"Bài trình bày gồm sáu phần: giới thiệu, cơ sở và công trình liên quan, phương pháp, thực nghiệm, thảo luận, và kết luận cùng hướng phát triển."

## Slide 3. Bối cảnh cải cách 2025 và bài toán nghiên cứu

"Từ ngày 01 tháng 7 năm 2025, Việt Nam sắp xếp lại đơn vị hành chính: số tỉnh, thành giảm từ 63 xuống 34, cấp huyện bị bỏ, và nhiều xã, phường được gộp lại. Hệ quả là trong nhiều năm tới, dữ liệu địa chỉ sẽ tồn tại đồng thời ở hai hệ quy chiếu, và một chuỗi địa chỉ còn có thể trộn cả hai hệ.

Từ đó nhóm đặt ra bốn bài toán nối tiếp nhau. T0 là tách thành phần địa chỉ theo lược đồ mười một nhãn. T1 là nhận biết địa chỉ thuộc hệ cũ, hệ mới hay lai. T2 là ánh xạ đơn vị hành chính theo cả hai chiều. T3 là đối sánh hai địa chỉ viết theo hai hệ khác nhau; trong đồ án này T3 dừng ở mức đặc tả và một hệ cơ sở bằng luật. Sơ đồ phía dưới minh họa luồng xử lý với một địa chỉ giả định. Mỗi bước có đầu ra kiểm tra được riêng, và trọng tâm thực nghiệm của đồ án là chiều T2 từ mới về cũ."

## Slide 4. Tính bất đối xứng của ánh xạ hai chiều

"Vì sao chiều từ mới về cũ khó? Bảng sáp nhập chuẩn có 10.602 cạnh, nối 10.040 đơn vị cũ với 3.321 đơn vị mới. Trong bảng này, 95,3 phần trăm khóa cũ chỉ có đúng một đích, nên chiều từ cũ sang mới gần như tất định. Ngược lại, chỉ 4,1 phần trăm khóa mới có đúng một nguồn; trung bình một phường mới nhận đất từ 3,20 phường cũ, nhiều nhất là 15.

Hình bên trái minh họa: một địa chỉ ở phường mới X có thể thuộc phường cũ a, b hoặc c. Nếu dùng một luật chọn đích mặc định, kết quả khác nhau rất nhiều giữa hai chiều: trên 600 cặp của benchmark 07, độ chính xác là 0,965 ở chiều cũ sang mới nhưng chỉ 0,077 ở chiều mới về cũ, với 554 lỗi im lặng, tức câu trả lời sai mà không kèm cảnh báo. Đây là lý do hệ ở chiều mới về cũ cần biết khi nào trả lời và khi nào từ chối."

## Slide 5. Các công cụ tra cứu và chuyển đổi hiện có

"Sau mốc tháng 7 năm 2025, đã có nhiều công cụ chuyển đổi địa chỉ, gồm dịch vụ của Bưu điện Việt Nam, các API bản đồ như VietMap và TrackAsia, và các thư viện mã nguồn mở như vietnamadminunits và underthesea. Nhóm khảo sát qua tài liệu công khai, chưa chạy thử trên tập của đồ án.

Các công cụ này làm tốt ở những điểm đồ án chưa có: bảng ánh xạ phủ toàn quốc, API, xử lý hàng loạt, cập nhật theo nghị quyết, và trả kết quả cho mọi địa chỉ. Tuy nhiên tài liệu của chúng chưa nêu cách xử lý chiều từ mới về cũ dưới cấp phường khi một phường mới gộp nhiều phường cũ. Nơi có nói thì đều chọn một đích mặc định; chưa có công cụ nào công bố tập ứng viên kèm lý do, tỷ lệ lỗi im lặng, hay độ chính xác trên một tập kiểm tra độc lập."

## Slide 6. Khoảng trống nghiên cứu và định vị đồ án

"Từ khảo sát tài liệu và công cụ, nhóm rút ra các khoảng trống. G1: chưa có benchmark chuẩn cho chuẩn hóa địa chỉ tiếng Việt. G3: đơn vị ánh xạ tới nhiều đơn vị bị giải bằng đích mặc định, và tỷ lệ lỗi im lặng chưa được đo. G5: gazetteer thời gian và liên kết bản ghi là hai nhánh chưa giao nhau. G6: đánh giá ngoài, vì các bảo đảm conformal giả định hoán đổi được, còn dịch chuyển giữa các nguồn chưa được đo.

Đồ án nối các nhánh này cho bối cảnh có một mốc gián đoạn đã biết. Nhóm xin nói rõ: đồ án không tuyên bố mô hình đề xuất vượt các hệ cơ sở. Đóng góp nằm ở dữ liệu có nguồn, việc đo tính bất đối xứng, và thiết kế đầu ra cho chiều mới về cũ."

## Slide 7. Mục lục (phần 3)

"Chúng em chuyển sang phần phương pháp."

## Slide 8. Dữ liệu và bảng ánh xạ nguyên tử

"Nguồn hành chính chuẩn là bảng sáp nhập 2025, trong đó mỗi dòng là một cạnh đầy đủ, gồm tỉnh, quận huyện, phường xã cũ trỏ tới tỉnh, phường xã mới. Khóa cũ luôn có đủ ba cấp để tránh trùng tên. Các cạnh được phân loại theo bậc trong đồ thị: một-một, nhiều-một, một-nhiều và nhiều-nhiều, không ép loại này thành loại khác. Trên cơ sở đó, nhóm xây gazetteer đa phiên bản với 14.149 thực thể, 10.597 cạnh nguyên tử và 187 bí danh có vết kiểm toán.

Dữ liệu OSM full-history cho 26.961 đối tượng hệ cũ trước ngày 30 tháng 6 năm 2025. Đa giác phường cũ mốc 2025 có cho 9.302 trên 10.035 khóa cũ, dẫn xuất từ nguồn GADM và nghị quyết, chỉ lưu nội bộ do điều khoản giấy phép. Điểm quan trọng là các tập kiểm tra ngoài ở bảng bên phải: đáp án lấy từ văn bản công bố địa chỉ cũ và mới của cùng một địa điểm, độc lập với OSM."

## Slide 9. Tách thành phần (T0) và nhận biết hệ quy chiếu (T1)

"Với T0, hệ gán nhãn từng đoạn của chuỗi theo mười một nhãn, trong đó nhãn quận huyện chỉ thuộc hệ cũ. Nhóm so sánh các hệ từ đơn giản đến phức tạp: luật cộng gazetteer, CRF tuyến tính, PhoBERT kết hợp CRF, mô hình đề xuất thêm đầu T1 và ràng buộc giải mã, cùng Deepparse không huấn luyện lại làm mốc đối chứng. Thước đo là F1 theo đoạn, khớp chính xác cả ba thành phần.

Với T1, hệ cơ sở là luật tra gazetteer theo hiệu lực trước và sau ngày 01 tháng 7 năm 2025. Hệ chính là T1-PIPE: lấy các đoạn hành chính do mô hình T0 tách ra, rồi tra gazetteer theo luật. Nhóm không huấn luyện lại đầu phân loại T1, vì tập huấn luyện chỉ có 16 mẫu lai, trong đó 13 mẫu phân biệt được, dưới ngưỡng 20 đã khai báo trước."

## Slide 10. Hệ ánh xạ mới sang cũ: bốn lớp bằng chứng

"Đây là phần cốt lõi của đồ án. Từ phường mới, hệ lấy tập các phường cũ có thể chứa địa chỉ theo bảng sáp nhập, rồi thu hẹp bằng bốn lớp bằng chứng chạy lần lượt. Lớp một dùng chỉ mục hơn 26 nghìn điểm địa chỉ OSM và hình học đường giao với đa giác phường cũ. Lớp hai tìm tên đơn vị cũ còn sót trong chuỗi, có chặn các tên dự án và cơ sở. Lớp ba định vị theo đối tượng có tên như thôn hay khu dân cư. Lớp bốn thu hẹp tập theo tỷ lệ độ dài đường nằm trong từng phường cũ, giữ phường có tỷ lệ từ 0,15 trở lên.

Đầu ra có ba dạng: một phường, tập hai đến ba phường, hoặc từ chối. Chỉ riêng chỉ mục địa chỉ cùng quyền từ chối đã giảm lỗi im lặng từ 554 xuống 24 trên benchmark 07, với độ phủ 0,433; thêm hình học đường nâng độ phủ lên 0,630 mà vẫn 24 lỗi."

## Slide 11. Chế độ vận hành M2 và giao thức chấm một lần

"Sau hệ chính, nhóm thêm chế độ M2 với hai bước chỉ áp dụng cho dòng chưa có thông tin: bước thứ nhất dùng PhoBERT-CRF tách tên đường rồi chạy lại luồng hình học; bước thứ hai trả tập bốn đến năm phường khi bằng chứng thu hẹp được. Để so sánh các chế độ, nhóm dùng tiện ích ròng U bằng số câu đơn đúng trừ chín lần số câu đơn sai; hệ số chín mã hóa mức hòa vốn của độ chính xác câu đơn là 0,90.

Điều quan trọng không kém là giao thức đánh giá. Vì dữ liệu nhỏ và người phát triển cũng là người chọn tập chấm, nhóm khai báo tiêu chí trước, đóng băng tham số, đóng băng câu trả lời kèm mã băm SHA-256, nhờ người kiểm đọc mù, chấm mỗi tập đúng một lần, và dùng khoảng tin cậy bootstrap theo cụm. Mọi tiêu chí trượt đều được ghi lại nguyên văn."

## Slide 12. Mục lục (phần 4)

"Tiếp theo là phần thực nghiệm."

## Slide 13. Kết quả T0 và T1

"Ở T0, PhoBERT-CRF đạt F1 0,9843 trên tập test 100 mẫu, hơn rõ hai hệ cơ sở là luật 0,9112 và CRF 0,9076; Deepparse không huấn luyện lại chỉ đạt 0,2984. Mô hình đề xuất đạt 0,9821 và không phân biệt được với PhoBERT-CRF; qua ba lần huấn luyện lại, hai hệ lần lượt đạt 0,9783 và 0,9787.

Ở T1, đầu phân loại học của mô hình đề xuất chỉ đạt 0,719, kém luật gazetteer khai báo trước 0,922. Hệ T1-PIPE đạt 0,969 nhưng được chọn sau khi test đã được xem; hơn luật 0,047, McNemar p bằng 0,25, nên chưa phân biệt được. Test T0/T1 được gợi ý nhãn tự động rồi người duyệt sửa; T0 dùng cùng bộ sinh với train, vì vậy F1 là kết quả trong miền."

## Slide 14. Ánh xạ T2 hai chiều và chuỗi cải thiện

"Bảng bên trái nhắc lại bất đối xứng: cùng một luật mặc định đạt 0,965 ở chiều xuôi và 0,077 ở chiều ngược, hiệu 0,888. Trần của mọi luật chọn một đích cố định chỉ là 94,7 phần trăm ở chiều xuôi và 31,3 phần trăm ở chiều ngược, nên thiết kế đúng ở chiều ngược là trả tập hoặc từ chối.

Biểu đồ bên phải theo dõi độ phủ thông tin, tức tỷ lệ dòng nhận một phường hoặc một tập hai đến ba phường. Từ 0,433 với chỉ mục địa chỉ, đến 0,630 khi thêm hình học đường, rồi hệ chính đạt 0,569 trên tập dự trữ và 0,551 trên Vietcombank. Các cột thuộc những tập khác nhau nên không suy ra mức tăng trực tiếp. Trên cùng các tập ngoài, luật mặc định luôn trả lời và đúng khoảng 0,40 đến 0,49; hệ chính chỉ trả một phường cho khoảng 33 đến 43 phần trăm dòng, với độ chính xác trong phần đó khoảng 0,87 đến 0,91."

## Slide 15. Kiểm tra ngoài

"Đây là kết quả trên các tập ngoài, mỗi tập được chấm đúng một lần. Trên tập dự trữ, hệ chính trả lời 292 câu đơn với độ chính xác 0,904, độ phủ 0,569, và đạt cả năm tiêu chí. Trên Vietcombank là 0,909 với độ phủ 0,551, trượt một tiêu chí vì tập chứa đáp án là 0,932, dưới ngưỡng 0,95. Trên bộ ba ngân hàng thứ ba là 0,869, trượt hai tiêu chí. Trên BIDV, chế độ M2 đạt 56 trên 59 câu đơn, tức 0,949, với 3 lỗi im lặng; nhưng cỡ mẫu nhỏ nên cận dưới khoảng tin cậy chỉ là 0,873, và kết quả chỉ mang tính mô tả.

Gộp ba nguồn chưa dùng để phát triển hệ cuối cho độ chính xác câu đơn 0,894, khoảng dự báo rộng từ 0,619 đến 0,978. Số gộp sáu nguồn 0,905 chỉ là mô tả hậu nghiệm vì gồm ba nguồn phát triển. Luật mặc định luôn trả lời và đúng từ 0,40 đến 0,49 trên các tập này; mức duyệt đáp án ở ba tập sau chỉ là duyệt sơ bộ theo gói, còn BIDV chưa có người duyệt."

## Slide 16. Chế độ vận hành và đánh đổi độ phủ - độ chính xác

"Nhóm so sánh ba chế độ trên năm nguồn phát triển, tổng cộng 2.476 dòng. Chế độ an toàn đạt độ phủ 0,601; chế độ cân bằng, tức M2, đạt 0,633 với độ chính xác câu đơn 0,914; chế độ độ phủ cao đạt 0,668 nhưng độ chính xác rơi xuống 0,903. Phần tăng thêm của chế độ độ phủ cao đến hoàn toàn từ tầng mô hình ngôn ngữ, chỉ đúng 69 trên 88 câu, tức 0,784, làm tiện ích ròng U giảm từ 134 xuống 32.

Vì vậy chủ dự án chọn chế độ cân bằng làm mặc định, dù luật chọn theo độ phủ gộp sẽ chọn chế độ độ phủ cao; sự lệch này được ghi lại. Cần nhấn mạnh năm nguồn này đã dùng để xây hệ, nên đây là bằng chứng phát triển, chưa phải kiểm tra ngoài."

## Slide 17. Đối sánh qua thời gian (T3) và thời gian chạy

"Về T3, nhóm đo một bản luật dựa trên gazetteer trên 2.944 cặp dương và 2.944 cặp âm dựng tổng hợp. Luật bảo thủ nên precision đạt 1,000, còn recall chỉ 0,330 vì 62,6 phần trăm cặp dương rơi vào trạng thái không xác định, chủ yếu do thiếu số nhà hoặc tên đường. Kết hợp PhoBERT-CRF và luật ánh xạ số nhà nâng recall lên 0,369. Đây mới là hệ cơ sở.

Về thời gian chạy, đo trên CPU máy xách tay không có GPU: PhoBERT-CRF mất khoảng 22 mili giây mỗi địa chỉ, nạp mô hình một lần khoảng 97 giây, dùng khoảng 1,4 gigabyte bộ nhớ. T1-PIPE và bản demo dòng lệnh không nơ-ron đều dưới 1 mili giây. Giao diện web chạy PhoBERT-CRF trong một tiến trình riêng, nạp một lần khoảng 97 đến 105 giây, sau đó mỗi yêu cầu khoảng 22 đến 30 mili giây. T2 mới về cũ chế độ M2 hiện chạy theo lô, khoảng 1,1 giây mỗi dòng, phần lớn là dựng lớp hình học."

## Slide 18. Phân tích lỗi

"Biểu đồ bên trái phân rã 875 dòng của tập dự trữ. Điều đáng chú ý là nhóm lớn nhất không phải lỗi: 203 dòng, tức 23,2 phần trăm, không có tên đường, nhiều gấp bảy lần số câu đơn sai là 28 dòng. Nghĩa là hệ từ chối vì thiếu bằng chứng, không phải vì thuật toán yếu.

Bên phải là phân tích lỗi trên BIDV, chỉ để chẩn đoán. Cả 3 lỗi im lặng đều ở lớp tên đường: hai dòng có đường sát ranh giới nơi đa giác phường cũ lệch, một dòng đường trùng tên. Trong 76 dòng từ chối, lý do lớn nhất là tên đường không có trong OSM. Với 16 dòng xã cũ, 14 dòng bị từ chối. Các nhóm lỗi này chủ yếu là giới hạn của dữ liệu mở."

## Slide 19. Mục lục (phần 5)

"Phần thảo luận."

## Slide 20. Thảo luận: tính thực tế của đề tài

"Nhóm chưa khảo sát người dùng hay triển khai thử, nên nhu cầu thực tế được suy ra từ tài liệu và nguồn dữ liệu; chính các tập kiểm tra ngoài là phụ lục đổi địa chỉ do ngân hàng công bố. Giá trị của hệ nằm ở chỗ biết báo không chắc. Luật mặc định để lại 554 lỗi im lặng trên 600 cặp, và sai 92 trên 181 dòng của BIDV; chế độ mặc định của hệ chỉ có 3 lỗi im lặng trên cùng tập.

Cái giá phải trả là khoảng 42 đến 45 phần trăm số dòng bị từ chối và chuyển sang rà soát tay, nên công cụ chưa thay thế được người rà soát. Về triển khai, hệ chạy trên CPU phổ thông, không cần API trả phí; nhưng hiện chỉ có demo dòng lệnh và giao diện web cục bộ, chưa có API; T2 mới về cũ chế độ M2 chạy theo lô; và chưa có bằng chứng cho vùng nông thôn."

## Slide 21. Kết quả âm và giới hạn

"Nhóm giữ lại các kết quả âm vì chúng cho biết giới hạn của dữ liệu. Mốc ngõ hẻm chỉ đúng 0,836. Dữ liệu mở Overture trùng 98,2 phần trăm tên đường với OSM nên không thêm thông tin. Mật độ tòa nhà chọn đúng 0,696. Mô hình ngôn ngữ 7 tỷ tham số chọn đúng 0,32 đến 0,38, và 0,778 khi có truy xuất. Một luật ngữ cảnh cho T1 cải thiện lớn trên dữ liệu sinh nhưng làm độ chính xác trên test giảm từ 0,922 xuống 0,750. Nhiều thử nghiệm cùng chỉ ra một nguyên nhân: thiếu điểm neo số nhà và thiếu tên đường ở nông thôn.

Về giới hạn: các tập ngoài nghiêng về đô thị; địa chỉ không có tên đường chỉ đạt độ phủ 0,23 đến 0,25; đáp án ở tập dự trữ, Vietcombank và S3 chỉ được duyệt sơ bộ theo gói, khác với khai báo tích từng dòng của S3; nhãn test bán tự động có một người duyệt, chưa đo đồng thuận giữa hai người; và độ phủ 0,633 của M2 là bằng chứng phát triển cần tập ngoài mới."

## Slide 22. Mục lục (phần 6)

"Cuối cùng là kết luận."

## Slide 23. Kết luận và đóng góp chính

"Tóm lại, ở T0, PhoBERT-CRF đạt F1 0,9843 trong miền. Ở T1, luật gazetteer khai báo trước đạt 0,9219; T1-PIPE đạt 0,969 nhưng được chọn hậu nghiệm và chưa hơn luật có ý nghĩa thống kê. Ở T2, chiều cũ sang mới đạt 0,965 trên benchmark 07. Chiều mới về cũ: trên các tập ngoài, luật mặc định đúng 0,40 đến 0,49 khi trả lời mọi dòng; hệ chính đúng 0,869 đến 0,909 trên phần câu đơn được trả lời, chiếm khoảng 33 đến 43 phần trăm số dòng. Số 0,077 thuộc riêng benchmark 07. S3 trượt hai tiêu chí; BIDV có tỷ lệ tập chứa đáp án 0,870 và chỉ là lần chấm mô tả. T3 bản luật đạt precision 1,000 và recall 0,369.

Đóng góp vững nhất là cách tiếp cận biết từ chối và trả lời dạng tập, cùng giao thức đánh giá ngoài nghiêm ngặt, cho phép báo cáo đáng tin cậy kể cả kết quả âm. Nhóm cũng xin nhắc các giới hạn: nguồn cùng loại ngân hàng, nghiêng về đô thị."

## Slide 24. Đồ án chuyên ngành, đồ án tốt nghiệp và hướng phát triển

"Đồ án chuyên ngành đặt nền móng đo được. Đồ án tốt nghiệp sẽ chuyển trọng tâm từ đo được sang bảo đảm được: tập trả lời có đảm bảo bằng hiệu chuẩn conformal theo tầng bằng chứng; đối chiếu ranh giới cũ với đa giác 3.321 đơn vị mới; mô hình học cho T3; người gán thứ hai để đo đồng thuận; và đóng gói thành dịch vụ có thể so sánh trực tiếp với các công cụ hiện có. Việc ưu tiên trước tiên là một tập kiểm tra ngoài mới, tối thiểu khoảng 283 câu đơn, ưu tiên nguồn không phải ngân hàng và có địa chỉ nông thôn.

Nhóm xin trân trọng cảm ơn Quý Thầy Cô và Hội đồng đã lắng nghe, và sẵn sàng trả lời các câu hỏi."
