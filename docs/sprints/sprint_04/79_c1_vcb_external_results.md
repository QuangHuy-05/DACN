# 79. C1 Vietcombank: kết quả chấm một lần T2 mới → cũ

**Ngày:** 16/11/2026. Theo [74 mục 9](74_c1_rural_external_declaration.md), [65 mục 3, 7–8](65_a24_final_reserve_declaration.md), quyết định 24–25 của [24](24_owner_decisions_20261015.md) và prompt [79p](prompts/79p_agent_prompt_c1_score.md).

**Kết luận PRIMARY:** C1: PASS; C2: FAIL; C3: PASS; C4: PASS; C5: PASS.

Run: `data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1/`. Tái tính câu trả lời trên toàn bộ 670 dòng: **0 dòng lệch** bản đóng băng. Thời gian chạy 631.8 giây. Không chọn lại hệ hoặc tham số. Không commit.

## 1. Dữ liệu và kiểm mù

Nguồn duy nhất: phụ lục Vietcombank 2221/QĐ-VCB-TCNS. Chép bằng đọc ảnh toàn bộ 28 trang, 670 dòng thô. Đáp án từ địa chỉ cũ của tài liệu; không lấy đáp án từ OSM. PRIMARY dùng v6, REF-A18 dùng v4; tham số lấy nguyên từ manifest A24 `_v2`, τ = 0,15. DEFAULT-MAIN dùng đúng luật tra bảng hiện hữu.

**Kiểm mù sơ bộ:** chủ dự án duyệt sơ bộ toàn bộ các file C1 rồi xác nhận tất cả đúng. Điều phối điền `DUNG` cho 670/670 dòng theo quyết định 25; **không tick từng dòng**. Danh sách có 659 dòng được ít nhất một hệ trả lời đơn/tập và toàn bộ 11 dòng còn lại (không đủ 20 dòng khác để rút, seed 20261116). Không có SAI hoặc KHONG_RO; không có `transcription_corrections.csv`.

Bốn SHA-256 được kiểm trước khi đọc đáp án C1; mọi giá trị đều khớp:

| File | SHA-256 |
|---|---|
| candidates.csv | 20958714cc50bcd69e2cd5c888f6368d42ad7f912737f32db03f654e72301e9f |
| frozen_outcomes_without_gold.json | 7b4bdaecb8d7031ad0d187a4eecafac7ef800133ddca61d9b5c603ad64052493 |
| check_rows.csv | 191e39170fbe73681192fdb01eaa5f6ee6ab08a8e3aafa5778e3eb0b7582ba75 |
| c1_gold_check_result.csv | 5987626171a3329af3ecd7de19cd2a13ee54af9632eeb10dee97e514be04dc35 |

Bộ chính: **546 dòng / 408 cụm phường mới**. Tầng xã: 168/546 = 30,77%, dưới mục tiêu 40%. Địa chỉ và hình học chỉ ở raw/interim. Đầu ra công khai chỉ chứa số đếm, mã và nhãn phân tầng.

### Bộ lọc

| Bước | Trạng thái | Dòng |
|---|---|---|
| raw | TOTAL | 670 |
| gold | NOT_IN_TABLE | 58 |
| gold | NOT_PARSED | 4 |
| gold | NO_PROVINCE | 1 |
| gold | NO_WARD | 15 |
| gold | RESOLVED | 592 |
| filter | ADDRESS_CHANGED | 35 |
| filter | GOLD_NOT_IN_TABLE | 58 |
| filter | GOLD_NOT_PARSED | 4 |
| filter | GOLD_NO_PROVINCE | 1 |
| filter | GOLD_NO_WARD | 15 |
| filter | MAIN | 547 |
| filter | NEW_WARD_INCONSISTENT | 2 |
| filter | NO_NEW_WARD | 3 |
| filter | OVERLAP_USED_SET | 3 |
| filter | SINGLE_CANDIDATE | 2 |
| post_filter | KHONG_RO | 0 |
| post_filter | MAIN_BEFORE_DEDUPE | 547 |
| post_filter | DUPLICATE_SITE_REMOVED | 1 |
| post_filter | MAIN | 546 |
| post_filter | CLUSTERS | 408 |
| post_filter | OVERLAP_ALL_RAW | 6 |

Bộ lọc giữ nguyên thứ tự A24. `OVERLAP_USED_SET` xét TB729 + A15 + A19 + A24. `OVERLAP_ALL_RAW` đếm trước lọc; có thể chồng với các lý do khác. Loại trùng địa điểm sau bộ lọc như A24.

## 2. Tiêu chí khai báo

| Mã | Ước tính | CI | Kết luận |
|---|---|---|---|
| C1 | 0,909 | [0,864; 0,949] | PASS |
| C2 | 0,932 | [0,880; 0,978] | FAIL |
| C3 | 0,551 | — | PASS |
| C4 | +86 dòng có thông tin | — | PASS |
| C5 | 187 câu đơn | — | PASS |
| C3-S1 | 0,531 | — | DESCRIPTIVE |

C1: cận dưới CI ≥ 0,80. C2: tỷ lệ tập ≥ 2 chứa đáp án ≥ 0,95 và cận dưới CI ≥ 0,90. C3: phủ thông tin ≥ 0,45. C4: tăng dòng có thông tin so REF-A18 với p < 0,05 và Δ lỗi ≤ 10% Δ đúng. C5: ≥ 150 câu đơn. CI bootstrap cụm theo mã phường mới, B = 10.000, seed 20261014. C2 dùng hàm `multi_set_ci_units` của 110 v1.2: chỉ tập ≥ 2 ở cả tử và mẫu.

C3-S1 chỉ mô tả: phủ không tính tập 1 = 0,531; tập 1 chứa đáp án 10/11. Vế lỗi C4: Δ lỗi +0; Δ đúng +42; giới hạn 4,2.

PRIMARY không đạt đủ cả năm tiêu chí. C2 trượt cả ước tính điểm (0,932 < 0,95) lẫn cận dưới CI (0,880 < 0,90). Độ chính xác câu đơn và mức tăng thông tin vẫn đạt tiêu chí riêng.

## 3. Bảng hệ

| Hệ | Đơn trả lời / đúng / lỗi | Chính xác [CI] | Tập ≥ 2: chứa / dòng; tỷ lệ [CI] | Tập 1: chứa / dòng | Phủ thông tin |
|---|---|---|---|---|---|
| PRIMARY | 187 / 170 / 17 | 0,909 [0,864; 0,949] | 96 / 103; 0,932 [0,880; 0,978] | 10 / 11 | 0,551 |
| REF-A18 | 145 / 128 / 17 | 0,883 [0,826; 0,934] | 69 / 70; 0,986 [0,952; 1,000] | 0 / 0 | 0,394 |
| DEFAULT-MAIN | 546 / 252 / 294 | 0,462 [0,418; 0,507] | 0 / 0; — | 0 / 0 | 1,000 |
| PRIMARY+S1 | 198 / 180 / 18 | 0,909 [0,866; 0,948] | 96 / 103; 0,932 [0,880; 0,978] | 0 / 0 | 0,551 |

PRIMARY+S1 chỉ mô tả: chuyển tập một phường thành câu đơn và giữ nguyên câu trả lời; không thay C1–C5 của PRIMARY. Phủ thông tin gồm câu đơn và mọi tập (kể cả tập 1). Dấu — nghĩa là không có hỗ trợ.

## 4. So sánh ghép cặp

| So PRIMARY với | Δ thông tin (p) | Δ đơn (p) | Δ đúng (p) | Δ lỗi (p) |
|---|---|---|---|---|
| REF-A18 | +86 (9.9999e-06) | +42 (9.9999e-06) | +42 (9.9999e-06) | +0 (1) |
| DEFAULT-MAIN | -245 (9.9999e-06) | -359 (9.9999e-06) | -82 (1.99998e-05) | -277 (9.9999e-06) |

Đổi dấu hai phía theo cụm. Tái dùng `cluster_sign_flip` của A24: 100.000 mẫu, seed 20261014, liệt kê chính xác nếu số tổ hợp đủ nhỏ. Chỉ C4 so REF-A18 là tiêu chí; so DEFAULT-MAIN là mô tả.

## 5. Tách tầng (chỉ mô tả)

Mẫu số (dòng / cụm): xã **168 / 155**; phường **375 / 252**; đặc khu **3 / 1**; có đường **375 / 275**; không đường **171 / 157**. Cụm có thể xuất hiện trong nhiều tầng.

| Tầng | Hệ | Đơn trả lời / đúng / lỗi | Chính xác [CI] | Tập ≥ 2: chứa / dòng; tỷ lệ [CI] | Tập 1: chứa / dòng | Phủ thông tin |
|---|---|---|---|---|---|---|
| unit:xã | PRIMARY | 42 / 42 / 0 | 1,000 [1,000; 1,000] | 14 / 15; 0,933 [0,778; 1,000] | 3 / 3 | 0,357 |
| unit:phường | PRIMARY | 142 / 125 / 17 | 0,880 [0,821; 0,932] | 82 / 88; 0,932 [0,875; 0,978] | 7 / 8 | 0,635 |
| unit:đặc khu | PRIMARY | 3 / 3 / 0 | 1,000 [—; —] | 0 / 0; — | 0 / 0 | 1,000 |
| with_street | PRIMARY | 153 / 139 / 14 | 0,908 [0,858; 0,953] | 91 / 98; 0,929 [0,875; 0,975] | 10 / 11 | 0,699 |
| without_street | PRIMARY | 34 / 31 / 3 | 0,912 [0,800; 1,000] | 5 / 5; 1,000 [1,000; 1,000] | 0 / 0 | 0,228 |
| unit:xã | REF-A18 | 37 / 36 / 1 | 0,973 [0,909; 1,000] | 15 / 16; 0,938 [0,800; 1,000] | 0 / 0 | 0,316 |
| unit:phường | REF-A18 | 105 / 89 / 16 | 0,848 [0,771; 0,913] | 54 / 54; 1,000 [1,000; 1,000] | 0 / 0 | 0,424 |
| unit:đặc khu | REF-A18 | 3 / 3 / 0 | 1,000 [—; —] | 0 / 0; — | 0 / 0 | 1,000 |
| with_street | REF-A18 | 126 / 112 / 14 | 0,889 [0,830; 0,942] | 69 / 70; 0,986 [0,952; 1,000] | 0 / 0 | 0,523 |
| without_street | REF-A18 | 19 / 16 / 3 | 0,842 [0,650; 1,000] | 0 / 0; — | 0 / 0 | 0,111 |
| unit:xã | DEFAULT-MAIN | 168 / 124 / 44 | 0,738 [0,669; 0,806] | 0 / 0; — | 0 / 0 | 1,000 |
| unit:phường | DEFAULT-MAIN | 375 / 127 / 248 | 0,339 [0,288; 0,389] | 0 / 0; — | 0 / 0 | 1,000 |
| unit:đặc khu | DEFAULT-MAIN | 3 / 1 / 2 | 0,333 [—; —] | 0 / 0; — | 0 / 0 | 1,000 |
| with_street | DEFAULT-MAIN | 375 / 160 / 215 | 0,427 [0,374; 0,480] | 0 / 0; — | 0 / 0 | 1,000 |
| without_street | DEFAULT-MAIN | 171 / 92 / 79 | 0,538 [0,464; 0,615] | 0 / 0; — | 0 / 0 | 1,000 |
| unit:xã | PRIMARY+S1 | 45 / 45 / 0 | 1,000 [1,000; 1,000] | 14 / 15; 0,933 [0,778; 1,000] | 0 / 0 | 0,357 |
| unit:phường | PRIMARY+S1 | 150 / 132 / 18 | 0,880 [0,824; 0,931] | 82 / 88; 0,932 [0,875; 0,978] | 0 / 0 | 0,635 |
| unit:đặc khu | PRIMARY+S1 | 3 / 3 / 0 | 1,000 [—; —] | 0 / 0; — | 0 / 0 | 1,000 |
| with_street | PRIMARY+S1 | 164 / 149 / 15 | 0,908 [0,860; 0,951] | 91 / 98; 0,929 [0,875; 0,975] | 0 / 0 | 0,699 |
| without_street | PRIMARY+S1 | 34 / 31 / 3 | 0,912 [0,800; 1,000] | 5 / 5; 1,000 [1,000; 1,000] | 0 / 0 | 0,228 |

### Theo tỉnh có ≥ 30 dòng

Mỗi tỉnh được ghi bằng một mã phường mới đại diện, như B0; không xuất tên tỉnh. Tỉnh ít hơn 30 dòng chỉ có bảng phân tầng B0.

Mẫu số (dòng / cụm): `00004` **63 / 34**; `10507` **32 / 25**; `25747` **94 / 69**.

| Tầng | Hệ | Đơn trả lời / đúng / lỗi | Chính xác [CI] | Tập ≥ 2: chứa / dòng; tỷ lệ [CI] | Tập 1: chứa / dòng | Phủ thông tin |
|---|---|---|---|---|---|---|
| province_representative_ward:00004 | PRIMARY | 29 / 24 / 5 | 0,828 [0,675; 0,952] | 9 / 9; 1,000 [1,000; 1,000] | 2 / 2 | 0,635 |
| province_representative_ward:10507 | PRIMARY | 9 / 9 / 0 | 1,000 [1,000; 1,000] | 2 / 2; 1,000 [1,000; 1,000] | 1 / 1 | 0,375 |
| province_representative_ward:25747 | PRIMARY | 47 / 45 / 2 | 0,957 [0,891; 1,000] | 19 / 20; 0,950 [0,826; 1,000] | 1 / 1 | 0,723 |
| province_representative_ward:00004 | REF-A18 | 24 / 20 / 4 | 0,833 [0,666; 0,962] | 3 / 3; 1,000 [1,000; 1,000] | 0 / 0 | 0,429 |
| province_representative_ward:10507 | REF-A18 | 7 / 7 / 0 | 1,000 [1,000; 1,000] | 1 / 1; 1,000 [1,000; 1,000] | 0 / 0 | 0,250 |
| province_representative_ward:25747 | REF-A18 | 32 / 30 / 2 | 0,938 [0,840; 1,000] | 12 / 12; 1,000 [1,000; 1,000] | 0 / 0 | 0,468 |
| province_representative_ward:00004 | DEFAULT-MAIN | 63 / 21 / 42 | 0,333 [0,211; 0,462] | 0 / 0; — | 0 / 0 | 1,000 |
| province_representative_ward:10507 | DEFAULT-MAIN | 32 / 13 / 19 | 0,406 [0,250; 0,593] | 0 / 0; — | 0 / 0 | 1,000 |
| province_representative_ward:25747 | DEFAULT-MAIN | 94 / 42 / 52 | 0,447 [0,337; 0,558] | 0 / 0; — | 0 / 0 | 1,000 |
| province_representative_ward:00004 | PRIMARY+S1 | 31 / 26 / 5 | 0,839 [0,700; 0,955] | 9 / 9; 1,000 [1,000; 1,000] | 0 / 0 | 0,635 |
| province_representative_ward:10507 | PRIMARY+S1 | 10 / 10 / 0 | 1,000 [1,000; 1,000] | 2 / 2; 1,000 [1,000; 1,000] | 0 / 0 | 0,375 |
| province_representative_ward:25747 | PRIMARY+S1 | 48 / 46 / 2 | 0,958 [0,894; 1,000] | 19 / 20; 0,950 [0,826; 1,000] | 0 / 0 | 0,723 |

### Theo lớp trả lời

| Tầng | Hệ | Đơn trả lời / đúng / lỗi | Chính xác [CI] | Tập ≥ 2: chứa / dòng; tỷ lệ [CI] | Tập 1: chứa / dòng | Phủ thông tin |
|---|---|---|---|---|---|---|
| B1-BLOCK | PRIMARY | 4 / 3 / 1 | 0,750 [0,250; 1,000] | 0 / 0; — | 0 / 0 | 1,000 |
| PLACE | PRIMARY | 30 / 28 / 2 | 0,933 [0,828; 1,000] | 0 / 0; — | 0 / 0 | 1,000 |
| PLACE_SET | PRIMARY | 0 / 0 / 0 | — | 5 / 5; 1,000 [—; —] | 0 / 0 | 1,000 |
| STREET | PRIMARY | 153 / 139 / 14 | 0,908 [0,858; 0,954] | 0 / 0; — | 0 / 0 | 1,000 |
| X3B_SET | PRIMARY | 0 / 0 / 0 | — | 91 / 98; 0,929 [0,874; 0,978] | 10 / 11 | 1,000 |
| B1 | REF-A18 | 19 / 16 / 3 | 0,842 [0,684; 1,000] | 0 / 0; — | 0 / 0 | 1,000 |
| DEFAULT_SET | REF-A18 | 0 / 0 / 0 | — | 69 / 70; 0,986 [0,955; 1,000] | 0 / 0 | 1,000 |
| STREET | REF-A18 | 126 / 112 / 14 | 0,889 [0,829; 0,943] | 0 / 0; — | 0 / 0 | 1,000 |
| DEFAULT-MAIN | DEFAULT-MAIN | 546 / 252 / 294 | 0,462 [0,418; 0,507] | 0 / 0; — | 0 / 0 | 1,000 |
| B1-BLOCK | PRIMARY+S1 | 4 / 3 / 1 | 0,750 [0,250; 1,000] | 0 / 0; — | 0 / 0 | 1,000 |
| PLACE | PRIMARY+S1 | 30 / 28 / 2 | 0,933 [0,828; 1,000] | 0 / 0; — | 0 / 0 | 1,000 |
| PLACE_SET | PRIMARY+S1 | 0 / 0 / 0 | — | 5 / 5; 1,000 [—; —] | 0 / 0 | 1,000 |
| STREET | PRIMARY+S1 | 153 / 139 / 14 | 0,908 [0,858; 0,954] | 0 / 0; — | 0 / 0 | 1,000 |
| X3B_SET | PRIMARY+S1 | 11 / 10 / 1 | 0,909 [0,700; 1,000] | 91 / 98; 0,929 [0,874; 0,978] | 0 / 0 | 1,000 |

Bảng lớp trả lời chỉ gồm các dòng hệ đã trả lời bằng lớp đó; độ phủ trong nhóm này bằng 1, không phải đóng góp trên toàn bộ bộ chính. CI ở tầng nhỏ chỉ để mô tả. Không suy rộng kết luận C1–C5 cho từng tầng.

## 6. Ba thước đo B0

Tái dùng `src/evaluation/t2_extra_metrics.py`. Câu sai hoặc từ chối đóng góp g = 0. g = log2(số ứng viên / số đơn vị trả về) khi câu trả lời chứa đáp án. Trung bình gồm toàn bộ bộ chính.

| Hệ | g trung bình | g chuẩn hóa TB | Câu sai đơn/tập | Từ chối |
|---|---|---|---|---|
| PRIMARY | 0,821 | 0,404 | 25 | 245 |
| REF-A18 | 0,574 | 0,279 | 18 | 331 |
| DEFAULT-MAIN | 0,885 | 0,462 | 294 | 0 |
| PRIMARY+S1 | 0,821 | 0,404 | 25 | 245 |

Bảng 2×2 chỉ trên câu đơn của từng hệ:

| Hệ | Hệ đúng / default đúng | Hệ đúng / default sai | Hệ sai / default đúng | Cả hai sai | Tổng đơn |
|---|---|---|---|---|---|
| PRIMARY | 78 | 92 | 5 | 12 | 187 |
| REF-A18 | 61 | 67 | 8 | 9 | 145 |
| DEFAULT-MAIN | 252 | 0 | 0 | 294 | 546 |
| PRIMARY+S1 | 82 | 98 | 5 | 13 | 198 |

`tables/c1_stratified.csv` ghi số dòng, đơn, tập và độ phủ thông tin theo loại xã/phường, có/không đường, tỉnh (mã phường đại diện) và số ứng viên, cho cả ba hệ và PRIMARY+S1.

## 7. So mô tả với A24 và tập phát triển

| Tập | Đơn PRIMARY: trả lời / đúng / lỗi | Chính xác | Phủ thông tin |
|---|---|---|---|
| Phát triển 1.055 dòng, v6 ngoài fold (64) | 392 / 362 / 30 | 0,923 | 0,589 gồm X3b |
| A24, 875 dòng (66) | 292 / 264 / 28 | 0,904 | 0,569 |
| C1, 546 dòng | 187 / 170 / 17 | 0,909 | 0,551 |

Các tập khác quần thể và cấu trúc cụm. Đây là so sánh mô tả, không có kiểm định chuyển giao khai báo trước. Tập phát triển gộp B0 có 1.930 dòng (đã gồm A24); không dùng tập này để chọn lại tham số C1.

## 8. Giới hạn và mọi lệch

1. Chỉ một nguồn ngân hàng (Vietcombank). Chưa có C1-GOV đủ căn cứ đáp án. Quyết định 24 cho chấm với một nguồn.
2. Tầng xã 30,77%, dưới mục tiêu 40%; chưa đạt mục tiêu nông thôn.
3. Kiểm mù sơ bộ toàn bộ rồi điều phối điền DUNG, không tick từng dòng. Sai chép chưa phát hiện có thể làm sai đáp án. Đây là lệch so giao thức kiểm từng dòng ở 74, đã được chủ dự án cho phép bằng quyết định 25.
4. Một dòng có chữ bị cắt trong nguồn; hai dòng gán STT vì nguồn in #N/A. Không sửa bản chép hoặc tạo bản sửa. Cả ba vẫn đi qua cùng bộ lọc.
5. Chỉ còn 11 dòng ngoài hợp câu trả lời, nên lấy 11 thay vì mục tiêu 20; đúng luật min(20, số còn lại).
6. Đa giác v6 và OSM có giới hạn đã nêu ở 66. Đáp án độc lập OSM, bằng chứng của hệ vẫn phụ thuộc OSM.
7. Không đổi hệ, ngưỡng, bộ lọc hoặc nhãn sau xem kết quả. Không chạy lại chấm; không sửa mã chấm sau lần chạy. Helper hậu kiểm ban đầu suy sai gốc worktree vì interim là junction sang ổ D. Sửa hai helper trong agent_logs dùng cwd; chỉ chạy lại hậu kiểm/sinh báo cáo, không sửa artifact hay chạy lại score. Log hậu kiểm lỗi `_v1` giữ nguyên, log đạt ở `_v2`.
8. Không cập nhật README/tracker vì prompt 79p chỉ cho ghi script 118, test C1, thư mục run, log và báo cáo 79. Không sửa src, script 100–117, raw, gold, split hoặc bằng chứng đóng băng.
9. (Bổ sung sau review C1, 17/11.) Bộ loại rò rỉ `OVERLAP_USED_SET` chỉ so phía địa chỉ mới với TB729 + A15 + A19 + A24. Hai dòng khác địa chỉ mới nhưng cùng địa chỉ cũ (cùng cơ sở) không bị phát hiện.
10. (Bổ sung sau review C1.) 27 dòng TP.HCM bị loại ở bước giải đáp án vì địa chỉ cũ ghi tỉnh dạng viết tắt "HCM", bộ giải không nhận ra. Bộ chính vì vậy thiếu phần TP.HCM của nguồn; số theo tỉnh ở mục 5 không đại diện cho TP.HCM.
11. (Bổ sung sau review C1.) Danh sách kiểm 670 dòng phủ toàn bộ nguồn chủ yếu do DEFAULT-MAIN trả lời 659/670 dòng [78]. Danh sách không được chọn theo câu trả lời của PRIMARY; kiểm mù vì thế không thiên về dòng PRIMARY trả lời, nhưng cũng không phải mẫu ngẫu nhiên độc lập.

Sau lần chấm này C1 đã được dùng. Hệ phát triển tiếp cần một tập kiểm tra mới.

## 9. Kiểm thử và tái lập

Test tổng hợp C1 + A24: **27/27 PASS**. Kiểm hash trước gold, từ chối ghi đè, so sánh câu trả lời, danh sách kiểm, phủ kết quả kiểm, từ chối SAI/pending, lọc trùng có A24, tập 1, CI C2 và ranh giới C1–C5.

Hậu kiểm chỉ đọc: **PASS**. Toàn bộ 21 SHA đầu vào, 41 SHA mã nguồn và SHA đầu ra khớp manifest. Chín CSV đều có BOM UTF-8, schema đầy đủ và không trùng bản ghi. Không có cột địa chỉ trong CSV. Các tổng đơn/đúng/lỗi, tập và mẫu số bộ chính khớp nhau. Danh sách 19 lỗi toàn repo được so tên với log mốc 78 và trùng hoàn toàn.

Toàn repo: **1.094 test, 5 FAIL / 14 ERROR / 9 SKIP**. Cùng 19 lỗi ở các nhóm artifact/dữ liệu, demo, T1 và kết quả đóng băng như mốc 78; không có lỗi C1/A24. Toàn repo chưa xanh. Log: `data/interim/agent_logs/c1_score_targeted_20261116_v1.log`, `c1_score_full_tests_20261116_v1.log`, `c1_score_execution_20261116_v1.log`, `c1_score_output_validation_20261116_v2.log`.

```bash
cd /mnt/c/Users/quang/orca/workspaces/DACN/Research_new_to_old
source ~/.venv_dacn/bin/activate
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python -m scripts.118_run_t2_c1_vcb --score \
  --out-dir data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_t2_c1_vcb tests.test_t2_a24_final_reserve -v
```

Lệnh score là lệnh đã dùng, **không chạy lại để chấm**. Thư mục đã tồn tại sẽ bị từ chối trước đọc đầu vào. Cần bốn file có SHA trên, manifest A24 `_v2`, gazetteer, snapshot, đa giác v6/v4, bộ đệm đường C1 và named places như manifest. `run_manifest.json` ghi SHA đầu vào, mã, tham số và SHA của mọi CSV/metrics. Đầu ra CSV dùng UTF-8-sig; không chứa địa chỉ.
