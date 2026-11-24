# 34. Kết quả CV1: bộ tách PhoBERT-CRF trong T2 và tập 4–5 phường

Ngày: 24/11/2026. Khai báo: [33](33_cv1_declaration.md) (kể cả mục 5 "Sửa đổi", ghi trước khi nối nhãn). Cổng đếm: [29](29_cv0_gates.md).
Mã: `scripts/134_cv1.py`, `src/evaluation/s5_cv1.py`, `tests/test_s5_cv1.py`. Năm nguồn có dump (TB729, A15, A19, A24, C1), 2.476 dòng chấm, 1.420 dòng có thông tin ở hệ nền.
Dữ liệu dòng chỉ ở `data/interim/sprint05/cv1/` (gitignored). Số đếm công khai: `data/processed/evaluation/sprint05/cv1_20261124_v1/metrics_counts.json`.

## 1. Quy trình và SHA

| Tệp (`data/interim/sprint05/cv1/`) | SHA-256 |
|---|---|
| `answers_without_gold.json` (đóng băng trước khi nối nhãn) | `56fc91f1d64e15e2ee3a61289f0754d3c3915c6c2299ec389207ee7df1e9e48a` |
| `answers_manifest.json` | `43bd67459619e59d11bc08e7693c99a8fdceb0b38d70ce504f953a60086638b3` |
| `metrics.json` | `225b1573e54eacdff36b6cb6f21fdfb19f74c95b0d4d81a3811321dd2c601f2f` |

- Nhãn lấy từ `s1/development_v7/scored_rows.json` (trường `gold`), nối sau khi `--score` kiểm SHA câu trả lời.
- Kiểm tái lập: hệ nền dựng lại bằng `resolve_dump_without_gold` trùng `v6` đóng băng (SHA `8ff7a859…`) ở mọi dòng chấm của cả năm nguồn (không có lệch). Dòng không đủ điều kiện H1/H2 giữ nguyên lớp `L` nên giữ nguyên câu trả lời. Không dòng nào mất thông tin; không dòng nào có thông tin bị đổi (`lost_information = 0`, `changed_existing = 0`).
- Số dòng H1 đã thử: 117 (khớp 117 tên có đường OSM ở báo cáo 29). H1 thêm thông tin 76 dòng; H2 thêm 71 dòng.

## 2. Bảng tiêu chí (gộp năm nguồn)

Nguồn số: `metrics.json`, `pooled`. CI: bootstrap cụm theo mã phường mới, B = 10.000, seed 20261014.

| Mã | Ngưỡng | Kết quả | CI 95% | Đạt |
|---|---|---|---|---|
| CV-C1 câu đơn mới (H1) | ≥ 0,90 | 28/32 = 0,875 | 0,750–0,971 | Không |
| CV-C2 tập 2–3 (H1) chứa đáp án | ≥ 0,95 | 40/44 = 0,909 | 0,814–0,978 | Không |
| CV-C3 tập 4–5 (H2) chứa đáp án | ≥ 0,95 | 71/71 = 1,000 (g = 0,846) | không tính được (mọi đơn vị bằng nhau) | Đạt |
| CV-C4 Δ dòng có thông tin ≥ +30, ≥ 10 cụm | H1 | +76 dòng, 71 cụm | | Đạt |
| | H2 | +71 dòng, 24 cụm | | Đạt |
| CV-C5 độ chính xác câu đơn toàn hệ giảm ≤ 0,01 mỗi nguồn | | giảm lớn nhất 0,0068 (A19) | | Đạt |

Chi tiết H1: 76 dòng thêm = 32 câu đơn (26 câu đáp + 6 tập cỡ 1) + 44 tập 2–3 (33 cỡ 2, 11 cỡ 3). Chi tiết H2: 51 tập cỡ 4, 20 tập cỡ 5; K từ 5 đến 12.

## 3. Kết luận

- **H1: NEGATIVE.** C1 và C2 không đạt (0,875 và 0,909 so với 0,90 và 0,95); C4, C5 đạt. Cận dưới CI của C1 là 0,75, CI chứa ngưỡng 0,90 nhưng ước lượng nằm dưới.
- **H2: SUPPORTED_ON_DEV.** C3 và C4 đạt. Hạn chế: g trung bình chỉ 0,846 bit (loại trung bình khoảng 1–2 ứng viên trên mỗi dòng), và 71 dòng chỉ thuộc 24 cụm.

Cả hai kết luận là bằng chứng phát triển (năm nguồn đã dùng phát triển hệ nền), không phải kiểm tra ngoài.

## 4. Theo nguồn (kiểm chuyển giao)

| Nguồn | Dòng chấm | Độ phủ nền | Sau H1 | Sau H1+H2 | H1 thêm (đơn đúng/đơn; tập trúng/tập) | H2 thêm (trúng) | Độ chính xác câu đơn trước → sau |
|---|---:|---:|---:|---:|---|---|---|
| TB729 | 188 | 0,452 (85) | 0,452 (85) | 0,489 (92) | 0 | 7 (7) | 0,944 → 0,944 |
| A15 | 331 | 0,710 (235) | 0,722 (239) | 0,764 (253) | 1/1; 3/3 | 14 (14) | 0,918 → 0,919 |
| A19 | 536 | 0,562 (301) | 0,601 (322) | 0,619 (332) | 7/9; 11/12 | 10 (10) | 0,925 → 0,918 |
| A24 | 875 | 0,569 (498) | 0,603 (528) | 0,633 (554) | 12/14; 13/16 | 26 (26) | 0,905 → 0,903 |
| C1 | 546 | 0,551 (301) | 0,590 (322) | 0,615 (336) | 8/8; 13/13 | 14 (14) | 0,909 → 0,913 |
| **Gộp** | 2.476 | **0,574** (1.420) | **0,604** (1.496) | **0,633** (1.567) | 28/32; 40/44 | 71 (71) | 0,915 → 0,914 |

Lỗi H1 tập trung ở A19 (câu đơn 2 sai, tập 1 trượt) và A24 (2 sai, 3 trượt); 4 câu đơn sai và 4 tập trượt trên toàn bộ. A15, C1 và TB729 không có lỗi đáng kể (mẫu rất nhỏ ở A15, TB729). Không có tham số chọn nên không dùng LOSO; bảng theo nguồn thay thế.

## 5. Độ phủ thông tin

- Trước: 0,5735 (1.420/2.476). Sau H1: 0,6042. Sau H1+H2: 0,6329 (cận trên CV0: 0,6361).
- Độ phủ khi không tính tập 4–5 (chỉ H1): 0,6042.
- Còn cách mục tiêu 0,70 khoảng 6,7 điểm phần trăm.

## 6. Giới hạn

- Dev đã dùng: năm nguồn đã dùng để phát triển hệ nền; chưa có tập kiểm tra ngoài sạch.
- S3 không có dump hình học nên không đưa vào.
- Cỡ mẫu H1 nhỏ (32 câu đơn, 44 tập, 30 và 42 cụm): CI rộng; C1 chưa loại được hiệu ứng thật quanh 0,90.
- H2: hit 71/71 nhưng tập 4–5 mang ít thông tin (g = 0,846); 47/69 dòng ở CV0 dựa vào ứng viên thiếu đa giác. Chưa hiệu chuẩn theo tầng, chưa kiểm ngoài; CI cụm suy biến vì không có lỗi.
- Diễn giải vận hành đã ghi ở mục 5 của [33](33_cv1_declaration.md): lớp chỉ mục giữ bản đóng băng; điểm/số nhà dựng lại theo luồng STREET; tập cỡ 1 tính là câu đơn; dòng H2 gồm cả dòng H1 đã thử mà vẫn rỗng.
- Hệ nền đã bao gồm câu đáp STREET sai (C5 dùng độ chính xác toàn hệ); mức giảm ở A19 (0,0068) gần ngưỡng 0,01.
