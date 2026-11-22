# 14. Khai báo gói A2: tập trả lời có đảm bảo theo tầng bằng chứng (trước khi hiện thực)

**Ngày:** 22/11/2026. **Căn cứ:** quyết định 32 của [24](../sprint_04/24_owner_decisions_20261015.md); kế hoạch [10](10_project_review_and_improvement_plan.md) mục 4 (A2); research [10c](10c_research_calibration.md) (P1, P2, P4); kết quả A1 [13](13_a1_honest_evaluation.md).

**Tính chất:** không còn tập kiểm tra sạch. Mọi đánh giá của A2 là **leave-one-source-out** (LOSO) trên sáu nguồn đã dùng: TB729, A15, A19, A24, C1, S3. Kết quả là bằng chứng phát triển, không phải kiểm tra ngoài.

## 1. Cơ chế (cố định)

1. **Hệ nền:** PRIMARY+S1 với đa giác `v6` (tập một phường tính là câu đơn), dùng câu trả lời đã đóng băng của từng nguồn. Không chạy lại hệ nền.
2. **Tầng bằng chứng** (điểm số không học, cố định trước khi hiệu chuẩn): mỗi câu trả lời được gán một tầng chỉ từ đặc trưng không nhãn đã lưu: lớp sinh câu trả lời (STREET, PLACE, B1-BLOCK, tập 1 phường), có hình học xác nhận hay không, có điểm chỉ mục hay không, cỡ tập ứng viên ban đầu, cỡ tập trả lời. Danh sách tầng chốt ở bước cổng (mục 2), trước khi xem nhãn của bất kỳ nguồn giữ lại nào.
3. **Hiệu chuẩn Mondrian theo tầng:** với mỗi nguồn giữ lại, dùng năm nguồn còn lại để tính cận dưới Clopper–Pearson một phía 95% của (a) độ chính xác câu đơn và (b) tỷ lệ tập chứa đáp án, riêng từng tầng.
4. **Luật quyết định cho nguồn giữ lại:**
   - Câu đơn ở tầng có cận dưới < 0,90 − ε thì hạ thành tập: thêm ứng viên đứng thứ hai theo thứ tự đã lưu (tỷ lệ độ dài hoặc điểm của hệ); nếu không có thứ tự thì từ chối.
   - Tập ở tầng có cận dưới < 0,95 − ε thì mở rộng thêm một ứng viên nếu cỡ ≤ 2; nếu không thì từ chối.
   - ε = 0,02 cố định. Tầng có dưới 10 dòng hiệu chuẩn thì gộp vào tầng cha đã định trước.
5. Không tạo câu trả lời mới cho dòng hệ nền đã từ chối.

## 2. Cổng không nhãn

Đếm số câu trả lời theo tầng trên sáu nguồn. Dừng nếu có ít hơn hai tầng đạt ≥ 30 dòng.

## 3. Tiêu chí (gộp các lượt LOSO, so với hệ nền trên cùng dòng)

| Mã | Tiêu chí |
|---|---|
| A2-C1 | Độ chính xác câu đơn gộp ≥ 0,90, và ≥ 0,88 ở ít nhất 5/6 nguồn giữ lại |
| A2-C2 | Tỷ lệ tập ≥ 2 chứa đáp án gộp ≥ 0,95 |
| A2-C3 | Độ phủ thông tin giảm không quá 0,03 so với hệ nền |
| A2-C4 | Không tăng số lỗi câu đơn ở nguồn nào |

Đạt cả bốn thì `SUPPORTED_ON_DEV`; trượt bất kỳ thì `NEGATIVE`. CI bootstrap cụm B = 10.000, seed `20261014`.

## 4. Thứ tự

Cổng (chốt danh sách tầng, SHA) → quyết định LOSO lưu kèm SHA trước khi nối nhãn của nguồn giữ lại → chấm → báo cáo `15_a2_results.md`. Không chỉnh ε, ngưỡng hay tầng sau khi xem kết quả.

## 5. Giới hạn

- Sáu nguồn đều đã dùng để phát triển hệ nền; LOSO chỉ giảm, không loại bỏ, rủi ro lạc quan.
- Năm nguồn là phụ lục ngân hàng; tính hoán đổi giữa nguồn chỉ gần đúng.

## Sửa đổi vận hành trước cổng và LOSO

- Dùng câu trả lời `v6` đã đóng băng của S1 cho TB729, A15, A19, A24, C1; dùng `PRIMARY+S1` đã đóng băng cho S3. Báo cáo 13 dùng `PRIMARY-v3` cho S3 nên số nền S3 của A2 có thể khác.
- Chốt tầng theo loại đầu ra và nguồn sinh câu trả lời đã lưu: câu đơn STREET, PLACE, B1-BLOCK, tập một phường, câu đơn khác; tập nhiều phường STREET, PLACE, B1-BLOCK, tập khác. Tên nguồn không khớp chính xác ba nhãn trên vào nhóm khác. Cha là toàn bộ câu đơn hoặc toàn bộ tập nhiều phường. Từ chối không vào cổng hay hiệu chuẩn. Dưới 10 dòng ở tầng con thì dùng cha; nếu cha cũng dưới 10, cận coi như không đạt.
- Năm nguồn đầu có đặc trưng A1 không nhãn đã lưu trong `a1/gate_features.pkl`: cỡ ứng viên và tỷ lệ chiều dài theo ứng viên. Khi cần thêm, chọn ứng viên chưa có trong câu trả lời với tỷ lệ chiều dài dương lớn nhất duy nhất; nếu không có hoặc đồng hạng thì từ chối. Đây là thứ tự theo tỷ lệ đã lưu, không dùng thứ tự danh sách ứng viên. S3 không có bảng tỷ lệ này trong tệp đóng băng đã xác định; không suy ra thứ tự, nên từ chối khi cần mở rộng. Các đặc trưng hình học, điểm chỉ mục và cỡ ứng viên không được dùng để chia tầng vì chưa có biểu diễn đồng nhất đã lưu cho cả sáu nguồn.
- Với tập có hai phần tử, thêm một phần tử; tập lớn hơn hai bị từ chối khi tầng không đạt. Không mở rộng tập một phường như tập: nó được xử lý như câu đơn. Cận là Clopper–Pearson một phía với alpha 0,05; thiếu mẫu không xem là đạt.
- Cụm bootstrap là mã phường mới, dùng chung giữa nguồn khi trùng mã; dòng không có mã dùng định danh dòng kèm nguồn. Tỷ lệ phủ thông tin tính số dòng trả lời đơn hoặc tập không rỗng chia tổng số dòng đủ điều kiện. CI dùng bootstrap cụm theo các chỉ số đơn, tập và chênh lệch phủ ghép cặp; mẫu không có mẫu số được báo không xác định.
