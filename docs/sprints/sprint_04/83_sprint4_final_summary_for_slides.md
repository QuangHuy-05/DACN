# 83. Tổng kết Sprint 4 cho slide báo cáo cuối Sprint (so với Sprint 3)

**Ngày:** 16/11/2026. **Người viết:** phiên điều phối. **Dùng cho:** `presentation_v2/` (báo cáo tiến độ cuối Sprint 4). Thay cho phần số của [34](34_sprint4_summary_for_slides.md) (chốt 02/11) ở các mục đã thay đổi. Mỗi số có nguồn là số báo cáo trong `docs/sprints/sprint_04/` (ghi [R-xx]) hoặc AGENTS.md mục 9.

**Quy tắc slide** (`.agents/skills/hcmut-slide-designer/references/progress_report_structure.md` và góp ý chủ dự án 02/11): tiêu đề là tên chủ đề; dòng cuối "Kết luận"; văn phong khoa học; 1–2 slide kỹ thuật; kế hoạch chỉ một Sprint; không nhắc AI/agent; không dùng mã gói nội bộ (A24, B3, X6…) trên slide, chỉ trong ghi chú người nói; không có slide tổng hợp giả thuyết riêng.

## 1. So sánh trạng thái cuối Sprint 3 (05/10) và cuối Sprint 4 (16/11)

| Mảng | Cuối Sprint 3 | Cuối Sprint 4 | Nguồn |
|---|---|---|---|
| T0 tách thành phần | PhoBERT-CRF F1 0,9843; HEUR-JW 0,9112 | Mô hình đề xuất không phân biệt được với PhoBERT-CRF (ba seed 0,9783 ± 0,0111 so với 0,9787 ± 0,0030); thêm Deepparse không huấn luyện F1 0,3051 | AGENTS §9; [R-14], [R-35] |
| T1 nhận biết hệ | HEUR-JW accuracy 0,9219 | HEUR-JW vẫn tốt nhất; luật từ chối khi tên trùng hai hệ không giúp trên dữ liệu thật | [R-14], [R-40] |
| T2 ánh xạ | **Chưa thực thi** | Hai chiều có baseline: cũ → mới 0,965, mới → cũ 0,077 (luật mặc định); hệ mới → cũ trả lời một phường / tập 2–3 phường / từ chối, đạt độ chính xác câu đơn khoảng 0,90 trên hai tập kiểm tra ngoài | [R-14], [R-66], [R-79] |
| Giả thuyết khoa học | Chưa kiểm | 7/9 giả thuyết và thí nghiệm đã kiểm (H3, E3 ủng hộ; H2, E1 ủng hộ một phần; H5 không ủng hộ; H4, E2 chưa kết luận) | [R-34] §0; [R-14] |
| Dữ liệu đánh giá ngoài | Không có | 5 bộ có đáp án độc lập với OSM, người kiểm mù: TB729 (41/41), hai bộ ngân hàng (152/152, 266/266), tập dự trữ (600/600, xác nhận sơ bộ), Vietcombank (670/670, xác nhận sơ bộ) | [R-46], [R-49], [R-58], [R-66], [R-79] |
| Dữ liệu gán nhãn | Corpus Sprint 3 | Pool 562 mẫu (0 trùng corpus cũ); guideline v1 → v3; độ ổn định một người gán F1 0,835, Kappa T1 0,891 | [R-27], [R-30], [R-38] |
| Nguồn hành chính | Bảng sáp nhập 2025 | Thêm TB729 126 đơn vị, TB243 161 đơn vị; đa giác phường cũ mốc 2025 (9.302 khoá) từ GADM + nghị quyết UBTVQH | [R-21], [R-25], [R-64] |
| Báo cáo, demo | — | Chương kết quả LaTeX có kiểm số tự động; đặc tả T3; demo dòng lệnh T0 → T1 → T2 | [R-20], [R-22] |

## 2. Kết quả chính T2 mới → cũ (slide kết quả)

**Chuỗi cải thiện (độ phủ thông tin = tỷ lệ dòng nhận một phường hoặc một tập 2–3 phường):**

| Mốc | Tập | Câu đơn: trả lời / đúng / lỗi | Độ phủ thông tin | Nguồn |
|---|---|---|---|---|
| Luật mặc định | Data 07 | đúng 0,077 | 1,00 | [R-14] |
| Chỉ mục địa chỉ OSM + từ chối | Data 07 | lỗi im lặng 554 → 24 | 0,433 | [R-33] |
| Thêm hình học đường giao đa giác cũ | Data 07 | 378 / 354 / 24 | 0,630 | [R-42] |
| Hệ cũ trên tập ngoài thứ ba | ngân hàng 2 | 138 / 127 / 11 | 0,401 | [R-58] |
| **Hệ chính, kiểm tra cuối** | tập dự trữ (875 dòng) | **292 / 264 / 28** (0,904) | **0,569** | [R-66] |
| **Hệ chính, nguồn mới** | Vietcombank (546 dòng) | **187 / 170 / 17** (0,909) | **0,551** | [R-79] |

- Tập dự trữ: đạt cả 5 tiêu chí khai báo trước; so với hệ cũ +128 dòng có thông tin, +48 câu đúng, +4 lỗi [R-66].
- Vietcombank: đạt 4/5; trượt tiêu chí tập (tập ≥ 2 phường chứa đáp án 0,932 < 0,95) [R-79]. So hệ cũ +86 dòng có thông tin, +42 câu đúng, không thêm lỗi.
- Giá trị gia tăng so với luật mặc định (tập dự trữ): 157/292 câu đơn hệ đúng ở chỗ luật mặc định sai; ngược lại 11 [R-70].
- Theo tầng (Vietcombank): xã 42/42 câu đơn đúng nhưng độ phủ 0,357; phường độ phủ 0,635; có đường 0,699; không đường 0,228 [R-79].

## 3. Slide kỹ thuật (gợi ý 2 slide)

1. **Bài toán và luồng xử lý T2 mới → cũ:** một phường mới gộp 2–6 phường cũ; cũ → mới giải tất định 95,3% khoá, mới → cũ 4,1% [R-14]. Luồng: tách địa chỉ → tập ứng viên theo bảng sáp nhập → (1) bỏ phiếu chỉ mục + hình học đường ∩ đa giác cũ → (2) tên đơn vị cũ còn trong chuỗi (chặn tên dự án) → (3) vị trí đối tượng có tên → (4) tập theo tỷ lệ độ dài đường → từ chối [R-80] mục 1.
2. **Phương pháp đánh giá:** khai báo tiêu chí trước; câu trả lời đóng băng kèm mã băm trước khi đọc đáp án; người kiểm mù đáp án; chấm một lần; CI bootstrap theo cụm phường mới; mỗi tập ngoài dùng một lần rồi thành tập phát triển; kết quả âm được ghi lại.

## 4. Khó khăn và kết quả âm (slide khó khăn)

| Khó khăn | Cách xử lý | Trạng thái | Nguồn |
|---|---|---|---|
| Đường đi qua nhiều phường cũ, thiếu điểm neo số nhà | Thử mốc ngõ/hẻm theo quy định đánh số nhà (TT 08/2024/TT-BXD) | Âm: câu mới đúng 0,836 < 0,90 | [R-76] |
| Tín hiệu hiện có không phân biệt phường lân cận trong tập | Thử mô hình xác suất hiệu chỉnh | Cổng khả thi trượt (chọn đúng 33–60%) | [R-77] |
| Địa chỉ không có tên đường (23% tập dự trữ) | Thử dùng tên thôn của địa chỉ khác làm điểm neo | Cổng trượt (dưới 30 dòng) | [R-72] |
| Đa giác GADM lệch mốc, cùng tên khác lãnh thổ | Ghép đa giác theo nghị quyết UBTVQH (74 trường hợp) | Đã cải thiện một phần; các tỉnh khác chưa chép | [R-64] |
| Quần thể đánh giá lệch đô thị | Tìm nguồn có địa chỉ nông thôn | Thông báo trụ sở xã không có cột địa chỉ cũ; Vietcombank tầng xã 30,8% | [R-74a], [R-79] |

Kết quả âm khác (ngưỡng, kết hợp phiếu, trục đường, chẵn/lẻ → bên đường, chặn chỉ mục) ở [R-41, 44, 45, 52, 62]: một dòng tóm tắt "đổi luật trên cùng bằng chứng không tăng kết quả".

## 5. Kế hoạch Sprint 5 (một Sprint, nhiều đầu việc)

- T2: bốn cải thiện không cần nguồn mới đã khai báo trước (khôi phục khớp tên đường; POI/toà nhà; mốc ngõ chế độ chặt; hạ cấp câu đơn rủi ro) [R-81], đang thực hiện.
- Nguồn mới: bảng nghị quyết sắp xếp các tỉnh còn lại; danh mục thôn → xã cũ; tập kiểm tra ngoài có địa chỉ nông thôn (cần phép).
- Gán nhãn: hoàn tất track; đo IAA hai người.
- Báo cáo: cập nhật chương kết quả LaTeX với kết quả T2 mới → cũ.

## 6. Kết luận (slide cuối)

- T2 mới → cũ: độ chính xác câu đơn khoảng 0,90, trả lời có thông tin cho khoảng 55–57% địa chỉ trên hai tập kiểm tra ngoài [R-66, R-79].
- Trả lời dạng tập là đóng góp vững nhất: chứa đáp án 0,93–0,97 trên tập ngoài.
- Giới hạn chủ yếu do dữ liệu (thiếu điểm neo số nhà, địa chỉ nông thôn không tên đường); tăng tiếp cần nguồn dữ liệu mới.

**Cảnh báo phải giữ trên slide (chú thích nhỏ):** hai tập kiểm tra cuối được kiểm mù sơ bộ; cùng loại nguồn (phụ lục ngân hàng); quần thể đô thị; Vietcombank trượt tiêu chí tập.
