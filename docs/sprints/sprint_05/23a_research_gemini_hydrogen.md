Dưới đây là tổng hợp nghiên cứu, đề xuất xếp hạng và đặc tả kỹ thuật cho bài toán suy phường/xã cũ từ địa chỉ mới sau đợt sắp xếp 01/07/2025, tuân thủ chặt chẽ các ràng buộc hạ tầng, dữ liệu sẵn có và đánh giá trung thực (LOSO, khai báo trước, cổng không nhãn).

---

## 1 & 2. Phương pháp theo từng khoảng trống và tinh chỉnh cho tiếng Việt

### A. Địa chỉ không có tên đường (203/875 dòng A24 = 23,2%)
* **Phương pháp đã công bố / công nghiệp:**
  * *Phân giải địa danh nông thôn & gazetteer đa tầng:* Kết hợp gazetteer cấp dưới xã (GeoNames `PPL`/`PPLX`, OSM `place=hamlet/village/isolated_dwelling/neighbourhood/quarter`) với đối sánh chuỗi mờ (*Jaro-Winkler*, chuẩn hóa tiền tố) như phân tích trong tổng quan của Yin et al. (2025) và quy trình Bùi & Trần (2019).
  * *Xếp hạng địa danh hai pha (Two-stage Toponym Resolution):* Sinh ứng viên bằng chỉ mục văn bản/không gian rồi xếp hạng lại theo ngữ cảnh phân cấp hành chính (*GeoNorm* — Zhang & Bethard, 2023; *Mordecai 3* — Halterman, 2023).
* **Tinh chỉnh bắt buộc cho tiếng Việt & hệ hành chính VN:**
  * **Chuẩn hóa đa tầng cấu trúc thôn/ấp/khu phố:** Dùng bộ tách PhoBERT-CRF (F1 = 0,984) gán nhãn tách bạch: `(a)` đơn vị dân cư nông thôn (`thôn, xóm, ấp, bản, buôn, plei, sóc, đội, cụm`), `(b)` đơn vị tổ chức đô thị (`tổ, tổ dân phố, khu phố, tiểu khu`), `(c)` đối tượng phi hành chính (`khu đô thị, chung cư, tòa nhà, lô, KCN`).
  * **Xử lý trùng tên cấp thôn trong xã mới:** Khác với phương Tây, tên như *Thôn 1, Ấp Mới, Xóm Chùa, Khu phố 3* lặp lại ở nhiều xã cũ cùng sáp nhập vào một xã mới. **Quy tắc đổi so với bản gốc:** Không trả câu đơn khi tên thôn/ấp khớp ≥ 2 phường cũ trong bảng sáp nhập; chỉ trả câu đơn khi duy nhất trong tập ứng viên (hoặc kèm neo phụ duy nhất như chợ/trường), ngược lại thu hẹp thành **tập 2–3 phường**.
  * **Chuẩn hóa chữ viết & biến thể vùng miền:** Đồng bộ quy tắc đặt dấu thanh kiểu cũ/mới (`Hoà/Hòa`, `Thuỷ/Thủy`), âm `qui/quy`, viết tắt (`KP., TDP., T., X., P., TX., TT., KĐT., KCN.`), và đối sánh không dấu có phạt trễ (tránh nhầm *Tân An* / *Tân Ân*, *Hòa Bình* / *Hòa Định*).
  * **Chặn tên dự án / KCN / tòa nhà:** Không đưa thực thể thuộc nhóm `(c)` vào lớp B1-BLOCK (giảm lỗi 5/58 trên G4); chỉ định vị thực thể nhóm `(c)` qua đối tượng hình học thực tế trong OSM (hoặc không gian xã mới).

### B. Tập 2–3 phường chưa phân giải (175/875 = 20,0%) và đường chạm ≥ 4 phường (11/875 = 1,3%)
* **Phương pháp đã công bố / công nghiệp:**
  * *Nội suy số nhà theo trục đường & điểm neo thực tế:* Dùng hệ thống như *Pelias Interpolation* (kết hợp hình học đường OSM với tập điểm `addr:housenumber` đã biết để nội suy tuyến tính từng đoạn) và kỹ thuật của Bakshi et al. (2004), Zandbergen (2008), Roongpiboonsopit & Karimi (2010).
  * *Trọng số mật độ tòa nhà:* Thay vì nội suy đều theo chiều dài đường, phân bổ mật độ theo dấu chân tòa nhà (như *Google Open Buildings*, Sirko et al., 2021).
  * *Learning-to-Rank (LTR) + Giám sát yếu + Dự đoán chọn lọc:* Dùng *Snorkel / Data Programming* (Ratner et al., 2017) kết hợp tập chuẩn nhỏ để huấn luyện bộ xếp hạng cặp ứng viên (*LambdaMART* — Burges, 2010 hoặc mô hình tuyến tính/MLP nhẹ) và chỉ quyết định câu đơn khi đạt ngưỡng tin cậy (*Selective Classification* — Geifman & El-Yaniv, 2017).
* **Tinh chỉnh bắt buộc cho tiếng Việt:**
  * **Nội suy số phụ & hẻm/kiệt:** Tách số mặt tiền gốc từ chuỗi phức hợp theo quy ước VN (`12A` → `12`, `12/3/5` → `12`, `số 12 ngõ 34` → neo ngoài mặt đường là `34` nếu tìm `ngõ 34`, hoặc `12` nếu `12 ngõ 34` là số nhà trong ngõ). Với hẻm/kiệt (Huế, Đà Nẵng, TP.HCM), đối chiếu tên/số ngõ trong OSM trước; không gán cứng mốc khoảng cách cố định (vì R4-76 đã chứng minh làm tụt độ chính xác xuống 0,836).
  * **Áp dụng mềm Thông tư 08/2024/TT-BXD:** Thông tư quy định bên trái lẻ, bên phải chẵn, chiều Bắc→Nam / Đông→Tây (hoặc từ trung tâm ra), **nhưng** Điều khoản chuyển tiếp cho phép giữ nguyên chiều đánh số ổn định trước đây. Do đó: ưu tiên tuyệt đối **chiều tăng giảm thực tế từ ≥ 2 điểm `addr:housenumber` trên OSM**; chỉ dùng hướng quy định của Thông tư làm *đặc trưng mềm (soft feature)* khi đoạn đường hoàn toàn không có điểm số nhà neo.
  * **Sửa sai lầm của R4-77 (33–60%):** R4-77 thất bại vì ép chọn 1 phường cho *mọi* tập ≥ 2. Bản nâng cấp chỉ nâng từ `Tập ≥ 2` lên `Câu đơn` khi **biên độ xác suất `p₁ - p₂ ≥ θ_margin`** (hiệu chuẩn trong LOSO), giữ các ca lưng chừng ở trạng thái tập 2–3 phường.

### C. Thiếu hoặc lệch dữ liệu không gian (136/875 ≈ 15,5% trên A24)
*(Gồm: thiếu đa giác cũ 50, đường ngoài phường mới 39, không có hình học đường 38, thiếu đa giác mới 9).*
* **Phương pháp đã công bố / công nghiệp:**
  * *Tái tạo ranh giới lịch sử từ tập điểm (Point-to-Polygon / Historical GIS):* Dùng phân vùng Voronoi ràng buộc, $\alpha$-shapes (Edelsbrunner et al., 1983), và liên kết KDE với $\alpha$-shape (Carlsson & Carlsson, 2023/2026); cộng tác lịch sử nhiều phiên bản (Cura et al., 2017).
  * *Tích hợp mạng lưới giao thông đa nguồn:* Bổ sung đường từ *Overture Maps Transportation* (Segments/Connectors hợp nhất OSM + TomTom).
* **Tinh chỉnh bắt buộc cho Việt Nam:**
  * **Khai thác lịch sử OSM full-history (09/2026) thay vì chỉ snapshot cuối:** Sau 01/07/2025, cộng đồng OSM cập nhật/xóa nhiều thẻ `addr:subdistrict`/`addr:ward` cũ hoặc đổi tên đường. Duyệt lịch sử `.osh.pbf` lấy trạng thái **trước 01/07/2025** khôi phục trực tiếp hàng loạt neo `(tên đường / địa danh, phường cũ)` và đoạn đường bị sửa tag.
  * **Tái tạo đa giác phường cũ thiếu trong khung 3.321 xã mới:** Khác với R5-17 (chỉ đối chiếu thẳng với 3.321 đa giác xã mới gây thêm 5 lỗi), dùng đa giác 3.321 xã mới làm **miền bao cứng (hard container)**, lấy toàn bộ điểm `addr:*` có nhãn phường cũ (từ lịch sử OSM + bản đồ điểm neo sạch) để dựng **Voronoi ràng buộc** phân chia nội bộ các phường cũ thiếu đa giác GADM.
  * **Đệm dung sai đường giáp ranh (Boundary Buffer):** Nhiều đường phố VN là ranh giới tự nhiên giữa 2 phường, số hóa OSM lệch vài chục mét làm văng khỏi đa giác phường mới (39 dòng). Cần tìm đường trong vùng đệm thích ứng (ví dụ 80–120 m quanh đa giác xã mới) kèm kiểm tra khớp tên đường chuẩn hóa.

### D. Lỗi đa giác khớp tên (23/58 lỗi đơn) & suy giảm tại đô thị lớn (TP.HCM, Hà Nội)
* **Phương pháp đã công bố / công nghiệp:**
  * *Đánh giá sai lệch ranh giới giữa nguồn toàn cầu (GADM) và dữ liệu địa phương:* Phân tích tính nhất quán nội tại của ranh giới (Runfola et al., 2020 — *geoBoundaries*; Barron et al., *Transactions in GIS* `10.1111/tgis.12073`).
  * *Selective Prediction & Mondrian Conformal Prediction:* Vovk et al. (2003, 2005); Angelopoulos & Bates (2021).
* **Tinh chỉnh bắt buộc cho Việt Nam:**
  * **Phát hiện bất thường GADM 4.1 (vintage ~2020) so với thực tế 2025:** Trong giai đoạn 2020–2024, nhiều tỉnh/thành đã điều chỉnh địa giới hành chính hoặc tách/nhập phường cấp nhỏ trước 07/2025; GADM 4.1 còn nhiều mảnh xé (sliver) và lệch ranh giới ở quận nội thành TP.HCM, Hà Nội.
  * **Cơ chế gắn cờ rủi ro vùng biên thay vì hạ cấp đồng loạt (khắc phục R5-15):** R5-15 mất 0,049 độ phủ vì hiệu chuẩn theo tầng quá bảo thủ. Ta chỉ tính **tín hiệu bất đồng thuận không gian**: (i) diện tích GADM giao ra ngoài ranh giới 3.321 xã mới vượt ngưỡng, hoặc (ii) điểm `addr:*` lịch sử OSM trong phường cũ lại rơi sang đa giác GADM hàng xóm. Chỉ hạ cấp `Câu đơn → Tập 2 phường` cho các điểm nằm trong **vùng biên bất thường (anomaly buffer)** hoặc lỗi `điểm chỉ mục đơn độc không có hình học đường xác nhận` (9/58 lỗi G4).

### E. Tầng hai LLM + RAG có từ chối
* **Phương pháp đã công bố / công nghiệp:**
  * *LLM + RAG cho geocoding:* *RACCOON* (Lin et al., 2025) dùng cơ sở dữ liệu địa danh truy xuất ngữ cảnh + ứng viên rồi để LLM chọn/suy luận; *GeoLLM* (Manvi et al., 2023) cảnh báo tri thức không gian nội tại của LLM phụ thuộc mạnh vào mật độ dữ liệu huấn luyện.
* **Tinh chỉnh bắt buộc cho Việt Nam:**
  * Đợt sáp nhập 01/07/2025 làm thay đổi toàn bộ bản đồ hành chính VN; LLM không được phép tự nhớ tên xã cũ/mới (gây ảo giác).
  * **Kiến trúc Closed-World RAG:** Chỉ gọi LLM cục bộ (lượng tử hóa 4-bit trên GPU 16 GB) cho các ca bị Tầng 1 từ chối hoặc còn `Tập ≥ 2`; ngữ cảnh đầu vào chỉ gồm ứng viên từ bảng sáp nhập + các thực thể OSM/gazetteer truy xuất được trong xã mới đó; bắt buộc trả về ID bằng chứng và từ chối nếu không trích dẫn được thực thể hợp lệ.

---

## 3. Đề xuất 7 phương án xếp hạng theo (Tác động độ phủ giữ câu đơn ≥ 0,90) / Chi phí

| Hạng | Phương án | Tác động kỳ vọng lên độ phủ (A24 hiện 0,569) | Dữ liệu & Thư viện | Chi phí / Phép |
|---:|---|---|---|---|
| **1** | **OSM full-history + Địa danh dưới xã + PhoBERT-CRF** | **+0,08 đến +0,13** (chạm ~130–170 dòng) | 100% có sẵn | Thấp nhất; không cần xin phép |
| **2** | **Tái tạo ranh giới Voronoi từ điểm OSM + Sửa lệch đường & Cờ bất thường GADM** | **+0,06 đến +0,10** (chạm ~90–130 dòng) + giảm lỗi GADM | 100% có sẵn | Thấp; không cần xin phép |
| **3** | **Xếp hạng trong Tập ≥ 2 (LTR giám sát yếu) + Nội suy neo thực tế TT 08/2024 + Selective Margin** | **+0,03 đến +0,06** câu đơn (chạm ~186 dòng Tập ≥ 2 / ≥ 4 phường) | 100% có sẵn (PyTorch) | Trung bình; không cần xin phép |
| **4** | **Hiệu chuẩn chọn lọc nhận thức rủi ro hình học (Risk-Aware Selective Gate)** | Giữ precision ≥ 0,90 (bảo hiểm cho PA1–3, hạ 5–8% ca rủi ro thay vì -0,049 như R5-15) | 100% có sẵn | Rất thấp; không cần xin phép |
| **5** | **Google Open Buildings v3 + Overture Maps Transportation** | **+0,05 đến +0,08** (giải quyết 38 đường thiếu + tăng độ chính xác nội suy Tập ≥ 2) | Cần xin phép tải | Trung bình (tải dữ liệu mở miễn phí) |
| **6** | **Gazetteer thôn/ấp đa nguồn (QĐ 612 + GeoNames + nguồn tỉnh)** | **+0,04 đến +0,07** (chủ yếu 98 dòng thôn/ấp/KDC nông thôn) | Cần xin phép / chờ QĐ 612 | Trung bình (làm sạch tên trùng) |
| **7** | **Tầng hai LLM cục bộ (7B 4-bit, GPU 16 GB) + Closed-World RAG có từ chối** | **+0,02 đến +0,05** ở nhóm "khác" & văn bản tự do nhiễu | Cần xin phép tải model/lib | Cao nhất (compute GPU + rủi ro ảo giác) |

---

### Chi tiết từng phương án

#### Phương án 1 (Hạng 1): Khai thác OSM full-history (09/2026) + Lớp địa danh dưới xã + PhoBERT-CRF
* **Cơ chế:**
  1. Quét lịch sử `.osh.pbf` bằng `osmium`, trích xuất **tất cả thực thể trước 01/07/2025** có thẻ `addr:subdistrict`/`addr:ward`, `old_name`, `alt_name`, các điểm `place ∈ {hamlet, village, isolated_dwelling, neighbourhood, quarter, suburb}`, `landuse=residential/industrial`, `amenity/shop/building` có tên riêng.
  2. Dùng PhoBERT-CRF (F1 = 0,984) tách chính xác cấu phần trong địa chỉ mới: số nhà/ngõ/hẻm/kiệt, tên đường, tên thôn/ấp/tổ/KDC, tên dự án/chung cư/KCN.
  3. Mở rộng tầng đối sánh: nối `STREET` (bao gồm `old_name` lịch sử) → `SUB_WARD_PLACE` (thôn/ấp/KDC/tòa nhà/KCN đã định vị tọa độ trong OSM) → `B1-BLOCK` (với danh sách chặn tên dự án/KCN như hiện tại).
* **Điều chỉnh VN:** Tách quy tắc cho `thôn/ấp/xóm` (chỉ ra câu đơn nếu duy nhất trong tập ứng viên của xã mới; nếu trùng ở 2–3 xã cũ thì xuất tập 2–3 phường) và `chung cư/tòa nhà/KCN` (chỉ khớp theo **vị trí tọa độ đa giác/điểm thực tế**, tuyệt đối không khớp chữ vào tên phường cũ). Chuẩn hóa dấu thanh `oà/òa`, `uý/úy` và viết tắt.
* **Dữ liệu cần:** Có sẵn 100% (`osmium`, OSM full-history 09/2026, PhoBERT-CRF, bảng sáp nhập).
* **Ước tác động trên A24 (875 dòng):** Chạm tới nhóm `Không có tên đường` (203 dòng, trọng tâm 98 thôn/ấp/KDC + 19 khu dự án + 14 tòa nhà = 131 dòng), và một phần `Không có hình học đường` (38) + `Đường không nằm trong phường mới` (39) nhờ `old_name`/lịch sử đường trước khi đổi tên. Dự kiến tăng độ phủ **+0,08 đến +0,13** (tức cứu ~70–115 dòng).
* **Rủi ro & Lỗi im lặng:**
  * *Rủi ro chính:* Thực thể OSM (`place=hamlet` hoặc tên chung cư) bị gắn nhầm tọa độ hoặc trùng tên trong cùng xã mới (VD: *Tân Lập*, *Khu phố 2*). Nếu không kiểm tra tính duy nhất trong xã mới, sẽ tạo lỗi câu đơn im lặng.
  * *Giảm thiểu:* Bắt buộc đối chiếu điểm OSM phải nằm trong đa giác xã mới (có đệm 100 m) và đếm số phường cũ trùng tên trong bảng sáp nhập trước khi chốt.
* **Đánh giá:** Cổng không nhãn (tỷ lệ phủ tăng trên phân tầng không đường, tỷ lệ trùng tên bị chặn về tập 2–3) + LOSO trên 6 nguồn (đặc biệt theo dõi C1 có 30,8% xã và TB729 nhiều thôn/xóm).

#### Phương án 2 (Hạng 2): Tái tạo ranh giới Voronoi ràng buộc từ điểm OSM lịch sử + Sửa lệch đường & Phát hiện bất thường GADM 4.1
* **Cơ chế:**
  1. **Vá đa giác thiếu (50 phường cũ + 9 xã mới):** Với các xã mới có đa giác nhưng thiếu một hoặc nhiều đa giác GADM 4.1 bên trong, lấy tập điểm neo lịch sử OSM (`addr:ward` trước 07/2025 + điểm POI có tên phường cũ rõ ràng) để dựng **Voronoi ràng buộc** cắt bên trong đa giác xã mới. Với 9 xã mới thiếu đa giác, lấy hợp (union) hình học GADM của các phường cũ thành phần (từ bảng sáp nhập).
  2. **Sửa lệch đường ngoài phường mới (39 dòng):** Mở rộng tìm kiếm đoạn đường OSM trong vùng đệm `B = 100 m` quanh đa giác xã mới kết hợp chuẩn hóa tên đường + khớp mờ có kiểm soát (`Jaro-Winkler ≥ 0,90` sau khi bỏ tiền tố *Đường/Phố/TL/QL/ĐT*).
  3. **Bản đồ bất thường GADM 4.1 (giảm 23/58 lỗi G4):** Tính chỉ số bất đồng thuận giữa đa giác GADM và cụm điểm neo OSM lịch sử; gắn cờ vùng biên bất thường (vùng đệm quanh cạnh đa giác GADM nơi tỷ lệ điểm neo mâu thuẫn vượt ngưỡng).
* **Điều chỉnh VN:** Tách tiền tố giao thông đặc thù (`QL., ĐT., TL., Hương lộ, Liên xã, Đường số`) trước khi tính tương đồng chuỗi; xử lý phường đánh số (Phường 1–15 TP.HCM) tuyệt đối không dùng fuzzy matching số (`Phường 1` ≠ `Phường 11`).
* **Dữ liệu cần:** Có sẵn 100% (`shapely 2.x`, `pandas`, OSM full-history, GADM 4.1, đa giác 3.321 xã mới).
* **Ước tác động trên A24:** Chạm trực tiếp 50 dòng `Thiếu đa giác phường cũ`, 39 dòng `Đường không nằm trong phường mới`, 9 dòng `Phường mới thiếu đa giác` (tổng 98 dòng = 11,2%), đồng thời hạ rủi ro cho nhóm lỗi `đa giác khớp tên` (23/58 lỗi G4). Dự kiến tăng độ phủ thực dụng **+0,06 đến +0,10**.
* **Rủi ro & Lỗi im lặng:**
  * *Rủi ro chính:* Voronoi từ điểm neo thưa ở nông thôn có thể vẽ sai ranh giới chia đôi xã cũ → tạo câu đơn sai im lặng.
  * *Giảm thiểu:* Chỉ dùng Voronoi cho nội suy phường cũ khi mỗi phường thành phần có ≥ `N_min = 5` điểm neo sạch phân tách không gian rõ; nếu điểm rơi vào dải biên Voronoi (khoảng cách tới ranh giới Voronoi < `150 m`), bắt buộc trả về **Tập 2 phường** thay vì câu đơn.
* **Đánh giá:** Kiểm tra hồi cứu trên các phường *đã có* GADM chuẩn bằng cách giả lập xóa đa giác 1 phường rồi đo IoU/độ chính xác phục hồi; sau đó chạy cổng không nhãn + LOSO toàn hệ.

#### Phương án 3 (Hạng 3): Xếp hạng cặp ứng viên giám sát yếu + Nội suy số nhà theo neo thực tế (hiệu chỉnh TT 08/2024) + Selective Margin
* **Cơ chế:**
  1. **Trục đường liên tục & Nội suy neo thực tế:** Nối các `way` OSM cùng tên trong phạm vi xã mới thành trục `LineString` chính (linear referencing bằng `shapely.line_locate_point`); trích xuất số nhà gốc (mặt tiền/ngõ) và đối chiếu các điểm `addr:housenumber` trong OSM full-history. Nếu trục đường có ≥ 2 neo hợp lệ, nội suy vị trí tương đối theo đoạn tuyến tính giữa hai neo gần nhất; nếu thiếu neo, chỉ dùng chiều Bắc→Nam / Đông→Tây của Thông tư 08/2024 làm *đặc trưng yếu*.
  2. **Bộ xếp hạng cặp ứng viên (Pairwise Ranker trên PyTorch CPU):** Cho mỗi ca `Tập ≥ 2` hoặc `Đường chạm ≥ 4 phường`, sinh bộ đặc trưng ứng viên phường cũ `w_i`: tỷ lệ chiều dài đường, khoảng cách tới điểm nội suy (nếu có), khoảng cách tới neo `addr:housenumber` cùng tính chẵn/lẻ gần nhất, mật độ điểm `addr:*` và POI OSM trên đoạn đường thuộc `w_i`, số lượng hẻm/ngõ OSM mang số lân cận trong `w_i`, cờ đô thị lớn (TP.HCM/HN).
  3. **Giám sát yếu + Selective Margin:** Huấn luyện trên cặp từ 2.944 mẫu gốc (theo cơ chế LOSO) kết hợp cặp nhãn yếu tạo từ các node `addr:*` trong OSM full-history có `addr:street` + `addr:subdistrict` nằm trên đường đi qua nhiều phường (lọc chống rò rỉ tọa độ/chuỗi với 2.944 mẫu). Chỉ nâng lên **Câu đơn** khi `p(w_1) - p(w_2) ≥ θ_margin`.
* **Điều chỉnh VN:** Bộ trích xuất số nhà xử lý được `12A`, `12/34/5`, `số 5 ngõ 120`, `Lô B2`; không ép chẵn/lẻ làm điều kiện loại trừ vì thực tế nhiều ngõ/khu tái định cư đánh số liên tiếp hoặc giữ chiều cũ theo TT 08/2024.
* **Dữ liệu cần:** Có sẵn 100% (`PyTorch`, `shapely 2.x`, `pandas`, 2.944 cặp đã kiểm, OSM full-history).
* **Ước tác động trên A24:** Chạm 175 dòng `Tập ≥ 2 chứa đáp án` + 11 dòng `Đường chạm ≥ 4 phường` (186 dòng = 21,3%). Vì tập này *đã chứa* đáp án đúng (95,2% gộp, 96,7% A24), độ phủ tổng không tăng thêm nhiều nếu giữ tập, **nhưng tỷ lệ câu đơn tăng mạnh (+0,05 đến +0,09 câu đơn)**, tức nâng chất lượng quyết định thực tế cho người dùng cuối mà vẫn giữ precision ≥ 0,90.
* **Rủi ro & Lỗi im lặng:**
  * *Rủi ro chính:* Rò rỉ đặc thù ngân hàng (A15/A19/A24/C1/S3 có mật độ ở mặt phố lớn khác trụ sở xã TB729) dẫn đến học vẹt độ nổi tiếng của phường trung tâm; hoặc lặp lại lỗi của R4-77 nếu `θ_margin` quá lỏng.
  * *Giảm thiểu:* Cấm đưa `ward_id` hoặc `prior_frequency` của tập ngân hàng vào đặc trưng; bắt buộc chuẩn hóa chéo nguồn qua LOSO và đặt ngưỡng precision mục tiêu của phần nâng cấp riêng là **≥ 0,91**.
* **Đánh giá:** LOSO 6 nguồn (đặc biệt kiểm tra chuyển giao từ ngân hàng sang TB729 và ngược lại); báo cáo riêng **Precision của phần mới nâng cấp** (không chỉ precision gộp chung vốn bị pha loãng bởi câu đơn dễ ban đầu).

#### Phương án 4 (Hạng 4): Hiệu chuẩn chọn lọc nhận thức rủi ro hình học (Risk-Aware Selective Gate)
* **Cơ chế:** Thay vì áp dụng Mondrian đồng loạt lên toàn hệ như R5-15 (mất 0,049 độ phủ), xây dựng bộ tính điểm rủi ro `R(x)` cho các ca đang được gán `Câu đơn`: dựa trên (i) cờ vùng biên GADM bất thường (từ PA2), (ii) nguồn chứng cứ đơn độc (điểm chỉ mục OSM không có hình học đường xác nhận — 9/58 lỗi G4), (iii) mức độ sát ngưỡng τ = 0,15 ở các đường nội thành TP.HCM/HN. Hạ cấp ~5–7% câu đơn có `R(x)` cao nhất về `Tập 2 phường`, giải phóng ngân sách sai số để PA1–PA3 mở rộng độ phủ mà tổng precision câu đơn vẫn ≥ 0,90.
* **Điều chỉnh VN:** Áp ngưỡng rủi ro chặt hơn riêng cho phân khu TP.HCM và Hà Nội (nơi chiếm 21/28 lỗi đơn trên A24, độ chính xác hiện tại chỉ 0,868 và 0,836).
* **Dữ liệu cần:** Có sẵn 100%.
* **Ước tác động:** Không tăng trực tiếp độ phủ thô, nhưng đóng vai trò bộ điều phối giữ precision ≥ 0,90 trên TP.HCM/HN và cân bằng đánh đổi khi ghép PA1–PA3.
* **Rủi ro:** Nếu ngưỡng `R(x)` quá nhạy sẽ lặp lại nhược điểm của R5-15 (mất độ phủ thông tin vô ích). Cần tối ưu đường cong Risk-Coverage trong LOSO.

#### Phương án 5 (Hạng 5): Tích hợp Google Open Buildings v3 + Overture Maps Transportation
* **Cơ chế:**
  1. Dùng đa giác công trình **Google Open Buildings v3** tính mật độ xây dựng dọc theo từng đoạn đường (chia đường thành các đoạn 50 m, đếm số mái nhà hai bên đường trong đệm 40 m). Trong bài toán `Tập ≥ 2`, nội suy số nhà theo **hàm phân bố tích lũy số công trình (building-weighted interpolation)** thay vì đều theo mét dài; đồng thời tạo cụm mật độ nhà ở nông thôn hỗ trợ định vị thôn/xóm.
  2. Dùng **Overture Transportation** (chuẩn Segments/Connectors có hợp nhất TomTom + OSM) bổ sung hình học cho 38 dòng `Không có hình học đường`.
* **Điều chỉnh VN:** Lọc công trình nhỏ lẻ/nhà xưởng nông nghiệp (diện tích quá lớn > 1.000 m² ở KCN hoặc quá nhỏ < 15 m²) khỏi mật độ đánh số nhà dân cư.
* **Dữ liệu cần:** Cần xin phép tải bộ dữ liệu GeoParquet/CSV Việt Nam từ Google Open Buildings v3 và Overture Maps (miễn phí, giấy phép mở).
* **Ước tác động trên A24:** Vá phần lớn trong 38 dòng `Không có hình học đường` (+0,03 đến +0,04 độ phủ) và tăng độ chính xác nội suy trong 175 dòng `Tập ≥ 2`.
* **Rủi ro:** Đường ở Overture có thuộc tính tên đường lệch chuẩn hoặc thiếu dấu tiếng Việt từ nguồn bên thứ ba → cần qua cùng bộ chuẩn hóa tên đường của PA2.

#### Phương án 6 (Hạng 6): Gazetteer thôn/ấp/bản đa nguồn (QĐ 612 + GeoNames + nguồn tỉnh)
* **Cơ chế:** Hợp nhất **QĐ 612/QĐ-UBDT** (13.222 thôn đặc biệt khó khăn vùng DTTS & miền núi kèm xã/huyện trước sáp nhập), **GeoNames** (`PPL`/`PPLX`), và danh mục thôn/xóm/ấp từ cổng thông tin tỉnh thành một bảng tra cứu chuẩn `(tên_thôn_chuẩn, loại_đơn_vị, xã_cũ_id, xã_mới_id)`.
* **Điều chỉnh VN:** Phải ghép theo khóa kép `(xã_mới_id, tên_thôn_chuẩn)` và lưu ý lịch sử đổi tên/sáp nhập thôn cấp dưới xã từ 2018–2024 (Điều 2 QĐ 612). Áp dụng chặt quy tắc "chỉ câu đơn nếu ánh xạ 1-1 trong xã mới".
* **Dữ liệu cần:** Cần xin phép tải GeoNames / chờ phê duyệt dữ liệu QĐ 612 & nguồn tỉnh.
* **Ước tác động trên A24:** Chạm phần còn lại trong 98 dòng `thôn/ấp/KDC` mà OSM bỏ sót (đặc biệt vùng sâu vùng xa ít cộng tác viên OSM), tăng độ phủ **+0,04 đến +0,07** ở tập nông thôn.
* **Rủi ro:** Danh sách QĐ 612 chỉ phủ vùng đặc biệt khó khăn (41 tỉnh), không phủ đồng bằng/thành thị; dễ quá khớp nếu dùng nguồn không đồng nhất thời điểm với bảng sáp nhập 07/2025.

#### Phương án 7 (Hạng 7): Tầng hai LLM cục bộ (≤ 7B–8B 4-bit) + Closed-World RAG có từ chối
* **Cơ chế:** Dựa trên *RACCOON* (Lin et al., 2025), chỉ chạy cho các ca Tầng 1 từ chối (nhất là 70 dòng `khác` không đường và chuỗi mô tả dài tự do). Truy xuất top-10 thực thể OSM/gazetteer nằm trong xã mới (kèm tên, loại, tọa độ, khoảng cách tới ranh giới các phường cũ) đưa vào LLM cục bộ lượng tử hóa 4-bit trên GPU 16 GB. Yêu cầu đầu ra có cấu trúc JSON kèm `evidence_entity_id`; áp đặt bộ lọc hậu kiểm xác nhận ID có tồn tại trong ngữ cảnh và nhất quán với bảng sáp nhập.
* **Điều chỉnh VN:** Prompt hệ thống khóa cứng quy tắc về danh pháp Việt Nam (không suy diễn tên dự án/ngân hàng là tên phường; hiểu viết tắt *KĐT, KCN, QL, TL, KP, ấp*).
* **Dữ liệu cần:** Cần xin phép tải trọng số LLM mã nguồn mở + thư viện suy luận (`transformers`/`bitsandbytes` hoặc `llama-cpp-python`).
* **Ước tác động trên A24:** +0,02 đến +0,05 trên nhóm khó/tự do, nhưng tốc độ chậm hơn đáng kể so với Tầng 1 và cần kiểm soát chặt ảo giác.
* **Rủi ro:** Lỗi im lặng do LLM tự hợp lý hóa bằng chứng yếu thành câu đơn tự tin giả. Bắt buộc phải chạy qua cổng từ chối (chỉ lấy câu đơn khi ≥ 2 bằng chứng truy xuất đồng thuận hoặc xác suất log-prob vượt ngưỡng hiệu chuẩn LOSO).

---

## 4. Đặc tả hiện thực cho 3 phương án đứng đầu (sẵn sàng cho kỹ sư triển khai)

### Đặc tả Phương án 1: OSM Full-History + Lớp Địa danh dưới xã + PhoBERT-CRF

#### 1. Đầu vào & Đầu ra
* **Đầu vào:**
  * `records`: bảng địa chỉ đầu vào (`id`, `raw_address`, `new_ward_id`, `province_id`).
  * `phobert_spans`: đầu ra PhoBERT-CRF gồm danh sách token/span đã gán nhãn (`HOUSE_NUM`, `ALLEY`, `STREET`, `HAMLET_UNIT`, `PROJECT_OR_BUILDING`, `NEW_WARD`, `PROVINCE`).
  * `osm_history.osh.pbf`: tệp lịch sử OSM VN đến 09/2026.
  * `merge_table`: ánh xạ `new_ward_id -> list[old_ward_id]`.
  * `ward_polygons`: đa giác 3.321 xã mới và đa giác GADM 4.1 phường cũ.
* **Đầu ra:** Mở rộng bản ghi đầu ra của Tầng 1 hiện tại:
  * `candidate_wards: list[str]`, `decision_type ∈ {SINGLE, SET, ABSTAIN}`, `evidence_layer ∈ {STREET, STREET_HIST, SUBWARD_PLACE, B1_BLOCK, PLACE, NONE}`, `evidence_ids: list[str]`, `audit_flags: list[str]`.

#### 2. Thuật toán từng bước
* **Bước 1 — Tiền xử lý chỉ mục lịch sử OSM (offline, 1 lần, lưu `.parquet`):**
  1. Dùng `osmium.SimpleHandler` với `locations=True` đọc `.osh.pbf`, giữ lại 2 lát cắt: `(a)` lát cắt *pre-merger* (`timestamp < 2025-07-01T00:00:00Z`, lấy phiên bản cuối cùng trước mốc này chưa bị `deleted=True`) và `(b)` lát cắt *current* (`09/2026`).
  2. Trích xuất 3 bảng thực thể dạng GeoParquet (`pyarrow` + `shapely.wkb`):
     * `osm_hist_addr`: node/way có `addr:subdistrict` hoặc `addr:ward` (trước 07/2025) kèm `addr:street`, `addr:housenumber`, tọa độ tâm `geom`.
     * `osm_roads_expanded`: `highway=*` kèm tất cả các thẻ `name`, `old_name`, `alt_name`, `short_name` từ cả 2 lát cắt.
     * `osm_subward_places`: node/polygon có `place ∈ {hamlet, village, isolated_dwelling, neighbourhood, quarter, suburb, locality}` HOẶC `landuse ∈ {residential, industrial}` / `amenity ∈ {marketplace, school, hospital}` / `building=apartments` có `name`/`old_name`.
  3. Gán spatial join mỗi thực thể vào `new_ward_id` (đa giác xã mới + buffer `100 m`) và `old_ward_id` (đa giác GADM 4.1). Tạo cột `norm_name` bằng hàm `normalize_vn(s)`.
* **Bước 2 — Hàm chuẩn hóa tiếng Việt `normalize_vn(text, strip_prefix_type)`:**
  1. Chuẩn hóa Unicode NFC, hạ chữ thường.
  2. Chuẩn hóa bộ dấu thanh cũ→mới (`oà→òa`, `oá→óa`, `oả→ỏa`, `oã→õa`, `oạ→ọa`, `uỳ→ùy`, `uý→úy`, `uỷ→ủy`, `uỹ→ũy`, `uỵ→ụy`, `qui→quy`).
  3. Bung viết tắt theo từ điển cố định dựa vào ngữ cảnh đầu cụm từ: `kp.`→`khu phố`, `tdp.`→`tổ dân phố`, `p.`→`phường`, `x.`→`xã`, `tt.`→`thị trấn`, `kđt`→`khu đô thị`, `kcn`→`khu công nghiệp`, `ql`→`quốc lộ`, `tl`/`đt`→`tỉnh lộ`/`đường tỉnh`.
  4. Lưu đồng thời 2 khóa: `key_accented` (có dấu đã chuẩn hóa) và `key_unaccented` (bỏ dấu thanh/mũ).
* **Bước 3 — Suy luận trực tuyến cho các ca chưa giải ở lớp `STREET`:**
  1. Nếu lớp `STREET` gốc không tìm thấy đường, tra cứu tiếp trên `osm_roads_expanded` bằng khóa `(new_ward_id, norm(STREET))` qua `old_name` / `alt_name` hoặc `key_unaccented` (chỉ chấp nhận `key_unaccented` khi khớp duy nhất 1 tên đường trong xã mới đó, tránh nhầm tên). Nếu khớp → chuyển về luồng đánh giá hình học `STREET` hiện tại (`evidence_layer = STREET_HIST`).
  2. Nếu vẫn trống hoặc địa chỉ không có `STREET`:
     * **Nhánh A (Thôn/Ấp/Khu phố — `HAMLET_UNIT`):** Trích chuỗi `h` từ PhoBERT-CRF. Tra `osm_subward_places` trong `new_ward_id` có `place ∈ {hamlet, village, isolated_dwelling, neighbourhood, quarter}` khớp `key_accented(h)`.
       * Lấy tập `W_geom`: các `old_ward_id` chứa tọa độ các điểm khớp.
       * Giao `W_geom` với `merge_table[new_ward_id]`.
       * **Đồng thời** kiểm tra `gazetteer` đa phiên bản trong phạm vi `merge_table[new_ward_id]` xem tên `h` có xuất hiện dưới dạng tên chính/tên cũ ở phường khác không (`W_lex`). Lấy `W = W_geom ∪ W_lex` (nếu `W_lex` rỗng thì lấy `W_geom`).
       * Nếu `|W| == 1` và có bằng chứng hình học xác nhận trong xã mới → `SINGLE` (`SUBWARD_PLACE`). Nếu `2 ≤ |W| ≤ 3` → `SET`. Ngược lại → `ABSTAIN`.
     * **Nhánh B (Dự án / Tòa nhà / KCN — `PROJECT_OR_BUILDING`):** Tuyệt đối KHÔNG khớp tên vào tên phường cũ (B1-BLOCK). Chỉ tra `osm_subward_places` có `landuse=industrial/residential` hoặc `building/amenity/name` khớp trong `new_ward_id`. Nếu tọa độ đối tượng nằm hoàn toàn trong 1 đa giác phường cũ (khoảng cách tới ranh giới GADM > `100 m`) → `SINGLE` (`SUBWARD_PLACE`); nếu giao 2–3 đa giác hoặc sát biên → `SET`.

#### 3. Tham số cố định trước
* Mốc cắt lịch sử OSM: `2025-07-01T00:00:00Z`.
* Buffer kiểm tra ranh giới xã mới: `100 m` (hệ tọa độ mét EPSG:3405 / VN-2000 UTM hoặc chiếu nội bộ theo múi).
* Khoảng cách tối thiểu vào sâu trong đa giác GADM để cấp `SINGLE` cho POI/tòa nhà/KCN: `100 m`.
* Ngưỡng chấp nhận `key_unaccented`: chỉ khi số lượng thực thể phân biệt khớp trong cùng `new_ward_id` bằng `1`.

#### 4. Kiểm thử & Thước đo
* **Unit tests bắt buộc:** (1) `Hoà` vs `Hòa`, `Qui Nhơn` vs `Quy Nhơn`; (2) `KĐT Vinhome Grand Park` không kích hoạt B1-BLOCK vào phường cũ trùng tên; (3) `Thôn 1` trùng ở 2 xã cũ thuộc cùng 1 xã mới phải trả `SET`, không trả `SINGLE`; (4) đường bị đổi tên/xóa `addr:ward` sau 07/2025 được khôi phục từ `.osh.pbf`.
* **Cổng đếm không nhãn:** Kiểm tra trên toàn bộ tập đầu vào: tỷ lệ câu đơn từ `SUBWARD_PLACE` trùng nhau không vượt 1% tổng các ca không có tên đường nếu `|W_lex| > 1`; 0% thực thể `PROJECT_OR_BUILDING` đi qua nhánh B1-BLOCK.
* **LOSO:** Đánh giá tăng độ phủ và giữ precision câu đơn ≥ 0,90 trên từng nguồn (nhất là TB729 và C1).

---

### Đặc tả Phương án 2: Tái tạo ranh giới Voronoi ràng buộc + Sửa lệch đường + Cờ bất thường GADM

#### 1. Đầu vào & Đầu ra
* **Đầu vào:** `osm_hist_addr` (từ PA1), `gadm_old_polys` (đa giác GADM 4.1), `new_ward_polys` (3.321 xã mới), `merge_table`, `osm_roads_expanded`.
* **Đầu ra:**
  * `repaired_old_polys`: bảng đa giác phường cũ đã bổ sung phần thiếu và gắn thuộc tính `poly_source ∈ {GADM, VORONOI_RECON, MERGE_SINGLE}`.
  * `gadm_anomaly_zones`: đa giác vùng biên bất thường của mỗi phường cũ.
  * `road_match_candidates`: danh sách đường khớp có đệm không gian và cờ rủi ro biên.

#### 2. Thuật toán từng bước
* **Bước 1 — Vá 9 xã mới thiếu đa giác:** Với mỗi `new_ward_id` thiếu trong `new_ward_polys`, lấy hợp `unary_union` các `gadm_old_polys` thuộc `merge_table[new_ward_id]` nếu ≥ 80% số phường thành phần có hình học; đánh dấu `is_reconstructed=True`.
* **Bước 2 — Đánh giá bất đồng thuận GADM vs Điểm lịch sử OSM (offline):**
  1. Với mỗi `old_ward_id` có trong GADM, tìm tập điểm neo sạch `P_osm(old_ward_id)` từ `osm_hist_addr` (điểm có `addr:ward` khớp chính xác tên phường cũ thuộc cùng tỉnh/xã mới trước 07/2025).
  2. Tính `discordant_rate(old_ward_id)`: tỷ lệ điểm `P_osm(old_ward_id)` rơi **ra ngoài** đa giác `gadm_old_polys[old_ward_id]` (nhưng vẫn nằm trong `new_ward_polys[new_ward_id]`).
  3. Tạo `gadm_anomaly_zones`: nếu `|P_osm| ≥ 10` và `discordant_rate > 0,15`, dựng dải đệm `buffer(boundary(gadm), 150 m)` kết hợp với vỏ bao lồi (`convex_hull` hoặc `concave_hull` của các điểm bất đồng thuận) làm vùng cảnh báo lệch ranh giới. Đồng thời đánh dấu vùng GADM tràn ra ngoài `new_ward_polys` (> 15% diện tích) là vùng bất thường.
* **Bước 3 — Tái tạo đa giác phường cũ bị thiếu (50 dòng A24) bằng Voronoi ràng buộc:**
  1. Xác định các `new_ward_id` có ít nhất 1 `old_ward_id` thiếu đa giác GADM.
  2. Nếu `merge_table[new_ward_id]` chỉ có 1 phường cũ → gán nguyên `new_ward_polys[new_ward_id]` (`MERGE_SINGLE`).
  3. Nếu có `k ≥ 2` phường cũ: lấy tập điểm neo `P_all = ⋃ P_osm(w_i)` nằm bên trong `new_ward_polys[new_ward_id]`.
     * Kiểm tra điều kiện đủ: mọi phường thiếu hình học phải có ít nhất `N_min = 5` điểm neo.
     * Dựng `shapely.voronoi_polygons(MultiPoint(P_all))`, gán nhãn mỗi ô Voronoi theo nhãn điểm sinh, hợp nhất (`unary_union`) các ô cùng `old_ward_id`, và cắt giao (`intersection`) với `new_ward_polys[new_ward_id]` (trừ phần đã thuộc đa giác GADM tin cậy nếu chọn chế độ vá từng phần, hoặc tái tạo toàn bộ nội bộ xã mới khi GADM bị thiếu nhiều).
     * Dựng `voronoi_uncertainty_strip = buffer(internal_voronoi_boundaries, 150 m)`. Mọi điểm/đoạn đường chỉ chạm vào dải này bị hạ độ tin cậy từ `SINGLE` xuống `SET` (2 phường giáp ranh).
* **Bước 4 — Tìm kiếm đường lệch tên/ngoài ranh giới (39 dòng A24):**
  1. Với địa chỉ có tên đường `s` nhưng đoạn đường trùng tên không cắt `new_ward_polys[new_ward_id]`, mở rộng truy vấn trên `STRtree(osm_roads_expanded)` trong `buffer(new_ward_polys[new_ward_id], 120 m)`.
  2. Nếu không khớp tên chính xác sau `normalize_vn`, chạy đối sánh mờ *có cấu trúc*: tách bỏ tiền tố (`đường, phố, đại lộ, ql, đt, tl`), kiểm tra điều kiện chặn số (nếu có số trong tên đường như *Đường 3/2*, *Khu phố 4*, *Đường số 7* thì **tất cả token số phải khớp 100%**), sau đó mới xét `Jaro-Winkler ≥ 0,90` trên phần tên chữ (chỉ nhận nếu khớp duy nhất 1 tên đường trong vùng đệm).
  3. Tính giao hình học của đoạn đường tìm được với `repaired_old_polys` (đã bao gồm vùng đệm đường giáp ranh `30 m` quanh đường để bắt đường làm ranh giới hành chính).

#### 3. Tham số cố định trước
* `N_min = 5` điểm neo lịch sử OSM mỗi phường cũ trước khi dựng Voronoi.
* Bề rộng dải bất định biên Voronoi: `150 m`.
* Ngưỡng cờ bất thường GADM: `|P_osm| ≥ 10` và `discordant_rate > 0,15`; vùng đệm bất thường quanh ranh giới GADM: `150 m`.
* Đệm tìm đường ngoài đa giác xã mới: `120 m`; đệm tính chạm phường cho đường ranh giới: `30 m`.
* Ngưỡng Jaro-Winkler: `0,90` (với khóa cứng khớp 100% token số và không áp dụng cho phường đánh số).

#### 4. Kiểm thử & Thước đo
* **Kiểm thử tổng hợp không nhãn (Mask-and-Recover):** Chọn 50 xã mới đã có đủ GADM chuẩn và có ≥ 5 điểm OSM mỗi phường cũ; che (mask) đa giác GADM của 1–2 phường cũ bên trong rồi chạy Voronoi tái tạo, đo tỷ lệ phục hồi đúng phường cho các đoạn đường và điểm `addr:*` giữ lại (yêu cầu IoU hoặc độ chính xác gán nhãn điểm ≥ 0,88 ngoài dải 150 m).
* **Cổng không nhãn:** Kiểm tra phân bố diện tích đa giác tái tạo không có mảnh cực nhỏ (`< 0,01 km²`); tỷ lệ đường lệch tìm thấy trong đệm 120 m khớp đúng tỉnh/xã kế cận.
* **LOSO:** Đánh giá riêng trên nhóm TP.HCM/Hà Nội (giảm lỗi GADM 23/58) và nhóm 50+39+9 dòng thiếu/lệch của A24.

---

### Đặc tả Phương án 3: Bộ xếp hạng cặp ứng viên giám sát yếu + Nội suy neo thực tế TT 08/2024 + Selective Margin

#### 1. Đầu vào & Đầu ra
* **Đầu vào:**
  * Các ca có tập ứng viên từ Tầng 1 kích thước `2 ≤ |C| ≤ k_max` (mặc định `k_max = 6`, gồm cả `Tập ≥ 2` và `Đường chạm ≥ 4 phường`).
  * `road_geom`: trục `LineString` hợp nhất của tên đường trong `new_ward_id`.
  * `house_num_parsed`: `(main_num: int, sub_nums: list[int], is_alley: bool, alley_num: int | None)` trích từ PhoBERT-CRF + regex số nhà VN.
  * `osm_hist_addr` & `osm_subward_places` (điểm neo số nhà và POI/ngõ trên cùng trục đường).
* **Đầu ra:**
  * Điểm xác suất đã hiệu chuẩn `p_i` cho từng ứng viên `w_i ∈ C`.
  * Quyết định chọn lọc: nếu `p_(1) - p_(2) ≥ θ_margin` (và `p_(1) ≥ θ_min`) → nâng thành `SINGLE` (`w_(1)`); ngược lại giữ nguyên `SET` gồm top-2/top-3 ứng viên bao phủ ≥ `0,95` khối lượng xác suất.

#### 2. Thuật toán từng bước
* **Bước 1 — Trích xuất số nhà & Ghép trục đường:**
  1. Regex chuẩn hóa số nhà VN:
     * Dạng `123A` → `main_num = 123`.
     * Dạng `123/45` hoặc `123/45/6` → `main_num = 123` (mặt tiền đầu hẻm), `is_alley = True`.
     * Dạng `Số 12 ngõ 345` → nếu tìm thấy `ngõ 345` trong OSM thì ưu tiên đối chiếu hình học ngõ; nếu không thì `main_num = 345` (vị trí cửa ngõ trên trục đường chính).
  2. Gộp các `way` OSM cùng tên đường trong `new_ward_id` thành chuỗi trục đường liên tục (bỏ qua nhánh hẻm cụt ngắn < 50 m khi dựng trục chính; giữ nhánh hẻm để đếm mật độ hẻm theo phường). Chiếu các điểm `addr:housenumber` trên trục đường sang tọa độ 1 chiều `s ∈ [0, L]` (mét từ đầu đường quy ước).
* **Bước 2 — Nội suy vị trí theo neo thực tế + hiệu chỉnh TT 08/2024:**
  1. Thu thập các neo `(s_j, num_j, parity_j)` từ `osm_hist_addr` trên trục đường (lọc ngoại lai theo thứ tự đơn điệu bằng thuật toán *Longest Increasing/Decreasing Subsequence* hoặc RANSAC tuyến tính 1D để loại điểm gắn sai tên đường).
  2. **Trường hợp ≥ 2 neo cùng chẵn/lẻ (hoặc ≥ 3 neo tổng hợp):** Nội suy từng đoạn tuyến tính tìm vị trí dự đoán `s_hat` của `main_num` (cắt ở `[0, L]`), kèm khoảng bất định `σ_interp` (tăng theo khoảng cách tới hai neo kề).
  3. **Trường hợp < 2 neo:** Không nội suy tọa độ cứng; chỉ tính vị trí tương đối theo chiều quy định của Thông tư 08/2024 (Bắc→Nam, Đông→Tây, hoặc hướng tâm từ tâm tỉnh/đô thị ra ngoài) và gắn cờ `has_anchor = 0`.
* **Bước 3 — Vector đặc trưng cho mỗi cặp `(địa chỉ x, ứng viên w_i ∈ C)` (hoàn toàn bất biến với tên nguồn/ID phường):**
  1. `len_frac`: tỷ lệ chiều dài trục đường nằm trong `w_i`.
  2. `anchor_vote_frac`: tỷ lệ điểm neo `addr:housenumber` gần `main_num` nhất (k-NN với k=3 theo `|num_j - main_num|`) nằm trong `w_i`.
  3. `parity_anchor_dist`: khoảng cách đại số chuẩn hóa giữa `main_num` và neo cùng tính chẵn/lẻ gần nhất nằm trong `w_i` (đặt giá trị thiếu + cờ missing nếu không có neo).
  4. `interp_in_ward`: xác suất khối chuẩn `N(s_hat, σ_interp)` nằm trên phần trục đường thuộc `w_i` (bằng 0 nếu `has_anchor == 0`).
  5. `tt08_dir_score`: độ phù hợp vị trí `w_i` theo chiều tăng số nhà Thông tư 08/2024 (chỉ dùng như feature mềm).
  6. `osm_addr_density` & `osm_poi_density`: mật độ điểm `addr:*` và POI OSM trên đoạn đường thuộc `w_i` (chuẩn hóa tổng bằng 1 trong tập `C`).
  7. `alley_match_score`: nếu địa chỉ có ngõ/hẻm/tòa nhà phụ, kiểm tra khớp chuỗi tên ngõ/tòa nhà trong đệm `150 m` quanh đoạn đường thuộc `w_i`.
  8. `is_major_city`: cờ `{0, 1}` cho TP.HCM/Hà Nội (cho phép mô hình học ngưỡng biên khác nhau ở đô thị lớn).
  9. `cand_size`: `|C|` (để phân biệt cặp 2 phường với đường chạm ≥ 4 phường).
* **Bước 4 — Tạo tập huấn luyện giám sát yếu & Huấn luyện Pairwise Ranker trên PyTorch:**
  1. **Tập nhãn yếu (`D_weak`):** Từ `osm_hist_addr`, lấy các điểm có đủ `(addr:street, addr:housenumber, addr:ward)` nằm trên các đường đi qua `2..5` phường cũ. **Loại bỏ hoàn toàn** mọi đường/tên phố trùng với địa chỉ trong fold kiểm định khi chạy thí nghiệm hoặc mọi điểm nằm trong bán kính `50 m` của 2.944 mẫu phát triển để chống rò rỉ tuyệt đối.
  2. **Tập chuẩn (`D_gold`):** Các ca trong 5 nguồn huấn luyện (của vòng LOSO hiện tại) rơi vào `Tập ≥ 2` hoặc `Đường ≥ 4 phường` (có đáp án đúng thuộc `C`). Trọng số mẫu: `weight(D_gold) = 1,0`, `weight(D_weak) = 0,25` (hoặc học tỷ lệ tin cậy kiểu nhãn yếu).
  3. **Mô hình (`PairwiseScorer` trong PyTorch CPU):** Mạng 2 lớp nhỏ `Linear(d, 16) -> ReLU -> Dropout(0.1) -> Linear(16, 1)` (hoặc `Linear(d, 1)` logistic đa thức theo nhóm `softmax(scores_C)` tối ưu hàm mất mát Cross-Entropy trên tập ứng viên `C`, kèm L2 weight decay). Trên CPU, huấn luyện < 10 giây.
* **Bước 5 — Hiệu chuẩn ngưỡng chọn lọc (`Selective Margin` trong LOSO):**
  * Dùng dự đoán out-of-fold trên 5 nguồn train để quét `θ_margin ∈ [0.10, 0.70]` (bước `0.02`). Chọn `θ_margin*` nhỏ nhất sao cho **precision riêng của nhóm được nâng cấp (`Tập ≥ 2 → SINGLE`) đạt ≥ 0,91** (có đệm an toàn trên ngưỡng `0,90` của bài toán). Khóa cứng `θ_margin*` trước khi đánh giá trên nguồn thứ 6 bị giữ lại.

#### 3. Tham số cố định trước
* `k_max = 6` ứng viên; bỏ qua nhánh hẻm < `50 m` khi dựng trục chính.
* Số neo tối thiểu để nội suy: `2` neo cùng tính chẵn/lẻ hoặc `3` neo tổng hợp trên trục đường.
* Trọng số mẫu yếu: `w_weak = 0,25`; L2 regularization `weight_decay = 1e-2`; learning rate `1e-3`, tối đa `100` epochs với early stopping trên validation nội bộ.
* Ràng buộc chọn ngưỡng mục tiêu trên tập train LOSO: `Precision(upgraded_singles) ≥ 0,91`.

#### 4. Kiểm thử & Thước đo
* **Unit tests:** (1) Số phụ `12/3/5` tách đúng `main_num = 12`; (2) Trục đường bị đứt đoạn trên OSM được nối đúng thứ tự chiều; (3) Đường không có neo nào chỉ trả `has_anchor = 0`, không nội suy ảo; (4) Không cho phép `ward_id` hay `source_id` lọt vào ma trận đặc trưng `X`.
* **Cổng không nhãn:** Trên tập không nhãn, kiểm tra tỷ lệ ca `Tập ≥ 2` được nâng lên `SINGLE` phải nằm trong dải kỳ vọng (`15%–45%`), không nâng cấp 100% ca (dấu hiệu lỗi margin); kiểm tra độ ổn định thứ tự xếp hạng khi đảo chiều đường ngẫu nhiên đối với ca có neo thực tế.
* **Thước đo đánh giá (LOSO 6 nguồn):**
  * **Thước đo bắt buộc riêng cho PA3:** `Upgraded_Precision` (chỉ tính trên các ca được PA3 chuyển từ `SET → SINGLE`) phải ≥ `0,90` trên meta-analysis LOSO.
  * **Thước đo toàn hệ:** `Single_Precision` tổng ≥ `0,90`, `Single_Coverage` (tỷ lệ câu đơn đúng / tổng dòng), `Info_Coverage` (không giảm), và `Net_Utility = Đúng_đơn - 9 × Sai_đơn` (tương ứng ngưỡng precision 0,90).
  * **Yêu cầu tập kiểm tra sạch mới:** Để kiểm chứng cuối cùng sau khi đóng băng mã nguồn (khai báo trước toàn bộ tham số), cần thu thập tập kiểm tra mới độc lập (có tỷ trọng nông thôn thực tế như C1/TB729) với tối thiểu **≥ 283 câu đơn mới/tổng** để đảm bảo đủ công suất thống kê ước lượng độ chính xác 0,90 với biên sai số hẹp.

---

## 5. Những hướng KHÔNG nên làm

### A. Các hướng đã thử trong báo cáo và thất bại (không lặp lại)
1. **Tinh chỉnh ngưỡng, cách bỏ phiếu, trục đường, chẵn/lẻ cứng hoặc chặn chỉ mục đơn lẻ [R4-41, 44, 45, 52, 62, 82]:** Chỉ tráo đổi qua lại giữa độ chính xác và độ phủ trên cùng một loại bằng chứng.
2. **Dùng mốc ngõ/hẻm cứng theo quy định đánh số nhà [R4-76]:** Khiến độ chính xác câu đơn tụt xuống `0,836 < 0,90`.
3. **Ép mô hình xác suất chọn đáp án cho toàn bộ Tập ≥ 2 không có ngưỡng từ chối [R4-77]:** Tỷ lệ chọn đúng chỉ đạt `33–60%`, phá hủy ngay ngưỡng câu đơn 0,90.
4. **Hiệu chuẩn Mondrian đồng loạt trên toàn tập [R5-15]:** Tuy giảm lỗi (104 → 83) nhưng làm mất tới `0,049` độ phủ thông tin do hạ cấp cả các ca rõ ràng.
5. **Đối chiếu trực tiếp với đa giác 3.321 xã mới mà không làm khung bao nội bộ [R5-17]:** Chỉ thêm 12 dòng nhưng sinh 5 lỗi mới và không sửa được lỗi nào.
6. **Vẽ lại đa giác theo nghị quyết 10 tỉnh [R5-05, R5-08]:** Không chuyển giao được sang tập ngoài như S3.

### B. Các hướng rủi ro cao / lợi ích thấp cần tránh
1. **Dùng LLM zero-shot (không RAG đóng) đoán phường cũ từ trí nhớ mô hình:** Sáp nhập 01/07/2025 là tri thức mới và biến động cao; LLM sẽ tự tin bịa phường cũ khớp tên na ná, tạo lỗi im lặng cực lớn.
2. **Đưa tên dự án / KĐT / KCN vào đối sánh chuỗi B1-BLOCK không qua tọa độ:** Đã gây `5/58` lỗi trên tập G4; nhiều dự án cố tình đặt tên theo phường trung tâm kế bên để quảng cáo.
3. **Huấn luyện hoặc chọn ngưỡng `θ_margin` gộp cả 6 nguồn (không qua LOSO):** Gây rò rỉ phân phối ngân hàng (A15/A19/A24/C1/S3 đều là chi nhánh ngân hàng đô thị/thị trấn, khác hẳn TB729 và địa chỉ dân cư nông thôn).
4. **Dùng Fuzzy Matching trên phường đánh số (TP.HCM) hoặc tên thôn chỉ khác con số (`Thôn 1` vs `Thôn 10`, `Phường 1` vs `Phường 11`):** Tỷ lệ lỗi chắc chắn rất cao; mọi chuỗi số phân biệt cấp hành chính phải khớp chính xác 100%.
5. **Phụ thuộc API bản đồ thương mại (Google Maps / Grab / Goong) trong đường chạy chính:** Vi phạm ràng buộc chi phí, không tái lập được kết quả nghiên cứu đồ án khi dữ liệu API thay đổi.

---

## 6. Tài liệu tham khảo đã kiểm chứng

1. **Nguyen, D. Q., & Nguyen, A. T. (2020).** *PhoBERT: Pre-trained language models for Vietnamese.* Findings of the Association for Computational Linguistics: EMNLP 2020, pp. 1037–1042. arXiv: `arXiv:2003.00744`. DOI: `10.18653/v1/2020.findings-emnlp.92` (`10.48550/arXiv.2003.00744`). URL: https://aclanthology.org/2020.findings-emnlp.92/ *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
2. **Bui, H.-N., & Trần, V. T. (2019).** *A Novel Conditional Random Fields Aided Fuzzy Matching in Vietnamese Address Standardization.* Proceedings of SoICT 2019, pp. 23–28. DOI: `10.1145/3368926.3369687`. *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
3. **Yin, Z., Goldberg, D. W., Lin, B., Zhou, B., Li, D., Ma, A., Ming, Z., Cai, H., Zhang, Z., Wang, S., Gao, S., Lee, J. Y., Li, X., & Huo, D. (2025).** *Toward building next-generation Geocoding systems: a systematic review.* arXiv: `arXiv:2503.18888`. URL: https://arxiv.org/abs/2503.18888 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
4. **Bakshi, R., Knoblock, C. A., & Thakkar, S. (2004).** *Exploiting Online Sources to Accurately Geocode Addresses.* Proceedings of ACM GIS '04, pp. 194–203. DOI: `10.1145/1032222.1032252`. *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
5. **Roongpiboonsopit, D., & Karimi, H. A. (2010).** *Quality assessment of online street and rooftop geocoding services.* Cartography and Geographic Information Science, 37(4), 301–318. DOI: `10.1559/152304010793454318`. (Cùng tác giả, IJGIS 2010, DOI: `10.1080/13658810903289478`). *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
6. **Zandbergen, P. A. (2008).** *A comparison of address point, parcel and street geocoding techniques.* URISA Journal, 20(2), 17–32. *(Mức chắc chắn: Trung bình–Cao — đã kiểm chứng tên bài, năm và tạp chí qua tìm kiếm; bản tóm tắt không hiển thị DOI).*
7. **Pelias Interpolation Service (Mapzen / Pelias).** Open-source street address interpolation architecture. URL: https://github.com/pelias/interpolation *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
8. **Sirko, W., Kashubin, S., Ritter, M., Annkah, A., Bouchareb, Y. S. E., Dauphin, Y., Keysers, D., Neumann, M., Cisse, M., & Quinn, J. A. (2021).** *Continental-scale building detection from high resolution satellite imagery.* arXiv: `arXiv:2107.12283`. URL: https://arxiv.org/abs/2107.12283 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
9. **Herfort, B., et al. (2021).** *The evolution of humanitarian mapping within the OpenStreetMap community.* Scientific Reports. DOI: `10.1038/s41598-021-82404-z`. *(Mức chắc chắn: Cao về tiêu đề, năm, tạp chí và DOI; ghi `et al.` theo đúng dữ liệu tìm kiếm hiển thị).*
10. **Ratner, A., Bach, S. H., Ehrenberg, H., Fries, J., Wu, S., & Ré, C. (2017).** *Snorkel: Rapid Training Data Creation with Weak Supervision.* PVLDB, 11(3), 269–282. arXiv: `arXiv:1711.10160`. URL: https://arxiv.org/abs/1711.10160 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
11. **Burges, C. J. C. (2010).** *From RankNet to LambdaRank to LambdaMART: An Overview.* Microsoft Research Technical Report MSR-TR-2010-82. *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
12. **Zhang, Z., & Bethard, S. (2023).** *Improving Toponym Resolution with Better Candidate Generation, Transformer-based Reranking, and Two-Stage Resolution (GeoNorm).* arXiv: `arXiv:2305.11315`. DOI: `10.48550/arXiv.2305.11315`. URL: https://arxiv.org/abs/2305.11315 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
13. **Halterman, A. (2023).** *Mordecai 3: A Neural Geoparser and Event Geocoder.* arXiv: `arXiv:2303.13675`. DOI: `10.48550/arXiv.2303.13675`. URL: https://arxiv.org/abs/2303.13675 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
14. **Lin, J., Joshi, A., Paik, H.-y., Doung, T. D., & Gurdasani, D. (2025).** *RACCOON: A Retrieval-Augmented Generation Approach for Location Coordinate Capture from News Articles.* arXiv: `arXiv:2501.11440`. DOI: `10.48550/arXiv.2501.11440`. URL: https://arxiv.org/abs/2501.11440 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
15. **Manvi, R., Khanna, S., Mai, G., Burke, M., Lobell, D., & Ermon, S. (2023 / ICLR 2024).** *GeoLLM: Extracting Geospatial Knowledge from Large Language Models.* arXiv: `arXiv:2310.06213`. DOI: `10.48550/arXiv.2310.06213`. URL: https://arxiv.org/abs/2310.06213 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
16. **Geifman, Y., & El-Yaniv, R. (2017).** *Selective Classification for Deep Neural Networks.* arXiv: `arXiv:1705.08500`. URL: https://arxiv.org/abs/1705.08500 *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
17. **Vovk, V., Gammerman, A., & Shafer, G. (2005).** *Algorithmic Learning in a Random World.* Springer-Verlag. DOI: `10.1007/b106715`. (Cùng *Mondrian Confidence Machine*, Vovk et al., 2003; và **Angelopoulos, A. N., & Bates, S.**, *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification*, `arXiv:2107.07511`). *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
18. **Edelsbrunner, H., Kirkpatrick, D., & Seidel, R. (1983).** *On the shape of a set of points in the plane.* IEEE Transactions on Information Theory, 29(4), 551–559. DOI: `10.1109/TIT.1983.1056714` (và **Carlsson, E., & Carlsson, J. G.**, *Alpha shapes in kernel density estimation*, `arXiv:2303.12213`, DOI: `10.1007/s41468-026-00241-3`). *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
19. **Runfola, D., et al. (2020).** *geoBoundaries: A global database of political administrative boundaries.* PLOS ONE. DOI: `10.1371/journal.pone.0231866`. (Cùng đánh giá chất lượng nội tại đa giác OSM trên *Transactions in GIS*, DOI: `10.1111/tgis.12073`). *(Mức chắc chắn: Cao về tiêu đề, năm, nơi đăng và DOI).*
20. **Cura, R., et al. (2017).** *Historical collaborative geocoding.* arXiv: `arXiv:1703.07138`. DOI: `10.48550/arXiv.1703.07138`. *(Mức chắc chắn: Cao — đã kiểm chứng trực tiếp).*
21. **Văn bản pháp quy Việt Nam đã kiểm chứng:**
    * *Thông tư số 08/2024/TT-BXD* (ngày 30/08/2024, Bộ Xây dựng) quy định về đánh số và gắn biển số nhà, công trình xây dựng. *(Mức chắc chắn: Cao).*
    * *Quyết định số 612/QĐ-UBDT* (ngày 16/09/2021, Ủy ban Dân tộc) phê duyệt danh sách 13.222 thôn đặc biệt khó khăn giai đoạn 2021–2025. *(Mức chắc chắn: Cao).*
