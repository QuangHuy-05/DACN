# Kiểm số và đọc soát (đợt 2, sau 02/12) — chương 4, 5, 6 và phụ lục A, B, C

Phạm vi: `chapters/main/04-implementation.tex`, `05-evaluation.tex`, `06-conclusion.tex`, `chapters/back/appendix-a.tex`, `appendix-b.tex`, `appendix-c.tex`, `chapters/main/fig/c4_*.tex`.

Phương pháp: (1) script tách mọi số có từ hai chữ số trở lên hoặc có dấu thập phân trong từng đoạn, đối chiếu với các file ghi ở `% nguồn:` gần nhất (chấp nhận dấu phẩy hoặc dấu chấm, dạng phần trăm, làm tròn); (2) mọi số không khớp tự động và mọi đoạn mới thêm ngày 02/12 được mở lại trong file nguồn và tính lại bằng tay; (3) ngày tháng Phụ lục C đối chiếu `git log --date=short` và README/status_log của các Sprint.

## Tổng hợp

| Nhóm | Số lượng |
|---|---:|
| Số đã tách và đối chiếu tự động (chương 4: 99; chương 5, 6, phụ lục A, C: 936) | 1.035 |
| Khớp tự động với file trong `% nguồn:` | 951 |
| Không khớp tự động, kiểm tay: khớp ở file nguồn khác, dạng làm tròn, hoặc tọa độ hình/hằng số | 84 |
| Lệch giá trị so với nguồn, đã sửa | 3 |
| Đoạn thiếu `% nguồn:` đã bổ sung hoặc cập nhật | 3 |
| Chưa tìm được nguồn | 0 |

## Lệch và thiếu đã sửa

| Vị trí | Giá trị trước | Nguồn | Xử lý |
|---|---|---|---|
| 04, mục Kiểm thử | "khoảng 1.188 bài" (mốc S3, 21/11) | `sprint_05/19_a4_results.md`: 1.210 bài, 5 thất bại, 14 lỗi, 9 bỏ qua (22/11) | Sửa thành 1.210, ghi ngày, cập nhật `% nguồn` |
| 05, công thức trần (eq:eval-ceiling) | "31,3% cho thấy tập 07 có phường mới..." | `sprint_04/09_t2_baseline_results.md` mục 8: 94,7% và 31,3% tính trên cạnh của toàn bảng lấy đều, không phải tập 07 | Sửa câu diễn giải |
| 05, công thức công suất (eq:eval-power) | "kết quả là 670" | Tính lại: với z làm tròn (1,645; 0,842) ra 671; với z không làm tròn ra 670 (nguồn `13_a1`) | Thêm ghi chú về z |
| Phụ lục C, hình lộ trình | Sprint 4 kết thúc ở 81, Sprint 5 bắt đầu ở 77, báo cáo từ 81 (lệch 1 ngày so với 21/11, 18/11, 22/11) | Trục ngày tính từ 01/09: 18/11 = 78, hết 21/11 = 82 | Sửa tọa độ |
| 06, hạn chế | "từ chối khoảng 43--45%" | 1 − độ phủ: 0,449 (VCB), 0,431 (dự trữ), 0,420 (BIDV) | Sửa thành 42--45% |
| 06, hạn chế | "tập ngoài mới nhất ... 14/468" (mới nhất hiện là BIDV, 16/181) | `08_s3_results.md` (14/468), `46_s4_bidv_results.md` (16/181) | Gọi đúng tên tập; thêm 16/181; thêm `% nguồn` |

## Bảng số các đoạn mới thêm 02/12

| Vị trí | Giá trị | Nguồn | Kết quả |
|---|---|---|---|
| sec:eval-bidv, tab:bidv | 199 cặp, 181 dòng, 122 cụm, 9 tỉnh | `46_s4_bidv_results.md` | khớp |
| tab:bidv | M2 59/56/3; 0,9492 [0,8727; 1,0000]; phủ 0,5801 [0,5000; 0,6548]; tập 40/46 | idem | khớp |
| tab:bidv | hệ nền 54/51/3; 0,9444 [0,8600; 1,0000]; 0,4807 [0,3875; 0,5674]; 29/33 | idem | khớp |
| tab:bidv | DEFAULT-MAIN 181/89/92; 0,4917 [0,4000; 0,5926] | idem | khớp (đoạn văn ghi 0,492) |
| sec:eval-bidv | +18 dòng thông tin, +5 câu đúng, 0 lỗi thêm; 0,870 (0,8696); 0,962; 283 dòng; 112/181; xã cũ 16, phủ 0,125 | idem; `36_modes_results.md` (0,962) | khớp |
| sec:eval-practical | 10.602; 10.040; 3.321; 9.432; 1.030; 137; 3 | README mục "Trạng thái nguồn hiện tại" | khớp |
| sec:eval-practical | 95,3%; 4,1%; 554/600; 92/181; 3 lỗi; 0,580 | `09`, `46` | khớp |
| sec:eval-practical | 42--45% (1 − 0,580; 0,569; 0,551) | suy ra | khớp (0,420; 0,431; 0,449) |
| sec:eval-practical | 223,50 s; 10 giây mỗi lượt; 0,778 | `12_a3`, `30_llm0`, `32_llm1` | khớp |
| eq:eval-mcnemar ví dụ | b=3, c=0, p=2/2^3=0,25 | tính lại; `19_a4` (3/0, 0,25) | khớp |
| eq:eval-power ví dụ | p0=0,90, p1=0,87, n=670; sai số chuẩn 0,024; công suất 0,35; 220; 1.400 | `13_a1`, `10c_research_calibration.md` mục 5.1; tính lại | khớp (xem ghi chú z ở trên) |
| eq:app-random | 264 × 0,433 = 114,3 ≈ 114 | tính lại; `33_t2_reverse_results.md` | khớp |
| eq:impl-round | 0,9492 vs 0,949 (lệch 0,0002 < 0,0005); 0,950 (lệch 0,0008) | tính lại | khớp |
| T3 / A5c | 0,330; 0,149; 0,346; 0,275; 0,369; F1 0,515; 0,539; không xác định 0,516; 1.442/1.766; 0,506; 0,007; 2.944 cặp; 972 | `21_a5`, `38_a5b`, `43_a5c_results.md` | khớp |
| T3 / A5 | 62,6% không xác định (trên cặp dương) | `21_a5_results.md`: 1.843/2.944 = 0,626 (toàn bộ 0,619) | khớp |
| 06 bài học, kế hoạch | 0,932; 0,935; 0,696; 0,320--0,378; 0,778; 98,2%; 220; 20 mẫu lai; 3.321 | `79`, `08`, `28`, `32`, `26`, `13`, `39` | khớp |
| 06 kết luận | 0,923; 0,937; 0,835; 0,891; 49 mẫu | `40_ann2_agreement.md` | khớp |

## Số khác đã xác nhận bằng tay

| Số | Vị trí | Nguồn |
|---|---|---|
| T0 (0,9843; 0,9821; 0,9112; 0,9076; CI; exact-match), T1 (0,9219; 0,7188; 0,969; macro-F1) | tab:t0test, tab:t1test | `sprint_03/49` (dạng %), `sprint_04/11`, `10` |
| Hiệu −0,203 [−0,389; −0,058] | 05 mục T1 | `number_sources.csv` (−0,388889); `14_group1_summary` (làm tròn) |
| Ba seed (0,9764; 0,9775; 0,9821; 0,9708; 0,9910; 0,9730; 0,9787; 0,9783) | tab:t0seed | `11_reliability_results.md` |
| 0,203; 0,740 ± 0,092 | 05, phụ lục A | `10_t1_h5_results.md` |
| Tầng I: 406/580, 536/879; F1 lai 0,011/0,000/0,846; test 4/5 lai ở tầng D | 05 mục T1 | `19_a4_results.md` |
| 16/206 (7,8%), 13, 8, 20, 190 | 05 mục T1 | `39_t1_gate.md` |
| 0,965; 0,077; 0,888 [0,776; 0,930]; 533; 21 → 554; 3,20; tối đa 15; 335/335; 21/21; 0,008 | 05 mục T2 | `09_t2_baseline_results.md` |
| 292/264/28; 0,904 [0,869; 0,936]; 175/181; 0,967; +128; +48; +4; 316/875; 21/28 | 05 tập dự trữ | `66_a24_final_reserve_results.md` |
| 187/170/17; 0,909; 96/103; 168/546 = 30,77% (in 30,8%) | 05 tập VCB | `79_c1_vcb_external_results.md` |
| 199/173/26; 0,8693; 0,6774; 100/107; 203/178/25; C4 −5/+1; 14/468 | 05 tập S3 | `08_s3_results.md` |
| Phân rã 875 dòng (264, 28, 175, 6, 25, 203, 38, 39, 50, 11, 9, 27; tổng 875) | fig:reserve | `22_weakness_analysis.md` mục 3; cộng lại bằng 875 |
| Gộp sáu nguồn 0,905; 0,952; I² 0,07; 0,825; 670 | sec:eval-meta | `13_a1_honest_evaluation.md` (dạng dấu chấm) |
| Ba chế độ (0,601; 0,633; 0,668; 0,915; 0,914; 0,903; lỗi 79/83/102; U 142/134/32; 69/88 = 0,784) | tab:modes, fig:tradeoff | `36_modes_results.md`, `34_cv1_results.md` |
| 483,45 → 223,50 (2,16); 369,56 → 229,47 (1,61); 2.476 dòng; 102,50; 431,32 | 04 | `12_a3_geometry_speedup.md` |
| 756.709.921 byte (≈ 757 MB); 22.892.544; 10.035/9.302 | 04 | tệp trong `data/raw/osm`; `10a`; `24_owner_decisions` |
| Số dòng benchmark 1.000/1.000/1.500/800/600/600 | tab:datasets | đếm trực tiếp `data/processed/benchmark/*.csv` |
| 8.706; 9,07; 0,560; 0,393; 0,908; 0,483 [+0,364; +0,611]; 0,582/0,745/89; 0,405; 0,890 | phụ lục A | `33_t2_reverse_results.md` |
| Ngày Sprint 2--5, các mốc giai đoạn Phụ lục C | appendix-c | `git log`, `sprint_02` đến `sprint_05` README, `status_log.md`: khớp |

Ghi chú: ngày 29/09 (pilot gold v1), 25/09, 01/10, 02--05/10, 13--15/10, 18/10, 20/10, 02--04/11, 09--12/11, 21/11, 24--25/11, 27/11, 30/11 đều có tài liệu hoặc commit tương ứng. Sprint 1 không có ngày trong hồ sơ.

## Danh sách sửa đọc soát

1. Chương 5, tập BIDV: sửa "phù hợp với các tập ngân hàng trước" thành "không thấp hơn ... nhưng chênh lệch nằm trong khoảng tin cậy rộng"; sửa "bằng chứng gần nhất với tình huống thật" thành mô tả đúng (cùng loại nguồn ngân hàng).
2. Chương 5, mục Tính thực tế: "hệ chính" trên BIDV đổi thành "chế độ mặc định của hệ chính" để khớp tập số liệu (M2).
3. Chương 5, mục Giới hạn: bổ sung rằng tập BIDV chỉ qua kiểm tự động, chưa kiểm mù; "cả ba tập ngoài" thành "ba tập ngoài cuối và tập BIDV".
4. Chương 5, chú thích hình phân rã: "tập dự trữ ngân hàng thứ hai" thành "tập dự trữ" (thống nhất thuật ngữ với bảng tập dữ liệu).
5. Chương 4, mục T2 mới → cũ: "tập dự trữ ngân hàng thứ hai" thành "tập dự trữ".
6. Chương 4, mục Kiểm thử: ghi rõ ngày chạy gần nhất và rằng BIDV mới chạy bài kiểm riêng.
7. Chương 6: thống nhất "42--45%"; thay "tập ngoài mới nhất" bằng tên tập cụ thể ở hai chỗ.
8. Chương 5, công thức công suất: thêm ghi chú về z làm tròn.
9. Chương 5, công thức trần: tách rõ đối tượng tính (toàn bảng, không phải tập 07).

Tổng: 9 mục sửa đọc soát và 6 mục lệch/số, cộng 4 tọa độ hình đã chỉnh.

Không sửa (theo phạm vi): trùng ý giữa chương 5 mục Giới hạn và chương 6 mục Hạn chế được giữ vì mỗi chương có vai trò tổng kết riêng; không đổi cấu trúc.

## Chữ tràn lề (Overfull \hbox > 5pt)

Biên dịch `latexmk -pdf -outdir=build_p2 main.tex`. Trước khi sửa, trong phạm vi có 6 chỗ: chương 4 (đoạn Tracker T2 19pt, đoạn mô tả `administrative_mapping.py` 13pt, đoạn demo 15pt), chương 5 (bảng T1 37pt, hình phân rã 36pt), phụ lục B (lệnh `scripts.04_...` 6pt). Đã sửa: thêm `\sloppy` cho ba đoạn chương 4 và một mục phụ lục B, đổi cột đầu bảng T1 sang `p{5.6cm}`, thu hẹp trục hình phân rã còn 0,62 độ rộng dòng. Sau sửa không còn Overfull > 5pt trong phạm vi. Còn lại 4 chỗ ngoài phạm vi (danh mục tài liệu tham khảo: URL dài trong `refs`, và hai đường dẫn ở phần khác) thuộc agent khác.
