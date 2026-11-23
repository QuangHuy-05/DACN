# 23. Tổng hợp research (Gemini Hydrogen) và kế hoạch gói việc

**Ngày:** 23/11/2026. **Đầu vào:** phân tích điểm yếu [22](22_weakness_analysis.md); research của Gemini 4 Hydrogen (High) [23a](23a_research_gemini_hydrogen.md), chạy từ thư mục trống, chỉ nhận số đếm, không đọc dữ liệu nội bộ.

## 1. Soát đề xuất của Gemini với những gì đã thử

| Đề xuất | Gemini ước | Đã thử? | Phần thật sự mới | Đánh giá của điều phối |
|---|---|---|---|---|
| PA1: OSM lịch sử + địa danh dưới xã + PhoBERT-CRF | +0,08 đến +0,13 | Phần lớn: lớp PLACE đã dùng 20.465 đối tượng có tên OSM mốc ≤ 30/06/2025 [R4-62]; POI/toà nhà (A3) âm; khớp tên đường cũ (A2) âm; neo tên thôn dưới 30 dòng [R4-72, R4-82] | Bộ tách PhoBERT-CRF thay bộ tách heuristic trong pipeline T2; luật "tên thôn trùng ở ≥ 2 xã cũ thì trả tập" | Kỳ vọng thấp; chỉ làm phần mới, sau cổng |
| PA2: Voronoi ràng buộc + đệm đường + cờ bất thường GADM | +0,06 đến +0,10 | Bù phần bù X5, B1 bù một thành phần (âm); chưa thử cờ bất đồng thuận điểm–đa giác, chưa thử tìm đường trong vùng đệm | (a) Cờ bất đồng thuận giữa điểm `addr:*` OSM và đa giác GADM, nhắm 23/58 lỗi đơn; (b) tìm đường trong vùng đệm 120 m cho 39 dòng "đường ngoài phường mới"; (c) Voronoi trong khung xã mới khi đủ ≥ 5 điểm neo mỗi phường | **Ưu tiên 1** |
| PA3: xếp hạng trong tập + nhãn yếu từ điểm OSM + nội suy số nhà + nâng câu đơn theo biên | +0,03 đến +0,06 câu đơn | N1/A1 (logit hiệu chỉnh) trượt vì đặc trưng yếu và thiếu dữ liệu [R4-77, R4-82]; HN chỉ chạy được 37–47 dòng [R4-45] | Nhãn yếu từ điểm OSM trên đường đi qua nhiều phường; đặc trưng nội suy; chỉ nâng khi biên đủ lớn | **Ưu tiên 2**, phụ thuộc số điểm neo |
| PA4: cổng rủi ro hình học | Bảo toàn độ chính xác | A2 Mondrian đồng loạt mất 0,049 độ phủ [R5-15] | Chỉ hạ cấp trong vùng bất thường của PA2 | Gộp vào PA2 |
| PA5: Google Open Buildings + Overture Transportation | +0,05 đến +0,08 | Chưa | Trọng số mật độ toà nhà; bổ sung hình học 38 đường thiếu | **Cần phép tải** |
| PA6: gazetteer thôn/ấp đa nguồn (QĐ 612, GeoNames, tỉnh) | +0,04 đến +0,07 | Chưa có nguồn | — | **Chờ QĐ 612 + phép GeoNames** |
| PA7: LLM cục bộ 7–8B 4-bit + RAG đóng có từ chối | +0,02 đến +0,05 | Chưa | Tầng hai theo đề cương | **Cần phép tải model + thư viện** |

**Nhận xét chung:** Gemini đánh giá đúng hướng (bằng chứng mới, giữ từ chối, LOSO) nhưng ước tác động lạc quan vì chỉ thấy bản tóm tắt. Các ước lượng dưới đây phải qua cổng đếm không nhãn trước.

**Tinh chỉnh tiếng Việt cần giữ** (từ 23a, đã đối chiếu với kinh nghiệm dự án):
- Chuẩn hoá dấu thanh kiểu cũ/mới (oà/òa, uý/úy), qui/quy, bung viết tắt (KP., TDP., KĐT, KCN, QL, TL/ĐT).
- Không so mờ phần số: "Phường 1" ≠ "Phường 11", "Thôn 1" ≠ "Thôn 10", "Đường số 7" phải khớp số tuyệt đối.
- Tách số nhà theo quy ước Việt Nam: `12A` → 12; `12/3/5` → 12 (mặt tiền đầu hẻm); `số 5 ngõ 120` → vị trí cửa ngõ 120.
- Thông tư 08/2024/TT-BXD chỉ là đặc trưng mềm, vì đường cũ được giữ chiều đánh số; ưu tiên chiều thực tế từ ≥ 2 điểm số nhà.
- Tên dự án/KĐT/KCN chỉ định vị bằng toạ độ, không khớp chữ vào tên phường cũ.

## 2. Kế hoạch gói việc

| Gói | Nội dung | Ai làm | Điều kiện |
|---|---|---|---|
| **G0** | Cổng đếm không nhãn cho PA1-mới, PA2 (a, b, c), PA3 trên sáu nguồn | Codex | Không cần phép; không đọc nhãn |
| **G1** | Hiện thực PA2 (cờ bất đồng thuận + vùng đệm + Voronoi có điều kiện), khai báo trước, LOSO | Codex (mã) + Sonnet (khi đụng dữ liệu nội bộ) | Qua cổng G0 |
| **G2** | Hiện thực PA3 (xếp hạng + nhãn yếu + nâng câu đơn theo biên) | Codex | Qua cổng G0 (đủ điểm neo) |
| **G3** | PA1-mới: PhoBERT-CRF trong pipeline T2 + luật trùng tên thôn | Sonnet (runtime neural) | Qua cổng G0 |
| **G4** | PA5 / PA6 / PA7 | — | Chờ chủ dự án cho phép |
| **R** | Review mỗi gói | Opus medium | Sau mỗi gói |

Tiêu chí chung cho G1–G3 (khai báo cụ thể ở từng gói): câu đơn mới đúng ≥ 0,90 (riêng phần được nâng cấp ≥ 0,91 theo 23a), tập mới chứa đáp án ≥ 0,95, độ phủ thông tin không giảm, lỗi đơn không tăng ở nguồn nào; đánh giá LOSO trên sáu nguồn; ghi rõ là bằng chứng phát triển.
