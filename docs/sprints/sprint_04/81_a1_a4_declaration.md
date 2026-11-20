# 81. Gói A1–A4 (từ rà soát 80), khai báo trước: bốn cải thiện không cần nguồn mới cho PRIMARY

**Ngày:** 16/11/2026. **Căn cứ:** rà soát [80](80_primary_review_gemini.md) mục 3 nhóm (a); chủ dự án cho làm A1–A4 ngày 16/11/2026; kết quả C1 [79](79_c1_vcb_external_results.md) (đang review).

**Tính chất:** khai báo trước khi viết luật và trước khi đọc đáp án của bất kỳ dòng nào qua luật mới. Tham số dưới đây cố định.

## 0. Quy ước chung

- **Hệ gốc:** PRIMARY đóng băng của A24 (tham số `run_manifest.json` của `t2_a24_final_reserve_20261110_v2`). Đối chứng chính: **PRIMARY+S1** (tập 1 phường tính là câu đơn, [73](73_n1_design_synthesis.md)).
- **Tập đánh giá:** tập phát triển gộp **5 bộ**: TB729, A15, A19, A24 (1.930 dòng [R-70]) và **C1** (546 dòng bộ chính [R-79]; C1 đã chấm nên nay là tập phát triển). Báo theo từng bộ và gộp.
- **Không còn tập kiểm tra sạch.** Mọi kết quả của 81 là **chẩn đoán trên tập phát triển**. Một hướng "đạt" chỉ có nghĩa là được đề cử vào PRIMARY-v2 cho tập kiểm tra ngoài kế tiếp.
- **Thứ tự bắt buộc mỗi gói:** hàm thuần + test tổng hợp → cổng đếm không nhãn → câu trả lời không nhãn lưu kèm SHA-256 → nối đáp án, chấm. Không đổi tham số sau khi thấy kết quả; lệch đặc tả ghi thành sửa đổi cuối file này trước khi chấm.
- **Không đổi câu đơn đúng/sai của PRIMARY** trừ A1 (A1 chỉ được hạ câu đơn thành tập).
- CI cụm theo mã phường mới, B = 10.000, seed 20261014. Với Δ lỗi nhỏ: dùng ngưỡng số đếm và yêu cầu trải ≥ 5 cụm, không dùng p đổi dấu ([69] mục 4).
- **Hiệu dụng** `U = đúng − 9 × lỗi` (ứng với điểm hoà độ chính xác 0,90), tính trên câu đơn, theo cụm.

## A2. Khôi phục khớp tên đường (làm đầu tiên)

**Nhắm:** dòng có tên đường nhưng PRIMARY từ chối vì không tìm thấy hình học (`NO_STREET_GEOMETRY`) hoặc đường không nằm trong phường mới (`STREET_NOT_IN_NEW_WARD`) [R-72: A24 38 + 39].

**Cơ chế (cố định):**
1. Khoá tên đường theo tầng, chỉ nhận khi khớp **duy nhất** trong danh mục đường OSM (≤ 30/06/2025) của phạm vi tra cứu:
   - K1: vị trí dấu thanh (oà/òa, uỷ/ủy…), i/y, số 0 đầu, ngày lễ dạng số ("3/2" ↔ "3 tháng 2" ↔ "Ba Tháng Hai" chỉ khi có trong danh mục);
   - K2: viết tắt loại đường (Đ., QL, TL, ĐT, HL, "Đường số N", "Đại lộ", "Hẻm/Kiệt" đứng đầu);
   - K3: bỏ dấu hoàn toàn.
2. **Phạm vi tra cứu:** trước hết đa giác phường mới (như hiện tại); nếu không thấy, thêm **hợp đa giác các phường cũ ứng viên** (v6) với dải 50 m. Chỉ dùng phạm vi thứ hai khi mọi ứng viên có đa giác.
3. Khi khôi phục được hình học, chạy lại **đúng** các lớp của PRIMARY (VOTE-AXIS, tập X3b) với tham số đóng băng.

**Cổng không nhãn:** số dòng thuộc hai nhóm trên (5 bộ) có khoá duy nhất ở K1–K3. **Dừng nếu < 30 dòng.**

**Tiêu chí:** (1) câu đơn mới: độ chính xác ≥ 0,90; (2) tập mới chứa đáp án ≥ 0,95; (3) Δ dòng có thông tin ≥ +20, đổi dấu theo cụm p < 0,05; (4) không đổi câu trả lời hiện có của PRIMARY. Báo riêng số dòng nhờ K1, K2, K3 và nhờ phạm vi thứ hai.

## A4. Mốc ngõ của B3, chỉ thu hẹp tập ≥ 3 hoặc chế độ rất chặt

**Bối cảnh:** B3 âm (0,836 [R-76]). Hậu nghiệm B3: 11/11 lỗi đến từ cặp hai mốc ngõ, cặp có điểm số nhà đúng 12/12 [R-76]. Giả thuyết này **đã được nhìn thấy trên 4 bộ cũ**, nên chỉ **C1** (không có trong B3) là dữ liệu mới cho nó.

**Cơ chế (dùng lại mã B3, tham số 75 mục 2–3 và Sửa đổi 1):**
- **A4-NARROW:** chỉ áp cho dòng PRIMARY trả tập ≥ 3 phường; nếu luật kẹp giữa cho phường k thuộc tập, trả tập {k và phường giáp k theo đường trong tập} cỡ 2; không bao giờ ra câu đơn.
- **A4-STRICT:** như B3 nhưng chỉ nhận khi ít nhất một trong hai mốc là **điểm số nhà OSM** (loại b).

**Cổng không nhãn:** NARROW: số dòng tập ≥ 3 có kẹp (5 bộ); STRICT: số dòng có kẹp với ≥ 1 mốc loại b (5 bộ và riêng C1). **Dừng phần nào < 15 dòng.**

**Tiêu chí:** NARROW: tập mới chứa đáp án ≥ 0,95 và cỡ trung bình giảm. STRICT: **kết luận chỉ trên C1**: câu đơn mới độ chính xác ≥ 0,90 với ≥ 10 câu; 4 bộ cũ chỉ báo mô tả (hậu nghiệm).

## A3. Định vị POI/toà nhà OSM và quét lại dòng không có tên đường

**Nhắm:** dòng `NO_STREET` chưa có thông tin [R-72: A24 203; nhóm OTHER 70, PROJECT_AREA 19, BUILDING 14].

**Cơ chế (cố định):**
1. **Quét lại tên đường ẩn:** trong chuỗi mới của dòng không đường, tìm cụm "đường/phố/QL/ĐT/TL/đại lộ + tên" bị bộ tách bỏ sót (ví dụ đứng sau tên toà nhà); nếu có, chuyển dòng sang luồng có đường (A2 rồi PRIMARY).
2. **POI/toà nhà:** danh mục OSM ≤ 30/06/2025 các đối tượng có `name` và một trong `amenity`, `shop`, `office`, `building`, `tourism`, `healthcare`, `leisure`, **ngoài** danh mục X1 hiện có. Khớp tên chuẩn hoá (K1–K2) **duy nhất trong phường mới**, tên ≥ 2 từ và không phải tên chung ("chợ", "trường", "UBND"… đứng một mình). Vị trí → phường cũ bằng đa giác v6: nằm trọn một đa giác thì câu đơn; chạm 2–3 thì tập.

**Cổng không nhãn:** số dòng không đường chưa có thông tin có tên đường ẩn hoặc khớp POI duy nhất (5 bộ). **Dừng nếu < 30 dòng.**

**Tiêu chí:** câu đơn mới độ chính xác ≥ 0,90; tập mới chứa đáp án ≥ 0,95; Δ dòng có thông tin ≥ +15, trải ≥ 5 cụm.

## A1. Hạ cấp câu đơn rủi ro thành tập, kèm hiệu chỉnh (làm sau cùng, trên hệ đã có A2–A4 đạt)

**Bối cảnh:** N1 nhánh câu đơn đã dừng (G3 trượt [R-77]); G4: 34/58 lỗi câu đơn có ít nhất một dấu hiệu rủi ro [R-77].

**Cơ chế (cố định):**
1. Logit có điều kiện theo 73a mục 3 với tách chỉ mục theo dòng (đếm chốt 6/236 [R-77]); fold lồng 5 × 4 theo cụm; hiệu chỉnh nhiệt độ.
2. **Hạ cấp:** câu đơn của PRIMARY+S1 có `p_top < t_d` thì đổi thành tập LAC cỡ 2–3 (73a mục 5.1); `t_d` chọn ngoài fold để **cực đại U** trên câu đơn, với ràng buộc tập hạ cấp chứa đáp án ≥ 0,95.
3. Không tạo câu đơn mới.

**Tiêu chí:** (1) Δ lỗi đơn ≤ −6, các lỗi bớt trải ≥ 5 cụm; (2) U tăng; (3) tập hạ cấp chứa đáp án ≥ 0,95; (4) độ phủ thông tin không giảm (hạ cấp đổi đơn thành tập); (5) ECE trừ thiên lệch ≤ 0,05 (73 mục 4 c′). Kiểm tra bỏ nguồn (73a e′) báo mô tả.

## Thứ tự và vai

A2 → A4 → A3 → A1. Mỗi gói một lượt Codex `gpt-6.1-sol` (dưới 60 phút, chia nhỏ nếu cần), đầu ra `data/interim/evaluation/a1_a4_20261116/<gói>/`, báo cáo `82_a1_a4_results.md` (một mục mỗi gói). Reviewer Opus 5.5 medium soát sau mỗi gói hoặc cuối cùng. Kết quả cuối: bảng so PRIMARY+S1 với PRIMARY-v2 (gộp các gói đạt) trên từng bộ.

## Sửa đổi — diễn giải vận hành A4 (16/11/2026, trước gate và trước chấm A4)

Không đổi ngưỡng mục A4. Ghi rõ các trường hợp chưa có luật chọn:

1. **NARROW, phường giáp theo đường:** dùng ranh giới chung của hai đa giác cũ v6 có giao với hình học đường OSM đang dùng trong B3. Chỉ thu hẹp khi đúng một phường khác trong tập PRIMARY giáp k theo định nghĩa này; thiếu đa giác, không có hoặc nhiều hơn một phường giáp thì giữ PRIMARY. Không nối khe hở, không buffer ranh giới, không chọn theo nhãn hoặc thứ tự tên.
2. **STRICT:** giữ nguyên cặp gần nhất của B3, kể cả thứ tự mốc khi trùng số (loại a trước loại b). Sau đó mới kiểm ít nhất một mốc loại b; không tìm lại cặp xa hơn. Loại b giữ đúng nguồn B3/B1, gồm proxy vị trí way đã được ghi giới hạn ở 75.
3. **Cổng:** đếm cặp kẹp cùng chẵn/lẻ trước bước khoảng số và hình học; báo thêm số qua khoảng số ≤ 100. NARROW yêu cầu ≥ 15 trên năm bộ; STRICT yêu cầu cả tổng năm bộ và riêng C1 ≥ 15. Nhánh trượt không sinh câu trả lời hoặc nối nhãn để chấm, chỉ lưu receipt bỏ qua. Không dùng bốn bộ cũ cứu cổng/kết luận C1.
4. **Đối chứng S1:** tập một phường đã là câu đơn trong PRIMARY+S1, nên cả hai nhánh giữ nguyên; không tính việc xác nhận lại S1 là câu đơn mới. Không ghép A2 (đã NEGATIVE) vào A4. Giữ các lệch B3 đã ghi ở 75 mục 8, không sửa mã B3.

## Sửa đổi — diễn giải vận hành A3 (16/11/2026, trước gate và trước chấm A3)

Không đổi ngưỡng mục A3. Cố định các trường hợp chưa có luật chọn:

1. **Phạm vi:** chỉ dòng thuộc bộ chính, không có trường đường và PRIMARY+S1 chưa trả đơn/tập. Quét đúng cột địa chỉ mới, kể cả phần trong ngoặc; không đọc địa chỉ cũ để dò tên. Không ghép kết quả A2 hoặc A4 vào đối chứng.
2. **Đường ẩn:** lấy cụm có tiền tố đường/phố/QL/ĐT/TL/đại lộ (kể cả quốc lộ viết đầy đủ), dừng ở dấu phẩy, chấm phẩy, ngoặc hoặc tiền tố hành chính; loại “khu phố” và “thành phố”. Gate đếm dòng có cụm như mục A3, báo riêng số có tên khớp duy nhất và hình học. Chỉ chạy lại A2 rồi PRIMARY khi đúng một cụm, đúng một khớp trong danh mục đường cũ. Dùng nguyên tầng/phạm vi A2 và cổng chất lượng PRIMARY; không dùng cả hệ A2 đã chấm. Không suy số nhà từ số tầng/lô/toà nhà.
3. **POI:** loại theo ID OSM thuộc X1, không chỉ theo chuỗi tên. Lấy phiên bản cuối không sau 30/06/2025, kể cả loại xoá/tháo tag; hình học node/way và relation multipolygon từ các node/way cùng mốc. Không thay footprint bằng tâm điểm. Way hở giữ đường; relation lồng/không lắp được và hình học không hợp lệ bị loại, có số đếm. Đối tượng phải nằm trọn trong đa giác phường mới, không buffer.
4. **Tên:** tên đầy đủ phải xuất hiện nguyên cụm từ trong địa chỉ mới, ít nhất hai từ. K1: NFC, chữ thường, dấu câu thành khoảng trắng, vị trí dấu thanh, i/y. K2 thêm UBND/TTTM/THPT/THCS/BV tương ứng tên loại đầy đủ. Loại tên chung đứng riêng (chợ, trường, UBND, trường học, bệnh viện, toà nhà, trung tâm thương mại, nhà hàng, khách sạn, siêu thị, ngân hàng, nhà thuốc, công viên, văn phòng, nhà văn hoá, trạm y tế và các loại trường phổ thông/mầm non). Không bỏ dấu, không khớp mờ, không bỏ tên loại POI. Nhiều ID khớp ở tầng đầu thì từ chối, kể cả cùng tên/cùng vị trí; không chọn theo nhãn.
5. **Định vị:** yêu cầu đủ đa giác của mọi ứng viên. Chỉ một đa giác chạm và chứa trọn hình học mới ra câu đơn; chạm 2–3 đa giác trả toàn bộ tập chạm; còn lại từ chối. Không dùng ngưỡng đa số diện tích X1. Ưu tiên luồng đường ẩn nếu có thông tin, sau đó mới POI. Không đổi câu trả lời PRIMARY đã có.
6. **Gate trượt:** nếu hợp hai nhánh dưới 30 dòng thì lưu receipt bỏ qua answers/score; không nối đáp án. Không có đơn/tập mới thì tiêu chí độ đúng tương ứng không được coi là đạt. CI cụm giữ B=10.000, seed 20261014.

## Sửa đổi — diễn giải vận hành A1 (17/11/2026, trước gate và answers)

Chỉ A1. Giữ năm tiêu chí mục A1; các lựa chọn dưới đây được chốt trước suy luận có giám sát. Không ghép A2/A3/A4 vì cả ba NEGATIVE. Đây là đánh giá chéo trên tập phát triển, không phải kiểm tra ngoài.

1. **Gate:** không có cổng số, chỉ receipt. Dựng đặc trưng và PRIMARY+S1 từ trường không nhãn của năm dump đã dùng; kiểm receipt MATCH và SHA C1. Đếm theo bộ và gộp, lưu cache không nhãn, gate.json và SHA. Không chạy lại G3 hoặc chọn đặc trưng theo kết quả. Dùng đúng tám đặc trưng 73a mục 3; chỉ mục tách theo dòng theo 77 (6/236). Không dùng F/P/H, mã nguồn, tỉnh hoặc AT_RISK làm đặc trưng. Kiểm dòng đo được hình học phải có đủ đa giác ứng viên. Dòng chỉ có tiên nghiệm và không có đường/chỉ mục/B1/PLACE không học, không ECE; câu trả lời nền vẫn giữ nguyên.
2. **Mô hình:** rho=1, tám hệ số không âm; thêm ràng buộc hệ số tên dự án ≤ tên thường theo 73 mục 3. Newton chiếu, tối đa 100 vòng, chuẩn gradient chiếu <1e-6 (từ chối chạy nếu kết thúc >1e-4). Dòng huấn luyện cần |C|≥2, có bằng chứng và đáp án thuộc C. Mọi tập ứng viên giữ nguyên thứ tự dump; hòa xác suất dùng thứ tự này, không dùng nhãn.
3. **Fold:** cụm = mã phường mới, không thêm tiền tố bộ. Chia ngoài 5 fold bằng cluster_folds seed 20261110 trên toàn bộ chính. Trong mỗi fold ngoài, chia lại cụm của phần huấn luyện thành 4 fold cùng seed. Mỗi mô hình học trên ba fold trong; logit ngoài fold trong chọn T trong {0,5;0,6;…;3,0} bằng NLL (hòa chọn T nhỏ). Logit fold ngoài là trung bình của bốn mô hình, sau đó chia T rồi softmax; không fit lại toàn bộ phần huấn luyện. Nhãn fold ngoài không được đọc bởi hàm fit/chọn T/chọn ngưỡng. Nhãn được phép dùng trong answers để học/chọn trên fold trong; artifact gọi answers_oof.json, không gọi là suy luận không nhãn.
4. **Ngưỡng và LAC:** t_d trong {0;0,50;0,52;…;0,98}; t=0 là phương án giữ nguyên. p_top là max softmax của logit, đúng nghĩa mục A1; không dùng xác suất của đáp án nền để thay p_top. Câu đơn nền được giữ nguyên khóa dù argmax logit khác; báo số bất đồng. Với mỗi t, chọn λ riêng theo ba tầng 73a (có đường+đo được hình học / có đường không đo được / không đường), trong {0,02;0,04;…;0,30}. Chọn λ lớn nhất có tập hạ cấp hợp lệ và chứa đáp án ≥0,96 trên dự báo ngoài fold trong (biên 0,01 của 73a, chặt hơn ràng buộc 0,95). Sau đó chọn t tối đa U của câu đơn nền còn lại; hòa chọn t nhỏ nhất. Không có λ đạt ở một tầng thì giữ câu đơn của tầng đó. Tất cả lựa chọn chỉ dùng phần huấn luyện của fold ngoài.
5. **Trường hợp LAC không hợp lệ:** lấy {k:p_k≥λ}, ép ít nhất hai ứng viên cao nhất; chỉ phát khi 2≤|S|≤min(3,|C|−1) như 73a mục 5.1. Nếu |C|=2, tập quá lớn hoặc không có λ đạt thì giữ câu đơn cũ, ghi lý do; không từ chối hoặc phát tập toàn bộ C để cứu độ phủ. Đây là ngoại lệ vận hành cho câu “p_top<t_d thì đổi thành tập” khi không tồn tại tập hợp lệ; báo số giữ lại. Chỉ đổi đơn thành tập; không đổi tập/từ chối nền, không tạo đơn mới.
6. **Hiệu chỉnh và tiêu chí 5:** ECE L1 với năm nhóm cùng số dòng, stable sort theo p_top; sự kiện đúng là argmax logit trùng đáp án, chỉ trên dòng có bằng chứng và |C|≥2. “Trừ thiên lệch” được cụ thể hóa bằng bootstrap cụm plug-in: bias=mean(ECE*)−ECE, ECE_bc=max(0,ECE−bias); mỗi lần bootstrap chia lại năm nhóm. Đây là ước lượng sửa thiên lệch xấp xỉ, không khẳng định bất thiên lệch hữu hạn mẫu. CI percentile của max(0,ECE*−bias), cùng B=10.000, seed 20261014. Lưu cả ECE thô, bias, ECE_bc và nhóm. M0 học độ chính xác theo loại câu trả lời luật (nguồn câu đơn × tầng; tập; từ chối), chỉ từ phần fit của từng fold trong, thiếu nhóm dùng tỷ lệ đúng chung; ngoài fold lấy trung bình bốn xác suất. Khóa M0: đơn nền, nếu không thì ứng viên tỷ lệ độ dài cao nhất, rồi phường chính, rồi thứ tự dump. Tiêu chí 5 gồm ba vế 73 c′: ECE_bc≤0,05, ECE_bc≤M0 và không nhóm câu đơn giữ lại nào quá tự tin >0,03. Vế cuối dùng xác suất của chính khóa câu đơn được phát, chia năm nhóm riêng trên câu đơn giữ lại; báo riêng với p_top vì hai khóa có thể khác nhau.
7. **Kết luận:** C1: Δ lỗi≤−6 và lỗi bớt trải ≥5 cụm; C2: ΔU>0; C3: có tập hạ cấp và hit≥0,95; C4: Δ thông tin≥0; C5 như trên. Không tập hạ cấp không coi C3 là PASS. Kết luận chính theo gộp, báo đủ năm tiêu chí từng bộ. CI cụm mã phường mới B=10.000 seed 20261014 cho Δ lỗi/tổng dòng, ΔU/tổng dòng, Δ thông tin/tổng dòng, hit tập và ECE. CI suy biến giữ trạng thái, không suy diễn thành bằng chứng chắc chắn.
8. **Bỏ nguồn chỉ mô tả:** giữ TB729, A15, A19+A24 hoặc C1 lần lượt; xóa cả cụm phường mới có mặt trong nhóm giữ khỏi phần huấn luyện, kể cả dòng ở nguồn khác. Học/chọn bằng 4 fold trong trên phần còn lại; lưu quyết định + SHA trước chấm. Báo rủi ro đơn và hit tập; không dùng kiểm tra này chọn mô hình/ngưỡng hoặc cứu kết luận. Lưu fold, trọng số, T, t, λ và cụm train/validation/test tại data/interim để kiểm rò rỉ; không đưa nhãn vào artifact quyết định. Script score kiểm SHA nguồn, mã, gate, cache, quyết định và receipt fold trước khi nối nhãn chấm tổng hợp.
9. **Ba dòng không tra được phường mới trong văn bản:** kiểm gate lần đầu dừng trước khi ghi cache/receipt vì TB729 có 3 dòng bộ chính |C|=0 và code rỗng. Trường cluster của ba dòng là mã phường mới 5 chữ số từ metadata văn bản nguồn (script 95, reference_ward_code), không phải đáp án phường cũ. Dùng code khi có; chỉ với |C|=0 và code rỗng mới dùng cluster 5 chữ số có sẵn; trường hợp khác dừng. Ba dòng vẫn được tính trong tổng 188 và giữ từ chối nền, không học/hiệu chỉnh. Log lần dừng được giữ riêng; chưa có answers hoặc score. Không thêm nguồn hoặc suy đoán mã mới.
10. **x5 của C1:** lần gate tiếp theo phát hiện dump C1 đã kiểm PRIMARY nhưng không lưu default_key. Không sửa/dựng lại dump. Trong projection không nhãn, khi thiếu trường này, lấy choose_default(cands, "main").key của luật DEFAULT-MAIN hiện hữu (xếp theo hình thức sáp nhập rồi dòng nguồn); nếu lookup_reason có lỗi hoặc không ứng viên thì None. Giữ nguyên trường có sẵn ở bốn dump cũ. Ghi số dựng lại vào gate. Lần dừng này cũng chưa tạo cache/gate/answers/score; giữ log riêng.
