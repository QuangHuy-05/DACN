# Prompt cải thiện kết quả, đợt 2: A2 (T2 mới→cũ) và B1 (chương kết quả phần 2)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. **Mốc test:** 695 test, 687 PASS / 8 SKIP / 0 FAIL (đo 21/10/2026).
Ràng buộc chung: không chọn luật/ngưỡng bằng test Sprint 3; kết quả âm hợp lệ; không sửa run và báo cáo cũ; KHÔNG chạm data/reference/ (file nguồn hành chính).

---

## A2 — T2 mới→cũ: chọn bằng tên đường và cho phép từ chối (Sonnet 5.5 high)

```text
NHIỆM VỤ: giảm lỗi im lặng của T2 chiều mới→cũ. Hiện DEFAULT-MAIN đúng 46/600 (0,077) với 554/600 lỗi im lặng; STRICT luôn từ chối (600/600). Đánh giá hai hướng, không huấn luyện:
(1) T2-STREET-REV: với phường mới có nhiều phường cũ, chọn phường cũ có bằng chứng tên đường (và nếu có, số nhà) trong dữ liệu OSM cũ, theo đúng cách T2-STREET của WP1 làm cho chiều cũ→mới;
(2) đường cong độ phủ–độ chính xác (risk–coverage): trả lời khi chắc (ứng viên duy nhất hoặc bằng chứng đường đủ mạnh), từ chối khi không; báo accuracy trên phần trả lời, tỷ lệ phủ, và số lỗi im lặng
ở từng mức. Mục tiêu đo: giảm lỗi im lặng bao nhiêu với cái giá độ phủ bao nhiêu.

File bạn sở hữu: src/evaluation/t2_reverse.py, scripts/86_run_t2_reverse.py, tests/test_t2_reverse.py,
data/processed/evaluation/sprint04/t2_reverse_20261021_v1/, docs/sprints/sprint_04/33_t2_reverse_results.md.

Đọc: docs/sprints/sprint_04/09_t2_baseline_results.md (§3, §5, §6 T2-STREET và lọc rò rỉ L1/L2, §8, §10), reviews/review_wp1_20261013.md, 14_group1_summary.md (b3, c1).
Tái dùng, không viết lại: src/evaluation/t2_lookup.py (T2Table, resolve_lookup, StreetIndex, build_street_index, resolve_street, street_key, DEFAULT_MAIN, STRICT), src/evaluation/t2_scorer.py,
src/evaluation/stats.py (cluster_bootstrap_ci, paired_bootstrap_delta).

SỰ THẬT ĐÃ KIỂM (đo 21/10, từ run t2_baseline_20261014_v1 và báo cáo 09/14; tái lập trước khi làm):
- Data 07: 600 cặp (B 244, M 356), 23 mã phường mới; mới→cũ DEFAULT-MAIN 0,077 [0,040; 0,224] với 554 lỗi im lặng; STRICT 0,000 (luôn abstain); khóa mới giải tất định 4,1%; trung bình 3,20 phường cũ/phường mới.
- T2-STREET cũ→mới (E2): L2 0,993 so với mặc định 0,965; tỷ lệ bằng chứng 89,0% (L1) / 42,1% (L2); rò rỉ hàng xóm: 162/600 chuỗi có tên đường chưa xuất hiện trong chỉ mục L2.
  Kết quả T2-STREET nằm trong tables/t2_e2_street.csv và t2_e2_street_index.csv.

Thiết kế bắt buộc:
1. Chỉ mục bằng chứng lấy từ OSM đã có (snapshot cũ / dữ liệu sạch như WP1), lọc rò rỉ y như L2 của WP1: không chứa chính cặp (số nhà, đường) của dòng Data 07 đang chấm. Ghi số dòng chỉ mục và tỷ lệ bằng chứng.
2. Mọi tham số (ngưỡng bằng chứng, mức từ chối) chọn TRƯỚC khi chấm và ghi vào run_manifest; nếu cần chọn, dùng một tập tách cụm (ví dụ chia 23 phường mới bằng seed 42 thành phần chọn/phần báo) và báo rõ.
3. Báo: accuracy, coverage, lỗi im lặng (/600), accuracy trên phần trả lời; CI cụm theo phường mới (23 cụm) và nêu số cụm; so ghép cặp với DEFAULT-MAIN. Phân tầng B/M và "nhập chủ yếu/một phần".
4. Nêu giới hạn: tính vòng lặp (Data 07 xác minh bằng chính bảng nguồn), cụm ít, Hà Nội chiếm đa số; không ngoại suy ra địa chỉ ngoài Data 07.

XONG KHI: báo cáo 33 có bảng so DEFAULT-MAIN/STRICT/T2-STREET-REV, đường risk–coverage, kết luận; tái lập từng byte; test PASS; bộ test cũ không đổi.
```

---

## B1 — Chương kết quả phần 2: T0, H2–H4, E1, A1, A3 (Sonnet 5.5 high)

```text
NHIỆM VỤ: viết phần 2 của chương kết quả LaTeX đã có (docs/report/chapter_results.tex, phần 1 đã commit 0f69478): kết quả T0 (bảng b1 báo cáo 14, độ tin cậy, đa seed), H2, H3 (Tầng 1 + Tầng 2 neural của
báo cáo 32), H4, E1 (Tầng 1 + Tầng 2), ablation ràng buộc và H1 (báo cáo 13), và hai mục mới: T1-PIPE-CTX (báo cáo 31, kết quả âm) trong phần T1, Tầng 2 trong phần H3/E1. Cập nhật đoạn E2 của phần 1
bằng kết quả G2-7a (báo cáo 23: NEEDS_NEW_SOURCE). Không chạy thí nghiệm mới, không sửa báo cáo gốc.

File bạn sở hữu: docs/report/chapter_results.tex, docs/report/number_sources.csv, docs/report/main.tex, docs/report/README.md, scripts/79_check_report_numbers.py, tests/test_report_numbers.py.

Nguồn số: báo cáo 11, 12, 13, 14 (và group1_summary_20261015_v2/tables), 23, 31, 32 cùng run tương ứng trong data/processed/evaluation/sprint04/. Đọc reviews của từng gói (review_wp3a/wp3b/wp4/wp5,
review_g2_7a_20261018, review_a1_20261021, review_a3_20261021) để giữ đúng diễn giải đã sửa.

Yêu cầu: giữ quy tắc của phần 1 (mọi số có dòng trong number_sources.csv, scripts/79 mã thoát 0; \hang chỉ cho hằng số định nghĩa); giữ nguyên trạng thái giả thuyết của báo cáo 14, chỉ nêu
"bằng chứng bổ sung" từ A3 cho H3/E1 và ghi rõ đề xuất nâng trạng thái là của báo cáo 32, chưa phải quyết định của báo cáo 14; nhãn LOCAL_CPU_RETRAINED, POST_HOC_SECONDARY, stress track đầy đủ;
"không phân biệt được" không phải "tương đương"; A1 phải nói rõ là kết quả âm và ý nghĩa về dữ liệu cùng generator. Biên dịch xelatex --disable-installer sạch (nếu đòi gói, dừng và báo).
Không địa chỉ thật từ TB729/TB243.

XONG KHI: chương đủ phần 1 + phần 2, PDF biên dịch, scripts/79 mã thoát 0, test PASS, bộ test cũ không đổi.
```
