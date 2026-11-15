# 67b. T2 hai chiều: rà soát kỹ thuật, độ phù hợp với tiếng Việt và với quy định sắp xếp 2025, hướng đi tiếp (phiên phân tích độc lập)

**Ngày:** 11/11/2026. **Tính chất:** chỉ đọc. Không chạy hệ, không sửa mã, không tải dữ liệu, không đụng tập dự trữ A24.

**Vì sao tên file là `67b`:** khi phiên này sắp ghi, file `67_t2_technique_review_vietnamese_fit.md` đã tồn tại (ghi 10/11/2026 20:38, do một phiên khác). Ràng buộc "không sửa tài liệu hiện có" áp cho file đó, nên phiên này ghi sang `67b`. Phiên này **chỉ thấy danh sách tiêu đề** của file 67, không đọc nội dung. Một số tiêu đề đề xuất ở đó trùng hướng với mục 5 dưới đây (mốc đầu ngõ, hiệu chỉnh + conformal, chiều cũ → mới bằng hình học). Hai phiên đi đến các hướng này riêng rẽ.

**Mức kiểm** (theo quy ước của báo cáo 43):
- **[R-xx]**: số lấy từ báo cáo xx của `docs/sprints/sprint_04/` hoặc từ `tracker/t2_tracker.json`.
- **ĐÃ KIỂM**: phiên này đã mở nguồn (mã trong repo, hoặc trang web).
- **TÓM TẮT**: chỉ đọc tóm tắt của công cụ tìm kiếm.
- **SUY LUẬN**: nhận định của phiên này, chưa đo.

Ký hiệu số đơn: trả lời / đúng / lỗi. Độ phủ thông tin = (đơn + tập) / số dòng.

---

## 1. Tóm tắt

- **Chiều cũ → mới chưa thật sự "đã giải".** 0,965 của DEFAULT-MAIN là hệ quả của cách lấy mẫu: đúng 335/335 cặp "nhập chủ yếu", sai 21/21 cặp "tách một phần" [R-09]. Kiểm chứng duy nhất cho phần tách là ORACLE toạ độ 599/600, cùng nguồn OSM với nhãn [R-36]. Chưa có số ngoài OSM cho chiều này.
- **Chiều mới → cũ: thứ làm tăng kết quả luôn là bằng chứng mới, không phải luật kết hợp.** Năm gói chỉnh luật (A7, A12, A13, P2 của A16, X0/X2 của A21) đều âm hoặc không đổi [R-41, 44, 45, 52, 62]. Ba bước tăng thật là: hình học đường ∩ đa giác cũ (độ phủ Data 07 0,433 → 0,630) [R-42], trả lời dạng tập (A15 0,335 → 0,480) [R-56], và đa giác cũ mốc 2025 (tập gộp 0,437 → 0,559) [R-63].
- **Hệ đang chờ chấm** (VOTE-AXIS + B1-BLOCK + vị trí + X3b trên đa giác v6) đạt trên tập phát triển gộp 392 / 362 / 30, tập ≥ 2 phường chứa đáp án 200/202, độ phủ thông tin 0,563 (cộng X3b: 0,589) [R-64]. Đây là số phát triển, chưa phải kiểm tra ngoài.
- **Nút thắt lớn nhất còn lại là vị trí cấp nhà trên đường đi qua nhiều phường cũ.** Khoảng 19% dòng tập gộp đang nhận "tập" thay vì một phường (202/1.055) [R-64]. Nguyên nhân là thiếu điểm neo, không thiếu số nhà: 90/91 dòng `MULTI` của A19 có số nhà, chỉ 15/91 có ≥ 2 điểm cùng chẵn/lẻ [R-60].
- **Nút thắt thứ hai là địa chỉ không có tên đường.** 235 dòng trên tập gộp không khớp được đối tượng có tên nào của OSM [R-62]. Nhóm này lớn hơn nhiều ở nông thôn, nơi các bộ đánh giá hiện có gần như không phủ.
- **Bốn giả định ngầm sai về tiếng Việt và quy định** đã lộ ra bằng số: cùng tên là cùng lãnh thổ (7/8 lỗi mới của X6) [R-63]; GADM 4.1 đúng mốc 2025 (TP.HCM là bản trước 2020) [R-63]; tên dự án là tên phường (mọi lỗi B1 là tên dự án) [R-59]; đường nằm trong một phường (21/24 lỗi Data 07) [R-53].
- **Ba tín hiệu rủi ro đang bị dùng như bộ lọc cứng rồi bị loại vì "mất nhiều câu đúng":** chỉ mục không có hình học xác nhận (0,87 so với 0,98) [R-60], cờ AT_RISK (−23 đúng / −2 lỗi) [R-64], dấu hiệu dự án (đúng 0,70) [R-59]. Cả ba có thông tin. Chúng nên vào một điểm rủi ro được hiệu chỉnh, không nên là công tắc bật/tắt (SUY LUẬN).
- **Thước đo "độ phủ thông tin" có lỗ hổng:** tập 2–3 phường được tính như nhau dù số ứng viên ban đầu là 4 (trung vị A15) hay 10–14 (Data 07) [R-55, R-09]. Cần thêm thước đo theo lượng mơ hồ được loại bỏ (mục 3.7).
- **Ba hướng ưu tiên nhất:** (1) điểm rủi ro hiệu chỉnh + tập conformal từ các tín hiệu đã có, không tải; (2) mốc số nhà từ tên ngõ/hẻm và số nhà dạng xuyệt, không tải, có cổng đếm trước; (3) mở rộng bảng dòng dõi hành chính theo nghị quyết ra các tỉnh còn lại, kèm kiểm tra ngoài có địa chỉ nông thôn (cần phép).

---

## 2. Bảng tổng hợp kỹ thuật

Cột "TV" = phù hợp với tiếng Việt và địa chỉ Việt Nam. Cột "QĐ" = phù hợp với quy định sắp xếp. Mức: Tốt / Vừa / Kém. Chi tiết lý do ở mục 3 và 4.

| # | Kỹ thuật | Gói [R] | Kết quả chính | Điểm mạnh | Điểm yếu | Nguyên nhân | TV | QĐ | Quyết định |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Tra bảng STRICT | WP1 [09] | Cũ → mới: phủ 0,407, đúng 244/244 khi trả lời. Mới → cũ: 0 trả lời | Không bao giờ sai im lặng | Từ chối mọi quan hệ 1-N, M-N | Bản chất bảng | Tốt | Tốt | Giữ làm tầng B0 |
| 2 | DEFAULT-MAIN / DEFAULT-FIRST | WP1 [09], [49], [58] | Cũ → mới 0,965 / 0,955. Mới → cũ 0,077 (Data 07), 0,351 (TB729, A15), 0,485 (A19) | Phủ 100%; là tiên nghiệm có ích trên dữ liệu thật | Sai im lặng; 0/21 ở "tách một phần" | Đánh giá: số phụ thuộc cách lấy mẫu | Tốt | Kém (bỏ qua tách một phần) | Giữ làm baseline và làm **tiên nghiệm**, không làm câu trả lời |
| 3 | Chuẩn hoá N0 / N1 / N2 | WP1 [09] | Khớp khoá cũ 5 / 535 / 600 trên 600 | Tác động lớn hơn mọi khác biệt giữa các luật mặc định | N2 cần alias kiểm tay | Phương pháp đúng; dữ liệu OSM thô | Tốt | Tốt | Giữ; gộp luật về một module (mục 5, N7) |
| 4 | T2-SINGLE-VERSION, T2-VNADMIN | WP1 [09] | SINGLE 0,087 hai chiều; VNADMIN cũ → mới 0,962, mới → cũ `NOT_SUPPORTED` | Đối chiếu với công cụ mở | Công cụ mở đoán im lặng ở phường bị chia [R-43, S11] | Công cụ chỉ làm cấp đơn vị | Vừa | Kém | Giữ làm đối chiếu |
| 5 | T2-STREET (cũ → mới) | WP1 [09] | L2: 0,993 so với 0,965; E2 `INCONCLUSIVE` | Hướng hiệu ứng nhất quán (17/0) | Không tách được "tên đường giúp" khỏi "nhớ đích" | Đánh giá: mỗi đơn vị cũ chỉ có một đích quan sát | Vừa | Vừa | Cần dữ liệu mới (mục 5, N6) |
| 6 | P1 đa giác phường mới + ORACLE | P1 [36] | Dựng 98,0% đơn vị; 599/600; 21/21 "tách một phần" | Giải được phần tách khi có toạ độ | Nhãn và đa giác cùng nguồn OSM | Đánh giá: vòng lặp OSM | Tốt | Vừa (chưa có ranh giới số chính thức) | Giữ làm lớp hình học; không dùng làm bằng chứng khoa học |
| 7 | T2-STREET-REV + từ chối (chỉ mục địa chỉ OSM) | A2 [33] | 260 / 236 / 24, phủ 0,433 | Lỗi im lặng 554 → 24 | Quyết bằng rất ít điểm; mọi lỗi về sau đến từ lớp này [R-49] | Dữ liệu: 26.962 điểm địa chỉ cả nước [R-60] | Vừa | Kém (đường qua nhiều phường) | Giữ, nhưng hạ thành bằng chứng mềm |
| 8 | Ngưỡng ngoài fold, dải số nhà, margin | A7 [41] | Âm; không hệ nào hơn A2 | Giao thức chọn sạch | Ngưỡng không tạo ra bằng chứng | Dữ liệu: 24/24 lỗi không có điểm ở phường đúng | — | — | Bỏ (giữ giao thức) |
| 9 | Crosswalk theo building OSM (XWALK) | A8 [42], [50 mục 6] | ARGMAX 244 lỗi; SCORE 31 lỗi / 73 trả lời | Có cơ sở lý thuyết (TDW) | Chỉ là tiên nghiệm theo phường | Dữ liệu: 1/23 cụm đủ mật độ building [R-44] | Kém | Vừa | Bỏ với building OSM |
| 10 | GEOM (đường ∩ đa giác cũ GADM) | A8 v3 [42], [49], [58] | Data 07 217 / 212 / 5; A15 43 / 43 / 0; A19 82 / 79 / 3 | Lớp chính xác nhất; chuyển giao sang dữ liệu ngoài | Phủ thấp (0,13–0,36) | Dữ liệu: thiếu đa giác cũ, GADM lệch mốc | Tốt | Vừa | **Giữ, là xương sống** |
| 11 | INDEX+GEOM | A8 v3 [42], [54] | 378 / 354 / 24 (0,630); sau A17 392 / 368 / 24 | Phủ cao nhất trong các hệ một lớp | Không sửa lỗi nào của chỉ mục | Phụ thuộc cụm `00004` (58% Data 07) | Vừa | Vừa | Giữ làm mốc |
| 12 | LEN-SHARE / CONSENSUS | A12 [44], [46], [49] | Data 07 275 / 267 / 8; TB729 không bớt lỗi; A15 −6 lỗi / −4 đúng | Điểm vận hành an toàn | Mọi mức giảm lỗi là từ chối; chuyển giao không ổn định | Đánh giá: hiệu ứng nằm ở ≤ 3/23 cụm | Vừa | Vừa | Giữ cho hệ SAFE; đưa tỷ lệ độ dài vào điểm rủi ro |
| 13 | VOTE, SCORE | A12 [44] | VOTE 404 / 380 / 24; SCORE 290 / 275 / 15 | Thêm 26 câu đúng | Các lớp cùng nguồn OSM nên sai cùng nhau | Phương pháp: phiếu không độc lập | Vừa | Vừa | Giữ VOTE (dạng VOTE-AXIS) |
| 14 | POINT (điểm láng giềng) | A12 [44] | Sửa 0/24 lỗi | — | Phường đúng không có điểm | Dữ liệu | Kém | — | Bỏ với điểm OSM |
| 15 | HN, HN-AXIS, HN-VETO, HN-OVERRIDE | A12, A13 [44, 45] | HN chạy 37 → 47 dòng; HN-VETO 0 lần; OVERRIDE 390 / 366 / 24 | Luật trục đường nhận 16/25 cặp | Không đủ điểm số nhà | Dữ liệu; nút thắt là điểm, không phải hình học | Vừa | — | Bỏ dạng hiện tại; mở lại nếu có mốc mới (N2) |
| 16 | Kiểm tra ngoài TB729, A15, A19 | A14, A14b, A15, A19 [46, 49, 58] | Đáp án người kiểm 41/41, 152/152, 266/266. Mọi so sánh với Data 07 `UNDERPOWERED` | Đáp án độc lập OSM; khai báo trước; kiểm mù | Mỗi bộ dùng một lần; < 150 câu trả lời | Đánh giá | Vừa (lệch đô thị, trục chính) | Tốt | **Giữ giao thức** |
| 17 | Bootstrap cụm, bootstrap hai mẫu, đổi dấu theo cụm | A14b, A16 [46, 52] | Cùng nhãn với luật khai báo ở 7 hệ | Đúng đơn vị phân tích (cụm) | Ít cụm thì p không thể nhỏ (5 cụm: p ≥ 0,0625) [R-54] | Đánh giá | — | — | Giữ |
| 18 | P2 chẵn/lẻ → bên đường | A16 [52] | Cổng 20 m: 0 dòng. Hậu nghiệm 40 m: đúng 0/15 | Ý tưởng dựa trên quy định số nhà | Lỗi chủ yếu là đường cắt ngang; 0 tuyến học được quy ước | Phương pháp (giả thuyết sai) + dữ liệu | Kém | — | Bỏ |
| 19 | B1 tên đơn vị cũ trong chuỗi | A16 [52], [49], [58] | TB729 14/14; A15 9/10; A19 7/12 | Không cần hình học; giải dòng thôn | Sai ở tên dự án | Phương pháp: tên ≠ vị trí | Vừa | Vừa | Tinh chỉnh (xem 20, 25) |
| 20 | B1-BLOCK, B1-SETTLE | A20 [59] | B1 30 / 6 → BLOCK 16 / 0 → SETTLE 3 / 0 | BLOCK không còn lỗi | Mất 14 câu đúng; danh sách từ khoá viết sau khi xem lỗi | Phương pháp: công tắc cứng | Vừa | — | Giữ BLOCK cho hệ chính; chuyển dấu hiệu dự án thành đặc trưng |
| 21 | Khôi phục GADM bỏ loại đơn vị (P-1) | A17 [54] | +280 khoá; Data 07 có hình học 513 → 592; INDEX+GEOM +14 đúng / 0 lỗi | Rẻ, không nhãn | Không thêm gì trên TB729 | Dữ liệu | Tốt | Vừa | Giữ |
| 22 | Biến thể tên đường (dấu thanh, "P", số tuyến) | A17 [54] | Data 07: 0 tên đổi; TB729: 3; A15: 2 | Không đoán khi có nhiều biến thể | Lợi ích nhỏ trên văn bản sạch | Dữ liệu đánh giá là văn bản chính thức | Tốt | — | Giữ, mở rộng (N7) |
| 23 | Lớp ngõ (P-5) | A17 [54] | −1 lỗi, −2 đúng trên TB729 | Đúng hướng về ngôn ngữ | Thiết kế sau khi đọc lỗi; ít dòng | Đánh giá + dữ liệu | Tốt | — | Không mặc định; thay bằng N2 |
| 24 | Mục tiêu "nhiều câu trả lời nhất với rủi ro ≤ r" (H3) | A18 [56], [58] | Data 07 VOTE-AXIS 0,46 → 0,73 (chỉ cụm `00004`); A19 +10 đúng / 0 lỗi | Mục tiêu khớp nhu cầu | Không thêm bằng chứng | Đánh giá: chọn trên tập lệch | — | — | Giữ r = 10% |
| 25 | Trả lời dạng tập (H4) | A18 [56], [58] | Chứa đáp án 119/119, 47/48, 12/12, 77/77; cỡ 2,3–2,7 | Chuyển giao trọn vẹn; không thêm lỗi đơn | Tập có thể rộng; lợi ích phụ thuộc số ứng viên ban đầu | Phương pháp đúng | Tốt | **Tốt** (khớp bản chất 1-N) | **Giữ, là đóng góp vững nhất** |
| 26 | Hợp đa giác phường mới (H2) | A18 [56] | Dựng 11/24 phường A15; chỉ thêm tập | Không cần tải | Chỉ áp cho "nhập toàn bộ" | Quy định: 10/24 không phải nhập toàn bộ | — | Vừa | Giữ |
| 27 | X0 chọn tham số trên tập gộp | A21 [62] | Hệ chính chọn đúng tham số như Data 07 | Giao thức đúng hơn | Không đổi kết quả | Độ phủ bị giới hạn bởi bằng chứng | — | — | Giữ giao thức |
| 28 | X1 lớp vị trí đối tượng có tên OSM | A21 [62] | 20.465 đối tượng; đơn 45/50; hệ 321 / 296 / 25 | Thay "tên" bằng "vị trí" | Sai ở `quarter`, `suburb`, `landuse=residential` | Dữ liệu: đối tượng ranh giới mờ; chỉ khớp 61/304 dòng không đường | Tốt | Vừa (thôn đang bị sắp xếp) | Giữ; lọc theo loại đối tượng qua điểm rủi ro |
| 29 | X2 chặn chỉ mục thiếu hình học | A21 [62] | Lỗi 20 → 10, đúng −60; bản ≤ 1 điểm: 20 → 13, đúng −26 | Xác nhận nguồn lỗi | Câu bị chặn không thành tập được | Phương pháp: công tắc cứng | — | — | Giữ cho SAFE; thành đặc trưng |
| 30 | X3a / X3b thu nhỏ tập | A21 [62] | X3a 0,942 (trượt 0,008); X3b 0,963, +25 dòng | Mở dòng chạm ≥ 4 phường | Tập 1 phường chỉ đúng 0,82–0,89 | Phương pháp: một ngưỡng τ chung | — | Tốt | Giữ X3b; thay τ bằng conformal (N1) |
| 31 | X4 xếp hạng trong tập | A21 [62] | Top-1 0,60 (độ dài), 0,58 (phường chính); top-2 0,96–0,97 | Trình bày tốt | Hai tín hiệu đều yếu | Thiếu vị trí cấp nhà | — | — | Giữ để trình bày |
| 32 | X5 đa giác phần bù | A21 [62] | +6 đúng; 274/332 dòng thiếu ≥ 2 đa giác | — | Gần như không dư địa | Dữ liệu | — | — | Bỏ |
| 33 | X6 lớp 1: khớp tên chuẩn hoá với GADM | A22, A23 [63, 64] | Khoá có đa giác 8.294 → 9.158 → 9.302; phần lớn 66 câu đúng mới | Bước tăng lớn nhất trên dữ liệu thật | 7/8 lỗi mới ở đa giác khớp tên | Phương pháp: giả định cùng tên là cùng lãnh thổ | **Tốt** (xử lý đúng đặc thù tên) | **Vừa–Kém** | Giữ; thay dần bằng bảng nghị quyết (N3) |
| 34 | X6 lớp 2: ghép theo nghị quyết UBTVQH | A22, A23 [63, 64] | 74 trường hợp, cả 74 dựng được; +7 câu đúng ở A22 | Có căn cứ pháp lý; biết đơn vị "một phần" | Mới có TP.HCM và Hà Nội; nguồn thứ cấp | Chi phí chép tay | — | **Tốt** | **Giữ, mở rộng** |
| 35 | Loại 27 đơn vị "điều chỉnh một phần" | A23 [64] | Lỗi −2; dòng bị chặn 56 → 69 | Không dùng đa giác biết là sai | Mất độ phủ | Quy định | — | Tốt | Giữ |
| 36 | Cờ AT_RISK (v6s) | A23 [64] | −23 đúng (p = 0,0005), −2 lỗi | Không cần nhãn | Quá thô: 443/963 đa giác có cờ | Phương pháp: dấu hiệu gián tiếp | — | Vừa | Bỏ dạng lọc; giữ làm đặc trưng |
| 37 | Khai báo A24 (tập dự trữ) | A24 [65] | 972 dòng thô; PRIMARY 324 đơn + 206 tập + 26 tập 1 phường; kiểm mù 600 dòng | Đóng băng trước, chấm một lần | Cùng nguồn với A19 | Đánh giá | — | — | Giữ; chờ chấm |

Kỹ thuật tìm thêm trong mã, không có trong danh sách yêu cầu:

| Kỹ thuật | Nơi | Ghi chú |
|---|---|---|
| Bộ lọc rò rỉ L1 / L2 / L3 | [R-53], `src/evaluation/leak_guard.py` | Bỏ chính phần tử đang chấm khỏi chỉ mục. Hình học đường không lọc [R-53]. |
| Bộ tách địa chỉ riêng cho từng nguồn | `t2_external_tb729.py`, `t2_external_bank.py` (ĐÃ KIỂM) | Luật viết theo định dạng từng văn bản. Xem mục 3.1. |
| Cổng chất lượng đa giác (phủ kín phường mới, chồng lấn, khớp diện tích) | A8 [R-42], [R-63] | Là lớp an toàn duy nhất bắt được đa giác sai mốc; chặn 31 → 38 dòng sau X6 [R-63]. |
| Tập 1 phường của X3b | [R-62], [R-65 mục 7] | Đúng 0,82–0,89; được tính vào độ phủ thông tin, không tính là câu đơn. |

---

## 3. Phân tích sâu theo nhóm

### 3.1 Chuẩn hoá và khớp tên tiếng Việt

**Đã làm tốt (ĐÃ KIỂM trong mã):**
- NFC, hạ chữ, gộp khoảng trắng (`administrative_mapping.py`, `t2_x6_polygons.py`).
- Vị trí dấu thanh kiểu cũ/mới (oà ↔ òa, uỷ ↔ ủy…), "qui" → "quy", bỏ số 0 đầu, bỏ loại đơn vị bị lặp ("Phường Phường 05" → "5") trong `canonical_ward`.
- Bí danh tỉnh, hậu tố "(Thành phố)" của GADM, tên kép, hậu tố số [R-64].
- Biến thể tên đường: "P" → phố, Tỉnh lộ / ĐT / TL, Quốc lộ / QL; chỉ đổi khi có **đúng một** biến thể trong danh mục OSM [R-54].

**Vì sao chạy tốt:** các luật này sửa lỗi ghép giữa hai nguồn chính thức (bảng 2025 và GADM). Lỗi thuộc loại hữu hạn, liệt kê được. Lớp 1 của X6 thêm 864 khoá mà không cần nhãn [R-63].

**Điểm yếu riêng với tiếng Việt:**

| Hiện tượng | Trạng thái | Hệ quả |
|---|---|---|
| Bảng dấu thanh nằm ở hai nơi (`t2_x6_polygons._TONE` và `X._OLD_TO_NEW` dùng cho tên đường) | ĐÃ KIỂM | Rủi ro lệch luật giữa khớp phường và khớp đường. |
| i / y ngoài "qui/quy" ("Mỹ/Mĩ", "Kỳ/Kì", "Lý/Lí", "Hy/Hi") | Chưa thấy trong mã | Tên phường và tên đường dạng này có thể trượt khớp (SUY LUẬN). |
| Địa chỉ bỏ dấu hoàn toàn | Không có tầng nào | Văn bản đánh giá đều có dấu, nên chưa lộ. Dữ liệu người dùng thật thì thường gặp. |
| `street_key` chỉ bỏ tiền tố "đường", "phố" | ĐÃ KIỂM (`t2_lookup.py`) | "Đại lộ", "Hương lộ", "Đường số N", "Đ.", "Kiệt" (Huế, Đà Nẵng), "Hẻm" không có luật riêng. Không thấy "kiệt", "hẻm", "hương lộ" trong các module T2 (ĐÃ KIỂM bằng tìm chuỗi). |
| Số nhà dạng "12/3A", "Km 5", "lô", "ki ốt" | `house_int` chỉ lấy số nguyên đầu (ĐÃ KIỂM `t2_reverse.py`) | Phần sau dấu xuyệt bị bỏ. Ở TP.HCM, phần trước dấu xuyệt là số hẻm, tức vị trí trên đường chính (mục 5, N2). |
| Phường đánh số ("Phường 5") trùng ở nhiều quận | Khoá cũ luôn gồm tỉnh + huyện + phường (AGENTS mục 6) | Đúng. Nhưng địa chỉ **mới** không còn quận, nên không dùng quận để gỡ được. |
| Bộ tách địa chỉ viết riêng cho TB729 và cho phụ lục ngân hàng | ĐÃ KIỂM | Mỗi nguồn mới cần luật mới. Mô hình T0 của chính đề tài (PhoBERT-CRF F1 0,9843, AGENTS mục 9) chưa được dùng làm bộ tách cho T2 mới → cũ. |

**Do đâu kết quả chuẩn hoá tên đường nhỏ (0 / 3 / 2 dòng [R-54]):** do dữ liệu đánh giá, không do phương pháp. Data 07 lấy tên đường từ chính thẻ OSM. TB729 và phụ lục ngân hàng là văn bản chính thức, viết đủ dấu. Vì vậy các số hiện có **không đo** độ bền với viết tắt, bỏ dấu, nhiễu OCR. Đây là khoảng trống đánh giá (mục 5, N5).

### 3.2 Chỉ mục địa chỉ OSM

- **Kết quả:** A2 260 / 236 / 24 [R-33]. Trên A15, 10/10 lỗi của INDEX+GEOM và VOTE-AXIS đến từ chỉ mục [R-49]. Trên A19, chỉ mục không có hình học xác nhận đúng 27/31 (0,87); có hình học đúng 93/95 (0,98) [R-60].
- **Nguyên nhân gốc là dữ liệu:** cả nước chỉ có 26.962 điểm địa chỉ OSM trước 30/06/2025 [R-60]. Trên TB729, chỉ mục có bằng chứng ở 12/199 dòng [R-46].
- **Giả định sai:** một tên đường trong một phường mới ứng với một phường cũ. Ở Việt Nam, trục chính thường dài và làm ranh giới hoặc cắt qua nhiều phường. 21/24 lỗi Data 07 là đường qua ≥ 2 ứng viên [R-53].
- **Đặc thù tiếng Việt làm lớp này yếu thêm:** tên đường lặp lại rất nhiều giữa các đô thị (tên danh nhân, ngày lễ). Chỉ mục an toàn vì luôn tra trong phạm vi một phường mới. Sau sáp nhập, một phường mới có thể chứa hai đường trùng tên từ hai phường cũ (SUY LUẬN; chưa đếm). Khi đó chỉ mục và hình học sẽ gộp hai đường thành một.
- **Thẻ OSM đã đọc:** `addr:housenumber`, `addr:ward`, `addr:subdistrict`, `addr:district`, `addr:city`, `addr:province` (ĐÃ KIỂM `osm_extractor.py`). Chưa thấy đọc `addr:full`, `addr:place`, `addr:hamlet`, `addr:quarter`. Dư địa chưa đo.
- **Kết luận:** giữ làm bằng chứng mềm. Không cho quyết một mình ở hệ SAFE.

### 3.3 Hình học đường và đa giác cũ (GADM, X6)

- **Lớp đáng tin nhất:** GEOM đúng 43/43 trên A15, 79/82 trên A19 [R-49, R-58]. Không có dấu hiệu giảm độ chính xác khi ra khỏi OSM.
- **Giới hạn là độ phủ đa giác, không phải thuật toán.** Dòng bị chặn vì thiếu đa giác cũ: A19 20%, A15 32%, TB729 14% [R-60]. Sau X6: 272 → 56 dòng trên tập gộp [R-63]; sau khi loại 27 đơn vị "một phần": 69 dòng [R-64].
- **Ba kiểu sai mốc của GADM 4.1:**
  1. Bản TP.HCM là trước năm 2020 (Quận 3 còn phường 6, 7, 8) [R-63].
  2. Thiếu đơn vị lập mới giai đoạn 2023–2025 (Huế, Hà Nội, Đà Nẵng) [R-64].
  3. Biên lệch hơn 20 m so với OSM [R-52]. P2 dò 20 m không thấy hai phường ở hai bên đường.
- **Lớp khớp tên của X6:** độ chính xác của câu trả lời mới 66/74 = 0,89, thấp hơn câu cũ (296/320) [R-63]. Giả thuyết "cùng tên nhưng ranh giới đã đổi" **chưa được kiểm** [R-63]. Cờ AT_RISK thử bắt hiện tượng này bằng dấu hiệu không nhãn và thất bại [R-64].
- **Điều đáng chú ý về phương pháp:** dự báo của báo cáo 60 (A19 0,40 → khoảng 0,55 nếu có đa giác) khớp với kết quả đo sau đó (0,532 và 0,539) [R-60, R-63, R-64]. Chẩn đoán theo nhóm dòng của chuỗi gói này là đáng tin, nên có thể dùng cùng cách để ước lượng các hướng tiếp theo.

### 3.4 Lớp vị trí và đối tượng có tên

- **POINT, HN, P2 đều chết vì cùng một lý do:** không có điểm số nhà ở phía phường đúng [R-44, R-45, R-52]. Không phải lỗi thuật toán: luật trục đường nhận 16/25 cặp phường–đường [R-45].
- **P2 có thêm một giả thuyết sai:** lỗi chủ yếu là đường **cắt ngang** ranh giới, không phải chạy dọc ranh giới. Trong 24 lỗi, nhiều nhất 2 lỗi là đường dọc biên [R-52]. Quy định "lẻ bên trái" chưa kiểm được trên dữ liệu thật (0 tuyến `LEARNED`) [R-52].
- **X1 (đối tượng có tên của OSM) là lớp vị trí duy nhất có kết quả dương:** đơn 45/50 [R-62]; sau X6: 48/52 [R-63]. Lỗi nằm ở `place=quarter`, `place=suburb`, `landuse=residential`: các đối tượng có ranh giới mờ [R-62].
- **Phù hợp tiếng Việt:** tốt về ý tưởng. Thôn, ấp, khóm, bản, tổ dân phố là thành phần chính của địa chỉ nông thôn. Nhưng chỉ 61/304 dòng không đường khớp được một đối tượng [R-62]. Tổ dân phố và khu phố đánh số ("Tổ 5", "Khu phố 3") không thể khớp theo tên.
- **Phù hợp quy định:** thôn và tổ dân phố cũng đang được sắp xếp (89.574 đơn vị cuối 2025; 34/34 tỉnh đã có phương án) [R-47, R7]. Danh mục OSM cắt ở mốc ≤ 30/06/2025 là đúng cho phía cũ. Nhưng địa chỉ mới viết sau đợt sắp xếp thôn sẽ dùng tên thôn mới. Lớp này sẽ giảm hiệu lực theo thời gian (SUY LUẬN).

### 3.5 B1 và luật dự án

- **Số:** B1 gốc 30 / 6 trên ba bộ; trên tên không phải dự án 16/16; trên tên dự án 14 đúng / 6 sai [R-59].
- **Đặc thù tiếng Việt là nguyên nhân trực tiếp:** khu đô thị, khu công nghiệp, toà nhà thường lấy tên phường hoặc làng gốc. Dự án lớn tràn sang phường bên. Thêm hiện tượng tên trần của ứng viên này là tiền tố của ứng viên kia (kiểu "X" và "X A") [R-59].
- **B1-SETTLE gần như không trả lời (3 / 0)** vì văn bản viết "Thôn 1 – Tên xã": tên đứng sau số thôn và dấu gạch, không đứng ngay sau từ "thôn" [R-59]. Đây là lỗi mẫu câu, sửa được bằng luật cú pháp rộng hơn.
- **Nhận định (SUY LUẬN):** dấu hiệu dự án không nên là công tắc. Tỷ lệ đúng 0,70 là thông tin. Cách dùng hợp lý: (a) có đối tượng OSM cùng tên thì dùng vị trí (X1 đã làm); (b) không có thì trả **tập** {phường cùng tên + phường giáp trong cùng phường mới}, như báo cáo 59 đã ghi nhưng chưa thử.
- **Liên hệ với T0:** nhãn `ToaNha/CanHo` và `MocDinhVi` của schema 11 nhãn chính là thông tin mà danh sách từ khoá của B1-BLOCK đang cố bắt. Dùng span T0 thay danh sách từ khoá sẽ bỏ được danh sách viết sau khi xem lỗi (mục 5, N4).

### 3.6 Trả lời dạng tập và chọn ngưỡng

- **Kết quả vững nhất của cả chuỗi.** Tập chứa đáp án: 119/119 (Data 07), 47/48 (A15), 12/12 (TB729), 77/77 (A19, kiểm tra ngoài) [R-56, R-58]. Trên tập gộp sau v6: 200/202 [R-64].
- **Vì sao tốt:** nhà nằm trên chính con đường đó, nên phường cũ đúng luôn là một phường mà đường chạm. Dải 50 m bù lệch biên GADM [R-56]. Đây là lập luận hình học, không phụ thuộc mật độ OSM.
- **Khớp với bản chất quy định:** phường mới gộp 2–6 phường cũ. Câu trả lời đúng về mặt nhận thức là một phân phối, không phải một nhãn [R-43].
- **Điểm yếu:**
  1. Chưa đo độ nhạy theo dải (25 m, 100 m) [R-56].
  2. Một ngưỡng τ chung cho mọi cụm [R-62]. Chưa có bảo đảm theo nghĩa conformal.
  3. Tập 1 phường đúng 0,82–0,89, thấp hơn câu đơn (0,92) [R-62]. Về mặt người dùng, tập 1 phường **là** câu trả lời đơn. Cách tính hiện tại làm đẹp C1 (SUY LUẬN).
  4. Xếp hạng trong tập yếu: top-1 0,60 [R-62].
- **Chọn ngưỡng:** X0 cho thấy đổi tập chọn tham số không đổi hệ chính [R-62]. H3 tăng mạnh trên Data 07 nhưng ở một cụm [R-56]. Kết luận của báo cáo 62 đứng vững: độ phủ bị giới hạn bởi bằng chứng.

### 3.7 Cách đánh giá

**Điểm mạnh:** khai báo trước, đóng băng tham số, kiểm mù đáp án, chấm một lần, đơn vị phân tích là cụm, kết quả âm được ghi lại. Mọi số 09–52 tái lập được [R-53].

**Điểm yếu và hệ quả:**

| # | Vấn đề | Bằng chứng | Hệ quả |
|---|---|---|---|
| E1 | Data 07 lệch | Cụm `00004` chiếm 58%; DEFAULT-MAIN 0,077 so với 0,351–0,485 ở bộ ngoài [R-53, R-58] | Số Data 07 là số trên địa chỉ khó, không đại diện. |
| E2 | Bộ ngoài thiếu mẫu | Mọi so sánh `UNDERPOWERED` (< 150 câu) [R-49, R-58] | Chưa có kết luận chuyển giao nào đủ lực. |
| E3 | Tập phát triển dùng lại nhiều lần | A20, A21, A22, A23 đều chọn trên TB729 + A15 + A19 | Số 0,563 có thiên lệch lạc quan chưa đo. Chỉ A24 cho kết luận [R-65]. |
| E4 | Quần thể lệch về đô thị và trục chính | A15, A19 là chi nhánh ngân hàng; TB729 chỉ Hà Nội [R-47, R-49] | Địa chỉ thôn, ấp ngoài Hà Nội gần như chưa được đánh giá. Tập E-Gov2 đề xuất từ báo cáo 51 chưa làm. |
| E5 | Lọc `ADDRESS_CHANGED` | Bỏ 12 dòng (A15), 31 dòng (A19) đổi số nhà hoặc tên đường [R-49, R-58] | Hệ chưa bao giờ được chấm trên địa chỉ có đường đổi tên. |
| E6 | "Độ phủ thông tin" không xét số ứng viên ban đầu | Trung vị ứng viên: A15 là 4; Data 07 là 10 [R-55, R-09] | Tập 3/4 và tập 3/14 được tính như nhau. |
| E7 | Không báo giá trị gia tăng so với tiên nghiệm | DEFAULT-MAIN đúng 0,485 trên A19 [R-58] | Chưa biết trên các dòng hệ trả lời, DEFAULT-MAIN đã đúng bao nhiêu. |
| E8 | Kiểm mù tập trung vào dòng được trả lời | Danh sách kiểm = dòng có câu trả lời + 20 dòng ngẫu nhiên [R-58, R-65] | Hợp lý cho độ chính xác. Mẫu số của độ phủ dựa trên bản chép chưa kiểm hết. |
| E9 | Đầu vào luôn sạch | Mục 3.1 | Không có số về độ bền với nhiễu. |
| E10 | Chiều cũ → mới không có kiểm tra ngoài | [R-09, R-36] | Xem mục 5, N6. |

**Đề xuất thước đo bổ sung (SUY LUẬN, khai báo trước khi dùng):**
- **Lượng mơ hồ được loại:** với mỗi dòng, `g = log2(|C| / |S|)`, trong đó `C` là tập ứng viên theo bảng, `S` là câu trả lời (đơn: |S| = 1; từ chối: S = C). Câu sai tính `g = 0` và đếm riêng là lỗi. Báo trung bình `g` và tỷ lệ `g / log2|C|`.
- **Giá trị gia tăng so với DEFAULT-MAIN:** trên các dòng hệ trả lời đơn, bảng 2×2 (hệ đúng/sai × DEFAULT-MAIN đúng/sai), kiểm định đổi dấu theo cụm.
- **Macro theo tầng:** có đường / không đường; đô thị / nông thôn; theo tỉnh. Báo cạnh số vi mô.

---

## 4. Đối chiếu với quy định sắp xếp đơn vị hành chính

**Sự kiện có nguồn:**
- Sắp xếp năm 2025 theo Nghị quyết 76/2025/UBTVQH15 (hiệu lực 15/04/2025), điều chỉnh cả cấp tỉnh và cấp xã ([thuvienphapluat.vn](https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Resolution-76-2025-UBTVQH15-the-rearrangement-of-administrative-divisions-664090.aspx?tab=1), TÓM TẮT). Cấp tỉnh theo Nghị quyết 202/2025/QH15 (TÓM TẮT, cùng lượt tìm).
- UBTVQH ban hành 34 nghị quyết sắp xếp cấp xã, mỗi tỉnh một nghị quyết, số hiệu khoảng 1654–1687/NQ-UBTVQH15; ví dụ 1656 cho Hà Nội ([tapchicongthuong.vn](https://tapchicongthuong.vn/toan-bo-34-nghi-quyet-cua-ubtvqh-ve-sap-xep-cac-don-vi-hanh-chinh-cap-xa-142007.htm), [luatvietnam.vn](https://luatvietnam.vn/co-cau-to-chuc/nghi-quyet-1656-nq-ubtvqh15-2025-sap-xep-don-vi-hanh-chinh-cap-xa-ha-noi-403020-d1.html), TÓM TẮT). Hà Nội còn 126 đơn vị ([lsvn.vn](https://lsvn.vn/so-luong-xa-phuong-cua-34-tinh-thanh-sau-sap-nhap-a159153.html), TÓM TẮT); khớp với 126 đơn vị của TB729 [R-25, qua AGENTS].
- Các con số 34 tỉnh, 10.035 → 3.321 đơn vị cấp xã lấy từ đề bài và từ số khoá trong repo (10.035 khoá cũ [R-63]; 3.321 xã mới [R-60, R4]). Lượt tìm web của phiên này **không** xác nhận trực tiếp hai con số đó.
- Trong bảng chuẩn của repo: 10.597 cạnh nguyên tử; B 9.432, C 132, M 1.030, A 3 [R-09]. 95,3% khoá cũ có một đích, 4,1% khoá mới có một nguồn [R-14, qua AGENTS].
- Các đợt trước: giai đoạn 2019–2021 (NQ 653/2019/UBTVQH14) và 2023–2025 (NQ 35/2023/UBTVQH15) [R-50, H2]; NQ 1111/NQ-UBTVQH14, 1278 và 1286/NQ-UBTVQH15 đã dùng ở X6 [R-63, R-64].
- Đánh số nhà: Thông tư 08/2024/TT-BXD (hiệu lực 15/10/2024), sửa bởi Thông tư 09/2025/TT-BXD; văn bản hợp nhất 05/VBHN-BXD ngày 13/02/2026. Điều 7: ngõ chưa có tên riêng thì tên ngõ đặt theo số nhà mặt đường nằm ngay trước đầu ngõ ([thuviennhadat.vn](https://thuviennhadat.vn/phap-ly-nha-dat/danh-so-nha-trong-ngo-theo-chieu-huong-nao-706645.html), [moc.gov.vn](https://moc.gov.vn/vn/tin-tuc/1196/91851/van-ban-hop-nhat-thong-tu-quy-dinh-danh-so-va-gan-bien-so-nha--cong-trinh-xay-dung.aspx), TÓM TẮT; chưa đọc toàn văn).

**Các giả định ngầm và mức sai:**

| # | Giả định | Kỹ thuật mang giả định | Thực tế theo quy định | Bằng chứng trong repo | Mức |
|---|---|---|---|---|---|
| G1 | Cùng tên là cùng lãnh thổ | X6 lớp 1; P-1 của A17 | Đơn vị giữ tên nhưng nhận thêm phường khác, hoặc bị điều chỉnh một phần ở đợt 2019–2021, 2023–2025 | 7/8 lỗi mới của X6 [R-63]; 27 đơn vị "một phần" [R-64] | Sai có hệ thống, mức vừa |
| G2 | GADM 4.1 là mốc 30/06/2025 | GEOM và mọi hệ dùng hình học | GADM là mốc 2022; TP.HCM trước 2020 | [R-63]; lệch biên > 20 m [R-52] | Sai; đã vá một phần |
| G3 | Tên trong chuỗi là tên đơn vị hành chính | B1 | Dự án, KĐT, KCN mang tên phường nhưng nằm lệch | 6/6 lỗi B1 là tên dự án [R-59] | Sai ở đô thị |
| G4 | Một đường nằm trong một phường cũ | INDEX, STREET-REV | Trục chính cắt hoặc chạy dọc ranh giới | 21/24 lỗi [R-53]; 17–19% dòng `MULTI` [R-60] | Sai thường xuyên |
| G5 | "Phường cũ chính" là đáp án mặc định hợp lý | DEFAULT-MAIN, công cụ mở | Bảng không ghi tỷ trọng dân cư của từng phần | 0,077 đến 0,485 tuỳ quần thể [R-58] | Không ổn định |
| G6 | Mọi cạnh của bảng là "nhập toàn bộ" | H2 (đã tự chặn), tập ứng viên | Có "tách một phần": phường cũ góp một mảnh nhỏ vẫn là ứng viên đầy đủ | 10/24 phường A15 không dựng được vì không phải nhập toàn bộ [R-56] | Xử lý đúng ở H2; làm phình tập ứng viên |
| G7 | Số nhà theo quy định lẻ trái, chẵn phải | P2 | Quy định có, nhưng tuyến cũ không chắc tuân thủ | 0/15 [R-52] | Chưa kiểm được |
| G8 | Tên đường và số nhà không đổi qua cải cách | Mọi hệ dùng chỉ mục và hình học OSM ≤ 30/06/2025 | Đường trùng tên trong một phường mới có thể bị đổi tên; số nhà được cấp lại theo TT 08/2024 | 12 + 31 dòng `ADDRESS_CHANGED` bị loại khỏi chấm [R-49, R-58]; TB243 chỉ ghi "số cũ" của số nhà (AGENTS mục 9) | Chưa đo; rủi ro tăng theo thời gian |
| G9 | Thôn, tổ dân phố ổn định | X1, B1 | Đang sắp xếp 2025–2026 | [R-47, R7] | Đúng hôm nay, giảm dần |
| G10 | Phường mới ghi trong địa chỉ là đúng | Mọi hệ (tập ứng viên lấy từ phường mới) | Người viết có thể tự ánh xạ sai, nhất là ở phường bị tách | 4 dòng `NEW_WARD_INCONSISTENT` (A15) [R-49]; cảnh báo ở [R-47] | Nhỏ nhưng có thật |
| G11 | Đa giác phường mới của OSM là ranh giới chính thức | P1, cổng phủ kín | Chưa có bản đồ ranh giới số chính thức, mở | 98,0% dựng được; 5–11% dòng thiếu [R-36, R-60] | Chấp nhận được, phải ghi giới hạn |
| G12 | "Hệ cũ" là một ảnh chụp duy nhất | Định nghĩa đáp án | Địa chỉ cũ ngoài đời có thể theo mốc 2019, 2022 hay 2025 | X6 lớp 2 cho thấy 74 đơn vị đổi trong 2020–2025 [R-64] | Thuộc phạm vi T3 [R-20] |

**Điểm quy định mà hệ đang xử lý đúng:**
- Trả `AMBIGUOUS` hoặc tập khi phường bị tách thiếu bằng chứng (quyết định 13, AGENTS mục 9).
- Không dựng A/M khi thiếu hình học (AGENTS mục 6).
- Loại hẳn đơn vị "điều chỉnh một phần" khỏi đa giác [R-64].
- Không ép luật tên kép cho đơn vị chỉ nhận một phần của một thành phần [R-64].

---

## 5. Hướng đi khác và tinh chỉnh đề xuất

Mọi ước lượng tác động trong mục này là **SUY LUẬN**. Mỗi hướng ghi rõ khác gì so với đề xuất đã có trong báo cáo 43, 47, 50, 51, 53, 55, 60.

### N1. Điểm rủi ro hiệu chỉnh và tập conformal từ các tín hiệu đã có

- **Ý tưởng:** thay chuỗi luật cứng bằng một mô hình nhỏ cho xác suất của từng phường cũ ứng viên. Đặc trưng lấy từ đầu ra đã lưu của các lớp: số điểm chỉ mục, tỷ lệ độ dài đường, hình học có xác nhận không, nguồn gốc đa giác (khớp chính xác / bỏ loại đơn vị / khớp tên / ghép nghị quyết / cờ AT_RISK), loại đối tượng OSM, dấu hiệu dự án, phường cũ chính, số ứng viên. Mô hình: hồi quy logistic có điều kiện theo dòng, hoặc đẳng trương trên một điểm số. Quyết định: trả đơn nếu `p ≥ t`; nếu không, trả tập nhỏ nhất có tổng xác suất ≥ mức hiệu chỉnh; nếu tập > 3 thì từ chối.
- **Cơ sở:** selective classification ([arXiv:1705.08500](https://arxiv.org/abs/1705.08500)); conformal risk control ([arXiv:2208.02814](https://arxiv.org/abs/2208.02814)); clustered conformal ([arXiv:2306.09335](https://ar5iv.labs.arxiv.org/html/2306.09335)); kết hợp chọn lọc và conformal để thu nhỏ tập ([arXiv:2512.12844](https://arxiv.org/html/2512.12844v1), TÓM TẮT). Trong repo: ba bộ lọc cứng bị loại đều có tín hiệu (0,87 so với 0,98 [R-60]; AT_RISK [R-64]; dự án 0,70 [R-59]).
- **Khác gì:** báo cáo 50 đề xuất gộp phiếu không nhãn (Snorkel, Dempster–Shafer). Báo cáo 55 (H3, H4) và 60 (R5) chỉ hiệu chỉnh ngưỡng trên một tín hiệu (tỷ lệ độ dài). Báo cáo 60 nêu điểm yếu "luật cứng, không có xác suất hiệu chỉnh" nhưng không có mục kế hoạch nào xử lý. Hướng này dùng **nhãn** của 1.055 dòng phát triển, điều mà trước A21 chưa có.
- **Dữ liệu:** đã có (`data/interim/evaluation/a21…`, `a22…`, `a23…`). Không tải.
- **Thư viện:** hồi quy logistic và đẳng trương viết được bằng `numpy`. `~/.venv_dacn` không có sklearn (AGENTS mục 9).
- **Chi phí:** 2–3 ngày.
- **Rủi ro:** quá khớp trên tập phát triển đã dùng nhiều lần; ít đặc trưng thì an toàn hơn. Bảo đảm conformal yếu khi dữ liệu theo cụm [R-55].
- **Tiêu chí (khai báo trước, ngoài fold theo cụm trên tập gộp):** (a) ở rủi ro ≤ 0,10, số câu đúng đơn ≥ +15 so với hệ luật v6 (362); (b) tập chứa đáp án ≥ 0,95, cỡ trung bình không lớn hơn hiện tại; (c) sai số hiệu chỉnh theo 5 nhóm xác suất ≤ 0,05. Kết luận cuối chỉ trên tập ngoài mới.
- **Ưu tiên:** 1.

### N2. Mốc số nhà từ tên ngõ/hẻm và từ số nhà dạng xuyệt

- **Ý tưởng:** ở Việt Nam, ngõ và hẻm không có tên riêng được gọi theo số nhà ở đầu ngõ (TT 08/2024/TT-BXD, Điều 7; TÓM TẮT). Vì vậy:
  1. Mỗi way OSM tên "Ngõ N <Phố>" hoặc "Hẻm N <Đường>" là **một mốc**: số N ↔ điểm giao giữa ngõ và đường chính. Mốc này không cần thẻ `addr:housenumber`.
  2. Số nhà "N/k" hoặc "N/k/j" (phổ biến ở TP.HCM) cho biết nhà nằm trong hẻm N. Nếu tìm được way của hẻm N thì dùng hình học **của hẻm**; nếu không thì dùng N làm vị trí trên đường chính.
  3. Luật quyết định là **kẹp giữa**, không nội suy: nếu hai mốc gần nhất hai phía (cùng chẵn/lẻ) của số nhà truy vấn cùng nằm trong một phường cũ và đoạn đường giữa chúng không ra khỏi phường đó, trả lời phường đó. Ngược lại giữ tập.
- **Cơ sở:** nội suy cách đều sai nhiều, điểm thật tốt hơn [R-60, R3; R-50, G1]. Kẹp giữa không cần giả định cách đều. Nút thắt đã đo: 90/91 dòng `MULTI` có số nhà, 15/91 có ≥ 2 điểm cùng chẵn/lẻ [R-60].
- **Khác gì:** LANE-GEOM (báo cáo 50) và lớp ngõ P-5 (A17) dùng hình học ngõ cho địa chỉ **trong ngõ**. HN và HN-AXIS (A12, A13) chỉ dùng điểm có `addr:housenumber`. P1 của báo cáo 51 đề xuất mốc từ POI ngoài OSM (cần tải). Chưa báo cáo nào dùng **tên ngõ làm mốc số nhà cho đường chính**, cũng chưa xử lý phần trước dấu xuyệt (`house_int` bỏ phần sau số đầu; ĐÃ KIỂM).
- **Dữ liệu:** đã có (OSM full-history; danh mục 64.791 tên `highway` [R-54]). Không tải.
- **Chi phí:** cổng đếm 0,5 ngày; hiện thực 2–3 ngày.
- **Rủi ro:** quy ước tên ngõ theo số nhà mạnh ở Hà Nội và TP.HCM, yếu ở nơi khác. Ngõ có thể đã được đặt tên riêng. Số nhà có thể đã cấp lại. Điểm giao lệch do GADM lệch biên.
- **Cổng không nhãn (bắt buộc trước khi chấm):** trên 202 dòng đang nhận tập của tập gộp, đếm số dòng có ≥ 1 mốc mỗi phía cùng chẵn/lẻ. Dừng nếu < 40 dòng.
- **Tiêu chí:** trên các dòng qua cổng: ≥ +20 câu đơn đúng với độ chính xác ≥ 0,90; không đổi câu trả lời đơn đã có.
- **Ưu tiên:** 2.

### N3. Bảng dòng dõi hành chính đầy đủ thay cho khớp tên

- **Ý tưởng:** mở rộng lớp 2 của X6 thành bảng sự kiện 2019 → 30/06/2025 cho mọi tỉnh có dòng bị chặn hoặc có đa giác khớp tên được dùng. Mỗi dòng ghi: đơn vị mốc 2025, các thành phần mốc GADM, kiểu (nhập toàn bộ / một phần / đổi tên / nâng cấp), số nghị quyết. Đa giác khớp tên mà bảng xác nhận "không đổi" thì giữ; "đổi" thì thay bằng phép hợp hoặc loại.
- **Cơ sở:** mô hình gazetteer theo sự kiện [R-43, S9]. Kết quả A23: nghị quyết cho thông tin mà luật tên không thể có [R-64].
- **Khác gì:** D-2 của báo cáo 53, PA3 của báo cáo 50, R1/X6 của báo cáo 60 đều đề xuất dùng nghị quyết để **thêm** đa giác thiếu. Điểm mới: dùng bảng để **kiểm định** 963 đa giác khớp tên đang dùng (giả định G1), thay cho cờ AT_RISK đã thất bại; và đối chiếu Công báo thay cho nguồn thứ cấp [R-65 mục 5].
- **Dữ liệu:** cần mở và chép nghị quyết (phép X6 đã có cho TP.HCM, Hà Nội; cần xác nhận cho tỉnh khác). Ưu tiên theo số dòng: Huế, Đồng Tháp, Ninh Bình, Tây Ninh, Hải Phòng, Đà Nẵng [R-60, R-64].
- **Chi phí:** khoảng 0,5–1 ngày mỗi tỉnh, có người kiểm bảng.
- **Rủi ro:** lỗi chép; nghị quyết giai đoạn 2019–2021 khó tìm toàn văn.
- **Tiêu chí:** dòng bị chặn vì thiếu đa giác trên tập gộp giảm từ 69 xuống ≤ 35; lỗi ở câu trả lời dựa trên đa giác khớp tên giảm ≥ 3 mà số đúng không giảm quá 5.
- **Ưu tiên:** 3.

### N4. Dùng mô hình T0 của đề tài làm bộ tách địa chỉ cho T2 mới → cũ

- **Ý tưởng:** thay hai bộ tách viết riêng theo nguồn bằng span T0 (HEUR-JW hoặc PhoBERT-CRF). Nhãn `SoNha`, `TenDuong`, `Ngo/Hem` cấp cho lớp đường; `ToaNha/CanHo`, `MocDinhVi` cấp dấu hiệu dự án cho B1; `Khac` kèm `khac_type` (guideline v3) cấp thôn, tổ.
- **Cơ sở:** T0 test F1 0,9843 (PhoBERT-CRF), 0,9112 (HEUR-JW) (AGENTS mục 9). WP1 đã làm điều kiện pipeline cho chiều cũ → mới (độ phủ giảm 1–3 điểm) [R-09].
- **Khác gì:** chưa báo cáo T2 mới → cũ nào đề xuất. Báo cáo 50 loại LLM sinh trực tiếp tên phường cũ; hướng này chỉ dùng mô hình để **tách**, không để trả lời.
- **Dữ liệu:** checkpoint có ở checkout chính, không có trong worktree [R-53]. Không tải.
- **Chi phí:** 2 ngày (chạy tiến trình neural riêng).
- **Rủi ro:** T0 huấn luyện trên dữ liệu khác phân bố với văn bản ngân hàng; lỗi tách lan sang T2.
- **Tiêu chí:** trên tập gộp, số dòng có (số nhà, đường) trùng với bộ tách hiện tại ≥ 95%; độ phủ thông tin đầu-cuối giảm ≤ 0,02 so với bộ tách viết tay. Đạt thì hệ thành pipeline T0 → T2 thống nhất, đúng mục tiêu đề cương.
- **Ưu tiên:** 4.

### N5. Đánh giá độ bền với nhiễu tiếng Việt và thước đo bổ sung

- **Ý tưởng:** (a) sinh biến thể của địa chỉ mới trên tập gộp bằng bộ nhiễu đã có (`noise_params.json`, `evaluation/perturbations.py`): bỏ dấu, viết tắt P./Q./TP/Đ., bỏ phẩy, hạ chữ, đảo thứ tự; chạy lại hệ đóng băng; (b) thêm ba thước đo của mục 3.7.
- **Cơ sở:** mục 3.1 và E6, E7, E9. Gói A3 đã đo H3, E1 theo cách này cho T0 [R-32, qua AGENTS].
- **Khác gì:** PA5 của báo cáo 50 và D-5 của báo cáo 53 đề xuất macro theo cụm. Chưa báo cáo nào đo T2 dưới nhiễu, cũng chưa có thước đo theo số ứng viên ban đầu hay giá trị gia tăng so với DEFAULT-MAIN.
- **Dữ liệu:** đã có. Không tải. Không đổi kết luận đã khai báo; chỉ là phụ lục mô tả.
- **Chi phí:** 1–1,5 ngày.
- **Rủi ro:** nhiễu tổng hợp không giống nhiễu thật.
- **Tiêu chí:** báo cáo mô tả. Ngưỡng cảnh báo: độ phủ thông tin giảm > 0,10 khi bỏ dấu.
- **Ưu tiên:** 5 (rẻ, nên làm cùng N1).

### N6. Chiều cũ → mới: kiểm tra ngoài bằng chính các bộ đã có, đọc theo chiều ngược

- **Ý tưởng:** TB729, A15, A19 đều có cặp (địa chỉ cũ, địa chỉ mới) của cùng địa điểm. Đọc ngược: đầu vào là địa chỉ cũ, đáp án là phường mới. Chọn các dòng có khoá cũ thuộc quan hệ A hoặc M. So DEFAULT-MAIN với hệ hình học (đường ∩ đa giác phường mới P1).
- **Cơ sở:** 0,965 là hệ quả lấy mẫu; E2 `INCONCLUSIVE`; A/C `NOT_EVALUABLE` [R-09]. P1 là độ khớp nội bộ [R-36].
- **Khác gì:** các báo cáo 43–60 chỉ bàn chiều mới → cũ. G2-6 kết luận E2 `NEEDS_NEW_SOURCE` [R-19, qua AGENTS] trước khi có các bộ ngân hàng.
- **Dữ liệu:** đã có trong `data/interim`. Không tải.
- **Chi phí:** cổng đếm 0,5 ngày; chấm 1–2 ngày.
- **Rủi ro:** phường mới do ngân hàng tự ánh xạ, có thể là đích mặc định [R-47]; đáp án TB729 do thành phố ghi nên đáng tin hơn. Các bộ đã được xem nhiều ở chiều kia, nên đây là tập phát triển cho chiều này. Số dòng thuộc A/M có thể quá ít.
- **Cổng:** đếm số dòng có khoá cũ nhiều đích. Dừng nếu < 60 dòng hoặc < 20 cụm.
- **Tiêu chí:** nếu qua cổng: báo độ chính xác DEFAULT-MAIN trên khoá nhiều đích với CI cụm; hệ hình học hơn DEFAULT-MAIN với kiểm định đổi dấu theo cụm p < 0,05 thì E2 chuyển từ `INCONCLUSIVE` sang có bằng chứng ngoài OSM.
- **Ưu tiên:** 6 về tác động lên mới → cũ, nhưng **cao** về giá trị khoa học của đồ án.

### N7. Một module chuẩn hoá tiếng Việt dùng chung, có tầng bỏ dấu trong tập ứng viên đóng

- **Ý tưởng:** gom luật về một hàm khoá có tầng: K0 NFC; K1 vị trí dấu thanh, i/y, số 0 đầu, số La Mã; K2 viết tắt loại đơn vị và loại đường (P., Q., TP, TX, TT, H., KP, TDP, Đ., ĐT, TL, QL, HL, "Đường số N"); K3 bỏ dấu hoàn toàn. K3 chỉ nhận khi khớp **duy nhất trong tập ứng viên của phường mới** (2–14 phần tử [R-09]) hoặc duy nhất trong danh mục đường của phường đó.
- **Cơ sở:** tập ứng viên nhỏ và đóng làm khớp mờ ít rủi ro. A17 đã theo nguyên tắc "chỉ đổi khi duy nhất" [R-54]. Công cụ mở hiện có đều tách theo luật, từ phải sang trái ([vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits), [undertheseanlp/address](https://huggingface.co/undertheseanlp/address/blob/main/src/parser.py), TÓM TẮT).
- **Khác gì:** P-2, P-3 của báo cáo 53 chỉ thêm ba luật cho tên đường. Chưa có tầng bỏ dấu, i/y, hay hợp nhất hai bảng dấu thanh.
- **Dữ liệu:** đã có. Không tải. Không thêm thư viện.
- **Chi phí:** 1,5–2 ngày, kèm test.
- **Rủi ro:** thay đổi khoá có thể đổi số đã báo cáo; phải chạy kiểm tái lập trước.
- **Tiêu chí:** kiểm tái lập 100% trên đầu vào sạch; với N5, độ phủ thông tin khi bỏ dấu giảm ≤ 0,03.
- **Ưu tiên:** 7. Tác động nhỏ trên số hiện tại; lớn cho demo và người dùng thật.

### N8. Tập trả lời cho tên dự án và cho đối tượng ranh giới mờ

- **Ý tưởng:** khi B1 khớp tên sau dấu hiệu dự án và không có đối tượng OSM để định vị, trả tập {phường cùng tên + các phường cũ giáp nó trong cùng phường mới}, nếu tập ≤ 3. Áp cùng cách cho `place=quarter`, `place=suburb`, `landuse=residential` của X1 (nơi có 5/5 lỗi [R-62]).
- **Cơ sở:** ghi ở báo cáo 59 mục 3 là "chưa thử". Đa giác v6 nay đủ để xác định phường giáp.
- **Khác gì:** báo cáo 59 chỉ nêu cho B1; ở đây mở sang X1 và gắn tiêu chí.
- **Dữ liệu:** đã có. **Chi phí:** 1 ngày.
- **Rủi ro:** tập trên dòng không đường không có lập luận hình học mạnh như tập theo đường.
- **Tiêu chí:** trên tập gộp: tập mới chứa đáp án ≥ 0,95; lỗi đơn của hệ chính giảm ≥ 3.
- **Ưu tiên:** 8.

### N9. Nguồn cần phép (giữ từ kế hoạch cũ, bổ sung điểm mới)

| Nguồn | Trạng thái trong kế hoạch | Điểm bổ sung của phiên này |
|---|---|---|
| Overture `places` (X8) | `WAITING_PERMISSION` [tracker] | Nếu N2 qua cổng, X8 bớt cấp thiết. Nếu N2 trượt cổng, X8 là đường duy nhất còn lại cho W3. Places có trường địa chỉ và điểm tin cậy ([docs](https://docs.overturemaps.org/guides/places), TÓM TẮT). |
| Đa giác phường mới `wards-gis` (X7) | `WAITING_PERMISSION`, không ghi giấy phép [R-60] | Chỉ mở 5–11% dòng. Ưu tiên thấp. |
| Tập ngoài có địa chỉ nông thôn (E-Gov2) | Đề xuất từ [R-51], chưa làm | **Nên nâng ưu tiên.** Sau A24 sẽ không còn tập sạch. Mọi hướng N1–N8 cần tập này để kết luận. Phải khai báo trước tầng "không đường". |
| Danh mục thôn → xã cũ (NQ HĐND, GeoNames) | [R-47, R6; R-55, H6] | 235 dòng không đường chưa khớp [R-62] là dư địa. Rủi ro G9. |
| Nền tảng địa chỉ số (Vpostcode) và cơ sở dữ liệu định danh địa điểm | Chưa có trong báo cáo nào | Có nền tảng mã địa chỉ quốc gia, có API ([vietnamnet](https://vietnamnet.vn/en/vpostcode-system-provides-exact-addresses-based-on-national-database-674518.html), TÓM TẮT). Chưa rõ điều khoản, chưa rõ có giữ địa chỉ cũ không. Chỉ ghi nhận; không dùng khi chưa kiểm điều khoản. |
| API chuyển đổi địa chỉ của nhà cung cấp bản đồ trong nước | Báo cáo 50 loại API thương mại | Có dịch vụ trả cả địa chỉ cũ và mới ([Vietmap](https://maps.vietmap.vn/docs/migrate-address/migrate-address/), TÓM TẮT). Giữ quyết định loại; chỉ nêu để biết bài toán có nhu cầu thật. |

---

## 6. Keyword research

| Chủ đề | Tiếng Anh | Tiếng Việt |
|---|---|---|
| Geocoding và đối sánh địa chỉ | address geocoding; reverse geocoding; address matching; address point vs street interpolation; house number interpolation; historical geocoding; temporal gazetteer; address parsing (libpostal, deepparse) | mã hoá địa lý địa chỉ; đối sánh địa chỉ; nội suy số nhà; địa chỉ lịch sử; gazetteer theo thời gian; tách thành phần địa chỉ |
| Crosswalk và nội suy vùng | geographic crosswalk; areal interpolation; dasymetric mapping; target-density weighting; building footprint weighting; best-fit lookup; boundary change harmonisation | bảng chuyển đổi ranh giới; nội suy theo vùng; phân bổ dasymetric; trọng số theo công trình; hài hoà ranh giới hành chính |
| Bất định ranh giới | epsilon band; boundary uncertainty; map conflation; Hausdorff distance; polygon lineage | dải bất định ranh giới; ghép bản đồ; dòng dõi đa giác |
| Toponym resolution | toponym resolution; toponym disambiguation; geoparsing; gazetteer matching; place name ambiguity; entity linking for locations | phân giải địa danh; khử nhập nhằng địa danh; đối sánh danh mục địa danh; địa danh trùng tên |
| NLP tiếng Việt và chuẩn hoá địa chỉ | Vietnamese address normalization; Vietnamese diacritics restoration; tone mark placement normalization; Vietnamese NER address; PhoBERT sequence labeling; abbreviation expansion; fuzzy matching with diacritics; Jaro–Winkler | chuẩn hoá địa chỉ tiếng Việt; khôi phục dấu tiếng Việt; chuẩn hoá vị trí dấu thanh (oà/òa, uỷ/ủy); i/y (qui/quy); mở rộng viết tắt (P., Q., TP, TX, KP, TDP); so khớp mờ có xét dấu; số nhà dạng xuyệt; ngõ, ngách, hẻm, kiệt |
| Dự đoán chọn lọc và conformal | selective classification; risk–coverage curve; abstention; conformal prediction; conformal risk control; clustered / Mondrian conformal; adaptive prediction sets; calibration (isotonic, Platt); set-valued prediction | phân loại có từ chối; đường rủi ro–độ phủ; dự đoán dạng tập; hiệu chỉnh xác suất; kiểm soát rủi ro |
| Kết hợp bằng chứng | record linkage (Fellegi–Sunter); weak supervision; labeling functions; evidence fusion; dependent sources | liên kết bản ghi; giám sát yếu; hợp nhất bằng chứng; nguồn phụ thuộc |
| Thống kê theo cụm | cluster bootstrap; few clusters inference; sign-flip permutation test; two-sample cluster bootstrap; pre-registration; held-out test reuse | bootstrap theo cụm; kiểm định đổi dấu theo cụm; khai báo trước; dùng lại tập kiểm tra |
| Dữ liệu mở hành chính Việt Nam | GADM 4.1 Vietnam; OpenStreetMap Vietnam admin_level; Overture Maps places Vietnam; geoBoundaries; HDX COD-AB Vietnam; GeoNames VN; vietnamese-provinces-database; vietnamadminunits | ranh giới hành chính cấp xã; bản đồ sáp nhập xã phường; dữ liệu mở địa giới; danh mục đơn vị hành chính; danh mục thôn, tổ dân phố; nền tảng địa chỉ số; mã địa chỉ bưu chính Vpostcode |
| Văn bản pháp lý | Resolution 76/2025/UBTVQH15; Resolution 202/2025/QH15; commune-level rearrangement resolutions 1654–1687/NQ-UBTVQH15; Resolution 35/2023/UBTVQH15; Resolution 653/2019/UBTVQH14; Circular 08/2024/TT-BXD house numbering | nghị quyết sắp xếp đơn vị hành chính cấp xã; "nhập toàn bộ diện tích tự nhiên"; "điều chỉnh một phần diện tích"; đề án sắp xếp; chính quyền địa phương hai cấp; thông báo thay đổi địa chỉ không thay đổi địa điểm; quy chế đánh số và gắn biển số nhà |

---

## 7. Danh sách hướng cải thiện, xếp theo ưu tiên

Tác động là SUY LUẬN, tính trên tập phát triển gộp (1.055 dòng), so với hệ v6 (392 / 362 / 30; độ phủ thông tin 0,563) [R-64].

| Hạng | Hướng | Độ phủ thông tin | Độ chính xác đơn | Chi phí | Cần phép |
|---|---|---|---|---|---|
| 0 | Chấm A24 một lần như đã khai báo [R-65] | — | — | Công kiểm mù 600 dòng | Không |
| 1 | **N1** điểm rủi ro hiệu chỉnh + tập conformal | +0,00 đến +0,02 (chủ yếu đổi tập thành đơn và thu nhỏ tập) | Giữ ≥ 0,90; kỳ vọng bớt 5–10 lỗi ở cùng độ phủ | 2–3 ngày | Không |
| 2 | **N2** mốc từ tên ngõ/hẻm và số nhà xuyệt | Không đổi tổng; chuyển một phần trong 202 tập thành câu đơn (+20 đến +50 câu đơn nếu qua cổng) | ≥ 0,90 trên câu mới (tiêu chí) | 0,5 ngày cổng + 2–3 ngày | Không |
| 3 | **N3** bảng dòng dõi theo nghị quyết cho các tỉnh còn lại | +0,02 đến +0,04 (69 dòng bị chặn) | Tăng nhẹ (nhắm 7/8 lỗi khớp tên) | 0,5–1 ngày mỗi tỉnh | Có (mở rộng phép X6) |
| 4 | **Tập ngoài mới có địa chỉ nông thôn** (E-Gov2, ngân hàng khác) | Không đổi số; cho phép kết luận | — | 2–3 ngày + công kiểm mù | Có |
| 5 | **N5** độ bền nhiễu + thước đo bổ sung | Không đổi; lộ khoảng trống | — | 1–1,5 ngày | Không |
| 6 | **N6** chiều cũ → mới trên bộ ngoài đọc ngược | Không áp dụng | Cho số ngoài OSM đầu tiên của chiều cũ → mới | 0,5 + 1–2 ngày | Không |
| 7 | **N4** T0 làm bộ tách | −0,02 đến 0 (chấp nhận) | Không đổi | 2 ngày | Không |
| 8 | **N8** tập cho tên dự án và đối tượng mờ | +0,01 | Bớt 3–5 lỗi | 1 ngày | Không |
| 9 | **N7** module chuẩn hoá dùng chung | +0,00 đến +0,01 trên văn bản sạch; lớn hơn trên đầu vào nhiễu | Không đổi | 1,5–2 ngày | Không |
| 10 | Danh mục thôn → xã cũ ngoài OSM | Tối đa +0,05 đến +0,10 (235 dòng không đường chưa khớp) | Chưa biết | 1–2 ngày mỗi tỉnh | Có |
| 11 | X8 Overture `places` | Chưa biết; chỉ cần nếu N2 trượt cổng | — | 2–4 ngày | Có |
| 12 | X7 đa giác phường mới | Tối đa +0,04 | — | 1 ngày | Có (giấy phép chưa rõ) |

**Không nên làm tiếp:** thêm biến thể ngưỡng hoặc luật bỏ phiếu trên cùng bằng chứng (A7, A12, X0 đã âm); P2 theo quy định khi chưa có tuyến kiểm chứng; AT_RISK dạng bộ lọc; trọng số building OSM; chọn hay sửa bất cứ thứ gì dựa trên kết quả A24 rồi báo lại trên A24.

**Thứ tự đề xuất:** 0 → (1 + 5 làm cùng) → cổng của 2 → 6 → 3 và 4 khi có phép.

---

## 8. Nguồn tham khảo

### 8.1 Trong repo

- Quy tắc và tóm tắt theo ngày: `AGENTS.md`.
- Bảng số: `docs/sprints/sprint_04/tracker/t2_tracker.json`.
- Báo cáo đã đọc toàn văn trong phiên này: 09 (mục 0–7.1), 43, 47, 49, 51, 52, 53, 54, 55, 56, 58, 59, 60, 62, 63, 64, 65.
- Báo cáo 50: đọc mục 1–3, 5–7.
- Báo cáo 33, 36, 41, 42, 44, 45, 46: **không đọc toàn văn**; số lấy qua AGENTS mục 9, báo cáo 53, 60 và tracker. Số của các báo cáo 14, 19, 20, 25, 32 lấy qua AGENTS mục 9.
- Mã đã mở: `src/evaluation/t2_lookup.py` (`street_key`), `t2_a17_fixes.py` (`street_variants`, `resolve_street`), `t2_x6_polygons.py` (`canonical_ward`, `canonical_district`, `canonical_province`), danh sách hàm của `t2_reverse.py`, `t2_a21_dev.py`, `t2_b1_guard.py`, `t2_external_bank.py`, `t2_external_tb729.py`; `src/data/osm_extractor.py` (các thẻ `addr:*`).
- Không mở: `data/raw/`, `data/interim/annotation/sprint04/bank3_reserve_s4_v1/`, nội dung file `67_t2_technique_review_vietnamese_fit.md`.

**Chỗ các nguồn lệch nhau (ưu tiên báo cáo gốc):**
- GADM bỏ loại đơn vị: +281 khoá [R-52] và +280 khoá [R-54]. Báo cáo 52 giải thích: 1 khoá trùng hàng GADM bị loại khi ghép.
- Chỉ mục có bằng chứng trên TB729: 12/199 (AGENTS, theo báo cáo 46) và 11/188 [R-53]. Khác mẫu số (dòng thô và dòng có đáp án).
- A15: "khoảng 337 dòng qua bộ lọc" [R-53, viết trước khi chấm] và 331 dòng bộ chính [R-49].
- VOTE-AXIS+B1 trên TB729 không sửa: 52 / 47 / 5 [R-54] và 51 / 47 / 4 [R-52]. Báo cáo 54 giải thích: A16 có P2 phủ quyết 1 dòng.
- Tracker ghi hệ Data 07 của A18 là "VOTE-AXIS+B1 full" 439 / 413 / 26; báo cáo 56 ghi đó là VOTE-AXIS cấu hình `h3r10` (B1 không áp dụng cho Data 07). Số giống nhau, tên hệ khác.

### 8.2 Web (lượt tìm của phiên này; đều ở mức TÓM TẮT)

- Nghị quyết 76/2025/UBTVQH15: https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Resolution-76-2025-UBTVQH15-the-rearrangement-of-administrative-divisions-664090.aspx?tab=1
- 34 nghị quyết sắp xếp cấp xã: https://tapchicongthuong.vn/toan-bo-34-nghi-quyet-cua-ubtvqh-ve-sap-xep-cac-don-vi-hanh-chinh-cap-xa-142007.htm ; https://lsvn.vn/34-nghi-quyet-cua-uy-ban-thuong-vu-quoc-hoi-ve-sap-xep-don-vi-hanh-chinh-cap-xa-a159213.html
- Nghị quyết 1656/NQ-UBTVQH15 (Hà Nội): https://luatvietnam.vn/co-cau-to-chuc/nghi-quyet-1656-nq-ubtvqh15-2025-sap-xep-don-vi-hanh-chinh-cap-xa-ha-noi-403020-d1.html
- Số lượng xã, phường của 34 tỉnh: https://lsvn.vn/so-luong-xa-phuong-cua-34-tinh-thanh-sau-sap-nhap-a159153.html
- Thông tư 08/2024/TT-BXD và văn bản hợp nhất: https://moc.gov.vn/vn/tin-tuc/1196/91851/van-ban-hop-nhat-thong-tu-quy-dinh-danh-so-va-gan-bien-so-nha--cong-trinh-xay-dung.aspx ; đánh số trong ngõ: https://thuviennhadat.vn/phap-ly-nha-dat/danh-so-nha-trong-ngo-theo-chieu-huong-nao-706645.html
- Selective Conformal Risk Control: https://arxiv.org/html/2512.12844v1
- Historical collaborative geocoding: https://arxiv.org/pdf/1703.07138
- Khảo sát toponym resolution (Zhang và Bethard, 2025): https://arizona.aws.openrepository.com/handle/10150/677908?show=full
- Overture Places guide: https://docs.overturemaps.org/guides/places ; Addresses guide: https://docs.overturemaps.org/guides/addresses/
- vietnamadminunits: https://github.com/tranngocminhhieu/vietnamadminunits ; undertheseanlp/address: https://huggingface.co/undertheseanlp/address/blob/main/src/parser.py
- Vpostcode và nền tảng địa chỉ số: https://vietnamnet.vn/en/vpostcode-system-provides-exact-addresses-based-on-national-database-674518.html
- Vietmap, chuyển đổi địa chỉ: https://maps.vietmap.vn/docs/migrate-address/migrate-address/

### 8.3 Web, dẫn lại từ báo cáo trước (không mở lại)

- Selective classification: https://arxiv.org/abs/1705.08500 [R-43, S8]
- Conformal risk control: https://arxiv.org/abs/2208.02814 [R-50, S1]
- Clustered conformal prediction: https://ar5iv.labs.arxiv.org/html/2306.09335 [R-55]
- NHGIS crosswalks: https://www.nhgis.org/geographic-crosswalks [R-43, S1]
- Zoraghein và Leyk (2018): https://pmc.ncbi.nlm.nih.gov/articles/PMC6936759 [R-43, S2]

### 8.4 Giới hạn của báo cáo này

- Không chạy mã, không đếm lại. Mọi số là số của báo cáo trước.
- Bảy báo cáo kết quả (33, 36, 41, 42, 44, 45, 46) chỉ được đọc qua tóm tắt.
- Nguồn web đều ở mức tóm tắt của công cụ tìm kiếm. Điều 7 của Thông tư 08/2024/TT-BXD phải được đọc toàn văn trước khi mở N2.
- Các con số 34 tỉnh, 10.035, 3.321 không được lượt tìm web của phiên này xác nhận trực tiếp.
- Mọi ước lượng ở mục 5 và 7 là suy luận. Cổng đếm không nhãn phải chạy trước khi tin các ước lượng đó.
