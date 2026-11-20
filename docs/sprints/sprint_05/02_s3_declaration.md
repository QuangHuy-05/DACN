# 02. Khai báo trước tập kiểm tra S3 (chủ dự án duyệt 20/11/2026, quyết định 29)

**Ngày:** 20/11/2026. **Căn cứ:** quyết định 27, 28 của [24](../sprint_04/24_owner_decisions_20261015.md); dò nguồn [01c](01c_s3_scouting.md); khung của C1 [R4-74] và A24 [R4-65].

**Tính chất:** khai báo nguồn, lấy mẫu, bộ lọc, hệ, tiêu chí và thứ tự **trước khi chép** bất kỳ dòng nào. Hệ ứng viên PRIMARY-v3 được chốt ở một sửa đổi sau, nhưng sửa đổi đó phải có **trước khi chạy hệ** trên S3.

## 1. Nguồn và mẫu

| Mã | Tài liệu | Dòng thô ước tính | Xã cũ ước tính |
|---|---|---:|---:|
| S3-ACB | ACB, thông báo cập nhật địa chỉ mạng lưới, 17/07/2025, PDF 32 trang | 396 | 18/396 |
| S3-KLB | Kienlongbank, danh sách 134 đơn vị kinh doanh, PDF 16 trang | 127 | 8–14/127 |
| S3-SHB | Shinhan, thông báo thay đổi địa chỉ chi nhánh, 22/07/2025, HTML | 32 | chưa đếm |

Nguồn: [01c](01c_s3_scouting.md), `data/interim/sprint05/s3/source_catalog.csv`. File gốc ở `data/raw/sprint05_s3_rural/`, có SHA-256 trong `download_log.csv`.

- **Chép toàn bộ**, không rút trang: mỗi tài liệu dưới 50 trang. Tổng khoảng 555 dòng thô.
- **Không gồm BIDV** (quyết định 28). Không thêm nguồn sau khi đã chạy hệ.
- **Tính chất quần thể:** chủ yếu là địa chỉ đô thị (xã cũ khoảng 6–7%). S3 **không kiểm chứng** nông thôn; kết quả tầng xã, nếu có, chỉ để mô tả.

## 2. Tách, đáp án, bộ lọc

- Bộ tách và luật đáp án giữ như A24/C1 (`src/evaluation/t2_external_bank.py`). Đáp án lấy từ địa chỉ cũ của tài liệu, không lấy từ OSM.
- Bộ lọc giữ như A24/C1: `GOLD_*`, `ADDRESS_CHANGED`, `NO_NEW_WARD`, `NEW_WARD_INCONSISTENT`, `SINGLE_CANDIDATE`, một dòng mỗi địa điểm.
- `OVERLAP_USED_SET` mở rộng thành TB729 + A15 + A19 + A24 + C1. Theo review C1, bộ lọc này so **cả phía cũ và phía mới**: trùng địa chỉ cũ chuẩn hoá cũng bị loại. Báo riêng số dòng bị loại theo từng phía.
- **Bộ giải tỉnh viết tắt:** trước khi chép, sửa bộ giải đáp án để nhận "HCM", "TP.HCM", "TPHCM", "HN" (C1 mất 27 dòng TP.HCM vì lỗi này [R4-79 mục 8]). Sửa trên tập phát triển, có test, đóng băng trước khi chạy hệ trên S3.

## 3. Cỡ mẫu và luật dừng

- **Mục tiêu:** bộ chính ≥ 450 dòng. Tỷ lệ lọc của A24 (875/972) và C1 (546/670) cho ước tính khoảng 450–500 dòng.
- Dưới 300 dòng bộ chính: gắn `UNDERPOWERED` trước khi chấm, không thu thêm.
- Dưới 150 câu đơn của hệ chính: C1 và C4 gắn `UNDERPOWERED` (như A24).

## 4. Hệ

- **PRIMARY+S1 (tham chiếu, đóng băng):** đúng hệ đã chấm ở A24 và C1, với tập 1 phường tính là câu đơn [R4-82]. Hệ này luôn được chạy.
- **PRIMARY-v3 (hệ chính):** PRIMARY+S1 cộng các lớp S1 (đa giác theo nghị quyết các tỉnh) và S2 (thôn → xã cũ) **đạt tiêu chí trên tập phát triển 5 bộ**. Nếu không lớp nào đạt, PRIMARY-v3 = PRIMARY+S1, và S3 chỉ đo khả năng chuyển giao của hệ hiện có.
- **Đối chiếu (mô tả):** DEFAULT-MAIN, REF-A18.
- Tham số của mọi hệ chọn trên tập phát triển 5 bộ (2.476 dòng), không chọn trên S3.

## 5. Tiêu chí (hệ chính)

Giữ C1–C5 của A24 [R4-65 mục 3]: C1 cận dưới CI cụm của độ chính xác câu đơn ≥ 0,80; C2 tập ≥ 2 phường chứa đáp án ≥ 0,95 và cận dưới CI ≥ 0,90; C3 độ phủ thông tin ≥ 0,45; C5 ≥ 150 câu đơn.

**C4 đổi đối chứng:** so PRIMARY-v3 với PRIMARY+S1 (thay cho REF-A18). Số dòng có thông tin phải tăng, với kiểm định đổi dấu theo cụm p < 0,05, và số lỗi đơn tăng thêm không quá 10% số câu đúng tăng thêm. Nếu PRIMARY-v3 = PRIMARY+S1 thì C4 ghi `NOT_APPLICABLE`.

Thêm phần mô tả, khai báo trước: độ phủ và độ chính xác theo tầng xã/phường và có đường/không đường; ba thước đo của B0; tách theo nguồn ACB/KLB/SHB.

## 6. Thứ tự bắt buộc

1. Chủ dự án duyệt khai báo này.
2. Sửa bộ giải tỉnh viết tắt trên tập phát triển (mục 2), có test.
3. Chép toàn bộ ba tài liệu vào `data/interim/sprint05/s3/` (gitignored), kèm SHA-256. Người chép **không** tham gia S1, S2. Implementer S1, S2 **không đọc** thư mục này.
4. Dựng `candidates.csv`, đếm không nhãn (bộ chính ước tính, tầng). Sửa đổi chốt PRIMARY-v3 sau khi S1, S2 kết thúc.
5. Chạy các hệ chỉ trên địa chỉ mới, đóng băng câu trả lời kèm SHA-256.
6. Kiểm mù: chủ dự án **tick từng dòng**. Danh sách kiểm gồm mọi dòng có câu đơn hoặc tập của PRIMARY+S1 hoặc PRIMARY-v3, cộng 20 dòng ngẫu nhiên (seed `20261120`). DEFAULT-MAIN **không** vào danh sách, khác C1 [R4-79 mục 8].
7. Chấm một lần. Sau đó S3 thành tập phát triển.

## 7. Giới hạn đã biết

- Cùng loại nguồn ngân hàng với A15, A19, A24, C1, và nghiêng về đô thị.
- Ngân hàng tự ánh xạ phường mới, có thể là đích mặc định [R4-47].
- Ba nguồn có cỡ rất khác nhau (ACB chiếm khoảng 70%). Báo theo nguồn và gộp.

## 8. Sửa đổi 1 (20/11/2026): chốt PRIMARY-v3, trước khi chạy hệ trên S3

**Căn cứ:** kết quả lớp S1 [05](05_s1_results.md) (`NEGATIVE`, chỉ trượt S1-C2: tập mới 39/42); quyết định 30 của [24](../sprint_04/24_owner_decisions_20261015.md).

**PRIMARY-v3 = PRIMARY+S1 với đa giác `v7` ([04](04_s1_declaration.md)), cộng luật S1b:** với mỗi dòng, lấy câu trả lời của hệ dùng `v7`; **trừ** khi hệ dùng `v6` không có thông tin (không câu đơn, không tập) còn hệ dùng `v7` trả một tập ≥ 2 phường, thì từ chối. Mọi tham số khác giữ nguyên A24 (`tau = 0,15`).

**Số mô tả hậu nghiệm trên tập phát triển 5 bộ (2.476 dòng)**, tính lại từ `data/interim/sprint05/s1/development_v7/scored_rows.json`:

| Hệ | Câu đơn | Đúng | Lỗi | Tập ≥ 2 | Chứa đáp án | Có thông tin |
|---|---:|---:|---:|---:|---:|---:|
| PRIMARY+S1 (`v6`) | 932 | 853 | 79 | 488 | 469 | 1.420 |
| `v7` đầy đủ | 955 | 881 | 74 | 522 | 503 | 1.477 |
| PRIMARY-v3 (S1b) | 955 | 881 | 74 | 490 | 473 | 1.445 |

S1b bỏ 32 tập mới sinh ra ở dòng `v6` không có thông tin (30 trong số đó chứa đáp án). Luật được chọn **sau khi** xem kết quả tập phát triển, nên các số trên không phải bằng chứng; bằng chứng là lần chấm S3.

**S2 (thôn → xã cũ) không vào PRIMARY-v3**, vì chưa có nguồn (chờ QĐ 612) và không được giữ S3 chờ. Nếu S2 đạt sau này, cần một tập kiểm tra khác.

**C4:** so PRIMARY-v3 với PRIMARY+S1 (`v6`) theo mục 5. Các mục khác không đổi.

## 9. Sửa đổi 2 (21/11/2026): cách kiểm mù, ghi trước khi chấm

Mục 6 bước 6 yêu cầu tick từng dòng. Thực tế chủ dự án xem sơ bộ toàn bộ gói 337 dòng và xác nhận đúng; điều phối điền 337/337 `DUNG` (quyết định 31 của [24](../sprint_04/24_owner_decisions_20261015.md)), SHA-256 `s3_gold_check_result.csv` = `d5b29bcf3eb553e165cb53566fe535218e65d0c78b3f2e854d682ecca8bb6011`. Không có dòng SAI hoặc KHONG_RO, nên không có bản sửa. Báo cáo kết quả phải ghi giới hạn này, như A24 và C1: sai chép chưa phát hiện có thể làm sai đáp án.
