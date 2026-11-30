# 45. S4-BIDV: khai báo trước khi chấm (tập kiểm tra ngoài thứ bảy, T2 mới → cũ, chế độ M2)

**Ngày:** 30/11/2026. **Căn cứ:** quy trình S3 [02](02_s3_declaration.md), [06](06_s3_transcription.md), [07](07_s3_label_free.md), [08](08_s3_results.md); chế độ mặc định M2 theo [35](35_modes_declaration.md), [36](36_modes_results.md) ("Quyết định sau chấm"); cách ghép của `scripts/134_cv1.py`, `scripts/135_compare_modes.py`.

**Tính chất:** mọi mục dưới đây được ghi **trước khi đọc đáp án** của hệ. Câu trả lời của M2 đã đóng băng kèm SHA-256 (mục 4). Chưa chấm.

## 1. Nguồn

- Chín thông báo HTML của BIDV (đổi địa chỉ trụ sở chi nhánh và phòng giao dịch), tải 30/11/2026. File gốc ở `data/raw/sprint05_bidv_manual/`, không sửa. SHA-256 từng file khớp `SHA256SUMS.txt` (kiểm lại lúc trích). Nguồn: `data/interim/sprint05/s4_bidv/extract_check.json`.
- Trích bằng `html.parser` của thư viện chuẩn (`src/evaluation/s5_s4_bidv.py`). Mỗi khối `<p>` "Địa chỉ cũ" ghép với khối "Địa chỉ mới" ngay sau.
- **199 cặp**, khớp số đếm grep (199). Theo tài liệu: ANGIANG 24, CAMAU 16, DONGTHAP 25, HUNGYEN 21, NGHEAN 10, NINHBINH 32, QUANGNINH 35, THANHHOA 9, VINHLONG 27. UNCLEAR: 0. SHA-256 `pairs_raw.csv` = `516d026366970573711dace4a5c009750fa4619553162648d2c1b4416ff9fa29`.
- Nhiều trang chứa chi nhánh của tỉnh cũ khác (Thái Bình, Tiền Giang, Bạc Liêu, Kiên Giang, Trà Vinh, Bến Tre, Nam Định, Hà Nam). Tỉnh cũ lấy từ địa chỉ cũ, không từ tên tài liệu.
- Địa chỉ chỉ nằm ở `data/interim/` (repo công khai). Báo cáo chỉ nêu số đếm.

## 2. Quy tắc đáp án và bộ lọc

Giữ như S3 (`scripts/121_run_t2_s3.py`, `src/evaluation/t2_external_bank.py`, bộ giải tỉnh viết tắt `s5_province_alias.py`). Đáp án là phường/xã cũ (tỉnh + huyện + xã cũ) tách từ địa chỉ cũ, khớp chính xác với bảng nguồn hành chính (`data/processed/gazetteer/s3_v2`, đọc `dtype=str`). Không khớp: chưa xác minh, loại khỏi bộ chính.

Thứ tự lọc (dòng nhận trạng thái đầu tiên thỏa): `GOLD_*`, `ADDRESS_CHANGED`, `NO_NEW_WARD`, `NEW_WARD_INCONSISTENT` (xã mới trong địa chỉ mới phải là đích của xã cũ theo bảng nguồn), `SINGLE_CANDIDATE`, `OVERLAP_USED_SET`. Một dòng mỗi địa điểm.

`OVERLAP_USED_SET` so cả hai phía với TB729, A15, A19, A24, C1 **và S3** (thêm S3 vì S3 đã thành tập phát triển).

Thêm một bước ngoài S3: **`GOLD_NOT_VERBATIM`**, chuỗi xã/phường cũ của đáp án phải xuất hiện nguyên văn trong văn bản gốc đã lưu (`verbatim`).

Số dòng theo lý do (nguồn `prepared_v1/label_free_counts.json`):

| Trạng thái | Dòng |
|---|---:|
| Tổng | 199 |
| ADDRESS_CHANGED | 12 |
| GOLD_NOT_IN_TABLE | 3 |
| GOLD_NO_WARD | 1 |
| OVERLAP_USED_SET | 2 |
| NEW_WARD_INCONSISTENT, NO_NEW_WARD, SINGLE_CANDIDATE, GOLD_NOT_VERBATIM, GOLD_NOT_PARSED, GOLD_NO_PROVINCE, GOLD_AMBIGUOUS, UNCLEAR | 0 |
| **Bộ chính** | **181** |

Trùng địa điểm trong bộ chính: 0. Bộ chính có 122 cụm theo mã phường mới. Trùng thô với các tập dùng trước (toàn 199 dòng): phía mới 1, phía cũ 2, cả hai 1.

**Cổng ≥ 30 dòng bộ chính: GATE_PASS (181).**

Theo tài liệu (bộ chính): ANGIANG 23, CAMAU 14, DONGTHAP 23, HUNGYEN 20, NGHEAN 9, NINHBINH 31, QUANGNINH 28, THANHHOA 9, VINHLONG 24. Loại đơn vị cũ: phường 112, thị trấn 53, xã 16. Loại đơn vị mới: phường 112, xã 65, đặc khu 4. Có đường phía mới 125, không đường 56. SHA-256 `candidates.csv` = `103134caebb6ac8278886c8a5d5d1eba0fedbc2b925ece5e9718804a409860fa`; `candidates_parsed.csv` = `64b3cc344aa6ddebb9464712e794b1a47661bb58da910ccb82832d30e838ad31`.

## 3. Kiểm đáp án (thay cho kiểm mù)

Đáp án trích **tự động** từ HTML, nên kiểm mù bằng người được thay bằng kiểm tự động 100% dòng:
1. Chuỗi địa chỉ cũ và địa chỉ mới của 199/199 cặp xuất hiện nguyên văn trong `verbatim` (kết quả: 199/199).
2. Chuỗi xã/phường cũ của đáp án xuất hiện nguyên văn trong `verbatim` (bộ chính 181/181; 0 dòng `GOLD_NOT_VERBATIM`).
3. Xã mới trong địa chỉ mới là đích của xã cũ theo bảng nguồn (bộ chính 181/181; 0 dòng `NEW_WARD_INCONSISTENT`).

**Chưa có kiểm mù của chủ dự án.** Sai trích hoặc sai HTML nguồn chưa phát hiện có thể làm sai đáp án. Ngân hàng có thể tự ánh xạ phường mới theo đích mặc định [R4-47].

## 4. Hệ và câu trả lời đóng băng

**Hệ duy nhất chấm chính: M2** = PRIMARY+S1 `v6` → H1 (PhoBERT-CRF `pcrf_seed42`, span `TenDuong` đưa vào luồng đường, `tau = 0,15`) → H2 (tập 4–5 phường). Không đổi mã, tham số, checkpoint. Chạy chỉ trên địa chỉ mới đã chuẩn hóa alias tỉnh (`new_text`); `old_text` không vào suy luận. Kiểm tái lập: kết quả `v6` dựng lại lệch 0 dòng so với đường chạy C1; cổng tái lập phát triển (`MATCH_NO_GOLD`) đạt.

Đối chiếu mô tả, cùng file đóng băng: `V6` (hệ nền, trước H1/H2) và `DEFAULT-MAIN`. Không chọn hệ nào sau khi xem điểm.

Hình học đường: lịch sử OSM đến 30/06/2025. Đường của bộ tách luật (trên toàn 199 dòng): 137 dòng có đường, 131 giữ nguyên, 6 không có trong OSM. Đường do PhoBERT tìm thêm: 46 khóa, 1.149 way (`streets_h1/`).

| Phạm vi (181 dòng) | V6 | M2 |
|---|---:|---:|
| Câu đơn (đã trả lời) | 52 | 56 |
| Tập 1 phường | 2 | 3 |
| Tập ≥ 2 | 33 | 46 |
| Từ chối | 94 | 76 |
| Có thông tin | 87 | 105 |

H1 thử 17 dòng, thêm thông tin 11 dòng; H2 thêm 7 dòng. Đây là **số lượng câu trả lời**, chưa phải số đúng. Nguồn: `answers_v1/manifest.json`.

| File | SHA-256 |
|---|---|
| `answers_v1/answers_without_gold.json` | `cb1dda9b03d74a355b735f25df9e438c96f9589515d080c9c04faea67183badf` |
| `pcrf_spans.jsonl` | `4fb3e657fcc9f0cee4dc253fed644b2b93008e7f467f7a674793c3bedc2b0d7c` |
| `streets_h1/streets.csv` | `abbfce0e241e160430e919638fb3b80c103c3cdb19c9548cd7aa62bb785c3078` |

Mã: `scripts/141_s4_bidv.py`, `scripts/141a_s4_bidv_pcrf_spans.py`, `src/evaluation/s5_s4_bidv.py`; hash từng file nằm trong `answers_v1/manifest.json`. Test riêng `python -m unittest tests.test_s5_s4_bidv`: 8/8 đạt.

## 5. Thước đo (như S3, [36](36_modes_results.md))

Cho M2 (chính), V6, DEFAULT-MAIN:
- độ chính xác câu đơn = đúng / số câu đơn (tập 1 phường tính là câu đơn);
- tỷ lệ tập ≥ 2 chứa đáp án;
- độ phủ thông tin = dòng có thông tin / 181;
- lỗi im lặng = số câu đơn sai; tiện ích ròng U = đúng − 9 × sai (hòa vốn 0,90);
- mức thu hẹp g trung bình của tập.

CI bootstrap cụm, B = 10.000, seed 20261014. Cụm chính: mã phường mới (như S3). Độ nhạy: cụm theo tài liệu (9 cụm, chỉ để tham khảo vì ít cụm). Tầng mô tả: tài liệu, loại đơn vị mới và cũ, có/không đường. Tầng không có CI.

**Tiêu chí:** độ chính xác câu đơn của M2 ≥ 0,90 (ước lượng điểm). Không đặt tiêu chí cho tập và độ phủ.

**Cỡ mẫu nhỏ, chỉ mô tả.** 181 dòng chính, khoảng 56–59 câu đơn: CI rộng. Tập này không đủ công suất cho kiểm định không thua kém (NI), cần khoảng 283. Kết quả không đủ để khẳng định hay bác bỏ chuyển giao; chỉ báo cáo số và so mô tả với S3 (PRIMARY-v3: 173/199 = 0,8693, độ phủ 0,6774 [08](08_s3_results.md)), C1 (170/187, độ phủ 0,551 [79](../sprint_04/79_c1_vcb_external_results.md)) và M2 trên năm nguồn phát triển (0,914, độ phủ 0,633 [36](36_modes_results.md)). Các tập khác cỡ, khác hệ, nên không phải kiểm định.

## 6. Thứ tự và giới hạn

1. Trích (xong). 2. Đáp án và lọc (xong). 3. Câu trả lời đóng băng không nhãn (xong, mục 4). 4. Khai báo này (trước khi chấm). 5. Chấm **một lần** bằng `--score`; mã từ chối chấm nếu file này không chứa SHA câu trả lời. Sau chấm, S4-BIDV thành tập phát triển; hệ mới cần tập ngoài khác.

Giới hạn khai báo trước: cùng loại nguồn ngân hàng (đô thị là chủ yếu, nhưng có 65 xã mới và 16 xã cũ); không kiểm mù bởi chủ dự án; hệ M2 được chọn sau khi xem kết quả phát triển ([36](36_modes_results.md)), nên bằng chứng chuyển giao chỉ có giá trị từ lần chấm này; tầng nhỏ (xã cũ 16, đặc khu 4) không có kết luận.
