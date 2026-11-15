# 17r. Prompt cho agent research: các phương án khả thi cho T2 mới → cũ, kết hợp lớp bằng chứng từ nhiều nghiên cứu

**Ngày:** 04/11/2026. **Người giao:** phiên điều phối của worktree `Research_new_to_old`. **Dùng cho:** một phiên agent mới, chỉ research, không sửa mã hay dữ liệu. **Đầu ra:** một báo cáo research ở `docs/sprints/sprint_04/50_research_t2_new_to_old_layers.md`. Số 49 để dành cho báo cáo kết quả A15.

---

## Prompt (dán nguyên phần dưới đây cho agent)

Bạn là agent research cho đồ án "chuẩn hoá và phân giải địa chỉ tiếng Việt qua cải cách hành chính 2025" (repo DACN, worktree `C:\Users\quang\orca\workspaces\DACN\Research_new_to_old`, nhánh `QuangHuy-05/Research_new_to_old`). Trước khi làm, đọc `AGENTS.md` (mục 6, 7 và đoạn 9 từ ngày 03/11 trở đi). Bài toán của bạn là **T2 chiều mới → cũ**: cho một địa chỉ viết theo hệ mới (số nhà, tên đường, phường/xã mới, tỉnh mới; không còn quận/huyện), suy ra **phường/xã cũ** trước 01/07/2025 mà địa chỉ đó thuộc về.

**Nhiệm vụ:**
1. Tìm, đọc và đánh giá các nghiên cứu, kỹ thuật và nguồn dữ liệu có thể làm **lớp bằng chứng** cho bài toán này.
2. Đề xuất **3–5 phương án kết hợp lớp**, mỗi phương án nhắm vào một cơ chế lỗi cụ thể bên dưới và chạy được trên máy hiện có.
3. Xếp hạng các phương án theo khả năng thực thi và lợi ích kỳ vọng.

Bạn **không** hiện thực, không chạy thí nghiệm và không tải dữ liệu.

### 1. Hiện trạng (đã đo, đừng đo lại)

**Cấu trúc bài toán:**
- Một phường mới thường gộp nhiều phường cũ, trung bình khoảng 6 ứng viên ở Hà Nội.
- Chỉ 4,1% khóa mới giải được tất định (95,3% ở chiều cũ → mới).
- Luật mặc định "chọn phường cũ đứng đầu" (DEFAULT-MAIN) đúng 0,077 trên Data 07.
- Khi thiếu bằng chứng, chính sách của chủ dự án là trả `AMBIGUOUS` (từ chối kèm danh sách ứng viên), không đoán (quyết định 13, tài liệu 24). Vì vậy bài toán là **phân loại có từ chối**: thước đo là độ phủ, lỗi im lặng và độ chính xác khi trả lời.

**Các lớp đã thử và kết quả.** Nguồn: báo cáo 33, 41, 42, 44, 45, 46 trong `docs/sprints/sprint_04/`.

| Lớp hoặc hệ | Ý tưởng | Data 07 (600 dòng, nhãn từ OSM) | Ghi chú |
|---|---|---|---|
| ABSTAIN (A2) | Chỉ mục tên đường → phường cũ, từ snapshot OSM ≤ 30/06/2025; từ chối khi không quyết định | độ phủ 0,433; 24 lỗi im lặng | Cả 24 lỗi có phường đúng **không xuất hiện** trong chỉ mục |
| A7 | Ngưỡng ngoài fold, dải số nhà, margin | không hơn A2 | kết quả âm |
| GEOM (A8 v3) | Hình học đường OSM ∩ đa giác phường cũ GADM 4.1 | 217 trả lời / 5 lỗi | Đa giác cũ chỉ khớp 8.014/10.035 khóa cũ |
| INDEX+GEOM | A2 rồi GEOM | 0,630; 24 lỗi | Không sửa được lỗi nào của A2 |
| CONSENSUS (A12) | Đầu lọc LEN-SHARE: tỷ lệ độ dài đường trong ứng viên | 0,458; 8 lỗi | **Không chuyển giao** sang dữ liệu ngoài |
| POINT, HN (A12) | Điểm láng giềng; nội suy số nhà dọc trục | 0 lỗi được sửa | Ở 24/24 lỗi, phường đúng không có điểm nào trên đường |
| HN-AXIS (A13) | Gộp đường đôi và nhánh thành trục | HN chạy 37 → 47 dòng | kết quả âm; nút thắt là **thiếu điểm có số nhà** |
| XWALK | Trọng số theo building OSM | — | Building quá thưa, chỉ 1/23 cụm đủ mật độ |

**Kiểm tra ngoài (đáp án không lấy từ OSM):**
- **TB729**, trụ sở 124 phường/xã mới của Hà Nội, 188 dòng có đáp án:
  - Độ chính xác khi trả lời 0,83–0,93, so với 0,94–0,98 trên Data 07.
  - Gộp cả 7 hệ chỉ có 41 dòng được trả lời, với 6 dòng sai chung.
  - Độ phủ 14–20%; 100/188 dòng là thôn/xóm không có tên đường.
  - Đáp án đã được người kiểm 41/41.
  - **TB729 nay chỉ là tập phát triển**, vì lỗi của nó đã được đọc.
- **A15**, phụ lục đổi địa chỉ chi nhánh Techcombank và VIB, 402 dòng, khoảng 337 dòng qua bộ lọc, nhiều tỉnh:
  - Hệ đã chạy, đang chờ người kiểm đáp án, **chưa chấm**.
  - Đừng dùng hay suy đoán số của A15.

### 2. Các cơ chế lỗi và lỗ hổng mà phương án phải nhắm vào

| Mã | Cơ chế | Bằng chứng |
|---|---|---|
| M1 | **Đường chạy qua hoặc dọc ranh giới** của ≥ 2 phường cũ ứng viên; không biết địa chỉ nằm bên nào hay đoạn nào | 21/24 lỗi Data 07; 4/5 lỗi TB729 |
| M2 | **Lệch biên GADM–OSM:** đa giác GADM 2022 và hình học OSM lệch vài chục mét nên buffer 0 m chỉ thấy một ứng viên | báo cáo 44 mục 5.4, 46 mục 3 |
| M3 | **Địa chỉ trong ngõ/hẻm** bị chấm theo hình học phố chính | 1/5 lỗi TB729 |
| M4 | **Thiếu điểm địa chỉ có số nhà** trong OSM, nên không nội suy hay xác định bên đường được | 24/24 lỗi Data 07 |
| M5 | **Địa chỉ không có tên đường** (thôn, xóm, tổ dân phố, ấp); không lớp nào trả lời | 53% TB729 |
| M6 | **OSM thưa ngoài đô thị lõi:** chỉ mục có bằng chứng ở 12/199 dòng TB729 | báo cáo 46 |
| M7 | **Thiếu đa giác phường cũ:** khóa 2025 của bảng chuẩn không khớp GADM 2022 ở khoảng 20% đơn vị (phường đã sáp nhập 2019–2024, đổi tên) | build report A8 v3 |
| M8 | **Đánh giá:** Data 07 có nhãn và bằng chứng cùng từ OSM; chỉ 23 cụm, một cụm chiếm 58%; tập ngoài nhỏ; các hệ chung lỗi nên không độc lập | báo cáo 46 mục 3b |

### 3. Hướng research gợi ý (không bắt buộc; được thêm hướng khác nếu có căn cứ)

Với mỗi hướng: tìm bài báo, tài liệu kỹ thuật hoặc bộ dữ liệu cụ thể; ghi nó cho ra lớp nào, đầu vào gì, đầu ra gì, khi nào từ chối.

1. **Kết hợp bằng chứng có từ chối.** Các lớp như "labeling function" có quyền bỏ phiếu trắng, tổng hợp bằng mô hình nhãn: weak supervision (Snorkel, Ratner et al.), Dempster–Shafer, kết hợp Bayes, liên kết bản ghi Fellegi–Sunter. Câu hỏi then chốt: khi các lớp **không độc lập** (cùng nguồn OSM), cách nào không đếm trùng bằng chứng?
2. **Geocoding và vị trí theo bên đường:** nội suy dải số nhà (TIGER address ranges, Pelias interpolation), quy ước chẵn/lẻ theo bên đường, sai số vị trí của geocoding (Zandbergen và các tác giả khác). Cho M1, M4.
3. **Ghép bản đồ (conflation) và độ bất định của ranh giới:** đo và bù lệch giữa hai bộ ranh giới (Hausdorff, buffer thích nghi, epsilon-band), "boundary-proximity abstention". Cho M1, M2.
4. **Nguồn phụ trợ để định vị dân cư** (dasymetric / target-density weighting), có kiểm giấy phép từng nguồn:
   - Google Open Buildings;
   - Microsoft Global ML Building Footprints;
   - WorldPop, GHSL;
   - Overture (buildings, places; theme addresses **không có VN**, đã kiểm);
   - GeoNames (thôn, làng).

   Cho M4, M5, M6.
5. **Gazetteer lịch sử và liên kết đơn vị qua thời gian** (CHGIS, World Historical Gazetteer, mô hình sự kiện): dựng khóa cũ còn thiếu trong GADM qua các nghị quyết sáp nhập 2019–2024. Cho M7.
6. **Lớp thôn/xóm → xã cũ:** nút `place=hamlet|village` của OSM định vị trong đa giác cũ; danh mục thôn, tổ dân phố trong nghị quyết HĐND tỉnh; khớp tên trong chuỗi. Đã đo không nhãn: 14/100 dòng thôn của TB729 có đúng một tên xã cũ ứng viên trong chuỗi. Cho M5. Lưu ý thôn cũng đang bị sáp nhập (2025–2026), nên phải đúng mốc ≤ 30/06/2025.
7. **Phân loại có từ chối và hiệu chỉnh rủi ro theo cụm:** selective classification, conformal risk control, cách báo risk–coverage khi chỉ có ít cụm. Cho M8.
8. **Nguồn đáp án độc lập để đánh giá:** thông báo đổi địa chỉ của ngân hàng khác, bưu cục, trường học, cơ quan thuế/kho bạc, thông báo trụ sở cấp xã của các tỉnh khác có ghi "địa chỉ cũ". Chỉ liệt kê và kiểm định dạng (có cột địa chỉ cũ không, cùng một địa điểm không); **không tải**. Cho M8.
9. **Mô hình ngôn ngữ hoặc dịch vụ bản đồ thương mại làm một lớp** (nếu xét): phải nêu rủi ro bịa đáp án, rò rỉ dữ liệu huấn luyện, điều khoản, chi phí, và cách giữ quyền từ chối. Không coi là lớp mặc định.

### 4. Ràng buộc bắt buộc

- **Chỉ research.** Không sửa mã, dữ liệu hay tài liệu nào ngoài file báo cáo đầu ra. Không commit.
- **Không tải dữ liệu, không cài thư viện, không crawl.** Được đọc trang web và PDF công khai để research. Mọi nguồn mới phải ghi là "cần chủ dự án cho phép" (xem quyết định 17, 18 của tài liệu 24 để biết mẫu).
- **Repo đang PUBLIC.** Không đưa địa chỉ thật, số điện thoại hay toạ độ vào báo cáo. Ví dụ phải là tên bịa.
- **Không đọc hay dùng số của A15.** Không đề xuất chỉnh tham số trên TB729 hay A15.
- **Máy hiện có:**
  - CPU, khoảng 8 GiB RAM cho một tiến trình.
  - Môi trường chính `~/.venv_dacn` có pandas, numpy, shapely, osmium, pyarrow; không có scipy, sklearn, torch.
  - Windows Python có PyMuPDF và Pillow.
  - Phương án cần thư viện mới phải nói rõ và tính là chi phí.
- **Dữ liệu đã có trong repo** (dùng trước khi đề xuất nguồn mới):
  - OSM full-history Việt Nam tới 06/09/2026 (`data/raw/osm/`);
  - snapshot địa chỉ OSM ≤ 30/06/2025;
  - đa giác phường mới P1 (98% đơn vị);
  - GADM 4.1 (đa giác phường cũ, cấm phát hành lại);
  - bảng sáp nhập chuẩn `vietnam-sap-nhap-phuong-xa.csv` (10.602 cạnh);
  - Data 07 (600 cặp, 23 cụm);
  - TB729 (Hà Nội, 199 dòng, tập phát triển);
  - A15 (402 dòng, đang khoá).
- **Ghi mức kiểm cho mọi nguồn** theo báo cáo 43:
  - **ĐÃ KIỂM:** đã mở và đọc nguồn.
  - **TÓM TẮT:** chỉ đọc tóm tắt hay trích đoạn.
  - **SUY LUẬN:** nhận định của bạn.

  Không bịa trích dẫn. Không rõ thì ghi không rõ.
- **Kết quả âm đã có là ràng buộc.** Phương án nào chỉ là biến thể của HN/POINT/trục đường, hay trọng số building OSM, phải giải thích vì sao lần này khác. Không giải thích được thì loại.

### 5. Cấu trúc báo cáo đầu ra (`50_research_t2_new_to_old_layers.md`, tiếng Việt)

1. **Tóm tắt một đoạn:** phương án nào nên làm đầu tiên và vì sao.
2. **Bảng nguồn:** mã, nguồn (có link), mức kiểm, nội dung chính, dùng cho cơ chế nào (M1–M8), giấy phép hoặc điều kiện dùng.
3. **Danh mục lớp ứng viên.** Mỗi lớp một dòng:
   - đầu vào (chỉ phần địa chỉ mới, hoặc thêm dữ liệu nào);
   - đầu ra (một phường cũ, phân phối trên ứng viên, hay "loại trừ ứng viên X");
   - điều kiện từ chối;
   - nguồn dữ liệu, và có độc lập với OSM không;
   - cơ chế nhắm tới;
   - nguồn học thuật.
4. **3–5 phương án kết hợp**, mỗi phương án gồm:
   - các lớp dùng và **luật kết hợp** (thứ tự, bỏ phiếu, mô hình nhãn, phủ quyết…), kèm cách xử lý các lớp không độc lập;
   - cơ chế lỗi nhắm tới và **kỳ vọng định lượng có căn cứ** (ví dụ "tối đa X/24 lỗi Data 07 thuộc M1 có thể bị chặn"), nêu rõ phần nào là suy luận;
   - **cổng khả thi đo không nhãn** trước khi chấm (đếm gì, ngưỡng nào thì dừng);
   - **giao thức đánh giá khai báo trước**: chọn trên Data 07 và/hoặc TB729 (tập phát triển); kiểm tra ngoài ở tập nào (A15 chỉ dùng được một lần; nếu A15 đã bị dùng thì cần tập mới nào); tiêu chí; cách tính CI theo cụm;
   - dữ liệu và thư viện cần thêm, cùng quyết định cần chủ dự án;
   - ước lượng công sức (số gói, ngày làm) và rủi ro chính.
5. **Bảng xếp hạng** các phương án: lợi ích kỳ vọng, chi phí, rủi ro, phụ thuộc phép của chủ dự án.
6. **Danh sách không nên làm**, có lý do.
7. **Giới hạn của research:** nguồn chưa đọc được, chỗ không chắc.

Viết ngắn, có số, câu khẳng định đi kèm nguồn hoặc nhãn SUY LUẬN. Kết thúc bằng 3–5 câu hỏi cần chủ dự án quyết định, như cho tải nguồn nào hay ưu tiên độ phủ hay độ an toàn.

---

## Ghi chú cho chủ dự án (không dán cho agent)

- Agent này chỉ research. Phương án được chọn sẽ thành một gói riêng (A16, …) với khai báo trước chấm như A14 và A15.
- Khi A15 đã chấm, A15 cũng chỉ còn là tập phát triển. Phương án sau A15 cần một tập kiểm tra ngoài mới. Mục 3 hướng 8 của prompt yêu cầu agent liệt kê ứng viên cho tập đó.
- Theo quy trình đang dùng, nên cho một phiên review độc lập đọc báo cáo 50 trước khi chọn phương án.
