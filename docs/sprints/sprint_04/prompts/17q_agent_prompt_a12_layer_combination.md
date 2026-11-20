# Prompt A12: T2 mới→cũ kết hợp các lớp bằng chứng và đầu lọc (Sonnet 5.5 high)

Dùng như [17p](17p_agent_prompt_a8_geo_reverse.md): Khối chung của [07](07_agent_prompts_group1.md) + "Quy tắc chung" của [17o](17o_agent_prompts_a6_a7.md) + khối dưới đây. Phiên điều phối review trực tiếp. Yêu cầu của chủ dự án ngày 04/11/2026: thử lại các hướng của research ([43](../43_research_t2_new_to_old.md)) có khả năng cho kết quả tốt hơn và kết hợp các lớp hoặc đầu lọc để cải thiện kết quả chính. **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 862 test, 854 PASS / 8 SKIP / 0 FAIL, 03/11/2026). Báo rõ có cải thiện hay không; nếu không thì phân tích vì sao. Kết quả âm được chấp nhận ([24](../24_owner_decisions_20261015.md) quyết định 2).

Căn cứ:
- [42](../42_t2_geo_reverse_results.md) Phần 3 (A8 v3, GADM): trên L2, K = 5 ngoài fold, ABSTAIN 260 trả lời / 24 lỗi im lặng (độ phủ 0,433); **INDEX+GEOM 378 / 24 (0,630), mốc tốt nhất hiện tại**; GEOM 217 / 5; FULL 347 / 28; XWALK-SCORE 73 / 31. INDEX+GEOM giữ câu trả lời của chỉ mục khi hình học chạm nhiều ứng viên. 21/24 lỗi của A2 là đường đi qua ít nhất hai ứng viên, trong đó có đáp án đúng.
- [41](../41_t2_reverse_v2_results.md): cả 24 lỗi có phường cũ đúng với 0 dòng trong chỉ mục; nhiều lỗi có số nhà nằm ngoài khoảng số nhà của chỉ mục, cách nhiều chục số.
- [43](../43_research_t2_new_to_old.md) mục 3: hướng 3 (best-fit %), 4 (nội suy số nhà dọc trục đường), 5 (độ đầy đủ building theo cụm), 6 (selective classification, AURC) chưa làm.
- Mã A8: `src/evaluation/t2_geo_reverse.py` (`street_lengths`, `building_counts`, `rule_*`, `param_grid`), `scripts/92_run_t2_geo_reverse.py` (`GeoRun`: tái lập, `load_geometry`, `gate`, `oof`, `cand_polys`). Hình học: `data/interim/osm/geo_reverse_s4_v3/old_wards.csv` (GADM), `data/interim/osm/geo_reverse_s4_v1/streets.csv` và `buildings_bbox.npy` (OSM), đa giác phường mới của P1 qua `GeoRun.new_polygons_for_data07`.

Số do điều phối đo ngày 04/11/2026 bằng mã A8 (tự đo lại; chỉ đếm, không chấm hệ nào):
- `osm_old_snapshot_full.csv`: 4.057 dòng nằm trên các `street_key` của 600 truy vấn. Toạ độ của mọi phần tử snapshot (node lẫn way, góc nhìn cũ) đã có trong `data/interim/osm/boundaries_s4_v3/element_points.csv` (`source = snapshot`, 26.361 dòng); cột `HinhHoc` của way chỉ là fingerprint. Sau bộ lọc L2 (id, chuỗi, cặp số nhà–đường của Data 07): 2.951 điểm, trong đó 2.359 có thẻ phường, **592 không có thẻ phường** (chỉ mục A2 bỏ các dòng này), 2.661 có số nhà.
- Trên 600 dòng: 87 dòng thuộc phường không dùng được hình học; 326 dòng có ít nhất một điểm cùng đường nằm trong đúng một đa giác ứng viên (trong đa giác phường mới, buffer khoảng 50 m); 56 dòng có điểm rơi vào ít nhất hai ứng viên; 224 dòng có điểm cùng chẵn/lẻ với số nhà truy vấn.
- **Chẩn đoán có nhìn đáp án (chỉ để đặt kỳ vọng, không dùng để chọn):** trong 24 lỗi của A2, 3 thuộc phường không dùng được, 20 có điểm cùng đường, nhưng chỉ **2** có điểm nằm trong đa giác của đáp án đúng; láng giềng gần nhất cùng chẵn/lẻ chỉ ra đáp án đúng ở 1/12. Vậy lớp điểm láng giềng **gần như không sửa được** 24 lỗi; cơ chế duy nhất có thể đặt truy vấn vào phường đúng khi phường đó không có điểm nào là ngoại suy vị trí số nhà dọc trục đường. Lợi ích thực tế nhiều khả năng đến từ đầu lọc (giảm lỗi im lặng bằng cách từ chối) và từ điểm không có thẻ phường (tăng độ phủ).

```text
NHIỆM VỤ: T2 mới→cũ trên Data 07. Thêm hai lớp bằng chứng mới, một đầu lọc theo tỷ lệ độ dài đường, rồi kết hợp với các lớp có sẵn (INDEX của A2, GEOM và XWALK của A8 v3) theo vài luật khai báo trước và một điểm selective classification. Mục tiêu đo: ít lỗi im lặng hơn mốc ở cùng mức phủ, hoặc phủ nhiều hơn với cùng số lỗi.

File bạn sở hữu: src/evaluation/t2_geo_combo.py, scripts/93_run_t2_geo_combo.py, tests/test_t2_geo_combo.py, data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1/, docs/sprints/sprint_04/44_t2_geo_combo_results.md. Trung gian (nếu cần) chỉ ở data/interim/osm/geo_combo_s4_v1/ (gitignored). Import, không sửa: t2_geo_reverse.py, scripts/92 (dùng lại GeoRun bằng import hoặc kế thừa), osm_boundaries.py, t2_reverse.py, t2_reverse_v2.py, t2_lookup.py, t2_scorer.py, stats.py, scripts 86/88/91. Không sửa run cũ, không xoá run. GADM: quyết định 17, không phát hành lại; data/processed chỉ chứa số tổng hợp, tên đơn vị hành chính, mã phường và ID_Node, không toạ độ hay hình học.

Yêu cầu:
1. TÁI LẬP trước mọi việc khác: chạy lại đường A8 v3 trong bộ nhớ (cùng tham số, seed, fold) và khớp đúng bảng t2g_main của t2_geo_reverse_20261103_v3 cho ABSTAIN, GEOM, INDEX+GEOM (L1, L2, L3; K = 5 và LOCO 23). Lệch thì dừng, báo lệch, không chấm gì.

2. LỚP MỚI (mỗi lớp trả về một ứng viên hoặc None kèm mã lý do và số đo; không lớp nào nhìn đáp án):
   a. POINT (láng giềng có toạ độ): các phần tử snapshot cùng street_key, toạ độ từ element_points.csv, sau đúng bộ lọc rò rỉ của A2 cho L1/L2/L3 (L3 loại thêm 1.631 phần tử OSM diff), nằm trong đa giác phường mới của truy vấn (buffer khai báo). Định vị mỗi điểm bằng đa giác GADM của ứng viên (point-in-polygon; rơi vào 0 hoặc ≥ 2 ứng viên thì bỏ). Dùng cả điểm không có thẻ phường. Không dùng thẻ phường của điểm làm nhãn ở lớp này; vị trí là bằng chứng. Bằng chứng: láng giềng gần nhất cùng chẵn/lẻ theo số nhà (khoảng cách số nhà δ), và tỷ lệ điểm của từng ứng viên.
   b. HN (vị trí số nhà dọc trục đường, hướng 4 của 43): gộp các way highway của đường trong phường mới thành một tuyến (nếu không gộp được thành một tuyến liên tục thì lớp trả None, lý do NON_LINEAR_STREET); chiếu các điểm POINT có số nhà, cùng chẵn/lẻ với truy vấn, lên tuyến (linear referencing, toạ độ mét như _metric của A8). Cần ≥ n_min điểm và |Spearman(số nhà, vị trí)| ≥ ρ_min. Ước lượng vị trí truy vấn bằng hồi quy tuyến tính số nhà → vị trí (hoặc nội suy giữa hai láng giềng kẹp hai bên khi có); ngoại suy tối đa d_max mét ngoài điểm xa nhất. Đặt điểm lên tuyến, định vị bằng đa giác GADM ứng viên với dung sai buffer; mơ hồ thì None. Ghi cờ INTERPOLATED / EXTRAPOLATED và khoảng cách ngoại suy.
   c. LEN-SHARE (đầu lọc): tỷ lệ độ dài đường trong phường mới thuộc từng ứng viên, tính từ GeoEvidence.lengths của A8 ở buffer b; best-fit % theo kiểu ONS (hướng 3).
   d. DENSITY (hướng 5, chỉ chẩn đoán và đầu lọc cho XWALK): số building trên km² của phần giao ứng viên ∩ phường mới; báo theo cụm.

3. HỆ KẾT HỢP (khai báo trước trong run_manifest.json, DECLARED_BEFORE_SCORING, mỗi hệ một lưới tham số nhỏ; thêm mốc ABSTAIN và INDEX+GEOM):
   - CONSENSUS: như INDEX+GEOM, nhưng câu trả lời của chỉ mục chỉ được giữ khi LEN-SHARE của chính ứng viên đó ≥ τ_L (đường không có phần đáng kể ở ứng viên khác) hoặc khi phường không có hình học dùng được; không đạt thì từ chối với lý do INDEX_MULTI_TOUCH.
   - CONSENSUS+POINT: như CONSENSUS; dòng bị từ chối hoặc chưa có câu trả lời được trả lời bằng POINT khi láng giềng gần nhất có δ ≤ δ_max và không mâu thuẫn với GEOM.
   - CONSENSUS+POINT+HN: như trên, thêm HN cho dòng còn lại; HN mâu thuẫn với câu trả lời đã có thì từ chối.
   - VOTE: mỗi lớp (INDEX, GEOM, POINT, HN, XWALK nếu DENSITY ≥ ngưỡng) bỏ một phiếu; trả lời khi ≥ m phiếu đồng ý và không lớp nào chỉ ứng viên khác; m chọn ngoài fold.
   - SCORE (selective classification, hướng 6): mỗi dòng có câu trả lời ứng viên từ thứ tự INDEX → GEOM → POINT → HN → XWALK; điểm tin cậy là hồi quy logistic (fit_logistic của t2_reverse_v2, cùng L2) trên đặc trưng khai báo trước: purity và support của chỉ mục, số ứng viên bị đường chạm, LEN-SHARE của câu trả lời, số lớp đồng ý, số lớp mâu thuẫn, δ của POINT, cờ ngoại suy HN, tỷ lệ building của câu trả lời. Fit trên cụm huấn luyện, chấm ngoài fold. Báo đường risk–coverage và AURC.
   Mọi câu trả lời ghi trong flags: lớp nào quyết định, lớp nào đồng ý, lớp nào mâu thuẫn, LEN-SHARE và tỷ lệ building của câu trả lời (best-fit %).

4. CHỌN NGOÀI FOLD như A8 (K = 5 theo cụm, seed 20261103, cùng gán fold; LOCO 23 làm độ nhạy; mục tiêu chọn SELECTION_OBJECTIVE của scripts/92). Không chọn gì trên dòng của fold đang chấm, không dùng test Sprint 3.

5. TIÊU CHÍ CẢI THIỆN (khai báo trước, số gộp ngoài fold K = 5, bộ lọc chính L2, CI cụm k = 23, B = 10.000, seed CI như A8):
   - IMPROVED_RISK: trả lời ≥ 260/600 và lỗi im lặng < 24, CI của Δ lỗi im lặng ghép cặp với INDEX+GEOM không chứa 0.
   - IMPROVED_COVERAGE: trả lời > 378 với lỗi im lặng ≤ 24, CI của Δ độ phủ ghép cặp với INDEX+GEOM không chứa 0.
   - Tốt hơn ở ước lượng điểm nhưng CI chứa 0: INDISTINGUISHABLE. Còn lại NOT_IMPROVED.
   - Báo thêm, để nối với A8: kết luận theo tiêu chí của A8 (so với ABSTAIN). Báo L1 và L3 làm độ nhạy; kết luận chính chỉ dựa trên L2.

6. BÁO RIÊNG: trong 24 lỗi của A2 và 24 lỗi của INDEX+GEOM, mỗi hệ sửa đúng bao nhiêu, chuyển thành từ chối bao nhiêu, vẫn sai bao nhiêu, và lỗi mới bao nhiêu; kết quả trên "Tách — một phần" (21 dòng); theo cụm, đặc biệt tách `00004` (350 dòng) với phần còn lại.

7. PHÂN TÍCH nếu không cải thiện, bằng số đếm: dòng nào HN không chạy được (thiếu điểm, ρ thấp, đường không gộp được, ngoại suy quá d_max); bao nhiêu lỗi còn lại có đáp án không có điểm nào trên đường; bao nhiêu do lệch biên GADM–OSM (điểm nằm sát ranh). Ghi rõ chỗ nào là suy luận.

8. Báo cáo 44: tiêu đề nêu kết luận đo được; mục "Có cải thiện không" trả lời thẳng; bảng hệ × (trả lời, đúng, lỗi im lặng, độ chính xác khi trả lời [CI], độ phủ, kết luận); risk–coverage và AURC; bảng 24 lỗi; giới hạn (vòng lặp OSM: nhãn, điểm, đường và đa giác mới đều từ OSM, chỉ đa giác cũ là GADM; một cụm chiếm 58% dòng; ngưỡng khai báo không hiệu chuẩn); nguồn (các nguồn của 43); lệnh tái lập; số test.

GIỚI HẠN CHẠY: không gọi mạng, không cài gì (~/.venv_dacn có numpy, pandas, shapely 2.1.2; không có sklearn, scipy, pyproj; Spearman tự viết). Dừng và báo nếu > 90 phút hoặc RSS > 8 GB. XONG KHI: có số hoặc lý do dừng; test mới PASS; bộ test cũ không đổi. Không commit, không push.
```
