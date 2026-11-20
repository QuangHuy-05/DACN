# 07. S3: chuẩn bị kiểm tra — bước chuẩn bị

Nguồn đầu vào: `data/interim/sprint05/s3/candidates.csv`. SHA-256 kiểm trước khi đọc: `b9a8cb7fc2848f16d5aa93fd1b2932b216e6373a12eea629aafc5152d510ae7a`, khớp [06](06_s3_transcription.md).

Bộ alias riêng `src/evaluation/s5_province_alias.py` không sửa bộ giải cũ. Phép đếm lại trên `data/interim/annotation/sprint04/c1_rural_s4_v1/candidates.csv` bằng `data/interim/sprint05/s3/count_c1_alias.py`: 670 dòng, thêm 27 dòng phân giải đáp án, mất 0 dòng đã phân giải. Đây là phép đếm trạng thái bộ giải, không chấm lại C1. Kết quả 27 phù hợp giới hạn 10 của [79](../sprint_04/79_c1_vcb_external_results.md).

SHA-256 mã alias: `60ec34d22bf70bf04c877fb72cc5699920089624d2180c87a2fa1a6c6c32ea2e`. Test riêng `python -m unittest tests.test_t2_s3 -v`: 4 test đạt sau bổ sung kiểm tra trùng hai phía.

Toàn repo: 1.184 test, 5 FAIL / 14 ERROR / 9 SKIP; nguồn `data/interim/sprint05/s3/s3_tests.log`. Tên 19 lỗi trùng log mốc `data/interim/agent_logs/c1_score_full_tests_20261116_v1.log`; danh sách đối chiếu nằm trong `data/interim/sprint05/s3/`. Bộ test không xanh.

## Bộ lọc và tầng dự kiến

Nguồn số: `data/interim/sprint05/s3/prepared_v1/label_free_counts.json`, `candidates_parsed.csv`. Thứ tự lọc như C1; một dòng nhận trạng thái đầu tiên thỏa điều kiện. Đáp án ở đây là đơn vị cũ tách từ bản chép, **chưa kiểm mù**, không phải kết quả hệ hay điểm số.

| Trạng thái | Dòng |
|---|---:|
| Tổng | 565 |
| GOLD_NOT_IN_TABLE | 26 |
| GOLD_NOT_PARSED | 2 |
| GOLD_NO_PROVINCE | 1 |
| GOLD_NO_WARD | 12 |
| GOLD_AMBIGUOUS | 1 |
| ADDRESS_CHANGED | 35 |
| NO_NEW_WARD | 4 |
| NEW_WARD_INCONSISTENT | 1 |
| SINGLE_CANDIDATE | 2 |
| OVERLAP_USED_SET | 9 |
| MAIN trước khử trùng | 472 |
| Trùng địa điểm trong MAIN | 4 |
| **MAIN dự kiến** | **468** |

So với TB729, A15, A19, A24, C1 theo từng phía: chuẩn hóa toàn văn, hoặc khóa địa điểm gồm đơn vị hành chính đã phân giải, số nhà và đường theo C1; phía cũ dùng khóa đơn vị cũ. Toàn bộ 565 dòng: 9 trùng phía mới, 9 phía cũ, trong đó 8 trùng cả hai. Trong 9 dòng bị loại ở bước overlap: 9 trùng mới, 8 trùng cũ, 8 trùng cả hai; số hai phía không cộng độc lập. Chỉ dùng bản candidates của các tập trước, SHA trong JSON.

| Tầng | Toàn bộ | MAIN dự kiến |
|---|---:|---:|
| ACB | 396 | 348 |
| KLB | 137 | 90 |
| SHB | 32 | 30 |
| Phường cũ | — | 396 |
| Xã cũ | — | 14 |
| Thị trấn cũ | — | 58 |
| Phường mới | — | 396 |
| Xã mới | — | 70 |
| Đặc khu mới | — | 2 |
| Có đường phía mới | — | 405 |
| Không đường phía mới | — | 63 |

Bộ chính dự kiến có 292 cụm theo mã đơn vị mới; 468 ≥ 450, đạt mục tiêu cỡ mẫu trước kiểm mù. Quy tắc dưới 300 là `UNDERPOWERED`; không áp dụng ở số hiện tại. Tầng xã cũ chỉ 14/468 và chỉ có tính mô tả. Con số có thể đổi sau kiểm mù; không dùng để kết luận tiêu chí hệ.

## Hình học, hash và kiểm thử

`ExternalRun.build_streets` dựng từ lịch sử OSM đến 30/06/2025: 252 khóa tên đường, 229 có hình học, 23 không có; 28.516 way, không loại way do thiếu node. Log: `data/interim/sprint05/s3/prepare_v1.log`. Kiểm tra riêng luật tên đường C1: 463 giữ nguyên, 20 không có trong OSM, 3 biến thể mơ hồ; không có dòng cần rewrite.

| File | SHA-256 |
|---|---|
| `prepared_v1/candidates_parsed.csv` | `5682da4f3aa1bfc8d7fb73a0a44371b84837e76b19d80c8535345846b5497a24` |
| `prepared_v1/label_free_counts.json` | `46ee166cabe5e5cfbb40385a6fffac44c151b3c66f9d11b6e64d33d597848ae2` |
| `s3_streets_s5_v1/streets.csv` | `d3ff3715abc5cac23530aeebaed25bab25b294a0f73af89e1f479d3ecd055752` |
| `s3_streets_s5_v1/build_report.json` | `d2fb54c81720e43570087884697c51009484096a119baec8ba6be47e715ab276` |
| `scripts/121_run_t2_s3.py` | `b3d44f4f0f384ecaa3aa325d937ab01d8e2deb6cf8e6df51cb7b6884cf5d4e1c` |
| `tests/test_t2_s3.py` | `2fd0eaef8a0de7e634ace85868a3caf4d6581e6c7d6c3954023b5566f98e659d` |

Hash đầu vào năm tập và gazetteer ghi trong JSON; danh sách hash đầu ra bước chuẩn bị tại `prepared_v1/sha256.json`. Hash script trong bảng là phiên bản lúc chuẩn bị.

## Câu trả lời đóng băng, không có gold

Chạy `--answers` chỉ với `row_id`, `new_text` và cờ bộ chính đã chuẩn bị; chuẩn hóa alias tỉnh trước bộ tách. PRIMARY+S1 dùng v6; PRIMARY-v3 dùng v7 và luật S1b của [02](02_s3_declaration.md), `tau = 0,15` theo A24. Dựng lại v6/v7 bằng `rebuild_geometry`, `rebuild_row_layers` và cùng hàm suy luận đã dùng cho tái lập tập phát triển trong script 120. Trên 565 dòng S3, kết quả v6 dựng lại lệch **0 dòng** so với đường chạy C1/script 118. Kết quả tái lập phát triển ghi trong manifest: 0 lệch ở cả năm bộ.

Các ô sau là **số lượng câu trả lời**, không phải số đúng. Câu đơn theo lớp không gộp tập một phường; cột tập 1 được ghi riêng.

| Phạm vi | Hệ | Câu đơn theo lớp | Tập ≥ 2 | Tập 1 | Từ chối |
|---|---|---|---:|---:|---:|
| Toàn bộ 565 | PRIMARY+S1 | 227: STREET 208, PLACE 18, B1-BLOCK 1 | 126 | 12 | 200 |
| Toàn bộ 565 | PRIMARY-v3 | 232: STREET 213, PLACE 18, B1-BLOCK 1 | 126 | 14 | 193 |
| Toàn bộ 565 | DEFAULT-MAIN | 554: DEFAULT-MAIN 554 | 0 | 0 | 11 |
| Toàn bộ 565 | REF-A18 | 165: STREET 159, B1 6 | 72 | 0 | 328 |
| Bộ chính 468 | PRIMARY+S1 | 194: STREET 179, PLACE 14, B1-BLOCK 1 | 107 | 9 | 158 |
| Bộ chính 468 | PRIMARY-v3 | 199: STREET 184, PLACE 14, B1-BLOCK 1 | 107 | 11 | 151 |
| Bộ chính 468 | DEFAULT-MAIN | 468: DEFAULT-MAIN 468 | 0 | 0 | 0 |
| Bộ chính 468 | REF-A18 | 140: STREET 134, B1 6 | 59 | 0 | 269 |

Nguồn số và SHA-256 trong `data/interim/sprint05/s3/answers_v1/sha256.json`:

| File | SHA-256 |
|---|---|
| `frozen_outcomes_without_gold.json` | `683fad623b0a26fac044f3f0dd15b67469730185e0d8de9356a5622be20bf47f` |
| `counts.json` | `1ce70e9cd11a6d4726b40c52c06165b83d603ba65042d485bc38224e0888396a` |
| `manifest.json` | `bb8c5a34ebe8ea743bf8dc6fa00c40a05ccc1af1cbcd94a18b320ce3bfe73340` |
| `scripts/121_run_t2_s3.py` lúc chạy answers | `5094afbe5fa467397be16cea73452db4b8e52bd3311213c5df325957e7306854` |

Manifest ghi hash đầu vào, mã, build v6/v7, tham số A24 và kiểm tra tái lập. Log `data/interim/sprint05/s3/answers_v2.log`. Test riêng 4/4 đạt; kiểm S1b ba trường hợp đạt. Toàn repo: 1.186 test, 5 FAIL / 14 ERROR / 9 SKIP (`answers_tests_v1.log`); bộ test không xanh.

## Lệch

Không có lệch đã biết ảnh hưởng quy tắc cỡ mẫu. Chưa có gói kiểm mù hoặc nhãn được chủ dự án xác nhận. Các bộ lọc và số bộ chính là tạm thời trước kiểm mù; chưa chấm.

## Gói kiểm mù S3

Trong bộ chính 468 dòng, hợp các dòng có câu đơn, tập 1 hoặc tập ≥ 2 của PRIMARY+S1 và PRIMARY-v3 là **317** dòng. Trong 151 dòng còn lại lấy ngẫu nhiên **20** dòng bằng `random.Random(20261120)` trên danh sách `row_id` sắp xếp; tổng danh sách kiểm **337** dòng. DEFAULT-MAIN và REF-A18 không tham gia chọn. Không chấm.

Các SHA đáp án trong `answers_v1/sha256.json` được kiểm trước khi chọn. Ảnh dòng PDF và văn bản Shinhan lấy từ nguồn gốc đã kiểm SHA theo `download_log.csv`; dòng tách trang có ảnh các phần. Gói hiển thị bản chép và nguồn, không hiển thị câu trả lời hệ. Manifest ghi SHA từng ảnh.

| File | SHA-256 |
|---|---|
| `check_rows.csv` | `a1caf8631e4117a662fd69ef4b5da79534fae6d5a8bffd24e7057ba8392e72f8` |
| `review.html` | `0accc0fd1cbb8a48ee4862657d32e8c7bb4f0b01c1165229468f9fe509a7bfd7` |
| `manifest.json` | `d0b248aef9a79cdd20ad13e53b198078716392e18a92a127d3c13b901ad50be5` |

Gói: `data/interim/annotation/sprint05/s3_s5_v1/gold_check_v1/`. Tự kiểm hàm JavaScript xuất CSV bằng Node và đọc lại bằng Python: BOM UTF-8, dấu phẩy, ngoặc kép, LF và CRLF trong trường đều đạt. Kiểm 337 thẻ, SHA 323 ảnh đạt. Chưa có kết quả kiểm mù. *(Đoạn này viết lại bằng UTF-8 ngày 21/11/2026 vì bản trước mất dấu; số và SHA giữ nguyên.)*
