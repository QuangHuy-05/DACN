# Phản hồi bản phản biện REVIEW_20261204 (tiến độ ghi dần)

Quy ước: `abs` = specialized_project/chapters/front/abstract.tex; `chN` = chapters/main/0N-*.tex; `appC` = chapters/back/appendix-c.tex. Số dòng là vị trí gần đúng sau chỉnh sửa.

## Nghiêm trọng

| # | Vấn đề | Trạng thái | Vị trí sửa |
|---|---|---|---|
| 1 | So 0,077 với 0,904 không cùng mẫu số | Đã sửa; chưa có số luật mặc định trên toàn tập dự trữ, ghi rõ dấu `--` | abs; ch1 (đóng góp 1); ch5 (`tab:default-compare`); ch6 (kết luận); `slides.tex`:617, 885; `speaker_script.md` (slide 14, 23); `qa_prep.md`:21 |
| 2 | Chọn số đẹp (S3, BIDV, T1-PIPE hậu nghiệm, 0,923) | Đã sửa | abs; ch1; ch3 (đồng thuận); ch5 (T1, gộp nguồn); ch6; `slides.tex`:578, 625, 878; `qa_prep.md`:2, 15, 18, 22 |
| 3 | "Kiểm mù" thực tế chỉ là duyệt sơ bộ cả gói | Đã sửa | ch3 ("Duyệt đáp án", bảng bảy bộ); ch5 (giới hạn); ch6 (hạn chế); `slides.tex`:654, 855; `speaker_script.md` (slide 15, 21); `qa_prep.md`:17, 23 |
| 4 | Nhãn test bán tự động, người gán thứ hai là LLM, test trong miền | Đã sửa trong báo cáo | ch3 (kho ngữ liệu T0, đồng thuận); ch5 (dữ liệu, giới hạn); ch6 |
| 5 | Thuật ngữ, số đếm | Đã sửa: bảy bộ (sáu + BIDV), T3 có hệ cơ sở, một định nghĩa luật mặc định, M2-a/M2-b, hai cách đếm câu đơn | ch3 (`sec:meth-default`, bảng bảy bộ, mục câu đơn); ch5 (tên các hệ); ch6; `fig/layers.tex`; `slides.tex`:390, 499--500 |
| 6 | Vấn đề nghiêm trọng thứ 6 (nhãn test/T0 trong miền) | Gộp với mục 4, đã sửa | như mục 4 |

## Nên sửa (23 mục, theo thứ tự trong bản phản biện)

| # | Vấn đề | Kết quả | Vị trí / lý do |
|---|---|---|---|
| 1 | Sáu hay bảy bộ ngoài | Đã sửa | abs; ch3 (`tab:meth-external`); ch1, ch6 |
| 2 | Hai tập đều gọi "thứ ba" | Đã sửa | ch3 bảng bảy bộ; ch5 tên hệ; `slides.tex`:390 |
| 3 | T3 chỉ đặc tả hay đã có hệ cơ sở | Đã sửa | ch3 mở đầu và kết; ch6 bảng ĐACN--ĐATN |
| 4 | Ba định nghĩa luật mặc định | Đã sửa | ch3 `sec:meth-default`; ch5 `tab:default-compare` |
| 5 | Hai cách đếm câu đơn | Đã sửa bằng cách ghi rõ hai biến thể, chưa có số chặt của BIDV | ch3 mục "Hai cách đếm câu đơn"; ch5 bảng BIDV và bảng so sánh |
| 6 | Gộp sáu nguồn như tập kiểm tra | Đã sửa; gộp ba nguồn sau được nêu trước, gộp sáu chỉ mô tả | ch5 mục gộp nguồn; ch6 kết luận; `slides.tex`:640--641 |
| 7 | M2 dùng H1/H2 trùng giả thuyết | Đã sửa thành M2-a/M2-b | ch3 mục M2; `fig/layers.tex`; `slides.tex`:499--500; phụ lục C dùng tên nguồn |
| 8 | Chương 2 nói chỉ có demo CLI | Đã sửa | ch2 mục công cụ; ch4 mục demo; ch6 |
| 9 | Địa chỉ thật trong ví dụ | Đã sửa thành ví dụ giả định | ch1 ví dụ đầu chương |
| 10 | Tuyên bố "lần đầu" quá mạnh | Đã thu hẹp theo khảo sát của nhóm | ch1 đóng góp 1; ch2 khoảng trống |
| 11 | Khái quát quá mức về công cụ khác | Đã sửa | ch1 đặt vấn đề; ch2 bảng công cụ; ch6 so với công cụ |
| 12 | 0,993 của E2 thiếu kết luận | Đã thêm giới hạn E2 | ch3 T2 cũ sang mới; ch5 bảng giả thuyết |
| 13 | Bảng 5.14 tràn chân trang | Đã thu gọn bảng; ảnh PDF trang chứa bảng được xem lại | ch5 Bảng 5.14; PDF `build/main.pdf` trang vật lý 94 |
| 14 | Biên 0,85 khai báo hậu nghiệm | Đã ghi rõ | ch5 mục gộp nguồn; `qa_prep.md`:18 |
| 15 | Dự trữ cùng tài liệu NH-2 | Đã ghi độc lập theo trang, không theo tài liệu | ch3 bảng bảy bộ; ch5 giới hạn; ch6 hạn chế; `qa_prep.md`:25 |
| 16 | Thiếu ablation từng lớp và đối chứng tập lớn nhất | Chưa chạy; đã ghi giới hạn và câu trả lời trung thực | ch5 mục giới hạn; `qa_prep.md`:26--27. Cần tập ngoài mới và phép đo khai báo trước. |
| 17 | Tài liệu quốc tế mới đọc tóm tắt | Chưa thể xác nhận đọc toàn văn; giữ khai báo giới hạn | ch2 mở đầu và cuối. Không thay lời tự nhận khi chưa đọc toàn văn; việc tải nguồn mới cần phép riêng theo AGENTS.md. |
| 18 | Cột phân công còn `[điền]` | Chưa điền; cần hai thành viên xác nhận | phụ lục C; `qa_prep.md`:32. Bảng đầu báo cáo đã đổi tiêu đề thành "mức hoàn thành nhiệm vụ được giao". |
| 19 | Số câu đơn 200--300 sai | Đã sửa thành 59--292 | ch6 hạn chế; `qa_prep.md`:18; `slides.tex`:654 |
| 20 | Chính tả và tên hệ không đều | Đã chuẩn hóa các lỗi `tòan`, `hòan`, `hóan`; có bảng tên hệ, còn thuật ngữ kỹ thuật cần biên tập cuối | ch5 mục "Tên gọi các hệ"; các chương 1--6; slide, kịch bản |
| 21 | Slide ghi hai thay vì ba tập duyệt sơ bộ | Đã sửa | `slides.tex`:654, 855; `speaker_script.md` (slide 15, 21) |
| 22 | Q2, Q15 mô tả sai đồng thuận và T1 | Đã sửa | `qa_prep.md`:2, 15 |
| 23 | Thiếu 12 câu hỏi khó | Đã thêm câu 21--32, nêu rõ phép đo chưa có | `qa_prep.md` mục "12 câu hỏi phản biện" |

## Nhỏ (16 mục, theo thứ tự trong bản phản biện)

| # | Vấn đề | Kết quả | Vị trí / lý do |
|---|---|---|---|
| 1 | Pilot 14 so với 19 | Đã giải thích | ch3 mục ngữ liệu: 14 trong pool, 5 ngoài pool |
| 2 | 300 thay vì 296 địa chỉ | Đã sửa | ch5 mục thời gian chạy; `slides.tex`:748 |
| 3 | Tập ứng viên có thể lớn hơn 3 | Đã nêu cổng từ chối khi từ 4 | ch3 công thức/luật tập ứng viên |
| 4 | Ký hiệu công thức trùng | Đã phân biệt ký hiệu Beta, phương sai hiệu ứng ngẫu nhiên, và giải thích đổi dấu theo cụm | ch2 mục thước đo; ch5 mục thước đo và gộp nguồn |
| 5 | Comment H3 thay E3 | Đã sửa | ch2 comment nguồn bên đồ thị ánh xạ |
| 6 | Khoảng số script lỗi thời | Đã cập nhật | ch4 kiến trúc; `fig/c4_architecture.tex` |
| 7 | Nhãn Hình 3.1 đè chữ | Đã sửa (lượt kiểm 04/12): bỏ nhãn "vẫn rỗng" trên mũi tên hàng dưới, nghĩa được đưa vào chú thích hình | `fig/layers.tex`; PDF `build/main.pdf` trang vật lý 55 |
| 8 | Overfull và cảnh báo hyperref | Đã sửa: log biên dịch cuối không có overfull hbox/vbox hoặc cảnh báo tham chiếu; slide XeLaTeX hai lượt không overfull | ch2 câu dẫn; ch3 bảng bảy bộ; ch5 bảng cùng mẫu số; log biên dịch |
| 9 | PDF cũ trong build | Đã thay tệp PDF đặt tên nộp bằng bản mới nhất (bằng nội dung `build/main.pdf`) | Thư mục `build/` cần chọn đúng tệp khi nộp |
| 10 | Bib metadata | Đã sửa metadata trong phạm vi nguồn đã đối chiếu | `refs/ch2.bib`: `hu2017regression`, `northcutt2021confident` |
| 11 | Bìa ngắt tên đề tài | Đã sửa xuống dòng có chủ ý | `main.tex` tiêu đề |
| 12 | Câu WOTR khó hiểu | Đã viết lại | ch2 bảng nghiên cứu liên quan |
| 13 | Trang đầu không có trong mục lục | Chưa thêm: mẫu khoa không ghi rõ yêu cầu; giữ bố cục template | `main.tex` phần preface. Cần đối chiếu mẫu chính thức trước khi sửa. |
| 14 | S3 quá nhiều chữ số trên slide | Đã làm tròn ba chữ số | `slides.tex`:632 |
| 15 | Chữ slide nhỏ | Chưa nâng toàn bộ lên 10 pt; nội dung vẫn dày | `slides.tex`. Cần một lượt thiết kế lại toàn bộ slide; không ghi là đã đạt. |
| 16 | Thời lượng nói khoảng 19 phút | Chưa xác nhận giới hạn của khoa | `speaker_script.md`; khi có giới hạn chính thức mới cắt slide và lời nói. |

## Kiểm tra lại 04/12/2026 (điều phối)

- Đối chiếu bảng `tab:default-compare` với nguồn 08, 79, 46: khớp (252/546 = 0,462; 189/468 = 0,404; 89/181 = 0,492).
- Biên dịch báo cáo: 126 trang, 0 lỗi, 0 tham chiếu thiếu, 0 overfull > 5pt. Slide: 24 trang, 0 lỗi, 0 overfull vbox.
- Còn lại cho nhóm: lời cảm ơn, hội đồng/GVPB, ngày ký, cột phân công Phụ lục C (mục Nên sửa 18), xác nhận chức danh GVHD, giới hạn thời lượng bảo vệ (mục Nhỏ 16).
