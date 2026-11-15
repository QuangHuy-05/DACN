# Prompt cho agent: phân tích lại các research T2 và đề xuất hướng cải thiện

> Dán toàn bộ phần dưới đường kẻ cho agent. Đầu ra của agent: `docs/sprints/sprint_04/67_t2_technique_review_vietnamese_fit.md`.

---

Bạn là một phiên phân tích độc lập cho đồ án DACN: chuẩn hoá và phân giải địa chỉ tiếng Việt qua đợt sắp xếp đơn vị hành chính năm 2025.

**Nơi làm việc:**
- Thư mục dự án: `C:\Users\quang\orca\workspaces\DACN\Research_new_to_old` (Windows, có Git Bash và WSL).
- Nếu cần chạy Python của dự án, chạy trong WSL:
  `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && <lệnh>'`
- Đọc `AGENTS.md` trước tiên (quy tắc dự án và tóm tắt từng gói theo ngày ở mục 9).

**Ngôn ngữ báo cáo:** tiếng Việt, câu ngắn, giọng trang trọng. Mỗi số phải có báo cáo nguồn.

## 1. Bối cảnh bài toán

- **T2** là ánh xạ đơn vị hành chính giữa hệ cũ (trước 01/07/2025: tỉnh, quận/huyện, phường/xã) và hệ mới (từ 01/07/2025: tỉnh, phường/xã).
- **Chiều cũ → mới** gần như đã giải: luật tra bảng đạt 0,965, vì 95,3% khoá cũ chỉ có một đích.
- **Chiều mới → cũ** là trọng tâm. Đầu vào là địa chỉ hệ mới ("số nhà, đường, phường/xã mới, tỉnh"); cần tìm phường/xã cũ. Khó vì một phường mới thường gộp 2–6 phường cũ, và có trường hợp chỉ nhận một phần lãnh thổ của phường cũ. Luật mặc định chỉ đúng 0,077 trên Data 07.
- Hệ hiện tại có thể **trả lời một phường**, **trả lời một tập 2–3 phường**, hoặc **từ chối**. Thước đo chính: độ chính xác khi trả lời, tỷ lệ tập chứa đáp án, độ phủ thông tin = (câu trả lời đơn + tập) / số dòng.

Chủ dự án có viết "old to new", nhưng các research đã thực nghiệm chủ yếu là chiều mới → cũ. Hãy phân tích cả hai chiều, dành phần lớn cho mới → cũ.

## 2. Nhiệm vụ

### 2.1. Tổng hợp và phân tích từng kỹ thuật đã dùng

Với **mỗi kỹ thuật**, nêu:
- kết quả đo được (số, tập dữ liệu, báo cáo nguồn);
- điểm mạnh và điểm yếu;
- nguyên nhân chạy tốt hoặc không tốt: do phương pháp, do dữ liệu, hay do cách đánh giá (cỡ mẫu, cụm, tập phát triển dùng lại nhiều lần);
- **điểm mạnh và điểm yếu riêng trên ngôn ngữ và địa chỉ tiếng Việt.**

Danh sách kỹ thuật tối thiểu phải phủ (tra báo cáo để biết chi tiết):

| Nhóm | Kỹ thuật | Báo cáo |
|---|---|---|
| Tra bảng | T2 lookup hai chiều, chuẩn hoá N0/N1/N2, STRICT/DEFAULT/SINGLE-VERSION/STREET, DEFAULT-MAIN | 09–14 |
| Chỉ mục địa chỉ | T2-STREET-REV (chỉ mục đường từ OSM), từ chối; chọn ngưỡng ngoài fold, dải số nhà, margin | 33, 41 |
| Hình học | P1 đa giác phường mới từ OSM, ORACLE; GEOM (hình học đường ∩ đa giác phường cũ GADM 4.1), INDEX+GEOM | 36, 42 |
| Kết hợp lớp | LEN-SHARE / CONSENSUS, VOTE, SCORE, POINT (điểm láng giềng), HN (vị trí số nhà dọc trục) | 44 |
| Trục đường | HN-AXIS, HN-VETO, HN-OVERRIDE | 45 |
| Kiểm tra ngoài | TB729, phụ lục ngân hàng A15, A19; bootstrap cụm, kiểm định đổi dấu | 46, 47, 48, 49, 57, 58 |
| Chẵn/lẻ và tên trong chuỗi | P2 chẵn/lẻ → bên đường; B1 (tên đơn vị cũ còn trong chuỗi) | 52 |
| Sửa pipeline | GADM bỏ loại đơn vị, biến thể tên đường (dấu thanh, viết tắt, số tuyến), luật ngõ | 54 |
| Ưu tiên độ phủ | mục tiêu "nhiều câu trả lời nhất với rủi ro ≤ r", trả lời dạng tập, hợp đa giác phường mới (H2) | 55, 56 |
| Luật dự án | B1-BLOCK, B1-SETTLE (tên khu đô thị, KCN, dự án) | 59 |
| Tập phát triển gộp | X0 chọn lại tham số, X1 lớp vị trí đối tượng có tên OSM, X2 chặn chỉ mục thiếu hình học, X3 thu nhỏ tập, X4 xếp hạng trong tập, X5 đa giác phần bù | 60, 61, 62 |
| Đa giác cũ mốc 2025 | X6: chuẩn hoá tên (lặp loại đơn vị, dấu thanh, qui/quy, bí danh tỉnh, hậu tố huyện, tên kép, hậu tố số), ghép theo nghị quyết UBTVQH, loại đơn vị điều chỉnh một phần, cờ AT_RISK (v6s) | 63, 64 |
| Kiểm tra cuối | khai báo A24 | 65 |

Nếu tìm thấy kỹ thuật khác trong báo cáo hoặc mã, thêm vào.

### 2.2. Đánh giá độ phù hợp

Đánh giá từng kỹ thuật theo hai trục.

**(a) Đặc thù tiếng Việt và địa chỉ Việt Nam**, ví dụ:
- dấu thanh và biến thể vị trí dấu ("Hoà"/"Hòa"), "qui"/"quy", địa chỉ bỏ dấu;
- viết tắt ("P.", "Q.", "TP", "TX", "H."), "Phường 5" so với "P5" hay "Phường 05";
- tên trùng: nhiều phường cùng tên trong một tỉnh, tên phường trùng tên đường hoặc tên dự án;
- đường số ("Đường số 2"), quốc lộ, tỉnh lộ, đổi tên đường;
- ngõ, ngách, hẻm, kiệt; số nhà dạng "12/3A", "Km 5", "lô", "ki ốt";
- đơn vị dưới xã: thôn, ấp, khóm, bản, tổ dân phố, khu phố;
- địa chỉ nông thôn không có tên đường;
- thứ tự thành phần, thiếu trường, nhiễu OCR.

**(b) Quy định sắp xếp đơn vị hành chính:**
- đợt 2025: bỏ cấp huyện từ 01/07/2025, chính quyền hai cấp, còn 34 tỉnh, khoảng 10.035 xã cũ thành khoảng 3.321 xã mới;
- các kiểu biến đổi: nhập toàn bộ, tách một phần, M-N;
- phường mới có thể chỉ nhận một phần lãnh thổ của phường cũ;
- chưa có bản đồ ranh giới số chính thức;
- các đợt sắp xếp trước (2019–2021, 2023–2025 theo nghị quyết UBTVQH) làm đa giác GADM 4.1 lệch mốc so với danh sách phường cũ năm 2025.

Chỉ ra kỹ thuật nào **ngầm giả định sai** về ngôn ngữ hoặc quy định. Ví dụ: coi cùng tên là cùng lãnh thổ; coi GADM là đúng mốc 2025; coi tên dự án là tên phường; coi đường chỉ nằm trong một phường.

### 2.3. Đề xuất hướng đi khác hoặc tinh chỉnh

Với mỗi hướng, ghi:
- ý tưởng và cơ sở (bài báo, công cụ, văn bản pháp lý; có đường dẫn);
- dữ liệu cần: **đã có trong repo** hay **cần xin phép tải**;
- chi phí ước lượng;
- rủi ro;
- tiêu chí đạt, khai báo trước khi chạy;
- mức ưu tiên.

Gợi ý chủ đề để cân nhắc (không bắt buộc): crosswalk có trọng số và areal interpolation (dasymetric, target-density weighting theo building hoặc POI), dự đoán dạng tập có bảo đảm (conformal prediction, selective classification), toponym resolution, chuẩn hoá và tách địa chỉ tiếng Việt bằng mô hình ngôn ngữ, đối sánh mờ có xét dấu thanh, nguồn ranh giới khác (Overture, dữ liệu mở của địa phương), bảng nghị quyết đầy đủ, khai thác chẵn/lẻ và dải số nhà, bằng chứng từ văn bản thông báo đổi địa chỉ.

### 2.4. Keyword và hướng cải thiện

- **Bảng keyword research**, nhóm theo chủ đề, có cả tiếng Anh và tiếng Việt. Chủ đề gợi ý: geocoding và address matching; areal interpolation và crosswalk; toponym resolution; Vietnamese NLP và chuẩn hoá địa chỉ; selective prediction và conformal; dữ liệu mở hành chính Việt Nam; văn bản pháp lý về sắp xếp đơn vị hành chính.
- **Danh sách hướng cải thiện kết quả**, xếp theo ưu tiên. Mỗi hướng ghi tác động kỳ vọng lên độ phủ thông tin và độ chính xác, chi phí, và có cần phép hay không.

## 3. Nguồn cần đọc

- `AGENTS.md`, `docs/sprints/sprint_04/README.md` (mục lục).
- Các báo cáo T2 ở `docs/sprints/sprint_04/` theo bảng ở mục 2.1, cùng `43`, `47`, `50`, `51`, `53`, `55`, `60` (các bài research và tổng hợp trước đây). Đề xuất mới phải nói rõ khác gì so với các đề xuất đã có trong những báo cáo này.
- Bảng số: `docs/sprints/sprint_04/tracker/t2_tracker.json`.
- Mã, khi cần hiểu kỹ thuật: `src/evaluation/t2_*.py`, `src/evaluation/t2_lookup.py`, `src/utils/text_normalize.py`, `scripts/86`–`110`.
- Chỉ dùng số đã có trong báo cáo hoặc tracker. Nếu các nguồn lệch nhau, ghi rõ và ưu tiên báo cáo gốc.
- Được dùng tìm kiếm web để đọc tài liệu làm căn cứ, kèm đường dẫn. Ghi rõ đâu là **sự kiện có nguồn**, đâu là **SUY LUẬN** của bạn.

## 4. Ràng buộc bắt buộc

- **Chỉ đọc.** Không sửa mã, test, dữ liệu, tracker hay tài liệu hiện có; chỉ tạo đúng một file đầu ra. Không commit. Không cài thư viện. Không tải dữ liệu, không crawl nguồn mới.
- **Không đụng tập dự trữ A24:** không đọc `data/interim/annotation/sprint04/bank3_reserve_s4_v1/`, không chạy `scripts/110_run_t2_a24_final_reserve.py`. Tập này đang chờ chấm một lần.
- Repo là **PUBLIC**: báo cáo không chứa địa chỉ thật, số điện thoại, toạ độ, hay nội dung chép từ phụ lục ngân hàng hoặc TB729. Chỉ dùng số đếm, tên kỹ thuật, và tên đơn vị hành chính ở mức minh hoạ chung.
- Không mở `data/raw/` ngoài việc liệt kê tên file. Không mở CSV hành chính bằng Excel.

## 5. Đầu ra

Một file duy nhất: `docs/sprints/sprint_04/67_t2_technique_review_vietnamese_fit.md`, cấu trúc:

1. **Tóm tắt** (≤ 10 gạch đầu dòng): kết luận chính, nút thắt lớn nhất, 3 hướng ưu tiên nhất.
2. **Bảng tổng hợp kỹ thuật:** kỹ thuật | gói/báo cáo | kết quả chính | điểm mạnh | điểm yếu | nguyên nhân | phù hợp tiếng Việt | phù hợp quy định 2025 | giữ / tinh chỉnh / bỏ.
3. **Phân tích sâu theo nhóm:** chuẩn hoá và khớp tên tiếng Việt; chỉ mục địa chỉ OSM; hình học đường và đa giác cũ (GADM, X6); lớp vị trí và đối tượng có tên; B1 và luật dự án; trả lời dạng tập và chọn ngưỡng; cách đánh giá.
4. **Đối chiếu với quy định sắp xếp** 2025 và các đợt trước: các giả định sai.
5. **Hướng đi khác và tinh chỉnh đề xuất** (theo mẫu ở mục 2.3).
6. **Keyword research** (bảng theo chủ đề, EN + VI).
7. **Danh sách hướng cải thiện** xếp hạng ưu tiên.
8. **Nguồn tham khảo** (repo và web, có đường dẫn).

Khi xong, trả lời ngắn gồm: đường dẫn file, phần tóm tắt, 10 keyword quan trọng nhất, và 5 hướng cải thiện ưu tiên nhất.
