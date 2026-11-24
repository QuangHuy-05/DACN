# 36. Kết quả so sánh ba chế độ vận hành T2 mới → cũ

**Ngày:** 24/11/2026. **Khai báo:** [35](35_modes_declaration.md) (luật chọn cố định trước khi tính). **Mã:** `scripts/135_compare_modes.py`, `src/evaluation/s5_modes.py`, `tests/test_s5_modes.py`. **Số đếm:** `data/processed/evaluation/sprint05/modes_20261124_v1/modes_counts.json` (SHA-256 `7400130f…92c6c`, trong file `.sha256`). Dữ liệu dòng chỉ ở `data/interim/sprint05/` (gitignored).

## 1. Kết luận

- Luật chọn của mục 3 chọn **M3 (độ phủ cao)**. Cả ba chế độ đều đủ điều kiện nên chọn theo độ phủ gộp cao nhất: M3 0,668, M2 0,633, M1 0,601.
- M3 đạt cả ba điều kiện nhưng sát ngưỡng. Độ chính xác câu đơn gộp 0,903, nguồn thấp nhất 0,896 (C1). Cận dưới khoảng dự báo 0,891 so với ngưỡng 0,85.
- Cái giá của M3: V-RAG thêm 88 câu đơn với 69 đúng (0,784) và 19 sai. Tiện ích ròng U giảm từ 134 (M2) xuống 32 (M3). M1 có U cao nhất (142). Lớp V-RAG đã `NEGATIVE` ở [32](32_llm1_results.md); so sánh này không đổi kết luận đó.
- Bằng chứng phát triển: cả năm nguồn đã dùng để phát triển hệ.

## 2. Cách ghép và kiểm tra

- Nguồn đóng băng (SHA khớp manifest): S1 `v6` `8ff7a859…`; CV1 `56fc91f1…` (nền CV1 trùng S1 `v6` ở cả 2.476 dòng); metrics CV1 `225b1573…`; quyết định LLM1 `e59cedc1…`.
- M1 = nền → H2. M2 = nền → H1 → H2 (chính là câu trả lời CV1). M3 = M2 → V-RAG.
- M1 chỉ giữ H2 trên dòng mà H1 không cấp tên đường. Dòng H1 đã thử rồi mới dùng H2 thì H2 dựa trên đường do H1 tách; M1 không có H1 nên bỏ các dòng đó.
- V-RAG chỉ điền dòng M2 còn trống. Trong 5 nguồn V-RAG trả 112 câu đơn; 88 còn trống sau M2 nên được dùng, 24 dòng đã được H1/H2 điền trước nên giữ câu cũ.
- Kiểm trong mã: không dòng nào có thông tin ở nền bị đổi ở bất kỳ chế độ; M2 trùng `metrics.json` của CV1 theo từng nguồn (độ phủ, số câu đơn, số đúng); V-RAG không trả lời dòng đã có thông tin ở nền; S3 không vào so sánh.
- CI: bootstrap cụm theo (nguồn, mã phường mới), B = 10.000, seed 20261014 (`src/evaluation/stats.py`). Meta: DerSimonian–Laird + Hartung–Knapp trên logit (`s5_meta.py`), khoảng dự báo t(k−2), k = 5.
- g = log2(K / cỡ tập), trung bình trên dòng có tập ≥ 2. K là số ứng viên đóng băng ở CV1.

## 3. Bảng ba chế độ

Nguồn số: `modes_counts.json`. Ô: số/tổng, tỷ lệ, [CI 95%]. U = đúng đơn − 9 × sai đơn. Số trong ngoặc ở cột g là số dòng có tập.

### 3.1 Gộp năm nguồn (2.476 dòng)

| Chế độ | Độ phủ | Độ chính xác câu đơn | Tập ≥ 2 chứa đáp án | Lỗi đơn | U | g (bit) |
|---|---|---|---|---:|---:|---|
| M1 | 1489/2476 = 0,601 [0,578–0,624] | 853/932 = 0,915 [0,896–0,933] | 538/557 = 0,966 [0,950–0,980] | 79 | 142 | 0,935 (557) |
| M2 | 1567/2476 = 0,633 [0,610–0,655] | 881/964 = 0,914 [0,895–0,932] | 580/603 = 0,962 [0,946–0,976] | 83 | 134 | 0,939 (603) |
| M3 | 1655/2476 = 0,668 [0,647–0,690] | 950/1052 = 0,903 [0,884–0,921] | 580/603 = 0,962 [0,946–0,976] | 102 | 32 | 0,939 (603) |

Độ phủ của hệ nền: 1420/2476 = 0,574 (báo cáo [34](34_cv1_results.md)).

### 3.2 Theo nguồn: độ phủ

| Nguồn | M1 | M2 | M3 |
|---|---|---|---|
| tb729 (188) | 0,489 [0,408–0,572] | 0,489 [0,408–0,572] | 0,532 [0,452–0,611] |
| a15 (331) | 0,752 [0,695–0,805] | 0,764 [0,707–0,816] | 0,792 [0,739–0,840] |
| a19 (536) | 0,576 [0,527–0,625] | 0,619 [0,572–0,667] | 0,653 [0,607–0,698] |
| a24 (875) | 0,599 [0,557–0,639] | 0,633 [0,593–0,672] | 0,665 [0,627–0,702] |
| c1 (546) | 0,577 [0,530–0,623] | 0,615 [0,569–0,662] | 0,661 [0,617–0,704] |

### 3.3 Theo nguồn: độ chính xác câu đơn

| Nguồn | M1 | M2 | M3 |
|---|---|---|---|
| tb729 | 68/72 = 0,944 [0,884–0,987] | 68/72 = 0,944 [0,884–0,987] | 74/80 = 0,925 [0,860–0,976] |
| a15 | 146/159 = 0,918 [0,868–0,963] | 147/160 = 0,919 [0,869–0,963] | 152/169 = 0,899 [0,848–0,945] |
| a19 | 172/186 = 0,925 [0,883–0,960] | 179/195 = 0,918 [0,876–0,955] | 192/213 = 0,901 [0,853–0,943] |
| a24 | 287/317 = 0,905 [0,871–0,936] | 299/331 = 0,903 [0,870–0,934] | 325/359 = 0,905 [0,874–0,935] |
| c1 | 180/198 = 0,909 [0,865–0,948] | 188/206 = 0,913 [0,871–0,950] | 207/231 = 0,896 [0,854–0,934] |
| Biên độ (max − min) | 0,039 | 0,041 | 0,029 |

### 3.4 Theo nguồn: tập ≥ 2 chứa đáp án, lỗi đơn, U, g

| Nguồn | Chế độ | Tập chứa đáp án | Lỗi đơn | U | g (bit) |
|---|---|---|---:|---:|---|
| tb729 | M1 = M2 | 20/20 = 1,000 | 4 | 32 | 1,300 |
| | M3 | 20/20 = 1,000 | 6 | 20 | 1,300 |
| a15 | M1 | 87/90 = 0,967 | 13 | 29 | 0,905 |
| | M2 | 90/93 = 0,968 | 13 | 30 | 0,918 |
| | M3 | 90/93 = 0,968 | 17 | −1 | 0,918 |
| a19 | M1 | 120/123 = 0,976 | 14 | 46 | 0,966 |
| | M2 | 133/137 = 0,971 | 16 | 35 | 0,950 |
| | M3 | 133/137 = 0,971 | 21 | 3 | 0,950 |
| a24 | M1 | 201/207 = 0,971 | 30 | 17 | 0,871 |
| | M2 | 214/223 = 0,960 | 32 | 11 | 0,881 |
| | M3 | 214/223 = 0,960 | 34 | 19 | 0,881 |
| c1 | M1 | 110/117 = 0,940 | 18 | 18 | 0,974 |
| | M2 | 123/130 = 0,946 | 18 | 26 | 0,986 |
| | M3 | 123/130 = 0,946 | 24 | −9 | 0,986 |

CI của tỷ lệ tập chứa đáp án từng nguồn nằm trong `modes_counts.json`; TB729 không tính được vì mọi đơn vị bằng nhau.

### 3.5 Meta-analysis độ chính xác câu đơn (5 nguồn)

| Chế độ | Ước lượng gộp | CI Hartung–Knapp 95% | Khoảng dự báo 95% | I² | τ² |
|---|---|---|---|---|---|
| M1 | 0,9145 | 0,897–0,929 | 0,895–0,931 | 0 % | 0 |
| M2 | 0,9132 | 0,897–0,927 | 0,895–0,929 | 0 % | 0 |
| M3 | 0,9028 | 0,892–0,912 | 0,891–0,914 | 0 % | 0 |

Giữa các nguồn không thấy dị biệt (Q ≤ 1,5 với 4 bậc tự do; I² = 0), nhưng chỉ có 5 nguồn nên khoảng dự báo khó tin cậy hơn con số cho thấy.

## 4. Kiểm ba điều kiện (khai báo 35, mục 3)

| Điều kiện | Ngưỡng | M1 | M2 | M3 |
|---|---|---|---|---|
| 1. Độ chính xác mọi nguồn | ≥ 0,88 | đạt (min 0,905) | đạt (min 0,903) | đạt (min 0,896) |
| 2. Tập ≥ 2 chứa đáp án, gộp | ≥ 0,95 | đạt (0,966) | đạt (0,962) | đạt (0,962) |
| 3. Cận dưới khoảng dự báo | ≥ 0,85 | đạt (0,895) | đạt (0,895) | đạt (0,891) |
| **Đủ điều kiện** | | có | có | có |

## 5. Chế độ được chọn

Cả ba đủ điều kiện. Độ phủ cao nhất là M3 (0,668), hơn M2 0,036, lớn hơn mức hoà 0,01. Vậy **M3** theo luật cố định. Không cần xét biên độ.

Ba điểm cần ghi cùng kết quả này:

1. M3 sát ngưỡng ở hai nguồn: A15 0,899 và C1 0,896, đều dưới ngưỡng hoà vốn 0,90 của U. U của hai nguồn này là −1 và −9.
2. Phần tăng của M3 so với M2 hoàn toàn do V-RAG: +88 câu đơn, 69 đúng, 19 sai, tức độ chính xác của phần thêm 0,784. Với phạt 9 lần cho sai, U giảm 102.
3. M3 là chế độ có biên độ giữa nguồn nhỏ nhất (0,029) vì V-RAG kéo các nguồn cao xuống chứ không nâng nguồn thấp.

Luật không có điều kiện về U, nên U chỉ là thông tin phụ. Nếu hệ ưu tiên ít lỗi đơn, M1 cho U cao nhất (142) và chỉ mất 0,067 độ phủ so với M3.

## 6. Đoạn khuyến nghị cho báo cáo đồ án

Chúng tôi so sánh ba chế độ vận hành của bước ánh xạ địa chỉ mới về cũ trên năm nguồn phát triển (2.476 dòng): M1 (hệ nền cộng tập 4–5 phường), M2 (thêm bộ tách tên đường PhoBERT-CRF) và M3 (thêm tầng LLM cục bộ có bằng chứng). Cả ba đều thoả điều kiện đặt trước: độ chính xác câu đơn mỗi nguồn không dưới 0,88, tập hai phường trở lên chứa đáp án ở trên 0,95, và cận dưới khoảng dự báo meta không dưới 0,85. Theo luật chọn độ phủ cao nhất, M3 được chọn với độ phủ 0,668 (hệ nền 0,574), độ chính xác câu đơn 0,903 và tập chứa đáp án 0,962. Phần tăng của tầng LLM có độ chính xác riêng chỉ 0,784 và hạ tiện ích ròng từ 134 xuống 32 khi một lỗi đơn bị tính bằng chín câu đúng; do đó M3 phù hợp khi cần phủ rộng và chấp nhận kiểm lại, còn M1 phù hợp khi ưu tiên tránh lỗi im lặng. Các số này là bằng chứng phát triển, chưa phải kiểm tra ngoài.

## 7. Giới hạn

- Năm nguồn đều đã dùng để phát triển hệ nền, H1/H2 và V-RAG; không phải kiểm tra ngoài.
- Khoảng dự báo meta chỉ dựa trên k = 5 nguồn và τ² = 0 do ít dữ liệu.
- M1 bỏ H2 trên dòng cần đường do H1 tách, nên M1 không phải "M2 trừ H1" ở mức từng dòng; số dòng này nằm trong M2 − M1 (+78 dòng).
- S3 không có H1/H2 nên không vào so sánh; V-RAG trên S3 xem báo cáo 32.

## Quyết định sau chấm (24/11/2026)

Luật chọn ở mục 3 của [35](35_modes_declaration.md) chọn **M3**. Chủ dự án chọn **M2 làm chế độ mặc định** (quyết định 35 của [24](../sprint_04/24_owner_decisions_20261015.md)), M3 giữ làm chế độ tuỳ chọn.

Lý do lệch: luật đã khai báo chỉ xét độ chính xác toàn hệ và độ phủ, không xét tiện ích ròng. Phần M3 thêm so với M2 đến hoàn toàn từ tầng LLM, chỉ đúng 69/88 = 0,784; tiện ích ròng U giảm từ 134 (M2) xuống 32 (M3); A15 (0,899) và C1 (0,896) xuống dưới ngưỡng hoà vốn 0,90. Độ chính xác toàn hệ 0,903 của M3 đạt là do phần mới bị pha loãng bởi các câu đơn cũ.

Luật và mọi số ở trên giữ nguyên; đây là lệch có chủ đích, được ghi lại. Khi dùng M3, mỗi câu trả lời từ tầng LLM phải gắn nhãn nguồn và độ tin cậy riêng (khoảng 0,78 trên tập phát triển).

**Hệ T2 mới → cũ mặc định (M2):** PRIMARY+S1 `v6` → bộ tách PhoBERT-CRF (H1) → tập 4–5 phường (H2). Trên năm nguồn phát triển: độ phủ thông tin 0,633 [0,610; 0,655] (trước 0,574), câu đơn 0,914 [0,895; 0,932], tập ≥ 2 chứa đáp án 0,962, tiện ích ròng 134. Bằng chứng phát triển; cần một tập kiểm tra ngoài mới để xác nhận.
