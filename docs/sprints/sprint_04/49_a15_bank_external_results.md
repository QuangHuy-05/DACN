# 49. Gói A15: chấm các hệ T2 mới → cũ trên phụ lục đổi địa chỉ chi nhánh ngân hàng (đáp án độc lập với OSM, nhiều tỉnh)

**Ngày chấm:** 08/11/2026, một lần cho mỗi bộ hệ, theo khai báo [48](48_a15_bank_external_declaration.md) và Sửa đổi 1 của nó.

**Run:**
- Bộ A14: `data/processed/evaluation/sprint04/t2_bank_external_20261108_v1/`.
- Bộ A17: `data/processed/evaluation/sprint04/t2_bank_external_a17_20261108_v1/`.

Mã: `scripts/99_run_t2_bank_external.py` (`--system-set a14|a17`). Bản chép và địa chỉ chỉ nằm trong `data/interim/` và `data/raw/` (gitignored); `data/processed` chỉ chứa số đếm, mã phường và `row_id`.

## 1. Dữ liệu chấm

- **Nguồn:** 402 dòng: Techcombank 199 (bản scan, chép bằng đọc ảnh) và VIB 203 (lớp chữ của PDF).
- **Lọc theo luật khai báo:**
  - đáp án giải được 363 dòng;
  - bỏ 12 dòng đổi số nhà hoặc đường (`ADDRESS_CHANGED`);
  - bỏ 9 dòng không tra được phường mới;
  - bỏ 4 dòng ngân hàng ghi phường mới không khớp bảng (`NEW_WARD_INCONSISTENT`);
  - bỏ 1 dòng chỉ có một ứng viên;
  - bỏ 6 dòng trùng địa điểm.
- **Bộ chính: 331 dòng ở 194 phường mới**, gồm Techcombank 168 và VIB 163; TP.HCM 146 dòng, Hà Nội 34, còn lại ở nhiều tỉnh khác.
- **Đáp án đã được người kiểm mù trước khi chấm:**
  - 140 dòng do các hệ A14 trả lời, cộng 20 dòng ngẫu nhiên: **140/140 ĐÚNG**;
  - 12 dòng chỉ hệ A17 trả lời: **12/12 ĐÚNG**.

  Như vậy mọi dòng được ít nhất một hệ trả lời đều đã qua người kiểm.

## 2. Kết quả bộ A14 (tham số đóng băng từ Data 07, L2-TB, bộ chính 331 dòng)

| Hệ | Trả lời / đúng / lỗi | Độ phủ | Độ chính xác khi trả lời [CI cụm] | Data 07 | Data 07 − A15 [CI hai phía] | Kết luận |
|---|---|---|---|---|---|---|
| DEFAULT-MAIN | 331 / 116 / 215 | 1,00 | 0,351 | 0,077 | — | — |
| ABSTAIN (A2) | 53 / 43 / 10 | 0,160 | 0,811 [0,667; 0,926] | 0,908 | +0,096 [−0,040; 0,251] | không phân biệt; **thiếu mẫu** |
| GEOM | 43 / **43 / 0** | 0,130 | **1,000** | 0,977 | −0,023 [−0,046; 0,000] | không phân biệt; thiếu mẫu |
| INDEX+GEOM | 85 / 75 / 10 | 0,257 | 0,882 [0,794; 0,956] | 0,937 | +0,054 [−0,042; 0,145] | không phân biệt; thiếu mẫu |
| CONSENSUS | 75 / 71 / 4 | 0,227 | 0,947 [0,873; 1,000] | 0,971 | +0,024 [−0,043; 0,098] | không phân biệt; thiếu mẫu |
| CONSENSUS+POINT+HN-AXIS | 87 / 83 / 4 | 0,263 | 0,954 [0,891; 1,000] | 0,973 | +0,019 [−0,038; 0,082] | không phân biệt; thiếu mẫu |
| VOTE-AXIS | 100 / 90 / 10 | 0,302 | 0,900 [0,824; 0,963] | 0,941 | +0,041 [−0,050; 0,118] | không phân biệt; thiếu mẫu |
| HN-OVERRIDE | 95 / 87 / 8 | 0,287 | 0,916 [0,841; 0,977] | 0,939 | +0,023 [−0,064; 0,100] | không phân biệt; thiếu mẫu |

### Giả thuyết khai báo

- **H-A15-1 (LEN-SHARE không chuyển giao): bị bác bỏ.** So ghép cặp CONSENSUS với INDEX+GEOM:
  - Δ lỗi im lặng **−0,018 [−0,036; −0,003]**, CI nằm hẳn dưới 0;
  - Δ độ phủ −0,030 [−0,052; −0,012].

  Đầu lọc bỏ 10 câu trả lời, trong đó **6 câu sai và 4 câu đúng**. Đây là mức đổi tốt hơn nhiều so với Data 07 (5,4 câu đúng cho mỗi lỗi bớt). Kết quả **ngược** với TB729, nơi đầu lọc không bớt lỗi nào. Kết luận "LEN-SHARE không chuyển giao" của báo cáo 46 vì vậy **không tổng quát được**: nó đúng trên trụ sở Hà Nội (tập phát triển nhỏ), nhưng sai trên chi nhánh ngân hàng nhiều tỉnh.
- **H-A15-2 (độ chính xác khi trả lời của INDEX+GEOM thấp hơn Data 07): không kết luận.**
  - Δ +0,054 [−0,042; 0,145]: không phân biệt được.
  - INDEX+GEOM chỉ trả lời 85 < 150 dòng, nên bị gắn **`UNDERPOWERED`** như khai báo.

### Đọc thêm

1. **Mọi lỗi của INDEX+GEOM và VOTE-AXIS đến từ chỉ mục địa chỉ OSM** (10/10, lý do `STREET_EVIDENCE` hoặc `VOTE_1`). **GEOM trả lời 43 dòng, không sai dòng nào.** Đây là cùng mẫu lỗi của Data 07 (21/24 lỗi do chỉ mục). Lớp hình học đáng tin; lớp chỉ mục là nguồn lỗi.
2. **4 lỗi còn lại của CONSENSUS đều là `STREET_EVIDENCE_LEN_SHARE_NA`**: phường thiếu hình học nên đầu lọc không đo được. Thêm đa giác (P-1, D-2 của báo cáo 53) sẽ nhắm thẳng vào phần này.
3. **DEFAULT-MAIN đúng 0,351, gần như bằng TB729 (0,351) và gấp gần 5 lần Data 07 (0,077).** Trên hai bộ ngoài độc lập, địa chỉ thật rơi vào phường cũ "chính" khoảng 1/3 số lần, còn trên Data 07 chỉ 1/13. **Data 07 lệch về các địa chỉ ngoài phường cũ chính** (lấy mẫu từ OSM diff ở phường bị tách). Vì vậy số trên Data 07 không đại diện cho phân bố địa chỉ thật (SUY LUẬN từ hai bộ ngoài cùng cho 0,351).
4. **Hợp các hệ (bộ A14):** 105 dòng được trả lời, ở 73 cụm; 12 dòng sai; chỉ 2 dòng có hệ đúng còn hệ khác sai. Các hệ vẫn sai gần như cùng nhau, như trên TB729.
5. **Độ nhạy:**
   - L1 cho cùng số với L2.
   - Theo nguồn: Techcombank sai nhiều hơn VIB (INDEX+GEOM 7/47 so với 3/38).
   - Theo tỉnh: TP.HCM 0,915 (59 trả lời); Hà Nội 0,714 (7 trả lời, quá ít để kết luận).
   - Giữ dòng trùng địa điểm hay thêm dòng một ứng viên: số gần như không đổi.

## 3. Kết quả bộ A17 (Sửa đổi 1: khôi phục GADM + chuẩn hoá tên đường + B1; tham số đóng băng lại trên Data 07 đã sửa)

| Hệ | A14: trả lời / đúng / lỗi | A17: trả lời / đúng / lỗi | Khác biệt |
|---|---|---|---|
| GEOM | 43 / 43 / 0 | 40 / 40 / 0 | −3 câu đúng (tham số chọn lại) |
| INDEX+GEOM | 85 / 75 / 10 | 86 / 76 / 10 | +1 câu đúng |
| CONSENSUS | 75 / 71 / 4 | 76 / 72 / 4 | +1 câu đúng |
| CONSENSUS+POINT+HN-AXIS | 87 / 83 / 4 | 88 / 84 / 4 | +1 câu đúng |
| VOTE-AXIS | 100 / 90 / 10 | 101 / 92 / 9 | +2 câu đúng, −1 lỗi |
| HN-OVERRIDE | 95 / 87 / 8 | 96 / 88 / 8 | +1 câu đúng |
| **INDEX+GEOM+B1** | — | 96 / 85 / 11 | so với INDEX+GEOM A17: +10 trả lời, +9 đúng, +1 lỗi |
| **VOTE-AXIS+B1** | — | **111 / 101 / 10** | so với VOTE-AXIS A17: +10 trả lời, +9 đúng, +1 lỗi; **độ phủ 0,335, cao nhất** |

So sánh này chỉ mang tính **mô tả** (Sửa đổi 1, mục 4): A17 được thiết kế sau A14. Kết luận hai phía của bộ A17 giống bộ A14: mọi hệ không phân biệt được với Data 07, và đều thiếu mẫu.

- **Khôi phục GADM và chuẩn hoá tên đường gần như không đổi gì trên A15:** +1 đến +2 câu đúng. Các phường của A15 phần lớn đã có đa giác GADM khớp chính xác, và chỉ 2 tên đường được chuẩn hoá.
- **B1 có tác dụng thật trên dữ liệu ngoài, ở mức nhỏ:** +9 câu đúng, +1 lỗi trên các dòng không có tên đường (khu phố, ấp, KDC). Độ chính xác của B1 trên A15 là 9/10, so với 14/14 trên TB729.

## 4. Kết luận

1. **Kiểm tra ngoài lớn hơn TB729** (331 dòng, 194 cụm, nhiều tỉnh), nhưng các hệ vẫn chỉ trả lời 40–111 dòng. Theo ngưỡng khai báo, **mọi kết luận chuyển giao đều `UNDERPOWERED`**.
2. **Không có bằng chứng độ chính xác giảm khi ra ngoài OSM.** Trên A15, độ chính xác khi trả lời 0,81–1,00 nằm trong khoảng tin cậy của Data 07. Mức giảm thấy trên TB729 có thể do quần thể trụ sở và địa chỉ thôn, hơn là do vòng lặp OSM (SUY LUẬN).
3. **Đầu lọc LEN-SHARE có chuyển giao trên A15** (6 lỗi bớt cho 4 câu đúng mất), trái với TB729. Đây là lý do không được kết luận từ một tập phát triển nhỏ.
4. **Nguồn lỗi là chỉ mục địa chỉ OSM; lớp hình học không sai dòng nào.** Hướng cải thiện vẫn là bằng chứng vị trí cấp nhà và hình học đầy đủ hơn (báo cáo 53, mục 6).
5. **Data 07 lệch phân bố** (DEFAULT-MAIN 0,077 so với 0,351 trên cả hai bộ ngoài). Kết quả trên Data 07 nên được trình bày là kết quả trên các địa chỉ khó (ngoài phường cũ chính), không phải trên địa chỉ phổ biến.
6. **Hệ đề xuất cho chương kết quả:**
   - **VOTE-AXIS+B1** (A17) nếu ưu tiên độ phủ: A15 111 / 101 / 10, độ phủ 0,335, độ chính xác khi trả lời 0,910.
   - **CONSENSUS** nếu ưu tiên an toàn: A15 75 / 71 / 4, độ chính xác khi trả lời 0,947.
   - **GEOM** nếu cần gần như không lỗi: 43 / 43, nhưng độ phủ chỉ 0,13.

A15 nay đã được dùng. Mọi hệ mới sau này cần một tập kiểm tra ngoài mới (báo cáo 53, D-4).

## 5. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.99_run_t2_bank_external --system-set a14 --out-dir data/processed/evaluation/sprint04/t2_bank_external_20261108_v1
python -m scripts.99_run_t2_bank_external --system-set a17 --out-dir data/processed/evaluation/sprint04/t2_bank_external_a17_20261108_v1
```

Cần có `data/interim/annotation/sprint04/bank_branches_s4_v1/`, gồm bản chép, ba danh sách kiểm và ba file kết quả kiểm. Bộ A17 còn cần các thư mục do `scripts/102 --prepare` dựng.
