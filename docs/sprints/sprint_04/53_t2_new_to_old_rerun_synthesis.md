# 53. Tổng hợp T2 mới → cũ: chạy lại toàn bộ pipeline, dữ liệu dùng, phân tích nguyên nhân kết quả thấp (dữ liệu hay pipeline), hướng cải thiện

**Ngày:** 08/11/2026. **Phạm vi:** chỉ các pipeline của chiều mới → cũ. **Không** gồm T0/T1, chiều cũ → mới, gói P1 đa giác (`scripts/88`, chỉ chấm cũ → mới), và A15 (đang khoá, chờ kiểm đáp án).

**Thư mục chạy lại:** `data/interim/evaluation/rerun_t2_new_to_old_20261108/` (gitignored, kèm log từng bước). Môi trường `~/.venv_dacn`, worktree `Research_new_to_old`, commit `c95303a` cộng các file A16 chưa commit.

## 1. Chạy lại và đối chiếu

| Gói | Báo cáo | Script | Thời gian | So với run đã lưu |
|---|---|---|---|---|
| Baseline T2 (WP1) | [09](09_t2_baseline_results.md) | 66 | 22 s | Phần tra bảng (oracle): **trùng từng dòng**. Tầng "pipeline" (span của mô hình T0 đưa vào T2) **bị chặn** trong worktree (`locked resource hash mismatch`, vì checkpoint T0 bị gitignore). Ở bản lưu, tầng này cho đúng số của oracle ở chiều mới → cũ (DEFAULT-MAIN 46/600), nên không ảnh hưởng kết luận |
| A2 chỉ mục đường + từ chối | [33](33_t2_reverse_results.md) | 86 | 34 s | Trùng hoàn toàn (6/6 file) |
| A7 ngưỡng ngoài fold | [41](41_t2_reverse_v2_results.md) | 91 | 55 s | Trùng hoàn toàn (11/11) |
| A8 v3 hình học + GADM | [42](42_t2_geo_reverse_results.md) | 92 `--gadm` | 72 s | 16/17 trùng; `t2g_gate_summary.csv` chỉ đổi thứ tự hai cột (`rows`, `share`), giá trị giữ nguyên |
| A12 kết hợp lớp | [44](44_t2_geo_combo_results.md) | 93 | 91 s | Trùng hoàn toàn (18/18) |
| A13 trục đường | [45](45_t2_hn_axis_results.md) | 94 | 165 s | Trùng hoàn toàn (14/14) |
| A14 TB729 | [46](46_t2_tb729_external_results.md) | 95 | 87 s | Trùng hoàn toàn (10/10) |
| A14b hậu nghiệm | 46 mục 3b | 97 | 7 s | Trùng hoàn toàn (5/5) |
| A16 chẵn/lẻ + B1 | [52](52_a16_parity_side_results.md) | 101 | 61 s | Trùng hoàn toàn (2/2) |
| A15 ngân hàng | [48](48_a15_bank_external_declaration.md) | 99 | — | **Không chạy lại:** đang khoá; danh sách kiểm mù chỉ được ghi một lần |

So khớp theo nội dung sau khi chuẩn hoá ký tự xuống dòng. Các run cũ được git checkout vào worktree nên có CRLF; lần chạy lại ghi LF. Đây là bẫy vận hành (1) của AGENTS.md mục 9.

**Kết luận:** mọi số mới → cũ trong các báo cáo 09–52 tái lập được.

## 2. Dữ liệu: dùng gì, để làm gì, vì sao

Không có mô hình học máy nào được huấn luyện. Mọi hệ là **luật có vài tham số** (buffer, ngưỡng). Vì vậy "train" ở đây là **chọn tham số**, "test" là **chấm**.

| Bộ | Cỡ | Vai trò | Vì sao chọn | Giới hạn |
|---|---|---|---|---|
| **Data 07** (`07_bidirectional_pairs_verified.csv`) | 600 dòng, 23 phường mới, 49 phường cũ; Hà Nội 441, Bắc Ninh 151, TP.HCM 8; loại B 244, M 356 | **Chọn tham số và chấm nội bộ:** ngoài fold K = 5 theo cụm phường mới, và LOCO 23 (bỏ từng cụm) | Là nguồn duy nhất có **cả địa chỉ cũ lẫn mới của cùng một nhà**, quan sát trực tiếp: phần tử OSM giữ nguyên số nhà và tên đường nhưng đổi thẻ phường sau 01/07/2025 (`Nguon = OSM_Diff`) | Nhãn lấy từ OSM, trùng nguồn với chỉ mục và điểm (vòng lặp OSM). Cụm `00004` chiếm 58%. Chỉ 2 tỉnh chính. Không có A/C. Không có địa chỉ thôn. Mọi dòng đều có ≥ 2 ứng viên (60% có 10 ứng viên, 15% có 14) |
| Bộ lọc rò rỉ L1/L2/L3 | — | Bỏ khỏi chỉ mục và điểm láng giềng chính phần tử đang được chấm (L1: chuỗi; **L2, chính**: cặp số nhà + đường; L3: thêm phần tử OSM diff) | Nếu không bỏ, hệ "tra ra đáp án" từ chính nhà đó | Hình học đường không lọc |
| **TB729** (Thông báo 729/TB-UBND Hà Nội) | 199 dòng, 188 có đáp án, 124 phường mới | **Kiểm tra ngoài một lần** (A14); từ nay chỉ là **tập phát triển** | Đáp án là "địa chỉ cũ" do thành phố ghi, **độc lập với OSM**; người đã kiểm 41/41 dòng được trả lời | Nhỏ (gộp 7 hệ chỉ 41 dòng được trả lời, 6 dòng sai chung); 53% là thôn/xóm; chỉ Hà Nội; quần thể trụ sở khác Data 07 |
| **A15** (phụ lục Techcombank, VIB) | 402 dòng, khoảng 337 qua bộ lọc, nhiều tỉnh | **Kiểm tra ngoài thứ hai**, chấm một lần | Cùng địa điểm, có tên đường, độc lập OSM, cỡ gấp 2 TB729 | Chưa chấm (chờ kiểm 140 dòng); chi nhánh nằm trên trục chính |
| **Lớp bằng chứng** (không phải đáp án) | — | Đầu vào của hệ | Đều là dữ liệu có sẵn trong repo, không cần tải mới | (a) snapshot địa chỉ OSM ≤ 30/06/2025, cho chỉ mục, điểm láng giềng, số nhà; (b) đường `highway` OSM ≤ 30/06/2025; (c) đa giác phường mới P1 (OSM); (d) đa giác phường cũ GADM 4.1 (mốc 2022, độc lập OSM); (e) bảng sáp nhập chuẩn (10.602 cạnh) |

## 3. Kết quả từng báo cáo (Data 07, bộ lọc L2, ngoài fold K = 5, trừ khi ghi khác)

| Báo cáo | Hệ chính | Trả lời / đúng / lỗi im lặng | Độ phủ | Độ chính xác khi trả lời | Kết luận |
|---|---|---|---|---|---|
| 09 Baseline | DEFAULT-MAIN (luôn đoán phường cũ đứng đầu) | 600 / 46 / 554 | 1,00 | 0,077 | Chiều mới → cũ không tra bảng được; cũ → mới 0,965 |
| 09 | DEFAULT-FIRST / STRICT / SINGLE-VERSION | 600/22 · 0 trả lời · 141/52 | — | 0,037 · — · 0,369 | Trần "một đáp án cố định cho mỗi phường mới" = **0,742**, chỉ vì cụm `00004` lấn át |
| 33 A2 | ABSTAIN (chỉ mục tên đường → phường cũ, từ chối khi không chắc) | 260 / 236 / 24 | 0,433 | 0,908 | Lỗi im lặng 554 → 24 nhờ từ chối |
| 41 A7 | Ngưỡng, dải số nhà, margin | 259–291 / … / ≥ 24 | 0,43–0,49 | — | **Âm:** không hệ nào hơn A2 |
| 42 A8 v3 | GEOM (đường ∩ đa giác cũ GADM) | 217 / 212 / 5 | 0,362 | 0,977 | Chính xác nhất, phủ thấp |
| 42 | **INDEX+GEOM** | **378 / 354 / 24** | **0,630** | 0,937 | Mốc tốt nhất về độ phủ; cùng 24 lỗi với A2 |
| 44 A12 | CONSENSUS (lọc LEN-SHARE) / VOTE / SCORE | 275/267/8 · 404/380/24 · 290/275/15 | 0,46 · 0,67 · 0,48 | 0,971 · 0,941 · 0,948 | **Âm:** bớt lỗi chỉ nhờ từ chối; CI cụm chạm 0 |
| 45 A13 | HN-OVERRIDE / VOTE-AXIS | 390/366/24 · 404/380/24 | 0,65 · 0,67 | 0,94 | **Âm:** nút thắt là thiếu điểm số nhà |
| 46 A14 (TB729) | 7 hệ đóng băng | 27–38 trả lời / 2–6 lỗi | 0,14–0,20 | 0,83–0,93 | LEN-SHARE không chuyển giao; đáp án 41/41 đúng |
| 46 A14b | So hai phía | — | — | — | Họ CONSENSUS thấp hơn sát ngưỡng; các hệ khác không phân biệt được |
| 52 A16 | P2 chẵn/lẻ; B1 tên trong chuỗi | Data 07 không đổi; TB729 VOTE-AXIS+B1 51/47/4 | TB729 0,27 | 0,92 | P2 **âm**; B1 +14/14 trên tập phát triển |
| 48 A15 | — | chưa chấm | — | — | Đang khoá |

## 4. Vì sao kết quả thấp: do dữ liệu hay do pipeline

### 4.1 Phân rã Data 07 (INDEX+GEOM, 600 dòng)

| Nhóm | Dòng | Nguyên nhân | Loại |
|---|---|---|---|
| Trả lời đúng | 354 | — | — |
| **Đường đi qua ≥ 2 phường cũ ứng viên** (`GEOM_MULTI_CANDIDATE`) | 161 | Muốn biết nhà ở đoạn nào phải có vị trí cấp nhà; chỉ mục không quyết, hình học không phân định | **Dữ liệu** (thiếu điểm địa chỉ) và **bản chất bài toán** |
| Phường thiếu đa giác cũ (`WARD_INCOMPLETE_OLD_POLYGONS`) | 46 | Khoá 2025 không khớp tên GADM 2022: phường lên từ xã, phường đánh số, sáp nhập 2019–2024 | **Ghép dữ liệu**, sửa được một phần bằng **pipeline**: khớp bỏ loại đơn vị +19/43 ứng viên thiếu (báo cáo 52 mục 4) |
| Không tìm thấy hình học đường (`NO_STREET_GEOMETRY`) | 11 | 4 dòng thẻ OSM ghi sai tên ("Phố Đức Chính"); 3 dòng không có tên đường; 1 dòng viết tắt "P Phùng Hưng" không được mở rộng; 3 dòng tên đúng nhưng không lấy được way | **Dữ liệu** (nhiễu thẻ OSM) + **pipeline** (chuẩn hoá viết tắt) |
| Mâu thuẫn chỉ mục–hình học, ngoài phường | 4 | — | Đúng là nên từ chối |
| **Lỗi im lặng** | **24** | 21 do chỉ mục chọn sai phường; ở cả 24 lỗi, phường đúng không có điểm OSM nào trên đường; 8/24 dựa trên **một** điểm láng giềng | **Dữ liệu** (OSM thưa, một phía đường) + **pipeline** (cho phép quyết định dựa trên 1 điểm; A7 đã thử ngưỡng nhưng không cải thiện) |

**Kết luận cho Data 07:**
- Khoảng **161 + 24 = 185/600 dòng (31%)** bị chặn bởi một thứ duy nhất: **thiếu vị trí cấp nhà** (điểm có số nhà, dải số nhà) ở phía phường đúng.
- Khoảng **57 dòng (10%)** là lỗi ghép hoặc chuẩn hoá dữ liệu mà **pipeline sửa được**.
- Bộ dữ liệu tự nó còn làm số trông tốt hơn thật: nhãn và chỉ mục cùng từ OSM, và một cụm chiếm 58%.

### 4.2 Phân rã TB729 (INDEX+GEOM, 188 dòng có đáp án)

| Nhóm | Dòng | Nguyên nhân | Loại |
|---|---|---|---|
| Trả lời (đúng 29, sai 5) | 34 | — | — |
| **Không có tên đường** (thôn, xóm, tổ, lô) | 100 | Không lớp nào dùng được | **Dữ liệu và kiểu địa chỉ.** B1 (tên xã cũ trong chuỗi) giải 14 dòng |
| Có tên đường nhưng OSM không có hình học | 13 | 1 dòng **lệch vị trí dấu thanh** ("Thuỵ" và "Thụy", OSM có 14 địa chỉ dạng kia); 3 dòng **tỉnh lộ/số đường** ("Tỉnh lộ 422", "đường 413") mà OSM ghi bằng mã tuyến; 9 dòng đường làng chưa có tên trong OSM | **Pipeline 4 dòng** (khớp tên), **dữ liệu 9 dòng** |
| Phường thiếu đa giác cũ | 27 | Như Data 07; GADM 7a không thêm được, vì đây là sáp nhập 2019–2024 hoặc đổi tên | **Dữ liệu** (cần bảng sự kiện hành chính 2019–2024) |
| Đường qua ≥ 2 ứng viên | 21 | Như Data 07 | **Dữ liệu** (vị trí cấp nhà) |
| Phường mới không có đa giác, không phủ kín, không ghi phường | 11 | — | Dữ liệu |
| **Lỗi** | 5 (6 ở hệ có HN) | Ngõ chấm theo phố chính (1); trục chính sát ranh giới, GADM lệch biên (4) | **Pipeline** (lớp ngõ) + **dữ liệu** (biên GADM 2022 lệch hơn 20 m, báo cáo 52 mục 2) |

**Kết luận cho TB729:** độ phủ thấp chủ yếu do **kiểu địa chỉ** (53% không có đường) và **OSM thưa ở ngoại thành** (chỉ mục chỉ có bằng chứng ở 11/188 dòng). Pipeline chỉ giải thích khoảng 4 dòng khớp tên và 1 lỗi ngõ.

### 4.3 Tổng hợp

| Nguồn gốc | Mức đóng góp | Bằng chứng |
|---|---|---|
| **Bản chất bài toán** | Lớn | Mọi dòng Data 07 có ≥ 2 ứng viên; 4,1% khoá mới giải tất định trên cả nước |
| **Thiếu dữ liệu vị trí cấp nhà** (điểm số nhà, dải số nhà) | **Lớn nhất** | 161 từ chối + 24/24 lỗi Data 07; HN, P2, POINT đều chết vì lý do này (báo cáo 44, 45, 52) |
| **Kiểu địa chỉ không có đường** | Lớn ở dữ liệu thật | 100/188 TB729 |
| **OSM thưa và nhiễu thẻ** | Trung bình | Chỉ mục 11/188 TB729; tên sai trong thẻ; điểm chỉ ở một phía đường |
| **Ghép đa giác cũ (GADM 2022 ↔ khoá 2025)** | Trung bình | 46 dòng Data 07, 27 dòng TB729; lệch biên > 20 m |
| **Lỗi pipeline sửa được** | Nhỏ (khoảng 5–10% số dòng) | Khớp bỏ loại đơn vị (+19 ứng viên), dấu thanh trong tên đường, viết tắt "P"/"Tỉnh lộ", lớp ngõ, quyết định dựa trên 1 điểm |
| **Đánh giá** | Làm số khó tin, không làm số thấp | Vòng lặp OSM; 23 cụm; tập ngoài nhỏ; tầng pipeline của baseline bị chặn trong worktree (môi trường) |

**Trả lời câu hỏi "do dữ liệu hay pipeline":** **chủ yếu do dữ liệu.**
- Pipeline đã đi đến giới hạn của bằng chứng có sẵn. Năm gói liền (A7, A12, A13, A16 P2, và CONSENSUS trên TB729) không bớt được lỗi nào ngoài cách từ chối.
- Phần pipeline còn sửa được là nhỏ và cụ thể (mục 5): ước tăng độ phủ khoảng 3–5 điểm phần trăm, **không** sửa được 24 lỗi.

## 5. Cải thiện pipeline (không cần dữ liệu mới)

| # | Việc | Nhắm vào | Quy mô (đo được) |
|---|---|---|---|
| P-1 | Ghép **GADM khớp bỏ loại đơn vị** (duy nhất trong huyện) vào hình học; chạy lại A8 → A13 | Phường thiếu đa giác | +281 khoá trên cả nước; +19/43 ứng viên thiếu ở Data 07 |
| P-2 | **Chuẩn hoá dấu thanh** trong `street_key` (oà/òa, uỵ/ụy), dùng chung luật của A14 | Đường không khớp | ≥ 1 dòng TB729; cần đếm trên Data 07 và A15 |
| P-3 | **Mở rộng viết tắt và mã tuyến:** "P " → "phố", "Tỉnh lộ N" ↔ "ĐT N" (dùng thêm thẻ `ref` của way) | Đường không khớp | 1 dòng Data 07; 3 dòng TB729 |
| P-4 | **B1** tên đơn vị cũ trong chuỗi, cho địa chỉ thôn | Không có đường | +14 dòng TB729 (14/14 đúng, chờ người kiểm) |
| P-5 | **Lớp ngõ** (dùng hình học riêng của ngõ, không lấy phố chính) | Lỗi ngõ | 1 lỗi TB729; cần đếm số dòng ngõ |
| P-6 | Không cho chỉ mục quyết định khi chỉ có **1 điểm** mà hình học đường chạm ≥ 2 ứng viên | Lỗi im lặng | Tối đa 8/24 lỗi; A7 cho thấy ngưỡng thuần không giúp, nên chỉ thử khi có kèm điều kiện hình học (SUY LUẬN) |
| P-7 | Chạy lại tầng "pipeline" của baseline trong `D:\DACN` (có checkpoint) | Môi trường | Không đổi số mới → cũ |

## 6. Cải thiện dữ liệu (theo thứ tự lợi ích trên chi phí)

| # | Dữ liệu | Giải quyết | Cần | Ghi chú |
|---|---|---|---|---|
| D-1 | **Điểm địa chỉ có số nhà độc lập với OSM** (Overture `places` có trường địa chỉ; nếu có thể, dữ liệu địa chỉ chính thức của địa phương) | 161 dòng đường qua ≥ 2 ứng viên + 24 lỗi; mở lại nội suy số nhà và chẵn/lẻ | Phép tải; với dữ liệu chính thức thì cần xin nguồn | Cải thiện duy nhất có thể **sửa** lỗi thay vì chỉ từ chối |
| D-2 | **Bảng sự kiện hành chính 2019–2024** (nghị quyết UBTVQH sáp nhập cấp xã) để dựng đa giác cũ bằng hợp đa giác GADM | Phường thiếu đa giác (46 dòng Data 07, 27 dòng TB729) | Phép mở văn bản; lập bảng nhỏ có người kiểm | Không cần tải dữ liệu lớn |
| D-3 | **Danh mục thôn → xã cũ** (nghị quyết HĐND, mốc ≤ 30/06/2025) và điểm `place=hamlet` của OSM | 53% địa chỉ TB729 | Phép tải phụ lục; OSM đã có | Bổ sung cho B1 |
| D-4 | **Bộ đánh giá ngoài lớn hơn, độc lập OSM, nhiều tỉnh, có cả thôn:** chấm A15; thêm thông báo trụ sở xã tỉnh khác (E-Gov2) và ngân hàng khác (E-Bank2) | Đánh giá (vòng lặp OSM, ít cụm) | Kiểm 140 dòng A15; phép mở nguồn mới | Mục tiêu ≥ 150 câu trả lời mỗi hệ, ≥ 50 cụm |
| D-5 | **Cân bằng lại Data 07** khi báo cáo: báo theo cụm (macro) cạnh vi mô; hoặc bổ sung cặp OSM diff ở tỉnh khác khi có snapshot OSM mới | Cụm `00004` chiếm 58% | Chạy lại `01_extract_osm` với file OSM mới (nếu có) | Không đổi được vòng lặp OSM |
| D-6 | **Building vệ tinh** | Chỉ để báo mức tin (best-fit %) | Phép tải | Không sửa lỗi (báo cáo 51, 52) |

## 7. Kết luận

1. Mọi số T2 mới → cũ trong các báo cáo 09–52 **tái lập được**. Riêng tầng pipeline của baseline cần chạy lại ở checkout chính; tầng này không đổi số mới → cũ.
2. Kết quả thấp (độ phủ 0,43–0,67 trên Data 07, 0,14–0,27 trên TB729) **chủ yếu do dữ liệu**: thiếu vị trí cấp nhà, nhiều địa chỉ không có đường, OSM thưa, đa giác cũ lệch mốc. Thêm vào đó là bản chất bài toán: mỗi phường mới có nhiều phường cũ.
3. Pipeline còn sửa được khoảng 5–10% số dòng bằng P-1 đến P-5. Các việc này nên gộp thành một gói A17 không cần tải. Chúng **không** sửa được 24 lỗi im lặng.
4. Muốn tăng thật sự cần **D-1 (điểm địa chỉ độc lập)** và **D-2/D-3 (bảng sự kiện hành chính, danh mục thôn)**, cùng **D-4 (bộ đánh giá ngoài lớn hơn)** để chứng minh kết quả.
