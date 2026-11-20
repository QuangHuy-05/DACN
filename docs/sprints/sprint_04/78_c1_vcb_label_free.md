# 78. C1 Vietcombank: đếm không nhãn — bước (1)

Ngày 16/11/2026. Thực hiện bước (1) theo [74 mục 9, Sửa đổi 1](74_c1_rural_external_declaration.md). Nguồn số: `data/interim/annotation/sprint04/c1_rural_s4_v1/label_free_counts.json`, tạo bằng `scripts/118_run_t2_c1_vcb.py --label-free-counts`.

SHA-256 bản chép: `315260c917f95e0df132ee3d7bb0d79b8ba1e5504c0e73074b4579844c7438cb`.

SHA-256 `candidates.csv`: `20958714cc50bcd69e2cd5c888f6368d42ad7f912737f32db03f654e72301e9f`.

| Chỉ số | Số dòng |
|---|---:|
| Tổng thô | 670 |
| Tách được phường/xã mới | 669 |
| Không tách được phường/xã mới | 1 |
| Tách được nhưng không khớp bảng | 10 |
| Khớp bảng hành chính | 659 |
| Chỉ một ứng viên đơn vị cũ theo bảng | 2 |
| Bộ chính ước tính tối đa (khớp bảng, ≥ 2 ứng viên) | 657 |
| Có tên đường theo bộ tách mới | 481 |
| Không có tên đường theo bộ tách mới | 189 |

| Loại đơn vị mới | Toàn bộ | Bộ chính ước tính tối đa |
|---|---:|---:|
| Xã | 204 | 197 |
| Phường | 462 | 457 |
| Đặc khu | 3 | 3 |
| Chưa tách được | 1 | 0 |
| Có đường | 481 | 471 |
| Không đường | 189 | 186 |

| Phạm vi | Số đếm |
|---|---:|
| Tỉnh mới khớp bảng (khóa tỉnh chuẩn) | 31 |
| Cụm toàn bộ (mã đơn vị mới; dòng không mã là cụm riêng) | 482 |
| Cụm khớp bảng | 471 |
| Cụm bộ chính ước tính tối đa | 469 |

Tầng xã trong bộ chính ước tính: 197/657 = 29,98%, dưới mục tiêu 40%. Số 657 là cận trên trước các bộ lọc cần đáp án, cùng địa điểm và trùng tập đã dùng; chưa xác nhận bộ chính đạt 450. Phép đếm chỉ nạp `new_text`, dùng bộ tách phía mới và bảng gazetteer s3_v2 (N2, biến thể dấu thanh như A19/A24). Chưa tách đáp án, chạy hệ T2, kiểm mù hoặc chấm. Dừng tại bước (1), chờ quyết định bước (2).

Test tổng hợp `tests/test_t2_c1_vcb.py`: 4 PASS; kiểm schema/row_id, SHA nguồn, từ chối ghi đè CSV/JSON, chỉ nạp `new_text`, chỉ gọi bộ tách với `old=False`, và các nhóm đếm. Không chứa địa chỉ nguồn.

Kiểm tra CSV thực tế: 670 dòng, 0 `row_id` trùng, BOM UTF-8, 670 dòng `AI_VISUAL_TRANSCRIPTION`. Bộ test toàn repo qua `~/.venv_dacn`: chạy 1.080 test trong 183,438 giây, 5 FAIL / 14 ERROR / 9 SKIP; lỗi ở các nhóm dữ liệu/artifact, demo, T1 và kết quả đóng băng, không thuộc module C1 mới. Bộ test toàn repo chưa xanh.



## Bước 1–2: câu trả lời đóng băng và gói kiểm mù (16/11/2026)

Đã hoàn tất hai bước theo prompt 78p. Chỉ nạp `row_id`, `new_text` khi suy luận. Nạp nguyên tham số từ manifest A24 `_v2`, không chọn lại. Chỉ đọc `old_text` sau khi đóng băng câu trả lời, để lập gói kiểm; chưa chấm.

Các số sau tính trên toàn bộ **670 dòng**, chưa qua bộ lọc cần đáp án.

| Hệ | Đơn | Đơn theo lớp | Tập ≥ 2 | Tập 1 | Từ chối |
|---|---:|---|---:|---:|---:|
| PRIMARY | 242 | STREET 201; PLACE 36; B1-BLOCK 5 | 121 | 14 | 293 |
| REF-A18 | 181 | STREET 160; B1 21 | 82 | 0 | 407 |
| DEFAULT-MAIN | 659 | DEFAULT-MAIN 659 | 0 | 0 | 11 |

PRIMARY+S1 (chỉ mô tả): 256 câu đơn khi tính 14 tập một đơn vị là câu đơn; 121 tập ≥ 2; 293 từ chối. Đây là số lượng câu trả lời, không phải số câu đúng.

Hình học đường dựng vào `data/interim/osm/c1_vcb_streets_s4_v1/`, tái dùng nguyên `ExternalRun.build_streets` của A24/A19: 471 đơn vị mới được nhận diện; 257 tên đường cần, 229 có hình học, 28 thiếu; 26.903 way, 0 bị loại vì thiếu node. Mốc phiên bản cuối ≤ 30/06/2025. Thời điểm ghi báo cáo dựng: `2026-11-16T07:09:33.112708+00:00`; lượt đọc way hoàn tất ở 44,5 giây; tổng Bước 1 là 667,02 giây.

Danh sách kiểm **670 dòng**, 0 trùng ID: hợp câu đơn/tập của ba hệ là **659** dòng; phần còn lại chỉ **11** dòng, lấy toàn bộ theo luật `min(20, số còn lại)` của A24, seed `20261116`. Vì vậy không có đủ 20 dòng khác để rút. Dòng không rõ trong bản chép vẫn nằm trong danh sách kiểm.

Gói: `data/interim/annotation/sprint04/c1_rural_s4_v1/gold_check_v1/review.html`. Có 670 thẻ và 670 ảnh cắt từng dòng, số khoảng đường kẻ khớp số dòng trên cả 28 trang. Không hiện câu trả lời hệ. Xuất `c1_gold_check_result.csv` với `row_id, verdict, corrected_text, note`; đã kiểm chức năng xuất bản cắt, BOM, xuống dòng và dấu ngoặc kép. Chưa có kết quả kiểm mù của chủ dự án.

| File (tương đối từ thư mục C1) | SHA-256 |
|---|---|
| `candidates.csv` | `20958714cc50bcd69e2cd5c888f6368d42ad7f912737f32db03f654e72301e9f` |
| `frozen_outcomes_without_gold.json` | `7b4bdaecb8d7031ad0d187a4eecafac7ef800133ddca61d9b5c603ad64052493` |
| `label_free_counts_systems.json` | `a4ef7a1115c1dcb96f8894702e6664d225d20ad5560adead1628234532feb7f6` |
| `check_rows.csv` | `191e39170fbe73681192fdb01eaa5f6ee6ab08a8e3aafa5778e3eb0b7582ba75` |
| `gold_check_v1/review.html` | `afa1dc11afe989c199228ad037aa8d362acea8eb388ab9231b8767750c71c0d9` |
| `gold_check_v1/manifest.json` | `f939a168d7c1ed9f54389235a83a33a2aa02783429be6750a864dd4685eb2036` |

Receipt tổng hợp: `data/interim/annotation/sprint04/c1_rural_s4_v1/execution_receipt_v1.json`. Manifest gói kiểm chứa SHA từng ảnh. Các file đầu ra mới đều từ chối ghi đè.

Test C1: **10 PASS** (`c1_tests_20261116_final.log`). Toàn repo: **1.086 test**, 5 FAIL / 14 ERROR / 9 SKIP (`c1_full_tests_20261116_v1.log`), cùng các nhóm lỗi đã ghi ở trên, ngoài C1. Log ở `data/interim/agent_logs/`.

**Dừng trước Bước 3:** chờ chủ dự án kiểm mù từng dòng. Không chấm, không commit. Không sửa script 100–117, raw, gold hoặc split.

*(17/11/2026: phần từ "Bước 1–2" đến hết được ghi lại bằng UTF-8 vì bản trước mất dấu tiếng Việt; số, SHA và đường dẫn giữ nguyên.)*
