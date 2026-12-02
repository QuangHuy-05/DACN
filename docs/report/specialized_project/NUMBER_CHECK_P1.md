# Kiểm số và đọc soát P1 (phần đầu, chương 1-3, hình pipeline/layers/mapping-types)

Phạm vi: `chapters/front/*.tex`, `01-introduction.tex`, `02-background.tex`, `03-methodology.tex`, `fig/pipeline.tex`, `fig/layers.tex`, `fig/mapping-types.tex`. Ngày: 03/12/2026. Biên dịch: `latexmk -pdf -outdir=build_p1 main.tex`, không có lỗi.

Phương pháp: mở lại file nguồn ghi ở `% nguồn:` gần nhất (báo cáo sprint 03/04/05, `README.md`, `docs/data_quality.md`) và đối chiếu từng số; riêng số đồ thị sáp nhập đếm lại trực tiếp từ `data/reference/administrative_units/vietnam-sap-nhap-phuong-xa.csv`.

## Tổng kết

| Mục | Số lượng |
|---|---:|
| Số đã kiểm (nhóm theo bảng dưới; mỗi dòng có thể gồm vài số cùng nguồn) | khoảng 330 |
| Lệch đã sửa | 3 |
| Thiếu nguồn | 0 (hai số đã đổi nguồn ghi chú) |
| Lỗi đọc soát đã sửa | 8 |
| Overfull hbox > 5pt còn lại trong phạm vi | 0 (còn 1 chỗ 0,32pt, bỏ qua) |

## Kết luận 10.035 và 10.040

Hai đại lượng khác nhau, cả hai đúng:
- 10.602 dòng, 10.040 khóa cũ (tỉnh + quận/huyện + phường/xã), 3.321 khóa mới: đếm trực tiếp từ CSV nguồn, kể cả năm chuyển đổi phi nguyên tử (huyện đảo thành đặc khu).
- 10.597 cạnh nguyên tử, 10.035 khóa cũ, 3.316 khóa mới: sau khi loại năm cạnh phi nguyên tử (`sprint_04/09_t2_baseline_results.md` mục 8; 10.040 - 5 = 10.035, 3.321 - 5 = 3.316).
Chương 3 vừa dùng 10.035 khóa cũ vừa dùng 3.321 khóa mới ở một câu (mục tập ứng viên): đã sửa thành 3.316. Mục 3.2.3 đã ghi rõ 10.040/3.321 là số tính cả năm cạnh phi nguyên tử. Mọi nơi khác dùng bộ 10.597/10.035/3.316 đúng định nghĩa.

## Bảng số đã kiểm

| Vị trí | Giá trị | Nguồn | Kết quả |
|---|---|---|---|
| Tóm tắt, ch1 | 63 -> 34 tỉnh, mốc 01/07/2025 | đề cương 1.1 | khớp |
| Tóm tắt, ch1, ch3 | PhoBERT-CRF 0,9843; DYN 0,9821; HEUR-JW 0,9112; CRF 0,9076; T1 HEUR 0,9219 / 64 mẫu | sprint_03/49 | khớp |
| Tóm tắt, ch3 | T1-PIPE 0,969 [0,906; 1,000], macro-F1 0,982; DYN 0,7188; Lai F1 0 | sprint_04/14 bảng T1; sprint_03/49 | khớp |
| Tóm tắt, ch3 | 3 seed 0,9787 ± 0,0030; 0,9783 ± 0,0111 | sprint_04/14 | khớp |
| Tóm tắt, ch3 | Deepparse 0,3051 (0,305 ở ch2) | sprint_04/35 | khớp |
| Tóm tắt, ch3 bảng ann2 | 0,923; 0,937; 0,862 [0,789; 0,927]; 0,902; 1,000; 0,835 [0,761; 0,902]; 0,891; 49/30/19 mẫu | sprint_05/40, sprint_04/38 | khớp |
| ch3 | 315 giờ, 30 mẫu; Kappa 0,891 | sprint_04/38 (315,7-317,0 giờ) | khớp |
| ch3 | pool 562 = 14 + 30 + 516 + 2 | sprint_04/27 | khớp |
| Tóm tắt, ch1, ch3 | 0,077; 554/600; 0,433; 0,630; 24 lỗi | sprint_04/09, 33, 42 | khớp |
| Tóm tắt, ch1, ch3 | 0,904 (292/264/28), 0,967 (175/181), 0,569 (292+181+25)/875 | sprint_04/66 | khớp |
| Tóm tắt, ch1, ch3 | 0,909 (187/170/17), 0,932, 0,551, 546 dòng | sprint_04/79 | khớp |
| Tóm tắt, ch1 | tập chứa đáp án 93-97%; độ phủ 55-57% | 66, 79 | khớp |
| Tóm tắt, ch3 M2 | 0,574 -> 0,633 [0,610; 0,655]; 0,914 [0,895; 0,932]; 0,962; U 134 | sprint_05/36 | khớp |
| ch3 | bộ ba ngân hàng cuối: 468 dòng, 292 cụm, 337/337, 0,9346, +7 thông tin, -5 đúng, +1 lỗi, 14/468 | sprint_05/08, 07 | khớp |
| ch3 bảng ngoài | 188 dòng, 41/41, 126 phường, 199 dòng | sprint_04/46 | khớp |
| ch3 bảng ngoài | 331 dòng, 194 cụm, 152/152 (140 + 12) | sprint_04/49 | khớp |
| ch3 bảng ngoài | 536 dòng, 365 cụm, 266/266; 50 trang | sprint_04/58 | khớp |
| ch3 bảng ngoài | 875 dòng, 533 cụm, 600/600; Vietcombank 546, 670/670 | 66, 79 | khớp |
| ch3 bảng từ chối | 203/50/39/38/27/11/9, tổng 377, tỉ lệ 23,20...1,03% | 80 mục 2.1, 72 | khớp (tổng và tỉ lệ tính lại) |
| ch3 | tầng xã Vietcombank | sprint_04/79 (168/546 = 30,77%) | lệch (ghi 30%, nguồn cũ 197/657) -> đã sửa 31% (168/546) |
| ch3 mục 3.2.3 | 10.602 / 10.040 / 3.321; 137/3/9.432/1.030; 10.597, 10.035, 3.316; loại C 132 | README, 09 mục 8, đếm CSV | khớp |
| ch3 tập ứng viên | "10.035 khóa cũ ánh xạ vào 3.321 đơn vị mới" | 09 mục 8 | lệch -> đã sửa 3.316 khóa mới |
| ch3 tập ứng viên | "gộp từ 2 đến 6 phường cũ" trái với tối đa 15 cùng mục | 09 mục 8 (trung bình 3,20, tối đa 15) | lệch -> đã sửa |
| ch3, ch2 | 95,3% (9.564/10.035); 4,1% (135/3.316); 94,7%; 31,3% | 09 mục 8 | khớp |
| ch3 | 26.961 điểm snapshot; 14.149 thực thể; 10.597 cạnh; 187 bí danh; 5 phi nguyên tử | README, data_quality | khớp |
| ch3 | tập 07: 600 cặp = 244 + 356 | README | khớp |
| ch3 | 9.302/10.035 đa giác; 964 (935 + 28 + 1); 74; 27; 505/579 | sprint_04/63, 64, 80 | khớp |
| ch3 | 20.465 đối tượng, còn 16.135 | sprint_04/62, 80 | khớp |
| ch3 | tau = 0,15; 30 m, 50 m; rủi ro 0,10; B = 10.000 | 80, sprint_05/33, 04 | khớp |
| ch3 | U = 10 c1 - 9 n1, hòa vốn 0,90 | sprint_05/35 | khớp (đã suy lại) |
| ch3 | 240/60/100 mẫu, 446 span; 64/20/16 | sprint_03/49 | khớp |
| ch3 | 0,965; 0,993 cũ -> mới | sprint_04/09, 33 | khớp |
| ch2 bảng đồ thị | 10.602; 10.597; 10.035; 3.316; 9.432/1.030/132/3; 9.564; 135; 3,20 (15) | 09 mục 8 | khớp |
| ch2 | nhóm D 23,5% (141/600), lỗi im lặng 63,1% | 09 mục 7 | khớp |
| ch2 | 670 / 1.400 câu đơn; công suất 0,35; 199 câu đơn; 5-6 nguồn | sprint_05/10c | khớp |
| ch2 | Duarte >95%, 4,5 lần BM25; qox 79,3% (chú thích) | 10d | khớp |
| fig mapping-types | 132 / 9.432 / 3 / 1.030 | 09 mục 8 | khớp |
| fig pipeline, layers | không có số liệu (chỉ 2--3, 4--5, tau, 11 nhãn) | ch3, sprint_05/33 | khớp |
| workload, declaration, signature, abbreviations | không có số liệu thực nghiệm (ngày/MSSV chỉ để trống hoặc thông tin hành chính) | - | không áp dụng |

## Đọc soát đã sửa

1. `abstract.tex` và `01-introduction.tex`: "độ chính xác câu trả lời đơn" -> "độ chính xác câu đơn" (một khái niệm một tên, thống nhất với ch3-6).
2. `abstract.tex`: "gần bằng độ ổn định của một người" -> "không thấp hơn độ ổn định của một người qua hai vòng gán" (đúng với nguồn 40: 0,923/0,862 so với 0,835).
3. `03-methodology.tex`: làm rõ 10.040/3.321 tính cả năm chuyển đổi phi nguyên tử.
4. `03-methodology.tex`: 3.321 -> 3.316 trong mục tập ứng viên.
5. `03-methodology.tex`: bỏ khẳng định "2 đến 6 phường" (mâu thuẫn tối đa 15).
6. `03-methodology.tex`: 30% -> 31% (168/546) kèm đổi nguồn ghi chú sang báo cáo 79.
7. `02-background.tex`: "khảo sát tài liệu không tìm thấy..." -> "trong phạm vi khảo sát của nhóm, chưa tìm thấy..." (nói đúng mức bằng chứng); "hướng ổn định nhất" -> "hướng được các tài liệu ủng hộ nhiều nhất"; "năm nhánh" -> "các nhánh" (chương chỉ có bốn mục khảo sát).
8. Chữ tràn lề: `workload.tex` (cột nhiệm vụ 7,6 -> 6,6 cm), `02-background.tex` (đoạn mở mục 2.1 và cột bảng công trình), `03-methodology.tex` (đoạn danh sách nhãn).

## Điểm để chủ dự án quyết định (không tự sửa)

- `declaration.tex` có câu "quá trình thực hiện có dùng các công cụ hỗ trợ lập trình thông thường": không nêu AI nhưng là nhắc công cụ; cân nhắc giữ hay bỏ theo yêu cầu khoa.
- `02-background.tex` bảng `tab:bg-parsing`, dòng "Hu và cộng sự (IJGIS 2026; GeoExT 2025)" chưa có `\cite`; cần khóa trong `refs/ch2.bib` (xem CITATION_CHECK.md).
- Ch3 mục 3.2.6 dùng một mô hình ngôn ngữ lớn làm người gán thứ hai: đây là phương pháp đo, không phải nhắc công cụ hỗ trợ viết; giữ nguyên.
- Một số khẳng định ch2 (Hàn Quốc, "chưa tìm được công trình ... Pháp 2015, Indonesia", đề cương mục 2.2) chỉ dựa trang tóm tắt; đã có chú thích mức kiểm trong `% nguồn:`.
