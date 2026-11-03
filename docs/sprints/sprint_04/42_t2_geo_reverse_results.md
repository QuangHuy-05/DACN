# Báo cáo 42 — A8 dừng ở cổng khả thi ở cả hai bản: v1 0/600 dòng đủ đa giác phường cũ, v2 (phần bù cho một ứng viên thiếu) 91/600 (15,2%) dưới ngưỡng 30%; chưa hệ nào được chấm

**Báo cáo gồm hai phần: v1 (cổng, mục 1–8) và v2 (luật phần bù, Phần 2 ở cuối).** v1 giữ nguyên, không sửa, không xoá.

Gói A8 (prompt [17p](17p_agent_prompt_a8_geo_reverse.md), ngày 03/11/2026). Đầu ra chính thức: `data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1/` (`run_manifest.json` với `stage = STOPPED_AT_GATE`, bốn bảng khả thi). Chẩn đoán hậu nghiệm (chỉ đếm, không chấm): `..._v1_gate_diag/`. Hình học trung gian ở `data/interim/osm/geo_reverse_s4_v1/` và `..._diag_ignore_deletions/` (gitignored, không đưa vào `data/processed`).

## Phần 1 — v1: có cải thiện không

**Không đo được, vì chưa có hệ nào được chấm.** Theo hợp đồng, nếu dưới 30% dòng Data 07 có đủ đa giác phường cũ thì dừng. Kết quả là 0/600 (0,0%) theo cả tiêu chí "đủ đa giác" lẫn "đủ đa giác và đạt chất lượng". Mốc ABSTAIN của A2 (260/600 trả lời, 24 lỗi im lặng) giữ nguyên, không có số mới nào để so. Đây là kết luận về tính khả thi của dữ liệu, không phải kết luận rằng hướng hình học không có giá trị.

## 1. Tái lập mốc (bước 1)

Preflight A2 và đối chiếu báo cáo 33/41 qua 29 kiểm tra đều đạt (STRICT 0/0/0; DEFAULT-MAIN 600/46/554; STREET-REV-MAIN 600/336/264; ABSTAIN 260/236/24; STRONG 144/130/14; HN-ABSTAIN 344/285/59; ABSTAIN L1 261 trả lời, 25 lỗi; L3 210, 23). Lưu ý: preflight của A2 so khoảng tin cậy với B = 10.000, nên chạy với `--resamples` khác sẽ bị từ chối.

## 2. Cổng khả thi (bước 0)

Quy tắc khai báo trước: tiếp tục nếu ≥ 30% trong 600 dòng có đủ đa giác cho mọi ứng viên **và** đạt chất lượng (chồng nhau giữa các phường cũ cùng huyện ≤ 5%; hợp đa giác ứng viên phủ ≥ 90% đa giác phường mới; phường chỉ gồm "Hợp nhất toàn bộ" thì |tổng diện tích cũ / diện tích mới − 1| ≤ 25%).

| Chỉ số (luật chính thức) | Giá trị |
|---|---|
| Quan hệ phường cũ ở mốc 30/06/2025 | 2.341 (cùng 530 quận/huyện, 60 tỉnh) |
| Khớp được khóa `edges.csv` (tên chính xác + quan hệ cha, hoặc tên duy nhất) | 1.894; 447 UNRESOLVED (301 mơ hồ, 110 tên không có trong bảng, 18 trùng khóa, 14 huyện cha không khớp, 4 nhiều cha) |
| Khớp được và dựng được đa giác hợp lệ | **1.580** (trên 10.035 đơn vị cũ của `edges.csv`, tức 15,7%) |
| Chồng nhau giữa phường cũ cùng huyện | tối đa 0,13%; 0 phường vượt 5% |
| Dòng có đủ đa giác mọi ứng viên | **0/600** |
| Dòng có đủ đa giác và đạt chất lượng | **0/600** (0/23 cụm) |
| Dòng có đa giác của đáp án đúng | 472/600 (78,7%) |
| Điểm OSM của phần tử nằm trong đa giác cũ của đáp án (ORACLE, chỉ chẩn đoán) | 460/472 (97,5%); 12 ngoài |

Theo cụm (số ứng viên có đa giác / tổng): `00004` 9/10 (350 dòng), `00070` 13/14 (90), `00190` 6/7 (1) — ba cụm này chiếm 441/600 dòng (73,5%) và mỗi cụm thiếu đúng một ứng viên. Các cụm mã `09xxx`, `26xxx`, `27xxx` (ít dòng) thiếu từ 33% đến 100% ứng viên. Chỉ cần thiếu một ứng viên là hàm trả lời "chỉ một ứng viên bị đường chạm tới" không còn đáng tin (ứng viên thiếu có thể chính là đáp án), nên luật khai báo từ chối chứ không đoán.

Nguyên nhân thiếu ở hai cụm lớn (kiểm tay cho `Phường Đồng Xuân`, ứng viên thiếu của `00004` và `00070`): quan hệ `11367562` tồn tại ở mức 8 với phiên bản hành chính tới 23/11/2024, rồi các phiên bản từ 20/06/2025 là `boundary=historic`; phiên bản 13 không có tên nên là một lần xoá hoặc bỏ thẻ ngay trước mốc. Luật rộng của P1 coi xoá là loại khỏi chế độ xem cũ. **Đây là suy luận từ lịch sử phiên bản, không phải đo trên toàn bộ phường.**

## 3. Chẩn đoán hậu nghiệm (không chấm, không thay đổi kết luận)

Sau khi cổng dừng ở 0/600, đếm lại với luật "một lần xoá trước mốc không loại quan hệ" (chọn sau khi thấy kết quả chính thức, gán nhãn `GATE_DIAGNOSTIC_POSTHOC`): quan hệ phường cũ tăng lên 5.162, đa giác khớp và hợp lệ 2.865, dòng đủ đa giác **90/600 (15,0%, chỉ cụm `00070`)**, đa giác của đáp án đúng 478/600. Vẫn dưới 30%. Cụm `00004` (350 dòng) vẫn thiếu một ứng viên (nhiều khả năng do way thành phần cũng bị xoá, `MISSING_WAY` 1.142 quan hệ trong chế độ này; đây là suy luận). Phiên bản diag cũng có 3 phường chồng nhau > 5%, tối đa 100%, nên luật đó không an toàn hơn. Không dùng kết quả này để chạy tiếp; nếu điều phối muốn thử luật khác thì cần phiên bản khai báo mới.

## 4. Những gì đã dựng và không dùng

Dữ liệu trung gian đã sẵn sàng nếu cổng được nới: 10.181 way highway cùng `street_key` với đường của 600 truy vấn (không loại id nào vì không way highway nào trùng id phần tử Data 07 hay OSM diff); 1.190.958 way `building` ở mốc cắt, loại 568 trùng id Data 07 hoặc OSM diff, 354.061 điểm (nút đầu của way) nằm trong hộp bao 23 phường mới. Không số nào trong số này được dùng để chấm. Hệ GEOM, INDEX+GEOM, XWALK-SCORE, FULL, XWALK-ARGMAX, lưới tham số, K = 5/LOCO 23 và tiêu chí cải thiện đã được hiện thực và ghi trong `run_manifest.json` (`systems_declared`, `grids`, `selection`, `improvement_criterion`), nhưng chưa chạy trên dữ liệu thật; chỉ kiểm bằng 22 test tổng hợp.

## 5. Phân tích nguyên nhân (6 mục của hợp đồng, theo số đếm)

| Nguyên nhân | Số đo |
|---|---|
| Thiếu đa giác cũ (không có quan hệ ở mốc, quan hệ UNRESOLVED, thiếu way, vòng không đóng) | chỉ 1.580/10.035 đơn vị cũ có đa giác dùng được; 0/600 dòng đủ |
| Đa giác cũ lệch (chồng nhau, sai diện tích) | không phải nguyên nhân: chồng nhau tối đa 0,13%; chưa đo độ phủ so với phường mới vì mọi cụm đã bị loại ở bước "đủ đa giác" |
| Đường không có hình học / đi qua ≥ 2 ứng viên | **chưa đo** (cần vượt cổng) |
| Nhãn OSM của gold khác vị trí hình học | 12/472 điểm nằm ngoài đa giác cũ của đáp án (2,5%), đo bằng ORACLE nên chỉ nói về độ khớp nội bộ OSM |

Vì sao hướng này vấp: bảng `edges.csv` có 10.035 đơn vị cũ, nhưng file OSM chỉ có 2.341 quan hệ phường cấp 8 ở mốc cắt, và OSM đã gỡ hoặc đổi nhiều quan hệ cũ sang `historic` quanh ngày cải cách. Ở những cụm đông dòng nhất, thiếu đúng một phường (Đồng Xuân) là đủ để cổng không qua.

## 6. Giới hạn

- Vòng lặp OSM: nhãn Data 07 và đa giác đều từ OSM; ngay cả khi chạy được, độ đúng đo độ khớp nội bộ.
- Luật đa giác phường cũ là luật rộng hậu nghiệm của P1 ([36](36_t2_spatial_results.md)); luật diag ở mục 3 là hậu nghiệm lần hai.
- Một cụm (`00004`) chiếm 58% dòng, nên cổng thực chất do hai cụm quyết định.
- Khớp quan hệ cũ → khóa dùng quan hệ cha (`subarea` hoặc bất kỳ vai trò) tại mốc cắt, khác P1 chỉ ở chỗ phải khớp khóa ba trường; khóa mơ hồ là UNRESOLVED, không ghép mờ.

## 7. Nguồn nghiên cứu

NHGIS geographic crosswalks (https://www.nhgis.org/geographic-crosswalks); target-density weighting (Schroeder 2007; https://pmc.ncbi.nlm.nih.gov/articles/PMC3956703); mã hoá địa chỉ lịch sử theo trục đường (https://s4.ad.brown.edu/Projects/UTP/MapsWithoutED.htm; https://pelias.io/milestones/interpolation/design_doc.html).

## 8. Lệnh tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.92_run_t2_geo_reverse --out-dir data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1   # dừng ở cổng
python -m scripts.92_run_t2_geo_reverse --diagnostic-ignore-deletions --out-dir data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v1_gate_diag
python -m unittest discover -s tests
```

Lần chạy đầu dựng `data/interim/osm/geo_reverse_s4_v1/` (khoảng 95 giây, RSS 2,6 GiB); các lần sau dùng lại. Bộ test sau v1: 848 test (826 trước + 22 test mới); sau v2 xem Phần 2.


---

# Phần 2 — v2: luật phần bù cho đúng một ứng viên thiếu

Run: `data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v2/` (`stage = STOPPED_AT_GATE`). Yêu cầu của điều phối ngày 03/11/2026 sau khi v1 dừng; lý do phiên bản ghi ở `run_manifest.json` (`version.version_reason`). Mã băm nguồn khác v1 vì mã có thêm tuỳ chọn `--complement`; không có cờ này, hành vi v1 không đổi (v1 vẫn dừng ở 0/600).

## 2.1 Có cải thiện không (v2)

**Không đo được, vì cổng v2 vẫn dừng.** Cổng v2 giữ nguyên ngưỡng 30% nhưng tính cả phần bù hợp lệ; kết quả 91/600 dòng (15,2%, hai cụm `00070` và `00190`). Mốc ABSTAIN của A2 (260/600, 24 lỗi im lặng) giữ nguyên; không có hệ nào được chấm nên cũng chưa có số "trong 24 lỗi của A2, bao nhiêu được sửa hoặc chuyển thành từ chối".

## 2.2 Luật, khai báo trước chấm

Với phường mới W và tập ứng viên cũ C: đúng một ứng viên m thiếu đa giác và mọi ứng viên còn lại có đa giác hợp lệ thì phần của m là `W − hợp(các ứng viên còn lại ∩ W)`. Thiếu từ hai ứng viên trở lên: không dựng. Hợp lệ khi (ngưỡng đặt trong mã và ghi vào manifest trước khi chấm):

| Điều kiện | Ngưỡng |
|---|---|
| Diện tích phần bù | ≥ 0,01 km² và ≥ 1% diện tích W |
| Mảnh lớn nhất / diện tích phần bù (không vỡ vụn) | ≥ 0,80 |
| Tổng chồng nhau từng cặp giữa các ứng viên có đa giác, trong W, trên diện tích W | ≤ 5% |
| Chồng nhau tối đa giữa phường cũ cùng huyện (như v1) | ≤ 5% |

Không đạt thì dòng vẫn tính là thiếu. Cờ `COMPLEMENT` đặt trên mọi dòng của phường dùng phần bù; `COMPLEMENT_USED` trên câu trả lời dựa vào hình học ở đó (hệ chưa chạy nên chưa có câu trả lời nào mang cờ).

## 2.3 Cổng v2

| Cụm | Dòng | Ứng viên có đa giác | Phần bù | Trạng thái |
|---|---|---|---|---|
| `00004` | 350 | 9/10 | **TOO_SMALL**: 0,0013 km² = 0,045% diện tích W (mảnh lớn nhất 57%) | thiếu |
| `00070` | 90 | 13/14 | VALID: 0,162 km² = 8,4% W, mảnh lớn nhất 97,8% | dùng được |
| `00190` | 1 | 6/7 | VALID: 0,125 km² = 6,8% W | dùng được |
| 3 cụm khác có 1 ứng viên thiếu (`09265`, `09325`, `09370`) | 11 + 3 + 1 | — | TOO_SMALL | thiếu |
| 17 cụm còn lại | 144 | thiếu ≥ 2 | MISSING_NOT_ONE | thiếu |

Dòng dùng được: 91/600 = 15,2%. Đa giác đáp án đúng vẫn 472/600. **Cụm `00004` chặn cổng**: 350 dòng (58%), thiếu `Phường Đồng Xuân` và 9 phường còn lại đã phủ 99,96% diện tích W, tức theo hình học Đồng Xuân hầu như không đóng góp diện tích vào phường mới này. Có hai cách đọc, **đều là suy luận**: (a) Đồng Xuân chỉ có một phần rất nhỏ ở `00004` và `00070` thu phần chính (nhất quán với 0,162 km² ở `00070`); (b) đa giác của các phường lân cận vẽ lấn sang Đồng Xuân. Tôi không phân biệt được hai cách này bằng dữ liệu hiện có.

Hệ quả số học (không chạy, không phải kết quả): nếu bỏ ngưỡng diện tích tối thiểu thì cả `00004` được tính, 441/600 = 73,5% và cổng qua; luật đó là luật mới được nghĩ ra sau khi thấy kết quả này, nên cần một phiên bản khai báo riêng nếu điều phối muốn thử.

## 2.4 Giả định "các phường cũ phủ kín W"

Đo trên mọi phường mới có đủ đa giác cho toàn bộ ứng viên và đa giác mới QUALIFIED: **197 phường** (37 phường có đúng một ứng viên), trên 3.316 phường trong `edges.csv`. Độ phủ W bởi hợp các đa giác cũ: nhỏ nhất 0,699; P10 0,985; P25 0,997; trung vị 1,000; ≥ 0,90 ở 98,5% phường, ≥ 0,95 ở 96,9%, ≥ 0,99 ở 84,8%. Giả định đúng trên mẫu này, nhưng đây là mẫu có chọn lọc (phường được vẽ đủ, phần lớn nhập toàn bộ), nên không chứng minh giả định cho `00004` hay `00070`. Không có phường nào của Data 07 trong 197 phường này.

## 2.5 Phân tích nguyên nhân, giới hạn, tái lập

- Thiếu đa giác cũ vẫn là nguyên nhân duy nhất đã đo: 17 cụm (144 dòng) thiếu từ hai ứng viên trở lên; `00004` bị chặn vì phần bù quá nhỏ (không phải vì thiếu dữ liệu thô). Hai nguyên nhân còn lại của hợp đồng (đường không có hình học, đường đi qua từ hai ứng viên) chưa đo vì chưa vượt cổng.
- Giới hạn như Phần 1, thêm: ngưỡng 0,01 km² và 1% là hai số tôi chọn trước khi chạy, không dựa trên số liệu; kết quả của `00004` rất nhạy với chúng.
- Tái lập (v1 đã tồn tại nên lệnh v1 sẽ bị từ chối ghi đè):

```bash
python -m scripts.92_run_t2_geo_reverse --complement --out-dir data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v2
python -m unittest discover -s tests
```

- Bộ test (03/11/2026): 855 test, 847 PASS / 8 SKIP / 0 FAIL (826 trước + 29 test của `tests/test_t2_geo_reverse.py`, trong đó 7 test phần bù: một thiếu thì dựng đúng, hai thiếu không dựng, chồng nhau quá ngưỡng, vỡ vụn, rỗng/quá nhỏ, cờ `COMPLEMENT`, độ phủ).
