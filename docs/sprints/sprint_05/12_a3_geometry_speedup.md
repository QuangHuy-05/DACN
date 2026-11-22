# A3 — Tăng tốc dựng hình học

## Phạm vi và cách làm

Đường chạy mới dùng lại logic dựng lớp và giải quyết của S1. Nó thay tạm `street_lengths` trong tiến trình riêng; không sửa script 120, script 121 hay các module T2 cũ. Cache lưu buffer của đa giác theo WKB, bán kính và tâm chiếu; các dòng và hai phiên bản dùng chung cache trong mỗi tiến trình. Cache có giới hạn và loại mục ít dùng khi đầy. Shapely 2.1.2 chuẩn bị đa giác vùng lân cận và kiểm tra giao theo vector. Thứ tự đường và phép giao lấy chiều dài được giữ nguyên. Nguồn: `src/evaluation/s5_geom_cache.py`, `scripts/122_fast_geometry.py`, môi trường `~/.venv_dacn`.

## Đối chiếu không dùng gold

Trước khi chạy, SHA-256 của `answers_without_gold.json` khớp `8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893`. So từng câu trả lời trên biểu diễn JSON; không làm tròn hoặc dùng ngưỡng sai số. Các tập và số dòng dưới đây lấy từ `data/interim/sprint05/a3_speed/equivalence.json`.

| Tập | Số dòng mỗi phiên bản | Lệch v6 | Lệch v7 |
|---|---:|---:|---:|
| TB729 | 188 | 0 | 0 |
| A15 | 331 | 0 | 0 |
| A19 | 536 | 0 | 0 |
| A24 | 875 | 0 | 0 |
| C1 | 546 | 0 | 0 |
| Tổng | 2.476 | 0 | 0 |

Lần kiểm tra đầu báo sai khác do so `tuple` Python với mảng JSON. Đối chiếu chính v6 gốc xác nhận hai biểu diễn khác kiểu; chuyển kết quả Python qua JSON trước khi so thì không còn khác. Nguồn: `fast_tb729.log` và `fast_tb729_final.log` trong thư mục A3. Không dùng gold để xử lý khác biệt này.

## Thời gian

Thời gian là giây thực tế theo `perf_counter`. Bảng đo riêng bước `rebuild_row_layers`, cộng v6 và v7; thời gian nạp, dựng hình học theo phường và giải quyết được lưu riêng trong JSON. Các phép chạy đồng thời, nên tỷ số chỉ tham khảo, không phải benchmark cô lập. Nguồn: `baseline_timing.json` và `equivalence.json` trong `data/interim/sprint05/a3_speed/`.

| Tập | Gốc | Nhanh | Gốc / nhanh |
|---|---:|---:|---:|
| TB729 | 2,39 | 1,51 | 1,58 lần |
| A15 | Chưa đo | 102,50 | Chưa có |
| A19 | Chưa đo | 262,75 | Chưa có |
| A24 | 853,01 | 452,97 | 1,88 lần |
| C1 | Chưa đo | 431,32 | Chưa có |

Mốc A24/v6 riêng: gốc 483,45 giây, nhanh 223,50 giây, khoảng 2,16 lần. A24/v7: gốc 369,56 giây, nhanh 229,47 giây, khoảng 1,61 lần. Nguồn: `baseline_a24.json` và `fast_a24.json` trong thư mục A3. Chưa suy ra hệ số cho các tập không có mốc gốc.

## Kiểm thử và giới hạn

`tests/test_s5_geom_cache.py`: 2 test đạt. Kiểm thử toàn repo: 1.190 test, 5 FAIL, 14 ERROR, 9 SKIP; số lỗi khớp mốc môi trường được cung cấp, không khẳng định nguyên nhân từng lỗi đã được xác minh. Nguồn: `unittest_final.log` trong thư mục A3.

Đối chiếu chỉ chứng minh các trường câu trả lời đã đóng băng trên tập phát triển này, không chứng minh các giá trị hình học trung gian luôn bằng nhau trên mọi dữ liệu. Cache tồn tại trong từng tiến trình, không chia sẻ giữa các tập chạy riêng. Việc so thời gian có tải đồng thời và chỉ có một lượt đo mỗi cấu hình. Không thay đổi nhãn, gold hoặc tập chia.
