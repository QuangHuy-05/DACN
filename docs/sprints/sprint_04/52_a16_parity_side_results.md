# 52. Gói A16: thực nghiệm các lớp không cần dữ liệu mới của báo cáo 51. Lớp chẵn/lẻ → bên đường (P2) là kết quả âm; lớp tên đơn vị cũ trong chuỗi (B1) thêm 14 câu trả lời đúng trên TB729; GADM 7a mở thêm 281 khoá cũ (chỉ đếm)

**Ngày:** 04/11/2026. **Run:**
- `data/processed/evaluation/sprint04/t2_parity_side_20261104_v1/`: ngưỡng khai báo, khoảng dò 20 m, `DEV_EXPERIMENT`.
- `..._v2_posthoc_probe40/`: khoảng dò 40 m, `POST_HOC_SENSITIVITY`, đổi sau khi thấy v1.

**Mã:** `src/evaluation/t2_parity_side.py`, `scripts/101_run_t2_parity_side.py`, thêm `cluster_sign_flip` và `macro_accuracy` vào `src/evaluation/t2_transfer_posthoc.py`. **Test:** `tests/test_t2_parity_side.py`, 14 test, hình học giả lập.

**Dữ liệu:**
- Data 07 (L2), dùng bản ghi ngoài fold K = 5 của các hệ gốc.
- TB729 (L2-TB), **tập phát triển**: số chỉ để chẩn đoán, không phải kiểm tra ngoài.
- **A15 không dùng.** Không tải nguồn mới.

## 1. Kết quả chính

| Lớp | Data 07 | TB729 (dev) | Kết luận |
|---|---|---|---|
| **P2 chẵn/lẻ → bên đường**, khai báo (dò 20 m) | Không dòng nào đạt "đường dọc ranh giới" (Γ ≥ 0,8) | 1 dòng, đúng | **Không khả thi:** cổng không qua |
| P2, hậu nghiệm (dò 40 m) | 15 dòng, **đúng 0/15**, cả 15 dòng trên **một tuyến đường** của 1 cụm, đều theo quy định (fallback) | 1 dòng, đúng | **Có hại:** phủ quyết bỏ 15 câu đúng, không bớt lỗi nào |
| **B1 tên đơn vị cũ trong chuỗi** (dòng thôn, xóm) | Không áp dụng (Data 07 không có thôn) | **14 trả lời, đúng 14/14**, 13 cụm | Tốt nhất của gói, nhưng còn hai điều kiện (mục 3) |
| **GADM 7a** (khớp bỏ loại phường/xã/thị trấn, duy nhất trong huyện), chỉ đếm | Phường cũ ứng viên có đa giác: **49 → 68/92** | 488 → 488/526 (không thêm) | Khả thi; chưa ghép vào hệ |

**Kết hợp trên các hệ gốc** (`a16_systems.csv` của v1; p là kiểm định đảo dấu theo cụm của Δ câu đúng):

| Hệ | Data 07: trả lời / lỗi | TB729: trả lời / đúng / lỗi | Δ so với hệ gốc trên TB729 |
|---|---|---|---|
| INDEX+GEOM | 378 / 24 | 34 / 29 / 5 | — |
| INDEX+GEOM+P2 | 378 / 24 (không đổi) | 35 / 30 / 5 | +1 đúng |
| **INDEX+GEOM+P2+B1** | 378 / 24 | **49 / 44 / 5** | **+15 đúng, 0 lỗi mới** (p = 0,0001; 15 cụm đổi) |
| VOTE-AXIS | 404 / 24 | 38 / 33 / 5 | — |
| VOTE-AXIS+P2 | 404 / 24 | 37 / 33 / 4 | −1 lỗi (phủ quyết đúng 1 dòng) |
| **VOTE-AXIS+P2+B1** | 404 / 24 | **51 / 47 / 4** | **+14 đúng, −1 lỗi** (p = 0,0002) |
| CONSENSUS (tham chiếu) | 275 / 8 | 30 / 25 / 5 | — |

Trên TB729, độ phủ tăng từ 0,181 lên 0,261 (INDEX+GEOM) và từ 0,202 lên 0,271 (VOTE-AXIS), toàn bộ phần tăng do B1. Trên Data 07, không hệ kết hợp nào khác hệ gốc ở bản khai báo.

## 2. Vì sao P2 thất bại (chẩn đoán)

Tỷ lệ Γ (phần trục đường mà hai bên thuộc hai phường cũ khác nhau) đo trên các dòng Data 07 có ≥ 2 ứng viên và hình học dùng được:

| Khoảng dò | Không có | < 0,2 | 0,2–0,5 | 0,5–0,8 | ≥ 0,8 | Trục không gộp được |
|---|---|---|---|---|---|---|
| 20 m, tất cả dòng | 228 | 117 | 44 | 22 | **0** | 102 |
| 40 m, tất cả dòng | 142 | 151 | 64 | 33 | 21 | 102 |
| 20 m, 24 lỗi của INDEX+GEOM | 7 | 1 | 2 | 2 | 0 | 9 |
| 40 m, 24 lỗi của INDEX+GEOM | 2 | 6 | 2 | 0 | **2** | 9 |

Ba nguyên nhân rút ra:

1. **Giả thuyết của báo cáo 51 sai.**
   - Lỗi M1 chủ yếu là **đường cắt ngang** ranh giới (Γ thấp), không phải đường chạy dọc ranh giới.
   - Trong 24 lỗi, nhiều nhất chỉ 2 lỗi là đường dọc biên; 9 lỗi có trục không gộp được.
   - P2 vì vậy có trần rất thấp trên Data 07, kể cả khi hoạt động hoàn hảo.
2. **Dò 20 m không thấy hai phường ở hai bên đường.**
   - Điều này nhất quán với lệch biên GADM–OSM (M2) lớn hơn 20 m: ranh giới GADM không trùng tim đường.
   - Nới ra 40 m thì đường "dọc biên" xuất hiện, nhưng đó là ngưỡng chọn sau khi thấy kết quả.
3. **Không tuyến nào học được quy ước chẵn/lẻ từ dữ liệu** (0 tuyến `LEARNED`). Lý do là không tuyến nào có ≥ 4 điểm có số nhà gồm cả hai loại chẵn/lẻ trong 40 m quanh trục.
   - Mọi câu trả lời của P2 đều theo quy định "lẻ bên trái theo chiều số tăng".
   - Trên tuyến duy nhất ở Data 07, quy định cho kết quả ngược với nhãn ở cả 15 dòng.
   - Đây là **một quyết định duy nhất**, nhân lên 15 dòng. Nó không đủ để bác bỏ quy định, vì tuyến có thể đánh số không theo quy định, chiều số suy từ ít điểm có thể sai, hoặc GADM có thể lệch.
   - Nhưng nó đủ để không dùng P2 khi chưa có điểm số nhà dày hơn. Đây lại là M4 (thiếu điểm), cùng nút thắt với HN và A13.

Kiểm thực nghiệm quy định trên các tuyến `LEARNED` không làm được (0 tuyến). Vì vậy vẫn chưa biết quy định đúng đến đâu trên dữ liệu thật.

## 3. B1: kết quả tốt nhưng chưa đủ để kết luận

- B1 không có tham số liên tục. Số đếm không nhãn 14/100 đã biết trước (báo cáo 47). Kết quả là 14/14 đúng ở 13 cụm.
- **Điều kiện 1, đáp án chưa được người kiểm.** Lần kiểm mù P0 chỉ phủ 41 dòng do các hệ A14 trả lời. 14 dòng thôn của B1 là dòng mới. Cần kiểm mù 14 dòng này, theo mẫu `scripts/96`.
- **Điều kiện 2, TB729 là tập phát triển.** Cần kiểm tra ngoài trên một nguồn có địa chỉ thôn: E-Gov2, tức thông báo trụ sở xã của tỉnh khác (báo cáo 50, PA5). A15 hầu như không có địa chỉ thôn.
- **Rủi ro đã biết** (báo cáo 47): tên thôn trùng tên một xã cũ ứng viên nhưng thực ra nằm ở xã khác. Chưa gặp trên 14 dòng này.

## 4. GADM 7a

- Số đếm đúng là **+281 khoá cũ trên cả nước** (8.014 → 8.295 khoá khớp, trong đó 1 khoá trùng GID với một khoá đã khớp chính xác nên phải loại khi ghép; 1.740 vẫn chưa khớp). Trên Data 07: **+19 phường cũ ứng viên** có đa giác (49 → 68/92). Trên TB729: không thêm; 38 khoá thiếu có nguyên nhân khác như sáp nhập 2019–2024 và đổi tên.
- **Lỗi đo đã sửa:** hàm đếm trong v1 và v2 đọc `old_wards.csv`, nơi các hàng GADM chưa khớp không có khoá tỉnh/huyện, nên luôn ra 0. Manifest của v1 và v2 giữ nguyên số 0 đó. Hàm trong mã đã sửa để đọc thẳng file GADM; số đúng ở trên là của bản đã sửa.
- **Chưa ghép vào hệ.** Muốn ghép phải dựng lại `data/interim/osm/geo_reverse_s4_v4/` và chạy lại A8 → A13 ngoài fold. Lợi ích kỳ vọng là thêm độ phủ hình học ở các cụm Data 07 đang thiếu đa giác (SUY LUẬN).

## 5. Review

**Gói đã làm đúng:**
- Ngưỡng P2 là hằng số khai báo trước, không có lưới.
- Bản 40 m được tách riêng và gắn nhãn hậu nghiệm.
- Không chọn gì trên TB729; không dùng A15.
- Đầu ra chỉ có số đếm.
- Test hình học xác nhận quy ước dấu trái/phải nhất quán giữa phần dò hai bên đường và phần học chẵn/lẻ. Kết quả 0/15 vì vậy không phải lỗi dấu trong mã.

**Đánh giá lại báo cáo 51 sau thực nghiệm:**
1. P2 không giải được phần lớn M1, vì M1 chủ yếu là đường cắt ngang. Ưu tiên của lớp chẵn/lẻ phải hạ xuống, cho đến khi có điểm số nhà dày hơn (Overture hoặc nguồn khác, cần phép).
2. Với đường cắt ngang, chỉ **vị trí dọc trục** (khối P1) mới giải được. P1 cũng cần điểm có số nhà. Như vậy **M4 (thiếu điểm) là nút thắt chung của M1**. Dữ liệu điểm địa chỉ độc lập là cải thiện có giá trị nhất còn lại.
3. B1 và GADM 7a là hai thứ khả thi ngay.

**Chưa làm trong gói này:**
- LANE-GEOM (chỉ nhắm 1 lỗi TB729; số dòng ngõ của Data 07 chưa đếm).
- Ghép GADM 7a vào hệ.
- Phủ quyết theo dải ε của PA1 (báo cáo 51 đã chỉ ra nó gần như trùng LEN-SHARE).

## 6. Đề xuất tiếp theo

| Ưu tiên | Việc | Cần |
|---|---|---|
| 1 | Kiểm mù đáp án 14 dòng B1 của TB729 | Chủ dự án, khoảng 10 phút |
| 2 | Ghép GADM 7a vào hình học, chạy lại INDEX+GEOM và VOTE-AXIS ngoài fold trên Data 07 | Không cần tải; khoảng 1 ngày |
| 3 | Đóng băng hệ **VOTE-AXIS+B1** (bỏ P2) cùng các hệ A14 rồi chấm A15 một lần, kèm kiểm mù bổ sung các dòng mới được trả lời | Quyết định về A15 |
| 4 | Tập ngoài có địa chỉ thôn (E-Gov2) để kiểm B1 | Phép mở và tải thông báo của Đà Nẵng, Quảng Ninh |
| 5 | Điểm có số nhà ngoài OSM (Overture `places`) để thử lại P1, P2 | Phép tải |

## 7. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.101_run_t2_parity_side --out-dir data/processed/evaluation/sprint04/t2_parity_side_20261104_v1
python -m scripts.101_run_t2_parity_side --probe-m 40 --out-dir data/processed/evaluation/sprint04/t2_parity_side_20261104_v2_posthoc_probe40
python -m unittest tests.test_t2_parity_side -v
```
