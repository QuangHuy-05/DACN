# Bản đồ nguồn số: Báo cáo tiến độ Sprint 4

Đối chiếu từng slide của `sprint4_progress_report.pdf` (15 trang) với báo cáo đã commit. Không có số nào được tính mới; làm tròn ghi ở cột "Trên slide". Trạng thái chốt 02/11/2026.

Tài liệu trong `docs/sprints/sprint_04/` ghi tắt theo số đầu tên file (34 = `34_sprint4_summary_for_slides.md`).

## Trạng thái đã kiểm trước khi viết

| Mục | Kết quả kiểm | Cách ghi trên slide |
|---|---|---|
| `data/interim/annotation/sprint04/repeat_round2_export_20261027/` | Trống (02/11) | Vòng 2 "chưa xong" |
| `data/interim/annotation/sprint04/track_export_20261020/` | Trống (02/11) | Track "chưa xong" |
| Bộ test | 713 test, 705 PASS / 8 SKIP / 0 FAIL, đo 21/10 (AGENTS.md mục 9) | Không đưa lên slide; ghi ở đây |
| Số trang chương kết quả | `docs/report/build/main.pdf` có 22 trang | 22 trang |
| Đầu ra demo slide 12 | Chạy lại lệnh ví dụ B trong `~/.venv_dacn` ngày 02/11: khớp 22 §4 | Rút gọn, đánh dấu "..." |

## Theo từng slide

| Slide | Số hoặc khẳng định | Trên slide | Nguồn |
|---|---|---|---|
| 1 | Đề tài, GVHD, thành viên, MSSV | Giữ nguyên | `docs/sprints/sprint_03/presentation_v1/sprint3_review_sprint4_plan.tex`, slide 1 |
| 2 | Phân công hai thành viên, 562 mẫu | Theo prompt | 17j mục 1b; **do phiên điều phối đề xuất, chờ chủ dự án xác nhận** |
| 3 | Địa chỉ trước/sau | 12C, Phố Hàng Cót; Hàng Mã, Hoàn Kiếm | `data/processed/benchmark/07_bidirectional_pairs_verified.csv`, dòng 3, `node:11675985421`, cột `DiaChi_Cu`, `DiaChi_Moi` |
| 3 | Mốc 01/07/2025, bỏ cấp huyện, sáp nhập tỉnh và xã | Như nguồn | 34 §0 |
| 3 | Hàng Mã sang Hoàn Kiếm: `Hợp nhất toàn bộ` | "phường sáp nhập" | Data 07 dòng 3, cột `HinhThucSapNhap` |
| 14 | Tách thành phần "Gần xong": đề cương mục 5.1 có Deepparse, mục 6 giao "Baseline đầy đủ"; giấy phép đã có trả lời upstream, chưa chạy | Nhãn "Gần xong"; slide 15: "Deepparse: giấy phép đã rõ, chờ quyết định chạy" | Phiên điều phối chọn phương án (b) của review Q3; 24 quyết định 4; `reviews/review_slides_20261102.md` |
| 4 | 7/9 giả thuyết và thí nghiệm đã kiểm | 7 trong 9 | 34 §0 |
| 4 | 562 mẫu, 0 trùng corpus Sprint 3 | Như nguồn | 34 §2.3; 27 |
| 4 | Pilot 19 mẫu; vòng 1 gán lặp 30 mẫu | Như nguồn | 34 §2.4, §2.6 |
| 4 | Chương kết quả 22 trang, 799 số có dòng nguồn | "22 trang, mọi số có nguồn" | 34 §3.3 |
| 5 | F1 HEUR-JW 0,9112; CRF-INDEP 0,9076; PHOBERT-CRF 0,9843; PROPOSED-DYN 0,9821 | 0,91 / 0,91 / 0,98 / 0,98 | 34 §1.3; 14 |
| 5 | Không phân biệt được: Δ +0,0022 [−0,0091; +0,0137] | Chỉ lời; số trong ghi chú | 34 §1.3 |
| 5 | Ba seed: 0,9787 ± 0,0030; 0,9783 ± 0,0111 | Chú thích, nguyên số | 34 §1.3; 11 |
| 5 | 4 nhãn support 0 trên test | "4 nhãn hiếm" | 34 §1.7 |
| 6 | Accuracy DYN 0,719; HEUR-JW 0,922; T1-PIPE-PCRF và T1-PIPE-DYN 0,969 | 0,72 / 0,92 / 0,97 | 34 §1.4; 10 §6 |
| 6 | 64 mẫu, `Lai` support 5; DYN `Lai` recall 0,000 | Như nguồn | 34 §1.4 |
| 6 | Chênh T1-PIPE so với HEUR-JW +0,047 [0,000; 0,103] | "chưa đủ chắc" | 10 §6 (dòng T1-PIPE-PCRF) |
| 6 | Accuracy `synth_eval` ba lần huấn luyện: T1-PIPE-PCRF 0,494; DYN có ngưỡng 0,541 | khoảng 0,49 và 0,54 | 14 dòng 83, 85 (b2) |
| 6 | Nhãn cột thứ ba: span của mô hình neural + gazetteer | "Mô hình tách + bảng hành chính" | 34 §1.4 (T1-PIPE-PCRF, T1-PIPE-DYN) |
| 6 | Ba seed DYN có ngưỡng 0,740 ± 0,092 | Chú thích, nguyên số | 34 §1.4; 14 (H5) |
| 7 | Cũ→mới 0,965; mới→cũ 0,077; lỗi im lặng 554/600 | Như nguồn | 34 §1.5; 09 |
| 7 | 95,3% khóa cũ, 4,1% khóa mới | Như nguồn | 09 (9.564/10.035; 135/3.316) |
| 7 | 14 phường cũ vào Phường Hoàn Kiếm; 5 tên trên hình, đều `Hợp nhất toàn bộ` | 5 tên + "9 phường cũ khác" | 22 §4 ví dụ B (ứng viên 6, 7, 8, 9, 11) |
| 7 | 0,965 và 0,077 là của tra bảng với luật mặc định (`T2-LOOKUP-DEFAULT-MAIN`) | Nêu ở tiêu đề | 14 b3 |
| 7 | Data 07: 600 cặp, chỉ B và M, oracle-segmentation | Chú thích lời thường | 34 §1.5 |
| 8 | Lỗi im lặng 554 → 264 → 24; độ phủ 1,000 → 1,000 → 0,433 | 554 / 264 / 24; 100% / 100% / 43% | 34 §4.2; 33 |
| 8 | Đúng khi trả lời 0,908 | 90,8% | 34 §4.2; 33 |
| 8 | Phần lớn công của tên đường (554 → ~114 → 24) | Chỉ lời; số trong ghi chú | 33 mục kết luận 2 |
| 8 | 14/23 cụm phường; hỏng ở lát "Tách — một phần" | Như nguồn | 34 §4.2 |
| 8 | 90,8% là cận trên | Chú thích | 33 §7 |
| 9 | Δ đảo ngược −0,455 / −0,382; bỏ phẩy −0,241 / −0,257; hạ chữ −0,063 / −0,066 | Vẽ độ lớn, nguyên số | 32 §1, §2 |
| 9 | "khoảng 0,4; 0,25; 0,06" | Làm tròn theo prompt | 17j mục 9; 32 |
| 9 | Không kết luận mô hình nào bền hơn | Chú thích | 32 §1 |
| 10 | Trạng thái 9 mục | Dịch lời thường | 34 §1.2 |
| 10 | E2 chưa kết luận ở chiều cũ→mới; kết quả slide 8 là bổ sung | Chú thích | 14 hàng E2; 33 §6 ý 1 |
| 10 | Câu hỏi của từng mã | Viết lại lời thường | `docs/proposal/de-cuong-dacn-dia-chi-tieng-viet.pdf` tr. 8–9 |
| 10 | H1, H4, E2 thuộc đồ án tốt nghiệp; H2, H3, H5, E1, E3 thuộc học kỳ này | Như nguồn | Đề cương tr. 10; 14 |
| 11 | 2 văn bản, 562, pilot 19, gán lặp 30, track 516 | Như nguồn | 34 §2.3–2.7 |
| 11 | 562 = 14 + 30 + 516 + 2; pilot 19 = 14 + 5 | Chú thích | 34 §2.3, §2.4 |
| 11 | Vòng 1 xong 20/10; 168 giờ, được phép từ 27/10 | "Chờ 7 ngày" | 34 §2.6 |
| 12 | Lệnh và đầu ra ví dụ B, cờ AMBIGUOUS, 14 ứng viên | Rút gọn | 22 §4 ví dụ B; chạy lại 02/11 |
| 12 | Cặp quan sát: Phường Hàng Mã, ứng viên 9 | Như nguồn | 22 §4 |
| 12 | Bốn kết luận T3 | Rút gọn tên | 34 §3.1; 20 |
| 13 | 11/11 mẫu `cu` tên trùng trên test bị đổi sai | "sai 11/11 mẫu hệ cũ" | 34 §4.1; 31 |
| 13 | 63/199 dòng do AI khác đọc lại, 63/63 khớp; chưa có người duyệt hết | "AI khác đọc lại 63/199 dòng, không lỗi"; nhãn "Đang kiểm" | `reviews/review_g2_2b_20261019.md`; 25 |
| 13 | Thiếu đĩa, sau đó chạy được | "Đã xử lý" | 15 §0; 32 §0 |
| 14 | Hạn 16/11; tuần 13–14; tuần 15 | Như nguồn | 34 §6; 15 §4; 18 §2 |
| 14 | Track dừng khi hết hạn; `NOT_COMMITTED` nếu không đạt | Chú thích lời thường | 24 mục 9; 18 §5 |

## Số chỉ có trong ghi chú người nói

| Số | Nguồn |
|---|---|
| Hiệu DYN so với HEUR-JW −0,203 | 34 §1.2 |
| 335/335 và 21/21 cặp Data 07 | 34 §1.5 |
| Khoảng 114 lỗi khi từ chối ngẫu nhiên | 34 §4.2; 33 |
| Hạ chữ gấp khoảng 3 lần CRF | 32 §2 |
| 1,55 phút/mẫu (trung vị) | 34 §2.4 |
| 0,295 → 0,903; 0,922 → 0,750 | 34 §4.1; 31 |
| Cận trên tỷ lệ lỗi chép khoảng 4,8% (63 dòng), khoảng 11% (27 dòng ngẫu nhiên) | `reviews/review_g2_2b_20261019.md` |
| Accuracy DYN không ngưỡng 0,880 | 34 §1.4 |
| Mốc so độ bền 0,984 / 0,986 và 0,979 / 0,978 | 32 §1, §2 |
| 1,55 phút/mẫu là cận trên | 34 §2.4; 29 |
| Giấy phép MIT của Deepparse theo trả lời upstream, chưa kiểm model card | 24 quyết định 4 |

## Cố ý không đưa lên slide như kết quả

Độ ổn định người gán, kết quả trên track, holdout, Deepparse, E4, H1 (34 §6).

**Cập nhật 02/11:** chủ dự án bỏ slide Tiến độ; số slide từ 5 trở đi lùi một. Nhãn "Gần xong" của Tách thành phần (Deepparse) nằm trên slide đã bỏ, nên hiện chỉ còn dòng Deepparse ở slide kế hoạch.

**Cập nhật lần 2 (chủ dự án góp ý):** bỏ slide Tổng hợp giả thuyết và slide Dữ liệu mới; thêm hai slide kỹ thuật ở vị trí 5 và 6; số slide ở các bảng trên là của bản trước. Thứ tự hiện tại: 1 bìa, 2 phân công, 3 bài toán, 4 công việc, 5–6 kỹ thuật, 7 T0, 8 T1, 9 T2, 10 cải thiện, 11 độ bền, 12 sản phẩm, 13 khó khăn, 14 kế hoạch.

| Slide | Số | Nguồn |
|---|---|---|
| 5 | Ngưỡng 0,7, biên 0,2; cấm QuanHuyen khi hệ mới | 13 §2, §9; `src/modeling/proposed_dynamic.py` |
| 5 | Jaro-Winkler 0,86 | slide Sprint 3, `model_matrix.md` |
| 6 | 10.597 cạnh; 9,07 ứng viên; 8.706 dòng; 4.123 tên đường; 30/06/2025 | 14 b3; 33 §2 |
| 6 | 0,008 → 0,965 | 14 c1 |
| 14 | 30 mẫu; 516 mẫu; 6 xã | 27; 21 |
