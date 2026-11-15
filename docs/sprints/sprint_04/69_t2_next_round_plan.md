# 69. Kế hoạch vòng sau cho T2 chiều mới → cũ (sau A24)

**Ngày:** 12/11/2026. **Tính chất:** kế hoạch, **chờ chủ dự án duyệt**. Chưa chạy thực nghiệm nào của vòng này, kể cả cổng đếm.

**Phạm vi:** chỉ chiều mới → cũ (địa chỉ hệ mới → phường/xã cũ trước 01/07/2025). P-NEW-4 của [67](67_t2_technique_review_vietnamese_fit.md) và N6 của [67b](67b_t2_technique_review_vietnamese_fit_independent.md) là chiều cũ → mới, không thuộc kế hoạch này.

**Mức kiểm:** [R-xx] = số của báo cáo xx; ĐÃ KIỂM = điều phối đã mở mã hoặc báo cáo gốc ngày 12/11; SUY LUẬN = ước lượng chưa đo.

## 1. Điểm xuất phát

- **Hệ đã chấm ngoài:** PRIMARY (VOTE-AXIS + B1-BLOCK + vị trí X1 + tập X3b, đa giác v6) đạt C1–C5 trên A24: 292 / 264 / 28, độ chính xác 0,904 [0,869; 0,936]; tập ≥ 2 phường 175/181; độ phủ thông tin 0,569 [R-66].
- **Lỗi đơn còn lại theo lớp (A24):** STREET 23/263, PLACE 3/20, B1-BLOCK 2/9 [R-66].
- **Không còn tập kiểm tra sạch.** TB729, A15, A19, A24 đều đã dùng. Mọi kết luận mới của vòng này cần một tập kiểm tra ngoài mới.
- **Nút thắt (đã có số):**
  - đường qua nhiều phường cũ, thiếu điểm neo số nhà: 90/91 dòng `MULTI` của A19 có số nhà, chỉ 15/91 có ≥ 2 điểm cùng chẵn/lẻ [R-60];
  - địa chỉ không có tên đường: 25% A19, 53% TB729 [R-60, R-46]; 235 dòng tập gộp không khớp đối tượng có tên nào [R-62];
  - đa giác GADM lệch mốc, cùng tên khác lãnh thổ: 7/8 lỗi mới của X6 ở đa giác khớp tên [R-63];
  - tên dự án trùng tên phường: mọi lỗi B1 là tên dự án [R-59].
- **Kết quả âm không làm lại:** ngưỡng/margin (A7), kết hợp phiếu (A12), trục HN (A13), chẵn/lẻ → bên đường (P2 của A16), chặn chỉ mục (X2), cờ AT_RISK dạng lọc (v6s) [R-41, 44, 45, 52, 62, 64].

## 2. Đối chiếu bài 67 và 67b (chỉ phần mới → cũ)

### 2.1 Trùng hướng

| Hướng | 67 | 67b | Khác biệt chính |
|---|---|---|---|
| Mốc số nhà từ ngõ/hẻm và số xuyệt (TT 08/2024/TT-BXD) | P-NEW-1 | N2 | 67: kích hoạt khi N ≥ 15 hoặc N nằm trong khoảng số nhà OSM, rồi đưa vào HN-AXIS (nội suy). 67b: luật **kẹp giữa** hai mốc cùng chẵn/lẻ, không nội suy, có cổng ≥ 40 dòng. |
| Bảng dòng dõi theo nghị quyết | P-NEW-2 | N3 | 67 thêm **2a**: dùng đa giác GADM "mồ côi" làm vùng bất định (chỉ hạ câu đơn thành tập khi đường rơi vào vùng đó), không cần phép. 67b: dùng bảng để kiểm định 963 đa giác khớp tên, cần phép. |
| Điểm rủi ro hiệu chỉnh + tập conformal | P-NEW-5 | N1 | 67: ≤ 4 trọng số không âm trên log tỷ lệ độ dài, log mật độ điểm, HN/ngõ, B1/PLACE. 67b: logistic/đẳng trương trên tín hiệu đã có (chỉ mục không hình học, nguồn đa giác, AT_RISK, dấu hiệu dự án). |
| Chuẩn hoá tiếng Việt | P-NEW-6 | N7 | 67: duy nhất trong phường mới, tên đường ngày lễ ("3/2"), Damerau ≤ 1. 67b: tầng K0–K3, bỏ dấu chỉ trong tập đóng. |
| Đối tượng mờ và tên dự án | P-NEW-3 (một phần) | N8 | 67 thêm đào POI OSM (trường, chợ, nhà văn hoá) và mẫu "thôn/ấp <tên>". 67b: tập {phường cùng tên + phường giáp}. |

### 2.2 Chỉ có ở 67b

- N4: mô hình T0 của đề tài làm bộ tách địa chỉ cho T2.
- N5: độ bền với nhiễu tiếng Việt và thước đo bổ sung (lượng mơ hồ loại được `g`, giá trị gia tăng so với DEFAULT-MAIN, macro theo tầng).
- Tập kiểm tra ngoài có địa chỉ nông thôn; bảng điểm yếu đánh giá E1–E10.

### 2.3 Đã kiểm và chỗ sai

**Khẳng định đúng (ĐÃ KIỂM):**
- Bộ tách đặt `house = ""` cho mọi địa chỉ ngõ (`KIND_LANE`), nên số ngõ bị bỏ: `src/evaluation/t2_external_tb729.py` (`parse_new`), `src/evaluation/t2_external_bank.py` (`parse_address`).
- X1 bỏ tên trần < 4 ký tự hoặc toàn số (`PLACE_MIN_CHARS = 4`, `usable_place_name` trong `src/evaluation/t2_a21_dev.py`), nên "Thôn 1" không khớp được.
- Danh mục tên đường 69.828 tên, trong đó 64.791 tên `highway` [R-54]. 67 và 67b dùng hai số khác nhau nhưng đều đúng.
- 37 phiếu HN đúng cả 37; 228 dòng bị chặn vì quá ít điểm [R-44].

**Sai hoặc không có nguồn trong 67:**
- "7/8 lỗi mới ở Hải Phòng, Nam Định, Nghệ An, Bắc Ninh, Quảng Nam": **sai**. Báo cáo 63 ghi Quận 8 TP.HCM (2), Quy Nhơn, Hoa Lư, Cầu Giấy, Vũng Tàu, Trà Vinh, Đông Hà [R-63].
- "554 khoá cũ chưa khớp GADM, 152 trùng tên trong tỉnh": không có trong báo cáo 63, 64 hay tracker. Chỉ 733 = 10.035 − 9.302 là kiểm được [R-64].
- "Thôn, tổ dân phố được giữ nguyên khi sáp nhập": **trái** với [R-47, R7] (89.574 thôn/tổ dân phố, 34/34 tỉnh đã có phương án sắp xếp thôn).
- Tóm tắt 67 ghi lineage toàn quốc "không cần tải dữ liệu ngoài", nhưng mục 7 của chính 67 ghi P-NEW-2b cần phép.
- Chi phí "khoảng 2 giờ" cho P-NEW-1 và P-NEW-5 là lạc quan; 67b ước 2–3 ngày. Kế hoạch này dùng ước lượng của 67b.
- **Tiêu chí P-NEW-5 không thể đạt về cấu trúc:** "bớt 5 lỗi, p < 0,05 đổi dấu theo cụm". Nếu 5 lỗi nằm ở ≤ 5 cụm thì p nhỏ nhất là 0,0625 [R-54]. Kế hoạch này không dùng p đổi dấu cho số lỗi nhỏ (mục 4).
- "VOTE-AXIS m = 1 gây phần lớn 30 lỗi của v6": SUY LUẬN, chưa đếm.

**Lưu ý chung:** mọi ước lượng tác động trong 67 và 67b là SUY LUẬN. Trên A24, chỉ STREET có đủ lỗi (23) để một hướng có thể đo được mức giảm.

## 3. Thứ tự gói

| Thứ tự | Gói | Hướng nguồn | Cần phép | Chi phí | Vai và mô hình |
|---|---|---|---|---|---|
| B0 | Gộp A24 vào tập phát triển; thêm thước đo bổ sung | N5 (phần thước đo) | Không | 1 ngày | Sonnet high: dump A24 theo định dạng A21/A23, tái lập số A24 từ dump. **Codex**: hàm thước đo thuần (`g`, bảng 2×2 so DEFAULT-MAIN, macro theo tầng) + test trên dữ liệu tổng hợp. |
| B1 | Cổng đếm mốc ngõ/hẻm và số xuyệt | N2 / P-NEW-1 | Không (đọc toàn văn Điều 7 TT 08/2024/TT-BXD: một trang văn bản, không tải dữ liệu; xin xác nhận) | 0,5 ngày | Sonnet high (đếm trên địa chỉ thật và way OSM). |
| B2 | Điểm rủi ro hiệu chỉnh + tập conformal theo cụm | N1 + P-NEW-5 | Không | 2–3 ngày | **Thiết kế** (hỏi chủ dự án trước): Opus high và Gemini Pro (gemini-4-argon-high) viết hai báo cáo độc lập từ cùng một đề bài, phản biện chéo một vòng, điều phối tổng hợp. **Codex**: hiệu chỉnh logistic có ràng buộc dấu / đẳng trương bằng `numpy`, tập conformal theo cụm, test tổng hợp. Sonnet high: trích đặc trưng từ dump, chạy ngoài fold. |
| B3 | Mốc ngõ/hẻm, luật kẹp giữa | N2 | Không | 2–3 ngày | Chỉ khi B1 qua cổng. **Codex**: hàm tách số ngõ/xuyệt và luật kẹp giữa, test tổng hợp. Sonnet high: dựng mốc từ OSM, đánh giá. |
| B4 | Tập cho tên dự án và đối tượng mờ; vùng mồ côi GADM | N8 + P-NEW-3 (phần X1) + P-NEW-2a | Không | 1,5 ngày | Sonnet high. Mỗi phần có cổng đếm riêng. |
| B5 | Độ bền với nhiễu + chuẩn hoá dùng chung | N5 + N7 + P-NEW-6 | Không | 2–3 ngày | **Codex**: module chuẩn hoá (tầng K0–K3, ngày lễ, i/y, hợp nhất hai bảng dấu thanh) + test tái lập. Sonnet high: sinh biến thể nhiễu trên địa chỉ thật, chạy hệ đóng băng. |
| C1 | Tập kiểm tra ngoài mới (có địa chỉ nông thôn) | 67b mục 5 N9; [R-51] E-Gov2 | **Có** | 2–3 ngày + kiểm mù | Sonnet high chép/tách; chủ dự án kiểm mù. Thu thập chạy song song với B0–B5. |
| C2 | Bảng dòng dõi nghị quyết các tỉnh còn lại | N3 / P-NEW-2b | **Có** | 0,5–1 ngày mỗi tỉnh | Sonnet high chép; người kiểm bảng. Ưu tiên Huế, Đồng Tháp, Ninh Bình, Tây Ninh, Hải Phòng, Đà Nẵng [R-60, R-64]. |
| — | Kiểm tra cuối một lần trên C1 | — | Theo C1 | 1 ngày | Sonnet high chấm; Opus medium review. |

**Thứ tự đề xuất:** B0 → B1 → B2 (song song B1 nếu khác checkout) → B3 nếu B1 qua → B4 → B5 → đóng băng một hệ → kiểm tra cuối trên C1. C1 và C2 bắt đầu ngay khi có phép.

**Không đưa vào vòng này:**
- N4 (T0 làm bộ tách): cần checkpoint T0 ở checkout chính, worktree không có [R-53]. Giữ cho đồ án tốt nghiệp hoặc vòng sau.
- Danh mục thôn → xã cũ ngoài OSM, Overture `places` (X8), đa giác phường mới `wards-gis` (X7): cần phép; chỉ xét lại nếu B1 hoặc B4 trượt cổng.
- Mọi biến thể ngưỡng hoặc luật bỏ phiếu trên cùng bằng chứng.

**Tách vai theo luật mục 1 của prompt điều phối:**
- Phần giao Codex chỉ gồm hàm thuần và test trên dữ liệu tổng hợp (tên tổng hợp, không địa chỉ thật, không đa giác GADM, không đáp án). Codex không đọc `data/raw`, `data/interim`, gold.
- Mọi bước đọc địa chỉ thật, dump, đa giác hoặc đáp án giao Sonnet high.
- Reviewer Opus medium soát mỗi gói. Gemini Pro chỉ soát mã và tài liệu đã commit.
- Mỗi checkout chỉ một phiên ghi. B1 và B2 chạy song song chỉ khi ở hai worktree.

## 4. Cổng khả thi và tiêu chí khai báo trước

**Quy ước chung cho mọi gói:**
- Chọn tham số ngoài fold, K = 5 theo cụm (mã phường mới), trên **tập phát triển gộp mới** TB729 + A15 + A19 + A24 (1.055 + 875 = 1.930 dòng bộ chính; số cụm đếm lại ở B0 vì có thể trùng mã phường giữa các bộ).
- Hệ đối chiếu: PRIMARY đóng băng của A24, chạy lại ngoài fold trên tập gộp mới.
- **Không dùng p đổi dấu cho Δ lỗi nhỏ.** Với Δ lỗi, khai báo ngưỡng số đếm và yêu cầu hiệu ứng trải trên ≥ 5 cụm. Với Δ câu đúng hoặc Δ dòng có thông tin, giữ kiểm định đổi dấu theo cụm, p < 0,05.
- Báo theo bộ (TB729, A15, A19, A24) và theo tầng có đường / không đường bên cạnh số gộp.
- Mọi gói là chẩn đoán trên tập phát triển. Kết luận cuối chỉ trên C1.

| Gói | Cổng đếm không nhãn (chạy trước khi đọc đáp án) | Tiêu chí khai báo trước (tập phát triển gộp, ngoài fold) |
|---|---|---|
| B0 | Tái lập: số PRIMARY trên A24 từ dump trùng báo cáo 66 (292 / 264 / 28; 181 / 175; 25 / 23) | Chỉ mô tả. Thước đo mới báo cạnh thước đo cũ. |
| B1 | Đọc toàn văn Điều 7 TT 08/2024/TT-BXD trước. Trên các dòng đang nhận tập hoặc từ chối mà có tên đường: đếm dòng có số ngõ/xuyệt **và** có ≥ 1 mốc mỗi phía cùng chẵn/lẻ trên cùng đường (mốc = way OSM tên "Ngõ/Hẻm/Kiệt N <đường>" ≤ 30/06/2025, hoặc điểm `addr:housenumber`). **Dừng nếu < 40 dòng.** | — |
| B2 | Không cần cổng; kiểm trước có đủ ≥ 3 tín hiệu khác nhau trên ≥ 80% dòng có ứng viên. | (a) Ở rủi ro ≤ 0,10: câu đúng đơn ≥ PRIMARY + 15, p < 0,05; (b) tập chứa đáp án ≥ 0,95, cỡ trung bình không lớn hơn PRIMARY; (c) sai số hiệu chỉnh theo 5 nhóm xác suất ≤ 0,05; (d) không bộ nào trong bốn bộ giảm độ phủ thông tin quá 0,02. |
| B3 | Như B1 (qua cổng). | Trên các dòng qua cổng: ≥ 20 câu đơn đúng mới, độ chính xác ≥ 0,90; không đổi câu trả lời đơn đã có; lỗi mới trải ≤ 3 hoặc có ở ≥ 5 cụm thì báo riêng. |
| B4 | Tên dự án: đếm câu B1 bị B1-BLOCK chặn mà phường cùng tên có đa giác v6 và có phường giáp trong cùng phường mới (tập ≤ 3). Đối tượng mờ: đếm câu PLACE từ `quarter`, `suburb`, `landuse=residential`. Vùng mồ côi: đếm câu đơn có đường rơi vào đa giác GADM không khớp khoá 2025. **Dừng phần nào có < 15 dòng.** | Tập mới chứa đáp án ≥ 0,95; lỗi đơn giảm ≥ 3 mà câu đúng đơn giảm ≤ 3. |
| B5 | Tái lập 100% số PRIMARY trên đầu vào sạch sau khi thay module chuẩn hoá. | Mô tả: độ phủ thông tin và độ chính xác dưới từng loại nhiễu (bỏ dấu, viết tắt P./Q./TP/Đ., bỏ phẩy, hạ chữ, thiếu trường). Ngưỡng cảnh báo: độ phủ giảm > 0,10 khi bỏ dấu. Với module mới: giảm ≤ 0,03 khi bỏ dấu. |

## 5. Tập chọn tham số và tập kiểm tra ngoài mới

**Tập chọn tham số:** TB729 + A15 + A19 + A24, ngoài fold theo cụm. Sau A24, tập phát triển có 1.930 dòng bộ chính nhưng vẫn lệch đô thị (TP.HCM và Hà Nội chiếm 36% A24 [R-66]).

**Tập kiểm tra ngoài mới (C1), đề xuất khai báo trước khi thu:**
- **Nguồn ưu tiên:** thông báo đổi địa chỉ trụ sở UBND xã/cơ quan cấp xã ở ≥ 3 tỉnh ngoài Hà Nội và TP.HCM (E-Gov2 của [R-51]), có địa chỉ thôn/ấp. Phương án hai: phụ lục đổi địa chỉ chi nhánh của một ngân hàng khác (E-Bank2), chọn ngân hàng có mạng lưới nông thôn.
- **Cỡ mẫu:** đủ để PRIMARY có ≥ 150 câu đơn. Theo tỷ lệ A24 (292 câu đơn / 875 dòng) cần khoảng ≥ 450 dòng bộ chính; tầng nông thôn có ít câu đơn hơn nên cần nhiều dòng hơn (SUY LUẬN).
- **Khai báo trước tầng "không đường"** và báo riêng; tiêu chí C1–C5 giữ như A24, thêm độ phủ thông tin của tầng không đường (mô tả).
- **Kiểm mù:** tick từng dòng như A15, A19 (A24 chỉ được xác nhận sơ bộ, báo cáo 66 mục 8).
- **Một lần chấm cho cả vòng:** đóng băng một hệ PRIMARY-v2 (gộp các gói đạt) cùng PRIMARY của A24 làm đối chiếu, chấm một lần. Không chấm riêng từng gói trên C1.

## 6. Việc cần chủ dự án quyết

1. Duyệt thứ tự gói B0–B5 và tiêu chí ở mục 4.
2. Cho phép thu tập kiểm tra ngoài mới C1 (chọn E-Gov2, E-Bank2 hay cả hai; tỉnh nào).
3. Cho phép mở rộng phép X6 sang nghị quyết các tỉnh còn lại (C2), và đối chiếu Công báo cho bảng X6 hiện có.
4. Xác nhận đọc toàn văn Điều 7 Thông tư 08/2024/TT-BXD (một trang văn bản pháp luật, không tải dữ liệu) cho cổng B1.
5. Có mở vòng nghiên cứu kép (Opus high + Gemini Pro, phản biện chéo) để thiết kế B2 (điểm rủi ro hiệu chỉnh + tập conformal theo cụm) không.

## 7. Nguồn

- Báo cáo trong repo: 44, 46, 47, 51, 53, 54, 59, 60, 62, 63, 64, 65, 66; tracker `tracker/t2_tracker.json`.
- Bài rà soát: [67](67_t2_technique_review_vietnamese_fit.md), [67b](67b_t2_technique_review_vietnamese_fit_independent.md).
- Mã đã mở ngày 12/11: `src/evaluation/t2_external_tb729.py`, `src/evaluation/t2_external_bank.py`, `src/evaluation/t2_a21_dev.py`, `src/evaluation/t2_transfer_posthoc.py` (`cluster_sign_flip`), `scripts/110_run_t2_a24_final_reserve.py`.
- Keyword: selective classification, risk–coverage; conformal prediction sets, clustered conformal; house number interpolation, address point geocoding; geographic crosswalk, areal interpolation; temporal gazetteer, polygon lineage; toponym disambiguation; Vietnamese address normalization, tone mark placement; nghị quyết sắp xếp đơn vị hành chính cấp xã ("nhập toàn bộ" và "điều chỉnh một phần"); Thông tư 08/2024/TT-BXD; cluster bootstrap, few-clusters inference, pre-registration.

## Phụ lục A (15/11/2026). Hướng N10: dùng các cặp đã kiểm của tập phát triển làm điểm neo

**Căn cứ:** quyết định 21 của [24](24_owner_decisions_20261015.md), mục (4). **Tính chất:** đặc tả, chưa chạy. Mọi ước lượng là SUY LUẬN.

**Ý tưởng.** Mỗi dòng của tập phát triển gộp (TB729 + A15 + A19 + A24, khoảng 1.930 dòng bộ chính sau B0) là một cặp (địa chỉ mới, phường cũ) có đáp án người kiểm (41/41, 152/152, 266/266, 600/600 [R-46, R-49, R-58, R-66]). Hai cách dùng:
- **N10a, điểm neo số nhà:** (phường mới, đường, số nhà) → phường cũ. Bổ sung cho 26.962 điểm địa chỉ OSM trước 30/06/2025 [R-60]. Dùng theo luật kẹp giữa của B3: hai điểm neo cùng chẵn/lẻ hai phía cùng một phường cũ thì trả phường đó.
- **N10b, thôn/tổ → xã cũ:** tên thôn, ấp, tổ dân phố đọc được trong địa chỉ mới, kèm phường cũ đã kiểm → bảng tra cho dòng không có tên đường. Nhắm nhóm lớn nhất còn lại: không có tên đường 25% A19, 53% TB729 [R-60, R-46].

**Khác gì các hướng trước.** Chỉ mục OSM (A2), điểm láng giềng POINT (A12) và HN (A13) chỉ dùng điểm OSM. Chưa báo cáo nào dùng đáp án đã kiểm của tập phát triển làm nguồn bằng chứng cho dòng khác (đã tìm chuỗi trong báo cáo 43–69, 15/11).

**Rủi ro đánh giá (quan trọng).**
- Điểm neo cùng đường nằm cùng phường mới, tức cùng cụm. Chia fold theo cụm sẽ loại đúng các điểm neo hữu ích, nên lợi ích trên tập phát triển gần 0 theo cấu trúc.
- Chia theo dòng (bỏ chính dòng và mọi dòng cùng địa điểm, luật `SAME_SITE` của A15) thì đo được, nhưng lạc quan. Chỉ báo mô tả.
- Kết luận chỉ trên tập kiểm tra ngoài mới C1, với toàn bộ tập phát triển làm kho điểm neo. Tập phát triển lệch đô thị (TP.HCM và Hà Nội 36% A24 [R-66]); nếu C1 ở nông thôn, độ trùng đường/thôn có thể rất thấp. Dự báo: tác động nhỏ trên C1 trừ khi C1 cùng tỉnh với tập phát triển (SUY LUẬN).
- Đáp án là phường cũ theo văn bản ngân hàng/thành phố; một số có thể là đích mặc định do người viết tự ánh xạ [R-47].

**Cổng đếm (trước mọi hiện thực).** Lấy từ chẩn đoán A24 (script 113, báo cáo 72) và tập gộp:
- N10a: số dòng nhận tập hoặc từ chối mà có ≥ 1 điểm neo khác dòng, khác địa điểm, cùng phường mới và cùng đường, mỗi phía cùng chẵn/lẻ. **Dừng nếu < 30 dòng.**
- N10b: số dòng không có tên đường có tên thôn/ấp đọc được và tên đó có ở dòng khác (cùng tỉnh) của tập gộp. **Dừng nếu < 30 dòng.**

**Tiêu chí (nếu qua cổng; khai báo trước khi chạy).**
- Trên tập phát triển, chia theo dòng có loại `SAME_SITE`: chỉ mô tả (Δ câu đơn, Δ lỗi, độ chính xác câu mới).
- Trên C1: câu đơn mới từ N10 có độ chính xác ≥ 0,90; không đổi câu trả lời đơn đã có của PRIMARY; báo riêng trong bảng theo lớp.

**Vai.** Codex: hàm thuần (tách tên thôn/ấp từ chuỗi, chỉ mục điểm neo, luật kẹp giữa dùng chung với B3), test tổng hợp. Codex (theo quyết định 20): đếm cổng trên dump. Opus medium: review.

**Thứ tự.** Sau B0 và chẩn đoán A24; chạy cổng cùng lúc với B3 vì dùng chung luật kẹp giữa.
