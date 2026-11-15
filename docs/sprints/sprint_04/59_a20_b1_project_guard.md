# 59. Gói A20: luật loại tên khu đô thị, khu công nghiệp, dự án cho B1 (tập phát triển, chẩn đoán)

**Ngày:** 09/11/2026. Chủ dự án yêu cầu sau báo cáo [58](58_a19_bank2_external_results.md).

**Tính chất:** chẩn đoán trên **tập phát triển**. TB729, A15 và A19 đều đã được dùng để chấm, và 7 câu B1 của A19 (5 sai) đã được xem trước khi viết luật. Vì vậy mọi số ở đây **không phải kiểm tra ngoài**. Muốn kết luận cần một tập ngoài mới, chấm một lần.

## 1. Khai báo (ghi trước khi đếm trên bất kỳ bộ nào)

B1 gốc (báo cáo 52): ở địa chỉ không có tên đường, nếu đúng **một** ứng viên phường cũ có tên trần (bỏ "phường/xã/thị trấn") xuất hiện như một cụm từ trọn vẹn trong phần đầu địa chỉ mới, thì trả lời ứng viên đó.

Hai biến thể, cùng điều kiện "đúng một ứng viên khớp". Chỉ xét các lần xuất hiện được giữ lại:

**B1-BLOCK (chính).** Bỏ một lần xuất hiện của tên nếu, trong cùng đoạn (tách theo dấu phẩy):
- **trước tên** có một dấu hiệu dự án, cơ sở. Danh sách cố định:
  - khu đô thị, KĐT;
  - khu công nghiệp, KCN, cụm công nghiệp, CCN, khu chế xuất, KCX, khu kinh tế, khu công nghệ cao;
  - khu dân cư, KDC, khu nhà ở, khu tái định cư;
  - tòa/toà nhà, chung cư, cao ốc;
  - trung tâm (gồm trung tâm thương mại), TTTM, TTM, khu thương mại, khu văn phòng, dự án;
- hoặc **sau tên** có một từ thương hiệu tiếng Anh: city, garden(s), plaza, tower(s), park, residence(s), center, centre, mall, complex, riverside, home(s), land, villa(s), building.

**B1-SETTLE (phụ, chặt hơn).** Chỉ giữ một lần xuất hiện nếu **ngay trước tên** là một từ chỉ điểm dân cư hoặc đơn vị:
- thôn, xóm, ấp, bản, buôn, làng, khu phố, KP, tổ dân phố, TDP, khóm, khối, khu vực, tổ;
- xã, phường, thị trấn.

Chữ viết hoa, viết thường không quan trọng. Danh sách không đổi sau khi đếm.

**Tiêu chí chẩn đoán cho B1-BLOCK (tự đặt, trên tập phát triển):**
- giữ ≥ 13/14 câu đúng của TB729 và ≥ 8/9 câu đúng của A15;
- bỏ ≥ 4/5 câu sai của A19 (bộ chính).

**Thước đo:** số câu B1 (đúng / sai) trên các dòng được chấm của từng bộ. Vì B1 chỉ trả lời ở dòng không có đường, nơi hệ nền từ chối, nên hệ "+B1" = hệ nền + câu B1. Kiểm tái lập: B1 gốc phải cho lại TB729 14/14, A15 10 câu (9 đúng), A19 12 câu (7 đúng).

**Mã:**
- `src/evaluation/t2_b1_guard.py`: luật.
- `scripts/105_run_t2_b1_guard.py`: đếm, chỉ đọc. Đầu ra ở `data/processed/evaluation/sprint04/t2_b1_guard_20261109_v1/`, chỉ số đếm và `row_id`.

## 2. Kết quả

**Run:** `data/processed/evaluation/sprint04/t2_b1_guard_20261109_v1/`. Kiểm tái lập: B1 gốc cho lại đúng số đã biết của cả ba bộ.

### Câu trả lời B1 (đúng / sai) trên các dòng được chấm

| Bộ | B1 gốc | B1-BLOCK | B1-SETTLE |
|---|---|---|---|
| TB729 | 14 / 0 | 12 / 0 | 3 / 0 |
| A15 | 9 / 1 | 3 / 0 | 0 / 0 |
| A19 | 7 / 5 | 1 / 0 | 0 / 0 |
| **Cộng** | **30 / 6** (0,833) | **16 / 0** (1,000) | 3 / 0 |

**Tiêu chí chẩn đoán của B1-BLOCK: không đạt.**
- TB729 giữ 12/14 câu đúng (cần ≥ 13).
- A15 giữ 3/9 câu đúng (cần ≥ 8).
- A19 bỏ được 5/5 câu sai (cần ≥ 4).

**B1-SETTLE gần như không trả lời.** Lý do: TB729 viết "Thôn 1 – Thạch Đà", tức tên đứng sau số thôn và dấu gạch, không đứng ngay sau từ "thôn". Ngân hàng thì hiếm khi ghi thôn.

### Hệ chính VOTE-AXIS (cấu hình `full`) cộng từng biến thể B1, câu trả lời đơn (trả lời / đúng / lỗi)

| Bộ | VOTE-AXIS | + B1 gốc | + B1-BLOCK |
|---|---|---|---|
| TB729 | 40 / 35 / 5 | 54 / 49 / 5 | 52 / 47 / 5 |
| A15 | 101 / 92 / 9 | 111 / 101 / 10 | 104 / 95 / 9 |
| A19 | 126 / 120 / 6 | 138 / 127 / 11 | 127 / 121 / 6 |

Trên A19, độ phủ thông tin là 0,401 với B1 gốc, 0,381 với B1-BLOCK và 0,379 khi không có B1. B1 không thêm câu trả lời dạng tập, vì dòng không có đường thì không có hình học.

## 3. Đọc kết quả

1. **Tên dự án mang tên phường cũ phần lớn vẫn nằm đúng phường đó.**
   - B1-BLOCK chặn 20 câu, gồm **14 đúng và 6 sai** (đúng 0,70). Ví dụ đúng: "KCN Tâm Thắng", "KĐT Dịch Vọng", "KCN Quang Minh", "KĐT mới Định Công".
   - Dự án lớn có khi tràn sang phường bên cạnh: KĐT Nghĩa Đô, KĐT ven sông Lạch Tray, An Cựu City, Xuân Phương Garden, Trung Đô Tower.
   - Vì vậy dấu hiệu "dự án" chỉ báo **rủi ro cao hơn**, không báo **sai**. Chặn hẳn thì mất nhiều câu đúng hơn câu sai.
2. **Mọi lỗi của B1 trên ba bộ đều là tên dự án hoặc khu đô thị.** B1 trên tên thôn, khu phố hay tên trần không dấu hiệu dự án đúng 16/16.
   - Riêng một lỗi có thêm cơ chế khác: "KCN Tân Tạo" khớp ứng viên "Tân Tạo", trong khi đáp án là "Tân Tạo A". Tên trần của ứng viên này là tiền tố của tên ứng viên kia.
3. **Đánh đổi nếu dùng B1-BLOCK:**
   - so với B1 gốc: −14 câu đúng, −6 lỗi;
   - so với không có B1: +16 câu đúng, 0 lỗi.

   Đây là lựa chọn "an toàn". B1 gốc là lựa chọn "độ phủ": độ chính xác 0,83, và trên A19 chỉ còn 0,58 (7/12).
4. **Chưa thử, ghi lại làm hướng sau:** khi tên khớp nằm trong cụm dự án, trả lời **dạng tập** {phường cùng tên + các phường cũ giáp nó trong cùng phường mới} thay vì một phường. Hướng này cần đa giác GADM để xác định phường giáp, và cần tập ngoài mới để chấm.

## 4. Kết luận

- Luật loại tên dự án **không đạt tiêu chí tự đặt**. Nó bỏ được mọi lỗi B1 trên ba bộ phát triển, nhưng mất 14/30 câu đúng.
- **Khuyến nghị cho chương kết quả:**
  - hệ ưu tiên an toàn dùng **B1-BLOCK** (B1 chỉ trên tên không phải dự án: 16/16 trên ba bộ);
  - hệ ưu tiên độ phủ giữ **B1 gốc** và ghi rõ rủi ro trên địa chỉ khu đô thị, khu công nghiệp.
- Các số này đều trên tập phát triển, và danh sách từ khoá được viết sau khi đã xem lỗi của A19. Kết luận cuối cần một tập kiểm tra ngoài mới, chấm một lần.

## 5. Lệnh tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.105_run_t2_b1_guard --out-dir data/processed/evaluation/sprint04/t2_b1_guard_20261109_v1
```

Thêm `--show-heads` để in (chỉ ra màn hình) phần đầu địa chỉ ở các dòng mà các biến thể trả lời khác nhau. Script từ chối ghi đè thư mục đã có.
