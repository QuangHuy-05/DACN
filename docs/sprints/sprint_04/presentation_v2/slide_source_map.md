# Bản đồ nguồn số: Báo cáo cuối Sprint 4

Đối chiếu từng slide của `sprint4_final_report.pdf` (15 trang) với `docs/sprints/sprint_04/83_sprint4_final_summary_for_slides.md` (gọi là "83"). Mọi số trên slide đều có trong 83; không có số nào được tính mới. "R-xx" là báo cáo số xx do 83 trích. Mã gói nội bộ chỉ ghi ở file này và ở `speaker_notes.md`.

Tên mô tả trên slide và mã nội bộ tương ứng:

| Trên slide | Mã nội bộ |
|---|---|
| Hệ chính | PRIMARY (A24) |
| Tập dự trữ | A24 (R-66) |
| Phụ lục Vietcombank | C1 (R-79) |
| Phụ lục ngân hàng thứ nhất | A15 (R-49) |
| Phụ lục ngân hàng thứ hai | A19 (R-58) |
| Bảng trụ sở xã/phường mới | TB729 (R-46) |
| Hệ trước | hệ A18 (REF-A18); Data 07: INDEX+GEOM (A8, R-42) |
| Chỉ mục địa chỉ OSM | A2 (R-33) |
| Data 07 | `07_bidirectional_pairs_verified.csv` (600 cặp, OSM) |

## Theo từng slide

| Slide | Số hoặc khẳng định | Nguồn trong 83 |
|---|---|---|
| 2 | Phân công Sprint 4 (Tùng: nguồn văn bản TB729, TB243, 562 mẫu, pilot, guideline, gán lặp, track, chép và kiểm phụ lục ngân hàng; Huy: ánh xạ hai chiều, nhận biết hệ, độ tin cậy, hệ mới→cũ và đánh giá ngoài, demo, đặc tả, chương kết quả) | Bản giữa Sprint (slide phân công) và yêu cầu chủ dự án 16/11; không có số ngoài 562 |
| 14 | Phân công Sprint 5 (đề xuất, chờ nhóm xác nhận) | Yêu cầu chủ dự án 16/11; nội dung theo 83 mục 5 (R-81) |
| 3 | Ví dụ 12C Phố Hàng Cót; Hoàn Kiếm (sau 01/07/2025) → Hàng Mã, Quận Hoàn Kiếm (trước 01/07/2025) | Ví dụ của bản giữa Sprint (Data 07, dòng 3), trình bày theo chiều mới → cũ; 83 mục 1 (T2 mô tả) |
| 3 | Bốn bước T0–T3; T3 chỉ đặc tả | AGENTS mục 1; 83 mục 1 (đặc tả T3) |
| 4 | 5 bộ; 562 mẫu, 0 trùng corpus cũ; hướng dẫn v1 → v3; F1 0,835; Kappa T1 0,891 | 83 mục 1, dữ liệu gán nhãn (R-27, R-30, R-38) |
| 4 | 126 và 161 đơn vị; đa giác 9.302 khóa | 83 mục 1, nguồn hành chính (R-21, R-25, R-64) |
| 4 | Chưa xong: track và đo đồng thuận hai người gán | 83 mục 5 (gán nhãn: hoàn tất track; đo IAA hai người) |
| 5 | 0,433; 0,630; 0,401; 0,569; 0,551 | 83 mục 2, bảng chuỗi cải thiện |
| 5 | Luật mặc định 0,077; lỗi im lặng 554 → 24 | 83 mục 2, hai dòng đầu |
| 5 | Độ phủ thông tin = tỷ lệ dòng nhận một phường hoặc tập 2–3 phường | 83 mục 2, tiêu đề |
| 6 | 354/24; 127/11; 264/28; 170/17 (cột) | 83 mục 2: 378/354/24; 138/127/11; 292/264/28; 187/170/17 |
| 6 | 0,904; 0,909 | 83 mục 2 |
| 6 | +128 dòng, +48 đúng, +4 lỗi; +86 dòng, +42 đúng, không thêm lỗi | 83 mục 2 (R-66, R-79) |
| 6 | 0,93–0,97 tập chứa đáp án | 83 mục 6; mục 2 (0,932 Vietcombank) |
| 6 | 157/292 và 11 | 83 mục 2 (R-70) |
| 6 | 5/5 và 4/5; 0,932 < 0,95 | 83 mục 2 |
| 7 | Xã 0,357; phường 0,635; có đường 0,699; không đường 0,228; 42/42 | 83 mục 2, theo tầng (R-79) |
| 7 | 30,8% tầng xã; 23% không có tên đường tập dự trữ | 83 mục 4 (R-79, R-72) |
| 8 | 41/41; 152/152; 266/266; 600/600; 670/670 | 83 mục 1, dữ liệu đánh giá ngoài |
| 8 | Hai bộ cuối xác nhận sơ bộ | 83 mục 1; cảnh báo cuối 83 |
| 9 | 0,9112; 0,9843; 0,3051 (cột); 0,9783 ± 0,0111; 0,9787 ± 0,0030; 0,9219 | 83 mục 1 |
| 9 | Chú thích: hậu nghiệm trên test; không đồng nghĩa với tương đương; Deepparse chỉ là cấu hình cộng ánh xạ khóa | 83 mục 1; AGENTS §9 (02/11); R-35 |
| 10 | 95,3% khóa cũ, 4,1% khóa mới | 83 mục 3 (R-14) |
| 10 | Luồng: tập ứng viên → bỏ phiếu → tên đơn vị cũ → vị trí đối tượng → thu nhỏ tập → trả lời/từ chối | 83 mục 3 (R-80 mục 1) |
| 10 | Ví dụ Hàng Mã, Hàng Bạc, Hàng Đào, Hàng Bồ → Hoàn Kiếm | Bản giữa Sprint (Data 07); 83 nói "nhiều phường cũ", slide không nêu số |
| 11 | Khai báo trước, mã băm, người kiểm mù, chấm một lần, CI bootstrap theo cụm, tập đã dùng thành tập phát triển | 83 mục 3, slide kỹ thuật 2 |
| 12 | 0,836 < 0,90; 33–60%; dưới 30 dòng; 74 trường hợp; 23%; 30,8% | 83 mục 4, bảng khó khăn |
| 12 | Các thử nghiệm khác không tăng kết quả | 83 mục 4, dòng cuối |
| 13 | Bốn cải thiện; bảng nghị quyết; danh mục thôn → xã cũ; tập nông thôn (cần phép); hoàn tất track; IAA hai người; cập nhật chương | 83 mục 5 (R-81) |
| 15 | 0,90; 55–57%; 0,93–0,97; giới hạn do dữ liệu | 83 mục 6 (R-66, R-79) |
| 15 | Cảnh báo: sơ bộ, cùng loại nguồn, đô thị, Vietcombank trượt tiêu chí tập | 83, "Cảnh báo phải giữ" |

## Điểm đơn giản hóa hoặc diễn giải

| Điểm | Xử lý |
|---|---|
| Slide 5, 6 gộp cột của các tập khác nhau (Data 07, ngân hàng thứ hai, tập dự trữ, Vietcombank) | Ghi chú nhỏ: đọc như chuỗi cải thiện, không so sánh trực tiếp; độ chính xác câu đơn không tăng theo chuỗi, chỉ độ phủ thông tin tăng |
| Slide 6, "Hệ trước (Data 07)" | Là INDEX+GEOM (A8) trên Data 07; nhãn Data 07 đến từ OSM (xem R-36 về độ khớp nội bộ) |
| Slide 10, ví dụ Hoàn Kiếm | 83 nêu "gộp 2–6 phường cũ" cho phường nói chung; slide chỉ vẽ 4 tên và ghi "nhiều phường cũ", không nêu số |
| Slide 13 | 83 không có ngày cho Sprint 5 nên không vẽ trục thời gian |
| Tên "bảng trụ sở xã/phường mới" | Tên mô tả của TB729; không ghi địa chỉ hay số điện thoại |
| Slide "Tiến độ so với cuối Sprint 3" bị bỏ theo yêu cầu chủ dự án 16/11 | Số so sánh Sprint 3/Sprint 4 (83 mục 1) chỉ còn ở ghi chú; slide "Sản phẩm" cũng bỏ |
| Chưa dùng: H1, E4, các số CI | Giữ ở ghi chú người nói; slide không có CI |
