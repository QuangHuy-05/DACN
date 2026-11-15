# 56. Gói A18: ưu tiên độ phủ cho T2 mới → cũ (H3 đổi mục tiêu chọn, H4 trả lời dạng tập, H2 đa giác phường mới bằng phép hợp)

**Ngày:** 09/11/2026. **Kế hoạch:** báo cáo [55](55_research_t2_coverage_priority.md), hướng 1 + 2 + 4 (chủ dự án duyệt 09/11; không tải dữ liệu).
**Mã:** `src/evaluation/t2_a18_coverage.py`, `scripts/103_run_t2_a18_coverage.py`, `tests/test_t2_a18_coverage.py` (8 test).
**Run:** `data/processed/evaluation/sprint04/t2_a18_coverage_20261109_v1/` (`DEV_EXPERIMENT`, chỉ số đếm). Kết quả theo dòng ở `data/interim/evaluation/a18_coverage_20261109/` (gitignored).

**Nền và dữ liệu:**
- **Nền:** hệ A17 (khôi phục GADM bỏ loại đơn vị + chuẩn hoá tên đường; B1 cho dòng thôn).
- **Data 07:** ngoài fold K = 5, chọn theo mục tiêu của từng cấu hình.
- **TB729 và A15 đều là tập phát triển** (A15 đã dùng ở báo cáo 49). Mọi số trên hai bộ này là chẩn đoán, **không phải kiểm tra ngoài**.
- **Đáp án:** người đã kiểm toàn bộ dòng được trả lời ở báo cáo 46, 49, 54. Các dòng mới do A18 trả lời thêm (tối đa 8 dòng đơn trên A15) chưa được kiểm riêng, nhưng bản chép của cùng nguồn đã đúng 152/152.

## 1. Các cấu hình

| Cấu hình | H3: mục tiêu chọn tham số | H2: hợp đa giác phường mới |
|---|---|---|
| `ref` | Như A14/A17: ít lỗi nhất với độ phủ ≥ 0,40 | Không |
| `h3r10` | **Nhiều câu trả lời nhất với tỷ lệ lỗi trong câu trả lời ≤ 10%** (trên phần huấn luyện) | Không |
| `h3r05` | Như trên, với tỷ lệ lỗi ≤ 5% (độ nhạy) | Không |
| `h2` | Như `ref` | Có |
| `full` | Như `h3r10` | Có |

- **H4 (trả lời dạng tập)** tính ở mọi cấu hình và **không bao giờ tính là câu trả lời đơn**. Khi hệ từ chối, tập gồm các phường cũ mà đường thật sự chạm tới: chiều dài ≥ 30 m trong đa giác cũ nới 50 m (điểm cố định của A8). Chỉ trả tập khi có 2–3 phần tử.
- **H2:** phường mới chưa có đa giác P1 dùng được thì lấy hợp đa giác các phường cũ, **chỉ khi** mọi cạnh vào phường mới là "Hợp nhất toàn bộ", mỗi phường cũ chỉ đi vào phường mới này, và mọi phường cũ đều có đa giác.

**Kiểm tái lập:** cấu hình `ref` cho đúng số của báo cáo 49 (A15: INDEX+GEOM 86/76/10, VOTE-AXIS+B1 111/101/10) và báo cáo 54 (TB729: VOTE-AXIS+B1 54/49/5; Data 07: INDEX+GEOM 392/368/24).

## 2. Kết quả

Ký hiệu: **đơn** = trả lời / đúng / lỗi. **Tập** = số dòng có câu trả lời dạng tập / số tập chứa đáp án. **Độ phủ thông tin** = (đơn + tập) / số dòng.

### Data 07 (600 dòng, ngoài fold)

| Hệ | `ref`: đơn | `h3r10`: đơn | Δ đúng / Δ lỗi (số cụm đổi; p đảo dấu) | Độ phủ đơn | Tập (`h3r10`) | Độ phủ thông tin |
|---|---|---|---|---|---|---|
| VOTE-AXIS | 276 / 261 / 15 | **439 / 413 / 26** | +152 / +11 (**chỉ cụm `00004`**; p = 1,0) | 0,46 → **0,73** | 119 / 119 | 0,93 |
| CONSENSUS | 274 / 268 / 6 | **364 / 351 / 13** | +83 / +7 (8 cụm; **p = 0,008**) | 0,46 → 0,61 | 188 / 188 | 0,92 |
| GEOM | 229 / 226 / 3 | 257 / 252 / 5 | +26 / +2 (chỉ `00004`) | 0,38 → 0,43 | 269 / 269 | 0,88 |
| INDEX+GEOM | 392 / 368 / 24 | 370 / 346 / 24 | −22 / 0 | 0,65 → 0,62 | 173 / 173 | 0,91 |
| HN-OVERRIDE | 416 / 390 / 26 | 394 / 368 / 26 | −22 / 0 | 0,69 → 0,66 | 150 / 150 | 0,91 |

- **`h3r05`** quá chặt với VOTE-AXIS: còn 185 câu trả lời, độ phủ 0,31. CONSENSUS và GEOM giống `h3r10`.
- **`h2`** không đổi Data 07: cả 23 phường mới của Data 07 đã có đa giác P1.

### A15 (331 dòng, tập phát triển)

| Hệ | `ref`: đơn · tập | `h3r10` | `h2` | `full` | Độ phủ thông tin (`ref` → `full`) |
|---|---|---|---|---|---|
| **VOTE-AXIS+B1** | 111/101/10 · 39/39 | không đổi đơn · 39/39 | không đổi đơn · 48/47 | 111/101/10 · **48/47** | **0,453 → 0,480** |
| INDEX+GEOM+B1 | 96/85/11 · 52/52 | 98/87/11 · 50/50 | 96/85/11 · 61/60 | 98/87/11 · 59/58 | 0,447 → 0,474 |
| CONSENSUS | 76/72/4 · 58/58 | **80/76/4** · 54/54 | 76/72/4 · 67/66 | 80/76/4 · 63/62 | 0,405 → 0,432 |
| GEOM | 40/40/0 · 58/58 | 44/44/0 · 54/54 | 40/40/0 · 67/66 | **48/48/0** · 59/58 | 0,296 → 0,323 |

Độ phủ đơn của VOTE-AXIS+B1 là 0,335; tính cả tập thì độ phủ thông tin lên 0,453 (`ref`) và 0,480 (`full`).

### TB729 (188 dòng, tập phát triển)

| Hệ | `ref`: đơn · tập | `full` | Độ phủ thông tin |
|---|---|---|---|
| VOTE-AXIS+B1 | 54/49/5 · 12/12 | không đổi | 0,287 (đơn) → **0,351** |
| INDEX+GEOM+B1 | 50/45/5 · 14/14 | 49/45/4 · 14/14 | 0,340 → 0,335 |
| CONSENSUS | 32/27/5 · 18/18 | **35/31/4** · 14/14 | 0,266 → 0,261 |

### H2: số phường mới được dựng đa giác bằng phép hợp (đếm không nhãn)

| | Thử | Dựng được và đạt chất lượng | Không dựng vì không phải "nhập toàn bộ" | Không dựng vì thiếu đa giác cũ |
|---|---|---|---|---|
| A15 | 24 | **11** | 10 | 3 |
| TB729 | 6 | **2** | 3 | 1 |

## 3. Đọc kết quả

1. **H4, trả lời dạng tập, mang lại phần lớn độ phủ.**
   - Trên A15, độ phủ thông tin của VOTE-AXIS+B1 lên 0,45–0,48 so với 0,335.
   - Tập chứa đáp án ở **47/48 đến 39/39** dòng. Trên Data 07 và TB729, tập luôn chứa đáp án (119/119, 12/12).
   - Kích thước tập trung bình **2,4–2,7**, so với 4–14 ứng viên ban đầu.
   - Tập gần như luôn đúng vì nhà nằm trên chính con đường đó, nên phường cũ đúng luôn là một phường mà đường chạm tới. Dải 50 m thêm biên an toàn cho lệch GADM.
   - Đây là cách tăng độ phủ **không thêm lỗi câu trả lời đơn**, phù hợp với quyết định 13 (`AMBIGUOUS` kèm danh sách): chỉ thu hẹp danh sách đó.
2. **H3, đổi mục tiêu chọn tham số, tăng mạnh trên Data 07 nhưng không chuyển giao rõ.**
   - Trên Data 07, VOTE-AXIS lên độ phủ 0,73 (rủi ro 5,9%). Nhưng toàn bộ mức tăng nằm ở cụm `00004`.
   - Mức tăng của CONSENSUS (+83 đúng, +7 lỗi) trải trên 8 cụm, p = 0,008. Đây là kết quả vững nhất của H3.
   - Trên A15 và TB729, H3 chỉ thêm 2–4 câu đúng cho CONSENSUS, GEOM và INDEX+GEOM, không thêm lỗi. **Tham số đóng băng của VOTE-AXIS không đổi** (đã là m = 1), nên VOTE-AXIS trên dữ liệu ngoài không đổi.
   - Mức tăng của VOTE-AXIS trên Data 07 là do một số fold ở `ref` chọn m = 2. Đó là biến động của bước chọn tham số, không phải luật mới.
   - **r = 5% quá chặt** cho VOTE-AXIS. **r = 10% là điểm vận hành hợp lý.**
3. **H2 có tác dụng nhỏ và chủ yếu đi vào câu trả lời dạng tập.**
   - Dựng được 11 phường mới trên A15. Riêng H2 không thêm câu trả lời đơn nào; nó thêm 9 dòng có tập (1 tập không chứa đáp án).
   - Kết hợp với H3 (`full`), GEOM trên A15 lên 48/48 (+8 đúng, 0 lỗi; p = 0,055).
   - Nhiều phường thiếu đa giác không phải loại "nhập toàn bộ", nên phép hợp không áp dụng được. Hướng H1 (nghị quyết 2023–2025) vẫn cần.

## 4. Hệ đề xuất theo ưu tiên độ phủ

| Mục tiêu | Hệ | Data 07 | A15 (phát triển) | TB729 (phát triển) |
|---|---|---|---|---|
| **Độ phủ thông tin cao nhất, không thêm lỗi đơn** | **VOTE-AXIS+B1, `full` + trả lời dạng tập** | đơn 439/413/26 (độ phủ 0,73); tập 119/119; thông tin 0,93 | đơn 111/101/10; tập 48/47; thông tin 0,48; tỷ lệ đúng (đơn + tập) 0,93 | đơn 54/49/5; tập 12/12; thông tin 0,35 |
| Ít lỗi, độ phủ khá | CONSENSUS, `full` + trả lời dạng tập | 364/351/13; thông tin 0,92 | 80/76/4; tập 63/62; thông tin 0,43 | 35/31/4; thông tin 0,26 |
| Gần như không lỗi | GEOM, `full` + trả lời dạng tập | 257/252/5 | 48/48/0; thông tin 0,32 | 30/28/2 |

**Cách trình bày cho người dùng:**
- Một phường cũ khi chắc.
- Danh sách 2–3 phường cũ ("địa chỉ thuộc một trong các phường cũ …") khi đường đi qua nhiều phường.
- `AMBIGUOUS` kèm toàn bộ ứng viên khi không có bằng chứng.

## 5. Giới hạn

- **Không có kiểm tra ngoài sạch.** A15 và TB729 đều đã được dùng. Muốn kết luận cho A18 cần tập ngoài mới (báo cáo 55, mục 4); thước đo "độ phủ thông tin" và "tỷ lệ tập chứa đáp án" phải được khai báo trước khi chấm.
- **Phần lớn mức tăng của H3 trên Data 07 nằm ở một cụm**, nên không nói được về khả năng tổng quát.
- **Tập gần như luôn đúng, một phần vì dải 50 m rộng.** Chưa đo độ nhạy theo dải (25 m, 100 m).
- Tối đa 8 câu trả lời đơn mới trên A15 chưa được người kiểm riêng.

## 6. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
for c in ref h3r10 h3r05 h2 full; do for d in tb729 bank; do
  python -m scripts.103_run_t2_a18_coverage --config $c --dataset $d; done; done
python -m scripts.103_run_t2_a18_coverage --summarise --out-dir data/processed/evaluation/sprint04/t2_a18_coverage_20261109_v1
python -m unittest tests.test_t2_a18_coverage -v
```

Cần các thư mục của A17 (`scripts/102 --prepare`) và các bản chép/kết quả kiểm của TB729 và A15 trong `data/interim`.
