# Prompt A8: T2 mới→cũ bằng hình học đường và bảng chuyển đổi có trọng số (Sonnet 5.5 high)

Dùng như [17o](17o_agent_prompts_a6_a7.md): Khối chung của [07](07_agent_prompts_group1.md) + "Quy tắc chung" của 17o + khối dưới đây. Phiên điều phối review trực tiếp (yêu cầu của chủ dự án ngày 03/11/2026). **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 826 test, 818 PASS / 8 SKIP / 0 FAIL). Chủ dự án yêu cầu: báo rõ có cải thiện hay không; nếu không thì phân tích vì sao.

Căn cứ:
- [33](../33_t2_reverse_results.md): A2 ABSTAIN, 24 lỗi im lặng ở độ phủ 0,433, mốc chính.
- [41](../41_t2_reverse_v2_results.md): A7 âm. Cả 24 lỗi của ABSTAIN có phường cũ đúng với 0 dòng trong chỉ mục địa chỉ trên cùng đường; cần bằng chứng ngoài chỉ mục.
- [36](../36_t2_spatial_results.md): P1 dựng đa giác phường mới (98,0% đơn vị) và thử đa giác phường cũ từ lịch sử. Luật rộng (phiên bản `administrative` cuối cùng ≤ 30/06/2025, cho phép đổi `historic` sau đó) dựng được 1.864/2.343 quan hệ cấp 8; luật này chọn hậu nghiệm sau v1 của P1. Độ phủ theo khóa cũ của `edges.csv` **chưa đo**.
- Đầu ra cục bộ của P1: `data/interim/osm/boundaries_s4_v3/` (`ward_relations.csv`, `old_ward_relations.csv`, `element_points.csv`, ...). Mã: `src/data/osm_boundaries.py`, `scripts/88`.
- Nghiên cứu: crosswalk có trọng số của NHGIS (https://www.nhgis.org/geographic-crosswalks) và target-density weighting (Schroeder 2007; https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703); mã hóa địa chỉ lịch sử theo trục đường (https://s4.ad.brown.edu/Projects/UTP/MapsWithoutED.htm; https://pelias.io/milestones/interpolation/design_doc.html).

```text
NHIỆM VỤ: thử hai nguồn bằng chứng ngoài chỉ mục địa chỉ cho T2 mới→cũ trên Data 07:
(1) HÌNH HỌC ĐƯỜNG: đường có tên trong truy vấn → các way highway cùng street_key (phiên bản ≤ 30/06/2025) nằm trong/giao đa giác phường MỚI của truy vấn → giao với đa giác các phường CŨ ứng viên (edges.csv). Đường chỉ đi qua đúng một ứng viên thì trả lời.
(2) BẢNG CHUYỂN ĐỔI CÓ TRỌNG SỐ: không có bằng chứng đường thì xếp hạng ứng viên theo số công trình (building của OSM, phiên bản ≤ 30/06/2025) nằm trong phần giao phường cũ ∩ phường mới; dùng làm điểm, không phải nhãn.

File bạn sở hữu: src/evaluation/t2_geo_reverse.py, scripts/92_run_t2_geo_reverse.py, tests/test_t2_geo_reverse.py, data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1/, docs/sprints/sprint_04/42_t2_geo_reverse_results.md. Hình học trung gian chỉ ở data/interim/osm/geo_reverse_s4_v1/ (gitignored). Import, không sửa: osm_boundaries.py, t2_reverse.py, t2_reverse_v2.py, t2_lookup.py, t2_scorer.py, stats.py, scripts 86/88/91. Không sửa run cũ, không xoá run.

Yêu cầu:
0. CỔNG KHẢ THI (trước mọi thiết kế chấm). Đo: với 600 dòng Data 07, bao nhiêu dòng có ĐỦ đa giác phường cũ cho mọi ứng viên; bao nhiêu có ít nhất đáp án đúng có đa giác; theo cụm. Khớp quan hệ cũ → khóa cũ (tỉnh|huyện|phường) chặt như P1 (tên chính xác kể cả loại đơn vị, phân biệt bằng đa giác tỉnh/huyện cũ hoặc thẻ; mơ hồ thì UNRESOLVED). Kiểm chất lượng đa giác cũ bằng chồng nhau giữa các phường cũ cùng huyện và tổng diện tích so với phường mới tương ứng (ngưỡng khai báo trước). Nếu < 30% dòng có đủ đa giác thì DỪNG, báo cáo khả thi và lý do; không ép chạy tiếp.
1. Tái lập mốc: ABSTAIN và STREET-REV-MAIN của A2 trên L2 (dùng hàm có sẵn); khớp 33 thì mới chạy tiếp.
2. CHỐNG RÒ RỈ: loại 600 phần tử Data 07 và 1.631 phần tử OSM diff khỏi phép đếm công trình và khỏi mọi chỉ mục; hình học đường lấy từ way highway (không phải way địa chỉ). Ghi rõ phần vòng lặp còn lại: nhãn Data 07 và đa giác đều từ OSM.
3. HỆ (khai báo trước trong run_manifest.json, DECLARED_BEFORE_SCORING; buffer đường, độ dài giao tối thiểu, ngưỡng điểm):
   - GEOM: chỉ hình học đường.
   - INDEX+GEOM: A2 ABSTAIN trả lời thì giữ; không thì dùng GEOM; hai bên mâu thuẫn thì từ chối.
   - XWALK-SCORE: điểm = tỷ lệ công trình của ứng viên trong phần giao; trả lời khi điểm ≥ ngưỡng.
   - FULL: INDEX → GEOM → XWALK theo thứ tự, với ngưỡng XWALK chọn ngoài fold.
   - Thêm mốc: XWALK-ARGMAX trả lời mọi dòng (so với DEFAULT-MAIN 0,077), để đo riêng giá trị của trọng số công trình.
4. CHỌN NGOÀI FOLD như A7 (cùng K = 5 theo cụm, seed 20261103, `00004` một fold; thêm LOCO). Báo số gộp ngoài fold.
5. TIÊU CHÍ CẢI THIỆN (khai báo trước, giống A7): so với ABSTAIN của A2 trên số ngoài fold, (a) ít lỗi im lặng hơn ở độ phủ ≥ 0,433, hoặc (b) độ phủ cao hơn với lỗi im lặng ≤ 24; CI cụm (k = 23) của Δ không chứa 0. Ghi riêng: bao nhiêu trong 24 lỗi của A2 được sửa hoặc chuyển thành từ chối, và kết quả trên "Tách — một phần".
6. PHÂN TÍCH nếu không cải thiện: tách nguyên nhân bằng số đếm: thiếu đa giác cũ; đường không tìm thấy hình học; đường đi qua ≥ 2 ứng viên; đa giác cũ lệch (chồng nhau, sai diện tích); nhãn OSM của gold khác vị trí hình học. Ghi rõ chỗ nào là suy luận.
7. Báo cáo 42: tiêu đề nêu kết luận đo được; mục "Có cải thiện không" trả lời thẳng; cổng khả thi; bảng; risk–coverage; giới hạn (vòng lặp OSM, luật đa giác cũ hậu nghiệm từ P1, một cụm chiếm phần lớn); nguồn nghiên cứu ở trên; lệnh tái lập; số test.

GIỚI HẠN CHẠY: không gọi mạng, không cài gì (shapely có trong ~/.venv_dacn, không có pyproj); dừng và báo nếu > 90 phút hoặc RSS > 8 GB. XONG KHI: có số hoặc lý do dừng; test PASS; bộ test cũ không đổi. Không commit, không push.
```
