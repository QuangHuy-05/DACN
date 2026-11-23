# 27. Khai báo gói G1-BLD: nâng tập 2–3 phường thành câu đơn bằng mật độ toà nhà (trước khi hiện thực)

**Ngày:** 23/11/2026. **Căn cứ:** quyết định 33 của [24](../sprint_04/24_owner_decisions_20261015.md); cổng [26](26_o1_gates.md) (O1-BLD qua: 79 dòng); research [23a](23a_research_gemini_hydrogen.md) (PA3, PA5).

**Tính chất:** bằng chứng phát triển, đánh giá leave-one-source-out (LOSO) trên năm nguồn có dump hình học: TB729, A15, A19, A24, C1. S3 không có dump hình học nên không đưa vào; ghi giới hạn.

## 1. Cơ chế (cố định)

1. **Hệ nền:** PRIMARY+S1 với đa giác `v6`, câu trả lời đã đóng băng. Chỉ xét các dòng hệ nền trả **tập ≥ 2 phường**. Không đổi câu đơn hay từ chối của hệ nền.
2. **Đặc trưng:** toà nhà Google Open Buildings v3, lọc trước: confidence ≥ 0,7, diện tích 15–1.000 m², tâm nằm trong vùng đệm 40 m quanh phần đường OSM (cùng hình học hệ nền dùng) thuộc từng ứng viên trong tập trả lời, trong phường mới. `share(c)` = số toà nhà của ứng viên c / tổng số toà nhà của các ứng viên trong tập. Dùng lại cache `data/interim/sprint05/o1/buildings_filtered.npz`.
3. **Luật nâng:** nếu tổng toà nhà ≥ 20 và `share(top) ≥ θ` thì trả câu đơn là ứng viên `top`; ngược lại giữ tập.
4. **Chọn θ trong LOSO:** với mỗi nguồn giữ lại, trên bốn nguồn còn lại chọn θ nhỏ nhất trong {0,70; 0,75; 0,80; 0,85; 0,90} sao cho độ chính xác của các câu đơn được nâng ≥ 0,91 và có ≥ 10 dòng được nâng; không có θ nào đạt thì không nâng ở nguồn giữ lại. Chỉ dùng nhãn của bốn nguồn huấn luyện.
5. **Mô tả thêm (không dùng chọn):** cùng luật với θ cố định 0,80 trên cả năm nguồn; và biến thể chuẩn hoá theo chiều dài đoạn (toà nhà trên mỗi 100 m).

## 2. Tiêu chí (gộp các lượt LOSO)

| Mã | Tiêu chí |
|---|---|
| BLD-C1 | Độ chính xác câu đơn được nâng ≥ 0,90 (cận dưới Wilson một phía 95% báo kèm) |
| BLD-C2 | ≥ 30 dòng được nâng (gộp) |
| BLD-C3 | Số lỗi đơn tăng thêm ≤ 10% số câu đúng tăng thêm |
| BLD-C4 | Độ chính xác câu đơn toàn hệ của mỗi nguồn không giảm quá 0,01 |

Đạt cả bốn thì `SUPPORTED_ON_DEV`; ngược lại `NEGATIVE`. CI bootstrap cụm B = 10.000, seed `20261014`.

## 3. Thứ tự

Tính đặc trưng không nhãn và lưu kèm SHA → chọn θ và quyết định LOSO, lưu kèm SHA trước khi nối nhãn của nguồn giữ lại → chấm → báo cáo `28_g1_bld_results.md`.

## 4. Giới hạn

- Năm nguồn đều đã dùng phát triển hệ nền; LOSO chỉ giảm rủi ro lạc quan.
- Mật độ toà nhà phản ánh nơi đông nhà, không phải vị trí số nhà; có thể sai khi địa điểm nằm ở đoạn thưa nhà.
- Open Buildings có sai số nhận dạng (confidence 0,6–1,0); ngưỡng lọc cố định trước.

## 5. Sửa đổi (diễn giải vận hành, ghi trước khi nối nhãn; 23/11/2026)

Các mục dưới đây không đổi cơ chế ở mục 1. Chúng chỉ chốt chỗ khai báo chưa có luật. Ghi trước khi chạy `--decide` và `--score`.

1. **Đặc trưng theo dòng:** đếm toà nhà theo từng ứng viên trong `set_keys` (cùng hình học và cùng gán "ứng viên có đoạn đường gần nhất" của gói O1), kèm chiều dài đoạn đường của ứng viên (mét). Ứng viên không có đa giác hoặc không có đoạn đường trong phường mới có số đếm 0. Dòng không có đoạn nào của bất kỳ ứng viên thì không có đặc trưng và không được nâng.
2. **Đồng hạng:** nếu hai ứng viên cùng có số toà nhà lớn nhất thì không nâng.
3. **Tổng ≥ 20:** tính trên số toà nhà thô, cả ở biến thể chuẩn hoá.
4. **Biến thể chuẩn hoá:** mật độ `d(c)` = số toà nhà của c chia (chiều dài đoạn của c / 100 m). `share_norm(c)` = `d(c)` / tổng `d`. Ứng viên top theo `d`. Cùng cổng tổng ≥ 20 và θ = 0,80 cố định. Chỉ mô tả, không dùng để chọn.
5. **Độ chính xác khi chọn θ:** trên các dòng huấn luyện có đặc trưng, thoả luật nâng tại θ, đúng khi khoá `top` bằng `gold` (khoá phường mới trong `scored_rows.json`). `gold` ngoài tập ứng viên tính là sai.
6. **Hệ nền câu đơn:** dòng v6 có `answered = 1`; đúng khi `key` bằng `gold`. Dòng được nâng cộng vào tập câu đơn của nguồn đó. BLD-C4: độ chính xác câu đơn của nguồn = đúng / số câu đơn; mức giảm = nền trừ mới; đạt khi ≤ 0,01.
7. **BLD-C3:** "lỗi đơn tăng thêm" = số dòng nâng sai; "câu đúng tăng thêm" = số dòng nâng đúng.
8. **Wilson một phía 95%:** cận dưới với z = 1,6449. CI bootstrap cụm theo cặp (nguồn, `cluster`) của dòng nâng, hai phía 95% theo phân vị 2,5 và 97,5.
9. **Thứ tự nhãn trong `--decide`:** hàm chọn θ chỉ nhận nhãn của bốn nguồn huấn luyện (từ điển nhãn đã loại nguồn giữ lại, kiểm bằng test). Nguồn nào cũng là nguồn huấn luyện của bốn lượt khác, nên một lượt chạy đọc nhãn của cả năm nguồn, nhưng mỗi quyết định chỉ dùng nhãn của nguồn không giữ lại. Quyết định lưu kèm SHA trước `--score`; `--score` kiểm SHA rồi mới đọc nhãn nguồn giữ lại.
10. **Trùng cặp (mã phường, đường) giữa các nguồn:** chỉ báo số dòng nâng của nguồn giữ lại có cặp trùng với dòng đủ điều kiện ở nguồn huấn luyện. Không loại. Ghi là giới hạn.
11. **Gộp:** BLD-C1..C3 gộp năm lượt LOSO. BLD-C4 xét từng nguồn theo lượt của nó. Mô tả θ = 0,80 và biến thể báo trên cả năm nguồn, không vào kết luận.
12. **Kiểm đầu vào:** SHA-256 của file câu trả lời đóng băng so với `answers_manifest.json`, và SHA của năm dump so với `input_sha256` của manifest. Sai thì dừng.
