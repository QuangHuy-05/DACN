# Prompt G3-1 (phần 1): chương kết quả — T2, T1/H5, phân tích lỗi, evaluation card, giới hạn

Dùng như [17_agent_prompts_group2_group3.md](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. **Mốc test:** 539 test, 531 PASS / 8 SKIP / 0 FAIL (đo 15/10/2026). Phạm vi dự án: nội bộ trường ([24](../24_owner_decisions_20261015.md)).

**Định dạng (phiên điều phối chọn, trường chưa có mẫu):** LaTeX biên dịch bằng XeLaTeX ra PDF, tiếng Việt, khổ A4, một file nguồn mỗi chương. Lý do: máy có MiKTeX (`xelatex`, `pdflatex` trên Windows; đo 18/10), slide Sprint 3 đã dùng LaTeX, và PDF là định dạng nộp phổ biến. Khi trường có mẫu, chỉ cần đổi lớp tài liệu. Không có `pandoc`.

```text
NHIỆM VỤ: viết bản nháp phần 1 của chương "Kết quả thực nghiệm và phân tích" cho báo cáo ĐACN, gồm: (1) thiết lập đánh giá và dữ liệu
dùng cho T2/T1; (2) kết quả T2 (hai chiều, mức chuẩn hóa, lỗi im lặng, E2, E3); (3) kết quả T1 và H5; (4) phân tích lỗi định tính T2 và T1
với ví dụ thật; (5) evaluation card; (6) giới hạn và đe dọa tính hợp lệ. T0, H2–H4, E1 và kết quả Nhóm 2 thuộc phần 2, KHÔNG viết ở đây
(chỉ để mục trống có ghi "phần 2").
Không chạy thí nghiệm mới, không sửa kết quả, không sửa báo cáo 09–14.

File bạn sở hữu: docs/report/chapter_results.tex, docs/report/main.tex (khung tối thiểu để biên dịch chương), docs/report/number_sources.csv,
docs/report/README.md, scripts/79_check_report_numbers.py, tests/test_report_numbers.py. Bản PDF biên dịch đặt ở docs/report/build/ (không commit
file phụ .aux/.log; thêm docs/report/build/ vào danh sách cần bỏ qua bằng cách ghi trong README, KHÔNG sửa .gitignore).

Nguồn số liệu duy nhất (chỉ đọc):
- docs/sprints/sprint_04/14_group1_summary.md và data/processed/evaluation/sprint04/group1_summary_20261015_v2/tables/ (unified_cells.csv, hypotheses.csv, cells.csv)
- Báo cáo gốc 09 (T2), 10 (T1/H5), 11 (độ tin cậy) và thư mục run t2_baseline_20261014_v1, t1_h5_20261015_v1, t1_h5_tier2_local_20261016_v1
- 19_data_feasibility_g2_6.md (E2, T2 loại A/C sau G2-6), 20_t3_specification.md (chỉ một đoạn ngắn nối sang T3, không lặp đặc tả)

Yêu cầu:
1. MỌI con số trong chương có một dòng trong number_sources.csv: khóa, giá trị như in, file nguồn, vị trí (cột/khóa JSON hoặc mục báo cáo).
   scripts/79 đọc number_sources.csv, đọc giá trị từ file nguồn, so với giá trị in (cho phép làm tròn như báo cáo 14), và kiểm mọi số trong
   chapter_results.tex (regex số thập phân kiểu Việt) đều có trong CSV. Mã thoát khác 0 nếu lệch hoặc thiếu.
2. Giữ nguyên trạng thái giả thuyết của báo cáo 14 (H5 NOT_SUPPORTED, E2 INCONCLUSIVE, E3 SUPPORTED); không nâng hạng, không làm mềm.
   E2: thêm kết quả G2-6 (0 đơn vị có ≥ 2 đích hợp lệ sau bộ lọc) và ghi G2-7a đang kiểm 298 dòng — không đoán kết quả.
3. Viết đúng các cảnh báo đã có: test Sprint 3 bị quan sát (số là hậu nghiệm); 0,965 do cách lấy mẫu Data 07 và tính vòng lặp bảng–benchmark;
   Lai cùng một generator, support 5 (LOW_SUPPORT); "không phân biệt được" không phải "tương đương"; LOCAL_CPU_RETRAINED tách khỏi Kaggle.
4. Phân tích lỗi: ít nhất 3 ví dụ T2 (một lỗi im lặng mới→cũ, một ca M "một phần", một NO_MATCH do chuẩn hóa) và 3 ví dụ T1 (một Lai bị
   DYN đoán sai, một ca T1-PIPE đúng mà DYN sai, một ca khong_ro), mỗi ví dụ lấy từ predictions/bảng đã có, ghi ID và file; không bịa.
   Địa chỉ ví dụ chỉ lấy từ Data 06/07 hoặc test Sprint 3 (đã có trong repo), không lấy từ TB729/TB243.
5. Evaluation card: nhiệm vụ, dữ liệu (cỡ, nguồn, provenance), metric, cách tính CI (mẫu/cụm, số cụm), hệ thống, phần cứng, giới hạn.
6. Biên dịch: `xelatex` (Windows, MiKTeX) ra docs/report/build/main.pdf; nếu MiKTeX đòi tải gói, DỪNG và báo tên gói, không tự cài.
   Font: dùng font có sẵn hỗ trợ tiếng Việt (ví dụ Times New Roman qua fontspec) hoặc font trong docs/sprints/sprint_03/presentation_v1/fonts.
7. Tiếng Việt học thuật, câu ngắn, không quảng cáo; bảng dùng booktabs nếu có sẵn.

XONG KHI: main.pdf biên dịch được, scripts/79 mã thoát 0, test mới PASS, bộ test cũ không đổi, README ghi lệnh biên dịch và kiểm số.
```
