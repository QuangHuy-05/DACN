# G2-5a — Bộ chấm intra-annotator

**Ngày:** 18/10/2026; sửa theo review 19/10/2026 ([reviews/review_g2_5a_20261019.md](reviews/review_g2_5a_20261019.md)). **Căn cứ:** [02_s4_protocol_v1.md](02_s4_protocol_v1.md) §6; lịch theo [18_amendment_a3_schedule_shift.md](18_amendment_a3_schedule_shift.md) (vòng 1 từ 3/11, vòng 2 từ 10/11, mỗi mẫu cách ≥ 168 giờ).
**Trạng thái:** mã và test xong trên dữ liệu tổng hợp. Chưa chạy trên dữ liệu thật vì chưa có vòng gán nào. Intra-annotator vẫn `NOT_MEASURED` cho tới khi có hai vòng.

## 1. File

| File | Vai trò |
|---|---|
| `src/evaluation/intra_annotator.py` | Hàm chấm thuần: exact-span, Kappa token, T1, cổng 168 giờ. Dùng lại `validate_span_integrity`, `evaluate_single_sample_spans` và `compute_exact_span_metrics` của `span_scorer.py` |
| `scripts/81_score_intra_annotator.py` | Đọc hai export Label Studio, file mapping, timestamps và mask T1 (tùy chọn); ghi báo cáo, `per_sample.csv` và `run_manifest.json`. Chuyển annotation bằng `convert_annotation` của script 17 (cùng label config `span_label`/`span_system`/`address_system`) |
| `tests/test_intra_annotator.py` | 14 test, dữ liệu tổng hợp (chuỗi bịa, không phải địa chỉ thật) |

Không dùng cổng hai người hay mã Kappa của script 11 và không giả ID người gán. Không có ngưỡng đạt/không đạt (`pass_fail_threshold: null`).

## 2. Định dạng đầu vào

**Export vòng 1, vòng 2** (`--round1-export`, `--round2-export`): JSON export của Label Studio (danh sách task). Ràng buộc:

- `task.data` chỉ có `sample_id` (là **ID hiển thị** đã xáo) và `text`. Có trường khác thì dừng, để chặn nhãn hoặc metadata của vòng trước lọt vào.
- Task không được có `predictions` (vòng gán lặp là gán tay, không có gợi ý).
- `text` phải ở dạng Unicode NFC. Scorer không chuẩn hóa ngầm, vì chuẩn hóa sẽ làm lệch offset của span. Mẫu có text không phải NFC (ví dụ dấu tổ hợp kiểu NFD) bị loại với trạng thái `text_not_nfc` và được liệt kê; cần sửa text ở bước tạo task trước vòng 1.
- Mỗi task có tối đa một annotation chưa hủy. Có từ hai annotation trở lên thì dừng: một người gán, không có phân xử. Task chưa gán được tính là thiếu vòng.

**Mapping** (`--mapping`, CSV utf-8-sig): cột `round,display_id,sample_id`, trong đó `round` là `1` hoặc `2` và `sample_id` là ID gốc. Trong mỗi vòng, `display_id` và `sample_id` đều phải duy nhất. Nếu một ID hiển thị trong export không có trong mapping thì script dừng (`SystemExit`) trước khi ghi gì ra đĩa.

**Timestamps:**

- Mặc định lấy từ export. Vòng 1 lấy `max(created_at, updated_at)` (lần sửa cuối). Vòng 2 lấy `min(created_at, updated_at) - lead_time` (ước lượng lúc bắt đầu). Cách lấy này cố ý bảo thủ để khoảng cách không bị phóng đại.
- Có thể ghi đè bằng `--timestamps`, là CSV `sample_id,round1_at,round2_at` theo ID gốc.
- Mọi dấu thời gian phải theo ISO-8601 và có múi giờ (`Z` hoặc `+07:00`). Dấu thời gian không có múi giờ bị coi là mơ hồ, và mẫu đó bị loại với trạng thái `missing_or_invalid_timestamp`.

**Quy trình bắt buộc để timestamp đúng nghĩa:** export vòng 1 và lưu SHA-256 của file export **trước khi mở vòng 2**. Không sửa annotation vòng 1 trong Label Studio trước khi export, vì timestamp vòng 1 lấy `max(created_at, updated_at)`: một lần sửa muộn sẽ dời mốc vòng 1 và làm khoảng cách bị tính sai. Scorer chỉ đọc file export đã lưu, và `run_manifest.json` ghi hash của file đó để đối chiếu.

**Mask T1** (`--t1-mask`, tùy chọn): CSV có cột `sample_id` (ID gốc). Mẫu bị mask chỉ rời phần T1; span T0 vẫn được chấm.

## 3. Cách tính

1. **Cách ly.** Mẫu thiếu một vòng, lệch text, text không phải NFC (`text_not_nfc`), thiếu hoặc sai timestamp, vòng 2 sớm hơn vòng 1 (`round2_before_round1`), hoặc có khoảng cách < 168 giờ (`gap_below_min_hours`) đều bị loại khỏi **mọi** chỉ số. Mỗi mẫu bị loại được liệt kê trong `sample_coverage.excluded` kèm lý do và `gap_hours`. Nếu số mẫu hợp lệ < 30 thì vẫn tính, đồng thời ghi `small_sample: true`. Báo cáo có thêm min/median/max của `gap_hours` trên các mẫu hợp lệ, phục vụ việc bàn khả năng người gán nhớ mẫu.
2. **Exact-span micro P/R/F1.** Vòng 1 là reference, vòng 2 là prediction. Một span chỉ khớp khi trùng `[start, end, label]`. Báo kèm support của từng nhãn, macro trên các nhãn có support, và chẩn đoán lỗi biên/lỗi nhãn của `span_scorer`.
3. **Kappa token-level.** Tách token bằng regex `\w+|[^\w\s]` (Unicode). Token nằm trọn trong một span nhận nhãn của span đó; các token khác nhận `O`. Các token của mọi mẫu hợp lệ được gộp lại để tính. Nếu bất kỳ token nào cắt qua ranh giới span ở một trong hai vòng thì Kappa ghi `NOT_MEASURED_TOKEN_ALIGNMENT` kèm `alignment_errors` (mẫu, vòng, khoảng token, khoảng span); exact-span vẫn được đo. Trường hợp không có mẫu hợp lệ nào thì Kappa là null với lý do `NO_VALID_SAMPLES`; có mẫu hợp lệ nhưng không có token thì lý do là `NO_TOKENS`. Trường hợp expected agreement bằng 1 thì Kappa là null với lý do `EXPECTED_AGREEMENT_EQUALS_1`.
4. **T1.** Chỉ tính trên mẫu mà cả hai vòng đều có `address_system` và không bị mask. Báo các số đếm riêng `null_round1_only`, `null_round2_only`, `null_both`, `masked`, số bất đồng và danh sách ID bất đồng, confusion 3×3 (hàng là vòng 1, cột là vòng 2), Kappa T1 và support từng vòng. Nếu không có mẫu nào eligible thì ghi `NOT_EVALUABLE_NO_SUPPORT` và Kappa T1 null với lý do `NO_ELIGIBLE_SAMPLES`.

## 4. Đầu ra

Script từ chối ghi đè thư mục đã tồn tại; khi chạy lại cần dùng `_v2`.

- `intra_annotator_report.json`: chứa toàn bộ số ở mục 3.
- `per_sample.csv` (utf-8-sig): có các cột `sample_id`, ID hiển thị của hai vòng, `status`, `gap_hours`, `tp/fp/fn`, `token_alignment_errors`, T1 của hai vòng và `t1_status`. File **không chứa text địa chỉ**.
- `run_manifest.json`: SHA-256 của các đầu vào và của 5 file mã, thời điểm chạy, `min_gap_hours`, số dòng.

Thư mục đầu ra nên đặt dưới `data/interim/annotation/sprint04/`, vì thư mục này bị `.gitignore` bỏ qua.

## 5. Lệnh chạy

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.81_score_intra_annotator \
  --round1-export data/interim/annotation/sprint04/<repeat>/round1_export.json \
  --round2-export data/interim/annotation/sprint04/<repeat>/round2_export.json \
  --mapping data/interim/annotation/sprint04/<repeat>/display_id_mapping.csv \
  --out-dir data/interim/annotation/sprint04/<repeat>/intra_annotator_v1
python -m unittest tests.test_intra_annotator -v
```

## 6. Ví dụ tính tay trong test

Chuỗi bịa `So 12 Le Loi, Phuong Mot, Tinh Hai` có 10 token. Vòng 1 gán `SoNha [3,5)`; vòng 2 gán `SoNha [0,5)`; ba span còn lại giống nhau ở hai vòng.

- Exact-span: tp = 3, fp = 1, fn = 1, nên P = R = F1 = 0,75.
- Kappa: p_o = 9/10. Phân bố nhãn vòng 1 là O 3, SoNha 1, TenDuong 2, PhuongXa 2, TinhThanh 2; vòng 2 là O 2, SoNha 2, các nhãn còn lại giữ nguyên. Do đó p_e = (6 + 2 + 4 + 4 + 4)/100 = 0,20 và κ = 0,7/0,8 = 0,875.
- Hệ số Kappa hai lớp: dãy cặp (A,A), (A,B), (B,B), (B,B) cho κ = 0,5.
- Cổng 168 giờ: test dựng một mẫu có `created_at` vòng 2 cách vòng 1 168,5 giờ, nhưng `lead_time` là 1 giờ nên khoảng cách tính được là 167,5 giờ, và mẫu bị loại.

## 7. Giới hạn và điểm suy luận

- Quy ước lấy timestamp từ export (mục 2) là lựa chọn của gói này: protocol không nói rõ nên dùng mốc nào. Nếu chủ dự án ghi giờ thật thì dùng `--timestamps`.
- Hàm chấm giả định label config Sprint 4 giống `configs/label_studio_span11.xml`, vì việc chuyển đổi đi qua script 17. Nếu config đổi tên control, script sẽ dừng với lỗi `unknown annotation control`.
- Khi không có span nào ở cả hai vòng, `span_scorer` trả P/R/F1 bằng 0 (quy ước chia cho 0 của scorer hiện có), chứ không phải null. Các tổng tp/fp/fn vẫn được báo để người đọc tự đánh giá.
- Tập gán lặp được chọn phân tầng có chủ đích nên không đại diện cho toàn corpus. Agreement đo được ở đây là trước phân xử; script không đọc nhãn sau phân xử.
