# 80. Rà soát cấu trúc hệ PRIMARY (A24): điểm yếu và hướng cải thiện (phiên Gemini Argon)

**Ngày:** 16/11/2026. **Vai:** Gemini Argon (chuyên gia nghiên cứu độc lập). **Phạm vi:** chỉ đọc tài liệu đã commit (`3b2d43e`) và tóm tắt điều phối (`[R-77]`, `[R-C1]`). Không chạy lệnh, không mở file ngoài, không bịa số.

**Quy ước trích dẫn:** `[R-xx]` là báo cáo số `xx` trong `docs/sprints/sprint_04/`; `[R-77]` và `[R-C1]` là số liệu điều phối cung cấp trong đề bài; `SUY LUẬN` là ước lượng chưa đo; `CHƯA KIỂM` là tài liệu học thuật chắc chắn tồn tại nhưng phiên này không mở trực tiếp.

---

## 1. Cấu trúc hệ PRIMARY dưới dạng luồng quyết định

Hệ **PRIMARY** (đóng băng tại gói A24) gồm chuỗi `VOTE-AXIS + B1-BLOCK + vị trí X1 + tập X3b` chạy trên đa giác phường cũ `v6` (`X6b`) [R-64, R-65, R-66]. Luồng xử lý một dòng địa chỉ mới $x = (\text{số nhà}, \text{đường}, \text{phường/xã mới } w_{\text{new}}, \text{tỉnh})$ diễn ra tuần tự qua 6 bước:

```
Địa chỉ mới x
  ├─► [Bước 0: Tách trường & Khởi tạo ứng viên C] ──► |C| = 0: TỪ CHỐI
  ├─► [Lớp 1: STREET (VOTE-AXIS)] ──► 1 ứng viên thắng (m=1) ──► ĐƠN (STREET)
  ├─► [Lớp 2: B1-BLOCK] ───────────► Khớp 1 tên cũ, không bị chặn ──► ĐƠN (B1-BLOCK)
  ├─► [Lớp 3: PLACE (X1)] ─────────► Khớp 1 đối tượng OSM trong w_new:
  │                                    ├─ Nằm trọn 1 đa giác cũ ──► ĐƠN (PLACE)
  │                                    └─ Vắt qua k ≥ 2 đa giác cũ ──► Giữ tập PLACE
  ├─► [Lớp 4: TẬP ĐƯỜNG (X3b)] ────► Đường chạm 2..6 đa giác cũ, lọc tỷ lệ độ dài ≥ τ:
  │                                    ├─ Còn ≥ 2 phường ──► TẬP ≥ 2 (SET)
  │                                    └─ Còn đúng 1 phường ──► TẬP 1 PHƯỜNG (SET_SINGLE)
  └─► [Bước 5: Mặc định] ──────────► TỪ CHỐI (ABSTAIN)
```

### Chi tiết từng bước và mã nguồn

1. **Bước 0 — Tách địa chỉ, chuẩn hoá và lấy tập ứng viên (`C`):**
   - **Tách địa chỉ:** dùng `parse_new` trong `src/evaluation/t2_external_tb729.py` hoặc `parse_address` trong `src/evaluation/t2_external_bank.py` [R-65, R-69]. Hàm `house_int` (`src/evaluation/t2_reverse.py`) lấy số nguyên đầu của số nhà; với địa chỉ ngõ (`KIND_LANE`), bộ tách đặt `house = ""` [R-67b, R-69].
   - **Chuẩn hoá khoá hành chính:** dùng `canonical_province`, `canonical_district`, `canonical_ward` trong `src/evaluation/t2_x6_polygons.py` (NFC, hạ chữ, chuẩn hoá dấu thanh `_TONE`, `qui` → `quy`, bỏ số 0 đầu, bỏ loại đơn vị lặp) [R-63, R-67b].
   - **Tập ứng viên:** từ $w_{\text{new}}$ tra bảng ánh xạ chuẩn (10.035 khoá cũ → 3.321 xã mới, 10.597 cạnh nguyên tử) để lấy tập ứng viên phường cũ $C$ [R-67b]. Ở bộ chấm chính A19/A24, dòng chỉ có 1 ứng viên (`SINGLE_CANDIDATE`) hoặc không khớp phường mới (`NO_NEW_WARD`, `NEW_WARD_INCONSISTENT`) bị lọc trước khi chấm [R-66].
   - **Đa giác `v6` và cổng chất lượng:** nạp từ `data/interim/osm/geo_reverse_s4_v6_x6b/`, dựng bởi `scripts/109_run_t2_x6_old_polygons.py --build-v6` (9.302/10.035 khoá cũ có đa giác; đã loại 27 đơn vị `changed_x6_v2.csv` điều chỉnh một phần) [R-64, R-66]. Phường mới chỉ dùng được hình học khi qua cổng chất lượng A8 (`QUALIFIED` hoặc `QUALIFIED_COMPLEMENT`: phủ kín phường mới, không chồng lấn, khớp diện tích; đạt 505/579 phường mới trên A24) [R-63, R-66].

2. **Lớp 1 — `STREET` (`VOTE-AXIS`):**
   - **Điều kiện kích hoạt:** dòng có tên đường; chuẩn hoá qua `street_key` (`src/evaluation/t2_lookup.py`) và mở rộng biến thể qua `street_variants`, `resolve_street` (`src/evaluation/t2_a17_fixes.py`, chỉ nhận khi khớp duy nhất 1 biến thể trong danh mục 64.791 tên `highway` OSM) [R-67b, R-69].
   - **Cơ chế bỏ phiếu:** kết hợp bằng chứng từ (i) chỉ mục điểm địa chỉ OSM (`INDEX` / `T2-STREET-REV`, 26.962 điểm cả nước trước 30/06/2025, có lọc rò rỉ `L2-TB` trong `src/evaluation/leak_guard.py`) [R-60, R-66, R-67b]; (ii) giao cắt hình học đường với đa giác cũ `v6` (`GEOM`, dải đệm 50 m) [R-56, R-67b]; và (iii) điểm/trục số nhà (`POINT`, `HN-AXIS`) [R-44, R-45].
   - **Điều kiện ra câu đơn:** chọn theo tham số đóng băng trên tập phát triển gộp (`m = 1`, mục tiêu H3 tối đa hoá câu trả lời với rủi ro $\le 0,10$) [R-62, R-65]. Nếu có duy nhất 1 ứng viên thắng phiếu → trả **ĐƠN (`STREET`)** (263 dòng trên A24) [R-66].

3. **Lớp 2 — `B1-BLOCK` (`src/evaluation/t2_b1_guard.py`):**
   - **Điều kiện kích hoạt:** dòng chưa có câu đơn từ `STREET` [R-62].
   - **Cơ chế:** dò tên trần của ứng viên $c \in C$ xuất hiện trong chuỗi địa chỉ mới (`B1`), nhưng chặn cứng nếu đi kèm từ khoá dự án, khu đô thị, khu công nghiệp, toà nhà (`B1-BLOCK`, gói A20) [R-59, R-67b].
   - **Điều kiện ra câu đơn:** khớp đúng 1 ứng viên và không bị chặn → trả **ĐƠN (`B1-BLOCK`)** (9 dòng trên A24) [R-66].

4. **Lớp 3 — Vị trí đối tượng có tên `PLACE` (`X1`, `src/evaluation/t2_a21_dev.py`):**
   - **Điều kiện kích hoạt:** dòng chưa có câu đơn sau `STREET` và `B1-BLOCK` [R-62].
   - **Cơ chế:** đối sánh chuỗi địa chỉ với `places.pkl` (20.465 đối tượng OSM mốc $\le$ 30/06/2025: điểm `place=hamlet|village|neighbourhood|quarter|suburb` và vùng `landuse=residential|industrial|commercial`; lọc qua `usable_place_name` với `PLACE_MIN_CHARS = 4`, còn 16.135 đối tượng) [R-60, R-62, R-69]. Yêu cầu khớp đúng 1 đối tượng nằm trong đa giác phường mới $w_{\text{new}}$ và phường mới qua cổng đa giác [R-60, R-62].
   - **Điều kiện ra đơn hoặc tập:**
     - Đối tượng nằm trọn trong 1 đa giác phường cũ $c \in C$ → trả **ĐƠN (`PLACE`)** (20 dòng trên A24) [R-60, R-66].
     - Đối tượng vắt qua $\ge 2$ đa giác cũ trong $C$ → trả **TẬP theo đối tượng có tên** (8 dòng trên A24) [R-60, R-66].

5. **Lớp 4 — Trả lời tập theo đường `X3b` (`src/evaluation/t2_a21_dev.py`, `scripts/110_run_t2_a24_final_reserve.py`):**
   - **Điều kiện kích hoạt:** dòng chưa ra đơn/tập ở lớp 1–3, có hình học đường nằm trong phường mới hợp lệ, và đường chạm từ 2 đến **6 phường cũ** ứng viên (dải 50 m) [R-62].
   - **Cơ chế thu nhỏ tập:** tính tỷ lệ độ dài đoạn đường $r_c$ rơi vào từng đa giác cũ $c$. Giữ các ứng viên có $r_c \ge \tau$, với ngưỡng $\tau$ đóng băng trên tập phát triển gộp sao cho tỷ lệ tập chứa đáp án $\ge 0,95$ (ngoài fold $\tau \in [0,15; 0,20]$) [R-62, R-65]. Sắp thứ tự ứng viên theo $r_c$ giảm dần (`X4`) [R-62].
   - **Điều kiện đầu ra:**
     - Nếu tập sau thu nhỏ có $\ge 2$ phường (và hợp lệ) → trả **TẬP $\ge 2$ phường** (tính vào C2, C3; trên A24 tổng tập $\ge 2$ là 181 dòng) [R-65, R-66].
     - Nếu tập sau thu nhỏ còn đúng 1 phường → trả **TẬP 1 PHƯỜNG (`SET_SINGLE`)** (25 dòng trên A24; tính vào độ phủ thông tin C3, không tính vào C1 hay C2 theo Sửa đổi 1 của báo cáo 65) [R-65, R-66].

6. **Bước 5 — Từ chối (`ABSTAIN`):**
   - Mọi dòng còn lại trả rỗng (377/875 dòng trên A24; 293/670 dòng thô trên C1) [R-66, R-72, R-C1].

---

## 2. Phân rã điểm yếu hiện tại bằng số liệu

Trên bộ chính A24 (875 dòng / 533 cụm), PRIMARY trả 292 câu đơn (264 đúng, 28 sai; độ chính xác $0,904\ [0,869; 0,936]$), 181 tập $\ge 2$ (175 chứa đáp án $= 0,967\ [0,938; 0,990]$), 25 tập 1 phường (23 chứa đáp án $= 0,920$), và từ chối 377 dòng (độ phủ thông tin $0,569$) [R-66, R-72].

### 2.1. Dòng không có thông tin theo nguyên nhân (377/875 dòng A24 = 43,09%) [R-72]

| Nhóm nguyên nhân (`script 113`) | Số dòng A24 (% bộ chính) | Số dòng A19 (536 dòng) | Nguyên nhân gốc | Có cải thiện được không? |
|---|---:|---:|---|---|
| **1. Không có tên đường (`NO_STREET`)** | **203 (23,20%)** | 124 (23,13%) | **Dữ liệu & Kiểu địa chỉ:** Địa chỉ nông thôn/khu dân cư/tòa nhà không dùng đường. Gồm: `SETTLEMENT` 98, `OTHER` 70, `PROJECT_AREA` 19, `BUILDING` 14, `LOT_PARCEL` 2 [R-72]. Trên tập gộp 4 bộ là 442 dòng [R-72]; trên C1 là 189/670 dòng thô [R-C1]. | **Có (một phần vừa):** Cần danh mục thôn/ấp $\rightarrow$ xã cũ ngoài OSM và trích xuất POI/tòa nhà OSM + tách lại nhóm `OTHER` (70 dòng). N10b tự nối trên tập dev đã trượt (29 dòng < 30) [R-72]. |
| **2. Thiếu đa giác phường cũ (`WARD_INCOMPLETE`)** | **50 (5,71%)** | 26 (4,85%) | **Dữ liệu:** 43/579 phường mới của A24 bị chặn vì thiếu đa giác cũ (2.208/2.349 ứng viên có đa giác) [R-66]. Riêng Hà Nội chiếm **18/50 dòng** do X6b xoá trắng 14 phường "điều chỉnh một phần" [R-64, R-72]; các tỉnh ngoài HN/HCM chưa có bảng nghị quyết 2019–2025 [R-64]. | **Có (dư địa rõ nhất):** Chép thêm nghị quyết các tỉnh còn lại và giữ phần lõi cho 27 đơn vị điều chỉnh một phần thay vì xoá trắng. |
| **3. Đường không nằm trong phường mới (`STREET_NOT_IN_NEW_WARD`)** | **39 (4,46%)** | 30 (5,60%) | **Dữ liệu & Phương pháp:** Tên đường trùng với đường ở phường khác trong tỉnh, hoặc đa giác phường mới P1 lệch biên so với đường OSM, hoặc người viết ghi lệch phường mới [R-60, R-67b, R-72]. | **Có (nhỏ–vừa):** Dùng hợp đa giác cũ `v6` cộng vùng đệm làm khung kiểm tra đường thay vì chỉ cắt theo đa giác mới P1. |
| **4. Không có hình học đường (`NO_STREET_GEOMETRY`)** | **38 (4,34%)** | 21 (3,92%) | **Dữ liệu & Phương pháp:** OSM thiếu đường ở tỉnh lẻ (V_VIETINBANK chiếm 30/38 dòng [R-72]), hoặc trượt khớp do `street_key` chưa xử lý "Đại lộ", "Hương lộ", "Đường số", "Kiệt", tên ngày lễ (`3/2`), `i/y` [R-67b, R-69]. | **Có (nhỏ):** Mở rộng chuẩn hoá K0–K3 giải phần lệch cách viết; phần OSM thiếu thật không tự sinh được nếu không có nguồn bản đồ mới. |
| **5. Khác (`OTHER`)** | **27 (3,09%)** | 25 (4,66%) | **Dữ liệu & Pipeline:** Cổng chất lượng hình học loại đa giác vì vỡ mảnh, lệch diện tích hoặc chồng lấn (18 dòng chuyển từ nhóm ngoài phường mới sang `OTHER` sau kiểm toán) [R-63, R-72]. | **Ít:** Hạ cổng an toàn dễ làm tăng lỗi đơn (như X5 chỉ thêm 6 câu đúng nhưng tăng lỗi ở INDEX+GEOM [R-62]). |
| **6. Đường chạm $\ge 4$ phường (`MULTI_TOUCHED_4+`)** | **11 (1,26%)** | 7 (1,31%) | **Bản chất bài toán:** Trục đường dài cắt qua $\ge 4$ phường cũ và sau khi lọc ngưỡng $\tau$ của X3b vẫn còn quá nhiều ứng viên nên bị từ chối [R-62, R-72]. | **Rất ít:** Chỉ giải được nếu có điểm neo số nhà chính xác trên trục đường đó. |
| **7. Phường mới thiếu đa giác (`NO_NEW_POLYGON`)** | **9 (1,03%)** | 2 (0,37%) | **Dữ liệu:** P1 chỉ dựng được 98,0% đơn vị mới từ OSM [R-67b]; 9 dòng A24 (TP.HCM 4, Quảng Ninh 1…) thiếu đa giác mới [R-72]. | **Có (nhỏ):** Dựng đa giác mới bằng phép hợp các đa giác cũ `v6` khi các cạnh đều là nhập toàn bộ (mở rộng H2 trên `v6`). |

### 2.2. Lỗi câu đơn theo lớp và theo tỉnh (28 lỗi A24; 58 lỗi tập gộp) [R-66, R-72, R-77]

- **Theo lớp trả lời trên A24 (292 đơn = 264 đúng / 28 sai) [R-66, R-72]:**
  - **`STREET` (`VOTE-AXIS`):** 263 trả lời / 240 đúng / **23 sai** (độ chính xác $0,913$; chiếm **82,1%** tổng lỗi đơn) [R-66, R-72]. (Trên A19: 154 / 144 / 10 [R-72]). Nguyên nhân gốc: **Dữ liệu + Phương pháp** — đường đi qua nhiều phường cũ nhưng chỉ mục OSM chỉ có điểm ở 1 phường (ở Data 07, 24/24 lỗi không có điểm ở phường đúng [R-60]), hoặc chỉ mục quyết một mình khi thiếu hình học xác nhận (trên A19 đúng $27/31 = 0,87$ so với $93/95 = 0,98$ khi có hình học [R-60]), hoặc đa giác `v6` khớp tên bị lệch lãnh thổ thực tế [R-63, R-77].
  - **`PLACE` (`X1`):** 20 trả lời / 17 đúng / **3 sai** (độ chính xác $0,850$) [R-66, R-72]. (Trên A19: 19 / 16 / 3 [R-72]; trên 3 bộ A21: 50 / 45 / 5 [R-62]). Nguyên nhân gốc: **Dữ liệu & Phương pháp** — điểm `place=quarter`, `place=suburb` và vùng `landuse=residential` có ranh giới mờ hoặc chỉ được gắn 1 nút tâm trong OSM trong khi thực tế trải rộng qua biên phường cũ [R-62]. **Cải thiện được** bằng cách hạ các loại thẻ mờ này từ câu đơn xuống tập.
  - **`B1-BLOCK`:** 9 trả lời / 7 đúng / **2 sai** (độ chính xác $0,778$) [R-66, R-72]. Nguyên nhân gốc: **Phương pháp** — danh sách từ khoá dự án của A20 viết tay nên lọt các tên dự án/cụm dân cư mới mang tên phường cũ nhưng nằm lệch sang phường kế cận [R-59, R-67b]. **Cải thiện được** bằng cách chuyển B1 sang trả tập `{phường cùng tên + phường giáp}` khi không có hình học xác nhận.
- **Theo tỉnh trên A24 [R-66, R-72]:**
  - **TP.HCM (196 dòng):** đơn 91 / 79 / **12 sai** (độ chính xác $0,868\ [0,792; 0,934]$), tập $\ge 2$: 61/60, độ phủ $0,806$ [R-66].
  - **Hà Nội (120 dòng):** đơn 55 / 46 / **9 sai** (độ chính xác $0,836\ [0,717; 0,922]$), tập $\ge 2$: 23/22, độ phủ $0,658$ [R-66].
  - **Đà Nẵng (32 dòng):** đơn 11 / 9 / **2 sai** ($0,818$); **Bắc Ninh (40 dòng):** đơn 17 / 15 / **2 sai** ($0,882$) [R-66].
  - **Quảng Ninh (39 dòng: 10/10/0), Nghệ An (32 dòng: 5/5/0), Phú Thọ (32 dòng: 3/3/0):** 0 lỗi đơn nhưng độ phủ thông tin thấp ($0,487$; $0,281$; $0,406$) vì thiếu tên đường (Nghệ An 18/32, Phú Thọ 15/32, Bắc Ninh 14/40, Quảng Ninh 12/39) [R-66, R-72].
  - **Nhận xét gốc:** TP.HCM và Hà Nội chiếm $316/875$ dòng ($36,1\%$) nhưng chiếm **21/28 lỗi đơn (75,0%)** [R-66]. Nguyên nhân là mật độ đường cắt biên và mật độ sắp xếp hành chính giai đoạn 2020–2025 tại hai đô thị này rất cao, khiến hệ trả lời đơn nhiều và va phải biên GADM lệch/khớp tên sai.

### 2.3. Lỗi đa giác khớp tên và phân rã rủi ro G4 (63, 64, 77) [R-63, R-64, R-77]

- **Số liệu:**
  - Trong 9.302 khoá cũ có đa giác của `v6`, có **964 khoá dựng bằng Lớp 1 (khớp tên không nhãn)**: 935 khớp tên chuẩn hoá, 28 khớp bỏ loại đơn vị, 1 ghép hậu tố số; chỉ có **74 khoá dựng bằng Lớp 2 (nghị quyết)** ở TP.HCM và Hà Nội [R-64].
  - Ở gói A22 (`v5`), trong 8 lỗi đơn mới phát sinh khi thêm đa giác, **7/8 lỗi** nằm ở đa giác lấy từ Lớp 1 (Quận 8 TP.HCM 2, Quy Nhơn, Hoa Lư, Cầu Giấy, Vũng Tàu, Trà Vinh, Đông Hà) [R-63].
  - Ở cổng **G4 (báo cáo 77)** trên tập phát triển gộp (1.927 dòng, 58 lỗi đơn): có **34/58 lỗi đơn (58,6%)** mang dấu hiệu rủi ro đã định nghĩa, trong đó **đa giác khớp tên chiếm 23/58 lỗi (39,7%)**, **chỉ mục không hình học chiếm 9 lỗi**, **tên dự án chiếm 5 lỗi**, và **PLACE mờ chiếm 1 lỗi** [R-77].
- **Nguyên nhân gốc (Dữ liệu + Phương pháp):** Giả định ngầm G1 ("cùng tên là cùng lãnh thổ") sai đối với các phường/xã giữ nguyên tên gọi nhưng đã sáp nhập thêm xã lân cận hoặc điều chỉnh ranh giới ở đợt 2019–2021 (NQ 653) và 2023–2025 (NQ 35) tại các tỉnh ngoài danh sách 74 phường đã chép nghị quyết [R-63, R-64, R-67b]. Cờ không nhãn `AT_RISK` (giáp phường GADM mồ côi) gắn cho 443/963 đa giác khớp tên là quá thô: khi lọc cứng (`v6s`), hệ mất 23 câu đúng để chỉ bớt 2 lỗi [R-64].
- **Khả năng cải thiện:** **Rất cao**, nhưng không bằng cờ mù `AT_RISK`, mà bằng cách (1) mở rộng bảng nghị quyết Lớp 2 ra các tỉnh còn lại để xác thực/hợp nhất đa giác, và (2) kết hợp dấu hiệu "đa giác khớp tên" với các tín hiệu yếu khác để hạ câu đơn rủi ro cao thành tập.

### 2.4. Tập trả lời không thu nhỏ thành câu đơn được (G3 của 77, B3 của 76) [R-66, R-76, R-77]

- **Số liệu:**
  - Trên A24, PRIMARY trả **181 tập $\ge 2$ phường** (chứa đáp án $175/181 = 0,967$, cỡ trung bình $2,30$) và **25 tập 1 phường** (đúng $23/25 = 0,920$) [R-66]. Trên C1 có 121 tập $\ge 2$ và 14 tập 1 phường [R-C1].
  - **Cổng G3 (báo cáo 77) trượt:** trong các tập $\ge 2$ của PRIMARY trên tập gộp 1.927 dòng, ba tín hiệu khai báo trước chỉ chọn đúng top-1 lần lượt **2/6, 5/15 và 12/20 dòng** (đều $< 30$ dòng, trượt cổng khả thi) [R-77]. Ở X4 trước đó, đoạn đường dài nhất chỉ đúng top-1 $60\%$ ($82/137$) và phường cũ chính chỉ đúng $58\%$ ($79/137$) [R-62].
  - **B3 (báo cáo 76) trượt D2:** dùng 7.318 mốc miệng ngõ OSM ($\le 30$ m) và điểm số nhà với luật kẹp giữa trên 788 dòng đủ đầu vào chỉ sinh được **67 câu đơn mới** (47 từ tập, 20 từ từ chối), đúng **56/67 = 0,8358** (dưới ngưỡng $0,90$; riêng A24 đúng $22/28 = 0,7857$) [R-76].
  - **N10a (báo cáo 72) trượt cổng:** dùng cặp đã kiểm trên tập gộp chỉ kẹp được **16 dòng / 13 cụm** ($< 30$), trong đó chỉ 8 dòng cùng phường cũ [R-72].
- **Nguyên nhân gốc (Dữ liệu + Bản chất hình học):** Ở đường cắt qua $\ge 2$ phường cũ (`MULTI`), $90/91$ dòng A19 có số nhà nhưng chỉ $15/91$ có $\ge 2$ điểm OSM cùng chẵn/lẻ [R-60]. Đặc trưng cấp đường (tỷ lệ độ dài, tiên nghiệm phường chính) không chứa thông tin vị trí dọc tuyến của số nhà, nên mọi mô hình chỉ học trên đặc trưng cấp đường/phường (như N1 câu đơn) đều không thể tách tập thành đơn với độ chính xác $\ge 0,90$ [R-73, R-77]. Ngay cả khi có mốc ngõ OSM (B3), sai số biên GADM ($> 20$ m) và khoảng kẹp rộng (tới 100 số nhà) làm $11/67$ câu bị gán nhầm ở vùng giáp ranh [R-52, R-76].
- **Khả năng cải thiện:** **Không thể chuyển hàng loạt tập thành câu đơn chỉ bằng mô hình lại tín hiệu cũ.** Chỉ có thể: (1) thu nhỏ cỡ tập trung bình ($2,30 \rightarrow \approx 2,10$) bằng hiệu chỉnh xác suất + Conformal (`N1 nhánh tập`) [R-73]; hoặc (2) thêm nguồn điểm địa chỉ cấp nhà độc lập (như Overture `places`) với điều kiện kẹp rất chặt.

---

## 3. Đề xuất các hướng cải thiện

### Nhóm (a): Kỹ thuật thực hiện được ngay trên dữ liệu có sẵn (không cần phép tải dữ liệu)

#### Hướng A1. Nhánh N1 tập + hiệu chỉnh kết hợp hạ cấp câu đơn đa rủi ro (`N1-SET-CALIB-DEMOTE`)
- **Cơ chế:** Thực hiện kết luận của báo cáo 73 và 77 (bỏ nhánh sinh câu đơn mới từ tập vì G3 trượt; chỉ làm nhánh tập + hiệu chỉnh) [R-73, R-77]. Huấn luyện mô hình logit có điều kiện (softmax trên tập ứng viên $C$, hệ số ràng buộc dấu, phạt L2, hiệu chỉnh nhiệt độ bằng `numpy` trên fold lồng $5 \times 4$ theo cụm) [R-73]. Đặc trưng chỉ mục dùng **cách tách theo dòng** (73a) vì báo cáo 77 đã xác nhận chỉ có **6/236 dòng (2,5% < 5%)** khác nhau giữa hai cách tách [R-73, R-77]. Áp dụng 2 tác vụ:
  1. **Trên tập $\ge 2$ của PRIMARY (`R_set`):** thay ngưỡng cứng $\tau$ của X3b bằng tập Conformal theo tầng bằng chứng (Mondrian LAC), ép cỡ $2 \le |S| \le \min(3, |C|-1)$, đồng thời hợp nhất 25 dòng ` tập 1 phường` vào quy ước đánh giá chuẩn (`PRIMARY+S1` hoặc chỉ nâng lên đơn khi xác suất hiệu chỉnh $\hat{p}_1 \ge t_{\text{safe}}$) [R-73].
  2. **Chuyển câu đơn rủi ro cao thành tập 2 phường (thay vì từ chối):** dựa trên G4 (34/58 lỗi có dấu hiệu rủi ro [R-77]), khi một câu đơn của `PLACE` thuộc loại mờ (`quarter`, `suburb`, `landuse=residential`), hoặc của `B1-BLOCK` có dấu hiệu dự án, hoặc của `STREET` hội tụ **đồng thời $\ge 2$ cờ rủi ro** (ví dụ: chỉ mục $\le 1$ điểm không có hình học xác nhận **và** đa giác thắng là Lớp 1 khớp tên có `AT_RISK`), nếu xác suất hiệu chỉnh $\hat{p}_{\max} < t_{\text{demote}}$ thì không từ chối mà **hạ xuống tập 2 phường** $\{\text{ứng viên 1}, \text{ứng viên 2 (giáp ranh hoặc đứng thứ 2)}\}$.
- **Điểm khác biệt với X2, v6s và N1 câu đơn:** X2 chặn thành từ chối nên mất độ phủ ($-0,031$ đến $-0,066$) [R-62]; v6s xoá đa giác nên mất 23 câu đúng [R-64]; N1 câu đơn cố đôn tập lên đơn nên trượt G3 [R-77]. Hướng A1 chỉ **đổi câu đơn nguy hiểm thành tập 2 phường**, nên độ phủ thông tin C3 giữ nguyên $100\%$, còn lỗi câu đơn giảm.
- **Điểm yếu nhắm tới:** 34/58 lỗi câu đơn có dấu hiệu rủi ro ở G4 [R-77], cỡ tập trung bình 2,30 của X3b [R-66], và sự thiếu xác suất hiệu chỉnh [R-60].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** giảm 6–10 lỗi câu đơn (tương ứng đổi 20–30 câu đơn rủi ro cao sang tập $\ge 2$ chứa đáp án), độ chính xác câu đơn tăng $+0,008$ đến $+0,012$, cỡ tập trung bình giảm từ $2,30$ xuống $2,10–2,20$, độ phủ thông tin C3 không giảm ($\Delta \ge 0$).
- **Cổng khả thi đếm trước:** đếm trên tập gộp số câu đơn có (i) `PLACE` mờ, (ii) `B1` dự án, hoặc (iii) `STREET` có $\ge 2$ cờ rủi ro đồng thời mà tập ứng viên có $\ge 2$ phường. Dừng phần hạ cấp nếu tổng số dòng này $< 15$ dòng (theo ngưỡng B4 của kế hoạch 69) [R-69].
- **Tiêu chí khai báo trước (ngoài fold theo cụm):** (1) Mọi tiêu chí `(b1')`, `(b2')`, `(c')`, `(d')`, `(e')` của báo cáo 73 mục 4 đều đạt (tập $\ge 2$ chứa đáp án $\ge 0,95$, cận dưới CI $\ge 0,90$, ECE $\le 0,05$, $\Delta$ độ phủ $\ge -0,005$) [R-73]; (2) Phần hạ cấp giảm $\ge 4$ lỗi đơn trên tập gộp với tỷ lệ mất câu đúng $\le 2,5 \times$ số lỗi giảm được (tốt hơn tỷ lệ $8/2 = 4,0$ của SAFE trên A24 [R-66]).
- **Rủi ro:** quá khớp ngưỡng hạ cấp nếu dùng nhiều tổ hợp cờ; khắc phục bằng cách dùng đúng 1 ngưỡng xác suất $\hat{p}$ từ mô hình logit 5–6 trọng số ràng buộc dấu.
- **Cần phép tải dữ liệu:** Không.

#### Hướng A2. Khôi phục liên kết đường bằng chuẩn hoá K0–K3 và khung hình học hợp đa giác cũ (`B5-STREET-RECOVERY`)
- **Cơ chế:** Giải quyết 77 dòng A24 (38 `NO_STREET_GEOMETRY` + 39 `STREET_NOT_IN_NEW_WARD`) và 9 dòng `NO_NEW_POLYGON` [R-72] qua hai bước không nhãn:
  1. **Chuẩn hoá tên đường K0–K3 (`src/evaluation/t2_lookup.py`, `t2_a17_fixes.py`):** hợp nhất hai bảng dấu thanh (`_TONE` và `_OLD_TO_NEW`), thêm quy tắc `i/y` (`mỹ/mĩ`, `kỳ/kì`, `lý/lí`), tiền tố đường đặc thù (`đại lộ`, `hương lộ`/`hl`, `đường số`, `kiệt`, `hẻm`), chuẩn hoá tên đường ngày lễ (`3/2` $\leftrightarrow$ `3 tháng 2`, `30/4`, `2/9`, `19/5`, `1/5`), và tầng K3 (bỏ dấu hoặc khoảng cách Damerau–Levenshtein $\le 1$) **chỉ kích hoạt khi khớp duy nhất 1 tên đường trong phạm vi phường mới** [R-67b, R-69].
  2. **Khung hình học dự phòng bằng hợp đa giác cũ `v6`:** khi phường mới thiếu đa giác P1 (`NO_NEW_POLYGON`, 9 dòng A24) hoặc đường OSM nằm lệch ngoài biên đa giác mới P1 (`STREET_NOT_IN_NEW_WARD`, 39 dòng A24), nếu phường mới đạt điều kiện đủ đa giác ứng viên trong `v6` ($\text{union}(v6)$), cho phép kiểm tra giao cắt đường trực tiếp trên $\text{union}(v6)$ (với dải đệm 50 m) thay vì bị chặn bởi biên P1 [R-56, R-72].
- **Điểm yếu nhắm tới:** 38 dòng `NO_STREET_GEOMETRY`, 39 dòng `STREET_NOT_IN_NEW_WARD`, 9 dòng `NO_NEW_POLYGON` trên A24 (tổng 86/875 dòng $= 9,8\%$) [R-72].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** khôi phục hình học đường cho khoảng 25–45 dòng đang từ chối, chuyển thành $+12$ đến $+25$ câu đơn đúng và $+10$ đến $+20$ tập hợp lệ; tăng độ phủ thông tin $+0,012$ đến $+0,023$, đồng thời tăng độ bền khi địa chỉ không dấu trên C1.
- **Cổng khả thi đếm trước:** (1) Kiểm tái lập $100\%$ số PRIMARY trên các dòng đã có hình học đường [R-69]; (2) Đếm không nhãn trên 164 dòng (`38+39` của A24 cộng `21+30` của A19 cộng TB729/A15) xem có bao nhiêu dòng tìm lại được đúng 1 đường hợp lệ trong $\text{union}(v6)$. Dừng nhánh nào mở được $< 15$ dòng.
- **Tiêu chí khai báo trước:** trên tập gộp ngoài fold: $\Delta$ dòng có thông tin $\ge +15$ ($p < 0,05$ đổi dấu theo cụm), độ chính xác của các câu đơn mới $\ge 0,90$, không làm giảm độ phủ khi thử nghiệm nhiễu bỏ dấu quá $0,03$ [R-69].
- **Rủi ro:** khớp mờ K3 có thể bắt nhầm hai đường có tên gần giống (ví dụ `Đường số 1` và `Đường số 10`); chặn bằng quy tắc: không áp dụng Damerau–Levenshtein lên token chữ số và chỉ nhận K3 khi duy nhất.
- **Cần phép tải dữ liệu:** Không.

#### Hướng A3. Mở rộng định vị đối tượng OSM sang POI/Tòa nhà và quét lại đường ẩn trong nhóm `NO_STREET` (`OSM-POI-AND-REPARSE`)
- **Cơ chế:** Trên A24 có 203 dòng `NO_STREET` bị từ chối (`SETTLEMENT` 98, `OTHER` 70, `PROJECT_AREA` 19, `BUILDING` 14, `LOT_PARCEL` 2) [R-72]; trên C1 có tới 189/670 dòng không có tên đường [R-C1]. Hiện tại X1 (`extract-places`) chỉ lấy thẻ `place=*` và `landuse=*` với độ dài tên trần $\ge 4$ ký tự [R-60, R-62, R-69]. Thực hiện 2 bước trên dữ liệu đã có:
  1. **Tách lại đường ẩn trong `OTHER`, `BUILDING`, `PROJECT_AREA`:** nhiều địa chỉ viết dạng `"Tòa nhà X, Quốc lộ 1A..."` hoặc `"KCN Y - ĐT 743..."` bị regex cắt vào đầu chuỗi không đường. Quét chuỗi địa chỉ bằng danh mục tên đường đã biết của chính phường mới đó; nếu khớp chính xác một tên đường $\ge 2$ âm tiết thì đưa dòng đó quay lại luồng `STREET`/`X3b`.
  2. **Trích xuất thêm POI và Tòa nhà có tên từ `vietnam-internal.osh.pbf` ($\le$ 30/06/2025):** lấy các node/way có `name` thuộc thẻ `building=*`, `amenity=marketplace|school|hospital|townhall|public_building`, `office=*`, `industrial=*`, `residential=*` nằm trong phường mới. Định vị vào đa giác cũ `v6` theo đúng luật hình học của X1 (nằm trọn 1 phường và cách biên $> 20$ m $\rightarrow$ đơn; gần biên hoặc vắt qua nhiều phường $\rightarrow$ tập).
- **Điểm khác biệt với B1, X1 cũ và N10b:** Không đoán theo tên phường trong chuỗi (B1), không phụ thuộc vào cặp nhãn tập phát triển (N10b trượt 29 dòng [R-72]), mà dùng toạ độ thực của tòa nhà/chợ/cơ quan trong PBF lịch sử sẵn có và sửa lỗi bỏ sót tên đường của bộ tách.
- **Điểm yếu nhắm tới:** 203 dòng `NO_STREET` trên A24 (442 dòng tập gộp; 189 dòng C1) [R-72, R-C1].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** mở thêm 25–45 dòng có thông tin từ bể 442 dòng `NO_STREET` (khoảng $+15$ đến $+25$ câu đơn, $+10$ đến $+20$ tập), độ phủ thông tin tăng $+0,013$ đến $+0,023$.
- **Cổng khả thi đếm trước (không nhãn):** trên 442 dòng `NO_STREET` của tập gộp, đếm số dòng (i) quét lại được tên đường hợp lệ trong phường mới, hoặc (ii) khớp duy nhất 1 POI/Building OSM trong phường mới. **Dừng nếu tổng số dòng qua cổng $< 30$ dòng.**
- **Tiêu chí khai báo trước:** trên các dòng qua cổng: độ chính xác câu đơn mới $\ge 0,90$, tỷ lệ tập chứa đáp án $\ge 0,95$, tổng câu đúng đơn tăng $\ge +12$ trên tập gộp với $\Delta\text{lỗi} \le 2$.
- **Rủi ro:** tên tòa nhà/chợ ngắn hoặc phổ biến ("Chợ Mới", "Tòa nhà A") trùng ở nhiều phường cũ trong cùng phường mới; chặn bằng điều kiện **khớp duy nhất trong toàn bộ phường mới** và bỏ các tên chung chung.
- **Cần phép tải dữ liệu:** Không (`vietnam-internal.osh.pbf` đã có sẵn trong `data/raw/osm/`) [R-60].

#### Hướng A4. Dùng mốc ngõ/hẻm B3 để thu hẹp tập $\ge 3$ phường hoặc kẹp siêu chặt (`B3-SET-OR-ULTRASTRICT`)
- **Cơ chế:** B3 gốc trả 67 câu đơn trên tập gộp nhưng chỉ đúng $56/67 = 0,8358$ (trượt ngưỡng $0,90$) [R-76]. Phân tích bảng dừng của báo cáo 76 cho thấy: B3 cho phép khoảng cách số nhà giữa hai mốc lên tới `100` (`|n_high - n_low| <= 100`) và áp dụng cho cả 20 dòng đang `Từ chối` (thiếu hình học tập chuẩn) [R-76]. Khi hai mốc cách nhau tới 100 số nhà hoặc mốc nằm gần biên GADM (vốn lệch $> 20$ m [R-52]), điểm nhà thật có thể rơi sang phường cũ liền kề, gây ra 11 lỗi (6 lỗi trên A24) [R-76]. Thay vì bỏ toàn bộ 7.318 mốc miệng ngõ đã dựng của B3, đổi sang cơ chế 2 tầng:
  1. **Tầng thu hẹp tập (`B3-SET`):** trên 47 dòng `Tập → đơn` của B3 [R-76] (và 42 dòng bước 3 có hai mốc nằm ở 2 đa giác cũ liền kề [R-76]), dùng hai đa giác chứa hai mốc kẹp để **thu hẹp tập trả lời về tối đa 2 phường** (hoặc giữ tập 2 phường gồm `{phường chứa đoạn kẹp, phường giáp gần nhất trên đường}` khi khoảng số $> 25$ hoặc điểm chiếu cách biên $< 50$ m).
  2. **Tầng đơn siêu chặt (`B3-ULTRASTRICT`):** chỉ cho phép xuất câu đơn khi đồng thời thỏa: (i) dòng đang thuộc nhóm trả `Tập` của PRIMARY (không lấy từ `Từ chối`), (ii) khoảng số kẹp $|n_{\text{high}} - n_{\text{low}}| \le 25$, và (iii) toàn bộ đoạn đường giữa hai mốc nằm trong 1 đa giác cũ và **cách biên của mọi đa giác cũ khác $\ge 50$ m** (bù lệch biên GADM [R-52, R-56]).
- **Điểm khác biệt cụ thể so với B3 gốc (đã âm [R-76]):** B3 gốc lấy khoảng số $\le 100$, lấy cả dòng từ chối (20 dòng) và không có khoảng đệm cách biên đa giác cũ ở bước 3 (chỉ kiểm tỷ lệ đoạn $\ge 90\%$) [R-76]. Bản mới chuyển các ca cận biên sang thu hẹp tập (nơi tiêu chí C2 là chứa đáp án $\ge 0,95$) và chỉ giữ câu đơn ở vùng lõi cách biên $\ge 50$ m.
- **Điểm yếu nhắm tới:** 181 tập $\ge 2$ trên A24 (383 tập trên tập gộp) và 11 lỗi cận biên của B3 [R-66, R-76].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** nhánh đơn siêu chặt giữ khoảng 20–30 câu đơn với độ chính xác $\ge 0,92$ (thay vì 67 câu ở $0,836$); nhánh thu hẹp tập giảm cỡ tập trên ~40–60 dòng mà vẫn giữ tỷ lệ chứa đáp án $\ge 0,96$.
- **Cổng khả thi đếm trước (không nhãn):** đếm trên 788 dòng đầu vào B3 số dòng thoả điều kiện siêu chặt (`Tập PRIMARY`, khoảng số $\le 25$, cách biên $\ge 50$ m). Nếu $< 20$ dòng thì bỏ nhánh ra đơn, chỉ dùng B3 làm đặc trưng thu hẹp tập và xếp hạng top-1/top-2 trong tập.
- **Tiêu chí khai báo trước:** nếu qua cổng đơn: $\ge 18$ câu đơn mới đúng, độ chính xác $\ge 0,90$ (ngoài fold khi chọn ngưỡng khoảng cách, hoặc kiểm trên C1); với nhánh tập: tỷ lệ chứa đáp án trên các dòng có mốc B3 $\ge 0,95$.
- **Rủi ro:** vì đã nhìn thấy kết quả B3 trên tập gộp (56/67), mọi việc siết ngưỡng trên tập gộp có nguy cơ chọn hậu nghiệm; do đó **chỉ được kết luận hiệu quả của `B3-ULTRASTRICT` trên tập kiểm tra ngoài mới C1**.
- **Cần phép tải dữ liệu:** Không.

---

### Nhóm (b): Hướng nghiên cứu cần đọc tài liệu hoặc nguồn dữ liệu mới (cần phép)

#### Hướng B1. Bảng dòng dõi hành chính 2019–2025 toàn diện (`X6c-LINEAGE`) kết hợp vùng đệm cho đơn vị điều chỉnh một phần (`PARTIAL-CORE-BUFFER`)
- **Cơ chế:** Giải quyết đồng thời hai điểm yếu lớn nhất của lớp hình học: **50 dòng A24 thiếu đa giác cũ** (riêng Hà Nội 18 dòng) [R-72] và **23/58 lỗi câu đơn ở đa giác khớp tên Lớp 1** (cổng G4) [R-77]:
  1. **Mở rộng bảng nghị quyết (`merges_x6_v3.csv`, `changed_x6_v3.csv`):** đọc toàn văn các Nghị quyết UBTVQH sắp xếp cấp xã giai đoạn 2019–2021 (theo NQ 653/2019/UBTVQH14) và giai đoạn 2023–2025 (theo NQ 35/2023/UBTVQH15, các NQ 1237–1286/NQ-UBTVQH15) của các tỉnh ngoài TP.HCM và Hà Nội, ưu tiên các tỉnh có nhiều dòng và nhiều lỗi trong tập gộp và C1 (Huế, Đồng Tháp, Ninh Bình, Bắc Ninh, Đà Nẵng, Quảng Ninh, Hải Phòng, Nghệ An, Phú Thọ) [R-60, R-64, R-72]. Mỗi khoá cũ trong 964 đa giác khớp tên Lớp 1 được đối chiếu để gắn nhãn pháp lý: `UNCHANGED` (giữ nguyên ranh giới), `FULL_MERGE` (hợp toàn bộ từ các xã GADM), hoặc `PARTIAL_CHANGE` (nhận/tách một phần).
  2. **Xử lý 27+ đơn vị "điều chỉnh một phần" bằng `CORE + BUFFER` thay vì xoá trắng:** ở X6b (`v6`), 27 đơn vị điều chỉnh một phần (như 14 phường Cầu Giấy, Đống Đa, Hai Bà Trưng, Long Biên của Hà Nội và 13 phường Quận 6, Bình Thạnh, Gò Vấp của TP.HCM) bị xoá hẳn đa giác, khiến Hà Nội bị chặn tới **18/50 dòng thiếu đa giác cũ trên A24** và A15 mất 5 câu đúng [R-64, R-72]. Thay vì xoá trắng, giữ lại đa giác GADM của đơn vị đó và của đơn vị giao dịch diện tích (theo nghị quyết: biết rõ phường $A$ chỉ điều chỉnh một phần với phường $B$), tạo vùng đệm bất định dọc ranh giới chung giữa $A$ và $B$ (ví dụ 150 m): nếu đường nằm hoàn toàn trong phần lõi của $A$ ngoài vùng giao với $B$ $\rightarrow$ trả đơn $A$; nếu đường chạm vùng giao giữa $A$ và $B$ $\rightarrow$ trả **tập $\{A, B\}$**.
- **Điểm khác biệt với v6 và v6s:** `v6` xoá trắng 27 đơn vị (mất độ phủ ở Hà Nội/TP.HCM) và tin mù 964 đa giác khớp tên (gây 23/58 lỗi đơn ở G4) [R-64, R-77]; `v6s` lọc mù theo cờ `AT_RISK` nên mất 23 câu đúng [R-64]. Hướng B1 dùng văn bản nghị quyết thật để sửa đúng những đa giác đã đổi ranh giới và khôi phục 27 đơn vị bị xoá dưới dạng `{lõi đơn, biên tập}`.
- **Điểm yếu nhắm tới:** 50 dòng thiếu đa giác cũ trên A24 (26 dòng A19) [R-72] và 23/58 lỗi câu đơn ở đa giác khớp tên (G4) [R-77].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** giảm số dòng bị chặn vì thiếu đa giác cũ từ $145$ dòng (69 ở 3 bộ cũ [R-64] + 50 ở A24 [R-72] + phần chuyển nhóm) xuống $< 40$ dòng; thêm **+35 đến +55 câu đúng đơn** và **+25 đến +40 tập**, đồng thời **bớt 8 đến 14 lỗi đơn** trong nhóm 23 lỗi đa giác khớp tên của G4. Độ phủ thông tin toàn hệ tăng $+0,030$ đến $+0,045$, độ chính xác câu đơn tăng từ $0,904$ lên $\approx 0,920–0,930$.
- **Cổng khả thi đếm trước:** đếm trên tập gộp (1.927 dòng) và C1 (670 dòng) có bao nhiêu dòng rơi vào: (i) 27 đơn vị đang bị xoá trắng của HN/TP.HCM, (ii) các phường mới bị chặn `WARD_INCOMPLETE`, và (iii) các câu đơn dùng đa giác Lớp 1 ở các tỉnh có nghị quyết 2019–2025. Dừng nếu tổng số dòng bị ảnh hưởng $< 50$ dòng.
- **Tiêu chí khai báo trước:** trên tập gộp ngoài fold: (1) số dòng `WARD_INCOMPLETE` giảm $\ge 50\%$; (2) $\Delta$ dòng có thông tin $\ge +40$ ($p < 0,001$); (3) lỗi đơn giảm $\ge 5$ lỗi và số câu đơn đúng tăng $\ge +25$ so với PRIMARY `v6`.
- **Rủi ro:** chép tay nghị quyết từ nguồn báo chí có thể sót khoản "điều chỉnh một phần"; bắt buộc đối chiếu văn bản chuẩn/Công báo và kiểm chéo hai nguồn như quy trình X6b [R-64, R-65].
- **Cần phép tải/mở dữ liệu:** **Có** (xin chủ dự án mở rộng phép X6 sang các nghị quyết UBTVQH 2019–2021 và 2023–2025 của các tỉnh còn lại) [R-69].

#### Hướng B2. Danh mục chính thức Thôn / Ấp / Khu phố / Tổ dân phố $\rightarrow$ Xã/Phường cũ (`OFFICIAL-SUBWARD-GAZETTEER`)
- **Cơ chế:** Trên A24 có 203 dòng `NO_STREET` (trong đó riêng `SETTLEMENT` là 98 dòng) [R-72]; trên tập gộp có 442 dòng `NO_STREET` (202 dòng đọc được tên thôn/ấp/khu phố/TDP qua `settlement_keys` của `script 113`) [R-72]; trên C1 có 189/670 dòng không có tên đường và tầng xã chiếm ~30% [R-C1]. Do OSM chỉ có toạ độ cho $61/304$ dòng không đường [R-62] và tập dev quá nhỏ để tự làm từ điển (N10b chỉ khớp 29 dòng [R-72]), cần dựng bảng ánh xạ văn bản `(tỉnh, huyện/thị, xã/phường cũ trước 01/07/2025, loại đơn vị dưới xã, tên thôn/ấp/khu phố/TDP)` từ nguồn pháp lý công khai: Nghị quyết HĐND cấp tỉnh về sáp nhập/đổi tên/phân loại thôn, tổ dân phố hoặc danh mục thôn/bản trong các Đề án sắp xếp ĐVHC cấp xã giai đoạn 2023–2025.
  - **Luật tra cứu:** Với dòng `NO_STREET` tại phường/xã mới $w_{\text{new}}$ có tập ứng viên xã cũ $C(w_{\text{new}})$, trích khóa `(loại chuẩn hoá, tên chuẩn hoá)` bằng chính hàm `settlement_keys` (`scripts/113_diagnose_t2_a24.py`) [R-72]. Tìm tập ứng viên con $C_{\text{sub}} \subseteq C(w_{\text{new}})$ có chứa thôn/ấp đó:
    - Nếu $|C_{\text{sub}}| = 1$ và tên thôn **không phải thuần số** (ví dụ `Thôn Phú Mỹ`, `Ấp Bình Tiền 2`) $\rightarrow$ trả **ĐƠN**;
    - Nếu tên thuần số (ví dụ `Thôn 1`, `Khu phố 3` — dễ trùng giữa các xã cũ trong cùng $w_{\text{new}}$) hoặc $2 \le |C_{\text{sub}}| \le 3$ $\rightarrow$ trả **TẬP $C_{\text{sub}}$**.
- **Điểm khác biệt với B1, X1 và N10b:** Không cần toạ độ OSM (vốn thiếu ở nông thôn), không đoán mò từ tên xã trong chuỗi (B1), và không bị giới hạn bởi mẫu 1.930 dòng của tập phát triển như N10b [R-72].
- **Điểm yếu nhắm tới:** 202/442 dòng `NO_STREET` đọc được tên thôn/ấp trên tập gộp (76/203 dòng trên A24) [R-72] và ~189 dòng không đường trên C1 [R-C1].
- **Ước lượng tác động (SUY LUẬN):** trên tập gộp 1.927 dòng, giải được $80–130$ dòng trong số 202 dòng `NO_STREET` đọc được tên thôn/ấp (khoảng $+50$ đến $+80$ câu đơn đúng và $+30$ đến $+50$ tập hợp lệ), nâng độ phủ thông tin toàn hệ thêm **$+0,040$ đến $+0,065$**; trên C1 (30% cấp xã, 189 dòng không đường [R-C1]), ước mở thêm $40–70$ dòng có thông tin ($+0,06$ đến $+0,10$ độ phủ).
- **Cổng khả thi đếm trước:** thống kê phân bố tỉnh của 202 dòng `NO_STREET` đọc được tên thôn/ấp trên tập gộp và của 189 dòng không đường trên C1 (không đọc nhãn). Nếu top-10 tỉnh chiếm $\ge 60\%$ số dòng này và tìm được danh mục thôn/ấp công khai cho $\ge 60$ dòng truy vấn thì tiến hành. **Dừng nếu số dòng khớp danh mục trên tập gộp $< 40$ dòng.**
- **Tiêu chí khai báo trước:** trên tập gộp: $\ge +40$ dòng có thông tin mới từ nhóm `NO_STREET`, độ chính xác câu đơn mới (chỉ tính tên không thuần số và duy nhất trong $C(w_{\text{new}})$) $\ge 0,90$, tỷ lệ tập chứa đáp án $\ge 0,95$.
- **Rủi ro:** thôn/tổ dân phố cũng đang được sắp xếp và đổi tên trong năm 2025–2026 (89.574 đơn vị cả nước [R-67b, R-69]); tuy nhiên các phụ lục ngân hàng (A15, A19, A24, C1) công bố ngay thời điểm 07/2025 nên phần lớn vẫn giữ nguyên tên thôn/ấp cũ [R-67b].
- **Cần phép tải/mở dữ liệu:** **Có** (cần phép tra cứu và chép danh mục thôn/ấp từ văn bản HĐND/UBND cấp tỉnh hoặc nguồn hành chính mở).

#### Hướng B3. Điểm neo cấp nhà từ Overture Maps `places` cho đường cắt nhiều phường (`OVERTURE-MULTI-ANCHORS`)
- **Cơ chế:** Nhắm vào 181 tập $\ge 2$ + 25 tập 1 + 11 `MULTI_TOUCHED_4+` = **217 dòng A24** (khoảng 450 dòng trên tập gộp) mà đường đi qua nhiều phường cũ nhưng thiếu điểm số nhà trong OSM [R-60, R-66, R-72]. Tải dữ liệu Overture Maps theme `places` (cắt theo hộp bao các tỉnh Việt Nam) [R-60, R-67b]. Trích các POI có trường địa chỉ `addresses[].freeform` chứa số nhà mặt đường (loại bỏ số xuyệt sâu trong ngõ và các POI có điểm tin cậy thấp), chuẩn hoá tên đường và gán phường cũ thông qua phép chứa trong đa giác `v6` (chỉ nhận điểm nằm cách biên đa giác cũ $\ge 30$ m). Áp dụng luật kẹp giữa chặt: chỉ chuyển tập thành đơn khi số nhà truy vấn $n$ được kẹp giữa hai cụm điểm neo cùng chẵn/lẻ thuộc cùng một phường cũ $c$, với khoảng số $|n_{\text{high}} - n_{\text{low}}| \le 30$ và không có điểm neo nào của phường khác xen giữa.
- **Điểm khác biệt với A13 (HN-AXIS), B3 (ngõ OSM) và N10a:** A13 và N10a thất bại vì thiếu điểm (OSM chỉ có 26.962 điểm cả nước [R-60]; N10a chỉ có 16 dòng kẹp [R-72]); B3 dùng miệng ngõ OSM với khoảng kẹp 100 nên nhiễu ($0,836$ [R-76]). Overture `places` cung cấp hàng trăm nghìn điểm cửa hàng/cơ quan có số nhà thực trên các trục phố thương mại — đúng quần thể chi nhánh ngân hàng của A15/A19/A24/C1.
- **Điểm yếu nhắm tới:** ~450 dòng trả tập hoặc từ chối do đường `MULTI` trên tập gộp (217 dòng trên A24; 135 dòng tập trên C1) [R-66, R-72, R-C1].
- **Ước lượng tác động (SUY LUẬN trên tập gộp 1.927 dòng):** chuyển $40–80$ dòng từ tập sang câu đơn đúng (với độ chính xác $\ge 0,90$) và cứu $10–20$ dòng từ `MULTI_TOUCHED_4+`/từ chối thành đơn hoặc tập nhỏ.
- **Cổng khả thi đếm trước (bắt buộc ngay sau khi tải):** trên 383 dòng đang nhận tập $\ge 2$ của tập gộp, đếm số dòng có $\ge 1$ điểm neo Overture mỗi phía cùng chẵn/lẻ với khoảng số $\le 30$. **Dừng ngay nếu $< 40$ dòng** [R-60, R-67b].
- **Tiêu chí khai báo trước:** trên các dòng qua cổng: $\ge +25$ câu đơn đúng mới, độ chính xác câu đơn mới $\ge 0,90$, không đổi câu trả lời đơn đã có của PRIMARY.
- **Rủi ro:** toạ độ POI do người dùng ghim trong Overture có thể lệch sang bên kia đường hoặc lệch ngõ; phải lọc bằng khoảng cách tới hình học đường OSM ($\le 25$ m) và khoảng cách tới biên đa giác cũ ($\ge 30$ m), đồng thời yêu cầu $\ge 2$ điểm đồng thuận nếu khoảng số $> 15$.
- **Cần phép tải dữ liệu:** **Có** (đang ở trạng thái `WAITING_PERMISSION` trong kế hoạch 60 và 69) [R-60, R-67b, R-69].

---

## 4. Kiểm tra đối chiếu các hướng đã âm (Ràng buộc mục 4)

Bảng dưới đây xác nhận báo cáo này **không đề xuất lại** bất kỳ hướng nào đã có kết quả âm dưới dạng cũ, và chỉ giữ lại các biến thể khi có thay đổi cơ chế cụ thể gắn với bằng chứng số mới:

| Hướng đã âm trước đây | Kết quả cũ & Nguồn | Trạng thái trong báo cáo này | Điểm khác biệt cụ thể nếu có kế thừa |
|---|---|---|---|
| Ngưỡng / margin trên chỉ mục (`A7`) | Âm; 24/24 lỗi không có điểm ở phường đúng [R-60, R-67b] | **Loại bỏ hoàn toàn** | Không chỉnh ngưỡng đơn lẻ của chỉ mục. |
| Kết hợp phiếu cứng (`A12`) | Âm; mọi mức giảm lỗi đến từ từ chối [R-60, R-67b] | **Loại bỏ hoàn toàn** | Không thêm quy tắc bỏ phiếu cứng giữa INDEX/GEOM/POINT. |
| Trục đường cho lớp số nhà OSM (`A13`) | Âm; chỉ chạy được 47 dòng vì thiếu điểm [R-60, R-67b] | **Loại bỏ hoàn toàn** | Không sửa thuật toán chiếu trục trên tập điểm OSM cũ. |
| Chẵn/lẻ $\rightarrow$ bên đường (`P2` của A16) | Âm; cổng 20 m: 0 dòng, hậu nghiệm 40 m: 0/15 [R-60, R-67b] | **Loại bỏ hoàn toàn** | Đường chủ yếu cắt ngang biên, không làm lại P2. |
| Chặn chỉ mục thiếu hình học (`X2` / `SAFE`) | Mất 26–60 câu đúng (gộp) [R-62]; mất 8 đúng bớt 2 lỗi (A24) [R-66] | **Không chặn thành từ chối** | Ở **Hướng A1**, dòng có tổ hợp rủi ro cao được **hạ thành tập 2 phường** thay vì từ chối, nên không mất độ phủ thông tin C3. |
| Lọc cứng cờ `AT_RISK` (`v6s`) | Mất 23 câu đúng ($p=0,0005$), chỉ bớt 2 lỗi [R-64, R-65] | **Không dùng `v6s`** | Ở **Hướng B1**, dùng văn bản nghị quyết thật để kiểm định 964 đa giác khớp tên, và giữ phần lõi + vùng đệm tập cho 27 đơn vị điều chỉnh một phần. |
| Mốc ngõ/hẻm kẹp giữa (`B3`) | Đúng $56/67 = 0,8358 < 0,90$ (A24: $22/28 = 0,7857$) [R-76] | **Không dùng B3 gốc** | Ở **Hướng A4**, dùng mốc B3 để **thu hẹp tập $\ge 3$ về tập 2** (tiêu chí C2), hoặc chỉ ra đơn khi thuộc `Tập PRIMARY`, khoảng số $\le 25$ và cách biên đa giác cũ $\ge 50$ m. |
| Điểm neo từ cặp đã kiểm (`N10a`, `N10b`) | `GATE_FAIL`: N10a 16 dòng, N10b 29 dòng ($< 30$) [R-72] | **Loại bỏ hoàn toàn** | Thay N10b bằng **Hướng B2** (danh mục thôn/ấp chính thức từ văn bản tỉnh) và thay N10a bằng **Hướng B3** (Overture `places`). |
| N1 sinh câu đơn mới từ tập (`G3` của báo cáo 77) | `GATE_FAIL`: 3 tín hiệu đạt 2/6, 5/15, 12/20 ($< 30$ dòng) [R-77] | **Bỏ nhánh N1 câu đơn mới** | Ở **Hướng A1**, chỉ chạy nhánh **tập Conformal + hiệu chỉnh xác suất** kèm hạ cấp câu đơn đa rủi ro sang tập. |

---

## 5. Bảng xếp hạng ưu tiên (7 hướng) và nhận diện hướng đột phá

Tác động ước lượng là **SUY LUẬN** trên tập phát triển gộp 4 bộ ($1.930$ dòng bộ chính; $1.927$ dòng ở cổng N1) và đối chiếu sang tập kiểm tra ngoài mới **C1** ($670$ dòng thô, $189$ dòng không đường, $\sim 30\%$ cấp xã) [R-72, R-77, R-C1]:

| Hạng | Mã & Tên hướng | Nhóm | Điểm yếu nhắm tới (số liệu A24 / Gộp / C1) | Ước lượng tác động (SUY LUẬN) | Chi phí | Cần phép |
|---:|---|---|---|---|---|---|
| **1** | **B1.** Bảng dòng dõi nghị quyết 2019–2025 toàn diện (`X6c-LINEAGE`) + Lõi/Đệm cho đơn vị một phần | (b) Nguồn mới | 50 dòng thiếu đa giác cũ A24 (18 ở HN) [R-72]; **23/58 lỗi đơn** ở đa giác khớp tên (G4) [R-77] | Độ phủ $+\mathbf{0,030 \rightarrow +0,045}$ (+35..55 đơn đúng, +25..40 tập); giảm **8..14 lỗi đơn**; C1 đơn tăng lên $\approx 0,925$ | 3–5 ngày (theo tỉnh ưu tiên) | **Có** (mở rộng phép X6) |
| **2** | **A1.** N1 nhánh tập Conformal + hiệu chỉnh + hạ cấp câu đơn đa rủi ro sang tập (`N1-SET-CALIB-DEMOTE`) | (a) Có sẵn | **34/58 lỗi đơn** có dấu hiệu rủi ro (G4) [R-77]; cỡ tập $2,30$; bẫy tập 1 phường (25 dòng A24) [R-66, R-73] | Giữ nguyên độ phủ C3 ($\Delta \ge 0$); giảm **6..10 lỗi đơn** (đổi sang tập chứa đáp án); cỡ tập $2,30 \rightarrow \mathbf{2,15}$; ECE $\le 0,05$ | 1,5–2 ngày | Không |
| **3** | **B2.** Danh mục chính thức Thôn / Ấp / TDP $\rightarrow$ Xã cũ từ văn bản tỉnh (`OFFICIAL-SUBWARD-GAZETTEER`) | (b) Nguồn mới | **203 dòng `NO_STREET` A24** (98 `SETTLEMENT`) [R-72]; 202 dòng đọc được tên trên tập gộp [R-72]; **189/670 dòng C1** [R-C1] | Tập gộp: $+\mathbf{80..130}$ dòng có thông tin (độ phủ $+\mathbf{0,040 \rightarrow +0,065}$); **C1: $+40..70$ dòng** ($+0,06 \rightarrow +0,10$ độ phủ) | 2–4 ngày (top 10 tỉnh) | **Có** (chép văn bản tỉnh) |
| **4** | **A3.** Định vị POI/Tòa nhà OSM sẵn có + quét lại đường ẩn trong `NO_STREET` (`OSM-POI-AND-REPARSE`) | (a) Có sẵn | 70 dòng `OTHER`, 19 `PROJECT_AREA`, 14 `BUILDING` trong 203 dòng `NO_STREET` A24 [R-72]; 189 dòng không đường C1 [R-C1] | Mở thêm $+\mathbf{25..45}$ dòng có thông tin trên tập gộp ($+15..25$ đơn, $+10..20$ tập); độ phủ $+\mathbf{0,013 \rightarrow +0,023}$ | 1,5–2 ngày | Không |
| **5** | **A2.** Chuẩn hoá tên đường K0–K3 + khung hình học hợp đa giác cũ `v6` (`B5-STREET-RECOVERY`) | (a) Có sẵn | 38 dòng `NO_STREET_GEOMETRY` + 39 `STREET_NOT_IN_NEW_WARD` + 9 `NO_NEW_POLYGON` (86 dòng A24) [R-72] | Khôi phục $+\mathbf{25..45}$ dòng có thông tin trên tập gộp; độ phủ $+\mathbf{0,012 \rightarrow +0,023}$; chống rơi độ phủ khi địa chỉ thiếu dấu | 1,5–2 ngày | Không |
| **6** | **A4.** Thu hẹp tập $\ge 3$ và lọc đơn siêu chặt bằng mốc ngõ B3 (`B3-SET-OR-ULTRASTRICT`) | (a) Có sẵn | 47 dòng `Tập → đơn` và 42 dòng lệch đa giác bước 3 của B3 [R-76]; 181 tập $\ge 2$ A24 [R-66] | Giữ $\mathbf{20..30}$ câu đơn mới ở độ chính xác $\ge 0,92$ (thay vì 67 câu ở $0,836$); thu hẹp cỡ tập trên 40–60 dòng | 1 ngày (code đã có ở B3) | Không |
| **7** | **B3.** Điểm neo cấp nhà từ Overture Maps `places` cho đường `MULTI` (`OVERTURE-MULTI-ANCHORS`) | (b) Nguồn mới | 181 tập $\ge 2$ + 25 tập 1 + 11 `MULTI_4+` A24 [R-66, R-72]; G3 trượt [R-77], N10a trượt (16 dòng) [R-72] | Nếu qua cổng $\ge 40$ dòng: chuyển $+\mathbf{40..80}$ dòng từ tập sang đơn đúng (độ chính xác $\ge 0,90$) | 0,5 ngày cổng + 2–3 ngày | **Có** (`WAITING_PERMISSION`) |

### Hướng nào có khả năng là "ĐỘT PHÁ" và vì sao?

Quy luật xuyên suốt đã được kiểm chứng từ WP1 đến A24 và vừa được củng cố thêm bởi thất bại của B3 [R-76], N10a/N10b [R-72] và cổng G3 của N1 [R-77] là: **mọi phép biến đổi toán học trên cùng một tập bằng chứng chỉ dịch chuyển điểm vận hành trên đường cong rủi ro – độ phủ; chỉ có bằng chứng mới đánh trúng nút thắt cấu trúc mới tạo ra bước nhảy bậc thang** [R-62, R-67b, R-73]. Do đó, không có hướng nào ở nhóm (a) là đột phá về lượng câu trả lời; nhóm (a) đóng vai trò **khoá chặt độ chính xác ($\ge 0,91$), thu gọn tập và vắt kiệt ~2–4% độ phủ bị rò rỉ do lỗi kỹ thuật pipeline**. Hai hướng duy nhất có khả năng tạo **đột phá thực sự** nằm ở nhóm (b):

1. **Đột phá 1 (về chất lượng câu đơn và độ phủ đô thị): Hướng B1 (`X6c-LINEAGE + PARTIAL-CORE-BUFFER`).**
   - *Vì sao:* Cổng G4 (báo cáo 77) đã chỉ đích danh **23/58 lỗi câu đơn (39,7% toàn bộ lỗi của hệ PRIMARY)** đến từ đa giác khớp tên Lớp 1, đồng thời báo cáo 72 chỉ ra **50 dòng A24** (trong đó **18 dòng ở Hà Nội**) bị từ chối chỉ vì thiếu đa giác cũ hoặc vì 27 phường "điều chỉnh một phần" bị xoá trắng [R-64, R-72, R-77]. Đây là hướng **duy nhất** vừa tăng mạnh số câu trả lời đơn ($+35..55$ câu), vừa triệt tiêu nguồn lỗi lớn nhất của hệ (23 lỗi G4) mà không đánh đổi độ phủ.
2. **Đột phá 2 (về trần độ phủ tổng thể và khả năng tổng quát hoá sang C1 nông thôn): Hướng B2 (`OFFICIAL-SUBWARD-GAZETTEER`).**
   - *Vì sao:* Nhóm `NO_STREET` chiếm **23,20% toàn bộ A24 (203/875 dòng)** [R-72] và **28,2% toàn bộ C1 (189/670 dòng, với 30% cấp xã)** [R-C1]. Dù hoàn thiện hình học đường và điểm số nhà tới mức hoàn hảo (100%), trần độ phủ của mọi hệ dựa trên đường vẫn bị khóa ở mức $\le 75\%$. Danh mục chính thức `Thôn/Ấp/Khu phố → Xã/Phường cũ` là chìa khóa trực tiếp duy nhất để mở khóa 202 dòng `NO_STREET` đọc được tên thôn/ấp trên tập gộp [R-72] và phần lớn trong 189 dòng không đường của C1 [R-C1].

---

## 6. Keyword research và tài liệu tham khảo theo từng hướng

Mọi bài báo học thuật dưới đây đều là các công trình kinh điển hoặc đã xuất bản thực tế; vì phiên này không mở mạng kiểm tra trực tiếp nên ghi rõ trạng thái **CHƯA KIỂM** (hoặc dẫn thêm `[R-xx]` nếu đã được ghi nhận trong repo):

| Hướng | Từ khoá tiếng Anh (Keywords) | Từ khoá tiếng Việt | Tài liệu / Bài báo tham khảo (Trạng thái: CHƯA KIỂM) |
|---|---|---|---|
| **A1** (`N1-SET-CALIB-DEMOTE`) | selective classification with abstention; split conformal prediction; least ambiguous set-valued classifiers (LAC); Mondrian conformal prediction; conformal risk control; temperature scaling; sign-constrained conditional logit | phân loại có chọn lọc; dự đoán tập conformal theo tầng; kiểm soát rủi ro conformal; hiệu chỉnh nhiệt độ; hạ cấp câu đơn sang tập | • Geifman & El-Yaniv (2017), *"Selective Classification for Deep Neural Networks"*, NeurIPS (`arXiv:1705.08500`) — **CHƯA KIỂM** [R-67b].<br>• Sadinle, Lei & Wasserman (2019), *"Least Ambiguous Set-Valued Classifiers with Bounded Error Levels"*, JASA, 114(525), 223–234 — **CHƯA KIỂM**.<br>• Angelopoulos et al. (2024), *"Conformal Risk Control"*, ICLR (`arXiv:2208.02814`) — **CHƯA KIỂM** [R-67b].<br>• Guo et al. (2017), *"On Calibration of Modern Neural Networks"*, ICML — **CHƯA KIỂM**. |
| **A2** (`B5-STREET-RECOVERY`) | Vietnamese address normalization; diacritic restoration in closed candidate sets; tone mark canonicalization; Damerau–Levenshtein string matching; street network conflation; polygon union fallback | chuẩn hoá tên đường tiếng Việt; chuẩn hoá vị trí dấu thanh; khớp mờ trong tập ứng viên đóng; ghép mạng lưới đường OSM; hợp đa giác ứng viên | • Christen (2012), *"Data Matching: Concepts and Techniques for Record Linkage, Entity Resolution, and Duplicate Detection"*, Springer — **CHƯA KIỂM**.<br>• Fellegi & Sunter (1969), *"A Theory for Record Linkage"*, JASA, 64(328), 1183–1210 — **CHƯA KIỂM** [R-67b]. |
| **A3** (`OSM-POI-AND-REPARSE`) | Volunteered Geographic Information (VGI) geocoding; OpenStreetMap POI extraction; named entity disambiguation in addresses; building-level geocoding; sub-parcel address parsing | định vị bằng điểm quan tâm (POI) và tòa nhà OSM; tách lại tên đường ẩn; khử nhập nhằng địa danh trong phường mới | • Haklay (2010), *"How Good is Volunteered Geographical Information? A Comparative Study of OpenStreetMap and Ordnance Survey Datasets"*, Environment and Planning B, 37(4), 682–703 — **CHƯA KIỂM**. |
| **A4 & B3** (`B3-SET` / `OVERTURE-ANCHORS`) | range-based vs point-based geocoding; house number interpolation positional error; address point bracketing; epsilon band boundary uncertainty; Overture Maps Places schema | sai số vị trí nội suy số nhà; định vị theo điểm địa chỉ; luật kẹp giữa hai mốc số nhà; dải bất định ranh giới epsilon | • Zandbergen (2008), *"A comparison of address point, parcel and street geocoding techniques"*, Computers, Environment and Urban Systems, 32(3), 214–232 — **CHƯA KIỂM**.<br>• Cayo & Talbot (2003), *"Positional error in automated geocoding of residential addresses"*, IJHG, 2(1), 10 — **CHƯA KIỂM**. |
| **B1** (`X6c-LINEAGE + CORE-BUFFER`) | temporal gazetteer; administrative boundary change harmonisation; spatio-temporal ontology of administrative units; polygon lineage; core-and-buffer uncertainty modeling | dòng dõi đơn vị hành chính theo thời gian; hài hoà ranh giới hành chính qua các đợt sáp nhập; nghị quyết UBTVQH "nhập toàn bộ" và "điều chỉnh một phần"; mô hình lõi và vùng đệm bất định | • Goodchild & Hunter (1997), *"A simple positional accuracy measure for linear features"*, IJGIS, 11(3), 299–306 — **CHƯA KIỂM**.<br>• Zoraghein & Leyk (2018), *"Data-enriched interpolation techniques for temporally consistent population estimations"* — **CHƯA KIỂM** [R-67b]. |
| **B2** (`OFFICIAL-SUBWARD-GAZETTEER`) | hierarchical toponym resolution; sub-municipal gazetteer matching; rural settlement geocoding without street names; administrative hierarchy constraint | phân giải địa danh phân cấp; danh mục thôn, ấp, khu phố, tổ dân phố; định vị địa chỉ nông thôn không tên đường | • Leidner (2007), *"Toponym Resolution in Text: Annotation, Evaluation and Applications of Spatial Grounding of Place Names"*, PhD Thesis, Univ. of Edinburgh — **CHƯA KIỂM**. |

---

## 7. Khuyến nghị lộ trình thực thi ngắn hạn (trước khi chấm C1)

Vì tập kiểm tra ngoài **C1 (670 dòng Vietcombank)** đang trong quá trình chấm/kiểm mù và có đặc trưng rất rõ là **189/670 dòng (28,2%) không có tên đường, ~30% ở tầng xã, 293 dòng đang bị PRIMARY từ chối** [R-C1]:

1. **Làm ngay không cần phép (3–4 ngày):**
   - Triển khai **A1 (`N1-SET-CALIB-DEMOTE`)** để chốt khung xác suất hiệu chỉnh, thu gọn tập $\ge 2$ và chuyển các câu đơn đa rủi ro (G4) thành tập 2 phường.
   - Chạy cổng đếm và hiện thực **A2 (`B5-STREET-RECOVERY`)** + **A3 (`OSM-POI-AND-REPARSE`)** để cứu ngay các dòng có tên đường bị lỗi chuẩn hoá/biên P1 và các dòng `NO_STREET` có tên tòa nhà/chợ/KCN hoặc đường ẩn trong OSM sẵn có.
   - Chuyển kết quả B3 sang **A4 (`B3-SET-OR-ULTRASTRICT`)** để thu hẹp tập trên 47 dòng `Tập → đơn` của B3 mà không làm thủng ngưỡng độ chính xác $0,90$.
2. **Xin phép chủ dự án mở song song (nếu kịp trước khi đóng băng `PRIMARY-v2` cho C1):**
   - **Ưu tiên số 1 về phép:** mở **B1 (`X6c-LINEAGE`)** cho các tỉnh xuất hiện nhiều trong tập gộp và C1 + khôi phục 27 phường "điều chỉnh một phần" của Hà Nội/TP.HCM theo cơ chế `CORE + BUFFER`.
   - **Ưu tiên số 2 về phép:** lập bảng **B2 (`OFFICIAL-SUBWARD-GAZETTEER`)** cho các xã/phường mới có dòng `NO_STREET` mang tên thôn/ấp để đánh trúng 189 dòng không đường của C1.
