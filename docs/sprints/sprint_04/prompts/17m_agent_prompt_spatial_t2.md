# Prompt P1: đối chiếu đa giác phường mới trên Data 07 (Sonnet 5.5 high)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 727 test, 719 PASS / 8 SKIP / 0 FAIL, 02/11/2026).

Số do điều phối đo ngày 02/11/2026 (tự đo lại trước khi dùng): `data/raw/osm/vietnam-internal.osh.pbf` có dấu thời gian lớn nhất của relation 2026-09-06; 3.421 relation `boundary=administrative`, `admin_level=6` còn hiệu lực; 3.255 trong đó sửa sau 01/07/2025; 2.974/2.991 tên phường, xã mới khớp theo tên (chưa xét tỉnh); 3.321 đơn vị mới nên tên **không** duy nhất; 23/23 phường mới của Data 07 khớp tên. Data 07: 600 dòng, 202 node + 398 way, 23 mã phường mới; "Tách — một phần" 21 dòng (3 node + 18 way), đều mã `00004`. `osm_old_snapshot_full.csv` không có cột toạ độ; `HinhHoc` của node có dạng `node:lat,lon`, của way chỉ là dấu vân tay chuỗi node. `~/.venv_dacn`: Python 3.14, pyosmium 4.3.1, shapely 2.1.2, không có pyproj, geopandas, scipy, sklearn. Máy 11 GB RAM, ổ D còn 165 GB.

```text
NHIỆM VỤ: dựng đa giác phường, xã mới từ file OSM thô đã có, kiểm chất lượng đa giác độc lập, rồi đo xem vị trí điểm có giải thích được nhãn T2 cũ→mới của Data 07 không, đặc biệt 21 dòng "Tách — một phần". Đây là phép đo khả thi, không phải hệ T2 triển khai.

File bạn sở hữu: src/data/osm_boundaries.py, src/evaluation/t2_spatial.py, scripts/88_run_t2_spatial.py, tests/test_t2_spatial.py, data/processed/evaluation/sprint04/t2_spatial_20261102_v1/, docs/sprints/sprint_04/36_t2_spatial_results.md. Đa giác và toạ độ từng phần tử đặt ở data/interim/osm/boundaries_s4_v1/ (gitignored). Không sửa file nào khác, kể cả AGENTS.md, README, t2_lookup.py, t2_scorer.py.

Đọc: docs/sprints/sprint_04/09_t2_baseline_results.md, 33_t2_reverse_results.md, 19_data_feasibility_g2_6.md, research/R3_boundaries_geocoding.md (chỉ tham khảo, có sai sót đã biết: "có sẵn lat/lon", "14,3 GiB", cần Overpass), src/evaluation/t2_scorer.py, src/evaluation/stats.py, src/data/osm_extractor.py, scripts/86_run_t2_reverse.py.

CẤM: gọi mạng; tải hoặc cài bất cứ gì; sửa data/raw, Data 07, gazetteer, edges.csv; tạo cặp hoặc nhãn mới; đưa kết quả vào benchmark; dùng test Sprint 3; chỉnh ngưỡng sau khi thấy kết quả.

Thứ tự bắt buộc:

1. KHAI BÁO TRƯỚC. Trước khi chấm, ghi vào run_manifest.json (trạng thái DECLARED_BEFORE_SCORING): định nghĩa hệ, buffer chính 10 m, các buffer độ nhạy 0, 5, 20, 50 m, ngưỡng chất lượng đa giác ở bước 3, quy tắc khớp đơn vị ở bước 2. Không đổi sau đó; nếu buộc phải đổi thì tăng version run và ghi lý do.

2. DỰNG ĐA GIÁC. File là full-history: lấy version cuối còn hiệu lực của relation, member way và node, trong phạm vi file (≤ dấu thời gian lớn nhất). Đọc nhiều lượt theo id cần dùng, không nạp toàn bộ node vào bộ nhớ. Ghép ring outer/inner bằng shapely; ring không khép hoặc polygon không hợp lệ thì ghi trạng thái, không tự sửa âm thầm (make_valid chỉ dùng khi ghi lại số trường hợp).
Khớp sang `Mã phường/xã mới`: tên phải khớp chính xác kể cả loại đơn vị, và phải xác định được đúng một đơn vị. Vì tên không duy nhất, dùng đa giác cấp tỉnh admin_level=4 (hoặc thẻ khác nếu bạn chứng minh được) để phân biệt. Không fuzzy, không alias ngoài administrative_alias.py. Mơ hồ thì để UNRESOLVED.

3. KIỂM CHẤT LƯỢNG ĐỘC LẬP, trước khi đụng Data 07. Không có pyproj nên tính diện tích bằng phép chiếu equal-area tự viết, có test trên hình biết trước.
- So diện tích đa giác với cột `Diện tích mới (km²)` của data/reference/administrative_units/vietnam-sap-nhap-phuong-xa.csv: phân phối sai số tương đối, số đơn vị lệch > 10% và > 25%.
- Độ phủ: số đơn vị trên 3.321 có đa giác hợp lệ.
- Phần chồng nhau và khe hở giữa các phường trong cùng tỉnh.
Đặc biệt báo các đơn vị thuộc 23 mã của Data 07. Nếu `00004` hoặc phường liền kề không qua được ngưỡng, ghi rõ, chấm vẫn chạy nhưng kết quả dán nhãn tương ứng.

4. TOẠ ĐỘ PHẦN TỬ. Với 600 phần tử Data 07, lấy version có hiệu lực ≤ 30/06/2025 (CUTOFF_TIME trong osm_extractor.py, đúng version sinh địa chỉ cũ). Node: toạ độ của node. Way: dựng từ node refs, dùng representative_point nếu khép kín, điểm giữa đường nếu không. Thiếu thì ghi lý do, tính abstain.

5. CHẤM, dùng lại t2_scorer.py và stats.py nguyên trạng (CI cụm MaPhuongXaMoi, B = 10.000, seed 20261014).
Hệ:
- T2-SPATIAL-ORACLE-ANY: phường chứa điểm, trong mọi đa giác.
- T2-SPATIAL-ORACLE-CAND: như trên nhưng đáp án phải thuộc các đích của khóa cũ trong edges.csv; ngoài tập đó thì từ chối.
- Hai bản -B10: từ chối nếu điểm cách biên < buffer.
Báo: accuracy, coverage, accuracy khi trả lời, lỗi im lặng; theo B, M, "Hợp nhất toàn bộ", "Tách — nhập chủ yếu", "Tách — một phần"; so ghép cặp với DEFAULT-MAIN cùng 600 dòng; đường độ nhạy buffer.
Từ `ORACLE` phải giữ trong tên và tiêu đề: hệ dùng toạ độ của OSM, không chỉ dùng văn bản. Không so ngang hàng như hệ triển khai với baseline chỉ nhận chuỗi.
Với mỗi dòng lệch nhãn: ghi ID_Node, phường theo điểm, phường theo nhãn, khoảng cách tới biên, không ghi chuỗi địa chỉ. Nhãn Data 07 là thẻ của người đóng góp OSM, không phải chân lý pháp lý; lệch nhãn không tự động là lỗi của hệ. Đa giác và nhãn cùng đến từ OSM, nên độ khớp cao chưa phải kiểm chứng độc lập; nêu rõ.

6. KHẢ THI, chỉ đếm, không tạo cặp:
- Trên osm_old_snapshot_full.csv: bao nhiêu node có toạ độ; với các đơn vị cũ có ≥ 2 đích và 3 cạnh loại A, bao nhiêu điểm rơi vào từng đích. Bao nhiêu đơn vị cũ sẽ có ≥ 2 đích quan sát theo không gian (so với ngưỡng E2 đã khai báo ở 19).
- Lịch sử file có dựng lại được đa giác phường CŨ trước 01/07/2025 không (đếm relation Đội Cấn, Kim Mã, và tỷ lệ chung); đây là điều kiện cho chiều mới→cũ.
Không đổi trạng thái E2, loại A, loại C; chỉ ghi điều kiện cần để đổi.

7. BÁO CÁO 36, tiêu đề là kết luận đo được. Có: trạng thái từng bước, chất lượng đa giác, bảng kết quả, độ nhạy, phân tích dòng lệch, khả thi, giới hạn, điểm suy luận so với đo, lệnh tái lập, số test. Kết luận phải nói rõ kết quả có hay không giải quyết "Tách — một phần", dù âm cũng ghi âm.

ĐẦU RA: run_manifest đủ hash mã, đầu vào, file OSM (kích thước và mtime nếu hash quá lâu thì ghi rõ); CSV utf-8-sig; script từ chối ghi đè output; data/processed không chứa chuỗi địa chỉ, đa giác hay đường dẫn máy. Giữ lại ID_Node vì Data 07 đã công khai. Ghi nguồn OSM và ODbL trong báo cáo.

GIỚI HẠN CHẠY: dừng và báo nếu tổng thời gian > 90 phút hoặc RSS > 8 GB; đừng hạ mức kiểm để chạy cho xong. Chỉ dùng git của Windows. Test không chứa địa chỉ thật, dùng hình tự dựng và file .osm tổng hợp nhỏ nếu cần.

XONG KHI: có số hoặc lý do dừng rõ ràng; test PASS; bộ test cũ không đổi. Không commit, không push.
```
