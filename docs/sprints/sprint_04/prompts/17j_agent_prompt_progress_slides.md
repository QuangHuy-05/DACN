# Prompt: dựng slide báo cáo tiến độ Sprint 4

Dùng cho một phiên agent mới. Skill: `.agents/skills/hcmut-slide-designer/` (chế độ **báo cáo tiến độ**). Không cần Khối chung của tài liệu 07 vì gói này không chạy thí nghiệm, nhưng vẫn áp các ràng buộc ở cuối prompt.

```text
Bạn dựng bộ slide BÁO CÁO TIẾN ĐỘ Sprint 4 cho đồ án chuyên ngành tại D:\DACN (nhánh sprint4_group1). Người nghe là giảng viên hướng dẫn. Mục tiêu: nghe xong biết đã đi tới đâu,
làm được gì, kết quả ra sao, có khó khăn gì, sprint tới làm gì. KHÔNG đi sâu kỹ thuật.

ĐỌC TRƯỚC
1. .agents/skills/hcmut-slide-designer/SKILL.md và references/progress_report_structure.md (quy tắc nội dung bắt buộc), references/beamer_preamble_template.tex.
2. docs/sprints/sprint_04/34_sprint4_summary_for_slides.md: nguồn nội dung chính; số trên slide lấy từ đây hoặc báo cáo gốc nó dẫn.
3. docs/sprints/sprint_03/presentation_v1/sprint3_review_sprint4_plan.tex: lấy nguyên bìa (đề tài, GVHD, thành viên, MSSV), preamble, footer, assets, fonts để đồng nhất với lần trước.
4. docs/sprints/sprint_04/22_demo_readme.md (ví dụ demo), 15_group2_group3_plan.md (lịch), 24_owner_decisions_20261015.md.

FILE BẠN SỞ HỮU (chỉ tạo trong thư mục này)
docs/sprints/sprint_04/presentation_v1/: sprint4_progress_report.tex, sprint4_progress_report.pdf, speaker_notes.md, slide_source_map.md.
Dùng lại fonts và assets bằng đường dẫn tương đối tới docs/sprints/sprint_03/presentation_v1/ (Path và \graphicspath), không sao chép. File phụ LaTeX (.aux, .log, .nav, .snm, .toc, .out) không để lại trong thư mục; ảnh xem trước để ngoài repo.

TRẠNG THÁI PHẢI KIỂM TRƯỚC KHI VIẾT (số có thể đã đổi so với tài liệu 34)
- Có file trong data/interim/annotation/sprint04/repeat_round2_export_20261027/ và track_export_20261020/ không? Tại 02/11 cả hai trống. Nếu trống thì ghi "chưa xong"; nếu có thì chỉ ghi số đã có, không tính chỉ số mới.
- Bộ test hiện tại: chỉ đọc số trong AGENTS.md mục 9 (713 test, đo 21/10), ghi kèm ngày đo.
- Ngày báo cáo: để macro \reportdate ở đầu file, mặc định "Tháng 11/2026", để chủ dự án sửa.

CẤU TRÚC 15 SLIDE (tiêu đề là câu nói lên thông điệp; có thể đổi lời, không đổi ý)
 1. Bìa: giữ như Sprint 3, đổi tên báo cáo thành báo cáo tiến độ Sprint 4.
1b. Phân công (bảng 2 cột, đặt ngay sau bìa, cùng kiểu slide phân công của Sprint 3):
    Nguyễn Quang Tùng (2313817), Dữ liệu & Gán nhãn: nguồn văn bản hành chính TB729, TB243; tập ứng viên 562 mẫu; pilot và guideline Sprint 4; gán lặp đo độ ổn định; track địa chỉ cơ quan.
    Nguyễn Quang Huy (2311202), Mô hình & Thực nghiệm: ánh xạ hai chiều; nhận biết hệ; đo độ tin cậy nhiều seed; các thí nghiệm giả thuyết; cải thiện kết quả; demo; đặc tả so hai địa chỉ; chương kết quả.
    Phân công này do phiên điều phối đề xuất theo cách chia của Sprint 3, chờ chủ dự án xác nhận.
 2. "Đề tài trong một ví dụ": hình trước/sau. Dùng địa chỉ thật của Data 07 dòng 3 (node:11675985421, cột DiaChi_Cu và DiaChi_Moi), tô màu số nhà, đường, phường, quận, tỉnh; chỉ rõ quận biến mất, phường đổi tên.
    Dưới hình: luồng bốn bước Tách thành phần → Nhận biết hệ cũ/mới/lai → Ánh xạ cũ↔mới → So hai địa chỉ (bước cuối ghi "đặc tả, làm ở đồ án tốt nghiệp").
 3. "Tiến độ: yêu cầu đề cương đã đạt phần lớn, còn hoàn tất dữ liệu và báo cáo": bảng hoặc thanh trạng thái 8 hạng mục (dữ liệu, tách thành phần, nhận biết hệ, ánh xạ, đặc tả so địa chỉ, thực nghiệm, demo, báo cáo) với xong / đang làm / chưa làm; kèm trục thời gian tuần 8–15, đánh dấu tuần hiện tại.
 4. "Sprint này đã hoàn thành gì": ba khối Khoa học / Dữ liệu / Sản phẩm, mỗi khối 3–4 sản phẩm bằng lời thường, thêm khối nhỏ "cải thiện thêm".
 5. Kết quả tách thành phần: biểu đồ cột F1 4 hệ (0,91 / 0,91 / 0,98 / 0,98). Nghĩa là mô hình học sâu hơn hẳn luật và CRF; mô hình đề xuất không phân biệt được với PhoBERT-CRF.
 6. Kết quả nhận biết hệ: cột accuracy (mô hình đề xuất 0,72 / luật 0,92 / ghép với bảng hành chính 0,97). Nghĩa là tra bảng có cấu trúc đang tốt hơn đầu phân loại học được.
 7. Kết quả ánh xạ: sơ đồ nhiều phường cũ gộp vào một phường mới, kèm 0,965 chiều cũ→mới và 0,077 chiều mới→cũ, 554/600 sai mà không cảnh báo. Nghĩa là chênh lệch đến từ cấu trúc cải cách (95,3% so với 4,1% tra được duy nhất), không phải mô hình yếu. Chú thích: 0,965 là trên tập mẫu Data 07, không phải chất lượng chung.
 8. Cải thiện chiều mới→cũ: biểu đồ lỗi im lặng 554 → 264 → 24 cùng độ phủ 100% → 100% → 43%. Nghĩa là dùng tên đường và biết từ chối khi không chắc sẽ giảm mạnh lỗi nguy hiểm, đổi lại trả lời ít hơn. Chú thích: chỉ đo trên Data 07.
 9. Độ bền: cột F1 khi đổi thứ tự và khi bỏ dấu phẩy cho mô hình neural (giảm khoảng 0,4 và 0,25), hạ chữ giảm khoảng 0,06. Nghĩa là mô hình phụ thuộc cách viết địa chỉ; cần lưu ý khi dùng thực tế.
10. Tổng kết giả thuyết: bảng gọn mã, câu hỏi bằng lời thường, trạng thái (ủng hộ / một phần / không ủng hộ / chưa kết luận / chưa kiểm). Không quá 9 dòng.
11. Dữ liệu mới và gán nhãn: phễu 2 văn bản hành chính → 562 mẫu → pilot 19 → gán lặp 30 → track 516, tô phần đã xong; hình vòng 1 → chờ 7 ngày → vòng 2 kèm một câu vì sao phải chờ (tránh nhớ bài). Không có địa chỉ từ TB729/TB243.
12. Sản phẩm chạy được: lệnh demo và đầu ra thật rút gọn của ví dụ B (22_demo_readme.md, mới→cũ nhiều ứng viên, cờ AMBIGUOUS); một dòng về đặc tả so hai địa chỉ (bốn kết luận SAME/CONDITIONAL/DIFFERENT/UNDETERMINED) và chương kết quả 22 trang.
13. Khó khăn và cách xử lý (bảng 5 dòng tối đa): dữ liệu tổng hợp đánh lừa (luật tốt trên tập sinh nhưng sai 11/11 mẫu thật có tên trùng trên test → dựng dữ liệu thật); thiếu dữ liệu cho một số nhãn và trường hợp (→ ghi giới hạn, chuyển đồ án tốt nghiệp); văn bản nguồn là bản scan, phải chép từ ảnh (→ kiểm 63 dòng, không lỗi); chỉ một người gán (→ gán lặp đo độ ổn định); thiếu chỗ đĩa từng chặn thí nghiệm (→ đã xử lý).
14. Kế hoạch sprint tới: trục thời gian đến 16/11 và tuần 13–15: hoàn tất vòng 2 gán lặp và chấm độ ổn định; gán track; chạy 5 hệ trên track; viết các chương còn lại; slide bảo vệ. Ghi rõ sản phẩm mong đợi. Kèm lời cảm ơn ngắn.

RÀNG BUỘC NỘI DUNG
- Tuân thủ references/progress_report_structure.md: mỗi slide một ý, tối đa 5 gạch đầu dòng, dòng "Nghĩa là", không mã gói nội bộ (WP, G2-x, A1…), không tên script/file, không CI hay p-value trên thân slide.
- Dịch thuật ngữ: T0 = tách thành phần địa chỉ; T1 = nhận biết hệ cũ/mới/lai; T2 = ánh xạ cũ↔mới; T3 = so hai địa chỉ. Có thể ghi mã T0–T3 trong ngoặc ở slide 2.
- Đơn giản nhưng không sai: giữ cảnh báo trong dòng chú thích nhỏ ở slide 5–9: số trên tập test đã xem trước là hậu nghiệm; kết quả A2 chỉ trên Data 07; "không phân biệt được" không phải "tương đương"; kết quả trên ba seed huấn luyện lại trên CPU ghi riêng.
- Không trình bày như kết quả đã có: độ ổn định người gán, kết quả trên track, holdout, Deepparse, E4, H1.
- Mọi số phải truy được: slide_source_map.md ghi slide → số → báo cáo/bảng nguồn. Đừng tự tính số mới; không làm tròn sai (0,9843 → 0,98 được, ghi đúng khi có bảng).
- Không có địa chỉ, số điện thoại thật từ TB729/TB243 (repo công khai). Địa chỉ ví dụ chỉ lấy từ Data 07 hoặc Data 06.
- Slide 3: 8 hạng mục lấy từ bảng ở 15_group2_group3_plan.md mục 0; trạng thái cập nhật theo tài liệu 34, không theo trạng thái cũ của bảng đó.

KỸ THUẬT
- Beamer XeLaTeX, 16:9, preamble và màu giữ như Sprint 3. Hình bằng TikZ/pgfplots (đã có trong MiKTeX), ít nhất 5 hình; không ảnh chụp màn hình trừ khi cần.
- Biên dịch 2 lần: xelatex --disable-installer. Nếu MiKTeX đòi gói mới thì dừng và báo. Chạy verify_slides.py check-log, không để Overfull vbox/hbox; render TOÀN BỘ trang sang PNG vào scratchpad và tự xem từng trang: chữ tiếng Việt đúng, không tràn, hình đọc được ở cỡ chiếu.
- Ghi chú người nói speaker_notes.md: 60–100 từ mỗi slide, tổng thời lượng 12–15 phút; ghi số chi tiết để trả lời khi bị hỏi.

KHÔNG commit, KHÔNG push, không sửa báo cáo gốc hay skill, không chạy thí nghiệm, không cài gói. Báo cáo cuối bằng tiếng Việt: số trang, lỗi còn lại, điểm cần chủ dự án quyết.

XONG KHI: PDF 15 trang (± 1), log không Overfull, đã xem hết trang, có speaker_notes.md và slide_source_map.md.
```
