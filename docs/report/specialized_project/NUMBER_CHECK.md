# Kiểm số (B3) — bản nháp báo cáo đồ án chuyên ngành

Phạm vi: `chapters/front/abstract.tex`, `01-introduction.tex`, `05-evaluation.tex` (trừ mục T3, `sec:eval-t3`, do agent khác cập nhật), `06-conclusion.tex`, và bảng/số của `03-methodology.tex`.

Phương pháp: (1) script tách mọi số có ít nhất hai chữ số hoặc có dấu thập phân, đối chiếu từng số với nội dung các file được ghi trong chú thích `% nguồn:` gần nhất (chấp nhận dấu phẩy/dấu chấm thập phân, tỷ lệ %/phân số); (2) các số không khớp tự động được mở lại thủ công trong file nguồn. Tổng số số đã tách và đối chiếu: 1.011.

## Kết quả

| Nhóm | Số lượng |
|---|---:|
| Khớp tự động với file trong `% nguồn:` gần nhất | 872 |
| Không khớp tự động, kiểm thủ công: khớp ở file nguồn khác hoặc ở dạng làm tròn | 128 |
| Số là tọa độ TikZ/hình mới vẽ (không phải số liệu) | 11 |
| Lệch giá trị so với nguồn | 0 |
| Đã sửa số | 0 |
| Thiếu `% nguồn:` (đã bổ sung chú thích) | 2 đoạn |
| Chưa tìm được nguồn | 0 |

Ghi chú các số không khớp tự động nhưng đã xác nhận:

| Số | Vị trí | Nguồn xác nhận |
|---|---|---|
| 0,203; [−0,389; −0,058]; 0,740 ± 0,092 (T1 DYN so HEUR) | 05-evaluation, mục T1 | `sprint_04/10_t1_h5_results.md`, `11_reliability_results.md` (đã thêm vào `% nguồn`) |
| 0,574; 0,633; 0,914; 0,965; 0,077; 0,869; 0,905 (đoạn tóm tắt đầu chương 5) | 05-evaluation:5 | `sprint_03/49`, `sprint_04/09`, `sprint_05/08`, `13`, `36` (đã thêm `% nguồn`) |
| 30,8% xã Vietcombank | 05-evaluation, 03 | `sprint_04/83_sprint4_final_summary_for_slides.md` mục 5 (168/546 = 0,3077 trong `79`) |
| 23,2% dòng không có tên đường | 05-evaluation | `sprint_04/72_a24_row_diagnosis.md` (23,20; 203/875) |
| 0,462; 0,4038 (luật mặc định C1, S3) | 05-evaluation | `sprint_04/79` (0,462), `sprint_05/08` (0,4038) |
| 0,696; 55/79 | tab:negative | `sprint_05/28_g1_bld_results.md` (0,6962) |
| 0,836 (56/67) | tab:negative | `sprint_04/76` (0,8358) |
| 0,778 (105/135); 0,320–0,378 | tab:negative, 06 | `sprint_05/32_llm1_results.md` |
| 0,401 (ngân hàng 2: 138/127/11) | tab:t2chain | `sprint_04/58_a19_bank2_external_results.md` |
| 0,560; 0,433; 554 → 24; 114 | 05, 03 | `sprint_04/33_t2_reverse_results.md`, `44` |
| 378/354/24; 0,630 | tab:t2chain | `sprint_04/42_t2_geo_reverse_results.md` |
| Số gộp 0,905; 0,952; khoảng tin cậy và dự báo | sec:eval-meta | `sprint_05/13_a1_honest_evaluation.md` (viết dạng dấu chấm 0.905) |
| 0,574; 0,601; 0,633; 0,668; 0,915; 0,914; 0,903; 2.476; U 142/134/32 | tab:modes, hình 5.x | `sprint_05/36_modes_results.md`; 0,574 và 0,915 nền từ `34_cv1_results.md` |
| 203; 175; 264; 28; 6; 25; 50; 38; 39; 11; 9; 27 (phân rã 875 dòng) | hình `fig:reserve` | `sprint_05/22_weakness_analysis.md` mục 3 |
| 10.602 / 10.040 / 3.321 / 137 / 3 / 9.432 / 1.030; 26.961 | 03 | `README.md` mục "Trạng thái nguồn hiện tại" (trước đó chỉ có trong README) |
| 23 triệu địa chỉ (VNPost) | 06 | `sprint_05/11_research_existing_tools.md` |
| 43–45% từ chối | 06 | suy ra từ 1 − độ phủ (0,569; 0,551), tức 0,431 và 0,449 |

## Điểm cần quyết định (không tự sửa)

1. **Recall T3 không nhất quán trong chương 6.** `06-conclusion.tex` dòng 22 và 43 ghi recall 0,330 (bản luật HEUR-JW, `sprint_05/21_a5_results.md`), nhưng dòng 57 và 80 ghi 0,346 (đó là kết hợp PhoBERT-CRF, lùi về HEUR, theo `sprint_05/38_a5b_results.md`). Cả hai giá trị đúng với nguồn tương ứng nhưng chỉ ra hai hệ khác nhau. Cần thống nhất sau khi mục T3 của chương 5 được cập nhật.
2. Mục T3 của `05-evaluation.tex` (62,6% không xác định, 0,330, 0,496, 2.944 cặp) khớp `sprint_05/21_a5_results.md`; không sửa theo yêu cầu.
3. Khoảng tin cậy trong bảng và hình của chế độ vận hành là bằng chứng phát triển (năm nguồn đã dùng để xây hệ), đã nêu trong chú thích hình.

## Lỗi định dạng đã sửa trong lúc rà số

`05-evaluation.tex` mục T1, đoạn "Nhãn lai của dữ liệu sinh": ký tự tab nuốt `\t` của `\textbf`, làm chữ "extbf{...}" in thẳng ra văn bản. Đã khôi phục `\textbf{...}`.

## Đợt kiểm 03/12/2026

Sau đợt sửa lớn 02/12, số liệu được kiểm lại toàn bộ: phần đầu và chương 1–3 ở [NUMBER_CHECK_P1.md](NUMBER_CHECK_P1.md), chương 4–6 và phụ lục ở [NUMBER_CHECK_P2.md](NUMBER_CHECK_P2.md). Hai file này thay thế bảng ở trên cho các chương đã sửa.
