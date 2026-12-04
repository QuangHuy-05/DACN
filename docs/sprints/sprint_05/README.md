# Sprint 5: mục lục

Bắt đầu 18/11/2026 (quyết định 27 của [sprint_04/24](../sprint_04/24_owner_decisions_20261015.md)). Trạng thái Sprint 4: [sprint_04/README.md](../sprint_04/README.md), [status_log](../sprint_04/status_log.md).

| File | Nội dung |
|---|---|
| [00_sprint5_plan.md](00_sprint5_plan.md) | Kế hoạch: S1 nghị quyết các tỉnh, S2 danh mục thôn → xã cũ, S3 tập kiểm tra nông thôn |
| [01a_s1_scouting.md](01a_s1_scouting.md) | S1: 105 nghị quyết UBTVQH (51 đợt 2023–2025, 54 đợt 2019–2021), đã tải 47 PDF |
| [01b_s2_scouting.md](01b_s2_scouting.md) | S2: 2/14 văn bản đạt một phần (danh sách thôn của Ủy ban Dân tộc), nguồn tốt hơn bị chặn |
| [01c_s3_scouting.md](01c_s3_scouting.md) | S3: 12 tài liệu ngân hàng có cặp cũ/mới (~761 dòng), xã cũ chỉ ~6–7% |
| [02_s3_declaration.md](02_s3_declaration.md) | Khai báo trước S3 (ACB, Kienlongbank, Shinhan), duyệt 20/11 (quyết định 29) |
| [03_s1_extract_gate.md](03_s1_extract_gate.md) | S1: trích 187 điều khoản "nhập toàn bộ" (10 tỉnh), kiểm tay 30/30, cổng PASS 75 dòng |
| [04_s1_declaration.md](04_s1_declaration.md) | Khai báo lớp S1 (đa giác v7), tiêu chí S1-C1..C4 |
| [05_s1_results.md](05_s1_results.md) | Lớp S1: NEGATIVE theo khai báo (tập mới 39/42); câu đơn mới 29/29 |
| [06_s3_transcription.md](06_s3_transcription.md) | Chép S3: 565 dòng (ACB 396, Kienlongbank 137, Shinhan 32), 0 UNCLEAR |
| [07_s3_label_free.md](07_s3_label_free.md) | S3 không nhãn: bộ chính 468, câu trả lời đóng băng, gói kiểm mù 337 dòng |
| [08_s3_results.md](08_s3_results.md) | Chấm S3 một lần: PRIMARY-v3 đạt C1, C3, C5; trượt C2 (0,935) và C4 (−5 đúng, +1 lỗi so PRIMARY+S1) |
| [09_cleanup_20261121.md](09_cleanup_20261121.md) | Dọn dẹp: xoá 7,2 GB lấy lại được, chuyển prompt Sprint 4 vào prompts/ |
| [10_project_review_and_improvement_plan.md](10_project_review_and_improvement_plan.md) | Duyệt dự án: kết quả khả quan, 8 điểm yếu, research, phương án A1–A5, B1–B4, C1–C3 |
| [10a](10a_research_boundaries.md), [10b](10b_research_rural.md), [10c](10c_research_calibration.md), [10d](10d_research_parsing_t1_t3.md) | Research: ranh giới cũ; nông thôn; tập trả lời có đảm bảo; T0/T1/T3 và nhãn |
| [11_research_existing_tools.md](11_research_existing_tools.md) | Khảo sát công cụ chuyển đổi địa chỉ hiện có (VNPost, VietMap, TrackAsia, thư viện mã nguồn mở) |
| [12_a3_geometry_speedup.md](12_a3_geometry_speedup.md) | A3 tăng tốc hình học: tương đương 2.476/2.476 dòng, nhanh khoảng 1,6–1,9 lần |
| [13_a1_honest_evaluation.md](13_a1_honest_evaluation.md) | A1: theo nguồn, không kém hơn, meta-analysis (gộp câu đơn 0,905, tập 0,952), công suất |
| [14_a2_declaration.md](14_a2_declaration.md) | Khai báo A2: tập trả lời có đảm bảo theo tầng bằng chứng, LOSO |
| [15_a2_results.md](15_a2_results.md) | A2: NEGATIVE (độ phủ −0,049 > 0,03); câu đơn 0,911, tập 0,960, lỗi 104 → 83 |
| [16_b1_declaration.md](16_b1_declaration.md) | Khai báo B1: crosswalk topo với đa giác 3.321 xã mới (cắt, loại lệch mốc, bù phần thiếu) |
| [17_b1_results.md](17_b1_results.md) | B1: NEGATIVE (câu đơn mới ≤ 11/18, +12 thông tin, 5 lỗi mới / 0 sửa) |
| [18_a4_declaration.md](18_a4_declaration.md), [19_a4_results.md](19_a4_results.md) | A4: phân tầng nhãn Lai T1; phần lớn nhãn Lai của dữ liệu sinh đọc được như một hệ |
| [20_a5_declaration.md](20_a5_declaration.md), [21_a5_results.md](21_a5_results.md) | A5: T3 bản luật; precision 1,000, recall 0,330, 62% không xác định |
| [22_weakness_analysis.md](22_weakness_analysis.md) | Phân tích điểm yếu hệ chính và so sánh sáu môi trường |
| [23_research_synthesis_and_plan.md](23_research_synthesis_and_plan.md), [23a](23a_research_gemini_hydrogen.md) | Research Gemini Hydrogen: 7 phương án, soát với các hướng đã thử, kế hoạch G0–G4 |
| [24_g0_gates.md](24_g0_gates.md) | G0 cổng không nhãn: PA2a qua (32 câu đơn), PA2b trượt (0), PA3 trượt (29/30) |
| [25_o0_download.md](25_o0_download.md), [26_o1_gates.md](26_o1_gates.md) | Tải Overture + Open Buildings; cổng O1: Overture lặp OSM (loại), toà nhà qua cổng (79 dòng) |
| [27_g1_bld_declaration.md](27_g1_bld_declaration.md), [28_g1_bld_results.md](28_g1_bld_results.md) | G1-BLD: NEGATIVE; mật độ toà nhà chọn đúng chỉ khoảng 0,70 |
| [29_cv0_gates.md](29_cv0_gates.md) | CV0 cổng tăng độ phủ: PhoBERT 91 dòng, tập 4–5 phường 69 dòng |
| [30_llm0_runtime.md](30_llm0_runtime.md) | Runtime LLM cục bộ: Qwen2.5-7B Q4, llama-server, 7–9 token/giây |
| [31_llm1_declaration.md](31_llm1_declaration.md), [32_llm1_results.md](32_llm1_results.md) | LLM1 tầng hai: NEGATIVE (V-RAG 0,778; V-KNOW 0,32–0,38) |
| [33_cv1_declaration.md](33_cv1_declaration.md), [34_cv1_results.md](34_cv1_results.md) | CV1: H1 PhoBERT NEGATIVE (0,875); H2 tập 4–5 phường SUPPORTED (71/71, độ phủ 0,574 → khoảng 0,60) |
| [35_modes_declaration.md](35_modes_declaration.md), [36_modes_results.md](36_modes_results.md) | So sánh ba chế độ: M1 0,601 / M2 0,633 / M3 0,668 độ phủ; luật chọn M3 (đạt sát ngưỡng) |
| [37_a5b_declaration.md](37_a5b_declaration.md), [38_a5b_results.md](38_a5b_results.md) | A5b T3 với PhoBERT-CRF: recall 0,149 (kém); kết hợp 0,346 (nhỉnh hơn A5) |
| [39_t1_gate.md](39_t1_gate.md) | Cổng T1: chỉ 16 mẫu Lai trong train (13 phân biệt được); dùng T1-PIPE làm hệ T1 chính |
| [40_ann2_agreement.md](40_ann2_agreement.md) | Đồng thuận người – mô hình (Codex gán mù 49 mẫu): F1 span 0,862–0,923, Kappa T1 0,937 |
| [41_guideline_addendum.md](41_guideline_addendum.md) | Phụ lục guideline: ba quy tắc chủ dự án chốt sau phân tích bất đồng |
| [42_a5c_declaration.md](42_a5c_declaration.md), [43_a5c_results.md](43_a5c_results.md) | A5c T3: luật ánh xạ span Ngo/Hem dạng số nhà → SoNha; kết hợp recall 0,369, F1 0,539, precision 1,000 |
| [44_iaa_package_guide.md](44_iaa_package_guide.md) | Gói gán nhãn cho người gán thứ hai (49 mẫu) để đo IAA hai người; script chấm 140 |
| [45_s4_bidv_declaration.md](45_s4_bidv_declaration.md), [46_s4_bidv_results.md](46_s4_bidv_results.md) | Tập ngoài thứ bảy BIDV (199 cặp, bộ chính 181): M2 câu đơn 0,949 (56/59), phủ 0,580; mô tả, cỡ mẫu nhỏ |
| [47_runtime_measurement.md](47_runtime_measurement.md) | R1: thời gian chạy CPU; T0 PhoBERT-CRF 22 ms/địa chỉ (batch 1), nạp 97 s, 1,36 GB; T1-PIPE 0,04 ms; demo không neural 0,15 ms; M2 theo lô 1,1 s/dòng, không có độ trễ theo địa chỉ |
| [48_bidv_error_analysis.md](48_bidv_error_analysis.md) | Phân tích lỗi M2 trên BIDV (gói E1): 3 lỗi im lặng đều lớp STREET (lệch ranh giới, đường trùng tên), 6 tập sai, 76 từ chối (thiếu đường/OSM/đa giác), nông thôn 2/16; chỉ chẩn đoán |
| 49_demo_web | D1: demo web cục bộ; chạy `python -m scripts.144_demo_web` rồi mở http://127.0.0.1:8090/ ; mô tả ở mục "Giao diện web" của `docs/sprints/sprint_04/22_demo_readme.md` |
| [50_test_run_20261204.md](50_test_run_20261204.md) | Chạy toàn bộ kiểm thử 04/12: 1.330 bài, 10 bỏ qua, 5 lỗi do thiếu tệp gitignore |
