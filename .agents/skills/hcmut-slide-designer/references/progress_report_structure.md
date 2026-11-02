# Cấu trúc báo cáo tiến độ (chế độ mặc định cho báo cáo Sprint)

Mục tiêu: người nghe hiểu được **đã đi tới đâu, làm được gì, kết quả ra sao, vướng gì, tiếp theo làm gì** trong 10–15 phút, không cần đọc mã hay biết chi tiết thí nghiệm.

## 1. Năm câu hỏi phải trả lời, đúng thứ tự

| Phần | Câu hỏi | Nội dung | Số slide gợi ý |
|---|---|---|---|
| Mở đầu | Đề tài là gì? | Bìa; một ví dụ địa chỉ trước/sau thay đổi; luồng xử lý trong một hình | 2 |
| 1. Tiến độ | Đã đi tới đâu? | Yêu cầu của đề cương so với trạng thái (xong / đang làm / chưa làm), mốc thời gian | 1–2 |
| 2. Việc đã xong | Sprint này hoàn thành gì? | Nhóm công việc và sản phẩm cụ thể, không liệt kê theo mã gói nội bộ | 1–2 |
| 3. Kết quả | Kết quả ra sao, nghĩa là gì? | Mỗi slide một kết quả, ưu tiên biểu đồ hoặc hình, kèm dòng "Nghĩa là" | 4–5 |
| 4. Khó khăn | Vướng gì, xử lý thế nào? | Bảng khó khăn → cách xử lý → trạng thái, nói thẳng cả kết quả âm | 1 |
| 5. Kế hoạch | Sprint tới làm gì? | Trục thời gian, việc cụ thể, ai làm, sản phẩm mong đợi | 1 |
| Kết | Cảm ơn | Một slide ngắn hoặc ghép vào slide kế hoạch | 0–1 |

Tổng 12–15 slide, thời lượng 10–15 phút.

## 2. Quy tắc nội dung

1. **Tiêu đề là một câu nói lên thông điệp**, không phải tên mục. Sai: "Kết quả T2". Đúng: "Tra từ cũ sang mới gần đúng hết, chiều ngược lại gần như luôn sai".
2. **Mỗi slide một ý.** Tối đa 5 gạch đầu dòng, mỗi dòng tối đa khoảng 12 từ.
3. **Mỗi ý một con số chính.** Không đưa khoảng tin cậy, p-value, mã băm vào thân slide trừ khi con số đó là điểm chính. Chi tiết để trong ghi chú người nói.
4. **Dùng từ thường, giải thích thuật ngữ lần đầu gặp.** Ví dụ: "lỗi im lặng" = trả lời sai mà không cảnh báo. Không dùng mã gói nội bộ (WP3a, G2-4a, A1…), tên script, tên file.
5. **Dòng "Nghĩa là":** mỗi slide kết quả kết thúc bằng một câu nói kết quả có ý nghĩa gì với bài toán.
6. **Đơn giản hóa không được làm sai.** Giữ các cảnh báo làm đổi ý nghĩa: kết quả chỉ trên một tập cụ thể, số đo trên tập đã xem trước, số ước lượng, "không phân biệt được" khác "tương đương". Đặt thành chú thích nhỏ cuối slide.
7. **Việc chưa xong ghi là chưa xong.** Không trình bày kế hoạch hoặc ước lượng như kết quả.

## 3. Hình minh họa (mỗi bài ít nhất 4 hình)

Ưu tiên vẽ bằng TikZ hoặc pgfplots để sắc nét và đồng màu `bkblue`. Mỗi hình có một ý, chữ đủ đọc khi chiếu.

| Loại hình | Dùng để | Ví dụ |
|---|---|---|
| Ví dụ trước/sau | Cho thấy bài toán | Cùng một địa chỉ viết theo hệ cũ và hệ mới, tô màu từng thành phần |
| Luồng xử lý | Cho thấy hệ thống hoạt động thế nào | Chuỗi địa chỉ → tách thành phần → nhận biết hệ → ánh xạ |
| Biểu đồ cột | So sánh kết quả | Tối đa 5 cột, tô đậm cột cần chú ý, ghi số trên cột |
| Sơ đồ quan hệ | Giải thích nguyên nhân | Nhiều phường cũ gộp vào một phường mới |
| Trục thời gian | Tiến độ, kế hoạch | Mốc đã qua tô đậm, mốc tới tô nhạt |
| Thanh tiến độ, phễu | Trạng thái công việc, dữ liệu | Tập ứng viên → đã gán → đã kiểm |
| Đầu vào/đầu ra thật | Cho thấy sản phẩm chạy được | Lệnh demo và kết quả thật, rút gọn nếu cần |

Bảng chỉ dùng khi so sánh nhiều thuộc tính; tối đa 5 dòng, 4 cột.

## 4. Ghi chú người nói

Mỗi slide có ghi chú 60–100 từ trong file riêng: nói gì, con số chi tiết nếu bị hỏi, nguồn số.
