# 22. Phân tích điểm yếu của hệ chính T2 mới → cũ và các hướng cải thiện

**Ngày:** 23/11/2026. **Phạm vi:** hệ chính PRIMARY (biến thể PRIMARY+S1) cho bài toán suy phường/xã cũ từ địa chỉ sau sáp nhập 01/07/2025. Nguồn số: báo cáo trong `docs/sprints/sprint_04|05/` (ghi `R4-xx`, `R5-xx`). Tài liệu này chỉ chứa số đếm.

## 1. Hệ chính hoạt động thế nào

Với một địa chỉ mới (số nhà, đường, phường/xã mới, tỉnh), bảng sáp nhập cho tập phường cũ ứng viên (trung bình 3,20, nhiều nhất 15 phường cũ mỗi phường mới [R4-09]). Hệ thu hẹp tập này bằng bốn lớp bằng chứng, theo thứ tự:
1. **STREET:** bỏ phiếu giữa chỉ mục địa chỉ OpenStreetMap (điểm có `addr:*` ghi phường cũ) và hình học đường OSM giao đa giác phường cũ (GADM 4.1 + ghép theo nghị quyết).
2. **B1-BLOCK:** tên phường cũ còn xuất hiện trong chuỗi địa chỉ mới, có chặn tên dự án/khu đô thị.
3. **PLACE:** vị trí đối tượng có tên trong OSM (chợ, trường, khu dân cư…).
4. **Thu nhỏ tập:** giữ các phường cũ mà đường đi qua với tỷ lệ độ dài ≥ τ = 0,15.

Đầu ra: một phường (câu đơn), tập 2–3 phường, hoặc từ chối. Không có thành phần học máy.

## 2. Kết quả theo môi trường

| Bộ | Loại | Dòng | Câu đơn đúng/n | Độ chính xác | Tập ≥2 chứa/n | Độ phủ thông tin |
|---|---|---:|---:|---:|---:|---:|
| TB729 | Trụ sở xã/phường mới, Hà Nội | 188 | 68/72 | 0,944 | 13/13 | 0,452 |
| A15 | Ngân hàng (Techcombank, VIB) | 331 | 146/159 | 0,918 | 73/76 | 0,710 |
| A19 | Ngân hàng (VietinBank, Sacombank) | 536 | 172/186 | 0,925 | 112/115 | 0,562 |
| A24 | Phần dự trữ của A19 | 875 | 264/292 | 0,904 | 175/181 | 0,569 |
| C1 | Vietcombank (30,8% xã) | 546 | 170/187 | 0,909 | 96/103 | 0,551 |
| S3 | ACB, Kienlongbank, Shinhan (đô thị) | 468 | 173/199 | 0,869 | 100/107 | 0,677 |
| **Gộp (meta-analysis)** | | 2.944 | | **0,905** [0,878; 0,927] | **0,952** | |

Nguồn: [R5-13], [R5-08]. Ba bộ đầu đã dùng để phát triển hệ, nên số của chúng có thể lạc quan.

**Nhận xét giữa các môi trường:**
- Độ chính xác câu đơn ổn định trong khoảng 0,87–0,94; dị biệt giữa nguồn thấp (I² = 7%) [R5-13].
- Độ phủ dao động mạnh (0,45–0,71), phụ thuộc cơ cấu địa chỉ: TB729 nhiều thôn/xóm không tên đường nên thấp nhất; A15 và S3 đô thị, nhiều tên đường nên cao.
- Tầng không tên đường: độ phủ 0,228 (C1) và 0,254 (S3), so với 0,699 và 0,743 khi có đường [R4-79], [R5-08].
- Đô thị lớn khó hơn ở câu đơn: TP.HCM và Hà Nội chiếm 316/875 dòng A24 nhưng 21/28 lỗi đơn; độ chính xác 0,868 và 0,836 [R4-66].

## 3. Hệ yếu ở đâu: phân rã 875 dòng của tập dự trữ (A24)

| Nhóm | Dòng | Tỷ lệ | Loại vấn đề |
|---|---:|---:|---|
| Câu đơn đúng | 264 | 30,2% | — |
| Câu đơn sai | 28 | 3,2% | **Lỗi** |
| Tập ≥ 2 chứa đáp án | 175 | 20,0% | Đúng nhưng chưa quyết định được |
| Tập ≥ 2 không chứa đáp án | 6 | 0,7% | **Lỗi** |
| Tập 1 phường | 25 | 2,9% | — |
| Không có tên đường | 203 | 23,2% | **Thiếu bằng chứng** (lớn nhất) |
| Thiếu đa giác phường cũ | 50 | 5,7% | Thiếu dữ liệu ranh giới |
| Không có hình học đường | 38 | 4,3% | Đường không có trong OSM |
| Đường không nằm trong phường mới | 39 | 4,5% | Lệch tên/hình học đường |
| Đường chạm ≥ 4 phường | 11 | 1,3% | Mơ hồ hình học |
| Phường mới thiếu đa giác | 9 | 1,0% | Thiếu dữ liệu ranh giới |
| Khác | 27 | 3,1% | — |

Nguồn: [R4-72]. Trong 203 dòng không đường: thôn/ấp/khu dân cư 98, khác 70, khu dự án 19, toà nhà 14, lô 2.

**Ba khoảng trống lớn nhất:**
1. **Địa chỉ không có tên đường (23%)**: hệ gần như không có bằng chứng; thôn, ấp chiếm một nửa.
2. **Tập 2–3 phường chưa phân giải được (20%)**: đúng nhưng không quyết định; chủ yếu là đường đi qua nhiều phường cũ mà thiếu điểm neo số nhà. Mô hình xác suất để chọn trong tập chỉ chọn đúng 33–60% [R4-77].
3. **Thiếu hoặc lệch dữ liệu không gian (khoảng 15%)**: thiếu đa giác cũ, đường không có trong OSM, đường lệch ra ngoài phường mới.

**Nguồn gốc lỗi câu đơn** (58 lỗi trên tập phát triển gộp [R4-77], G4): 23 ở đa giác phường cũ khớp tên nhưng ranh giới có thể đã đổi; 9 ở điểm chỉ mục không có hình học xác nhận; 5 ở tên dự án trùng tên phường cũ lân cận; 1 ở PLACE mờ. Theo lớp (A24): STREET 240 đúng / 23 sai; B1-BLOCK 7/2; PLACE 17/3 [R4-72].

## 4. Những gì đã thử và không cải thiện

| Hướng | Kết quả | Nguồn |
|---|---|---|
| Đổi ngưỡng, kết hợp phiếu, trục đường, chẵn/lẻ → bên đường, chặn chỉ mục | Không tăng | R4-41, 44, 45, 52, 62 |
| Mốc ngõ/hẻm theo quy định đánh số nhà | Câu mới đúng 0,836 < 0,90 | R4-76 |
| Mô hình xác suất chọn trong tập | Chọn đúng 33–60% | R4-77 |
| Điểm neo từ cặp đã kiểm, tên thôn | Dưới 30 dòng | R4-72 |
| Khôi phục khớp tên đường, POI/toà nhà OSM, mốc ngõ chặt, hạ cấp câu đơn | Đều âm | R4-82 |
| Đa giác theo nghị quyết 10 tỉnh | Tốt trên tập phát triển, không chuyển giao sang S3 | R5-05, R5-08 |
| Tập trả lời hiệu chuẩn theo tầng (Mondrian, LOSO) | Chính xác hơn (0,911; lỗi 104 → 83) nhưng mất 0,049 độ phủ | R5-15 |
| Đối chiếu với đa giác 3.321 xã mới | +12 dòng, 5 lỗi mới, 0 sửa | R5-17 |

**Kết luận:** mọi thay đổi trên **cùng loại bằng chứng** (OSM + đa giác + luật) chỉ đổi độ chính xác lấy độ phủ. Muốn tăng cả hai, cần **loại bằng chứng mới** hoặc **cách dùng bằng chứng mới** cho ba khoảng trống ở mục 3.

## 5. Đặc thù tiếng Việt cần tính đến

- **Cấu trúc địa chỉ:** số nhà / ngõ / ngách / hẻm / kiệt (Huế, Đà Nẵng) / tổ / khu phố / ấp / thôn / xóm / bản / buôn / plei / sóc; nông thôn thường không có tên đường.
- **Đánh số nhà:** chẵn/lẻ theo bên đường, tăng dần từ đầu đường (Thông tư 08/2024/TT-BXD); số phụ "12A", "12/3", "12 ngõ 34".
- **Tên gọi:** đường trùng tên ở nhiều phường; phường đánh số (Phường 1–15 ở TP.HCM); biến thể dấu thanh (Hoà/Hòa, Thuỷ/Thủy), qui/quy, viết tắt (P., Q., TX., TT., KP.), không dấu.
- **Tên dự án, khu đô thị, khu công nghiệp** thường trùng tên phường cũ nhưng nằm ở phường khác.
- **Dữ liệu mở thưa:** OSM Việt Nam có ít điểm `addr:*` và toà nhà; Overture Addresses không có Việt Nam [R5-10b].

## 6. Hướng cải thiện còn mở (để research)

| Khoảng trống | Hướng | Cần dữ liệu |
|---|---|---|
| Không tên đường (23%) | Gazetteer thôn/ấp → xã cũ; điểm dân cư (GeoNames, OSM place=hamlet); LLM trích tên địa danh trong chuỗi rồi định vị | QĐ 612 (đang chờ), GeoNames, nguồn tỉnh |
| Tập 2–3 phường (20%) | Học xếp hạng trong tập từ 2.944 cặp đã kiểm (giám sát yếu); trọng số mật độ toà nhà dọc đường; nội suy vị trí số nhà dọc trục đường có hiệu chỉnh theo quy ước Việt Nam | Google Open Buildings (chưa duyệt), các cặp đã kiểm |
| Thiếu/lệch dữ liệu không gian (15%) | Nguồn hình học khác (Overture transportation, dữ liệu đường của bản đồ thương mại qua API); suy ranh giới cũ từ điểm địa chỉ có nhãn | Cần phép |
| Lỗi đa giác khớp tên (23/58) | Phát hiện bất thường hình học, tự động gắn cờ rủi ro | Không cần nguồn mới |
| Đánh giá | Tập kiểm tra mới đủ công suất (≥ 283 câu đơn), có nông thôn | Nguồn mới |
| Tầng hai (đề cương) | LLM + RAG trên gazetteer và bằng chứng không gian, có từ chối | API hoặc model (cần phép) |
