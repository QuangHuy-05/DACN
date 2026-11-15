# 70. B0 — Gộp A24 vào tập phát triển và thước đo bổ sung

**Ngày:** 15/11/2026. **Lần chạy:** 4; sửa theo review lần 5. **Trạng thái:** `MATCH`.

Phép thử ghi WSL đã thành công; file thử đã xoá. Không commit, không đổi hệ hoặc tham số. Nguồn kết quả: `data/interim/evaluation/b0_dev_pooled_v2_20261112/`.

## 1. Lệnh và thời gian

Mọi lệnh Python gọi qua `wsl.exe -e bash -lc`, tại worktree, trong `~/.venv_dacn`. Đặt `PYTHONIOENCODING=utf-8` và `PYTHONDONTWRITEBYTECODE=1`. Không cài thư viện.

| Lệnh Python trong WSL | Thời gian | Log trong `data/interim/agent_logs/` |
| --- | --- | --- |
| `python -u -m scripts.111_build_t2_dev_pooled_v2 --dump-a24 --polygons v6` | 766.330 giây | `b0_b1_run4_dump_v6.log` |
| `python -u -m scripts.111_build_t2_dev_pooled_v2 --dump-a24 --polygons v4` | 1004.886 giây | `b0_b1_run4_dump_v4.log` |
| `python -m scripts.111_build_t2_dev_pooled_v2 --check-a24` | 6.592 giây | `b0_b1_run4_check_a24.log` |
| `python -m scripts.111_build_t2_dev_pooled_v2 --pooled-summary` | 2.250 giây | `b0_b1_run4_pooled_summary.log` |
| `python -m scripts.111_build_t2_dev_pooled_v2 --extra-metrics` | 5.285 giây | `b0_b1_run4_extra_metrics.log` |

## 2. Kiểm tái lập A24

Đọc tham số từ outcome không nhãn đã đóng băng và đối chiếu manifest run `data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2/`. Bước dựng dump so toàn bộ outcome không nhãn với bản đóng băng. `--check-a24` giải lại bốn hệ từ lớp trong hai dump, so từng dòng với outcome đóng băng và so số chấm với báo cáo [66](66_a24_final_reserve_results.md).

| Hệ | Đơn | Đúng | Sai | Tập ≥ 2 | Chứa đáp án | Tập 1 | Chứa đáp án |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PRIMARY | 292 | 264 | 28 | 181 | 175 | 25 | 23 |
| REF-A18 | 240 | 216 | 24 | 130 | 129 | 0 | 0 |
| REF-A21 | 250 | 224 | 26 | 136 | 131 | 20 | 18 |
| SAFE | 282 | 256 | 26 | 181 | 175 | 25 | 23 |

Bộ chính: 875 dòng. Dòng lệch: 0. Kết quả: **trùng hoàn toàn**. Nguồn: `check_a24.json`. Không thay kết luận A24.

## 3. Tập phát triển gộp

| Bộ | Dòng chính | Cụm mã phường mới | Cluster lưu sẵn | Dòng thiếu mã |
| --- | --- | --- | --- | --- |
| TB729 | 188 | 122 | 124 | 3 |
| A15 | 331 | 194 | 194 | 0 |
| A19 | 536 | 365 | 365 | 0 |
| A24 | 875 | 533 | 533 | 0 |
| POOLED | 1930 | 795 | 796 | 3 |

| Cặp bộ | Cụm trùng |
| --- | --- |
| tb729:a15 | 23 |
| tb729:a19 | 45 |
| tb729:a24 | 44 |
| a15:a19 | 121 |
| a15:a24 | 157 |
| a19:a24 | 175 |

Có 290 mã phường xuất hiện ở ít nhất hai bộ. Dòng vẫn giữ định danh theo bộ; cụm được hợp theo mã phường mới. Nguồn: `pooled_summary.json`.

Giới hạn so với giả định mọi cluster là mã phường: dump TB729 cũ có 3 dòng scored thiếu code; 122 mã phường nhưng 124 giá trị cluster lưu sẵn. Ba bộ cũ gộp có 510 mã phường và 511 cluster lưu sẵn. Không suy đoán hoặc gán mã cho phần thiếu; bảng giao nhau chỉ dùng mã có thật. Không sửa dump nguồn.

## 4. Ba thước đo mô tả

PRIMARY dùng tham số A24 đã đóng băng. Đây là mô tả trên tập đã dùng, không phải kết quả kiểm tra ngoài mới hoặc ngoài fold. Câu sai và từ chối đóng góp 0 bit. Chuẩn hoá bỏ dòng có một ứng viên.

Ngoại lệ dữ liệu thật: 3 dòng TB729 thiếu mã cũng có tập ứng viên rỗng (C=0). Dừng tính g/log2(C) ở ba dòng này vì mẫu số không xác định; không suy đoán ứng viên hoặc thay mẫu số. Trung bình chuẩn hoá tập gộp chỉ tính 1.927 dòng có C>1. Trung bình g vẫn tính 1.930 dòng: ba dòng này là từ chối nên g=0 theo định nghĩa. A24 không có ngoại lệ này. Nguồn: `extra_metrics.json/input_limits`.

| Bộ | Dòng | Trung bình bit g | Trung bình g/log2(C) | Dòng chuẩn hoá | Câu sai (đơn/tập) | Từ chối |
| --- | --- | --- | --- | --- | --- | --- |
| A24 | 875 | 0.830844 | 0.404043 | 875 | 36 | 377 |
| POOLED | 1930 | 0.888430 | 0.426323 | 1927 | 73 | 811 |

Bảng 2×2 chỉ xét câu trả lời đơn; DEFAULT-MAIN đúng khi khoá mặc định bằng đáp án:

| Bộ | Hệ đúng / DEFAULT đúng | Hệ đúng / DEFAULT sai | Hệ sai / DEFAULT đúng | Hệ sai / DEFAULT sai | Tổng đơn |
| --- | --- | --- | --- | --- | --- |
| A24 | 107 | 157 | 11 | 17 | 292 |
| POOLED | 261 | 365 | 23 | 35 | 684 |

Phân tầng theo `kind`; STREET và STREET_LANE có đường, NO_STREET không có đường:

| Bộ | Kind | Dòng | Đơn | Tập | Có thông tin | Độ phủ |
| --- | --- | --- | --- | --- | --- | --- |
| A24 | NO_STREET | 240 | 29 | 8 | 37 | 0.154167 |
| A24 | STREET | 632 | 262 | 198 | 460 | 0.727848 |
| A24 | STREET_LANE | 3 | 1 | 0 | 1 | 0.333333 |
| POOLED | NO_STREET | 536 | 86 | 11 | 97 | 0.180970 |
| POOLED | NO_WARD | 3 | 0 | 0 | 0 | 0.000000 |
| POOLED | STREET | 1382 | 594 | 423 | 1017 | 0.735890 |
| POOLED | STREET_LANE | 9 | 4 | 1 | 5 | 0.555556 |

Phân tầng tỉnh dùng `province_key` sẵn có để gộp tiền tố/case, không tạo alias. Bảng dưới dùng tên tỉnh mới công khai, lấy từ khóa tỉnh của dump (viết hoa để hiển thị); không dùng mã phường thay mã tỉnh:

| Bộ | Tên tỉnh mới | Dòng | Đơn | Tập | Có thông tin | Độ phủ |
| --- | --- | --- | --- | --- | --- | --- |
| A24 | An Giang | 25 | 12 | 4 | 16 | 0.640000 |
| A24 | Bắc Ninh | 40 | 17 | 3 | 20 | 0.500000 |
| A24 | Cà Mau | 22 | 2 | 6 | 8 | 0.363636 |
| A24 | Cần Thơ | 22 | 10 | 3 | 13 | 0.590909 |
| A24 | Gia Lai | 16 | 6 | 3 | 9 | 0.562500 |
| A24 | Huế | 5 | 1 | 1 | 2 | 0.400000 |
| A24 | Hà Nội | 120 | 55 | 24 | 79 | 0.658333 |
| A24 | Hà Tĩnh | 7 | 3 | 1 | 4 | 0.571429 |
| A24 | Hưng Yên | 19 | 3 | 3 | 6 | 0.315789 |
| A24 | Hải Phòng | 20 | 2 | 4 | 6 | 0.300000 |
| A24 | Hồ Chí Minh | 196 | 91 | 67 | 158 | 0.806122 |
| A24 | Khánh Hòa | 13 | 3 | 1 | 4 | 0.307692 |
| A24 | Lâm Đồng | 13 | 5 | 5 | 10 | 0.769231 |
| A24 | Lạng Sơn | 10 | 3 | 0 | 3 | 0.300000 |
| A24 | Nghệ An | 32 | 5 | 4 | 9 | 0.281250 |
| A24 | Ninh Bình | 20 | 6 | 3 | 9 | 0.450000 |
| A24 | Phú Thọ | 32 | 3 | 10 | 13 | 0.406250 |
| A24 | Quảng Ngãi | 5 | 1 | 2 | 3 | 0.600000 |
| A24 | Quảng Ninh | 39 | 10 | 9 | 19 | 0.487179 |
| A24 | Quảng Trị | 13 | 5 | 5 | 10 | 0.769231 |
| A24 | Sơn La | 4 | 0 | 1 | 1 | 0.250000 |
| A24 | Thanh Hóa | 19 | 4 | 3 | 7 | 0.368421 |
| A24 | Thái Nguyên | 24 | 5 | 9 | 14 | 0.583333 |
| A24 | Tuyên Quang | 12 | 1 | 0 | 1 | 0.083333 |
| A24 | Tây Ninh | 16 | 4 | 4 | 8 | 0.500000 |
| A24 | Vĩnh Long | 24 | 4 | 2 | 6 | 0.250000 |
| A24 | Điện Biên | 5 | 1 | 0 | 1 | 0.200000 |
| A24 | Đà Nẵng | 32 | 11 | 16 | 27 | 0.843750 |
| A24 | Đắk Lắk | 27 | 6 | 5 | 11 | 0.407407 |
| A24 | Đồng Nai | 25 | 7 | 6 | 13 | 0.520000 |
| A24 | Đồng Tháp | 18 | 6 | 2 | 8 | 0.444444 |
| POOLED | An Giang | 54 | 25 | 13 | 38 | 0.703704 |
| POOLED | Bắc Ninh | 46 | 19 | 5 | 24 | 0.521739 |
| POOLED | Cao Bằng | 4 | 0 | 0 | 0 | 0.000000 |
| POOLED | Cà Mau | 24 | 2 | 7 | 9 | 0.375000 |
| POOLED | Cần Thơ | 51 | 21 | 6 | 27 | 0.529412 |
| POOLED | Gia Lai | 39 | 13 | 12 | 25 | 0.641026 |
| POOLED | Huế | 23 | 7 | 8 | 15 | 0.652174 |
| POOLED | Hà Nội | 429 | 172 | 62 | 234 | 0.545455 |
| POOLED | Hà Tĩnh | 8 | 3 | 1 | 4 | 0.500000 |
| POOLED | Hưng Yên | 40 | 9 | 8 | 17 | 0.425000 |
| POOLED | Hải Phòng | 77 | 16 | 11 | 27 | 0.350649 |
| POOLED | Hồ Chí Minh | 441 | 238 | 127 | 365 | 0.827664 |
| POOLED | Khánh Hòa | 20 | 4 | 3 | 7 | 0.350000 |
| POOLED | Lai Châu | 5 | 0 | 2 | 2 | 0.400000 |
| POOLED | Lào Cai | 15 | 2 | 5 | 7 | 0.466667 |
| POOLED | Lâm Đồng | 38 | 13 | 12 | 25 | 0.657895 |
| POOLED | Lạng Sơn | 12 | 3 | 0 | 3 | 0.250000 |
| POOLED | Nghệ An | 39 | 10 | 5 | 15 | 0.384615 |
| POOLED | Ninh Bình | 40 | 10 | 8 | 18 | 0.450000 |
| POOLED | Phú Thọ | 54 | 4 | 21 | 25 | 0.462963 |
| POOLED | Quảng Ngãi | 21 | 6 | 8 | 14 | 0.666667 |
| POOLED | Quảng Ninh | 51 | 13 | 13 | 26 | 0.509804 |
| POOLED | Quảng Trị | 24 | 6 | 12 | 18 | 0.750000 |
| POOLED | Sơn La | 4 | 0 | 1 | 1 | 0.250000 |
| POOLED | Thanh Hóa | 38 | 4 | 4 | 8 | 0.210526 |
| POOLED | Thái Nguyên | 28 | 7 | 10 | 17 | 0.607143 |
| POOLED | Tuyên Quang | 12 | 1 | 0 | 1 | 0.083333 |
| POOLED | Tây Ninh | 50 | 14 | 10 | 24 | 0.480000 |
| POOLED | Vĩnh Long | 40 | 10 | 2 | 12 | 0.300000 |
| POOLED | Điện Biên | 5 | 1 | 0 | 1 | 0.200000 |
| POOLED | Đà Nẵng | 62 | 20 | 31 | 51 | 0.822581 |
| POOLED | Đắk Lắk | 29 | 6 | 6 | 12 | 0.413793 |
| POOLED | Đồng Nai | 57 | 11 | 17 | 28 | 0.491228 |
| POOLED | Đồng Tháp | 50 | 14 | 5 | 19 | 0.380000 |

Nguồn toàn bộ mục 4: `extra_metrics.json`. Độ phủ thông tin tính cả tập 1 phường theo sửa đổi A24.

## 5. SHA-256 dump mới

| Dump | SHA-256 |
| --- | --- |
| `v6/dump_a24.pkl` | `a25ccbfe5a6e17685ca8ac1ac18ce3a6d686321148be409d024174357d04dc96` |
| `v4/dump_a24.pkl` | `cbf86bf206e4fb275ca58ddf9510e6a34bc6f5aaed709c8110129569474306d9` |

Dump chứa địa chỉ và hình học nên chỉ nằm trong `data/interim/`; không phát hành sang `data/processed/`.

## 6. Sửa lỗi lần trước và giới hạn

- Bỏ lời gọi `_patch_108(v4)`: script 109 không khai báo khoá v4. Script 111 gọi runner A24 với hai lớp vốn có của nó.
- Chụp hình học theo từng variant ngay khi dựng xong. Runner cũ giữ trạng thái v4 cuối vòng lặp; dùng trạng thái đó cho dump v6 là sai.
- Dùng tham số đã đóng băng thay vì chạy lại chọn tham số. `--check-a24` giải lại từ dump và đối chiếu từng dòng, không chỉ đọc số chấm đã lưu.
- Sửa thông báo số dòng scored trước đây luôn in 0. Thêm lệnh tính ba thước đo còn thiếu.
- Lần gọi check đầu gặp lỗi tham chiếu B1_PREFIX trong helper mới; sửa sang hằng số của runner A24 và thêm test nhánh không có đường. Log lỗi: `b0_b1_run4_check_a24_initial_error.log`.
- Không đổi schema benchmark, gold, split, luật suy luận, script 103/104/108/109/110, tracker, README hay AGENTS.

Các sửa trên xử lý lỗi mã cũ để thực hiện đúng đặc tả. Không có điều chỉnh sau khi xem đáp án.

## 7. Kiểm thử

Nhóm bắt buộc: `python -m unittest tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve tests.test_t2_a21_dev tests.test_t2_x6_polygons -v`: **39 PASS**, 2.668 giây. Kết quả chi tiết trong `b0_b1_run4_tests.log`. Có test tổng hợp cho chẩn đoán 113 và kiểm tra resolver không truy cập `gold`, `gold_status`.

Toàn repo lần 5: `python -m unittest discover -s tests -v`: **1029 test, 5 FAIL, 14 ERROR, 9 SKIP**, 45.791 giây theo unittest. Log đầy đủ: `data/interim/agent_logs/b0_b1_run5_full_tests_verified.log` (có dòng `Ran` và `FAILED`).

Đã so tên từng FAIL/ERROR với log lần 4 có tổng kết `b0_b1_run4_full_tests_before_quality_gate_fix.log` (1022 test, 5 FAIL, 14 ERROR, 9 SKIP, 67.957 giây). Tập 19 tên lỗi trùng hoàn toàn; cũng trùng lần chạy nền đầu phiên 5. Đây vẫn là các lỗi hash/nguồn dữ liệu/checkpoint và runtime cục bộ đã có; không có lỗi mới do gói này. Bằng chứng: `b0_b1_run5_test_comparison.json`. Log `b0_b1_run4_full_tests_final.log` bị cắt trước tổng kết nên không dùng làm nguồn cho con số 75.211 giây trước đây.

Nhóm bắt buộc sau sửa: 46 test PASS; `b0_b1_run5_tests_final.log`. Các test mới kiểm khóa (loại, tên), bảng độ nhạy N10b, loại SAME_SITE, parity, khác dòng/mã phường, nhãn truy vấn không truy cập và neo gần nhất xung đột. Không sửa evidence hoặc manifest để làm test toàn repo xanh.

## 8. Phạm vi và kiểm tra đầu ra

Hai dump không bị ghi đè; thử ghi lại v6 bị REFUSED (log `b0_b1_run4_refuse_existing.log`). SHA-256 script 103/104/108/109/110 khớp đầu phiên. CSV B1 có 793 dòng, chẩn đoán có 875 dòng; cả hai có BOM UTF-8 và 0 trùng khoá (dataset,row_id). Nguồn: `data/interim/agent_logs/b0_b1_run4_output_checks.json`.

Git status có thay đổi đồng thời ngoài thao tác phiên này ở các file 73a/73b/73c/74 và trạng thái 73p. Không sửa, xoá, khôi phục hoặc commit các file đó. Các file do phiên này ghi chỉ thuộc danh sách được giao.
