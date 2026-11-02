# Review độc lập: slide báo cáo tiến độ Sprint 4

**Ngày:** 02/11/2026. **Nhánh:** `sprint4_group1`. **Đối tượng:** `docs/sprints/sprint_04/presentation_v1/` (`sprint4_progress_report.tex`, `.pdf`, `speaker_notes.md`, `slide_source_map.md`). **Hợp đồng:** `17j_agent_prompt_progress_slides.md`, `.agents/skills/hcmut-slide-designer/references/progress_report_structure.md`.

Số slide dưới đây là **số trang PDF** (1–15). Hợp đồng 17j đánh số lệch 1 vì slide phân công là "1b": slide 5 của 17j là trang 6 của PDF.

## 1. Phán quyết

**CHẤP NHẬN CÓ ĐIỀU KIỆN. Không có phát hiện CHẶN.** Mọi con số trên slide khớp nguồn gốc và run, chiều cao cột đúng số, đầu ra demo là đầu ra thật, hai thư mục export đúng là trống, không có địa chỉ hay số điện thoại từ TB729/TB243. Vấn đề nằm ở **cách diễn giải**: 5 chỗ khiến người nghe hiểu mạnh hơn nguồn cho phép. Nên sửa 5 mục QUAN TRỌNG trước khi trình bày; mỗi mục chỉ đổi vài chữ, riêng mục Q3 cần chủ dự án quyết về Deepparse.

## 2. Phát hiện

### CHẶN

Không có.

### QUAN TRỌNG

**Q1. Slide 8: thiếu "tra bảng, luật mặc định"; câu kết luận nói về "mô hình" trong khi ở đây không có mô hình nào.**
0,965 và 0,077 là của `T2-LOOKUP-DEFAULT-MAIN`, tức tra bảng với luật mặc định (14 b3). Slide không nêu điều này, nên tiêu đề "mới→cũ gần như luôn sai" đọc thành kết luận chung, và "không phải do mô hình yếu" không có đối tượng. Ngay slide 9 lại cho thấy cùng chiều đó tốt lên nhiều: accuracy 0,560 khi thêm tên đường, theo 33 §3.1, và số này không có trên slide.
*Cách sửa:* tiêu đề "Tra bảng với luật mặc định: cũ→mới gần đúng hết, mới→cũ gần như luôn sai" (rút gọn nếu tràn). Dòng Nghĩa là: "Chênh lệch đến từ cấu trúc cải cách: một phường mới có nhiều phường cũ để chọn, luật mặc định không đủ thông tin."

**Q2. Slide 7: kết luận "tra bảng tốt hơn đầu phân loại học" chỉ đúng trên tập test 64 mẫu; trên tập tổng hợp accuracy đảo chiều.**
Ba seed cục bộ (14 b2) trên `synth_eval`: T1-PIPE-PCRF 0,494, DYN có ngưỡng 0,541, DYN argmax 0,609. `Lai` recall trên data06 thì vẫn nghiêng về tra bảng (0,295 so với 0,048). Chú thích chỉ nêu 0,295, nên người nghe không biết thứ tự accuracy đổi. Dòng Nghĩa là viết không giới hạn tập đo.
*Cách sửa:* Nghĩa là "**Trên tập test**, tri thức hành chính có cấu trúc đang tốt hơn đầu phân loại học được." Thêm vào chú thích: "Trên tập tổng hợp, hai bên đều kém, accuracy khoảng 0,49 (tra bảng) và 0,54 (mô hình đề xuất)."

**Q3. Slide 4 và 15: "Tách thành phần: Xong" nhưng đề cương yêu cầu "Baseline đầy đủ" có Deepparse, và kế hoạch không nhắc Deepparse.**
Đề cương mục 5.1 liệt kê Deepparse zero-shot và fine-tuned; mục 6 giao T0 "Baseline đầy đủ". Tile có ghi "Deepparse chưa chạy", nhưng nhãn "Xong" và câu "6 hạng mục xong" vẫn là tuyên bố đầy đủ. Bảng cũ ở 15 §0 ghi "Có" vì khi đó Deepparse bị chặn license; theo 24 quyết định 4, lý do chặn đó đã hết, chỉ còn cần phép cài và tải. Slide 15 và 34 §6 đều không có việc này, nên câu hỏi "Deepparse thì sao?" chưa có câu trả lời trên slide.
*Cách sửa (chủ dự án chọn một):* (a) rút Deepparse khỏi danh sách có lý do, ghi vào tile; (b) đổi nhãn tile thành "Đang làm" hoặc "Gần xong", chú thích thành 5 xong / 3 đang làm, thêm một dòng vào slide 15. Dù chọn cách nào, cần ghi trạng thái theo sau đó vào `slide_source_map.md`.

**Q4. Slide 11 mâu thuẫn bề ngoài với slide 9 ở E2.**
Slide 11 hỏi "Dùng tên đường có giảm lỗi ánh xạ một-nhiều?" và ghi "Chưa kết luận"; slide 9 có tiêu đề nói dùng tên đường làm lỗi còn 24/600. Đề cương định nghĩa E2 cho cả hai chiều, nên giảng viên có lý do hỏi ngay. Nguồn giải thích được: E2 "chưa kết luận" là do Data 07 không tách được ở chiều cũ→mới (14 hàng E2; 33 §6 ý 1), còn kết quả slide 9 là gói bổ sung, chỉ trên Data 07, trạng thái "ủng hộ một phần".
*Cách sửa:* thêm vào chú thích slide 11: "E2 chưa kết luận ở chiều cũ→mới vì Data 07 mỗi đơn vị cũ chỉ có một đích; kết quả chiều mới→cũ ở slide 9 là bổ sung, ủng hộ một phần, chỉ trên Data 07."

**Q5. Slide 14: "kiểm lại 63 dòng, không lỗi" và nhãn "Xong" mạnh hơn nguồn.**
Reviewer của bản chép (`review_g2_2b_20261019.md`) đọc 63/199 dòng; đó là **một AI cùng loại đọc lại, không phải người**, và báo cáo giữ `HUMAN_REVIEW_REQUIRED`. Trong 63 dòng chỉ 27 dòng là mẫu ngẫu nhiên; cận trên tỷ lệ lỗi với 27 dòng này khoảng 11%, trong khi ghi chú người nói chỉ nêu 4,8%. Ngoài ra chỉ TB729 là bản scan, TB243 có lớp chữ, nên "Văn bản nguồn là bản scan" nói gộp.
*Cách sửa:* cột khó khăn "Một văn bản nguồn là bản scan". Cột xử lý "AI chép từ ảnh; AI khác đọc lại 63/199 dòng, không lỗi; người gán đối chiếu ảnh khi gán". Nhãn "Đang kiểm". Ghi chú slide 14: "cận trên khoảng 4,8% trên cả 63 dòng, khoảng 11% nếu chỉ tính 27 dòng ngẫu nhiên; chưa có người duyệt hết."

### NHỎ

| # | Slide | Vấn đề | Cách sửa |
|---|---|---|---|
| N1 | 8 | "Từ cũ đi tới mới dễ" nhưng hình có Điện Biên (4 đích, ví dụ A của 22 §4) và Tràng Tiền ("Tách — một phần") | Đổi hai tên đó thành Hàng Bồ, Hàng Gai (đều "Hợp nhất toàn bộ"); sửa dòng slide 8 trong bảng nguồn |
| N2 | 3 | "phường đổi tên" (từ 17j), nhưng Data 07 ghi `Hợp nhất toàn bộ`, và slide 8 cho thấy 14 phường cũ | Đổi thành "phường sáp nhập" |
| N3 | 5, 13 | Tiêu đề "Sản phẩm", dòng Nghĩa là "sản phẩm báo cho người dùng", nhưng demo tự in "Demo tối thiểu, không phải sản phẩm" (22). Demo cũng không dùng tên đường, nên cách làm ở slide 9 chưa có trong demo | Slide 13: "Demo trả đủ ứng viên, không chọn im lặng"; Nghĩa là dùng chữ "demo". Thêm vào ghi chú: demo chưa dùng tên đường |
| N4 | 13 | Dòng cảnh báo bị cắt mà không có dấu; thật ra còn "Luật mặc định sai im lặng 554/600 ở chiều mới→cũ (Data 07)." Các dòng T0, tình huống cũng được bỏ | Thêm "..." cuối dòng cảnh báo, hoặc ghi "(đầu ra rút gọn)" ở dòng lệnh |
| N5 | 9 | 90,8% là cận trên theo 33 §7 (còn rò rỉ hàng xóm); 151/260 câu trả lời đến từ một phường. Hình 554 → 264 → 24 không thể hiện phép tách công (554 → khoảng 114 → 24) mà gạch đầu dòng nói tới | Chú thích thêm "90,8% nên đọc là cận trên". Giữ số 114 ở ghi chú (đã có) |
| N6 | 10 | Tiêu đề và Nghĩa là nói "mô hình" chung, số chỉ của hai mô hình neural. Mốc so khác nhau: đảo thứ tự so với chuỗi dựng lại (0,984 / 0,986), bỏ phẩy và hạ chữ so với chuỗi gốc (0,979 / 0,978) | Đổi thành "mô hình học sâu"; thêm mốc so vào ghi chú |
| N7 | 7 | Nhãn "Ghép với bảng hành chính" không cho biết cột này dùng span của mô hình neural; HEUR-JW cũng dùng bảng. 0,72 tính cả mẫu bị từ chối dưới ngưỡng; argmax ba seed 0,880 | Đổi nhãn thành "Mô hình tách + bảng hành chính"; thêm 0,880 vào "Nếu hỏi" |
| N8 | 11 | Tiêu đề "7/9 giả thuyết" gộp 5 giả thuyết và 4 thí nghiệm. H5 có hai ý: 14 ghi "Lai khó nhất" chỉ là không kết luận được | "7/9 giả thuyết và thí nghiệm đã kiểm"; thêm ý H5 vào ghi chú |
| N9 | 4, 15 | "4 hệ đã đo" và "chạy 5 hệ trên track": hệ thứ năm (`PROPOSED-NO-CONSTRAINT`) không xuất hiện trên slide | Ghi rõ 5 hệ trong ghi chú slide 15 |
| N10 | 14 | "dựng dữ liệu thật: Đang làm" gợi ý track sẽ kiểm được luật gỡ tên trùng; `Lai` do người viết vẫn `NEEDS_NEW_SOURCE` (19) | Ghi chú: "track kiểm được mẫu cũ và mới, chưa có lai thật" |
| N11 | 5, 6, 7, 8, 9, 10, 2, 4 | Thuật ngữ chưa giải thích: "seed", "Data 07", "track", "HEUR-JW" | "ba lần huấn luyện khác khởi tạo"; "Data 07 (600 cặp địa chỉ từ OSM)"; giải thích track ở lần đầu; bỏ "HEUR-JW" khỏi nhãn cột |
| N12 | Ghi chú 5 | "một hướng thành công": gói này chỉ là ủng hộ một phần, chỉ trên Data 07 | "một hướng ủng hộ một phần" |
| N13 | Ghi chú 11 | "Chủ dự án đã chấp nhận kết quả âm" là lời tài liệu nội bộ, không phải lời nói với thầy | "Nhóm đã chấp nhận..." |
| N14 | Ghi chú 12 | 1,55 phút/mẫu là trung vị và là cận trên (29: có thể đã cộng đôi phần đối chiếu ảnh); chỉ tính Label Studio là 0,62 | Thêm "trung vị, cận trên" |
| N15 | Ghi chú 4 | "bằng chứng giấy phép MIT": 24 ghi model card **chưa kiểm** | Thêm "theo trả lời upstream, chưa kiểm model card" |
| N16 | 2 | Đường kẻ dọc giữa hai cột bị đứt ở các khoảng `\addlinespace`; một phần ba dưới trang trống | Bỏ đường kẻ dọc hoặc thay bằng `\vspace` trong ô |

**Khác hợp đồng nhưng chấp nhận:** tên script ở dòng lệnh slide 13 (17j mục 12 yêu cầu lệnh demo); TB729/TB243 ở slide 2 (17j mục 1b); mã H/E ở slide 11 (17j mục 10); bảng 9 dòng ở slide 11 (17j cho phép, dù skill ghi tối đa 5).

## 3. Bảng đối chiếu số

Cột "Run" nghĩa là tôi đọc trực tiếp từ file kết quả; các dòng còn lại đọc từ báo cáo gốc.

| Slide | Số trên slide | Nguồn gốc | Run | Kết quả |
|---|---|---|---|---|
| 3 | 12C, Phố Hàng Cót; Hàng Mã, Hoàn Kiếm → Hoàn Kiếm | Data 07 dòng 3, `node:11675985421` | CSV | Khớp |
| 4 | Tuần 8–15; 15/10; 20–21/10; 16/11 | 15 §4, 18, 32, 33 | | Khớp; 02/11 là ngày cuối tuần 10 |
| 4, 11 | 5 mục giao học kỳ này; H1, H4, E2 sang ĐATN | Đề cương mục 6 (trang 10), 14 | | Khớp |
| 5, 12 | 562 = 14 + 30 + 516 + 2; 0 trùng Sprint 3 | 27 | | Khớp (397 TB729 + 165 TB243) |
| 5, 13 | 22 trang; mọi số có nguồn | `main.pdf` 22 trang | Script kiểm số: 799 dòng, 0 lỗi | Khớp; hạn chế: kiểm theo giá trị, không theo vị trí (34 §5) |
| 6 | Cột và nhãn 0,91 / 0,91 / 0,98 / 0,98 | 0,9112; 0,9076; 0,9843; 0,9821 (14 b1) | | Khớp; tọa độ trong tex đúng 4 chữ số |
| 6 | 0,9787 ± 0,0030; 0,9783 ± 0,0111 | 14 b1 | `tier2_mean_std.csv` | Khớp |
| 6 | 4 nhãn chưa có mẫu | 14 d5 | | Khớp |
| 7 | Cột và nhãn 0,72 / 0,92 / 0,97 | 0,719; 0,922; 0,969 (14 b2) | | Khớp |
| 7 | 64 mẫu; 5 lai; DYN recall lai 0 | 14 b2 | | Khớp |
| 7 | "chênh 0,97 và 0,92 chưa đủ chắc" | 10 §6: +0,047 [0,000; 0,103], McNemar 3/0 | | Khớp |
| 7 | 0,295; 0,740 ± 0,092 | 14 b2 | | Khớp; xem Q2 |
| 8 | 0,965; 0,077; 554/600 | 14 b3 | 33: 46 đúng, 554 im lặng | Khớp |
| 8 | 95,3%; 4,1% | 09: 9.564/10.035; 135/3.316 | | Khớp |
| 8 | 14 phường cũ | 22 §4 | Bảng nguồn: 14 dòng mã 00070; demo: 14 | Khớp |
| 8 | 600 cặp, chỉ B và M | 14 b3 | CSV: N-1 244, M-N 356 | Khớp |
| 9 | Cột 554 / 264 / 24; độ phủ 100 / 100 / 43% | 33 §3.1 | `t2r_main.csv` L2: 336 đúng/600 (264 sai); 260 trả lời, 236 đúng (24 sai) | Khớp |
| 9 | 90,8% | 236/260 = 0,9077 | Như trên | Khớp |
| 9 | 14/23 cụm; hỏng ở "một phần" | 33 §3.1, §3.3 | | Khớp |
| 10 | 0,455; 0,382; 0,241; 0,257; 0,063; 0,066 | 32 §1, §2 | `tier2_mean_std.csv`: 0,4546; 0,3817; 0,2405; 0,2571; 0,0628; 0,0660 | Khớp |
| 10 | Khoảng 0,4; 0,25; 0,06 | Làm tròn theo 17j | | Chấp nhận |
| 11 | 9 trạng thái; 7/9 | 14 mục a | | Khớp; nội dung câu hỏi khớp đề cương mục 5.2–5.3 |
| 12 | Vòng 1 xong 20/10; từ 27/10 | Export vòng 1 ngày 20/10; 168 giờ | Thư mục export | Khớp |
| 12 | 19 = 14 + 5 | 29 | | Khớp |
| 13 | Toàn bộ dòng đầu ra | 22 §4 ví dụ B | Chạy lại, xem mục 4 | Khớp, rút gọn (N4) |
| 13 | Bốn kết luận | 20 | | Khớp, rút gọn tên |
| 14 | 11/11 | 31 §4.1, §5 | | Khớp |
| 14 | 63 dòng | `review_g2_2b_20261019.md` | | Khớp số, xem Q5 |
| 15 | 16/11; 17–30/11; 1–7/12 | 15 §4, 18 §2 | | Khớp |
| Ghi chú | −0,203; 335/335; 21/21; ~114; 0,903; 0,750; 1,55 | 14, 31, 33, 29 | Data 07: 21 cặp "một phần" | Khớp |

## 4. Trung thực, trạng thái, demo, dữ liệu, tinh thần báo cáo

- **"Không phân biệt được":** slide 6 giữ đúng chữ và có câu "không có nghĩa là tương đương". Đạt.
- **0,965 có chú thích** (slide 8), **A2 ghi chỉ trên Data 07** (slide 9), **số test ghi hậu nghiệm** (slide 6, 7, 10). Đạt.
- **Không trình bày như đã có kết quả:** độ ổn định người gán và track ghi "chưa đo" (slide 12); holdout không xuất hiện; Deepparse "chưa chạy"; E4, H1 "chưa kiểm". Đạt.
- **Trạng thái thực tế:** `repeat_round2_export_20261027/` và `track_export_20261020/` trống, kiểm ngày 02/11. Slide ghi "chưa xong" là đúng. Thư mục vòng 1 có 3 file.
- **Demo:** chạy lại trong `~/.venv_dacn`, mã thoát 0. Mọi dòng trên slide trùng đầu ra thật, ứng viên 1, 2, 9 đúng thứ tự. Địa chỉ đúng cột `DiaChi_Moi` Data 07 dòng 3.
- **Địa chỉ và số điện thoại:** so 2.250 ô văn bản của ứng viên TB729, TB243 và tập 562 mẫu với `.tex`, ghi chú, bảng nguồn: 0 trùng cụm; 0 chuỗi dạng số điện thoại. Chỉ có tên văn bản TB729, TB243 ở slide 2 và tên phường trong bảng hành chính công khai.
- **Tinh thần báo cáo tiến độ:** không mã gói nội bộ, không CI hay p-value trên thân slide; tối đa 5 gạch đầu dòng; các slide kết quả có dòng "Nghĩa là"; có hình TikZ/pgfplots ở 8 slide (3, 4, 6–10, 12), vượt mức ≥ 5. Dấu ± ở chú thích là độ lệch chuẩn ba seed theo 17j, không phải CI.
- **Hiển thị:** đã xem 15 trang ở 160 dpi, phóng to thêm vùng tile slide 4 ở 300 dpi. Tiếng Việt đúng dấu, không tràn, không chồng chữ, nhãn số không đè chú giải. Biên dịch lại bằng xelatex hai lượt vào thư mục tạm: 15 trang, 0 Overfull/Underfull, chữ trùng bản nộp. Ghi chú người nói 78–91 từ mỗi slide, tổng khoảng 12 phút. Không tạo file phụ trong thư mục slide.

## 5. Slide phân công

Slide 2 và tên người ở slide 15 là **đề xuất của phiên điều phối, chờ chủ dự án xác nhận** (17j mục 1b; `slide_source_map.md`). Trên slide và trong ghi chú không có dấu hiệu nào cho biết điều này. Review này không đánh giá phân công đúng hay sai.

## 6. Phần chưa kiểm

- Không đọc lại 19, 21, 23, 25 thành từng số: slide không dùng trực tiếp số riêng của 21 và 23; đã đối chiếu các kết luận liên quan bằng tìm kiếm trong báo cáo.
- Không tính lại F1, accuracy T1, accuracy T2 từ prediction; chỉ đọc báo cáo và bảng run. Không chấm lại `metrics.json` của T0.
- `tests` không chạy; số 713 test không có trên slide.
- Không xác minh model card Deepparse, không gọi mạng.
- Không kiểm trạng thái Libpostal so với đề cương mục 5.1; khi xử lý Q3 nên xem cùng lúc.
- `DYN − HEUR-JW` và `DYN − CRF-INDEP` ở T0 không có phép so ghép cặp trong 11; "học sâu hơn hẳn" ở slide 6 với mô hình đề xuất dựa trên hai CI không giao nhau (14 b1). Tôi coi đủ cho slide, không liệt kê thành phát hiện.
- Không thử chiếu trên màn hình thật; đánh giá độ đọc được dựa trên ảnh render.
