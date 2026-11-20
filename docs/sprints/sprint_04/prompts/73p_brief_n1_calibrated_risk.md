# 73p. Đề bài nghiên cứu kép: thiết kế N1 (điểm rủi ro hiệu chỉnh + tập conformal) cho T2 mới → cũ

**Ngày:** 15/11/2026. **Người viết:** phiên điều phối. **Căn cứ:** quyết định 21 của [24](../24_owner_decisions_20261015.md); N1 của [67b](../67b_t2_technique_review_vietnamese_fit_independent.md); B2 của [69](../69_t2_next_round_plan.md).

**Cách dùng:** hai phiên (Claude Opus 5.5 high, Gemini Pro `gemini-4-argon-high`) viết **độc lập** từ đề bài này, không đọc báo cáo của nhau. Sau đó mỗi phiên phản biện báo cáo kia một vòng. Phiên điều phối tổng hợp.

- Opus ghi `docs/sprints/sprint_04/73a_n1_design_opus.md`.
- Gemini ghi `docs/sprints/sprint_04/73b_n1_design_gemini.md`.
- Chỉ đọc tài liệu trong repo. Không chạy mã, không đọc `data/raw`, `data/interim`, gold. Không sửa file khác.
- Viết tiếng Việt, câu ngắn. Mỗi số trích phải có nguồn [R-xx] = báo cáo xx trong `docs/sprints/sprint_04/`. Phân biệt rõ: [R-xx], ĐÃ KIỂM (đã mở nguồn), TÓM TẮT (chỉ đọc tóm tắt), SUY LUẬN.
- Trích bài báo: chỉ nêu bài đã kiểm được tồn tại (tên, tác giả, năm, arXiv/DOI). Không bịa trích dẫn.

## 1. Bài toán

T2 chiều mới → cũ: đầu vào là địa chỉ hệ mới (số nhà, đường, phường/xã mới, tỉnh). Đầu ra là phường/xã cũ trước 01/07/2025. Mỗi phường mới gộp 2–6 phường cũ, có phường chỉ nhận một phần lãnh thổ [R-09]. Tập ứng viên `C` của một dòng là các phường cũ của phường mới theo bảng sáp nhập. Trung vị |C|: A15 là 4, Data 07 là 10 [R-55, R-09].

Hệ trả lời một phường (đơn), một tập 2–3 phường, hoặc từ chối. Hiện hệ là **chuỗi luật cứng**:
- VOTE-AXIS: bỏ phiếu từ chỉ mục địa chỉ OSM và hình học đường giao đa giác phường cũ.
- B1-BLOCK: tên đơn vị cũ còn trong chuỗi, chặn khi đứng sau dấu hiệu dự án.
- PLACE (X1): đối tượng có tên OSM.
- X3b: tập theo tỷ lệ độ dài đường trong từng phường, ngưỡng chung `tau = 0,15`, cho tập ban đầu đến 6 phường.
- Tham số chọn ngoài fold (K = 5 theo cụm = mã phường mới) [R-62, R-65].

## 2. Số hiện có

**Tập phát triển gộp TB729 + A15 + A19** (1.055 dòng, 511 cụm), đa giác v6, ngoài fold [R-64]:
- đơn 392 / 362 / 30 (trả lời / đúng / lỗi);
- tập ≥ 2 phường 202, chứa đáp án 200;
- độ phủ thông tin 0,563; cộng X3b 0,589;
- tập 1 phường của X3b đúng 0,82–0,89 [R-62].

**A24** (875 dòng, 533 cụm; đã chấm một lần, nay thành tập phát triển) [R-66]:
- PRIMARY: đơn 292 / 264 / 28, độ chính xác 0,904 [0,869; 0,936];
- tập ≥ 2 phường 181, chứa đáp án 175; tập 1 phường 25, chứa đáp án 23; độ phủ thông tin 0,569;
- theo lớp: STREET 263 / 240 / 23; PLACE 20 / 17 / 3; B1-BLOCK 9 / 7 / 2.

Sau gói B0 (đang chạy), tập phát triển gộp có khoảng 1.930 dòng bộ chính. Số cụm sau gộp sẽ đếm lại.

**Ba tín hiệu đã thử làm bộ lọc cứng và bị loại vì mất nhiều câu đúng:**
- Chỉ mục không có hình học xác nhận: đúng 27/31 = 0,87, so với 93/95 = 0,98 khi có hình học (A19) [R-60]. Chặn hẳn (X2): lỗi 20 → 10 nhưng mất 60 câu đúng; bản ≤ 1 điểm: lỗi 20 → 13, mất 26 câu đúng [R-62].
- Cờ AT_RISK của đa giác khớp tên (443/963 đa giác có cờ): lọc thì −23 đúng (p = 0,0005), −2 lỗi [R-64].
- Dấu hiệu dự án trước tên đơn vị cũ: B1 trên tên dự án đúng 14/20 = 0,70; trên tên không phải dự án 16/16 [R-59].

**Đặc trưng có sẵn trong dump theo dòng** (`scripts/108_run_t2_a21_dev_pooled.py`, hàm `_collect`): `cands`, `L` (đầu ra các lớp bằng chứng của dòng, gồm chỉ mục và hình học), `lookup_reason`, `b1`, `head`, `default_key` (phường cũ chính), `kind` (có đường / không đường); thêm theo phường mới: đa giác ứng viên và trạng thái cổng chất lượng (`geo`), hình học đường (`lines`). Tỷ lệ độ dài đường trong từng phường tính được từ `lines` và đa giác. Nguồn gốc đa giác (khớp chính xác / bỏ loại đơn vị / khớp tên / ghép nghị quyết, cờ AT_RISK) nằm ở bước dựng v6 (`scripts/109_run_t2_x6_old_polygons.py`, `src/evaluation/t2_x6_polygons.py`), chưa ở dump; ghép vào cần một bước trích riêng. Loại đối tượng OSM của PLACE ở `places.pkl` (A21).

**Ràng buộc kỹ thuật:**
- Chỉ có `numpy`, `pandas`, `shapely` trong `~/.venv_dacn`. Không có scipy, sklearn. Không cài thư viện.
- Ít cụm: với 5 cụm, p đổi dấu nhỏ nhất là 0,0625 [R-54]. Hiệu ứng thường dồn vào ≤ 3 cụm [R-44].
- Tập phát triển đã dùng nhiều lần (A20–A23 chọn trên TB729 + A15 + A19). Mọi kết luận cuối chỉ trên một tập kiểm tra ngoài mới.

## 3. Câu hỏi

1. **Mô hình:** nên dùng mô hình nào cho xác suất từng phường ứng viên? Ví dụ logistic có điều kiện theo dòng (softmax trên ứng viên), logistic có ràng buộc dấu, đẳng trương trên một điểm số. Dùng bao nhiêu đặc trưng là an toàn với khoảng 1.930 dòng và vài trăm cụm? Chọn đặc trưng nào, vì sao?
2. **Hiệu chỉnh:** đo và kiểm sai số hiệu chỉnh thế nào khi dữ liệu theo cụm?
3. **Quyết định:** quy tắc từ xác suất → đơn / tập / từ chối. Chọn ngưỡng để rủi ro câu đơn ≤ 0,10 với bảo đảm nào (selective classification, conformal risk control)? Tập nhỏ nhất có độ phủ ≥ 0,95 trong điều kiện cụm và phân phối dịch chuyển giữa các bộ (TB729 Hà Nội, ngân hàng đô thị, tập kiểm tra nông thôn sắp tới): clustered / Mondrian conformal có áp được không, giả định trao đổi được (exchangeability) có vỡ không?
4. **Giao thức ngoài fold:** chia fold theo cụm thế nào để vừa huấn luyện, vừa hiệu chỉnh, vừa chọn ngưỡng mà không rò rỉ? Có cần tách tầng huấn luyện / hiệu chỉnh riêng không?
5. **Tiêu chí khai báo trước:** kế hoạch 69 đề xuất (a) ở rủi ro ≤ 0,10, câu đúng đơn ≥ PRIMARY + 15, p < 0,05 (đổi dấu theo cụm); (b) tập chứa đáp án ≥ 0,95, cỡ trung bình không lớn hơn PRIMARY; (c) sai số hiệu chỉnh theo 5 nhóm xác suất ≤ 0,05; (d) không bộ nào trong bốn bộ giảm độ phủ thông tin quá 0,02. Các tiêu chí này có hợp lý và có đạt được về cấu trúc không? Đề xuất sửa nếu cần.
6. **Rủi ro và kết quả âm:** khi nào N1 chắc chắn không giúp (vì cùng bằng chứng với hệ luật)? Dự báo định lượng có căn cứ, ghi rõ SUY LUẬN.
7. **Cổng khả thi đếm trước** (không nhãn hoặc chỉ dùng tập phát triển): cần đếm gì trước khi bỏ 2–3 ngày hiện thực?

## 4. Kết quả cần nộp

- Thiết kế đề xuất (mô hình, đặc trưng, hiệu chỉnh, quy tắc quyết định, giao thức fold) đủ chi tiết để implementer viết bằng `numpy`.
- Bảng tiêu chí khai báo trước đã sửa, kèm lý do.
- Danh sách rủi ro, cổng khả thi, dự báo.
- Tài liệu tham khảo đã kiểm, chia theo keyword: selective classification, risk–coverage; conformal prediction sets, conformal risk control, clustered / Mondrian conformal, conformal under distribution shift; calibration (isotonic, Platt, temperature) với dữ liệu theo cụm; conditional logit / discrete choice; cluster bootstrap, few-clusters inference.
- Dưới 400 dòng.
