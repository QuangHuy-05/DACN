# 39. Bộ QA export track (`scripts/89_qa_track_export.py`, gói A3)

**Ngày:** 03/11/2026. **Guideline áp dụng:** [30c](30c_guideline_s4_v3.md) (`s4-span-v3`). Chỉ chứa mã mẫu và đường dẫn, không chứa địa chỉ thật.

## 1. Mục đích

Đọc export Label Studio của project `S4 track 20261020` và **báo bất thường** theo quy tắc viết sẵn trong guideline. Không sửa nhãn, không phân xử, không gợi ý nhãn, không so với mô hình, gazetteer hay nhãn tham chiếu.

Lý do cần bộ riêng: converter Sprint 3 (`scripts/17`) dừng với `unknown annotation control` khi gặp ô `khac_type` của v3 ([review B5, Q1](reviews/review_b5_track_package_20261021.md)). Script 89 tách `khac_type` ra, kiểm chặt, rồi gọi `convert_annotation` của script 17 trên phần còn lại. Script 17 và 84 được import, không sửa, không chép.

Kết quả track là **ứng viên, chưa phải gold**: `track_spans.jsonl` có `status = TRACK_CANDIDATE_NOT_GOLD`.

## 2. Lệnh chạy

Chủ dự án hoặc điều phối, sau mỗi lần export (WSL, từ `/mnt/d/DACN`):

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.89_qa_track_export \
  --export data/interim/annotation/sprint04/track_export_20261020/<file export>.json \
  --session-log data/interim/annotation/sprint04/track_export_20261020/session_log.csv \
  --out-dir data/interim/annotation/sprint04/track_qa_<ngày export>_v1
```

- `--session-log` tùy chọn (CSV `date,start,end,break_minutes,first_id,last_id`, xem [37](37_owner_task_guide_20261102.md) mục 3).
- `--package-dir` mặc định `track_package_20261020_v1`, `--pool-dir` mặc định `candidate_pool_20261020_v1`; hash được kiểm theo `track_manifest.json` và `pool_manifest.json`.
- `--out-dir` bắt buộc, chưa được tồn tại. Chạy lại với export mới thì dùng `_v2`.

| Exit | Nghĩa |
|---|---|
| 0 | Chạy xong, không có dòng `ERROR` |
| 1 | Lỗi định danh (không ghi gì), hoặc có dòng `ERROR` (vẫn ghi đầu ra để chẩn đoán) |
| 2 | Lỗi đầu vào: thiếu file/cột, lệch hash, session log sai, id_mapping lệch pool |
| 3 | Từ chối ghi đè `--out-dir` |

Đầu ra giống từng byte khi chạy lại cùng đầu vào (không có thời điểm chạy hay `out_dir` trong nội dung).

## 3. Đầu ra

| File | Nội dung |
|---|---|
| `qa_issues.csv` | Mỗi dòng một bất thường (cột ở mục 5) |
| `qa_summary.json` | Số task đã gán, prefix K, đếm theo kiểm và mức, phân bố `khac_type` / `address_system` / nhãn, số task có cờ, số `CHEP_SAI` |
| `track_spans.jsonl` | Mỗi task đã gán và chuyển đổi được: span (có `khac_type`), `address_system`, cờ, ghi chú, cùng `qa_status` (`CLEAN` hoặc `HAS_ERROR`) và `qa_error_checks` (tên kiểm ERROR của task, sắp xếp, không trùng; rỗng nếu sạch). Bước dùng file này sau đó phải lọc `qa_status == CLEAN` hoặc xử lý riêng `HAS_ERROR` |
| `timing_summary.json` | Trung vị và tứ phân vị `lead_time` (bỏ > 600 giây, có đếm); nếu có session log: phút/mẫu theo buổi và **dự báo** đến 16/11 |
| `qa_manifest.json` | SHA-256 đầu vào, mã nguồn (89, 84, 17), file test, đầu ra |

## 4. Quy trình kiểm

1. **Định danh** (sai là exit 1, không ghi): `data` của mỗi task export phải bằng đúng task cùng `display_id` trong `track_import.json` (chỉ `sample_id`, `text`); không có predictions; không trùng task.
2. **Export một phần là bình thường.** Task "đã gán" = có ít nhất một annotation chưa hủy. Prefix K = số `t001..tK` đã gán liên tục. Chỉ chạy kiểm nội dung trên task đã gán.
3. **`khac_type`:** tách khỏi kết quả, parse chặt, rồi kiểm với span cùng `id`.
4. Kiểm kế thừa của script 84 (`raw_checks`, `converted_checks`, `cross_sample_checks`) và kiểm bổ sung theo v3.

## 5. Bảng kiểm

Cột của `qa_issues.csv`: `sample_id, display_id, priority_rank, check, severity, region_id, start, end, label, system, khac_type, span_text, detail`. Sắp theo `priority_rank`, rồi vị trí. `detail` mô tả cụ thể; `khac_type` là giá trị hợp lệ của span nếu có.

**Kiểm mới của script 89**

| Kiểm | Mức | Quy tắc | Ý nghĩa |
|---|---|---|---|
| `KHAC_MISSING_TYPE` | ERROR | R8, B5 N1 | Span `Khac` không có `khac_type` |
| `KHAC_TYPE_ON_NON_KHAC` | ERROR | R8, B5 Q1(b) | `khac_type` gắn vào span nhãn khác (đổi nhãn sau khi đã chọn loại) |
| `KHAC_TYPE_WITHOUT_SPAN` | ERROR | R8 | `khac_type` có region id không có span |
| `KHAC_TYPE_OFFSET_MISMATCH` | ERROR | R8 | start/end của `khac_type` khác span cùng id |
| `KHAC_TYPE_INVALID` | ERROR | R8 | Giá trị ngoài `duoi_cap_xa` / `khu_chuc_nang` / `khac`, rỗng hoặc nhiều hơn một |
| `KHAC_TYPE_FORMAT` | ERROR | (kỹ thuật) | Dạng `khac_type` không như dự kiến (thiếu id, trùng id, value không phải object, thiếu offset, text lệch, choices không phải list, type khác `choices`); `detail` nói rõ |
| `ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON` | ERROR | R1 | `address_system` trống mà thiếu cờ `temporal_ambiguity` **hoặc** thiếu `review_note` (script 84 chỉ đòi một trong hai) |
| `ANNOTATION_MULTIPLE` | ERROR | (kỹ thuật) | Task có nhiều annotation chưa hủy; không kiểm nội dung, không vào `track_spans.jsonl` |
| `STREET_PREFIX_AS_PHUONGXA` | WARN | R7 | Span `PhuongXa` bắt đầu bằng "phố", "đường", "đại lộ" |
| `DAC_KHU_LABEL` | WARN | R9 | Span chứa "đặc khu" không phải `PhuongXa` + `moi`; span chứa "huyện Côn Đảo" không phải `QuanHuyen` + `cu` |
| `ORDER_GAP_IN_PREFIX` | WARN | 37 mục 3 bước 3 | Task chưa gán nhưng có task đứng sau đã gán (bị bỏ trong prefix) |
| `ORDER_ASSIGNED_OUTSIDE_PREFIX` | WARN | 37 mục 3 bước 3 | Task đã gán nằm sau prefix liên tục (gán nhảy cóc) |
| `TASK_SKIPPED` | WARN | 37 mục 3 bước 3 | Task chỉ có annotation bị hủy (Skip); guideline bảo Submit kèm cờ, đừng Skip |
| `DRAFT_NOT_SUBMITTED` | WARN | 37 mục 3 bước 3 | Task không có annotation chưa hủy nhưng export có trường `drafts` không rỗng (lưu nháp, chưa Submit). Chỉ xét sự có mặt của draft, không đọc nội dung |
| `CHEP_SAI` | INFO | how-to 28 §4 | `review_note` bắt đầu bằng `CHEP_SAI:` |

**Kiểm kế thừa từ script 84** (không đổi mức): ERROR `CONVERT_ERROR`, `OFFSET_OR_SUBSTRING`, `OVERLAP`, `SPAN_MISSING_SYSTEM`, `SYSTEM_WITHOUT_SPAN`, `NO_SPANS`, `SCORER_INTEGRITY`; WARN `EDGE_WHITESPACE` (R4), `EDGE_PUNCTUATION` (R3), `ADDRESS_SYSTEM_EMPTY`, `ADDRESS_SYSTEM_EMPTY_NO_NOTE`, `SAME_SURFACE_DIFFERENT_LABEL` (R7), `DIGIT_ONLY_LABEL_VARIES` (R2), `QUANHUYEN_IN_MOI_ADDRESS`, `SPAN_SYSTEM_DIFFERS_FROM_ADDRESS_SYSTEM`; INFO `RARE_LABEL`, `UNCOVERED_WORD_TOKEN`, `HOUSE_NUMBER_INTERNAL_PUNCT`. Ý nghĩa từng kiểm ở [29](29_pilot_results.md). `SOURCE_REVIEW_ON_NON_IMAGE_SOURCE` của 84 không áp dụng cho track.

## 6. Cách đọc `qa_issues.csv`

- Sửa trước mọi dòng **ERROR** (quay lại task trong Label Studio theo `display_id`). Export đã đóng băng không sửa; sửa xong thì export lại và chạy QA với `--out-dir` mới.
- **WARN** là điểm cần chủ dự án tự xem lại; không phải lỗi chắc chắn (xem giới hạn).
- **INFO** chỉ để ghi nhận. `UNCOVERED_WORD_TOKEN` thường nhiều vì phần nền (O) hợp lệ.
- Lọc nhanh theo `check`; dòng `ORDER_*` và `TASK_SKIPPED` không có span.
- Exit 1 vì ERROR không có nghĩa export hỏng: nó nghĩa là còn việc để rà. `track_spans.jsonl` vẫn gồm task đã chuyển đổi được nhưng có thể còn ERROR về `khac_type` hay hệ; mỗi dòng mang `qa_status = HAS_ERROR` và `qa_error_checks` liệt kê kiểm lỗi, còn `qa_summary.json` ghi tổng số (`tasks_in_track_spans_with_error`). Task ở đó có `khac_type: null` khi thiếu hoặc không hợp lệ.

## 7. Giới hạn

- **Định dạng `khac_type` suy từ `label_config.xml`** (perRegion như `span_system`), chưa kiểm trên export thật vì chưa có. Parser chặt: dạng lạ là `KHAC_TYPE_FORMAT` chứ không bị bỏ qua. Lần export đầu tiên là phép thử thật; nếu Label Studio xuất dạng khác (ví dụ khi đổi nhãn một span đã có `khac_type`) có thể cần chỉnh parser.
- Chưa kiểm được trên UI: `khac_type` không bắt buộc trong cấu hình, nên QA là lớp bắt thiếu duy nhất (`KHAC_MISSING_TYPE`).
- `STREET_PREFIX_AS_PHUONGXA` và `DAC_KHU_LABEL` so **chuỗi** (NFC, không phân biệt hoa thường, ranh giới từ cho tiền tố đường), nên có thể báo nhầm (ví dụ tên riêng bắt đầu bằng "Đường", "đặc khu" nằm trong span rộng hơn) và bỏ sót (viết sai chính tả, mất dấu).
- Kiểm chỉ dựa trên quy tắc guideline; không biết nhãn đúng hay sai về nghĩa.
- Dự báo số mẫu xong trước 16/11 là **dự báo**, giả định 3 giờ/ngày ở tốc độ gộp của session log, tính từ ngày buổi cuối trong log; không phải số đo.
- `lead_time` của Label Studio có thể gồm thời gian mở task mà không làm việc.
- Phân biệt "đã gán" chỉ dựa vào annotation chưa hủy. Draft chỉ được dùng để báo `DRAFT_NOT_SUBMITTED` (có hay không); nội dung draft không bao giờ được đọc hay kiểm.
- Chưa chạy trên export thật của chủ dự án (chưa có); đã chạy thử trên export tổng hợp dựng từ `track_import.json` thật với nhãn máy bịa, đầu ra đặt ngoài repo.
