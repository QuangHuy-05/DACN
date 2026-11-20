# Báo cáo 44 — A12: kết hợp lớp bằng chứng không đạt tiêu chí cải thiện so với INDEX+GEOM; đầu lọc LEN-SHARE giảm lỗi im lặng 24 → 8 nhưng độ phủ giảm 0,630 → 0,458, VOTE thêm 26 câu trả lời đúng với cùng 24 lỗi, cả hai có CI cụm chạm 0; POINT và HN không sửa được lỗi nào trong 24 lỗi

Gói A12 (prompt [17q](prompts/17q_agent_prompt_a12_layer_combination.md), ngày 04/11/2026). Run: `data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1/` (`stage = completed`, 91 giây, RSS 0,41 GiB). Mã: `src/evaluation/t2_geo_combo.py`, `scripts/93_run_t2_geo_combo.py`, `tests/test_t2_geo_combo.py`. Không ghi trung gian mới (thư mục `data/interim/osm/geo_combo_s4_v1/` không cần dùng); toạ độ và hình học chỉ nằm trong bộ nhớ, `data/processed` chỉ có số đếm, mã phường, tên đơn vị và `ID_Node`.

## 1. Có cải thiện không

**Không, theo đúng tiêu chí khai báo.** Trên bộ lọc chính L2, số gộp ngoài fold K = 5, không hệ nào đạt IMPROVED_RISK hay IMPROVED_COVERAGE so với INDEX+GEOM (378 trả lời / 24 lỗi im lặng). Có hai hướng tốt hơn ở ước lượng điểm, nhưng CI cụm (k = 23) của cả hai **chạm đúng 0**, nên kết luận là INDISTINGUISHABLE:

- **Ít lỗi hơn (đầu lọc LEN-SHARE):** họ CONSENSUS trả lời 275–298 dòng với **8 lỗi im lặng** (so với 24). Δ lỗi im lặng −0,027, CI [−0,064; 0,000]. Giá phải trả: độ phủ giảm 0,630 → 0,458–0,497 (−80 đến −103 câu trả lời; LEN-SHARE bỏ 103 câu trả lời của chỉ mục, trong đó 87 câu đúng và 16 câu sai).
- **Nhiều trả lời hơn (VOTE, m = 1):** 404 trả lời / 24 lỗi, tức INDEX+GEOM cộng thêm 26 câu trả lời, **cả 26 đều đúng** (POINT 22, HN 1, POINT+HN 2, GEOM 1). Δ độ phủ +0,043, CI [0,000; 0,138].

Lý do CI chạm 0 là cấu trúc dữ liệu, không phải do nhiễu của từng dòng. Chênh lệch chỉ nằm ở 3 cụm: với CONSENSUS là `00004` (−10 lỗi), `09190` (−5), `09169` (−1); với VOTE là `00004` (+6 trả lời), `00070` (+18), `09169` (+2). Một mẫu bootstrap không chứa cụm nào trong 3 cụm đó có xác suất khoảng (20/23)²³ ≈ 4%, lớn hơn 2,5%, nên cận CI luôn bằng 0. Với 23 cụm và hiệu ứng tập trung ở 3 cụm, tiêu chí khai báo không thể đạt được trừ khi hiệu ứng lan ra nhiều cụm hơn (suy luận từ số đếm trên).

**So với ABSTAIN (tiêu chí của A8, để nối với báo cáo 42):** VOTE đạt IMPROVED (404 / 24 so với 260 / 24, Δ độ phủ CI [0,071; 0,332]), như INDEX+GEOM trước đó. Họ CONSENSUS ít lỗi hơn ABSTAIN (8 so với 24) ở độ phủ cao hơn (0,458 so với 0,433), nhưng Δ lỗi im lặng CI [−0,061; 0,011] chứa 0, nên INDISTINGUISHABLE.

**Trong 24 lỗi:** không hệ nào trả lời đúng một dòng nào trong 24 lỗi của A2 hay 24 lỗi của INDEX+GEOM. Mọi mức giảm lỗi đều đến từ **từ chối**, đúng như điều phối dự đoán.

## 2. Bảng hệ (L2, ngoài fold K = 5; LOCO 23 cho cùng số trừ SCORE 291/15)

| Hệ | trả lời | đúng | lỗi im lặng | độ chính xác khi trả lời [CI cụm] | độ phủ | so với INDEX+GEOM (A12) | so với ABSTAIN (A8) |
|---|---|---|---|---|---|---|---|
| ABSTAIN (A2, mốc cũ) | 260 | 236 | 24 | 0,908 [0,829; 0,958] | 0,433 | — | — |
| **INDEX+GEOM (A8 v3, mốc)** | **378** | 354 | **24** | 0,937 [0,867; 0,953] | **0,630** | — | IMPROVED |
| GEOM (A8 v3) | 217 | 212 | 5 | 0,977 [0,955; 1,000] | 0,362 | NOT_IMPROVED | NOT_IMPROVED |
| CONSENSUS | 275 | 267 | 8 | 0,971 [0,931; 0,986] | 0,458 | INDISTINGUISHABLE | INDISTINGUISHABLE |
| CONSENSUS+POINT | 295 | 287 | 8 | 0,973 [0,935; 0,986] | 0,492 | INDISTINGUISHABLE | INDISTINGUISHABLE |
| CONSENSUS+POINT+HN | 298 | 290 | 8 | 0,973 [0,938; 0,986] | 0,497 | INDISTINGUISHABLE | INDISTINGUISHABLE |
| VOTE | 404 | 380 | 24 | 0,941 [0,870; 0,958] | 0,673 | INDISTINGUISHABLE | IMPROVED |
| SCORE (logistic, selective) | 290 | 275 | 15 | 0,948 [0,899; 1,000] | 0,483 | INDISTINGUISHABLE | INDISTINGUISHABLE |
| *Điểm cố định (không chọn ngoài fold)* | | | | | | | |
| CONSENSUS-FIXED (b 50, τ_L 0,9) | 297 | 285 | 12 | 0,960 | 0,495 | INDISTINGUISHABLE | IMPROVED |
| CONSENSUS+POINT-FIXED | 336 | 320 | 16 | 0,952 | 0,560 | INDISTINGUISHABLE | IMPROVED |
| CONSENSUS+POINT+HN-FIXED | 340 | 324 | 16 | 0,953 | 0,567 | INDISTINGUISHABLE | IMPROVED |
| VOTE-FIXED (m = 2) | 117 | 115 | 2 | 0,983 | 0,195 | NOT_IMPROVED | NOT_IMPROVED |

Ghép cặp với INDEX+GEOM (K = 5, L2):

| Hệ | Δ lỗi im lặng [CI] | Δ độ phủ [CI] |
|---|---|---|
| CONSENSUS | −0,027 [−0,064; 0,000] | −0,172 [−0,238; −0,017] |
| CONSENSUS+POINT | −0,027 [−0,064; 0,000] | −0,138 [−0,231; 0,080] |
| CONSENSUS+POINT+HN | −0,027 [−0,064; 0,000] | −0,133 [−0,225; 0,089] |
| VOTE | 0,000 [0,000; 0,000] | +0,043 [0,000; 0,138] |
| SCORE | −0,015 [−0,069; 0,009] | −0,147 [−0,370; −0,060] |

Tham số được chọn ngoài fold (`a12_selection_log.csv`): CONSENSUS chọn buffer 0 ở mọi fold, τ_L ∈ {0,8; 0,95}; CONSENSUS+POINT chọn δ_max 2 (một fold 6), τ_L ∈ {0,8; 0,99}; +HN chọn n_min 3, ρ_min 0,6, d_max 200 m; VOTE chọn m = 1, buffer 0, không phiếu XWALK ở mọi fold (K = 5 lẫn LOCO). Đầu lọc DENSITY không bao giờ được chọn.

**Độ nhạy theo bộ lọc rò rỉ.** L1 (mốc INDEX+GEOM 379 / 25): VOTE 408 / 25, Δ độ phủ CI [0,009; 0,148], **IMPROVED_COVERAGE**; họ CONSENSUS 276–301 / 9, INDISTINGUISHABLE. L3 (mốc 393 / 24, ABSTAIN 210 / 23): **SCORE 243 / 10, IMPROVED_RISK** (Δ lỗi im lặng CI [−0,081; −0,010]; LOCO 245 / 11 cũng IMPROVED_RISK); CONSENSUS 270 / 8 INDISTINGUISHABLE; VOTE 368 / 25 NOT_IMPROVED. Hai kết quả dương này chỉ là độ nhạy, trái chiều nhau giữa L1 và L3, và không thay đổi kết luận chính trên L2.

## 3. Risk–coverage và AURC (SCORE)

SCORE gộp ngoài fold: AURC 0,062 (K = 5) và 0,061 (LOCO) trên L2; 0,061 trên L1; 0,099 trên L3. Có 554/600 dòng có ứng viên trả lời (tối đa độ phủ 0,923). Ngưỡng chọn trên phần huấn luyện cho 290 trả lời / 15 lỗi, tức nằm giữa CONSENSUS (8 lỗi ở 275) và INDEX+GEOM (24 lỗi ở 378). Điểm hoạt động của SCORE không trội hơn các luật: ở độ phủ gần bằng nhau, CONSENSUS+POINT có 8 lỗi so với 15 của SCORE. Đường đầy đủ ở `a12_risk_coverage.csv`, AURC ở `a12_aurc.csv`. Không có số AURC cũ cùng định nghĩa để so (AURC của A7 tính trên câu trả lời đa số của chỉ mục, khác tập ứng viên).

## 4. 24 lỗi im lặng (L2, ngoài fold K = 5)

| Hệ | 24 lỗi của A2: đúng / từ chối / vẫn sai | lỗi mới ngoài tập A2 | 24 lỗi của INDEX+GEOM: đúng / từ chối / vẫn sai | lỗi mới ngoài tập INDEX+GEOM |
|---|---|---|---|---|
| INDEX+GEOM | 0 / 3 / 21 | 3 | — | — |
| CONSENSUS | 0 / 19 / 5 | 3 | 0 / 16 / 8 | 0 |
| CONSENSUS+POINT | 0 / 19 / 5 | 3 | 0 / 16 / 8 | 0 |
| CONSENSUS+POINT+HN | 0 / 19 / 5 | 3 | 0 / 16 / 8 | 0 |
| VOTE | 0 / 3 / 21 | 3 | 0 / 0 / 24 | 0 |
| SCORE | 0 / 14 / 10 | 5 | 0 / 13 / 11 | 4 |
| CONSENSUS+POINT-FIXED | 0 / 11 / 13 | 3 | 0 / 9 / 15 | 1 |
| VOTE-FIXED | 0 / 22 / 2 | 0 | 0 / 22 / 2 | 0 |

8 lỗi còn lại của CONSENSUS: 3 thuộc phường không dùng được hình học (`09187`, `09265`, `27418`; chỉ mục giữ câu trả lời vì không có gì đo đường), 3 là lỗi GEOM ở `00070` (cũng là 3 lỗi mới của A8 so với A2), và 2 là câu trả lời của chỉ mục ở `00004` mà LEN-SHARE của chính câu trả lời là 1,000 và 0,935 (đường gần như nằm trọn trong đa giác GADM của phường trả lời, nhưng nhãn là phường khác).

**"Tách — một phần" (21 dòng, cụm `00004`):** INDEX+GEOM trả lời 6 (đúng 1, sai 5); CONSENSUS và hai biến thể trả lời 2 (đúng 1, sai 1); VOTE và SCORE trả lời 6 (đúng 1, sai 5); VOTE-FIXED trả lời 1 (đúng 1). Nhóm này vẫn chưa được giải quyết: đầu lọc chỉ biến sai thành từ chối.

**Theo cụm** (`a12_splits.csv`): `00004` (350 dòng) INDEX+GEOM 234 trả lời / 12 lỗi → CONSENSUS 148 / 2; 22 cụm còn lại 144 / 12 → 127 / 6. VOTE: `00004` 240 / 12, còn lại 164 / 12. Lợi ích về lỗi của LEN-SHARE nằm chủ yếu ở `00004` (10 trong 16 lỗi bớt đi).

## 5. Phân tích vì sao không cải thiện (số đếm; chỗ suy luận ghi rõ)

**5.1 Lớp điểm láng giềng (POINT) không chạm được 24 lỗi.** Trong 24 lỗi của INDEX+GEOM, **24/24 không có điểm nào trên đường được định vị trong đa giác của đáp án đúng** (22/24 với 24 lỗi của A2, khớp số 2/20 của điều phối). POINT bỏ phiếu ở 118 dòng (114 đúng, 4 sai), trong đó 2 phiếu rơi vào 24 lỗi của A2 và cả hai đều chỉ sai. POINT chỉ thêm độ phủ ở những dòng chỉ mục và hình học bỏ trống. Dòng có điểm định vị được nhưng không có thẻ phường (chỉ mục A2 không thấy): 127/600 dòng trên L2.

**5.2 HN hầu như không chạy.** Trên 600 dòng (đều có ≥ 2 ứng viên), với cổng cố định:

| Lý do | Dòng |
|---|---|
| ít hơn 2 điểm cùng chẵn/lẻ có số nhà trong 100 m quanh trục (TOO_FEW_POINTS) | 228 |
| đường không gộp được thành một tuyến (NON_LINEAR_STREET) | 161 |
| phường không dùng được hình học | 87 |
| truy vấn không có số nhà | 45 |
| 2 điểm, dưới n_min = 3 | 23 |
| ngoại suy quá d_max 50 m (200 m: 2) | 7 |
| không có hình học đường / đường không vào phường / vị trí ngoài tuyến | 6 / 1 / 2 |
| vị trí cách ứng viên khác < 10 m | 2 |
| \|ρ\| < 0,6 | 1 |
| **đạt mọi cổng** | **37** (42 khi d_max 200) |

37 phiếu HN đúng cả 37, nhưng không phiếu nào rơi vào 24 lỗi. Trong 24 lỗi của INDEX+GEOM, HN bị chặn bởi NON_LINEAR_STREET 13, phường không dùng được 3, không có số nhà 3, quá ít điểm 3, vị trí ngoài tuyến 1, ngoại suy quá xa 1. Lỗi tập trung ở các trục dài (báo cáo 41); việc 13/24 trượt ở bước gộp tuyến có thể do đường đôi hoặc nhánh rẽ tạo nhiều mảnh (**suy luận**, chưa kiểm từng đường). Luật "một tuyến liên tục" là khai báo trước và không được nới sau khi thấy số.

**5.3 Đầu lọc LEN-SHARE: lỗi giảm vì từ chối, không vì đúng hơn.** Trong 103 câu trả lời của chỉ mục bị loại vì đường có phần đáng kể ở ứng viên khác (INDEX_MULTI_TOUCH), 87 đúng và 16 sai. Tỷ lệ sai trong nhóm bị loại (16/103 = 15,5%) cao gấp khoảng 9 lần nhóm được giữ có đo LEN-SHARE (2/113 = 1,8%), nên đầu lọc có tín hiệu thật. Nhưng nó đổi khoảng 5,4 câu trả lời đúng lấy một lỗi bớt đi, và mức giảm nằm ở 3 cụm.

**5.4 Lệch biên GADM–OSM (chẩn đoán ORACLE dùng điểm của chính phần tử Data 07, không dùng để chọn).** Trong 24 lỗi của INDEX+GEOM: 21 có đa giác của đáp án; điểm phần tử nằm ngoài đa giác GADM của đáp án ở 7 dòng và cách biên đa giác đáp án ≤ 30 m ở 9 dòng. Với 8 lỗi còn lại của CONSENSUS: 4 nằm ngoài đa giác đáp án, 4 cách biên ≤ 30 m. Nghĩa là một phần lỗi nằm sát ranh, nơi đa giác GADM 2022 và nhãn OSM có thể lệch nhau vài chục mét; với các dòng này không lớp hình học nào phân định được bằng dung sai đã khai báo (**suy luận** về nguyên nhân; số đếm là đo được).

**5.5 DENSITY: building OSM quá thưa để tin trọng số.** Mật độ building tối thiểu theo phường (phần giao ≥ 0,01 km²): `00004` 0,0/km² (một phần giao không có building nào), trung vị 459/km²; `00070` 635/km² (trung vị 2.693); `00190` 269; mọi phường còn lại < 25/km². Chỉ `00070` (và `00190` ở ngưỡng 100) cho phép phiếu XWALK, và lựa chọn ngoài fold không bao giờ chọn phiếu XWALK. Điều này khớp cảnh báo S5 của research 43 về độ đầy đủ building OSM ở Việt Nam. XWALK vẫn chỉ là tiên nghiệm theo phường, như báo cáo 42 đã nêu.

**5.6 Vì sao VOTE giữ nguyên 24 lỗi.** Với m = 1, VOTE trả lời mọi dòng có ít nhất một phiếu và không có phiếu trái chiều. 24 lỗi của INDEX+GEOM là câu trả lời của chỉ mục (21) hoặc GEOM (3) mà không lớp nào phản đối, vì đáp án đúng không có điểm, không có vị trí HN và LEN-SHARE không là một phiếu trong VOTE.

## 6. Tái lập và các số đối chiếu

- Bước 1 (trước mọi việc): preflight A2 và số báo cáo 33/41 (29 kiểm tra), rồi A8 v3 dựng lại trong bộ nhớ và so với `t2_geo_reverse_20261103_v3`. ABSTAIN, GEOM, INDEX+GEOM trên L1/L2/L3, K = 5 và LOCO 23 khớp đúng `t2g_main.csv` và khớp **từng dòng** `predictions.jsonl` (30/30 kiểm tra, `a12_reproduction_a8.csv`).
- Số của điều phối (04/11) đo lại: 4.057 dòng snapshot trên các `street_key` truy vấn; sau L2 còn 2.951 (2.359 có thẻ phường, 592 không, 2.661 có số nhà); 87 dòng thuộc phường không dùng được; 326 dòng có điểm nằm trong đúng một ứng viên; 224 dòng có điểm cùng chẵn/lẻ. Tất cả khớp. **Khác một số:** "56 dòng có điểm rơi vào ≥ 2 ứng viên" đo lại là 0 theo nghĩa "một điểm nằm trong ≥ 2 đa giác" (đa giác GADM không chồng nhau). *Đính chính của điều phối khi review (04/11/2026):* số 56 của prompt đo một đại lượng khác, là số dòng mà các điểm định vị được (mỗi điểm trong đúng một ứng viên) trải trên ≥ 2 ứng viên khác nhau; 56 là tập con của 326 dòng. Câu trong prompt 17q viết mơ hồ; hai số không mâu thuẫn và không ảnh hưởng kết quả.
- Hai lần chạy (một vào thư mục scratch, một vào thư mục chính thức) cho cùng SHA-256 trên mọi file đầu ra. 17 bảng CSV đều UTF-8-sig, không lệch cột, không dòng trùng. `predictions.jsonl` có 34.200 dòng, khóa (hệ, bộ lọc, ID_Node) duy nhất. `flags` chỉ ghi cho L2: lớp quyết định, lớp đồng ý, lớp mâu thuẫn, LEN-SHARE và tỷ lệ building của câu trả lời.

## 7. Khai báo trước chấm (tóm tắt; đầy đủ trong `run_manifest.json`)

- Ngưỡng DENSITY (None, 100, 500 building/km²) được chốt sau khi in phân bố mật độ **không nhãn** của 23 phường bằng `--layers-only`, trước khi chấm.
- Lần chạy khói đầu dùng B = 200 nên preflight dừng (CI của A2 phụ thuộc B), không chấm gì; lần chạy khói thứ hai dùng B = 10.000 và chỉ được kiểm là chạy xong. Không có luật hay tham số nào bị đổi sau khi thấy số.
- Lưới: CONSENSUS 20 tổ hợp (buffer/độ dài tối thiểu {(0,30), (50,30), (0,10), (50,10)} × τ_L {0,6; 0,8; 0,9; 0,95; 0,99}); +POINT ×δ_max {2, 6, 10, 20, 50} = 100; +HN ×n_min {3, 5} ×ρ_min {0,6; 0,8} ×d_max {50, 200} m = 800; VOTE m {1, 2, 3} × buffer {0, 50} × DENSITY = 18. Hằng số: POINT trong phường mới buffer 50 m; HN cắt tuyến buffer 50 m, bỏ điểm cách trục > 100 m, lệch bên tối đa 30 m, dung sai định vị 10 m.
- Mục tiêu chọn: SELECTION_OBJECTIVE của script 92 (ít lỗi im lặng nhất với độ phủ ≥ min(0,40; độ phủ ABSTAIN trên phần huấn luyện)). Mục tiêu này thưởng độ phủ chỉ khi hòa, nên nghiêng về đầu lọc. VOTE vẫn chọn m = 1 vì phiếu thêm không gây lỗi mới trên phần huấn luyện.

## 8. Giới hạn

- **Vòng lặp OSM:** nhãn Data 07, điểm láng giềng, hình học đường và đa giác phường mới đều từ OSM; chỉ đa giác phường cũ là GADM 4.1 (2022, độc lập với nhãn). Độ đúng đo trên Data 07 là độ khớp với nhãn OSM.
- Một cụm (`00004`) chiếm 58% dòng; 10/23 cụm có hình học dùng được; hiệu ứng của mọi hệ nằm ở ≤ 3 cụm, nên CI cụm k = 23 không thể loại 0.
- Ngưỡng khai báo (buffer, dung sai, n_min, ρ_min, d_max, mật độ) chưa được hiệu chuẩn bằng dữ liệu độc lập.
- Luật "một tuyến liên tục" loại 161 dòng; một luật gộp đường đôi có thể cho HN chạy nhiều hơn, nhưng sẽ là một gói khác, khai báo trước.
- Không dùng test Sprint 3. Mọi số ở trên là ngoài fold trên Data 07.
- GADM không được phát hành lại; người tái lập cần tải lại tệp (SHA-256 trong manifest).

## 9. Nguồn

Như research [43](43_research_t2_new_to_old.md): best-fit % kiểu ONS (S6), nội suy số nhà dọc trục đường (Pelias interpolation, Urban Transition Project; S7), độ đầy đủ building OSM (Herfort et al. 2023, Biljecki 2020; S5), selective classification (Geifman & El-Yaniv 2017, SelectiveNet 2019; S8), crosswalk có trọng số (NHGIS, Zoraghein & Leyk 2018; S1, S2).

## 10. Lệnh tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.93_run_t2_geo_combo --layers-only   # chỉ in số điểm và mật độ, không ghi gì
python -m scripts.93_run_t2_geo_combo --out-dir data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1
python -m unittest discover -s tests
```

Cần có `data/interim/osm/geo_reverse_s4_v3/`, `data/interim/osm/geo_reverse_s4_v1/` (đường, building), `data/interim/osm/boundaries_s4_v3/` (đa giác phường mới, điểm phần tử) và `data/raw/gadm/gadm41_VNM.gpkg`. Bộ test (04/11/2026, `~/.venv_dacn`): mốc đầu gói 862 test, 854 PASS / 8 SKIP / 0 FAIL; sau gói 886 test, 878 PASS / 8 SKIP / 0 FAIL (thêm 24 test của `tests/test_t2_geo_combo.py`).
