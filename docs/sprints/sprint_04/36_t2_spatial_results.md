# Báo cáo 36 — Đa giác OSM khớp 599/600 nhãn T2 cũ→mới của Data 07 (21/21 dòng "Tách — một phần"); nhãn và đa giác cùng nguồn OSM nên đây là độ khớp nội bộ, không phải kiểm chứng

Gói P1 (prompt [17m](prompts/17m_agent_prompt_spatial_t2.md)). Đầu ra: `data/processed/evaluation/sprint04/t2_spatial_20261102_v3/` (bản chính thức). Đa giác và toạ độ từng phần tử nằm ở `data/interim/osm/boundaries_s4_v3/` (gitignored, không đưa vào `data/processed`). Review độc lập: [review_p1_spatial_20261102.md](reviews/review_p1_spatial_20261102.md) (chấp nhận có điều kiện; mọi con số chấm chính được dựng lại độc lập khớp). Phần sửa theo review ghi bằng "(review)".

**Kết luận một đoạn.** Dựng được đa giác phường mới chất lượng tốt từ OSM, và hệ ORACLE dùng toạ độ OSM nhất quán với nhãn của Data 07: ORACLE-ANY đúng 599/600 (0,998), đúng 21/21 dòng "Tách — một phần" mà DEFAULT-MAIN sai 21/21, chỉ một lỗi im lặng. **Nhóm "Tách — một phần" vẫn CHƯA được giải quyết về mặt khoa học.** Lý do: (i) hệ dùng toạ độ OSM nên không so ngang hàng với baseline chỉ nhận chuỗi; (ii) đa giác và nhãn cùng đến từ OSM, nên độ khớp là nội bộ chứ không phải kiểm chứng độc lập, và bằng chứng dấu thời gian (mục 4.3) cho thấy cả 21 nhãn phường mới được gán trong một changeset sau lần sửa cuối của đa giác `00004`; (iii) 21 dòng chỉ gồm **2 phường cũ** (Đội Cấn 19 dòng, Kim Mã 2 dòng) và **1 đáp án duy nhất** (`00004`), nên lát cắt không kiểm được khả năng phân biệt hai đích của một phường bị tách, và mọi khoảng tin cậy theo cụm đều rộng. Không có kết quả âm nào ở bước đo; điểm âm duy nhất là phủ đa giác 98,0% đơn vị (3 tỉnh thiếu quan hệ cấp tỉnh). Độ khớp không chứng minh giá trị ngoài OSM.

## 1. Trạng thái từng bước

| Bước | Trạng thái | Ghi chú |
|---|---|---|
| 1. Khai báo trước | PASS | `run_manifest.json` `DECLARED_BEFORE_SCORING` ghi hệ, buffer 10 m (0, 5, 20, 50 m độ nhạy), ngưỡng chất lượng, quy tắc khớp đơn vị, trước khi dựng hay chấm; hash 4 đầu vào lớn gồm file OSM 756.709.921 byte (mtime 15/09/2026) |
| 2. Dựng đa giác | PASS, phủ 98,0% | 3.421 relation `admin_level=6` còn hiệu lực, trong đó 3.299 có tên khớp tên phường/xã trong tham chiếu và 122 không khớp (review: số 3.421 do review đếm lại); 3.298 trong 3.299 dựng được; 3.256 khớp đúng một đơn vị; 3.255 đơn vị trên 3.321 có đa giác hợp lệ |
| 3. Chất lượng độc lập | PASS cho Data 07, PARTIAL toàn quốc | 23/23 đơn vị của Data 07 đạt ngưỡng, kể cả `00004` và mọi phường liền kề |
| 4. Toạ độ phần tử | PASS | 600/600 điểm (202 node + 398 way), không dòng nào thiếu |
| 5. Chấm | PASS | bốn hệ chính + độ nhạy buffer, ghép cặp với DEFAULT-MAIN |
| 6. Khả thi | PASS, chỉ đếm | không đổi trạng thái E2, loại A, loại C |
| 7. Báo cáo | file này | |

Thời gian chạy toàn bộ 96 giây, RSS tối đa 2,6 GB (giới hạn 90 phút, 8 GB).

## 2. Hệ, khai báo trước, quy tắc

- `T2-SPATIAL-ORACLE-ANY`: đơn vị có đa giác chứa điểm; không có đa giác, chồng nhau (nhiều đa giác) hoặc đa giác chưa xác định đơn vị thì từ chối.
- `T2-SPATIAL-ORACLE-CAND`: như ANY nhưng đơn vị phải thuộc các đích của khoá cũ trong `edges.csv` (tra từ văn bản cũ ở mức N2); ngoài tập thì từ chối.
- Hậu tố `-B10` (và 5, 20, 50): từ chối khi khoảng cách từ điểm tới biên đa giác chứa nó nhỏ hơn buffer. Khoảng cách tính trên khung mét cục bộ quanh điểm; diện tích tính bằng phép chiếu Lambert đẳng diện cầu tự viết (test: mũ cầu 100 km sai < 0,1%, hộp kinh–vĩ khớp công thức cầu).
- Khớp quan hệ OSM → mã phường mới: tên khớp chính xác (NFC, kể cả loại đơn vị). Tên xuất hiện một lần trong tham chiếu xác định đơn vị; tên trùng giữa các tỉnh cần tỉnh từ quan hệ tỉnh cha (mọi thành viên kiểu relation của quan hệ tỉnh; mã **không kiểm role** `subarea`, dù manifest và bản nháp ghi như vậy — review N4) hoặc đa giác tỉnh chứa điểm đại diện; ở mọi đơn vị tên trùng đã phân giải, tỉnh cha và tỉnh theo đa giác đều đồng ý (review); hai nguồn mâu thuẫn, hai quan hệ cùng một đơn vị hoặc không có bằng chứng tỉnh thì UNRESOLVED. Không fuzzy, không alias.
- Ngưỡng chất lượng khai báo trước: đa giác hợp lệ, sai số diện tích tương đối ≤ 10% (cảnh báo ≤ 25%) so với cột `Diện tích mới (km²)`, tỷ lệ chồng nhau/diện tích riêng ≤ 5%. Hạng dòng: `GOLD_QUALIFIED` (phường nhãn đạt), `LOCAL_QUALIFIED` (phường nhãn và mọi phường liền kề trong 20 m đạt).
- Diện tích tính trên mặt cầu có diện tích tương đương (bán kính authalic) với vĩ độ trắc địa, nên lớn hơn diện tích trên ellipsoid khoảng +0,3% đến +0,4% một cách hệ thống (review: trung vị |chênh| 0,31%, lớn nhất 3,7%; `00004` −1,02% so với −0,75% của gói). Test chỉ kiểm tính đẳng diện trên mặt cầu, không kiểm sai khác so với ellipsoid. Không đơn vị Data 07 nào đổi hạng.
- Phiên bản run: v1 → v2 chỉ đổi luật phường cũ của bước 6 (v1 đòi phiên bản cuối ≤ 30/06/2025 phải là `boundary=administrative`, chỉ ra 147 quan hệ và không có Đội Cấn/Kim Mã vì OSM đã đổi sang `boundary=historic` trước mốc); v2 → v3 chỉ bổ sung cột báo cáo ở `province_gaps.csv` (xem 3.3). **v1 và v2 đã bị xoá** (lệch hợp đồng 17m, vốn giao thư mục `_v1` và yêu cầu tăng version khi đổi; tiền lệ của dự án là giữ các version cũ). Tuyên bố "đa giác, hệ, buffer, ngưỡng và mọi bảng chấm điểm giống hệt từng byte giữa ba phiên bản (kiểm bằng `cmp`)" **chỉ do phiên hiện thực tự kiểm**; review không kiểm được vì bản đã xoá, nhưng review dựng lại độc lập toàn bộ từ file `.osh.pbf` và ra cùng số chấm. Chủ dự án quyết định có chấp nhận việc xoá hay không.
- Luật "rộng" của bước 6 (phường cũ) được chọn **sau khi thấy đầu ra v1**; đây là lựa chọn hậu nghiệm, chỉ dùng cho đếm khả thi và không ảnh hưởng chấm (chấm không dùng `old_wards`). Báo cả hai luật. Buffer 10 m và 0/5/20/50 m, ngưỡng 10%/25% do 17m quy định; hai ngưỡng agent tự chọn (chồng nhau 5%, láng giềng 20 m) không đổi kết quả vì 600/600 dòng đạt cả hai hạng (review).
- Bằng chứng khai báo trước: `run_manifest.json` cuối cùng có `stage = completed` (khối khai báo đã được ghi đè khi hoàn tất); bằng chứng còn lại là `created_at` sớm hơn mọi file bảng và thứ tự gọi trong mã (`write_declared_manifest` chạy trước dựng và chấm). Khai báo của v3 có trước phần chấm của v3 nhưng **sau** khi v1 đã được chấm. Docstring script còn ghi `_v1`; không sửa mã vì sẽ lệch `code_sha256` — đường dẫn đúng là `_v3` như mục 8.

## 3. Chất lượng đa giác (độc lập với Data 07)

### 3.1 Diện tích và độ phủ

| Chỉ số | Giá trị |
|---|---|
| Đơn vị tham chiếu | 3.321 |
| Có đa giác hợp lệ | 3.255 (98,0%); 66 không có (65 không có quan hệ khớp được, 1 quan hệ thiếu way) |
| Sai số diện tích (n = 3.251 có diện tích tham chiếu) | trung vị tuyệt đối 0,53%; P90 7,4%; trung bình có dấu +5,3% |
| Lệch > 10% | 290 (8,9%) |
| Lệch > 25% | 200 (6,2%) |
| Hạng | QUALIFIED 2.961; FAILED_WARN 90; FAILED 200; NO_POLYGON 66; UNASSESSED 4 |
| Quan hệ không đóng/không hợp lệ | 0; `make_valid` không phải dùng cho trường hợp nào |

Nguyên nhân các đơn vị UNRESOLVED: 37 quan hệ có tên trùng giữa các tỉnh nhưng không có bằng chứng tỉnh (ba tỉnh Bắc Ninh, Quảng Ninh, Đồng Nai không có quan hệ cấp tỉnh trong file nên không có quan hệ cha), 6 đơn vị có hai quan hệ cùng tên cùng tỉnh. Hậu quả: Bắc Ninh dựng 73/99, Quảng Ninh 47/54, Đồng Nai 68/95. Khánh Hoà dựng đủ 64/65 nhưng đa giác tỉnh thiếu một way.

Trong 290 đơn vị lệch > 10%: 139 đa giác lớn hơn tham chiếu, 151 nhỏ hơn; 227 là xã, 58 phường, 5 đặc khu; không đơn vị nào thuộc Data 07. Gói không điều tra nguyên nhân. Review (N1) cho thấy hơn một phần ba nhiều khả năng do cột diện tích tham chiếu chứ không do đa giác: đơn vị tên duy nhất lệch > 10% là 116/2.719 (4,3%), đơn vị tên trùng giữa các tỉnh là 174/532 (32,7%); trong 246 tên trùng, 100 tên có cùng một giá trị diện tích cho mọi đơn vị cùng tên, và 122/290 đơn vị lệch thuộc nhóm đó (tỉnh cha và tỉnh theo đa giác đồng ý, nên dấu hiệu nghiêng về việc cột diện tích được ghép theo tên ở bảng nguồn — đây là suy luận). Hệ quả: **cổng diện tích không đáng tin với đơn vị tên trùng**; không ảnh hưởng Data 07 (22/23 mã có tên duy nhất, `27169` trùng tên nhưng lệch −0,8%) nhưng cần lọc lại nếu dùng cổng này cho 52 đơn vị khả thi E2.

### 3.2 Chồng nhau

Tỷ lệ chồng nhau tối đa 0,05%; chỉ 8 đơn vị có phần chồng dương; không đơn vị nào vượt ngưỡng 5%.

### 3.3 Khe hở

Đa giác cấp tỉnh của OSM **không dùng được làm mốc cho khe hở**: ở các tỉnh gộp, đa giác tỉnh lớn gấp 1,2–5,4 lần tổng diện tích tham chiếu (TP.HCM 5,4 lần, Hải Phòng 2,3 lần, Huế 2,0 lần, đa giác bao cả vùng biển), nên phép "tỉnh trừ hợp các phường" cho khe hở 30–80% vô nghĩa. Cột đó vẫn được giữ trong `province_gaps.csv` kèm `province_over_ref` để người đọc tự loại. Thước đo dùng được là **lỗ khép kín của hợp các phường** (độc lập với đa giác tỉnh) và tỷ lệ hợp phường/tổng diện tích tham chiếu:

| Chỉ số | Giá trị |
|---|---|
| Tổng lỗ khép kín trên 34 tỉnh | 1.451 km² trên 323.207 km² hợp phường (0,45%) |
| Phần lớn của | Đồng Nai 922 km² (10,4%, thiếu 27 phường), Gia Lai 345 km², Bắc Ninh 131 km² (thiếu 26 phường), An Giang 51 km² |
| Hà Nội (tỉnh của Data 07) | hợp phường/tham chiếu 1,001; 2 lỗ, tổng ≈ 0 km² |
| Tỷ lệ hợp phường/tham chiếu theo tỉnh | trung vị 1,001; thấp nhất Hưng Yên 0,687, Ninh Bình 0,684 (chưa điều tra) |

### 3.4 Data 07

Cả 23 mã phường mới của Data 07 đạt QUALIFIED (sai số diện tích −1,7% đến +4,4%, chồng nhau 0). `00004`: diện tích 2,948 km² so với 2,97 km² tham chiếu (−0,75%), 8 phường liền kề, tất cả đạt. Vì vậy mọi hàng đều thuộc `GOLD_QUALIFIED` và `LOCAL_QUALIFIED` (600/600): lát cắt theo chất lượng không có dòng nào để so sánh và không làm giảm độ tin cậy kết quả.

## 4. Kết quả chấm (Data 07, 600 dòng, mức N2, CI cụm theo `MaPhuongXaMoi`, B = 10.000, seed 20261014)

**ORACLE: các hệ dưới đây dùng toạ độ OSM, DEFAULT-MAIN chỉ dùng chuỗi văn bản; so sánh chỉ để đo mức giải thích được của vị trí.**

| Hệ | n | trả lời | đúng | accuracy [CI 95%] | phủ | acc khi trả lời | lỗi im lặng |
|---|---|---|---|---|---|---|---|
| T2-LOOKUP-DEFAULT-MAIN (văn bản) | 600 | 600 | 579 | 0,965 [0,947; 1,000] | 1,000 | 0,965 | 21 |
| T2-SPATIAL-ORACLE-ANY | 600 | 600 | 599 | 0,998 [0,986; 1,000] | 1,000 | 0,998 | 1 |
| T2-SPATIAL-ORACLE-CAND | 600 | 600 | 599 | 0,998 [0,986; 1,000] | 1,000 | 0,998 | 1 |
| T2-SPATIAL-ORACLE-ANY-B10 | 600 | 597 | 596 | 0,993 [0,969; 0,998] | 0,995 | 0,998 | 1 |
| T2-SPATIAL-ORACLE-CAND-B10 | 600 | 597 | 596 | 0,993 [0,969; 0,998] | 0,995 | 0,998 | 1 |

Theo lát cắt (ANY / ANY-B10; CAND giống hệt về số đúng):

| Lát cắt | n | DEFAULT-MAIN đúng | ANY đúng | ANY-B10 trả lời / đúng |
|---|---|---|---|---|
| B (N-1) | 244 | 244 | 244 | 242 / 242 |
| M (M-N) | 356 | 335 | 355 | 355 / 354 |
| Hợp nhất toàn bộ | 244 | 244 | 244 | 242 / 242 |
| Tách — nhập chủ yếu | 335 | 335 | 334 | 334 / 333 |
| **Tách — một phần** | **21** | **0** | **21** | **21 / 21** |

A và C có n = 0 trong Data 07 (`NOT_EVALUABLE_NO_SUPPORT`).

**Ghép cặp với DEFAULT-MAIN, cùng 600 dòng** (ANY): chỉ ANY đúng 21, chỉ DEFAULT-MAIN đúng 1, McNemar chính xác p = 1,1·10⁻⁵; chênh +0,0333 accuracy, CI cụm theo phường mới [−0,014; 0,052] gồm 0. CI gồm 0 vì mọi 21 dòng thắng nằm trong **một** cụm (`00004`): lấy mẫu lại bỏ cụm đó cho chênh ≤ 0. Riêng "Tách — một phần": McNemar p = 9,5·10⁻⁷ nhưng chỉ 1 cụm nên không có CI cụm (`NOT_EVALUABLE`). Với ANY-B10: chỉ B10 đúng 21, chỉ DEFAULT-MAIN đúng 4, p = 9,1·10⁻⁴.

### 4.1 Độ nhạy buffer

| Buffer (m) | phủ toàn bộ | acc khi trả lời | lỗi im lặng | phủ "một phần" | đúng "một phần" |
|---|---|---|---|---|---|
| 0 | 1,000 | 0,998 | 1 | 21/21 | 21 |
| 5 | 0,998 | 0,998 | 1 | 21/21 | 21 |
| 10 (chính) | 0,995 | 0,998 | 1 | 21/21 | 21 |
| 20 | 0,983 | 0,998 | 1 | 19/21 | 19 |
| 50 | 0,928 | 0,998 | 1 | 19/21 | 19 |

Accuracy khi trả lời không đổi theo buffer: buffer chỉ giảm phủ, không loại thêm lỗi. Điều này cho thấy lỗi duy nhất không nằm sát biên (xem 4.2).

### 4.2 Dòng lệch nhãn

Duy nhất một dòng (không ghi địa chỉ): `way:1350645039`, LoaiAnhXa M, "Tách — nhập chủ yếu", nhãn `00190`, theo điểm `00235`, cách biên 51,4 m; cả hai phường đều thuộc đích của khoá cũ (CAND cũng trả `00235`), cả hai đạt chất lượng. Hai khả năng không phân biệt được bằng dữ liệu hiện có: way này nằm gần biên nhưng nhãn OSM của người đóng góp sai, hoặc điểm đại diện của way (điểm trong của đường viền) rơi sang bên kia biên so với phần lớn way. Nhãn Data 07 là thẻ của người đóng góp OSM, không phải chân lý pháp lý, nên lệch nhãn không tự động là lỗi của hệ.

### 4.3 Hai phường cũ của "Tách — một phần"

19 dòng Đội Cấn (18 way, 1 node) và 2 dòng Kim Mã (node); cả hai thuộc Quận Ba Đình, đích `00004` (một phần) và `00008` (nhập chủ yếu). Dựng lại đa giác hai phường cũ này từ lịch sử (bước 6) cho tỷ lệ diện tích rơi vào phường mới: Đội Cấn `00004` 53,5% / `00008` 46,5%; Kim Mã `00004` 11,4% / `00008` 46,2% / `00025` 42,5%. Nhãn "nhập chủ yếu" của bảng nguồn không khớp trực tiếp với tỷ lệ diện tích OSM của Đội Cấn (53,5% về `00004`); chưa xác định nguyên nhân. Hai điều kiện cần nêu (review N5): (a) các tỷ lệ này là **số hậu nghiệm** (luật phường cũ "rộng" chọn sau khi thấy v1) và đa giác cũ ghép phiên bản quan hệ ngày 2024-11-23 (phiên bản `administrative` cuối cùng trước khi đổi sang `historic`) với way ở góc nhìn ≤ 30/06/2025, tức các phần lấy từ hai thời điểm khác nhau; (b) tỷ lệ 53/47 gần chia đôi, nằm trong mức sai số hợp lý của một ranh không chính thức, nên chưa đủ để nói bảng nguồn mâu thuẫn với OSM. Muốn kết luận cần phép kiểm theo dân số hoặc văn bản nghị quyết. Không dùng con số này làm nhãn.

**Bằng chứng về vòng lặp nhãn–đa giác (nguồn: review, chưa phải kết quả của gói).** Review đọc lịch sử của 21 phần tử "Tách — một phần" và của quan hệ `19331652` (đa giác `00004`) trong file `.osh.pbf`, tìm phiên bản đầu tiên có thẻ `addr:*` bằng tên phường mới của `00004`: cả 21/21 phần tử nhận thẻ đó trong **cùng một changeset `181072745`** (2026-04-08T23:18:18Z), hai ngày sau phiên bản cuối (v13, 2026-04-06) của quan hệ `00004` (tạo 2025-07-07). Ngoài ra trong Data 07, 19/19 dòng Đội Cấn và 2/2 dòng Kim Mã đều mang đích `00004`, nên lát cắt chỉ có **một đáp án** và không kiểm được khả năng phân biệt hai đích; nó chỉ cho thấy các điểm nằm trong `00004`. Cả hai điểm nghiêng về giả thuyết nhãn được gán theo chính đa giác này. Phép kiểm tương tự cho cả 600 dòng chưa làm.

## 5. Khả thi (chỉ đếm, không tạo cặp)

**Snapshot cũ** (`osm_old_snapshot_full.csv`, 26.961 dòng): 15.749 node, cả 15.749 có toạ độ trong `HinhHoc`; 11.212 way dựng điểm từ lịch sử. Khoá cũ duy nhất chỉ xác định được ở 9.639 dòng (17.322 dòng thiếu/mơ hồ quận–huyện hoặc phường). Trong số này 3.460 dòng thuộc đơn vị cũ có ≥ 2 đích trong `edges.csv`; có 471 đơn vị cũ như vậy.

- Đơn vị cũ có ≥ 2 đích **quan sát theo không gian** (điểm rơi vào ≥ 2 đích khác nhau): **52 đơn vị, 2.894 dòng**. Ngưỡng E2 đã khai báo ở [19](19_data_feasibility_g2_6.md): ≥ 10 đơn vị và ≥ 30 dòng — về số lượng vượt ngưỡng, **nhưng đây là suy luận từ đa giác, không phải nhãn quan sát**, nên E2 vẫn `NEEDS_NEW_SOURCE`. Điều kiện cần để đổi trạng thái: chủ dự án chấp nhận đích suy từ đa giác làm nhãn có nguồn rõ (`Nguon` riêng), có kiểm chứng độc lập với nhãn OSM (đa giác và nhãn cùng nguồn OSM), và gán cờ không tin cậy cho 6,0% đơn vị không dựng được.
- Loại A (3 cạnh trong `edges.csv`): 3 đơn vị cũ, chỉ 1 có điểm trong snapshot (19 dòng: 18 rơi vào một đích, 1 ra ngoài); **0/3 đơn vị có ≥ 2 đích quan sát**. Loại A vẫn `NOT_FEASIBLE`; loại C vẫn `NEEDS_NEW_SOURCE`.

**Đa giác phường cũ (điều kiện cho chiều mới→cũ).** Quan hệ phường cũ ở OSM không còn là `boundary=administrative` ở phiên bản cuối trước mốc: nhiều quan hệ đã được đổi sang `boundary=historic` trước 30/06/2025 (Đội Cấn, Kim Mã, Điện Biên của Hà Nội thuộc loại này).

| Luật | Quan hệ cấp 8 có tên phường/xã/thị trấn | Dựng hợp lệ |
|---|---|---|
| Phiên bản cuối ≤ 30/06/2025 vẫn là `administrative` (chặt) | 147 | 145 (98,6%) |
| Phiên bản `administrative` cuối cùng ≤ 30/06/2025, cho phép đổi `historic` sau đó (rộng, dùng cho Đội Cấn/Kim Mã) | 2.343 | 1.864 (79,6%); 363 thiếu way ở phiên bản đó, 115 vòng không khép, 1 không có ranh ngoài |

Hà Nội: Đội Cấn `11367570` (0,411 km²) và Kim Mã `11367569` (0,472 km²) dựng được; quan hệ `15971819` cùng tên Đội Cấn có diện tích 34 km² và tâm ngoài Hà Nội, không dùng. Đây mới là đếm tính khả thi trên quan hệ, chưa khớp từng quan hệ với 10.602 khoá cũ của `edges.csv` (tên quan hệ cũ không có tỉnh/huyện); tỷ lệ phủ theo đơn vị cũ **chưa đo**.

## 6. Giới hạn

- **Vòng tròn OSM.** Đa giác phường và nhãn phường của Data 07 cùng đến từ OSM (thẻ `addr:ward` do người đóng góp gán, có thể bằng công cụ dựa trên chính ranh này). Độ khớp 99,8% có thể phản ánh quy trình gán nhãn chứ không chỉ sự thật hành chính. Không có kiểm chứng ngoài OSM (không có ranh chính thức, không có địa chỉ thật).
- **Không chứng minh giá trị ngoài OSM.** Dựng được đa giác tốt và nhất quán với nhãn OSM chưa cho biết hệ sẽ đúng trên địa chỉ không do cùng quy trình OSM gán nhãn; xem bằng chứng changeset ở mục 4.3.
- **Hệ dùng toạ độ OSM** của chính phần tử; một hệ triển khai chỉ có chuỗi địa chỉ sẽ không có thông tin này (cần geocoder, chưa làm). Kết quả cho biết độ tin cậy trần của vị trí chứ không phải độ chính xác triển khai.
- **Cỡ hiệu dụng nhỏ**: 21 dòng "một phần" = 2 phường cũ, 1 phường mới; dòng thắng tập trung một cụm nên CI cụm tổng thể gồm 0; không khái quát sang các cạnh "Tách — một phần" khác.
- **Điểm đại diện của way** là điểm trong của đường viền hoặc điểm giữa đường, không phải vị trí địa chỉ thật; way nhà dài sát biên có thể rơi sai phía (khả năng giải thích dòng lệch duy nhất).
- Đa giác tỉnh của OSM sai cỡ (xem 3.3); phủ đơn vị 98,0% và 3 tỉnh thiếu quan hệ cấp tỉnh.
- Nhãn lệch diện tích 290 đơn vị chưa điều tra nguyên nhân; không ảnh hưởng 23 đơn vị của Data 07.
- Chưa đối chiếu toạ độ node của snapshot (`HinhHoc`) với toạ độ dựng từ lịch sử; chưa so sánh đa giác phường cũ dựng lại với tên khoá cũ trong `edges.csv`.
- Không tạo cặp hay nhãn mới, không đưa kết quả vào benchmark, không dùng test Sprint 3.

## 7. Đo so với suy luận

Đo: mọi số ở mục 3–5 (số chấm chính, buffer, dòng lệch, hai phường cũ được review dựng lại độc lập khớp; 52 đơn vị/2.894 dòng khả thi E2, loại A, đa giác phường cũ toàn quốc, khe hở, chồng nhau chưa được review kiểm lại); 599/600; 21/21. Ba phiên bản cho cùng bảng chấm điểm chỉ do phiên hiện thực tự báo (v1, v2 đã xoá). Con số 53,5% là hậu nghiệm.
Suy luận (không có thí nghiệm riêng): (a) nguyên nhân lệch dòng `way:1350645039`; (b) nguyên nhân 290 đơn vị lệch diện tích; (c) việc OSM gán `addr:ward` dựa vào ranh giống đa giác dùng ở đây; (d) giá trị hệ triển khai nếu có geocoder; (e) vì sao Đội Cấn có 53,5% diện tích về `00004` dù bảng ghi "nhập chủ yếu" vào `00008`.

## 8. Tái lập, kiểm thử, nguồn

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.88_run_t2_spatial --out-dir data/processed/evaluation/sprint04/t2_spatial_20261102_v3 \
  --interim-dir data/interim/osm/boundaries_s4_v3
python -m unittest tests.test_t2_spatial -v
python -m unittest discover -s tests -v
```

Script từ chối ghi đè đầu ra và thư mục trung gian (cờ `--reuse-interim` bỏ qua dựng lại). Không gọi mạng. Hash mã, đầu vào và đầu ra nằm ở `run_manifest.json`; thư mục `data/processed` không chứa chuỗi địa chỉ, đa giác hay đường dẫn máy.

Số test (02/11/2026, `~/.venv_dacn`): `tests/test_t2_spatial.py` 32 test PASS. Bộ đầy đủ 759 test, 751 PASS / 8 SKIP / 0 FAIL (mốc trước gói: 727 test, 719 PASS / 8 SKIP / 0 FAIL; tăng đúng 32 test của gói, không test cũ nào đổi).

Nguồn dữ liệu: © OpenStreetMap contributors, theo giấy phép ODbL; file `vietnam-internal.osh.pbf` (dấu thời gian lớn nhất của quan hệ 06/09/2026). Đa giác dẫn xuất là dữ liệu dẫn xuất ODbL, hiện chỉ giữ trong `data/interim` (gitignored).
