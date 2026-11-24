# CV0: cổng đếm không nhãn cho hai hướng tăng độ phủ T2 mới → cũ

Ngày chạy: 24/11/2026. Mã: `scripts/132_cv0_gates.py`, `scripts/132a_cv0_pcrf_spans.py` (runtime neural), `src/evaluation/s5_cv0_gates.py`, `tests/test_s5_cv0_gates.py`.
Số nguồn: `data/interim/sprint05/cv0/gate.json` (SHA-256 `22f52c0a1e5dd70b34e7ab10b3553fb4afbe8ad8c95ee31f855b5f08495b3b34`, file `gate.json.sha256`). Span PhoBERT theo dòng và chi tiết từng dòng chỉ ở `data/interim/sprint05/cv0/` (gitignored).
Chỉ đếm. Không đọc gold: `classify_row` chỉ gọi cho dòng chưa trả lời có tập rỗng; cột `old_text` không được nạp; PhoBERT chỉ nhận chuỗi địa chỉ mới. Câu trả lời: PRIMARY+S1 v6 đã đóng băng (như G0, O1). Cổng khai báo trước (quyết định 34): mỗi hướng >= 30 dòng.
Phạm vi: 5 bộ có dump (TB729, A15, A19, A24, C1) có đủ hình học. S3 (không có dump) chỉ có số span PhoBERT; hình học và hướng 2 chưa tính.

"Không có thông tin" = PRIMARY+S1 không trả câu đơn và không trả tập (set_size = 0). Cơ sở độ phủ tái hiện đúng các báo cáo: A24 498/875 = 0,569; C1 301/546 = 0,551; TB729 0,452; A15 0,710; A19 0,562.

## Kết luận

| Hướng | Số đếm | Cổng | Kết luận |
|---|---|---|---|
| 1. PhoBERT-CRF: dòng chưa có thông tin, pipeline không có đường, mô hình tách TenDuong, tên đường có hình học OSM giao phường mới | 91 dòng (89 cặp mã phường + đường khác nhau); trong đó 86 dòng có >= 30 m trong đa giác một phường cũ ứng viên | >= 30 | PASS |
| 2. Tập 4–5 phường cũ loại được >= 1 ứng viên (bằng chứng hình học hoặc chỉ mục) | 69 dòng (cỡ <= 6: 75) | >= 30 | PASS |

Cận trên độ phủ thông tin (gộp 5 bộ có dump, mọi dòng đạt đều được thêm, chưa tính đúng sai): hiện tại 0,5735; thêm hướng 1: 0,6082; thêm hướng 2 (4–5): 0,6014; thêm cả hai: 0,6361 (cỡ <= 6: 0,6385). Hai hướng không giao nhau (hướng 1 cần dòng không đường, hướng 2 cần dòng có đường).

## Hướng 1: bộ tách PhoBERT-CRF

Mô hình: checkpoint `pcrf_seed42` của đợt đa seed Sprint 4 (nạp qua cùng adapter của script 70, không đổi cấu hình), suy luận CPU trên 1.214 chuỗi mới của các dòng chưa có thông tin (1.212 ok, 2 abstain). Tên đường chuẩn hoá bằng `street_key` (số giữ nguyên). Danh mục đường OSM: catalog của 5 dump, cộng một lượt đọc OSM riêng cho 245 tên PhoBERT tìm thấy mà catalog chưa có (1.435 way, cùng PBF và mốc 30/06/2025).

| Nguồn | Chưa có thông tin | Pipeline không đường | PhoBERT có span TenDuong | Tên có đường OSM | Giao phường mới (cổng) | Chạm ứng viên >= 30 m | Chạm 1 / 2–3 / >= 4 |
|---|---:|---:|---:|---:|---:|---:|---|
| TB729 | 103 | 78 | 5 | 2 | 0 | 0 | 0 / 0 / 0 |
| A15 | 96 | 37 | 33 | 6 | 5 | 5 | 2 / 3 / 0 |
| A19 | 235 | 124 | 84 | 33 | 26 | 24 | 7 / 15 / 2 |
| A24 | 377 | 203 | 117 | 41 | 33 | 31 | 9 / 19 / 3 |
| C1 | 245 | 132 | 100 | 35 | 27 | 26 | 9 / 15 / 2 |
| **Gộp 5 bộ** | 1.056 | 574 | 339 | 117 | **91** | 86 | 27 / 52 / 7 |
| S3 (không dump) | 158 | 47 | 37 | n/a | n/a | n/a | n/a |

Nhận xét:
- Nút thắt không phải mô hình mà là hình học: 339 dòng có span tên đường, nhưng chỉ 117 tên có đường OSM cùng tên (222 không có), và 91 giao phường mới.
- Kiểm tương hợp: ở 482 dòng chưa có thông tin mà pipeline đã có đường, PhoBERT cho cùng tên đường trên 343 dòng (71%); phần lệch là span khác biên (tiền tố, ngõ/hẻm) hoặc nhận nhầm. Số 91 là cận trên chưa trừ nhận nhầm tên đường (span có thể là thôn/khu); cổng chỉ yêu cầu có hình học khớp tên chính xác.
- Trong 91 dòng, 7 dòng đường chạm >= 4 ứng viên (gần như không thu hẹp được); 79 dòng chạm 1–3 ứng viên (có thể ra câu đơn hoặc tập 2–3). Cận trên ở phần đầu dùng 86 dòng chạm >= 1.
- TB729 hầu như không hưởng lợi (5 span trên 78 dòng không đường: thôn/xóm, không phải đường).

## Hướng 2: tập 4–5 phường

Tập bằng chứng của một dòng = (ứng viên đường chạm >= 30 m trong đa giác ứng viên giao phường mới, đệm 50 m) hợp (ứng viên có điểm chỉ mục trên đường) hợp (ứng viên thiếu đa giác cũ, vì không loại được). Phải có ít nhất một ứng viên chạm hoặc có chỉ mục. Đếm khi cỡ tập 4–5 và nhỏ hơn toàn bộ ứng viên.

| Nguồn | Chưa có thông tin, có đường | Có bằng chứng | Cỡ 4–5 và < K | Cỡ 4–6 và < K | Cỡ 2–3 (tham khảo) |
|---|---:|---:|---:|---:|---:|
| TB729 | 25 | 12 | 7 | 9 | 3 |
| A15 | 59 | 33 | 14 | 14 | 10 |
| A19 | 111 | 40 | 8 | 9 | 18 |
| A24 | 174 | 72 | 26 | 28 | 22 |
| C1 | 113 | 43 | 14 | 15 | 16 |
| **Gộp** | 482 | 200 | **69** | 75 | 69 |

Chỉ riêng hình học cho 68 (cỡ <= 6: 74); chỉ mục chỉ đóng góp 1 dòng thêm, vì chỉ có 15 dòng chưa có thông tin còn bằng chứng chỉ mục. Phân bố cỡ tập bằng chứng (200 dòng có bằng chứng): 1: 26, 2: 32, 3: 39, 4: 52, 5: 37, 6: 9, >= 7: 5. Theo nhóm chẩn đoán cũ, 69 dòng là: thiếu đa giác một phần 47, đường chạm >= 4 phường 12, khác 10. Số ứng viên K của các dòng này nằm từ 5 đến 12 (K = 5 chỉ còn cỡ 4).

Giới hạn quan trọng:
- 47/69 dòng thuộc nhóm thiếu đa giác một phần; tập ở đó gồm cả các ứng viên thiếu đa giác (không loại được), nên mức thu hẹp có thật nhưng nhỏ (thường loại 1–2 ứng viên).
- 5 dòng A15, 5 A19, 10 A24, 5 C1 có cỡ tập bằng toàn bộ ứng viên: không tính là có thông tin (đã loại khỏi 69).
- Chưa biết tập có chứa đáp án hay không (không dùng nhãn); mục tiêu quyết định 34 đòi hỏi hiệu chuẩn chứa đáp án >= 0,95 ở bước sau.

## Cận trên độ phủ theo nguồn

| Nguồn | Hiện tại | + Hướng 1 | + Hướng 2 (4–5) | + Cả hai (4–5) | + Cả hai (<= 6) |
|---|---:|---:|---:|---:|---:|
| TB729 | 0,452 | 0,452 | 0,489 | 0,489 | 0,500 |
| A15 | 0,710 | 0,725 | 0,752 | 0,767 | 0,767 |
| A19 | 0,562 | 0,606 | 0,577 | 0,621 | 0,623 |
| A24 | 0,569 | 0,605 | 0,599 | 0,634 | 0,637 |
| C1 | 0,551 | 0,599 | 0,577 | 0,625 | 0,626 |
| Gộp 5 bộ | 0,574 | 0,608 | 0,601 | 0,636 | 0,639 |

Đây là cận trên: giả định mọi dòng đạt cổng đều thành thông tin, bỏ qua dòng đúng/sai và việc hiệu chuẩn có thể từ chối bớt. Mức tăng tối đa khoảng +6,3 điểm phần trăm (từ 0,574 lên 0,636); S3 không tính.

## Đề xuất

1. Cả hai cổng PASS về số đếm, nhưng mức tăng độ phủ tiềm năng nhỏ (+3,5 điểm cho hướng 1, +2,8 điểm cho hướng 2, chưa trừ lỗi). Không đủ để mục tiêu 0,70 nếu chỉ dùng hai hướng này.
2. Hướng 1 đáng làm trước vì độc lập với cơ chế hiện tại (đọc chuỗi mới tốt hơn trình tách luật), nhưng cần kiểm: span TenDuong nhận nhầm thôn/khu, và 71% khớp với đường của pipeline; nên thêm cổng khớp tên chính xác với `street_key` và kiểm LOSO trước khi cho vào pipeline.
3. Hướng 2 phụ thuộc chủ yếu vào ứng viên thiếu đa giác (47/69); thu hẹp thật sự nhỏ. Cần hiệu chuẩn chứa đáp án (>= 0,95) theo tầng (Mondrian) trên dữ liệu đã dùng, rồi tập kiểm tra ngoài mới.
4. Chưa xét S3; muốn tính cần dựng dump hình học S3 (107 dòng tập >= 2 cũng đang chờ ở O1).
5. Hạn chế vận hành: checkpoint nằm sau junction `data/interim`, nên `scripts/132a` phải chạy với `DACN_CODE_ROOT` trỏ tới checkout giữ `data/interim` (mã khoá nạp từ đó, không sửa).
