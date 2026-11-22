# Hướng dẫn viết bản nháp báo cáo đồ án chuyên ngành

Template: lớp `hcmut-thesis` (pdfLaTeX, tiếng Việt). Biên dịch trong PowerShell: `latexmk -pdf -outdir=build main.tex` (Git Bash làm bibtex không đọc được `.bib`).

## Quy tắc chung

1. **Văn phong:** tiếng Việt khoa học, câu rõ, không khẩu ngữ. Ngôi "chúng tôi" hoặc "nhóm". Không nhắc tới công cụ AI, agent hay mô hình ngôn ngữ đã hỗ trợ thực hiện; chỉ nói về phương pháp và kết quả.
2. **Không dùng mã gói nội bộ làm thuật ngữ chính** (A24, B3, X6, S1b, …) trong văn bản. Dùng tên mô tả: "tập dự trữ ngân hàng thứ hai", "tập Vietcombank", "lớp đa giác theo nghị quyết". Nếu cần truy nguyên, ghi mã trong chú thích LaTeX `% nguồn: docs/sprints/sprint_04/66_...md`.
3. **Mỗi con số phải có nguồn** trong repo. Đặt chú thích `% nguồn: <đường dẫn file>[, mục]` ngay sau đoạn hoặc bảng chứa số. Không làm tròn khác nguồn; viết số thập phân bằng dấu phẩy (0,904).
4. **Repo công khai:** không đưa địa chỉ cụ thể (trừ ví dụ công khai từ OpenStreetMap đã dùng trong đề cương/slide: "12C Hàng Cót, phường Hoàn Kiếm"), không toạ độ, không tên chi nhánh ngân hàng, không số điện thoại.
5. **Trung thực về giới hạn:** nêu rõ kết quả âm, kiểm mù sơ bộ, tập ngoài cùng loại nguồn ngân hàng, đô thị, kết quả T0/T1 trên tập test nhỏ. Không phóng đại.
6. **LaTeX:** dùng `booktabs` cho bảng (`\toprule`, `\midrule`, `\bottomrule`), `\Cref{}` để tham chiếu, nhãn `chap:`, `sec:`, `tab:`, `fig:`, `eq:`. Bảng dài dùng `tabularx`. Không dùng gói mới ngoài: amsmath, amssymb, booktabs, multirow, tabularx, cleveref (đã nạp), và gói có sẵn trong lớp. Hình vẽ: dùng TikZ nếu lớp đã nạp, nếu không thì bảng/sơ đồ chữ; không chèn ảnh ngoài.
7. **Trích dẫn:** BibTeX, `\cite{key}`. Mỗi chương ghi tài liệu của mình vào `refs/chN.bib` (chương 2 → `ch2.bib`, chương 3 → `ch3.bib`, chương 4 → `ch4.bib`, chương 5 → `ch5.bib`). Khoá dạng `tacgia_nam_tu` (ví dụ `tibshirani2019conformal`). Chỉ trích tài liệu có trong đề cương hoặc báo cáo research `docs/sprints/sprint_05/10a–10d`, `docs/sprints/sprint_04/43_research_t2_new_to_old.md`, `47_research_t2_external_plan.md`; ghi đúng tên, năm, nơi đăng như nguồn đã ghi. Không bịa tài liệu.
8. Mỗi chương 2.500–5.000 từ (bản nháp). Mở đầu chương bằng một đoạn in nghiêng tóm tắt.

## Nguồn chính

- Đề cương: `docs/proposal/de-cuong-dacn-dia-chi-tieng-viet.pdf` (mục tiêu, bối cảnh, khảo sát, giả thuyết H1–H5).
- Sprint 3: `docs/sprints/sprint_03/49_sprint3_final_results.md`, `53_sprint3_end_to_end_report_20261005.md`.
- Sprint 4: `docs/sprints/sprint_04/README.md` (mục lục), `14_group1_summary.md`, `83_sprint4_final_summary_for_slides.md`, `status_log.md`, các báo cáo gói 31–82, tracker `tracker/t2_tracker.json`.
- Sprint 5: `docs/sprints/sprint_05/README.md`, `05_s1_results.md`, `08_s3_results.md`, `10_project_review_and_improvement_plan.md`, `10a–10d`.
- Chương kết quả cũ (Sprint 4, LaTeX): `docs/report/chapter_results.tex` (có thể tái sử dụng nội dung, bảng, kèm nguồn ở `docs/report/number_sources.csv`).
- Slide cuối Sprint 4 và lời thuyết trình: `docs/sprints/sprint_04/presentation_v2/`.
- `AGENTS.md` mục 5–6 (cấu trúc repo, hợp đồng dữ liệu, schema 11 nhãn).

## Dàn ý

1. **Giới thiệu** (`01-introduction.tex`): lý do; phát biểu bài toán T0–T3 và bốn tình huống A–D; mục tiêu; phạm vi; đóng góp; cấu trúc báo cáo.
2. **Cơ sở lý thuyết và nghiên cứu liên quan** (`02-background.tex`): cải cách hành chính 2025; khái niệm nền; phân tích địa chỉ; gazetteer thời gian và crosswalk ranh giới; liên kết bản ghi theo thời gian; dự đoán có chọn lọc, tập trả lời và conformal; đánh giá ngoài; tổng kết khoảng trống.
3. **Phương pháp đề xuất** (`03-methodology.tex`): tổng quan pipeline; dữ liệu và gazetteer; T0; T1; T2 cũ → mới; T2 mới → cũ (hệ chính: tập ứng viên, bốn lớp bằng chứng, đầu ra đơn/tập/từ chối); giao thức đánh giá.
4. **Thiết kế và hiện thực** (`04-implementation.tex`): yêu cầu; kiến trúc repo và luồng dữ liệu; hiện thực (trích OSM, hình học, đa giác cũ, gazetteer, mô hình, demo, kiểm thử, kiểm số); khó khăn kỹ thuật.
5. **Thực nghiệm và đánh giá** (`05-evaluation.tex`): thiết lập (tập dữ liệu, thước đo, hệ cơ sở); kết quả T0, T1, T2 hai chiều, tập ngoài; giả thuyết; kết quả âm; thảo luận.
6. **Kết luận và hướng phát triển** (`06-conclusion.tex`).
