# 51. Đề xuất mô hình T2 mới → cũ khi dữ liệu được cải thiện: đánh giá báo cáo 50 và kiến trúc "khối bằng chứng + vị trí địa chỉ + từ chối"

**Ngày:** 04/11/2026. **Người làm:** phiên điều phối worktree `Research_new_to_old`. **Đầu vào:** research [50](50_research_t2_new_to_old_layers.md), các báo cáo 42, 44, 45, 46, 47, 48. **Mức kiểm** như báo cáo 43: ĐÃ KIỂM / TÓM TẮT / SUY LUẬN. Chưa hiện thực gì.

## 1. Tóm tắt

**Mô hình khả thi nhất là một thác (cascade) gồm các khối bằng chứng độc lập nhau.** Mỗi khối được quyền từ chối, và mô hình chỉ trả lời khi biết được **vị trí của địa chỉ** so với ranh giới phường cũ:
- vị trí dọc trục đường, nếu đường cắt ngang ranh giới;
- bên nào của đường, nếu đường chạy dọc ranh giới.

Nếu không biết vị trí thì từ chối. Lý do:
- Mọi gói từ A8 đến A14 cho thấy lỗi còn lại **không phải do luật kết hợp yếu, mà do thiếu thông tin vị trí.**
- Các lớp chỉ dựa vào tên đường hay tỷ lệ độ dài đường (INDEX, GEOM, LEN-SHARE, corridor building) đều chỉ là **tiên nghiệm theo đường**. Chúng sai đúng ở những địa chỉ nằm trong phần "thiểu số" của đường (21/24 lỗi Data 07).

**Thứ tự cải thiện dữ liệu theo lợi ích trên chi phí:**
1. Khôi phục đa giác phường cũ GADM, không cần tải.
2. Lớp thôn → xã cũ.
3. Điểm địa chỉ có số nhà độc lập với OSM, cần phép tải.
4. Building vệ tinh, chỉ để báo "best-fit %".

Ngoài ra cần một lớp mới mà báo cáo 50 chưa có: **chẵn/lẻ → bên đường** theo quy định đánh số nhà.

## 2. Đánh giá báo cáo 50

| Mục | Kết luận | Lý do |
|---|---|---|
| Chẩn đoán M1–M8, bảng nguồn | **Chấp nhận** | Số dẫn lại khớp nguồn: 21/24 (báo cáo 42), 9/24 ≤ 30 m (44 mục 5.4), 54/97 → 73/97 (42, chỉ đếm) |
| PA1, phủ quyết khi đường chạm ≥ 2 ứng viên trong dải ε | **Chấp nhận một phần** | Về cơ chế, đây gần như lặp lại đầu lọc LEN-SHARE/CONSENSUS của A12. A12 đã cho thấy cái giá: bỏ 87 câu đúng để bớt 16 lỗi (5,4 câu đúng cho mỗi lỗi), và **không chuyển giao sang TB729**. Ước lượng "chặn 16–21/24 lỗi" của báo cáo 50 không tính phần câu đúng bị mất. Lưới A8 v3 đã có buffer {0, 25, 50, 100} m; với 50 m, INDEX+GEOM vẫn sai 21/24 vì hình học không phủ quyết. Khoá sàn ε ≥ 25 m là **chọn điểm vận hành an toàn hơn**, không phải cải thiện độ chính xác. Hai phần thật sự mới, nên giữ: (a) **tỷ lệ đường nằm dọc biên chung Γ** để tách "đường dọc biên" khỏi "đường cắt ngang"; (b) **LANE-GEOM** cho địa chỉ trong ngõ. |
| Ước lượng "5/5 lỗi TB729" | **Không dùng làm bằng chứng** | 5 lỗi này đã được đọc từng dòng (báo cáo 46 mục 3), nên đây là thiết kế theo lỗi của tập phát triển. Chấm lại trên TB729 chỉ là chẩn đoán. |
| PA2, thác thôn | **Chấp nhận** | Bậc 1 có số đếm không nhãn 14/100. Bậc 2 cần cổng khả thi. Không có tham số liên tục. |
| PA3 bước 7a, khớp bỏ loại đơn vị | **Chấp nhận, ưu tiên cao** | Cải thiện dữ liệu hình học cho mọi lớp, không cần tải, không cần nhãn. Phải giữ điều kiện "duy nhất trong huyện". |
| PA4, building theo hành lang và POI | **Chấp nhận một phần** | Building theo hành lang vẫn là **tiên nghiệm theo đường** (chỉ đổi trọng số độ dài sang trọng số nhà), nên không giải được địa chỉ ở phần thiểu số. Nó hợp để báo "best-fit %" hơn là để trả lời. POI có số nhà đáng giá hơn khi dùng làm **điểm neo định vị** (mục 3, khối P1) thay vì chỉ bỏ phiếu theo độ thuần. |
| PA5, thống kê cụm lệch và tập ngoài mới | **Chấp nhận** | Phần 5a không cần dữ liệu. Phần 5b cần phép. |
| Thiếu | **Bổ sung** | (1) Lớp chẵn/lẻ → bên đường; (2) nội suy số nhà neo trên điểm **ngoài OSM** hoặc trên **toàn tuyến đường** (A13 chỉ dùng điểm trong phường mới); (3) chuyện kiểm đáp án A15 khi có hệ mới (mục 5). |
| Lỗi soạn thảo | Sửa khi commit | Có từ lạ "상대" (dòng 120) và "空間" (dòng 55). |

## 3. Kiến trúc đề xuất: `T2-REV-POS` (khối bằng chứng + vị trí + từ chối)

Mô hình nhận phần địa chỉ mới (phường mới, số nhà, đường hoặc thôn). Các khối chạy theo thứ tự; khối nào không đủ bằng chứng thì chuyển tiếp hoặc từ chối.

| Khối | Câu hỏi | Lớp | Nguồn | Khi trả lời | Cơ chế |
|---|---|---|---|---|---|
| **B0. Bảng** | Phường mới có 1 ứng viên? | Bảng sáp nhập chuẩn | `edges.csv` | 1 ứng viên | — |
| **B1. Văn bản** | Chuỗi có tên đơn vị cũ hay tên thôn? | NAME-IN-TEXT, thôn → xã cũ (OSM `place`, rồi NQ HĐND/GeoNames nếu được phép) | Văn bản, OSM, nguồn ngoài | Đúng 1 xã cũ khớp; bất đồng thì từ chối | M5 |
| **B2. Hình học** | Đường (hoặc ngõ) nằm ở những ứng viên nào? | GEOM trên đa giác cũ **đã khôi phục** (GADM 7a), LANE-GEOM, dải ε | GADM + đường OSM | Đường chỉ chạm 1 ứng viên ngoài dải ε | M2, M3, M7 |
| **B3. Kiểu tiếp xúc** | Đường cắt ngang hay chạy dọc biên? | Tỷ lệ Γ của đường nằm trong ±ε quanh biên chung | GADM + đường | Không trả lời; chỉ chọn nhánh P1 hay P2 | M1 |
| **P1. Vị trí dọc trục** (đường cắt ngang) | Số nhà nằm ở đoạn nào? | Nội suy số nhà, **neo trên điểm ở toàn tuyến đường** (cả ngoài phường mới) và trên **điểm ngoài OSM** (POI có số nhà) nếu được phép | OSM + POI ngoài | Vị trí và dải sai số nằm trọn trong 1 ứng viên | M1, M4 |
| **P2. Bên đường** (đường dọc biên) | Nhà bên trái hay phải? | **Chẵn/lẻ → bên** theo QĐ 05/2006/QĐ-BXD (nay TT 08/2024/TT-BXD): lẻ bên trái, chẵn bên phải theo chiều đánh số. Chiều đánh số suy từ ≥ 2 điểm có số ở bất kỳ đâu trên tuyến; không có thì dùng chiều quy định | Số nhà truy vấn + điểm OSM toàn tuyến + GADM | Bên đó thuộc đúng 1 ứng viên và quy ước chẵn/lẻ không mâu thuẫn với các điểm đã biết | M1 |
| **V. Phủ quyết** | Có khối nào mâu thuẫn? | Gom INDEX/POINT/HN thành **một khối OSM** (W2, W3 của báo cáo 50) | — | Khối OSM không được tự thắng trong dải ε; hai khối khác nhau thì từ chối | M8 |
| **R. Báo cáo** | Mức tin? | Best-fit % theo building hành lang (nếu có) hoặc theo độ dài | Building vệ tinh / OSM | Chỉ kèm câu trả lời, **không tự trả lời** | — |

**Vì sao P1 và P2 khác với HN/A13 đã thất bại** (bắt buộc giải thích, theo mục 6 của báo cáo 50):
- **A13 nội suy từ điểm của chính phường đúng.** Ở 24/24 lỗi, phường đúng không có điểm nào, nên HN không chạy được.
- **P2 không cần điểm ở phường đúng.** Nó chỉ cần biết chiều đánh số của tuyến, suy từ ≥ 2 điểm ở bất kỳ đâu trên tuyến hoặc lấy theo quy định, rồi chẵn/lẻ cho biết bên. Đây là thông tin mới, không có trong lớp nào đã thử.
- **P1 mở rộng nguồn điểm neo.** Nó dùng điểm trên toàn tuyến và điểm ngoài OSM. Cổng khả thi của P1 phải chứng minh có điểm neo ở hai phía ranh giới; không có thì P1 không chạy, đúng như A13.

**Rủi ro của P2** (SUY LUẬN, phải đo):
- Đường cũ đánh số không theo quy định.
- Đường đổi chiều đánh số giữa các đoạn.
- Ranh giới phường cũ không nằm đúng tim đường (GADM lệch).
- Nhà hai mặt tiền.

Vì vậy P2 chỉ trả lời khi chẵn/lẻ của **các điểm đã biết** trên tuyến khớp quy ước ở ≥ 90% điểm. Ngưỡng này khai báo trước, không chọn trên dữ liệu chấm.

## 4. Cải thiện dữ liệu: cái gì mở khoá khối nào

| Hạng | Cải thiện dữ liệu | Cần phép tải? | Mở khoá | Số đo không nhãn đã có hoặc cần đo | Kỳ vọng (SUY LUẬN) |
|---|---|---|---|---|---|
| 1 | **GADM 7a:** khớp khoá cũ bỏ loại đơn vị, duy nhất trong huyện | Không | B2, B3, P1, P2 ở nhiều cụm hơn | Data 07: 54/97 → 73/97 vị trí ứng viên (báo cáo 42, chỉ đếm); toàn quốc cần đo (hiện 8.014/10.035 khoá) | Thêm độ phủ GEOM ở Bắc Ninh, TP.HCM, Thủ Đức; không trực tiếp giảm lỗi |
| 2 | **Thôn → xã cũ:** B1 bậc 1–2 | Không (bậc 3 cần phép) | B1 | TB729: 14/100 dòng thôn khớp 1 ứng viên bằng văn bản; OSM `place` cần đo | Độ phủ TB729 +7 điểm phần trăm ngay; +10–20 nếu OSM `place` đủ dày |
| 3 | **Chiều đánh số và chẵn/lẻ** từ điểm OSM toàn tuyến | Không | P2 | Cần đo: trong các dòng có đường dọc biên (Γ cao), bao nhiêu tuyến có ≥ 2 điểm có số và chẵn/lẻ nhất quán ≥ 90% | Chặn đúng một phần 21/24 lỗi **mà vẫn trả lời**, khác hẳn LEN-SHARE chỉ từ chối; độ lớn chưa biết |
| 4 | **Điểm có số nhà ngoài OSM:** Overture `places`, chỉ lấy POI có trường địa chỉ | **Có** (CDLA-Permissive-2.0) | P1, P2 (thêm điểm neo) | Cần đo trước khi chấm: tỷ lệ tuyến của Data 07/TB729/A15 có ≥ 2 POI có số nhà | Giải M4 ở đô thị; ngoại thành có thể vẫn thưa |
| 5 | **Building vệ tinh** (Google/Microsoft) | **Có** | R (best-fit %); tie-break ở mức rất cao (≥ 0,98) | Mật độ building theo cụm | Cải thiện cách trình bày độ tin; ít tác động đến lỗi |
| 6 | **Tập kiểm tra ngoài mới:** E-Gov2 (trụ sở xã tỉnh khác, có thôn), E-Bank2 | **Có** | Đánh giá B1 và cả mô hình sau A15 | Kiểm 1 trang mẫu có cột địa chỉ cũ | Cần ≥ 150 câu trả lời mỗi hệ |

**Phần không giải được dù có thêm dữ liệu ở trên:**
- Địa chỉ không có số nhà nằm trên đường cắt ngang ranh giới.
- Đường dọc biên mà chẵn/lẻ không nhất quán.
- Thôn có tên trùng ở hai xã cũ.

Các trường hợp này phải giữ `AMBIGUOUS` theo quyết định 13. Muốn giải dứt điểm cần **cơ sở dữ liệu địa chỉ cấp nhà** (điểm địa chỉ chính thức), hiện không có nguồn mở.

## 5. Lộ trình gói và cách dùng A15

**Gói A16 (không cần tải, khoảng 3–4 ngày):**
- GADM 7a.
- B1 bậc 1–2.
- B2 có LANE-GEOM và dải ε.
- B3.
- P2 chẵn/lẻ với chiều đánh số từ điểm OSM toàn tuyến.
- Khối phủ quyết V.
- Thống kê 5a: macro theo cụm và kiểm định dấu theo cụm.

**Cổng không nhãn trước khi chấm:**
1. Số khoá cũ khớp sau GADM 7a.
2. Số dòng thôn được B1 trả lời.
3. Số dòng đường dọc biên có chiều đánh số suy được.

Cổng nào không đạt ngưỡng khai báo thì bỏ nhánh đó, không chấm.

**Gói A17 (cần phép):** điểm POI có số nhà (P1, P2), bậc 3 của thôn, building cho best-fit %.

**Dùng A15 một lần cho nhiều hệ** (đồng ý với câu hỏi 4 của báo cáo 50):
- Cách tốt nhất là **hoãn chấm A15** đến khi A16 đóng băng, rồi chấm các hệ A14 và A16 **cùng một lần**.
- Lưu ý: danh sách kiểm mù A15 (140 dòng) được chọn theo câu trả lời của các hệ A14. Hệ A16 sẽ trả lời thêm những dòng khác. Trước khi chấm phải kiểm mù **bổ sung** các dòng chỉ hệ A16 trả lời, chọn không nhãn như cũ.
- Nếu chủ dự án muốn có số A15 sớm, chấm ngay các hệ A14. Khi đó A16 cần tập ngoài mới (E-Bank2 hoặc E-Gov2).

**Tiêu chí cho A16** (khai báo trước):
- So với INDEX+GEOM trên Data 07 ngoài fold: **lỗi im lặng giảm mà độ phủ không giảm quá 0,05**, hoặc độ phủ tăng mà lỗi không tăng. Đây là điều LEN-SHARE không đạt.
- Cùng hướng trên A15, CI hai phía theo cụm.
- B1 đánh giá riêng trên E-Gov2 nếu được phép, vì A15 hầu như không có địa chỉ thôn.

## 6. Quyết định cần chủ dự án

1. Có mở **gói A16** (không tải nguồn mới) như mục 5 không?
2. **Hoãn chấm A15** đến khi A16 đóng băng (cần kiểm mù bổ sung), hay chấm ngay các hệ A14?
3. Có cho tải **Overture `places`** (chỉ POI có số nhà, cắt theo tỉnh có trong benchmark) cho A17 không? Đây là cải thiện dữ liệu có tác động lớn nhất đến M1/M4 mà còn trong tầm tay.
4. Có cho mở đọc thông báo trụ sở xã của **Đà Nẵng, Quảng Ninh** để kiểm cột địa chỉ cũ (tập ngoài cho lớp thôn) không?

## 7. Nguồn mới của báo cáo này

- **Quyết định 05/2006/QĐ-BXD**, Quy chế đánh số và gắn biển số nhà: nhà bên trái số lẻ, bên phải số chẵn, theo chiều đánh số quy định. Đã được **Thông tư 08/2024/TT-BXD** (hiệu lực 15/10/2024) thay thế. Mức kiểm: TÓM TẮT, qua [thuviennhadat.vn](https://thuviennhadat.vn/vbpl/quyet-dinh-05-2006-qd-bxd-quy-che-danh-so-gan-bien-so-nha-9639.html), [thuvienphapluat.vn](https://thuvienphapluat.vn/cong-dong-dan-luat/nhung-quy-dinh-can-biet-ve-bien-so-nha-146979.aspx), [vneconomy.vn](https://vneconomy.vn/bo-xay-dung-thong-nhat-ve-danh-so-va-gan-bien-so-nha-cong-trinh-xay-dung.htm). Chưa đọc toàn văn Thông tư 08/2024. Phải kiểm toàn văn, và kiểm thực nghiệm trên điểm OSM, trước khi dùng P2.
- Các nguồn còn lại: như báo cáo 50.
