# 58. Gói A19: chấm hệ A18 một lần trên bộ kiểm tra ngoài thứ ba (phụ lục VietinBank và Sacombank)

**Ngày chấm:** 09/11/2026, một lần, theo khai báo [57](57_a19_bank2_external_declaration.md) (Sửa đổi 1 và ghi chú thực hiện ở mục 6).

**Run:** `data/processed/evaluation/sprint04/t2_a19_bank2_external_20261109_v1/` (782 giây, mã thoát 0).

**Mã:** `scripts/104_run_t2_a19_bank2_external.py`, phiên bản v1.1. Bản v1.1 chỉ sửa hàm tính tỷ lệ trước lần chấm đầu (tài liệu 57, mục 6).

**Nơi lưu dữ liệu:** bản chép và địa chỉ chỉ nằm trong `data/interim/` và `data/raw/` (gitignored). `data/processed` chỉ chứa số đếm, mã phường và `row_id`.

## 1. Dữ liệu chấm

**Ai thực hiện giai đoạn nào:**
- Giai đoạn 1–3 do một phiên agent khác (Antigravity) thực hiện, gồm:
  - chép trang Sacombank 49, 51, 53;
  - Sửa đổi 1;
  - `--prepare-candidates`, `--answers-only`;
  - gói kiểm mù.
- Trước khi chấm, phiên chấm đã kiểm các bước đó:
  - mã băm của bản chép, `candidates.csv` và `check_rows.csv` khớp `extraction_report.json` và `label_free_counts.json`;
  - mã băm của các module đã khai báo không đổi;
  - đọc lại ảnh trang S49 và S51: bản chép khớp từng dòng.

**Nguồn:**
- 612 dòng thô, chép bằng đọc ảnh từ 50 trang rút ngẫu nhiên: VietinBank 355 dòng (24 trang), Sacombank 257 dòng (26 trang).
- Đã đủ ngưỡng ≥ 600 nên không rút thêm trang.

**Lọc theo luật của A15:**
- Đáp án giải được 568 dòng. Bị loại:
  - 36 dòng có phường cũ không có trong bảng;
  - 6 dòng không ghi phường;
  - 1 dòng mơ hồ;
  - 1 dòng không tách được.
- Bỏ 31 dòng đổi số nhà hoặc tên đường (`ADDRESS_CHANGED`).
- Bỏ 1 dòng trùng địa điểm.
- Không dòng nào trùng với A15 hoặc TB729.

**Bộ chính:** 536 dòng ở 365 phường mới (cụm).
- Theo nguồn: VietinBank 323, Sacombank 213.
- Theo tỉnh: TP.HCM 99, Hà Nội 87, Hải Phòng 41; còn lại rải ở các tỉnh khác.
- Bộ chính lớn gấp 1,6 lần A15 (331 dòng / 194 cụm).

**Kiểm mù đáp án:** 266 dòng, **266/266 ĐÚNG**.
- Danh sách kiểm gồm mọi dòng có câu trả lời đơn hoặc tập của bốn hệ khai báo, ở cả cấu hình `full` lẫn `ref`, cộng 20 dòng ngẫu nhiên.
- Các hệ phụ (ABSTAIN, VOTE-AXIS không B1, HN-OVERRIDE, …) có thể trả lời vài dòng ngoài danh sách. Các dòng này chưa được kiểm riêng, nhưng bản chép đã đúng 266/266.

## 2. Tiêu chí khai báo (hệ chính VOTE-AXIS+B1, cấu hình `full`, L2-TB)

| Mã | Đạt khi | Kết quả | Kết luận |
|---|---|---|---|
| H-A19-1 | Cận dưới CI cụm của độ chính xác khi trả lời đơn ≥ 0,80 | 138 / 127 / 11: **0,920 [0,865; 0,965]** | **ĐẠT** |
| H-A19-2 | Tỷ lệ tập chứa đáp án ≥ 0,95 và cận dưới CI ≥ 0,90 | **77/77 = 1,000** [1,000; 1,000] | **ĐẠT** (xem lưu ý bên dưới) |
| H-A19-3 | Độ phủ thông tin ≥ 0,45 | (138 + 77) / 536 = **0,401** | **KHÔNG ĐẠT** |
| H-A19-4 | Data 07 − A19 (bootstrap cụm hai mẫu) | Data 07 0,941; Δ **+0,021 [−0,048; 0,077]** | `NOT_DISTINGUISHABLE`, **`UNDERPOWERED`** (138 < 150) |

**Lưu ý về H-A19-2:** khi mọi tập đều trúng, bootstrap cụm luôn cho 1,000 nên CI suy biến. Cận dưới Clopper–Pearson hai phía 95% của 77/77 là 0,953 (tính tay, SUY LUẬN, không có trong run). Con số này vẫn trên ngưỡng 0,90, nên kết luận ĐẠT không đổi.

**Lưu ý về H-A19-4:** lúc chạy hệ chưa đọc đáp án, VOTE-AXIS+B1 trả lời 160 dòng trên cả 612 dòng thô. Sau bộ lọc chỉ còn 138 dòng trong bộ chính, dưới ngưỡng 150, nên bị gắn `UNDERPOWERED` đúng như luật khai báo.

## 3. Mọi hệ (cấu hình `full`, L2-TB, bộ chính 536 dòng)

| Hệ | Đơn: trả lời / đúng / lỗi | Độ chính xác [CI cụm] | Tập: số dòng / chứa đáp án (cỡ TB) | Độ phủ thông tin | Data 07 − A19 [CI] |
|---|---|---|---|---|---|
| DEFAULT-MAIN | 536 / 260 / 276 | 0,485 | — | 1,000 | — |
| ABSTAIN (A2) | 41 / 35 / 6 | 0,854 [0,727; 0,955] | 106 / 106 (2,30) | 0,274 | +0,054 [−0,070; 0,184] |
| **GEOM** | 82 / 79 / 3 | **0,963** [0,917; 1,000] | 83 / 83 (2,39) | 0,308 | +0,017 [−0,022; 0,069] |
| INDEX+GEOM | 115 / 108 / 7 | 0,939 [0,891; 0,980] | 82 / 82 (2,35) | 0,368 | −0,004 [−0,071; 0,049] |
| **CONSENSUS** | 111 / 105 / 6 | **0,946** [0,899; 0,983] | 86 / 86 (2,37) | 0,368 | +0,018 [−0,026; 0,067] |
| CONSENSUS+POINT+HN-AXIS | 133 / 126 / 7 | 0,947 [0,906; 0,983] | 72 / 72 (2,32) | 0,383 | +0,008 [−0,057; 0,051] |
| VOTE-AXIS | 126 / 120 / 6 | 0,952 [0,911; 0,985] | 77 / 77 (2,34) | 0,379 | −0,012 [−0,074; 0,032] |
| HN-OVERRIDE | 123 / 116 / 7 | 0,943 [0,898; 0,981] | 78 / 78 (2,35) | 0,375 | −0,009 [−0,073; 0,039] |
| INDEX+GEOM+B1 | 127 / 115 / 12 | 0,906 [0,846; 0,957] | 82 / 82 (2,35) | 0,390 | +0,030 [−0,043; 0,093] |
| **VOTE-AXIS+B1 (chính)** | **138 / 127 / 11** | 0,920 [0,865; 0,965] | **77 / 77** (2,34) | **0,401** | +0,021 [−0,048; 0,077] |

Mọi hệ đều `NOT_DISTINGUISHABLE` so với Data 07 và đều `UNDERPOWERED`. L1-TB cho gần như cùng số, ví dụ VOTE-AXIS+B1 139 / 128 / 11.

**Cấu hình `full` so với `ref` (chỉ mô tả, cùng bộ chính):**

| Hệ | `ref` | `full` | Khác biệt |
|---|---|---|---|
| VOTE-AXIS+B1 | 128 / 117 / 11 · tập 66 · thông tin 0,362 | 138 / 127 / 11 · tập 77 · thông tin 0,401 | +10 đúng, **0 lỗi thêm**; +11 tập (đều trúng) |
| CONSENSUS | 95 / 90 / 5 · tập 79 | 111 / 105 / 6 · tập 86 | +15 đúng, +1 lỗi |
| GEOM | 66 / 65 / 1 · tập 77 | 82 / 79 / 3 · tập 83 | +14 đúng, +2 lỗi |

## 4. Đọc thêm

1. **Trả lời dạng tập chuyển giao trọn vẹn.**
   - Cả 10 hệ, ở cả hai cấu hình, mọi tập đều chứa đáp án; riêng hệ chính là 77/77.
   - Kích thước tập trung bình 2,3–2,4.
   - Cộng với A15 (47/48) và Data 07 (119/119), đây là kết quả vững nhất của A18.
2. **Độ phủ thông tin không đạt (0,401 so với 0,480 trên A15).**
   - Độ phủ đơn của hệ chính chỉ 0,257, thấp hơn A15 (0,335).
   - Hải Phòng chỉ 0,29; TP.HCM đạt 0,55; Hà Nội 0,47.
   - Bộ này trải rộng hơn A15 (365 cụm so với 194, nhiều tỉnh ngoài TP.HCM), nơi OSM thưa và GADM thiếu đa giác (SUY LUẬN từ bảng theo tỉnh).
3. **B1 không chuyển giao: 5 trong 11 lỗi của hệ chính đến từ B1.**
   - So với VOTE-AXIS không B1 (126 / 120 / 6), B1 thêm 12 câu trả lời: **7 đúng, 5 sai**.
   - Trước đó B1 đúng 14/14 trên TB729 và 9/10 trên A15.
   - **Cơ chế lỗi** (soi hậu nghiệm 14 câu B1 trên 612 dòng thô: 7 đúng, 5 sai, 2 dòng không chấm được vì đáp án không tách được): tên được khớp là **tên thương hiệu của khu đô thị, khu công nghiệp hay dự án**, không phải tên thôn/khu phố. Ví dụ: "Khu đô thị mới Nghĩa Đô", "khu đô thị ven sông Lạch Tray", "KCN Tân Tạo", "Khu đô thị An Cựu City", "Xuân Phương Garden". Các dự án này mang tên một phường cũ nhưng nằm ở phường bên cạnh.
   - Trên TB729, phần đầu địa chỉ là "thôn X", nên tên thôn trùng tên xã cũ là bằng chứng tốt. Trên chi nhánh ngân hàng thì không.
   - **Hướng sửa** (chưa thử, cần tập ngoài mới để chấm): không dùng B1 khi tên nằm sau "khu đô thị", "KĐT", "KCN", "khu công nghiệp", "tòa nhà", "plaza", "city", "garden".
4. **Không kể B1, lỗi đơn rất thấp.**
   - VOTE-AXIS 6 lỗi / 126 câu, CONSENSUS 6 / 111, GEOM 3 / 82.
   - Độ chính xác khi trả lời 0,94–0,96, ngang Data 07 và A15.
   - **Không có dấu hiệu độ chính xác giảm khi ra khỏi OSM.** Kết luận giống báo cáo 49, nay trên bộ lớn hơn.
5. **DEFAULT-MAIN đúng 0,485.** TB729 và A15 đều 0,351, Data 07 0,077. Ở cả ba bộ ngoài, địa chỉ thật rơi vào phường cũ "chính" thường hơn nhiều so với Data 07 (báo cáo 49, mục 2.3).
   - Theo nguồn: VietinBank 0,471, Sacombank 0,507.
   - Theo tỉnh: Hà Nội 0,345, Hải Phòng 0,293.
6. **H3 (mục tiêu chọn rủi ro ≤ 10%) lần đầu có tác dụng rõ trên dữ liệu ngoài.**
   - Hệ chính thêm 10 câu đúng, không thêm lỗi; CONSENSUS và GEOM thêm 14–15 câu đúng cho 1–2 lỗi.
   - Trên A15 và TB729, H3 chỉ thêm 2–4 câu đúng (báo cáo 56).
   - Đây là so sánh mô tả, không có kiểm định ghép cặp khai báo trước.
7. **Theo nguồn, hệ chính gần như bằng nhau:** VietinBank 77 / 71 / 6 (0,922), Sacombank 61 / 56 / 5 (0,918).

## 5. Kết luận

1. **A19 là kiểm tra ngoài sạch, lớn nhất hiện có** (536 dòng, 365 cụm, đáp án người kiểm 266/266). Hệ A18 được chấm đúng một lần với tham số đóng băng từ Data 07.
2. **Hai tiêu chí đạt, một không đạt, một không đủ mẫu.**
   - Độ chính xác khi trả lời đơn đạt (0,920, cận dưới 0,865).
   - Trả lời dạng tập đạt (77/77).
   - Độ phủ thông tin **không đạt** (0,401 < 0,45).
   - So với Data 07: không phân biệt được, thiếu mẫu (138 < 150).
3. **Đóng góp đáng tin của A18 là trả lời dạng tập.** Trên ba bộ (Data 07, A15, A19), tập 2–3 phường gần như luôn chứa đáp án. Khi hệ không chắc, đây là cách trả lời có ích hơn từ chối.
4. **B1 không tổng quát:** đúng trên địa chỉ thôn (TB729), sai trên tên dự án và khu đô thị (A19). Muốn giữ B1 thì phải thêm luật loại tên dự án và chấm lại trên tập ngoài mới.
5. **Hệ đề xuất cho chương kết quả:**
   - **Ưu tiên an toàn:** CONSENSUS hoặc VOTE-AXIS **không B1**, cấu hình `full`, kèm trả lời dạng tập. Trên A19: VOTE-AXIS 126 / 120 / 6 (0,952), tập 77/77, độ phủ thông tin 0,379.
   - **Ưu tiên độ phủ:** VOTE-AXIS+B1. Đổi lại thêm 5 lỗi trên A19 cho +0,022 độ phủ thông tin.
6. **A19 nay đã được dùng.** Theo tài liệu 57, mục 7, nó trở thành tập phát triển. Mọi hệ mới, kể cả B1 có luật loại tên dự án, cần một tập kiểm tra ngoài khác.

## 6. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.104_run_t2_a19_bank2_external --out-dir data/processed/evaluation/sprint04/t2_a19_bank2_external_20261109_v1
```

**Điều kiện:**
- Cần `data/interim/annotation/sprint04/bank2_branches_s4_v1/` với `candidates.csv`, `check_rows.csv` và `bank2_gold_check_result.csv`.
- Cần các thư mục do `scripts/102 --prepare` và A18 dựng.
- Script từ chối ghi đè thư mục kết quả đã có.
