# 50. Research: Các lớp bằng chứng và phương án kết hợp cho bài toán T2 chiều mới → cũ

**Ngày:** 04/11/2026. **Phạm vi:** chỉ research, không sửa mã, không chạy thí nghiệm, không tải dữ liệu. **Mức kiểm nguồn** (theo báo cáo [43](43_research_t2_new_to_old.md)):
- **ĐÃ KIỂM:** đã mở và đọc trực tiếp tài liệu/mã nguồn trong repo hoặc văn bản gốc đã kiểm ở báo cáo 43/47.
- **TÓM TẮT:** chỉ đọc tóm tắt, trích đoạn hoặc metadata qua công cụ tìm kiếm web, chưa đọc toàn văn bài báo/tệp dữ liệu.
- **SUY LUẬN:** nhận định phân tích suy ra từ số đo hiện có, không có sẵn trong nguồn.

---

## 1. Tóm tắt điều hành

Nên thực hiện **Phương án 1 (`PA1: LANE-ISOLATION + EPSILON-BAND VETO`)** đầu tiên, song song với phần không cần tải dữ liệu mới của **Phương án 2 (`PA2: HAMLET-CASCADE` bậc 1–2)**. **Lý do:** (1) PA1 và bậc 1–2 của PA2 chạy hoàn toàn trên dữ liệu và thư viện đã có trong `~/.venv_dacn` (`pandas`, `numpy`, `shapely`, `osmium`, GADM 4.1, OSM full-history), không cần xin phép tải nguồn mới và tốn khoảng 2–3 ngày làm việc; (2) PA1 nhắm trực tiếp vào cơ chế gây ra **21/24 lỗi im lặng của Data 07** và **5/5 lỗi của INDEX+GEOM trên TB729** (`M1` đường vắt/dọc ranh giới, `M2` lệch biên GADM–OSM 9/24 lỗi $\le 30\text{ m}$, `M3` địa chỉ trong ngõ chấm theo phố chính `p02_r01`) bằng cơ chế *phủ quyết phân cấp (hierarchical veto)* tránh đếm trùng nguồn OSM; (3) PA2 nhắm vào nút thắt độ phủ lớn nhất trên dữ liệu thực tế ngoài đô thị lõi (`M5`: **100/188 dòng TB729 = 53,2%** là thôn/xóm không có tên đường, hiện có độ phủ 0%), nơi riêng bước khớp tên xã cũ trong chuỗi đã có **14/100 dòng** khớp duy nhất một ứng viên (đo không nhãn, báo cáo [47](47_research_t2_external_plan.md)).

---

## 2. Bảng nguồn nghiên cứu, kỹ thuật và dữ liệu

| Mã | Nguồn ( kèm liên kết) | Mức kiểm | Nội dung chính | Cơ chế nhắm tới | Giấy phép / Điều kiện sử dụng |
|---|---|---|---|---|---|
| **W1** | Ratner et al. (2017), *Snorkel: Rapid Training Data Creation with Weak Supervision*, VLDB ([arXiv:1711.10160](https://arxiv.org/abs/1711.10160)) | TÓM TẮT | Mỗi heuristic là một *labeling function* (LF) có quyền bỏ phiếu một nhãn hoặc từ chối (`ABSTAIN`); tổng hợp bằng mô hình sinh không cần nhãn thật. | M1, M8 | Học thuật (khung phương pháp). |
| **W2** | Varma et al. / Sala et al. (2019), *Learning Dependency Structures for Weak Supervision Models*, ICML ([arXiv:1903.05844](https://arxiv.org/abs/1903.05844)) | TÓM TẮT | Khi các LF dùng chung nguồn dữ liệu, giả định độc lập có điều kiện làm phình độ tự tin giả tạo (*echo chamber*); cần gom nhóm phụ thuộc hoặc học cấu trúc đồ thị phụ thuộc trước khi gộp phiếu. | M1, M8 | Học thuật (khung phương pháp). |
| **W3** | Fellegi & Sunter (1969), *A Theory for Record Linkage*, JASA; Winkler (2000) về trường tương quan ([JASA](https://www.tandfonline.com/doi/abs/10.1080/01621459.1969.10501049)) | TÓM TẮT | Liên kết bản ghi theo tỷ số hợp lý $m/u$; khi các trường tương quan mạnh (cùng nguồn), nhân trọng số độc lập gây đếm trùng bằng chứng, cần gộp thành một khối (composite block). | M1, M8 | Học thuật (khung phương pháp). |
| **W4** | Shafer (1976), *A Mathematical Theory of Evidence*; Yager (1987) về quy tắc kết hợp có xung đột ([Wikipedia DST](https://en.wikipedia.org/wiki/Dempster%E2%80%93Shafer_theory)) | TÓM TẮT | Gán khối lượng tin cậy (belief mass) cho tập con ứng viên $A \subseteq C$; tuy nhiên quy tắc Dempster cổ điển giả định các nguồn độc lập và có thể đẩy độ tin cậy sai lên 1,0 khi hai nguồn phụ thuộc cùng sai. | M1, M2 | Học thuật (không dùng công thức nhân độc lập trực tiếp cho các lớp OSM). |
| **G1** | Zandbergen (2008), *A comparison of address point, parcel and street geocoding techniques*, Computers, Environment and Urban Systems ([DOI](https://doi.org/10.1016/j.compenvurbsys.2007.11.006)) | TÓM TẮT | Phân tích sai số vị trí của 3 mô hình geocoding: nội suy tuyến tính dọc đường chịu sai số lớn do lô đất không đều (*squeeze effect*), sai lệch chẵn/lẻ (*parity error*) và khoảng lùi (*street offset*). | M1, M3, M4 | Học thuật. |
| **G2** | Pelias Geocoder Interpolation Design ([pelias.io](https://pelias.io/milestones/interpolation/design_doc.html)); Urban Transition Project ([brown.edu](https://s4.ad.brown.edu/Projects/UTP/MapsWithoutED.htm)); Survey Geocoding (2025, [arXiv:2503.18888](https://arxiv.org/pdf/2503.18888)) | TÓM TẮT (từ báo cáo [43](43_research_t2_new_to_old.md) S7) | Đặt địa chỉ lên trục đường rồi đối chiếu ranh giới lịch sử; chỉ nội suy khi có điểm neo hai đầu, nhưng sai số dọc trục cao nếu thiếu điểm nhà dày đặc. | M1, M4 | Học thuật / mã mở. |
| **C1** | Perkal (1966), *On the length of empirical curves*; Blakemore (1984) *epsilon-band model* cho độ bất định biên đa giác ([ResearchGate](https://www.researchgate.net/publication/247107269)) | TÓM TẮT | Mô hình hóa sai số số hóa ranh giới giữa hai bản đồ bằng dải đệm bán kính $\epsilon$ quanh biên; điểm/đường rơi vào vùng $[-\epsilon, +\epsilon]$ có trạng thái "mơ hồ ranh giới" (*boundary-proximity ambiguity*). | M1, M2 | Học thuật. |
| **C2** | Khoảng cách Hausdorff có hướng trong ghép bản đồ (Map Conflation) và hàm `shapely.hausdorff_distance` ([Shapely docs](https://shapely.readthedocs.io/en/stable/reference/shapely.hausdorff_distance.html)) | TÓM TẮT | Đo độ lệch cực đại cục bộ giữa hai đường biên (ví dụ biên đa giác phường mới P1 từ OSM và hợp các đa giác phường cũ GADM) để đặt bán kính $\epsilon$ thích nghi theo cụm. | M2 | Học thuật / sẵn có trong `shapely`. |
| **D1** | Zoraghein & Leyk (2018), *GIScience & Remote Sensing* ([PMC6936759](https://pmc.ncbi.nlm.nih.gov/articles/PMC6936759)); Schroeder (2007) *Target-Density Weighting* ([PMC3956703](https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703)) | **ĐÃ KIỂM** (từ báo cáo [43](43_research_t2_new_to_old.md) S2) | Trọng số mật độ mục tiêu (TDW) dùng chân đế công trình (building footprints) chính xác hơn chia theo diện tích khi phân bổ giữa hai hệ ranh giới. | M4, M6 | Học thuật. |
| **D2** | Herfort et al. (2023), *Nature Communications* ([PMC10326063](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10326063/)) | TÓM TẮT (từ báo cáo [43](43_research_t2_new_to_old.md) S5) | Độ đầy đủ building của OSM rất không đều ở Đông Nam Á / Việt Nam; cần nguồn viễn thám độc lập nếu dùng trọng số công trình ngoài lõi đô thị. | M4, M6 | Học thuật. |
| **D3** | Google Open Buildings v3 ([research.google](https://sites.research.google/gr/open-buildings/)) | TÓM TẮT | Chân đế công trình trích xuất từ ảnh vệ tinh độ phân giải cao, phủ toàn bộ Việt Nam, độc lập với OSM. | M4, M6 | **CC-BY 4.0** hoặc **ODbL v1.0** (cần chủ dự án cho phép tải; giữ ở `data/raw/` gitignored vì repo PUBLIC và `redistribution` đang PENDING). |
| **D4** | Microsoft Global ML Building Footprints ([github.com/microsoft/GlobalMLBuildingFootprints](https://github.com/microsoft/GlobalMLBuildingFootprints)) | TÓM TẮT | Chân đế công trình toàn cầu (có Việt Nam) trích từ ảnh Bing Maps (Maxar/Airbus), độc lập với OSM. | M4, M6 | **CDLA-Permissive-2.0** (cần chủ dự án cho phép tải; không commit dữ liệu thô). |
| **D5** | Overture Maps Foundation — Theme `places` và `buildings` ([docs.overturemaps.org](https://docs.overturemaps.org/)) | TÓM TẮT (`addresses` **ĐÃ KIỂM** ở báo cáo [47](47_research_t2_external_plan.md) R8: không có VN) | Theme `places` (POI thương mại, trường học, cửa hàng tại VN) **không dùng dữ liệu OSM**; theme `buildings` gộp OSM + Microsoft + Google; theme `addresses` không có Việt Nam. | M4, M6 | `places`: **CDLA-Permissive-2.0**; `buildings`: **ODbL v1.0** (cần chủ dự án cho phép tải). |
| **D6** | WorldPop Vietnam 100m ([worldpop.org](https://www.worldpop.org/)) & EU JRC GHSL ([ghsl.jrc.ec.europa.eu](https://ghsl.jrc.ec.europa.eu/)) | TÓM TẮT | Lưới mật độ dân số và bề mặt xây dựng độ phân giải 100 m (3 arc-seconds) từ viễn thám và điều tra dân số. Độ phân giải 100 m quá thô để tách hai bên một con đường phố, chỉ hợp cho xã nông thôn lớn (**SUY LUẬN**). | M5, M6 | **CC-BY 4.0** (cần chủ dự án cho phép tải). |
| **D7** | GeoNames Vietnam (`VN.zip`, [download.geonames.org](https://download.geonames.org/export/dump/)) | TÓM TẮT | Điểm địa danh khu dân cư (`PPL`, thôn, làng, ấp) kèm tọa độ; độ phủ cấp thôn ở Việt Nam không đồng đều. | M5 | **CC-BY 4.0** (cần chủ dự án cho phép tải). |
| **H1** | CHGIS Temporal Data Model ([harvard.edu](https://chgis.fas.harvard.edu/work/docs/papers/v2_chgis_data_model.pdf)); World Historical Gazetteer ([whgazetteer.org](https://whgazetteer.org/)) | TÓM TẮT (từ báo cáo [43](43_research_t2_new_to_old.md) S9) | Biểu diễn lịch sử hành chính theo sự kiện (thành lập, đổi tên, nâng cấp xã $\to$ phường, hợp nhất) nối giữa hai snapshot thời gian (GADM 2022 $\to$ mốc 06/2025). | M7 | Học thuật. |
| **H2** | Nghị quyết UBTVQH số 653/2019/UBTVQH14 (giai đoạn 2019–2021) và số 35/2023/UBTVQH15 (giai đoạn 2023–2025) cùng các NQ sắp xếp cấp xã từng tỉnh ([thuvienphapluat.vn](https://thuvienphapluat.vn/)) | TÓM TẮT | Văn bản pháp lý quy định các đợt sáp nhập xã/phường và nâng cấp xã $\to$ phường giai đoạn 2019–2024 (nguyên nhân làm 2.021/10.035 khóa cũ năm 2025 không khớp tên GADM 2022). | M7 | Văn bản pháp quy công khai (cần chủ dự án cho phép nếu lập bảng đối chiếu bổ sung). |
| **H3** | Nghị quyết HĐND TP Hà Nội số 30/NQ-HĐND (2020), 38/NQ-HĐND (2023) về thôn, tổ dân phố; thống kê Bộ Nội vụ 89.574 thôn/TDP ([báo cáo 47](47_research_t2_external_plan.md) R6, R7) | TÓM TẮT (từ báo cáo [47](47_research_t2_external_plan.md)) | Phụ lục liệt kê thôn, tổ dân phố thuộc xã/phường cũ trước 01/07/2025; lưu ý thôn cũng đang được sáp nhập năm 2025–2026 nên bắt buộc chốt mốc $\le$ 30/06/2025. | M5 | Văn bản công khai (cần chủ dự án cho phép tải phụ lục). |
| **S1** | Geifman & El-Yaniv (2017), *Selective Classification for Deep Neural Networks*, NeurIPS ([arXiv:1705.08500](https://arxiv.org/abs/1705.08500)); Angelopoulos et al. (2024), *Conformal Risk Control*, ICLR ([arXiv:2208.02814](https://arxiv.org/abs/2208.02814)) | TÓM TẮT | Khung phân loại có từ chối và kiểm soát rủi ro đơn điệu; tuy nhiên bảo đảm mẫu hữu hạn tiêu chuẩn đòi hỏi tính khả hoán (exchangeability), bị vi phạm khi dữ liệu phân cụm mạnh. | M8 | Học thuật. |
| **S2** | Cameron, Gelbach & Miller (2008), *Bootstrap-Based Improvements for Inference with Clustered Errors*, Review of Economics and Statistics ([NBER t0344](https://www.nber.org/papers/t0344)) | TÓM TẮT | Khi số cụm nhỏ ($G = 5\dots 30$) hoặc kích thước cụm rất lệch (như cụm `00004` chiếm 58%), pairs cluster bootstrap kiểu percentile dễ lệch kích thước; khuyến nghị kiểm định hoán vị dấu cụm (wild/Webb cluster bootstrap) và báo cáo macro-cluster bên cạnh micro. | M8 | Học thuật (cài đặt được bằng `numpy` thuần). |
| **E1** | Thông báo đổi địa chỉ chi nhánh/PGD ngân hàng "không thay đổi địa điểm" (Techcombank QĐ 0418/2025, VIB 25 tỉnh, Sacombank, VietinBank) và thông báo trụ sở UBND cấp xã tỉnh khác (Đà Nẵng TB 73/TB-UBND, Quảng Ninh TB 166/TB-UBND) ([báo cáo 47](47_research_t2_external_plan.md) R1–R5) | **ĐÃ KIỂM** R1, R4; TÓM TẮT R2, R3, R5 (từ báo cáo [47](47_research_t2_external_plan.md)) | Nguồn đáp án (địa chỉ mới, địa chỉ cũ) của cùng một địa điểm vật lý, độc lập với OSM. Lưu ý Techcombank + VIB đã đưa vào gói A15 (đang khóa); các ngân hàng/tỉnh khác là nguồn dự phòng nếu cần tập ngoài tiếp theo. | M8 | Công khai; **cần chủ dự án cho phép tải** từng phụ lục, chỉ lưu ở `data/raw/` và `data/interim/` (gitignored). |
| **M1_API** | Google Maps Platform Terms of Service — Geocoding API ([cloud.google.com/maps-platform/terms](https://cloud.google.com/maps-platform/terms/maps-service-terms)) | TÓM TẮT | Cấm lưu trữ/caching tọa độ quá 30 ngày, cấm tạo cơ sở dữ liệu dẫn xuất hoặc ghép kết quả với bản đồ không phải Google (như OSM/GADM). | M4, M6 | Thương mại, hạn chế điều khoản nghiêm ngặt (**loại**, không dùng). |

---

## 3. Danh mục lớp bằng chứng ứng viên

Mỗi lớp dưới đây đều nhận tập ứng viên $C(w_{\text{new}}) = \{u_1, \dots, u_k\}$ từ bảng chuẩn `vietnam-sap-nhap-phuong-xa.csv` (ứng với khóa tỉnh mới + phường/xã mới $w_{\text{new}}$). Khi $|C(w_{\text{new}})| = 1$ (4,1% khóa mới), hệ trả lời tất định không cần lớp phụ. Khi $|C(w_{\text{new}})| \ge 2$:

| Mã lớp | Đầu vào | Đầu ra | Điều kiện từ chối (`ABSTAIN`) | Nguồn dữ liệu & Độc lập OSM? | Cơ chế nhắm tới | Nguồn học thuật |
|---|---|---|---|---|---|---|
| **L1. `LANE-GEOM`** | Chuỗi địa chỉ mới có thành phần ngõ/hẻm/ngách (`Ngo/Hem` + `TenDuong` + $w_{\text{new}}$), đa giác GADM của $C(w_{\text{new}})$, các way `highway` của OSM $\le$ 30/06/2025. | Một phường cũ $u^* \in C$, hoặc tín hiệu **CHẶN** không cho rơi về phố chính (`BLOCK_MAIN_STREET`). | Từ chối (và chặn fallback về phố chính) khi không tìm thấy way `"Ngõ N <Phố>"` trong OSM hoặc way của ngõ chạm $\ge 2$ ứng viên (dưới dải đệm $\epsilon$). | OSM $\le$ 30/06/2025 + GADM 4.1. Đường từ OSM, đa giác cũ độc lập OSM. | **M3**, M1 | Zandbergen 2008 (G1); chẩn đoán lỗi `p02_r01` báo cáo [46](46_t2_tb729_external_results.md). |
| **L2. `EPSILON-GEOM`** | Tên đường (`TenDuong`), đa giác phường mới P1, đa giác GADM của $C(w_{\text{new}})$, bán kính bất định biên $\epsilon > 0$ (ví dụ 25–50 m). | Tập ứng viên chạm đường sau khi nới đa giác cũ bằng $+\epsilon$: $C_{\text{touch}}(\epsilon) \subseteq C$; trả $u^*$ nếu $|C_{\text{touch}}(\epsilon)| = 1$. | Từ chối khi phường thiếu đa giác ứng viên, đường không có hình học, hoặc $|C_{\text{touch}}(\epsilon)| \ne 1$. | Đường OSM $\le$ 30/06/2025 + đa giác GADM 4.1 (độc lập nhãn OSM). | **M2**, M1 | Perkal 1966 $\epsilon$-band (C1); Hausdorff conflation (C2). |
| **L3. `BOUNDARY-VETO`** | Đoạn đường $S \cap W_{\text{new}}$, đường biên nội bộ $\Gamma = \bigcup_{i < j} (\text{Buffer}(P_i, \epsilon) \cap \text{Buffer}(P_j, \epsilon))$ giữa các ứng viên GADM trong $W_{\text{new}}$. | Tín hiệu phủ quyết `VETO` (ép trả `AMBIGUOUS`) hoặc `PASS` (cho phép giữ câu trả lời của `INDEX`/`GEOM`). | Không tự trả lời; kích hoạt `VETO` khi tỷ lệ độ dài đường nằm trong dải biên $\Gamma$ vượt ngưỡng $\tau_b$ hoặc $|C_{\text{touch}}(\epsilon)| \ge 2$ mà không có bằng chứng định vị cấp điểm ngoài biên. | Hình học đường OSM + ranh giới GADM 4.1. | **M1, M2** | Perkal 1966 (C1); Selective Classification (S1). |
| **L4. `NAME-IN-TEXT`** | Phần đầu chuỗi địa chỉ mới thuộc nhóm không tên đường (`NO_STREET`: thôn, xóm, làng, ấp, khu…) và danh sách tên chuẩn hóa N2 của $C(w_{\text{new}})$. | Một xã/phường cũ $u^* \in C$ nếu tên của $u^*$ (bỏ tiền tố Xã/Phường/Thị trấn) xuất hiện nguyên văn như từ độc lập trong cụm thôn/xóm. | Từ chối khi chuỗi có tên đường phố, hoặc là TDP đánh số ("tổ 5", "xóm 2"), hoặc khớp $0$ hay $\ge 2$ ứng viên trong $C(w_{\text{new}})$. | Chỉ văn bản truy vấn + `edges.csv`. **Độc lập 100% với OSM.** | **M5** | Báo cáo [47](47_research_t2_external_plan.md) mục P2 (đã đếm không nhãn 14/100 dòng TB729). |
| **L5. `HAMLET-OSM`** | Tên thôn/xóm/làng từ địa chỉ `NO_STREET`, các phần tử `place=hamlet\|village\|neighbourhood` trong OSM $\le$ 30/06/2025, đa giác GADM 4.1. | Một xã/phường cũ $u^* \in C$ chứa điểm thôn được định vị (cách biên nội bộ GADM $> 30\text{ m}$). | Từ chối khi tên thôn không có trong OSM ở phạm vi $W_{\text{new}}$, hoặc có nhiều điểm rơi vào $\ge 2$ ứng viên, hoặc điểm cách biên GADM $\le 30\text{ m}$. | Điểm `place` OSM $\le$ 30/06/2025 + đa giác GADM 4.1. | **M5**, M6 | Gazetteer空間 đối chiếu (H1); báo cáo [47](47_research_t2_external_plan.md) mục P2. |
| **L6. `HAMLET-EXT`** | Tên thôn/xóm/TDP từ địa chỉ `NO_STREET`, bảng thôn $\to$ xã cũ từ Nghị quyết HĐND tỉnh ($\le$ 30/06/2025) hoặc điểm `PPL` của GeoNames (`VN.zip`) trong đa giác GADM. | Một xã/phường cũ $u^* \in C$. | Từ chối khi tên thôn/TDP trùng giữa $\ge 2$ xã cũ ứng viên của cùng $w_{\text{new}}$, hoặc là số thứ tự chung ("TDP số 1") mà nhiều xã cũ cùng có. | Nghị quyết HĐND (H3) / GeoNames (D7) + GADM 4.1. **Độc lập 100% với OSM.** | **M5, M6** | CHGIS event gazetteer (H1); GeoNames (D7); NQ HĐND (H3). |
| **L7. `GADM-RECON`** | Khóa cũ `(tỉnh cũ, huyện cũ, phường/xã cũ)` của `edges.csv` đang bị `UNRESOLVED` trong GADM 2022 (2.021 khóa), danh mục đổi loại hình/sáp nhập 2019–2024. | Đa giác GADM khôi phục $P_u$ cho ứng viên $u$ (bằng khớp bỏ tiền tố loại đơn vị cùng huyện, hoặc `unary_union` các xã năm 2022 đã gộp thành $u$ trước 06/2025). | Từ chối dựng đa giác nếu đợt sáp nhập 2019–2024 là tách một phần (phi nguyên tử) hoặc tổng diện tích sau ghép lệch $> 25\%$ so với đa giác phường mới P1. | GADM 4.1 (2022) + văn bản NQ UBTVQH 2019–2024 (H2). **Độc lập với nhãn OSM.** | **M7** | CHGIS / WHG event model (H1); NQ 653/2019 & 35/2023 (H2). |
| **L8. `CORRIDOR-TDW-EXT`** | Đoạn đường $S \cap W_{\text{new}}$, đa giác GADM của $C_{\text{touch}}$, và chân đế công trình viễn thám (Google Open Buildings / Microsoft ML Buildings) trong hành lang $\text{Buffer}(S \cap W_{\text{new}}, 50\text{ m})$. | Phân phối tỷ trọng công trình dọc hành lang đường $p(u_i \mid S) = \frac{\text{Area}(\text{Bldg} \cap P_i \cap \text{Buf}(S))}{\sum_j \text{Area}(\text{Bldg} \cap P_j \cap \text{Buf}(S))}$; chọn $u^*$ nếu $p(u^*) \ge \tau_{\text{tdw}}$ (ví dụ 0,95). | Từ chối khi tổng số công trình dọc hành lang $< n_{\min}$ (ví dụ 10 công trình), hoặc $p(u^*) < \tau_{\text{tdw}}$ (công trình phân bố ở cả hai bên ranh giới). | Google Open Buildings (D3) / Microsoft (D4) + GADM 4.1 + trục đường. **Công trình độc lập với OSM.** | **M4, M6**, M1 | Zoraghein & Leyk 2018 (D1); Schroeder 2007 (D1); ONS best-fit % (báo cáo 43 S6). |
| **L9. `OVERTURE-POI`** | Cặp `(số nhà, tên đường)` hoặc chuỗi đường của địa chỉ mới, bộ POI thương mại Overture `places` (có tọa độ và chuỗi địa chỉ), đa giác GADM 4.1. | Một phường cũ $u^* \in C$ hoặc loại trừ ứng viên không có POI cùng dải số nhà. | Từ chối khi trên đường trong $W_{\text{new}}$ có $< 2$ POI định vị được vào GADM, hoặc các POI có số nhà lân cận rơi vào $\ge 2$ ứng viên. | Overture Maps `places` (CDLA-Permissive-2.0) + GADM 4.1. **Độc lập 100% với OSM.** | **M4, M6** | Overture Maps (D5); Fellegi–Sunter grouped block (W3). |

---

## 4. Đề xuất 5 phương án kết hợp lớp

### Phương án 1 (`PA1`): Cách ly địa chỉ ngõ + Phủ quyết dải bất định biên (`LANE-ISOLATION + EPSILON-BAND VETO`)

1. **Các lớp dùng và luật kết hợp:**
   - Kết hợp 4 lớp theo cấu trúc **thác có phủ quyết phân cấp (hierarchical cascade with veto)**: `L7 (GADM-RECON bậc 1: khớp nâng cấp xã→phường)` $\to$ `L1 (LANE-GEOM)` $\to$ `INDEX+GEOM` $\to$ `L2/L3 (EPSILON-GEOM + BOUNDARY-VETO)`.
   - **Luật cụ thể:**
     - *Bước 1 (Cách ly ngõ — `L1`):* Nếu bộ tách địa chỉ phát hiện địa chỉ nằm trong ngõ/hẻm/ngách (ví dụ giả định: *"Số 12 ngõ 8 phố Mẫu Một, phường Thử Mới"*), hệ thống **chỉ** tìm chỉ mục và hình học của đúng `"Ngõ 8 Mẫu Một"`. Nếu không có dữ liệu của ngõ, trả ngay `AMBIGUOUS (LANE_UNRESOLVED)`, **tuyệt đối không dùng chỉ mục hay hình học của `"Phố Mẫu Một"` để trả lời**, trừ khi toàn bộ `"Phố Mẫu Một"` trong $W_{\text{new}}$ nằm gọn trong duy nhất 1 ứng viên GADM và cách mọi biên nội bộ $> 100\text{ m}$ (vì ngõ rẽ từ phố thường dài 50–150 m, có thể xuyên qua biên nếu phố nằm gần biên — **SUY LUẬN**).
     - *Bước 2 (Phủ quyết biên — `L2 + L3`):* Với địa chỉ mặt phố, chạy `INDEX+GEOM` nhưng kiểm tra dải bất định Perkal $\epsilon \in \{25, 35, 50\}\text{ m}$: nếu đoạn đường $S \cap W_{\text{new}}$ chạm $\ge 2$ ứng viên khi đa giác GADM được nới bằng $+\epsilon$, **hoặc** tỷ lệ độ dài đường nằm trong hành lang $\pm \epsilon$ quanh biên giới chung $\partial P_i \cap \partial P_j$ vượt ngưỡng $\tau_b \in \{0,10; 0,20\}$, lớp `BOUNDARY-VETO` sẽ phủ quyết câu trả lời của `INDEX` và `GEOM`, chuyển thành `AMBIGUOUS (BOUNDARY_PROXIMITY)`.
   - **Cách xử lý các lớp không độc lập:** Trong A8/A12/A13, `INDEX`, `POINT` và `HN` cùng rút từ các node OSM nên khi một con đường chạy dọc ranh giới hai phường cũ mà người đóng góp OSM chỉ gắn thẻ ở một bên đường, cả `INDEX`, `POINT`, `HN` đều bỏ phiếu cho cùng một phường sai (hiệu ứng *echo chamber*, W2). PA1 xử lý bằng cách **xem toàn bộ nhánh OSM (`INDEX`, `POINT`, `HN`) là một nguồn duy nhất không có quyền tự thắng ở vùng biên**, và dùng hình học ranh giới độc lập (`GADM` với dải $\epsilon$) làm **cổng phủ quyết (veto gate)** thay vì cộng điểm tuyến tính.

2. **Cơ chế lỗi nhắm tới và kỳ vọng định lượng có căn cứ:**
   - Nhắm vào **M1** (đường qua/dọc ranh giới), **M2** (lệch biên GADM–OSM vài chục mét), **M3** (ngõ chấm theo phố chính) và một phần **M7** (nhờ mở khóa đa giác xã lên phường).
   - **Căn cứ định lượng trên Data 07 (đã đo ở báo cáo 42, 44):** Trong 24 lỗi im lặng của `INDEX+GEOM`, có **21/24 lỗi** là đường đi qua $\ge 2$ ứng viên ở tham số cố định ($\text{buffer} = 50\text{ m}, \text{min\_len} = 30\text{ m}$; báo cáo [42](42_t2_geo_reverse_results.md) mục 3.3); chẩn đoán ORACLE cho thấy **9/24 lỗi** có điểm phần tử cách biên đa giác GADM $\le 30\text{ m}$ và **7/24 lỗi** nằm ngoài đa giác đáp án (báo cáo [44](44_t2_geo_combo_results.md) mục 5.4). Ngoài ra, `CONSENSUS` ở A12 còn sót 8 lỗi thì **3/8 lỗi** thuộc cụm thiếu hình học (`09187`, `09265`, `27418`) và **3/8 lỗi** là lỗi `GEOM` ở `00070` với `buffer=0 m` (báo cáo [44](44_t2_geo_combo_results.md) mục 4).
   - **Kỳ vọng (**SUY LUẬN** từ số đếm trên):** PA1 có thể chặn (chuyển thành `AMBIGUOUS`) **tối đa 16–21/24 lỗi của Data 07** và **tối đa 5/5 lỗi của INDEX+GEOM trên TB729** (`p02_r01` bị chặn bởi `L1 LANE-GEOM` vì là địa chỉ trong ngõ; 4 lỗi `p03_r03`, `p05_r08`, `p15_r01`, `p15_r07` là trục đường lớn sát ranh giới bị `buffer=0 m` lọt qua). Khác với `LEN-SHARE` của A12 (vốn phạt mọi đường chạm nhẹ ứng viên thứ hai làm mất 87 câu đúng trên Data 07 và không tác dụng ở cụm thiếu hình học), việc kết hợp mở khóa đa giác `L7 bậc 1` + đo tỷ lệ độ dài dọc biên chung $\Gamma$ kỳ vọng giữ lại nhiều câu đúng hơn cho các đường chỉ cắt vuông góc qua biên một đoạn ngắn (**SUY LUẬN**, cần đo).

3. **Cổng khả thi đo không nhãn trước khi chấm:**
   - Đếm không nhãn trên Data 07 (600 dòng) và TB729 (199 dòng):
     1. Số dòng có thành phần `Ngo/Hem` và tỷ lệ tìm thấy way `"Ngõ ..."` trong OSM $\le$ 30/06/2025.
     2. Số cụm có hình học dùng được (`QUALIFIED` / `QUALIFIED_COMPLEMENT`) khi bật khớp nâng cấp loại đơn vị `Xã/Thị trấn → Phường` (kỳ vọng tăng từ 54/97 vị trí lên $\ge 73/97$ vị trí trên Data 07 theo báo cáo [42](42_t2_geo_reverse_results.md) mục 3.2).
     3. Phân bố tỷ lệ độ dài đường nằm trong dải biên $\Gamma(\epsilon = 35\text{ m})$ trên các dòng trả lời của `INDEX+GEOM`.
   - **Ngưỡng dừng:** Nếu dải biên $\Gamma(\epsilon = 25\text{ m})$ phủ quyết $> 40\%$ tổng số dòng được trả lời của `INDEX+GEOM` trên Data 07 (kéo độ phủ xuống dưới $0,38$) ở mọi ngưỡng $\tau_b$, dừng nhánh `BOUNDARY-VETO` và chỉ giữ `LANE-GEOM` + `EPSILON-GEOM`.

4. **Giao thức đánh giá khai báo trước:**
   - **Tuyệt đối không chỉnh tham số trên TB729 hay A15.**
   - Chọn tham số $(\epsilon \in \{25, 35, 50\}\text{ m}, \tau_b \in \{0,10; 0,20; 0,30\})$ bằng **out-of-fold ($K = 5$ và LOCO 23) chỉ trên Data 07 (bộ lọc L2)**. Lưu ý quan trọng rút từ bài học A8/A12: trong A8/A12, hàm mục tiêu chọn ngoài fold cho phép $\epsilon = 0\text{ m}$ thắng vì trên Data 07 nhãn và chỉ mục cùng từ OSM nên $\epsilon = 0\text{ m}$ không bị phạt đủ mạnh. Do đó, trong PA1, sàn $\epsilon \ge 25\text{ m}$ được **khóa cứng theo lý thuyết Perkal $\epsilon$-band** (không để lưới chọn về $0\text{ m}$).
   - **Tập phát triển ngoài:** Dùng TB729 (188 dòng có đáp án) chỉ để **kiểm tra chẩn đoán một lần sau khi đã đóng băng tham số từ Data 07**, xem 5 lỗi của `INDEX+GEOM` trên TB729 có giảm không (ghi rõ là kết quả trên tập phát triển, không phải kiểm tra ngoài sạch).
   - **Kiểm tra ngoài:** Nếu gói A15 (ngân hàng Techcombank + VIB) chưa mở khóa kết quả khi đóng băng PA1 thì chấm một lần cùng A15; nếu A15 đã chấm xong cho các hệ A14 thì PA1 phải chấm trên tập kiểm tra ngoài mới (ví dụ phụ lục ngân hàng đợt 2 hoặc thông báo trụ sở tỉnh khác ở PA5).
   - **Tiêu chí & CI cụm:** Giảm lỗi im lặng so với `INDEX+GEOM` với độ phủ $\ge 0,45$ trên Data 07; báo cả CI bootstrap percentile theo cụm phường mới ($B = 10.000$) và kiểm định hoán vị dấu theo cụm (xem PA5).

5. **Dữ liệu, thư viện cần thêm và quyết định chủ dự án:**
   - **Không cần dữ liệu mới, không cần thư viện mới** (chạy bằng `shapely`, `numpy`, `pandas` trong `~/.venv_dacn`).
   - Quyết định cần chủ dự án: Chấp thuận mở gói thử nghiệm PA1 và quy tắc khóa sàn $\epsilon \ge 25\text{ m}$.

6. **Ước lượng công sức và rủi ro chính:**
   - **Công sức:** 1 gói, khoảng 1,5–2 ngày làm việc.
   - **Rủi ro chính:** Giống `CONSENSUS` ở A12, trên Data 07 hiệu ứng giảm lỗi có thể vẫn tập trung ở 3–5 cụm có nhiều lỗi (`00004`, `09190`, `00070`), khiến CI cụm micro $k = 23$ chạm 0 dù số lỗi tuyệt đối giảm mạnh.

---

### Phương án 2 (`PA2`): Thác phân giải địa chỉ thôn, xóm, tổ dân phố (`HAMLET-TO-OLD-COMMUNE CASCADE`)

1. **Các lớp dùng và luật kết hợp:**
   - Nhắm riêng vào tập địa chỉ không có tên đường phố (`NO_STREET`, bắt đầu bằng *thôn, xóm, ấp, làng, tổ dân phố, tiểu khu, khu phố…*), nơi mọi hệ hiện tại (`ABSTAIN`, `GEOM`, `INDEX+GEOM`, `CONSENSUS`, `VOTE`) đều có **độ phủ = 0%**.
   - Kết hợp 3 lớp theo **thác ưu tiên có kiểm tra mâu thuẫn (conflict-aware cascade)**:
     1. **Bậc 1 (`L4 NAME-IN-TEXT`):** Chuẩn hóa N2 phần đầu địa chỉ mới (trước tên xã/phường mới). Nếu chuỗi chứa tên của một đơn vị dưới cấp xã (ví dụ giả định: *"Thôn Minh Tân, xã Hòa Bình Mới"*), kiểm tra xem tên đó có khớp nguyên văn với tên của **đúng 1** xã/phường cũ ứng viên $u \in C(w_{\text{new}})$ hay không.
     2. **Bậc 2 (`L5 HAMLET-OSM`):** Trích toàn bộ node/way có tag `place=hamlet|village|neighbourhood|isolated_dwelling` từ `data/raw/osm/vietnam-internal.osh.pbf` tại mốc $\le$ 30/06/2025. Định vị tọa độ từng điểm vào đa giác xã/phường cũ GADM 4.1 (sau khi đã mở rộng bằng `L7` nếu có); loại bỏ các điểm nằm cách biên GADM $\le 30\text{ m}$. Tạo chỉ mục `(w_new, hamlet_key) -> set(old_communes)`.
     3. **Bậc 3 (`L6 HAMLET-EXT` — tùy chọn khi có phép tải):** Bổ sung chỉ mục `(w_new, hamlet_key) -> set(old_communes)` từ phụ lục Nghị quyết HĐND tỉnh về danh mục thôn/TDP trước 30/06/2025 (H3) và/hoặc điểm `PPL` của GeoNames `VN.zip` định vị trong đa giác GADM (D7).
   - **Luật kết hợp và từ chối (0 tham số liên tục):**
     - Bỏ qua (từ chối ngay) mọi danh xưng chỉ có số thứ tự mà không có tên riêng (*"Tổ dân phố số 3"*, *"Thôn 1"*, *"Xóm 4"*) trừ khi dùng bảng danh mục chính thức `L6` mà trong toàn bộ các xã cũ ứng viên của $w_{\text{new}}$ chỉ có duy nhất một xã cũ dùng cách đánh số đó.
     - Gộp tập ứng viên gợi ý từ các bậc có mặt: $S_{\text{hamlet}} = S_{\text{L4}} \cup S_{\text{L5}} \cup S_{\text{L6}}$.
     - Nếu $|S_{\text{hamlet}}| = 1$: trả lời ứng viên duy nhất đó.
     - Nếu $|S_{\text{hamlet}}| = 0$ hoặc $|S_{\text{hamlet}}| \ge 2$ (hai bậc chỉ sang hai xã cũ khác nhau, hoặc hai xã cũ cùng có thôn trùng tên): trả `AMBIGUOUS`.
   - **Cách xử lý phụ thuộc nguồn:** `L4` (văn bản), `L5` (OSM + GADM) và `L6` (Nghị quyết / GeoNames) độc lập nhau. Thay vì bỏ phiếu đa số, luật lấy **hợp các ứng viên khớp** ($S_{\text{L4}} \cup S_{\text{L5}} \cup S_{\text{L6}}$) rồi đòi hỏi tính duy nhất ($|S_{\text{hamlet}}| = 1$), nên bất kỳ sự bất đồng nào giữa các nguồn đều dẫn tới từ chối an toàn.

2. **Cơ chế lỗi nhắm tới và kỳ vọng định lượng có căn cứ:**
   - Nhắm trực tiếp vào **M5** (địa chỉ thôn/xóm không có tên đường: **100/188 dòng = 53,2% của TB729**, báo cáo [46](46_t2_tb729_external_results.md) mục 1) và **M6** (OSM thiếu đường ở ngoại thành).
   - **Căn cứ định lượng:** Theo phép đếm không nhãn ở báo cáo [47](47_research_t2_external_plan.md) mục P2, riêng bậc 1 (`L4 NAME-IN-TEXT`) đã khớp **đúng 1 ứng viên ở 14/100 dòng `NO_STREET` của TB729** (và 0 dòng khớp nhiều ứng viên), tức tăng ngay số dòng được trả lời trên TB729 từ **34 dòng (`INDEX+GEOM`) lên ít nhất 48 dòng (+41% số câu trả lời 상대, +7,4 điểm phần trăm độ phủ tuyệt đối)** mà chưa cần nguồn mới. Khi cộng thêm `L5 HAMLET-OSM` (và `L6` nếu được phép), kỳ vọng độ phủ trên nhóm `NO_STREET` tăng từ **0% lên 20–35%** (tức thêm khoảng 20–35 câu trả lời trên TB729 — **SUY LUẬN**).

3. **Cổng khả thi đo không nhãn trước khi chấm:**
   - Chạy script trích node `place=hamlet|village|neighbourhood` từ file `.osh.pbf` ở mốc $\le$ 30/06/2025 và đếm không nhãn (không đọc cột đáp án):
     1. Tổng số điểm thôn/làng trích được trên toàn quốc và tại Hà Nội định vị được vào đa giác GADM.
     2. Trên 100 dòng `NO_STREET` của TB729: bao nhiêu dòng có tên thôn khớp duy nhất 1 ứng viên qua `L4`, qua `L5`, và qua hợp `L4 ∪ L5`.
   - **Ngưỡng dừng:**
     - `L4` đã vượt cổng khả thi (14/100 dòng).
     - Với `L5 (HAMLET-OSM)`: nếu số dòng `NO_STREET` của TB729 được `L5` trả lời thêm ngoài `L4` nhỏ hơn **5 dòng (< 5%)**, thì ghi nhận OSM quá thưa ở cấp thôn tại ngoại thành Hà Nội và không đưa `L5` vào hệ chính (hoặc xin phép mở `L6`).

4. **Giao thức đánh giá khai báo trước:**
   - Vì Data 07 hầu như chỉ gồm địa chỉ đô thị có tên đường, Data 07 chỉ dùng để kiểm tra hồi quy (**0 dòng thay đổi** trên các địa chỉ có tên đường, vì `PA2` chỉ chạy khi `street_type == NO_STREET`).
   - Luật `PA2` là **luật tất định không có tham số liên tục (0 tunable hyperparameters)**, nên **không chỉnh tham số trên TB729**.
   - Chấm chẩn đoán trên TB729 (báo cáo tách bạch là tập phát triển ngoài, nơi tỷ lệ `14/100` đã được quan sát không nhãn).
   - **Kiểm tra ngoài thực sự cho PA2:** Cần 1 phụ lục thông báo địa chỉ trụ sở UBND cấp xã của tỉnh/thành khác có ghi cột "địa chỉ cũ" (như Đà Nẵng TB 73/TB-UBND hoặc Quảng Ninh TB 166/TB-UBND — nguồn R5 báo cáo [47](47_research_t2_external_plan.md), nơi có nhiều xã nông thôn dùng địa chỉ thôn/xóm).
   - **Tiêu chí & CI cụm:** Tăng độ phủ có ý nghĩa thống kê ($\Delta \text{coverage} > 0$, CI cụm không chứa 0) đồng thời giữ độ chính xác khi trả lời trên các dòng thôn $\ge 0,85$.

5. **Dữ liệu, thư viện cần thêm và quyết định chủ dự án:**
   - Bậc 1 (`L4`) và Bậc 2 (`L5`): **Không cần dữ liệu mới, không cần thư viện mới** (dùng `osmium` và `shapely` sẵn có).
   - Bậc 3 (`L6`) và tập kiểm tra ngoài cấp xã tỉnh khác: **Cần chủ dự án cho phép tải** (a) GeoNames `VN.zip` (CC-BY 4.0) hoặc phụ lục Nghị quyết HĐND về thôn/TDP (R6), và (b) thông báo trụ sở cấp xã tỉnh khác có ghi địa chỉ cũ (R5).

6. **Ước lượng công sức và rủi ro chính:**
   - **Công sức:** 1 gói (1–2 ngày cho `L4 + L5`; thêm 1–2 ngày nếu làm `L6` và tập ngoài tỉnh khác).
   - **Rủi ro chính:** (1) Tên thôn trùng tên một xã cũ ứng viên A nhưng thực chất nằm ở xã cũ ứng viên B (rủi ro của `L4`, đã nêu ở báo cáo [47](47_research_t2_external_plan.md) mục 6); (2) Đợt sáp nhập thôn/TDP năm 2025–2026 làm đổi tên thôn nếu nguồn không chốt đúng mốc $\le$ 30/06/2025.

---

### Phương án 3 (`PA3`): Khôi phục đa giác phường/xã cũ thiếu trong GADM qua sự kiện hành chính 2019–2024 (`GADM-EVENT-RECONSTRUCTION`)

1. **Các lớp dùng và luật kết hợp:**
   - Dùng lớp `L7 (GADM-RECON)` làm tầng nền cung cấp đa giác phường/xã cũ cho mọi hệ hình học (`GEOM`, `INDEX+GEOM`, `PA1`, `PA2`, `PA4`).
   - **Hai bước khôi phục tất định (không ghép mờ tùy tiện):**
     - *Bước 7a (`TYPE-UPGRADE-MATCH`):* Khi khóa cũ `(tỉnh cũ, huyện cũ, loại_xã + tên_xã)` trong `edges.csv` (mốc 30/06/2025) không khớp chính xác với `ADM_ADM_3` của GADM 4.1 (mốc 2022), cho phép khớp trong cùng `(tỉnh cũ, huyện cũ)` (kể cả khi huyện cũ đổi loại từ `Huyện` $\to$ `Thị xã` / `Thành phố` như Từ Sơn, Thuận Thành ở Bắc Ninh) nếu `tên_xã` chuẩn hóa N2 trùng khớp hoàn toàn và duy nhất, chỉ khác tiền tố loại đơn vị (`Xã` năm 2022 $\to$ `Phường` hoặc `Thị trấn` năm 2025).
     - *Bước 7b (`MERGER-2019-2024-UNION`):* Với các đơn vị cấp xã được thành lập giai đoạn 2019–2024 do hợp nhất toàn bộ 2–3 xã/phường cũ (theo Nghị quyết UBTVQH giai đoạn 2019–2021 và 2023–2024, ví dụ giả định: `Phường A` và `Phường B` năm 2022 nhập thành `Phường A - B` trước tháng 06/2025), dựng đa giác của đơn vị năm 2025 bằng phép hợp hình học `shapely.unary_union([P_A, P_B])`. Giữ nguyên cổng kiểm tra chất lượng của A8 v2/v3: tổng chồng lấn nội bộ $\le 5\%$, tổng diện tích các ứng viên cũ phủ $\ge 90\%$ đa giác phường mới P1.
   - **Cách xử lý phụ thuộc nguồn:** Đa giác khôi phục vẫn hoàn toàn từ GADM 4.1 và văn bản pháp quy 2019–2024, **độc lập 100% với nhãn và hình học của OSM**.

2. **Cơ chế lỗi nhắm tới và kỳ vọng định lượng có căn cứ:**
   - Nhắm trực tiếp vào **M7** (2.021/10.035 khóa cũ của `edges.csv` = 20,1% không khớp GADM 2022) và gián tiếp giảm lỗi **M1** ở các cụm đang bị tắt hình học.
   - **Căn cứ định lượng (đã đo ở báo cáo 42, 44, 46):**
     - Trên Data 07: Hiện có **13/23 cụm (87/600 dòng)** không dùng được hình học vì thiếu đa giác ứng viên; báo cáo [42](42_t2_geo_reverse_results.md) mục 3.2 đã đếm được rằng chỉ riêng việc bỏ tiền tố `TYPE_3` khi khớp đã nâng số vị trí ứng viên khớp từ **54/97 lên 73/97 (+19 vị trí ứng viên)**. Quan trọng hơn, trong 8 lỗi im lặng còn sót lại của `CONSENSUS` ở báo cáo [44](44_t2_geo_combo_results.md) mục 4, có **3/8 lỗi** (`09187`, `09265`, `27418`) xảy ra chính vì cụm không có hình học nên hệ thống không đo được đường và giữ nguyên câu trả lời sai của chỉ mục!
     - Trên TB729: Có **21/124 cụm** bị loại vì thiếu đa giác cũ GADM, làm **2/5 lỗi** của `CONSENSUS` trên TB729 mang cờ `STREET_EVIDENCE_LEN_SHARE_NA` (không có hình học để kiểm tra — báo cáo [46](46_t2_tb729_external_results.md) mục 1).
   - **Kỳ vọng (**SUY LUẬN** từ các số đo trên):** Mở khóa hình học cho **5–10 cụm trên Data 07** và **10–18 cụm trên TB729**, giúp chặn được tới **3/8 lỗi còn lại của CONSENSUS trên Data 07** và **1–2/5 lỗi trên TB729**, đồng thời tăng độ phủ của lớp `GEOM` ở các tỉnh có nhiều xã lên phường sau năm 2022 (Bắc Ninh, Bình Dương, TP.HCM/Thủ Đức).

3. **Cổng khả thi đo không nhãn trước khi chấm:**
   - Đo không nhãn trên bảng `edges.csv` (10.035 khóa cũ), Data 07 (23 cụm) và TB729 (124 cụm):
     1. Tỷ lệ khóa cũ khớp GADM toàn quốc tăng từ `8.014/10.035 (79,9%)` lên bao nhiêu sau Bước 7a và Bước 7b.
     2. Số cụm `QUALIFIED` + `QUALIFIED_COMPLEMENT` trên Data 07 (hiện tại `10/23` cụm, `513/600` dòng) và trên TB729 (hiện tại `97/124` cụm).
   - **Ngưỡng dừng:** Nếu số dòng đủ điều kiện hình học trên Data 07 tăng thêm $< 30$ dòng (tức dưới $543/600$) **và** số cụm đủ điều kiện trên TB729 tăng thêm $< 8$ cụm, dừng không chạy chấm lại các hệ.

4. **Giao thức đánh giá khai báo trước:**
   - Quy tắc khớp khóa GADM được khai báo cứng trước khi chấm, kiểm tra bằng cổng diện tích và chồng lấn không nhãn.
   - Chạy lại `INDEX+GEOM` và `PA1` trên Data 07 (ngoài fold $K = 5$ và LOCO 23, bộ lọc L2); kiểm tra xem hiệu ứng có lan ra thêm các cụm mới được mở khóa (`09xxx`, `27xxx`) để thu hẹp CI cụm hay không.
   - Kiểm tra ngoài: Chấm đóng băng trên tập ngoài (A15 hoặc tập ngoài tiếp theo).

5. **Dữ liệu, thư viện cần thêm và quyết định chủ dự án:**
   - Bước 7a (`TYPE-UPGRADE-MATCH`): **Không cần dữ liệu mới, không cần thư viện mới.**
   - Bước 7b (`MERGER-2019-2024-UNION`): Cần lập một bảng CSV nhỏ ánh xạ các đợt gộp xã 2019–2024 từ văn bản Nghị quyết UBTVQH công khai (hoặc chỉ làm Bước 7a + luật tách từ ghép tên xã như `"Văn Miếu - Quốc Tử Giám" -> {"Văn Miếu", "Quốc Tử Giám"}` trong cùng quận). **Cần chủ dự án quyết định** cho phép thêm bảng quy tắc khớp GADM 2022 $\to$ 2025.

6. **Ước lượng công sức và rủi ro chính:**
   - **Công sức:** 1 gói, khoảng 1–2 ngày làm việc.
   - **Rủi ro chính:** Hai xã cùng huyện có tên giống nhau nhưng khác loại (ví dụ vừa có `Thị trấn X` vừa có `Xã X` năm 2022); bắt buộc phải có điều kiện "chỉ khớp khi trong huyện cũ năm 2022 có **đúng 1** đơn vị mang tên `X`".

---

### Phương án 4 (`PA4`): Trọng số mật độ công trình viễn thám dọc hành lang đường + POI thương mại ngoài OSM (`CORRIDOR-TDW-EXT + OVERTURE-POI`)

1. **Các lớp dùng và luật kết hợp:**
   - **Vì sao phương án này khác hẳn `XWALK` và `POINT/HN` đã thất bại ở A8/A12/A13:**
     1. Trong A8/A12, `XWALK` thất bại vì hai lý do: (a) dùng building của OSM vốn cực thưa (21/23 cụm $< 25\text{ building/km}^2$), và (b) đếm building trên *toàn bộ diện tích phường giao*, biến nó thành một tiên nghiệm hằng số theo phường chứ không phụ thuộc vào con đường truy vấn (báo cáo [42](42_t2_geo_reverse_results.md) mục 3.4).
     2. Trong `PA4`, lớp `L8 (CORRIDOR-TDW-EXT)` dùng **chân đế công trình từ ảnh vệ tinh (Google Open Buildings v3 hoặc Microsoft ML Buildings — phủ kín Việt Nam, độc lập với OSM)** và chỉ tích phân diện tích công trình **bên trong hành lang $50\text{ m}$ dọc theo đoạn đường truy vấn** ($\text{Buffer}(S \cap W_{\text{new}}, 50\text{ m}) \cap P_i$). Nó trả lời câu hỏi địa lý cụ thể: *"Dọc theo con đường $S$ trong phường mới, nhà cửa thực tế nằm ở phần đất của phường cũ nào?"* (ví dụ đường đi qua phường cũ A suốt 800 m khu dân cư và chỉ quệt qua góc công viên/bờ sông không có nhà của phường cũ B).
     3. Lớp `L9 (OVERTURE-POI)` dùng điểm POI thương mại của Overture Maps (`places`, giấy phép CDLA-Permissive-2.0, **không chứa dữ liệu OSM**) để bổ sung điểm neo địa chỉ/tên đường ở nơi OSM thưa.
   - **Luật kết hợp chống đếm trùng (Fellegi–Sunter Grouped Block / Snorkel Correlated LF):**
     - Gom tất cả các lớp có nguồn OSM (`INDEX`, `POINT`, `HN`) thành một **khối phụ thuộc duy nhất** $B_{\text{OSM}} \in C \cup \{\text{ABSTAIN}\}$.
     - Khối hình học hành lang vệ tinh $B_{\text{SAT-CORRIDOR}}$ trả về ứng viên $u^*$ nếu tỷ trọng diện tích công trình dọc hành lang $p(u^* \mid S) \ge \tau_{\text{tdw}}$ (với $\tau_{\text{tdw}} \in \{0,90; 0,95\}$ và tổng số công trình dọc hành lang $\ge 10$).
     - Khối POI ngoài OSM $B_{\text{POI}}$ trả về ứng viên $u^*$ nếu các POI trên đường $S$ trong $W_{\text{new}}$ có độ thuần $= 1,0$ và hỗ trợ $\ge 2$.
     - **Quy tắc gộp:** Trả lời $u^*$ khi ít nhất một khối có câu trả lời và **không có hai khối nào trong $\{B_{\text{OSM}}, B_{\text{SAT-CORRIDOR}}, B_{\text{POI}}\}$ chỉ ra hai ứng viên khác nhau**; đồng thời nếu $|C_{\text{touch}}| \ge 2$ thì bắt buộc phải có sự đồng thuận của ít nhất một khối độc lập ngoài OSM ($B_{\text{SAT-CORRIDOR}}$ hoặc $B_{\text{POI}}$).

2. **Cơ chế lỗi nhắm tới và kỳ vọng định lượng có căn cứ:**
   - Nhắm vào **M4** (thiếu điểm trên đường trong OSM: 24/24 lỗi Data 07 không có điểm OSM ở phường đúng), **M6** (OSM thưa ngoài đô thị lõi: chỉ mục OSM chỉ có bằng chứng ở 12/199 dòng TB729) và **M1** (đường chạm nhẹ qua phần đất không có nhà của ứng viên thứ hai).
   - **Kỳ vọng (**SUY LUẬN**):**
     - Trên TB729 (88 dòng `STREET` + 5 dòng `STREET_LANE`), hiện chỉ có 59 dòng có đường chạm phường mới và 34 dòng được `INDEX+GEOM` trả lời; bổ sung `OVERTURE-POI` và `CORRIDOR-TDW-EXT` kỳ vọng nâng độ phủ trên nhóm có tên đường từ **32–45% lên 50–65%**.
     - Giải quyết cảnh báo S5 của báo cáo [43](43_research_t2_new_to_old.md) (thiếu building OSM ở 22/23 cụm Data 07).

3. **Cổng khả thi đo không nhãn trước khi chấm:**
   - Trước khi chấm bất kỳ nhãn nào:
     1. Đo mật độ công trình viễn thám (số building/km²) trên 23 cụm Data 07 và 124 cụm TB729; kiểm tra xem có bao nhiêu cụm đạt $\ge 500\text{ building/km}^2$ (so với chỉ 1/23 cụm của OSM ở báo cáo [44](44_t2_geo_combo_results.md) mục 5.5).
     2. Đo tỷ lệ dòng có tên đường của Data 07 và TB729 có $\ge 2$ POI trong `Overture places` khớp tên đường.
   - **Ngưỡng dừng:** Nếu $< 50\%$ cụm đạt mật độ công trình $\ge 500/\text{km}^2$ hoặc $< 15\%$ dòng có tên đường tìm thấy POI trong Overture, dừng nhánh tương ứng trước khi chấm.

4. **Giao thức đánh giá khai báo trước:**
   - Chọn ngưỡng $\tau_{\text{tdw}} \in \{0,90; 0,95; 0,98\}$ ngoài fold ($K = 5$, LOCO 23) trên Data 07 (L2), đóng băng hoàn toàn trước khi chạy trên tập ngoài.
   - Báo kèm chỉ số **"best-fit %"** kiểu ONS (báo cáo [43](43_research_t2_new_to_old.md) S6): mỗi câu trả lời kèm tỷ lệ % công trình dọc hành lang đường thuộc về phường cũ được chọn.

5. **Dữ liệu, thư viện cần thêm và quyết định chủ dự án:**
   - **Cần chủ dự án cho phép tải dữ liệu mới:**
     - Google Open Buildings v3 (CC-BY 4.0 / ODbL) hoặc Microsoft Global ML Building Footprints (CDLA-Permissive-2.0) cắt theo hộp bao (bounding box) của các tỉnh trong benchmark (để file `.parquet`/`.csv.gz` vừa bộ nhớ RAM 8 GiB, đọc theo từng chunk bằng `pyarrow` đã có sẵn).
     - Overture Maps theme `places` (CDLA-Permissive-2.0) cắt theo hộp bao Việt Nam (định dạng GeoParquet, đọc được bằng `pyarrow` + `shapely.from_wkb` trong `~/.venv_dacn`, **không cần cài `geopandas` hay `duckdb`**).
   - Mọi tệp tải về đặt trong `data/raw/` và `data/interim/` (gitignored), tuân thủ quyết định 1, 17, 18 của tài liệu [24](24_owner_decisions_20261015.md).

6. **Ước lượng công sức và rủi ro chính:**
   - **Công sức:** 1–2 gói, khoảng 3–4 ngày làm việc (gồm bước cắt dữ liệu theo bbox để chạy nhẹ trên 8 GiB RAM).
   - **Rủi ro chính:** Nếu con đường là ranh giới chạy giữa phố buôn bán sầm uất mà **cả hai bên đường** đều kín nhà cửa thuộc hai phường cũ khác nhau ($p(u_1 \mid S) \approx 0,50, p(u_2 \mid S) \approx 0,50$), `CORRIDOR-TDW-EXT` vẫn phải từ chối (nhưng từ chối đúng để tránh lỗi im lặng), không tự đoán được chẵn/lẻ nếu thiếu số nhà trên POI.

---

### Phương án 5 (`PA5`): Mở rộng tập kiểm tra ngoài độc lập + Khung kiểm định cụm lệch & Selective Risk Control (`EXTERNAL-BENCHMARK + CLUSTER-ROBUST EVAL`)

1. **Các lớp dùng và quy tắc thống kê:**
   - Nhắm trực tiếp vào cơ chế **M8** (nút thắt đánh giá: Data 07 chỉ có 23 cụm với cụm `00004` chiếm 58% = 350/600 dòng làm mọi CI cụm chạm 0 ở A12/A13; TB729 chỉ có 41 câu trả lời và đã thành tập phát triển; A15 chỉ được chấm đúng 1 lần cho các hệ đóng băng).
   - **Hai hợp phần:**
     1. *Hợp phần 5a — Khung thống kê chống lệch cụm (chạy được ngay bằng `numpy` thuần):*
        - Báo song song **Macro-Cluster Accuracy / Coverage / Silent-Error Rate** (trung bình có trọng số đều $1/G$ trên các cụm có câu trả lời, hoặc trọng số cắt ngọn $\min(n_g, 50)$) bên cạnh **Micro-Average** hiện hành, để một cụm `00004` (350 dòng) không chi phối 58% kết quả.
        - Bổ sung **kiểm định hoán vị dấu theo cụm (Cluster Sign-Flip Randomization Test / Wild Cluster Bootstrap với trọng số Rademacher $\pm 1$ hoặc Webb 6 điểm theo Cameron, Gelbach & Miller 2008 — S2)** cho hiệu ghép cặp $\Delta_g = \bar{d}_g$ trên $G$ cụm. Khi hiệu ứng cải thiện cùng chiều trên $4\dots 6$ cụm và bằng $0$ trên các cụm còn lại, kiểm định dấu theo cụm chính xác hơn percentile bootstrap truyền thống vốn dễ chạm 0 do xác suất lấy mẫu sót cụm $(1 - 3/23)^{23} \approx 4\% > 2,5\%$ (như đã phân tích ở báo cáo [44](44_t2_geo_combo_results.md) mục 1).
        - Báo đường **Selective Risk–Coverage** kèm ngưỡng hiệu chỉnh **Conformal Risk Control (CRC) theo cụm** (Angelopoulos et al. 2024 — S1), chọn ngưỡng trên các cụm huấn luyện ngoài fold để kiểm soát rủi ro mục tiêu $\alpha \in \{0,05; 0,10\}$ kèm cảnh báo độ rộng bảo đảm hữu hạn mẫu $O(1/G)$.
     2. *Hợp phần 5b — Nguồn đáp án độc lập dự phòng sau A15 (chỉ liệt kê và kiểm định dạng, chưa tải):*
        - Vì gói A15 (Techcombank + VIB, đang khóa) chỉ được chấm một lần để giữ tính kiểm tra ngoài sạch, nếu cần kiểm tra ngoài cho các hệ mới thiết kế ở PA1–PA4 (hoặc cho lớp thôn PA2), cần chuẩn bị **Tập ngoài đợt 2** từ các nguồn công khai có cùng cấu trúc *"thay đổi địa chỉ hành chính nhưng không thay đổi địa điểm"*:

| Nguồn ứng viên cho M8 | Loại địa chỉ chính | Có cột địa chỉ cũ & cùng một địa điểm? | Trạng thái kiểm định dạng |
|---|---|---|---|
| **E-Bank2:** Phụ lục thông báo đổi địa chỉ PGD của Sacombank (17 PGD, báo cáo 47 R3), VietinBank, BIDV, MB, ACB sau 01/07/2025 | Đô thị, trục phố chính (có số nhà, tên đường) across nhiều tỉnh | Sacombank (R3): **Có** cột địa chỉ hiện hữu và địa chỉ thay đổi, vị trí giữ nguyên (`TÓM TẮT`). VietinBank/BIDV: có thông báo đổi địa chỉ không đổi địa điểm (`TÓM TẮT`, cần mở file đính kèm kiểm cột). *Lưu ý:* Vietcombank (R4) **đã loại** vì không có phường cũ. | TÓM TẮT (cần chủ dự án cho phép mở/tải PDF phụ lục). |
| **E-Gov2:** Thông báo địa chỉ trụ sở UBND phường/xã mới của tỉnh khác: Đà Nẵng (TB 73/TB-UBND, 94 phường/xã), Quảng Ninh (TB 166/TB-UBND) | Hỗn hợp đô thị + nông thôn (có nhiều địa chỉ thôn/xóm để kiểm tra ngoài cho `PA2`) | Có danh sách trụ sở 94 phường/xã mới (`TÓM TẮT`, báo cáo 47 R5); **chưa xác minh** có ghi kèm "(địa chỉ cũ: ...)" như TB729 hay không. | TÓM TẮT (cần chủ dự án cho phép mở văn bản kiểm cột địa chỉ cũ trước khi lập gói). |
| **E-Tax/Treasury:** Thông báo địa chỉ trụ sở Đội Thuế liên huyện / Phòng Giao dịch Kho bạc Nhà nước khu vực từ 01/07/2025 | Đường phố trung tâm quận/huyện cũ | Thường ghi *"Trụ sở đặt tại: [Địa chỉ mới] (trụ sở Chi cục Thuế / KBNN [Huyện cũ] trước đây)"* $\to$ suy ra được quận/huyện cũ nhưng đôi khi thiếu tên phường/xã cũ (**SUY LUẬN**). | TÓM TẮT (ưu tiên thấp hơn E-Bank2 và E-Gov2). |

2. **Cơ chế lỗi nhắm tới và kỳ vọng định lượng có căn cứ:**
   - Nhắm vào **M8** (vòng lặp OSM, ít cụm, lệch cụm `00004`, cạn tập kiểm tra ngoài sạch).
   - **Căn cứ định lượng:** Theo tính toán cỡ mẫu nhị thức ở báo cáo [47](47_research_t2_external_plan.md) mục 1 (D3), để sai số chuẩn (SE) của độ chính xác khi trả lời đạt biên $\pm 0,03$ cần khoảng **124 đến 278 câu trả lời** (so với chỉ 41 câu trả lời hợp nhất trên TB729).

3. **Cổng khả thi đo không nhãn trước khi chấm:**
   - Với Hợp phần 5a: Kiểm thử hàm kiểm định hoán vị dấu cụm và macro-cluster CI trên dữ liệu giả lập + tái lập bảng A12/A13 đã freeze.
   - Với Hợp phần 5b (nếu chủ dự án cho phép tải): Trước khi chấm, đếm số dòng qua bộ lọc nhất quán `edges.csv` (`RESOLVED`) và tổng số câu trả lời của hệ mốc; nếu $< 100$ câu trả lời (hoặc $< 150$ khi gộp), gắn cờ `UNDERPOWERED` như giao thức A15.

4. **Giao thức đánh giá khai báo trước:**
   - Mọi hệ từ PA1–PA4 phải chốt tham số trên Data 07 và khóa manifest (`SHA-256`) **trước khi** đọc hay chấm trên tập kiểm tra ngoài mới.
   - Người kiểm mù 100% các dòng được ít nhất một hệ trả lời (theo đúng mẫu `scripts/96_prepare_tb729_gold_check.py` đã đạt 41/41 trên TB729).

5. **Dữ liệu, thư viện cần thêm và quyết định chủ dự án:**
   - Hợp phần 5a: **Không cần dữ liệu mới, không cần thư viện mới** (`numpy` thuần).
   - Hợp phần 5b: **Cần chủ dự án cho phép** mở đọc và tải phụ lục E-Bank2 / E-Gov2 (chỉ làm nếu sau khi chấm A15 vẫn cần một tập kiểm tra ngoài sạch mới cho các hệ PA1–PA4).

6. **Ước lượng công sức và rủi ro chính:**
   - **Công sức:** Hợp phần 5a: 1 ngày; Hợp phần 5b: 2–3 ngày (gồm thời gian chủ dự án kiểm mù đáp án khoảng 1–2 giờ).
   - **Rủi ro chính:** Phụ lục của một số tỉnh/ngân hàng chỉ ghi địa chỉ mới mà không ghi phường/xã cũ (như TB243 của TP.HCM hay Vietcombank R4), nên bắt buộc phải kiểm tra 1 trang mẫu trước khi trích xuất.

---

## 5. Bảng xếp hạng các phương án

| Hạng | Phương án | Cơ chế giải quyết | Lợi ích kỳ vọng (có căn cứ) | Chi phí / Công sức | Rủi ro chính | Phụ thuộc phép của chủ dự án |
|---|---|---|---|---|---|---|
| **1** | **PA1 (`LANE-GEOM + EPSILON-VETO`)** | **M1, M2, M3** | Chặn tối đa 16–21/24 lỗi im lặng của Data 07 và 5/5 lỗi của `INDEX+GEOM` trên TB729 (`p02_r01` trong ngõ + 4 lỗi trục sát biên). | **Thấp:** 1 gói (1,5–2 ngày), 0 thư viện mới, 0 dữ liệu mới. | Giảm lỗi bằng từ chối nên giảm nhẹ độ phủ; CI micro 23 cụm trên Data 07 có thể vẫn rộng. | **Không cần tải nguồn mới** (chỉ cần duyệt mở gói). |
| **2** | **PA2 (`HAMLET-CASCADE` bậc 1–2, tùy chọn bậc 3)** | **M5, M6** | Mở khóa 53,2% dòng TB729 đang có độ phủ 0%; riêng bậc 1 (`NAME-IN-TEXT`) đã có 14/100 dòng khớp duy nhất 1 ứng viên (+41% số câu trả lời trên TB729). | **Thấp–Trung bình:** 1 gói (1–2 ngày cho bậc 1–2; +1–2 ngày nếu thêm bậc 3). | Thôn trùng tên xã cũ nhưng nằm ở xã khác; thôn mới sáp nhập nếu nguồn bậc 3 lệch mốc thời gian. | Bậc 1–2: **Không cần tải nguồn mới**. Bậc 3 (NQ HĐND / GeoNames) + tập ngoài cấp xã: **Cần xin phép tải**. |
| **3** | **PA3 (`GADM-RECON 2019–2024`)** | **M7**, hỗ trợ M1 | Khôi phục đa giác cho phần lớn trong 2.021 khóa cũ đang thiếu; mở khóa hình học cho 19/43 vị trí ứng viên thiếu của Data 07 và chặn tới 3/8 lỗi còn sót của `CONSENSUS`. | **Thấp:** 1 gói (1–2 ngày), 0 thư viện mới (có thể gộp chung vào PA1). | Đơn vị trùng tên trong cùng huyện nếu không khóa chặt điều kiện duy nhất. | Bước 7a (xã $\to$ phường): **Không cần tải nguồn mới**. Bước 7b (bảng gộp 2019–2024): **Cần duyệt bảng quy tắc**. |
| **4** | **PA5 (`CLUSTER-ROBUST EVAL + EXT-BENCHMARK`)** | **M8** | Khắc phục hiện tượng cụm `00004` nuốt 58% trọng số làm CI chạm 0; chuẩn bị tập ngoài sạch sau khi A15 được dùng một lần. | **Thấp (5a) / Trung bình (5b):** 1 ngày cho thống kê 5a; 2–3 ngày nếu thu thập tập ngoài 5b. | Tốn thời gian kiểm mù của chủ dự án (1–2 giờ) nếu làm 5b; một số thông báo tỉnh không ghi địa chỉ cũ. | Hợp phần 5a: **Không**. Hợp phần 5b: **Cần xin phép mở/tải phụ lục mới**. |
| **5** | **PA4 (`CORRIDOR-TDW-EXT + OVERTURE-POI`)** | **M4, M6**, hỗ trợ M1 | Thay building OSM quá thưa (1/23 cụm dùng được) bằng building vệ tinh phủ kín + POI thương mại độc lập OSM; tăng độ phủ đường phố ngoài lõi đô thị từ 32–45% lên 50–65% (**SUY LUẬN**). | **Cao nhất:** 1–2 gói (3–4 ngày), cần cắt GeoParquet theo bbox cho vừa 8 GiB RAM. | Đường phố thương mại mà cả hai bên biên đều kín nhà cửa thì tỷ trọng 50/50 vẫn phải từ chối. | **Bắt buộc cần chủ dự án cho phép tải** Google/Microsoft Buildings và/hoặc Overture `places`. |

*Gợi ý lộ trình gộp gói tối ưu:* Có thể gộp **PA1 + Bước 7a của PA3 + Hợp phần 5a của PA5** thành một gói duy nhất không cần dữ liệu ngoài (khoảng 2–3 ngày), và chạy **PA2 bậc 1–2** thành gói thứ hai (1–2 ngày).

---

## 6. Danh sách không nên làm (có lý do và căn cứ thực nghiệm)

1. **Không làm thêm bất kỳ biến thể nào của nội suy số nhà dọc trục (`HN`), điểm láng giềng (`POINT`) hay thuật toán nối trục đường từ dữ liệu OSM:**
   - *Lý do:* Gói A7 ([41](41_t2_reverse_v2_results.md)), A12 ([44](44_t2_geo_combo_results.md)) và A13 ([45](45_t2_hn_axis_results.md)) đã chứng minh bằng số đếm rằng ở **24/24 lỗi im lặng của Data 07**, phường cũ đúng có **0 điểm địa chỉ nào trên đường trong OSM**, và `HN-VETO` xảy ra **0 lần** trên toàn bộ lưới tham số. Khi dữ liệu nguồn OSM không có điểm ở phường đúng, mọi phép biến đổi hình học trục đường hay nội suy khoảng số nhà trên OSM đều không thể sinh ra bằng chứng đúng.
2. **Không dùng lại trọng số công trình từ building của OSM (`XWALK` trên OSM):**
   - *Lý do:* Báo cáo [44](44_t2_geo_combo_results.md) mục 5.5 đã đo mật độ building OSM: chỉ **1/23 cụm** (`00070`) đạt ngưỡng $500\text{ building/km}^2$, còn 21/23 cụm có mật độ $< 25\text{ building/km}^2$. Ngoài ra, tính trọng số trên toàn phần giao phường cũ $\cap$ phường mới chỉ tạo ra một tiên nghiệm cố định theo phường, làm tăng lỗi im lặng (244 lỗi ở `XWALK-ARGMAX`, 31 lỗi/73 trả lời ở `XWALK-SCORE`, báo cáo [42](42_t2_geo_reverse_results.md) mục 3.1).
3. **Không chỉnh tham số, chọn ngưỡng hay chọn mô hình trên TB729 hoặc A15:**
   - *Lý do:* Từng dòng lỗi của TB729 đã được đọc và phân tích (báo cáo [46](46_t2_tb729_external_results.md) mục 3); nếu chọn ngưỡng trên TB729 sẽ gây rò rỉ tập phát triển/kiểm tra trên cỡ mẫu rất nhỏ (41 câu trả lời, 6 câu sai). A15 là tập kiểm tra ngoài đang khóa, chỉ được dùng để chấm đánh giá các hệ đã đóng băng.
4. **Không dùng lưới dân số WorldPop / GHSL (độ phân giải 100 m) để phân định hai bên một con đường phố (`M1`):**
   - *Lý do:* Độ phân giải 100 m $\times$ 100 m lớn hơn chiều rộng của hầu hết các con phố và ngõ đô thị Việt Nam (thường 6–30 m), lại bị lệch tâm pixel so với tim đường, nên không thể phân biệt nhà nằm bên trái hay bên phải ranh giới đường phố (**SUY LUẬN** từ thông số kỹ thuật D6).
5. **Không gọi API bản đồ thương mại (Google Maps Geocoding API, HERE, Vietbando) hoặc dùng LLM sinh trực tiếp tên phường cũ làm lớp mặc định:**
   - *Lý do:* (a) Điều khoản Google Maps Platform (M1_API) cấm lưu trữ tọa độ lâu dài, cấm tạo bảng ánh xạ dẫn xuất và cấm ghép với đa giác không phải của Google (như GADM/OSM); (b) LLM không biết ranh giới cắt theo số nhà chẵn/lẻ của đợt cải cách 01/07/2025, dễ bịa đặt có vẻ hợp lý (*hallucination*) và không có xác suất hiệu chuẩn để từ chối an toàn theo quyết định 13 của tài liệu [24](24_owner_decisions_20261015.md); (c) tốn chi phí API và không tái lập ngoại tuyến được.

---

## 7. Giới hạn của research này

1. **Mức độ đọc nguồn:** Các bài báo học thuật mới bổ sung trong báo cáo này (W1–W4, G1, C1–C2, S1–S2) và thông tin giấy phép của Google Open Buildings, Microsoft Footprints, Overture `places`, GeoNames, WorldPop đều ở mức **TÓM TẮT** (qua công cụ tìm kiếm web), chưa tải tệp dữ liệu về kiểm tra schema thực tế trên máy vì tuân thủ ràng buộc không tải dữ liệu.
2. **Chưa xác minh nội dung bên trong các PDF thông báo tỉnh khác (R5 — Đà Nẵng, Quảng Ninh) và ngân hàng khác (Sacombank, VietinBank):** Mới biết văn bản tồn tại qua tóm tắt tìm kiếm; chưa mở file đính kèm để đếm xem có cột "địa chỉ cũ" đầy đủ cấp phường/xã hay không.
3. **Độ phủ thực tế của `HAMLET-OSM` (`L5`) tại ngoại thành Hà Nội chưa được đếm:** Chỉ mục địa chỉ OSM rất thưa ở ngoại thành (12/199 dòng TB729), nhưng các node địa danh `place=hamlet|village` thường được cộng đồng OSM nhập từ bản đồ hành chính sớm hơn số nhà; tỷ lệ khớp thực tế phải đợi bước chạy cổng không nhãn (`--layers-only`) mới biết chắc chắn.
4. **Độ lệch biên cụ thể trên TB729:** Việc 4/5 lỗi mặt phố của TB729 (`p03_r03`, `p05_r08`, `p15_r01`, `p15_r07`) rơi vào dải biên $\epsilon \in [25, 50]\text{ m}$ là **SUY LUẬN** từ cơ chế của Data 07 và mô tả ở báo cáo [46](46_t2_tb729_external_results.md) mục 3, chưa chạy đo khoảng cách hình học trực tiếp trên TB729.

---

## 8. Các câu hỏi cần chủ dự án quyết định

Để chuyển từ bản research này sang hiện thực gói tiếp theo trước hạn dữ liệu 16/11 (hạn cứng 23/11), xin chủ dự án quyết định 5 điểm sau:

1. **Ưu tiên điểm vận hành (Độ an toàn vs. Độ phủ):** Trên các đường phố chạy qua/sát ranh giới nhiều phường cũ, chủ dự án ưu tiên **giảm tối đa lỗi im lặng** (bằng lớp phủ quyết biên `PA1`, chấp nhận độ phủ trên Data 07 có thể lùi từ `0,630` về vùng `0,48–0,55` nhưng an toàn hơn khi ra ngoài OSM) hay ưu tiên **giữ độ phủ tối đa $\ge 0,630$**?
2. **Cho phép mở gói không cần dữ liệu mới (`PA1 + PA3 bước 7a + PA2 bậc 1–2`):** Chủ dự án có đồng ý cho hiện thực ngay tổ hợp lớp chạy trên dữ liệu đã có trong repo (`LANE-GEOM`, `EPSILON-BOUNDARY-VETO`, khớp nâng cấp `Xã → Phường` trên GADM 4.1, và lớp thôn `NAME-IN-TEXT` + `HAMLET-OSM`) không?
3. **Cho phép tải nguồn phụ trợ ngoài OSM (cho `PA2 bậc 3` và `PA4`):** Chủ dự án có cho phép tải (chỉ lưu trong `data/raw/` và `data/interim/` gitignored, giống quyết định 17–18):
   - (a) **GeoNames `VN.zip`** (vài MB, CC-BY 4.0) và/hoặc **phụ lục Nghị quyết HĐND Hà Nội về thôn/TDP** để tăng độ phủ địa chỉ thôn/xóm (`M5`)?
   - (b) **Overture Maps theme `places`** (CDLA-Permissive-2.0) hoặc **Google/Microsoft Building Footprints** cắt theo hộp bao để làm lớp bằng chứng độc lập với OSM (`M4, M6`)?
4. **Quy hoạch sử dụng gói A15 (Techcombank + VIB):** Chủ dự án muốn chấm A15 ngay cho 7 hệ đã đóng băng của A14 trước, hay đợi đóng băng thêm hệ mới từ `PA1`/`PA2`/`PA3` rồi chấm một lần duy nhất trên A15 để không làm hao phí tập kiểm tra ngoài?
5. **Mở đọc nguồn kiểm tra ngoài dự phòng (`PA5`):** Chủ dự án có cho phép mở đọc (chưa lưu vào repo) các thông báo trụ sở của Đà Nẵng (TB 73/TB-UBND), Quảng Ninh (TB 166/TB-UBND) và thông báo của Sacombank/VietinBank để kiểm tra xem văn bản nào có cột "địa chỉ cũ" dùng làm tập kiểm tra ngoài cho lớp thôn (`PA2`) không?
