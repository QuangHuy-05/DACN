# 15. Kết quả A2 Mondrian

**Kết luận: NEGATIVE.** C1, C2 và C4 đạt; C3 không đạt. Đây là đánh giá phát triển LOSO trên các nguồn đã sử dụng, không phải kiểm tra ngoài. Quy tắc, các ngưỡng và sửa đổi vận hành được chốt tại [14](14_a2_declaration.md) trước khi quyết định.

## Cổng không nhãn

Cổng **PASS**: năm tầng có ít nhất 30 câu trả lời. Số gộp theo `data/interim/sprint05/a2/gate.json`: STREET đơn 930; tập một phường 70; tập khác 595; PLACE đơn 105; B1-BLOCK đơn 30. Tổng 1.730 câu trả lời, trên 2.944 dòng. Từ chối nền không tham gia cổng. Tầng cha và luật thiếu thứ tự ghi trong mục Sửa đổi của khai báo.

## Tiêu chí theo nguồn và gộp

Nguồn toàn bộ bảng: `data/interim/sprint05/a2/metrics.json`; số đếm công khai tại `data/processed/evaluation/sprint05/a2_mondrian_20261122_v1/counts.json`. Cột phủ là A2 trừ nền, tính trên tất cả dòng. C4 so số lỗi A2 với nền cùng dòng.

| Nguồn | C1: đơn đúng/tổng (tỷ lệ) | C2: tập chứa/tổng (tỷ lệ) | C3: thay đổi phủ | C4: lỗi nền → A2 |
|---|---:|---:|---:|---:|
| TB729 | 42/45 (0,933) | 16/16 (1,000) | −24/188 (−0,128) | 4 → 3 |
| A15 | 125/136 (0,919) | 83/86 (0,965) | −13/331 (−0,039) | 13 → 11 |
| A19 | 144/154 (0,935) | 124/127 (0,976) | −20/536 (−0,037) | 14 → 10 |
| A24 | 240/263 (0,913) | 200/206 (0,971) | −29/875 (−0,033) | 30 → 23 |
| C1 | 139/153 (0,908) | 107/114 (0,939) | −34/546 (−0,062) | 18 → 14 |
| S3 | 157/179 (0,877) | 100/107 (0,935) | −24/468 (−0,051) | 25 → 22 |
| Gộp | 847/930 (0,911) | 630/656 (0,960) | −144/2.944 (−0,049) | 104 → 83 |

| Tiêu chí cố định | Kết quả |
|---|---|
| C1 | Đạt: gộp 0,911 ≥ 0,90; 5/6 nguồn ≥ 0,88. S3 đạt 0,877, dưới 0,88. |
| C2 | Đạt: 0,960 ≥ 0,95. |
| C3 | Không đạt: phủ giảm 0,049, quá giới hạn 0,03. Nền 1.730/2.944; A2 1.586/2.944. |
| C4 | Đạt: không nguồn nào tăng số lỗi câu đơn. |

Bootstrap cụm gộp, B = 10.000, seed 20261014: CI 95% câu đơn 0,888–0,931; tập 0,941–0,977; chênh lệch phủ −0,059 đến −0,040. Nguồn: `metrics.json`, các trường `results.pooled.ci`. CI của tập TB729 không xác định theo quy ước hàm thống kê vì mọi kết quả đều giống nhau; không thay bằng khoảng giả.

## Đóng băng và truy nguyên

- SHA-256 `gate.json`: `4c3f9366e3962687b28624956708bb7c0065eaddb5130e6ffd6af1930942b8ff`.
- SHA-256 `decisions.json`: `e3e16258d99dca1274a73285fa4a7d785b96bba26cedf6acdf61821b95416f29`. Quyết định được ghi trước khi nối nhãn nguồn giữ lại để chấm; các nguồn hiệu chuẩn được nạp riêng theo lượt.
- SHA-256 `metrics.json`: `767f95c0584264b148ad851a3f0112a284204eb4c5e16ef1c3844dfa72b318bb`.
- SHA-256 `counts.json` công khai: `9d46d8887c9044e67d49efd9d471030828d5d8880f95f081470c0e8000d20c86`.

## Lệch và giới hạn

Các lựa chọn vận hành đã ghi trước trong mục Sửa đổi của [14](14_a2_declaration.md). Tầng chỉ dùng loại đầu ra và nguồn sinh vì các đặc trưng khác không có biểu diễn đã lưu đồng nhất giữa sáu nguồn. S3 không có thứ tự tỷ lệ chiều dài đã xác định; 24 dòng bị từ chối khi cần hạ cấp, không có dòng mở rộng. Năm nguồn khác chỉ mở rộng khi có ứng viên còn lại đứng đầu duy nhất theo tỷ lệ dương đã lưu. Điều này làm giảm phủ; không thể quy toàn bộ mức giảm cho một nguyên nhân. Nguồn số hành động: `metrics.json`, `results.*.actions`.

Nền S3 là PRIMARY+S1 theo khai báo, không phải PRIMARY-v3 trong báo cáo 13. Tập một phường tính là câu đơn, kể cả A24 và C1; vì vậy số nền của các nguồn này khác bảng PRIMARY tại báo cáo 13. Các cận nhị thức theo tầng không xử lý phụ thuộc cụm và không bảo đảm hiệu năng theo nguồn mới. Các nguồn đã dùng phát triển hệ nền; LOSO không thay thế đánh giá ngoài.

## Kiểm thử

Kiểm thử hàm thuần: `python -m unittest tests.test_s5_mondrian -v`, 3/3 đạt. Toàn repository: 1.198 test, 5 FAIL, 14 ERROR, 9 SKIP; danh sách 19 lỗi trùng log A1 trước đó. Nguồn: `data/interim/sprint05/a2/full_tests.log` và `data/interim/agent_logs/a1_honest_full_tests_20261122.log`. Kiểm chuỗi hai dấu hỏi liên tiếp trong khai báo và báo cáo: 0 ở mỗi tệp.
