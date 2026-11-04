# Báo cáo 46 — A14: chấm các hệ T2 mới→cũ đã đóng băng trên Data 07 bằng bảng trụ sở TB729 (đáp án không lấy từ OSM, người đã kiểm 41/41 dòng được trả lời): đầu lọc LEN-SHARE không chuyển giao; độ chính xác khi trả lời 0,83–0,93 so với 0,94–0,98 trên Data 07, nhưng chỉ dựa trên 41 dòng được trả lời và 6 dòng sai chung của các hệ; độ phủ chỉ 14–20%

Gói A14 (hướng 2 trong mục 8 của báo cáo [44](44_t2_geo_combo_results.md); prompt mở đầu của worktree `Research_new_to_old`, ngày 04/11/2026). Run: `data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1/` (`stage = completed`, 93 giây, RSS 0,48 GiB). Mã: `src/evaluation/t2_external_tb729.py`, `scripts/95_run_t2_tb729_external.py`, `tests/test_t2_external_tb729.py`. Trung gian mới (gitignored): `data/interim/osm/tb729_streets_s4_v1/` (3.853 way `highway` của 87 tên đường TB729, góc nhìn cũ ≤ 30/06/2025). `data/processed` chỉ chứa số đếm, mã phường, `row_id` và tên hệ; không có địa chỉ, toạ độ hay hình học. Bảng TB729 (`tb729_candidates_20261019_v2`) vẫn chỉ nằm trong `data/interim/`.

## 1. Câu hỏi và kết luận

Mọi số mới→cũ trước đây (A2, A7, A8, A12, A13) đều đo trên Data 07. Ở bộ này, nhãn phường cũ, điểm láng giềng và hình học đường cùng lấy từ OSM, nên độ chính xác là độ khớp với nhãn OSM. TB729 là bảng địa điểm trụ sở của 126 phường, xã mới của Hà Nội. 198/199 dòng ghi kèm "(địa chỉ cũ: …)" do thành phố viết, nên đây là đáp án **độc lập với OSM**. Gói này hỏi: các hệ đã chọn tham số trên Data 07 có giữ được độ chính xác khi trả lời trên địa chỉ không lấy từ OSM hay không?

**Trả lời: chỉ giữ được một phần.** Kết quả trên bộ lọc chính L2-TB, 188 dòng có đáp án giải được, 124 cụm phường mới:

| Hệ (tham số đóng băng từ Data 07) | trả lời | đúng | lỗi im lặng | độ phủ | độ chính xác khi trả lời [CI cụm] | Data 07 (ngoài fold K = 5, L2) | kết luận khai báo |
|---|---|---|---|---|---|---|---|
| DEFAULT-MAIN (luôn trả lời) | 185 | 65 | 120 | 0,984 | 0,351 [0,281; 0,424] | 0,077 | HIGHER_ON_TB729 |
| ABSTAIN (A2) | 10 | 7 | 3 | 0,053 | 0,700 [0,286; 1,000] | 0,908 | CONSISTENT |
| GEOM (A8 v3) | 27 | 25 | 2 | 0,144 | 0,926 [0,806; 1,000] | 0,977 | CONSISTENT |
| INDEX+GEOM (A8 v3) | 34 | 29 | 5 | 0,181 | 0,853 [0,722; 0,963] | 0,937 | CONSISTENT |
| CONSENSUS (A12) | 30 | 25 | 5 | 0,160 | 0,833 [0,690; 0,957] | 0,971 | **LOWER_ON_TB729** |
| CONSENSUS+POINT+HN-AXIS (A13) | 36 | 30 | 6 | 0,191 | 0,833 [0,700; 0,946] | 0,973 | **LOWER_ON_TB729** |
| VOTE-AXIS (A13) | 38 | 33 | 5 | 0,202 | 0,868 [0,743; 0,971] | 0,941 | CONSISTENT |
| INDEX+GEOM+HN-OVERRIDE (A13) | 37 | 31 | 6 | 0,197 | 0,838 [0,706; 0,947] | 0,939 | CONSISTENT |

Bốn điểm chính (mục 1 viết lại ngày 04/11/2026 sau review; số không đổi):

1. **Các cải thiện đo trên Data 07 không lặp lại. Đây là kết luận vững nhất.** So ghép cặp với INDEX+GEOM trên TB729 (`a14_paired.csv`): đầu lọc LEN-SHARE của CONSENSUS **không bớt lỗi nào** (Δ lỗi im lặng 0, Δ độ phủ −0,021 [−0,050; 0,000]), chỉ bỏ 4 câu trả lời đúng. Trên Data 07, chính đầu lọc này giảm lỗi im lặng từ 24 xuống 8. Trên TB729, 2/5 lỗi còn lại có lý do `STREET_EVIDENCE_LEN_SHARE_NA`, nghĩa là phường không có hình học đường để đo nên đầu lọc không áp dụng được. VOTE-AXIS thêm 4 câu đúng (Δ độ phủ +0,021 [−0,005; 0,054]); HN-OVERRIDE thêm 3 câu trả lời, trong đó 1 sai (Δ độ phủ +0,016 [0,000; 0,037]).
2. **Độ chính xác khi trả lời thấp hơn Data 07 ở cả bảy hệ có từ chối** (ước lượng điểm 0,70–0,93 so với 0,91–0,98). Đây **không phải bảy bằng chứng độc lập**. Gộp cả bảy hệ chỉ có **41 dòng được trả lời**. Các hệ sai cùng một nhóm dòng: INDEX+GEOM và CONSENSUS sai đúng 5 dòng giống nhau, ba hệ có HN sai thêm cùng 1 dòng (`p03_r06`), tổng cộng **6 dòng sai khác nhau**. Đây là một quan sát trên khoảng 6 dòng, lặp lại qua bảy hệ.
3. **Nhãn LOWER/CONSISTENT phụ thuộc luật kết luận, không phản ánh khác biệt giữa các hệ.** Luật khai báo so *điểm* Data 07 với *CI* TB729 và bỏ qua sai số của Data 07 (một cụm chiếm 58% số dòng). CONSENSUS bị gắn LOWER vì độ chính xác trên Data 07 của nó cao nhất (0,971), trong khi trên TB729 nó sai đúng các dòng của INDEX+GEOM (CONSISTENT). Kiểm định Fisher thô, không tính cụm, chỉ để tham khảo: CONSENSUS p = 0,005, HN-OVERRIDE p = 0,035 (nhãn CONSISTENT), INDEX+GEOM p = 0,079. Kết quả **phù hợp với** giả thuyết một phần độ chính xác trên Data 07 đến từ vòng lặp OSM, nhưng **không tách được** khỏi khác biệt giữa hai quần thể địa chỉ (xem đoạn DEFAULT-MAIN dưới đây và mục 3: các lỗi thuộc hai cơ chế đã thấy trên Data 07, không phải lỗi do nhãn cùng nguồn).
4. **Độ phủ rất thấp** (14–20%, so với 36–67% trên Data 07). 100/188 dòng là địa chỉ thôn, xóm, tổ dân phố không có tên đường, và không lớp nào trả lời được các dòng này. Ở 85 dòng có tên đường, độ phủ là 32–45%. Chỉ mục OSM (A2) chỉ có bằng chứng ở 12/199 dòng, vì snapshot OSM ở mốc cũ rất thưa ở ngoại thành Hà Nội.

**DEFAULT-MAIN đúng 35% trên TB729 so với 7,7% trên Data 07**, khác biệt lớn nhất trong bảng. DEFAULT-MAIN chọn phường cũ đứng đầu theo dạng sáp nhập rồi thứ tự dòng trong bảng nguồn. Trụ sở của phường mới thường đặt ở một phường cũ mà thứ tự này hay chọn trúng, còn Data 07 lấy mẫu từ OSM diff, tập trung ở phường bị chia (**suy luận**). Điều này cho thấy hai bộ đo hai quần thể địa chỉ khác nhau. Không nên đọc TB729 như "Data 07 với nhãn sạch hơn".

## 2. Thiết kế, khai báo trước chấm (`run_manifest.json`)

- **Tái lập trước mọi việc:** dựng lại toàn bộ đường A13 trên Data 07 (preflight A2 29 kiểm tra; A8 v3 30; A12 59, từng dòng; họ không đọc HN không đổi; số L2 ngoài fold của 7 hệ chuyển giao khớp `t2_hn_axis_20261104_v2/tables/a13_main.csv`). Lệch thì dừng trước khi ghi.
- **Đóng băng:** tham số của mỗi họ được chọn **một lần** trên toàn bộ 600 dòng, 23 cụm của Data 07, cùng mục tiêu chọn của script 92 (ít lỗi im lặng nhất với độ phủ ≥ 0,40), rồi giữ cố định (`a14_frozen_parameters.csv`): GEOM buffer 0, độ dài tối thiểu 100 m; INDEX+GEOM buffer 0, 10 m; CONSENSUS τ_L 0,95; CONSENSUS+POINT+HN-AXIS τ_L 0,99, δ_max 2, d_max 200 m; VOTE m = 1, không phiếu XWALK; HN-OVERRIDE d_max 200 m. Không chọn gì trên TB729.
- **Đầu vào của hệ:** chỉ phần địa chỉ mới của ô TB729, tỉnh là Thành phố Hà Nội. Phường mới là cụm "phường|xã <tên>" cuối cùng, tra ở N2; nếu không khớp thì thử lại với vị trí dấu thanh kiểu kia (oà/òa, uỵ/ụy, 6 dòng). Số nhà và tên đường lấy từ đoạn đầu. Địa chỉ trong ngõ giữ tên phố và bỏ số nhà (số nhà đánh theo ngõ). Đầu là thôn, xóm, tổ dân phố, TDP, tiểu khu, khu, lô… thì không có tên đường. Kết quả tách: STREET 88, STREET_LANE 5, NO_STREET 103, NO_WARD 3 (phần mới không ghi phường).
- **Đáp án:** phường cũ và quận/huyện cũ cuối cùng của phần "địa chỉ cũ", khớp đúng một đơn vị cũ của `edges.csv` ở N2 (cùng cách thử dấu thanh). Kết quả: 188 RESOLVED, 6 NOT_PARSED (nguồn không ghi đủ cấp), 4 NOT_IN_TABLE (2 dòng nguồn ghi sai quận, 2 dòng tên có gạch nối; đúng 4 dòng mâu thuẫn mà báo cáo 25 đã nêu), 1 không có phần cũ. Đáp án luôn nằm trong tập ứng viên khi phần mới có ghi phường (185/185).
- **Bộ lọc rò rỉ:** L1-TB bỏ phần tử snapshot có chuỗi trùng phần mới hoặc phần cũ của TB729 (0 dòng). L2-TB (chính) bỏ thêm phần tử trùng cặp (số nhà, tên đường) của phần mới hoặc phần cũ, tức là chính toà trụ sở nếu OSM có gắn địa chỉ: chỉ mục bị bỏ 1 dòng, láng giềng POINT/HN bị bỏ 21 điểm. Hình học đường không bị lọc.
- **Hình học:** đa giác phường mới của P1 và đa giác phường cũ GADM 4.1 theo đúng luật chất lượng và phần bù của A8 v3. Trong 124 phường có ứng viên: 84 QUALIFIED, 13 QUALIFIED_COMPLEMENT, 21 thiếu đa giác cũ, 4 không phủ kín, 2 không có đa giác mới. 156/199 dòng có hình học dùng được, nhưng chỉ 59 dòng có đường chạm phường mới. Tòa nhà không được dựng cho TB729, nên XWALK không bỏ phiếu; lựa chọn trên Data 07 cũng không dùng phiếu XWALK.
- **Tiêu chí:** với mỗi hệ, so độ chính xác khi trả lời của Data 07 (ngoài fold K = 5, L2) với CI cụm của TB729. CONSISTENT nếu giá trị Data 07 nằm trong CI; LOWER_ON_TB729 hay HIGHER_ON_TB729 nếu CI nằm hẳn dưới hay trên. Độ phủ và lỗi im lặng chỉ được báo, không được dùng để kết luận. Bootstrap cụm theo mã phường mới của văn bản, B = 10.000, seed như A2.

## 3. Lỗi im lặng (L2-TB, dòng có đáp án)

INDEX+GEOM có 5 lỗi: 3 do chỉ mục (`STREET_EVIDENCE`: `tb729_p02_r01`, `p03_r03`, `p15_r07`) và 2 do hình học (`GEOM_ONE_CANDIDATE`: `p05_r08`, `p15_r01`). HN-OVERRIDE và CONSENSUS+POINT+HN-AXIS lặp lại cả 5 câu trả lời sai; VOTE-AXIS lặp lại 4 câu (không trả lời `p15_r01`), mỗi câu có 1–3 lớp đồng ý và không lớp nào phản đối. Ba hệ này cùng thêm 1 lỗi ở `p03_r06`, do POINT hoặc HN quyết định. Đọc từng dòng (chỉ ghi `row_id`; **suy luận**, chưa đo bằng hình học):

- `p02_r01`: địa chỉ trong ngõ. Ngõ nằm ở phường cũ đáp án, còn phố chính mà hệ dùng để đo nằm ở phường cũ khác. Bằng chứng theo tên phố không nói gì về vị trí của ngõ.
- `p03_r03`, `p05_r08`, `p15_r01`, `p15_r07`: trụ sở nằm trên trục đường lớn mà nhiều khả năng là ranh giới giữa hai phường cũ. Với buffer 0 m, hình học chỉ thấy một ứng viên do lệch biên GADM–OSM (báo cáo 44, mục 5.4); chỉ mục thì chỉ có láng giềng ở một bên đường.

Đây là hai cơ chế lỗi đã thấy trên Data 07 (đường vắt ngang ranh giới, lệch biên). TB729 cho thấy chúng không phải hiện tượng riêng của Data 07.

## 3a. Người kiểm đáp án (04/11/2026)

- **Phạm vi:** 41 dòng được ít nhất một hệ có từ chối trả lời, tức mọi dòng góp vào độ chính xác khi trả lời của bảng mục 1.
- **Cách làm:** chủ dự án so từng dòng của bản chép (đơn vị mới, địa chỉ mới, địa chỉ cũ, đáp án phường và quận cũ mà máy rút ra) với ảnh cắt của trang scan. Gói kiểm được dựng bằng `scripts/96_prepare_tb729_gold_check.py`, ở `data/interim/annotation/sprint04/tb729_gold_check_20261104_v1/` (gitignored).
- **Kiểm mù:** gói không cho biết hệ nào trả lời hay đoán đúng sai; thứ tự theo `row_id`.
- **Kết quả: 41/41 ĐÚNG, 0 SAI, 0 KHÔNG RÕ.** SHA-256 của file kết quả ghi trong `manifest.json` của gói.
- **Hệ quả:** cả 6 dòng sai ở mục 3 (`p02_r01`, `p03_r03`, `p03_r06`, `p05_r08`, `p15_r01`, `p15_r07`) đều có đáp án đúng, nên đó là lỗi thật của hệ, không phải lỗi chép. Số của bảng mục 1 giữ nguyên; không cần run v2.

## 3b. Phụ lục A14b: so hai phía, gắn nhãn hậu nghiệm (04/11/2026)

- **Bối cảnh:** thêm sau review (research [47](47_research_t2_external_plan.md), P0). Không đổi số hay kết luận khai báo nào của A14.
- **Run:** `data/processed/evaluation/sprint04/t2_tb729_posthoc_20261104_v1/` (`status = POST_HOC`). Mã: `src/evaluation/t2_transfer_posthoc.py`, `scripts/97_run_t2_tb729_posthoc.py`, `tests/test_t2_transfer_posthoc.py`.
- **Đầu vào:** chỉ đọc prediction đã freeze. Data 07 dùng số ngoài fold K = 5 ở L2, cụm theo `MaPhuongXaMoi`. TB729 dùng L2-TB, các dòng được chấm.
- **Kiểm trước khi ghi:** số đếm của cả hai phía khớp `a14_main.csv` (14/14 kiểm tra, `a14b_reproduction.csv`).

**Chênh lệch độ chính xác khi trả lời, Data 07 − TB729.** Bootstrap cụm hai mẫu: mỗi lần lấy lại, cụm của Data 07 (23) và cụm của TB729 (124) được rút độc lập; B = 10.000, seed như A2. Fisher là kiểm định thô, không tính cụm, chỉ để tham khảo (`a14b_two_sided.csv`):

| Hệ | Δ [CI hai phía] | kết luận hai phía | bỏ cụm `00004` | Fisher p | kết luận khai báo (A14) |
|---|---|---|---|---|---|
| ABSTAIN | +0,208 [−0,091; 0,610] | không phân biệt | không phân biệt | 0,067 | CONSISTENT |
| GEOM | +0,051 [−0,033; 0,168] | không phân biệt | không phân biệt | 0,175 | CONSISTENT |
| INDEX+GEOM | +0,084 [−0,043; 0,210] | không phân biệt | không phân biệt | 0,079 | CONSISTENT |
| CONSENSUS | +0,138 [0,007; 0,276] | Data 07 cao hơn | **không phân biệt** [−0,009; 0,264] | 0,005 | LOWER_ON_TB729 |
| CONSENSUS+POINT+HN-AXIS | +0,140 [0,020; 0,273] | Data 07 cao hơn | Data 07 cao hơn [0,005; 0,260] | 0,002 | LOWER_ON_TB729 |
| VOTE-AXIS | +0,072 [−0,046; 0,196] | không phân biệt | không phân biệt | 0,092 | CONSISTENT |
| HN-OVERRIDE | +0,101 [−0,026; 0,230] | không phân biệt | không phân biệt | 0,035 | CONSISTENT |

Đọc bảng:

1. **So hai phía cho cùng nhãn với luật khai báo ở cả bảy hệ.** Nhận xét trong review rằng luật một phía có thể đổi nhãn không xảy ra ở dữ liệu này. Riêng HN-OVERRIDE có Fisher thô p = 0,035, nhưng khi tính cụm thì CI chứa 0.
2. **Chênh lệch của họ CONSENSUS là có nhưng sát ngưỡng.** Cận dưới của CI là 0,007 và 0,020. Với CONSENSUS, chênh lệch không còn phân biệt được khi bỏ cụm `00004`.
3. **Nguồn gốc chênh lệch là độ chính xác cao của CONSENSUS trên Data 07, không phải lỗi riêng trên TB729.** Trên TB729, CONSENSUS sai đúng 5 dòng của INDEX+GEOM. Điều này khớp với kết luận chính ở mục 1: đầu lọc LEN-SHARE giúp trên Data 07 nhưng không giúp trên TB729.

**Bảy hệ cho bao nhiêu quan sát độc lập** (`a14b_union_rows.csv`, `a14b_overlap_pairs.csv`):

- Hợp của các dòng được trả lời là **41 dòng ở 33 cụm**, với **6 dòng sai**.
- **0 dòng** vừa có hệ trả lời đúng vừa có hệ trả lời sai. Khi hai hệ cùng trả lời một dòng, chúng luôn đúng cùng nhau hoặc sai cùng nhau. Các hệ chỉ khác nhau ở việc **dòng nào được trả lời**.
- Dòng `p02_r01` sai ở cả 7 hệ.
- Hai hệ có HN (CONSENSUS+POINT+HN-AXIS và HN-OVERRIDE) sai đúng cùng 6 dòng (Jaccard 1,0).

**Điểm vận hành** (`a14b_operating_points.csv`; rủi ro = lỗi im lặng / số câu trả lời):

| Hệ | Data 07: độ phủ / rủi ro | TB729: độ phủ / rủi ro |
|---|---|---|
| ABSTAIN | 0,433 / 0,092 | 0,053 / 0,300 |
| GEOM | 0,362 / 0,023 | 0,144 / 0,074 |
| INDEX+GEOM | 0,630 / 0,063 | 0,181 / 0,147 |
| CONSENSUS | 0,458 / 0,029 | 0,160 / 0,167 |
| CONSENSUS+POINT+HN-AXIS | 0,502 / 0,027 | 0,191 / 0,167 |
| VOTE-AXIS | 0,673 / 0,059 | 0,202 / 0,132 |
| HN-OVERRIDE | 0,650 / 0,062 | 0,197 / 0,162 |

Trên TB729, mọi hệ đều phủ ít hơn và rủi ro cao hơn. GEOM vẫn là hệ ít rủi ro nhất trên cả hai bộ. So với INDEX+GEOM trên TB729: VOTE-AXIS tăng độ phủ mà không tăng rủi ro (0,147 → 0,132); HN-OVERRIDE tăng rủi ro nhẹ (0,147 → 0,162, thêm 1 lỗi ở `p03_r06`).

Các hệ là luật không có điểm tin cậy liên tục, nên chưa có đường risk–coverage đầy đủ trên TB729; bảng trên chỉ là các điểm vận hành đã đóng băng. Muốn vẽ đường, cần chấm lại cả lưới tham số trên TB729, nghĩa là dùng TB729 để chọn. Việc đó không làm, vì từ nay TB729 là tập phát triển.

## 4. Độ nhạy

- **L1-TB:** CONSENSUS+POINT+HN-AXIS 39 / 33 / 6, VOTE-AXIS 41 / 36 / 5, HN-OVERRIDE 39 / 33 / 6, nhiều hơn L2-TB đúng 3 câu trả lời đúng. Các câu này đến từ phần tử OSM của chính toà trụ sở (bị L2-TB bỏ). Các kết luận khai báo không đổi.
- **Một dòng mỗi địa điểm:** không có hai dòng có đáp án nào trùng (phường mới, chuỗi địa chỉ mới), nên kết quả giữ nguyên. Cặp trụ sở Đảng ủy/UBND của cùng một phường nằm ở hai địa chỉ khác nhau, và bootstrap theo cụm phường đã tính đến tương quan trong cùng phường.
- **Phường so với xã:** ở phường, sáu hệ có hình học trả lời 23–31/72 dòng với độ chính xác 0,83–0,91; ở xã chúng chỉ trả lời 4–7/116 dòng. ABSTAIN trả lời 7 dòng ở phường và 3 dòng ở xã. DEFAULT-MAIN có độ chính xác 0,43 ở phường và 0,30 ở xã.
- **Dòng có tên đường:** độ phủ 0,32 (GEOM) đến 0,45 (VOTE-AXIS), độ chính xác như cột chính vì mọi câu trả lời đều thuộc nhóm này.

## 5. Giới hạn

- **Cỡ mẫu nhỏ:** 188 dòng, mỗi hệ chỉ trả lời 27–38 dòng ở 25–31 cụm. Kết luận CONSISTENT nghĩa là "không phân biệt được", không có nghĩa là "bằng nhau".
- **Quần thể khác:** trụ sở cơ quan thường nằm trên trục chính, có biển số rõ, và hơn một nửa nằm ở xã ngoại thành. Data 07 là địa chỉ OSM trong 23 phường đô thị. Vì vậy khác biệt độ chính xác là tổng của vòng lặp OSM và khác biệt quần thể; gói này không tách được hai phần đó.
- **Đáp án:** bản chép TB729 do agent đọc ảnh (`AI_VISUAL_TRANSCRIPTION`, báo cáo 25). Người đã kiểm **41/41 dòng được ít nhất một hệ có từ chối trả lời** (mục 3a). 147 dòng còn lại chưa được người kiểm. Chúng không đổi độ chính xác khi trả lời của các hệ có từ chối, nhưng có ảnh hưởng tới độ chính xác của DEFAULT-MAIN (0,351) và tới việc dòng nào được chấm. "Địa chỉ cũ" là lời của văn bản thành phố; 4 dòng tự mâu thuẫn với bảng hành chính đã bị loại.
- **TB729 không còn là tập kiểm tra sạch cho hệ mới:** lỗi của nó đã được đọc từng dòng (mục 3). Hệ thiết kế sau báo cáo này chỉ được dùng TB729 làm tập phát triển; kiểm tra ngoài cần một nguồn mới (research [47](47_research_t2_external_plan.md)).
- **Phần còn từ OSM:** chỉ mục, điểm láng giềng, đường và đa giác phường mới vẫn từ OSM; chỉ đáp án là độc lập. Đa giác cũ GADM 2022 thiếu ở 21 phường vì khóa cũ của `edges.csv` (mốc 2025) không khớp.
- **Chỉ Hà Nội.** TB243 (TP.HCM) chỉ ghi "số cũ" của số nhà ở 8/165 dòng, không ghi phường cũ, nên không dùng làm đáp án được.
- Bộ tách địa chỉ TB729 là luật khai báo cho văn bản này, không phải bộ tách T0 chung. Lỗi tách nếu có được tính vào kết quả, không được sửa tay.

## 6. Hướng tiếp theo (đề xuất, chưa làm)

1. **Địa chỉ thôn, xóm là phần chưa có lớp bằng chứng** (100/188 dòng, 53%). Ở nông thôn, tên thôn thường gắn với một xã cũ. Một bảng thôn → xã cũ, lấy từ điểm `place=hamlet|village` của OSM (định vị bằng đa giác GADM) hoặc từ danh mục thôn chính thức, sẽ nhắm thẳng vào phần này. Cần xin phép nếu phải tải nguồn mới.
2. **Báo T2 mới→cũ theo hai bộ:** Data 07 cho độ khớp nội bộ OSM, TB729 cho kiểm tra ngoài. Chương kết quả nên trích cả hai. Không nên chọn hay chỉnh hệ dựa trên TB729, để TB729 còn giá trị kiểm tra ngoài.
3. **Mở rộng đáp án độc lập:** các thông báo trụ sở của tỉnh, thành khác có ghi "địa chỉ cũ" sẽ cho thêm cụm và giảm độ rộng CI. Chủ dự án quyết định nguồn.

## 7. Lệnh tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.95_run_t2_tb729_external --layers-only   # tái lập Data 07, đóng băng, dựng lớp TB729 (không đọc đáp án); lần đầu dựng data/interim/osm/tb729_streets_s4_v1/
python -m scripts.95_run_t2_tb729_external --out-dir data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1
python -m unittest tests.test_t2_external_tb729 tests.test_t2_hn_axis -v
```

Cần thêm (so với A13): `data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv` và file OSM full-history (chỉ cho lần dựng đường đầu tiên: một lượt đọc 10,7 triệu phiên bản way). `tests/test_t2_external_tb729.py`: 17 test PASS (tách địa chỉ mới: số nhà, đoạn riêng, ngõ, thôn/lô/TDP, phố rồi TDP, không có phường, "thị xã" không phải phường, tên đường chứa chữ "Xã"; biến thể dấu thanh, không đụng vần đóng và "qu"; đáp án: giải được, thử dấu thanh hai trường, không có phần cũ, thiếu quận, không có trong bảng; tập rò rỉ; kết luận chuyển giao; từ chối ghi đè; danh sách hệ; run đóng băng: khai báo trước chấm, không có cột địa chỉ hay toạ độ, hash đầu ra). Dữ liệu trong test là tên bịa ("phố Mẫu Một", "phường Thử").

**Bộ test đầy đủ (04/11/2026, `~/.venv_dacn`):** xem phần tóm tắt cuối phiên. Trong worktree này, mốc đầu phiên là 858 test, 5 FAIL / 14 ERROR / 9 SKIP. Mọi lỗi đều ở các gói T0/T1 cần file gitignore không có trong worktree; không có lỗi nào ở test T2.
