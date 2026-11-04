# Báo cáo 45 — A13: trục đường cho đường đôi và nhánh rẽ mở thêm 77 dòng cho lớp HN, nhưng không hệ nào đạt tiêu chí cải thiện; HN chưa từng mâu thuẫn với câu trả lời của INDEX+GEOM, nên 24 lỗi im lặng giữ nguyên; HN-OVERRIDE thêm 12 câu trả lời đúng (390 / 24), CI cụm chạm 0

Gói A13 (prompt mở đầu của worktree `Research_new_to_old`, ngày 04/11/2026, hướng 1 trong mục 8 của báo cáo [44](44_t2_geo_combo_results.md)). Run chính thức: `data/processed/evaluation/sprint04/t2_hn_axis_20261104_v2/` (`stage = completed`, 184 giây, RSS 0,45 GiB). Run `..._v1/` giữ nguyên: cùng luật, lưới, fold và seed; chỉ bảng phụ `a13_vs_counterpart.csv` thiếu các dòng của HN-VETO và HN-OVERRIDE do lỗi đặt tên trong hàm `a12_counterpart`. v2 chỉ sửa hàm đó. Mọi bảng khác và `predictions.jsonl` của hai run trùng từng byte (lý do phiên bản ghi trong `run_manifest.json`, mục `version`). Mã: `src/evaluation/t2_hn_axis.py`, `scripts/94_run_t2_hn_axis.py`, `tests/test_t2_hn_axis.py`. Không ghi dữ liệu trung gian mới. Toạ độ và hình học chỉ nằm trong bộ nhớ; `data/processed` chỉ có số đếm, mã phường và `ID_Node`.

## 1. Có cải thiện không

**Không, theo đúng tiêu chí khai báo** (tiêu chí của A12: so với INDEX+GEOM, bộ lọc chính L2, số gộp ngoài fold K = 5, CI cụm k = 23, B = 10.000).

| Hệ (L2, ngoài fold K = 5) | trả lời | đúng | lỗi im lặng | độ phủ | Δ độ phủ so với INDEX+GEOM [CI cụm] | kết luận (A12) |
|---|---|---|---|---|---|---|
| INDEX+GEOM (A8 v3, mốc) | 378 | 354 | 24 | 0,630 | — | — |
| CONSENSUS (A12) | 275 | 267 | 8 | 0,458 | −0,172 [−0,238; −0,017] | INDISTINGUISHABLE |
| CONSENSUS+POINT+HN (A12) | 298 | 290 | 8 | 0,497 | −0,133 [−0,225; 0,089] | INDISTINGUISHABLE |
| **CONSENSUS+POINT+HN-AXIS** | 301 | 293 | 8 | 0,502 | −0,128 [−0,224; 0,106] | INDISTINGUISHABLE |
| VOTE (A12) | 404 | 380 | 24 | 0,673 | +0,043 [0,000; 0,138] | INDISTINGUISHABLE |
| **VOTE-AXIS** | 404 | 380 | 24 | 0,673 | +0,043 [0,000; 0,138] | INDISTINGUISHABLE |
| SCORE (A12) | 290 | 275 | 15 | 0,483 | −0,147 [−0,370; −0,060] | INDISTINGUISHABLE |
| **SCORE-AXIS** | 287 | 273 | 14 | 0,478 | −0,152 [−0,365; −0,006] | INDISTINGUISHABLE |
| **INDEX+GEOM+HN-VETO** (mới) | 378 | 354 | 24 | 0,630 | 0,000 [0,000; 0,000] | NOT_IMPROVED |
| **INDEX+GEOM+HN-OVERRIDE** (mới) | **390** | 366 | **24** | 0,650 | +0,020 [0,000; 0,079] | INDISTINGUISHABLE |
| *Điểm cố định (không chọn ngoài fold)* | | | | | | |
| CONSENSUS+POINT+HN-AXIS-FIXED | 340 | 324 | 16 | 0,567 | | INDISTINGUISHABLE |
| VOTE-AXIS-FIXED (m = 2) | 126 | 124 | 2 | 0,210 | | NOT_IMPROVED |
| INDEX+GEOM+HN-VETO-FIXED / -OVERRIDE-FIXED | 334 / 352 | 309 / 327 | 25 / 25 | | | NOT_IMPROVED |

LOCO 23 cho cùng kết quả, chỉ lệch 1–2 dòng (CONSENSUS+POINT+HN-AXIS 301 / 8; VOTE-AXIS 404 / 24; SCORE-AXIS 289 / 14; HN-VETO 378 / 24; HN-OVERRIDE 390 / 24). Theo tiêu chí của A8 (so với ABSTAIN 260 / 24), VOTE-AXIS, HN-VETO và HN-OVERRIDE đạt IMPROVED như INDEX+GEOM trước đó; điều này không có gì mới so với báo cáo 42.

**Tác dụng riêng của trục** (so từng hệ -AXIS với hệ A12 cùng tên, bảng `a13_vs_counterpart.csv`): CONSENSUS+POINT+HN +3 câu trả lời đúng, 0 lỗi mới (Δ độ phủ CI [0,000; 0,022]); VOTE không đổi dòng nào; SCORE đổi 23 dòng, bớt 1 lỗi và 3 câu trả lời. Không hệ nào phân biệt được với bản A12 của nó.

**Hai luật mới trên INDEX+GEOM.** HN-VETO trùng hoàn toàn với INDEX+GEOM: trên mọi hệ, mọi bộ lọc và mọi tổ hợp tham số trong lưới, **không có vị trí HN nào qua đủ cổng mà nằm ở phường khác với câu trả lời của INDEX+GEOM** (0 lần lý do `HN_VETO` trong `predictions.jsonl`). HN-OVERRIDE chỉ khác INDEX+GEOM ở 12 dòng mà INDEX+GEOM từ chối và HN trả lời, **cả 12 đều đúng** (10 dòng ở cụm `00070`, 2 dòng ở `09169`). Vì phần thêm chỉ nằm ở 2 trên 23 cụm, cận dưới của CI bằng 0, cùng cơ chế với VOTE ở báo cáo 44.

**Trong 24 lỗi im lặng:** không hệ nào sửa đúng dòng nào trong 24 lỗi của A2 hay 24 lỗi của INDEX+GEOM. Bảng `a13_error_sets.csv` cho cùng kết quả như A12: CONSENSUS+POINT+HN-AXIS 0 đúng / 16 từ chối / 8 sai (trên 24 lỗi INDEX+GEOM), VOTE-AXIS 0 / 0 / 24, HN-VETO và HN-OVERRIDE 0 / 0 / 24, SCORE-AXIS 0 / 13 / 11.

**Độ nhạy.** L1: VOTE-AXIS 408 / 25, IMPROVED_COVERAGE, nhưng VOTE của A12 đã có kết quả này (báo cáo 44), nên trục không góp phần nào; HN-OVERRIDE 392 / 25, INDISTINGUISHABLE. L3: SCORE-AXIS 234 / 10, IMPROVED_RISK, như SCORE của A12 (243 / 10); HN-OVERRIDE 395 / 24. Kết luận chính chỉ dựa trên L2.

## 2. Luật trục đường, khai báo trước chấm

A12 chỉ chiếu số nhà khi các way `highway` của đường, sau khi cắt theo phường mới nới 50 m, gộp được thành **một** đường (`shapely.line_merge`); 161/600 dòng dừng ở `NON_LINEAR_STREET`. A13 giữ mọi luật của A12 và chỉ thay bước này (một luật cố định, không có lưới, ghi ở `run_manifest.json` → `axis_rule`):

1. Các mảnh `line_merge` để lại là cạnh của một đồ thị. Nút là đầu mút, gom theo liên kết đơn trong 15 m (khe nhỏ ở nút giao, đầu mút lệch của đường đôi). Mảnh khép kín (vòng xuyến) chỉ được tính vào độ phủ.
2. Trong mỗi thành phần liên thông, trục là đường đi ngắn nhất (theo độ dài) giữa hai nút xa nhau nhất theo đường chim bay. Nhờ vậy đường đôi cho ra một chiều xe chạy, không phải một vòng gấp ngược lại, và nhánh ngắn bị bỏ.
3. Giữ trục dài nhất trong các thành phần, khi ít nhất 90% độ dài đường trong phường nằm trong 40 m quanh trục. Không đạt thì vẫn là `NON_LINEAR_STREET` (`AXIS_LOW_COVER`).

Các bước sau đó (chiếu, cổng n_min, ρ_min, d_max, định vị) là `hn_evidence` của A12, không đổi. Hai luật mới, cùng lưới (12 tổ hợp INDEX+GEOM của A8 × 8 tổ hợp cổng HN của A12 = 96) và cùng cách chọn ngoài fold:

- **HN-VETO:** INDEX+GEOM; rút câu trả lời khi vị trí HN qua cổng nằm ở ứng viên khác. Luật này không bao giờ thêm câu trả lời.
- **HN-OVERRIDE:** INDEX+GEOM; vị trí HN qua cổng và tương thích với hình học đường (luật `_geom_compatible` của A12) thay câu trả lời khác nó, hoặc trả lời dòng đang từ chối.

Hai luật này nhắm thẳng vào 21/24 lỗi là câu trả lời của chỉ mục mà không lớp nào phản đối (báo cáo 44, mục 5.6).

**Số đếm không nhãn, đo trước chấm** (`a13_axis_status.csv`, ghi vào manifest trước khi chấm):

| 161 dòng `NON_LINEAR_STREET` của A12 (L2) | dòng | cặp (phường mới, đường) |
|---|---|---|
| Trục được nhận (`AXIS`) | **77** (32 có vị trí HN, 39 quá ít điểm, 6 vị trí ngoài tuyến) | 16 / 25 (trung vị 3 mảnh, 1 thành phần; độ phủ thấp nhất 0,919) |
| Vẫn không gộp được (`AXIS_LOW_COVER`) | 84 | 9 / 25 (trung vị 5 mảnh, 3 thành phần; độ phủ trung vị 0,678, thấp nhất 0,287) |

Số dòng HN qua mọi cổng (trên 600 dòng): cổng cố định (n_min 3, ρ 0,6, d_max 50 m) **37 → 47**; cổng lỏng nhất (d_max 200 m) 42 → 53. Trục cũng làm tăng các lý do chặn phía sau: quá ít điểm 228 → 267, ngoại suy quá xa 7 → 22, vị trí ngoài tuyến 2 → 8 (`a13_hn_status.csv`).

## 3. Vì sao không cải thiện (số đếm; chỗ suy luận ghi rõ)

**3.1 Nút thắt là điểm có số nhà, không phải hình học đường.** Trong 24 lỗi của INDEX+GEOM, 13 dòng bị chặn ở bước gộp tuyến trong A12. Với trục: 5 dòng nay có trục hợp lệ nhưng **cả 5 có 0 điểm cùng chẵn/lẻ có số nhà** trên đường (`TOO_FEW_POINTS`); 8 dòng vẫn `AXIS_LOW_COVER`. 11 lỗi còn lại bị chặn ở chỗ khác: quá ít điểm 3, phường không dùng được hình học 3, truy vấn không có số nhà 3, vị trí ngoài tuyến 1, ngoại suy quá xa 1. Theo cổng lỏng nhất, 24 lỗi chia thành: `NON_LINEAR_STREET` 8, `TOO_FEW_POINTS` 8, phường không dùng được 3, không có số nhà 3, ngoài tuyến 1, ngoại suy quá xa 1 (`a13_error_analysis.csv`). Khớp với báo cáo 44 (mục 5.1): ở cả 24/24 lỗi, phường cũ đúng không có điểm nào trên đường. Vì vậy HN, vốn nội suy từ chính các điểm đó, chỉ trả lời được ở phường có điểm.

**3.2 Dòng duy nhất trong 24 lỗi có vị trí HN đặt sai phường.** Dòng này có 3 điểm, ρ = −1,0, ngoại suy 544 m (bị cổng d_max chặn). Nếu nới cổng, vị trí rơi vào một ứng viên không phải đáp án, cách đa giác đáp án 164,5 m. Ngoại suy xa theo độ dốc số nhà không đáng tin trên trục dài; điều này nhất quán với giới hạn của nội suy số nhà trong research 43 (S7) (**suy luận** từ một dòng).

**3.3 HN không mâu thuẫn với INDEX+GEOM ở dòng nào.** Ở những dòng HN qua cổng mà INDEX+GEOM đã trả lời, hai lớp luôn chỉ cùng một phường. Hai lớp không độc lập: điểm láng giềng có thẻ phường là nguồn của chỉ mục, và điểm cùng đường là nguồn của HN (**suy luận** về nguyên nhân; số 0 vết `HN_VETO` là đo được). Lợi ích duy nhất là trả lời thêm những dòng chỉ mục để trống: 12 dòng của HN-OVERRIDE, đều ở `00070` và `09169`.

**3.4 Nhánh dài là cấu trúc thật của đường, không phải lỗi vẽ** (**suy luận**, chưa kiểm tay từng đường). 9 cặp `AXIS_LOW_COVER` có trung vị 3 thành phần rời, nghĩa là cùng một tên đường xuất hiện ở các đoạn cách nhau hơn 15 m (ví dụ đường bị cắt bởi quảng trường hay khu dân cư, hoặc ngõ cùng tên). Nối các đoạn này cần một luật khác (nối theo hướng hoặc theo khe lớn hơn) và một gói khai báo mới. Theo mục 3.1, luật đó cũng không chạm được 8 lỗi nếu phường đúng vẫn không có điểm.

## 4. Tái lập và đối chiếu

- Trước mọi việc: preflight A2 và số báo cáo 33/41 (29 kiểm tra), A8 v3 dựng lại và khớp `t2_geo_reverse_20261103_v3` (30 kiểm tra), rồi **A12 dựng lại trong bộ nhớ và khớp `t2_geo_combo_20261104_v1`**: 57 hệ × bộ lọc trong `a12_main.csv` và từng dòng trong 34.200 dòng của `predictions.jsonl` (59 kiểm tra, `a13_reproduction.csv`).
- Các họ A12 không đọc HN (CONSENSUS, CONSENSUS+POINT, kể cả điểm cố định), tính lại trên lớp trục, trùng từng dòng với A12 (kiểm `unchanged:*` trong cùng bảng). Nếu lệch, script dừng trước khi ghi bảng.
- 13 bảng CSV UTF-8-sig; `predictions.jsonl` 25.200 dòng (chỉ các hệ A13, 3 bộ lọc), khóa (hệ, bộ lọc, `ID_Node`) duy nhất. `flags` chỉ ghi cho L2.
- Lần chạy `--layers-only` (không ghi gì) đã in số đếm không nhãn của mục 2 trước lần chạy v1. Luật trục không bị đổi sau khi thấy các số đó.

## 5. Giới hạn

- Như báo cáo 44: nhãn Data 07, điểm láng giềng, đường và đa giác phường mới đều từ OSM; chỉ đa giác phường cũ là GADM 4.1. Một cụm (`00004`) chiếm 58% dòng, và hiệu ứng của mọi hệ chỉ nằm ở 2–3 cụm.
- Ngưỡng trục (15 m, 40 m, 90%) là khai báo của tôi, không hiệu chuẩn bằng dữ liệu độc lập. Không có lưới cho luật này, nên kết quả không phụ thuộc vào việc chọn ngưỡng trên Data 07; đổi lại, chưa biết ngưỡng khác cho kết quả ra sao.
- Có 5 hệ A13 trên bộ lọc chính và không hiệu chỉnh đa so sánh. Vì không hệ nào đạt IMPROVED, điều này không ảnh hưởng kết luận.
- Không dùng test Sprint 3. GADM không được phát hành lại.

## 6. Hướng tiếp theo

Hướng 1 của báo cáo 44 đã đóng với kết quả âm: lớp HN không thể sửa 24 lỗi khi phường đúng không có điểm số nhà nào trên đường. Mọi kết quả trên Data 07 vẫn là độ khớp với nhãn OSM. Hướng 2 (nguồn độc lập với OSM, ví dụ địa chỉ trụ sở TB729 ghi cả địa chỉ cũ lẫn địa chỉ mới) là việc tiếp theo: nó không tăng số trên Data 07, nhưng cho biết độ chính xác khi trả lời đo trên Data 07 có giữ được trên địa chỉ không lấy từ OSM hay không.

## 7. Lệnh tái lập và kiểm thử

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.94_run_t2_hn_axis --layers-only   # tái lập A2, A8, A12; in số đếm không nhãn của trục; không ghi gì
python -m scripts.94_run_t2_hn_axis --out-dir data/processed/evaluation/sprint04/t2_hn_axis_20261104_v2
python -m unittest tests.test_t2_hn_axis -v
```

Cần các thư mục như A12 (`data/interim/osm/geo_reverse_s4_v3/`, `geo_reverse_s4_v1/`, `boundaries_s4_v3/`, `data/raw/gadm/gadm41_VNM.gpkg`) và run A12 `t2_geo_combo_20261104_v1` (kể cả `predictions.jsonl`, bị gitignore). `tests/test_t2_hn_axis.py`: 21 test PASS (trục: khe nhỏ, đường đôi không gấp, nhánh dài, nhánh ngắn, mảnh rời xa, mảnh khép kín, thứ tự mảnh, đảo chiều mảnh; bước gộp giữ nguyên hành vi A12 khi đã là một đường; luật VETO/OVERRIDE trùng INDEX+GEOM khi HN im lặng, VETO không thêm câu trả lời, OVERRIDE tôn trọng hình học; lưới và tên hệ; khôi phục hàm gộp sau khi chạy; từ chối ghi đè; kiểm run đã đóng băng: hash đầu ra, không có cột toạ độ hay chuỗi địa chỉ). Bộ test đầy đủ: xem mục cuối của báo cáo 46.
