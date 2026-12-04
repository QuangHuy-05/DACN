# Kiểm tra lần cuối báo cáo ĐACN (04/12/2026)

Phạm vi: build/main.pdf (131 trang) và nguồn .tex. Chỉ đọc; số trang là số trang PDF (trang vật lý).

(Đã kiểm xong toàn bộ 131 trang.)

## Khoảng 1: trang PDF 1–15 (bìa, chữ ký, lời cảm ơn, cam đoan, tóm tắt, phân công, mục lục, danh mục hình, đầu danh mục bảng)

- Tr.1 bìa: tên đề tài, "HỘI ĐỒNG 24L KHOA HỌC MÁY TÍNH", GVHD PGS. TS. Quản Thành Thơ, SVTH1/SVTH2 kèm MSSV (2313817, 2311202), "TP. HỒ CHÍ MINH, 12/2026": đúng. Dấu hai chấm thẳng cột. GVPB còn dòng chấm "......" (dòng điền tay theo mẫu; chấp nhận được nếu chưa có phân công GVPB).
- Tr.2 trang chữ ký GVHD: có dòng ký và "Ngày:". Ghi chức danh "Trưởng Khoa". Phản hồi trước ghi "xác nhận chức danh GVHD" vẫn còn mở: cần nhóm tự xác nhận chức danh này đúng (không kiểm được từ repo).
- Tr.3 lời cảm ơn: vừa 1 trang, ký ngày 04/12/2026, hai tên. Đạt.
- Tr.4 lời cam đoan: ngày 04/12/2026. Đạt. Câu "quá trình thực hiện có dùng các công cụ hỗ trợ lập trình thông thường" là cách diễn đạt trung tính, không phải câu nói về AI viết báo cáo; chấp nhận.
- Tr.5–6 tóm tắt: tràn sang tr.6 đúng hai dòng + từ khóa, phần còn lại của tr.6 trống (Có thể bỏ qua; nếu muốn gọn có thể rút 2–3 dòng để tóm tắt nằm trên một trang).
- Tr.7 phân công: cột 4 tiêu đề "Mức hoàn thành nhiệm vụ được giao" bị căn đều làm giãn chữ ("Mức   hoàn", "nhiệm   vụ") (Nên sửa: căn trái cột tiêu đề hoặc rút thành "Mức hoàn thành"). Không còn "[điền]" ở bảng này.
- Tr.8–12 mục lục: số trang khớp với các chương; chương 1–6, tài liệu tham khảo, phụ lục A–C đều có. Một số đề mục có từ tiếng Anh trong ngoặc làm chú giải ("Hệ cơ sở (baseline)", "(gazetteer)", "(crosswalk)", "(conformal)", "(conformal prediction)"): chấp nhận được vì là chú giải thuật ngữ, không phải chữ thừa.
- Tr.13–14 danh mục hình: hình 3.3, 5.3, 5.4, 1.2, 4.1, 4.2 đưa nguyên chú thích dài 3–6 dòng vào danh mục (thiếu chú thích ngắn `\caption[ngắn]{dài}`). Nên sửa (thẩm mỹ). Tr.14 chỉ có một dòng (C.1), phần còn lại trống: chấp nhận.
- Tr.15 danh mục bảng: dòng đầu "0.1 Danh mục các từ viết tắt có trong báo cáo" — bảng từ viết tắt được đánh số 0.1 và lọt vào danh mục bảng. Nên sửa (dùng bảng không đánh số hoặc `\caption*`/`longtable` không caption).
- Footer "Trang i/109": tổng 109 là số trang phần thân (đánh số Ả Rập), trong khi phần đầu đánh số La Mã; theo template, chấp nhận.

## Khoảng 2: trang PDF 16–32 (cuối danh mục bảng, từ viết tắt, Chương 1, đầu Chương 2)

- Tr.17–21 từ viết tắt: 81 mục, xếp theo ABC (API → WSL), mỗi trang có "(Còn tiếp)" trừ trang cuối, tiêu đề cột lặp lại. Đạt.
  - Mục 39 "LLM" mô tả "xuất hiện trong khảo sát liên quan và một thử nghiệm tầng hai cho kết quả âm" — chưa phản ánh hai vai trò mà Chương 3 nêu sau sửa (gợi ý nhãn test T0/T1 và người gán thứ hai trong phép đo đồng thuận). Nên sửa cho nhất quán với điểm Nghiêm trọng 4.
  - Mục 72 "T4" (loại GPU Kaggle) dễ nhầm với dãy bài toán T0–T3. Có thể bỏ qua (hoặc ghi "Kaggle T4").
- Tr.22 (Trang 1): ví dụ địa chỉ đã là giả định. Đạt.
- Tr.23 Hình 1.1: không đè chữ; chú thích nêu rõ tên giả định. Đạt.
- Tr.24 Hình 1.2: không đè chữ. Đạt.
- Tr.25 §1.3.2–1.3.3: T1 nêu 0,9219 là hệ cơ sở khai báo trước, 0,969 là hậu nghiệm; T2 nêu 0,077 chỉ minh họa bất đối xứng, cùng tập ngoài 0,40–0,49; §1.3.3 nêu duyệt đáp án ba tập cuối là sơ bộ, lệch khai báo. Các điểm Nghiêm trọng 1, 3 đã sửa ở Chương 1.
- Tr.26 Bảng 1.2: "Mục 3.3 và 3.4 và mục 3.6.6" lặp "và". Có thể bỏ qua (sửa "Mục 3.3, 3.4 và 3.6.6").
- Tr.27 §1.6 đóng góp 1: "độ phủ thông tin lần lượt 0,569, 0,551, 0,6774 và 0,580" — 0,6774 bốn chữ số, lệch quy ước ba chữ số của các số cùng câu. Nên sửa (0,677).
- Tr.27 đóng góp 2: nêu đủ S3 (0,935) và BIDV (0,870), "5/5, 4/5 và 3/5 tiêu chí". Điểm Nghiêm trọng 2 đã sửa ở Chương 1.
- Tr.27 đóng góp 4: nêu "kết quả trong miền", "nhãn bán tự động có người duyệt", T1-PIPE hậu nghiệm p = 0,25. Đạt.
- Tr.28: trang cuối Chương 1 còn 3/4 trống (do chương mới sang trang): chấp nhận.
- Tr.29–32 Chương 2: Bảng 2.1, Hình 2.1 rõ, không tràn. Số 10.602/10.597/10.035/3.316, 95,3%/4,1%, 3,20 (15), 94,7%/31,3% nhất quán giữa Chương 1 và 2.

## Khoảng 3: trang PDF 33–49 (Chương 2 tiếp, đầu Chương 3)

- Tr.33–36 công thức (2.1)–(2.8): đánh số liên tục, ký hiệu giải thích đủ; Beta/B, σ²_RE/τ đã phân biệt (điểm Nhỏ 4 trước đã sửa). Đạt.
- Tr.36 Bảng 2.3: cột 2 hẹp nên căn đều làm giãn chữ ("Kiến   trúc,   ngôn", "BiLSTM   tagger;", "adapter,   type"). Có thể bỏ qua (thẩm mỹ; nếu sửa: đặt cột `p{}` với `\raggedright`). Dòng Hu và cộng sự: "trên bộ dữ liệu lịch sử WOTR, phương pháp không vượt..." bắt đầu bằng chữ thường, câu thiếu chủ ngữ. Nên sửa ("Trên bộ dữ liệu...").
- Tr.37 §2.3.2: "F1 đo được chỉ khoảng 0,305, so với 0,984 của PhoBERT-CRF" khớp 0,3051/0,9843.
- Tr.41 Bảng 2.5: cột 1 và cột 3 cũng giãn chữ do căn đều ("Mondrian,   điều   kiện"). Có thể bỏ qua.
- Tr.43 (Trang 22) đoạn "Những chỗ công cụ hiện có hơn đồ án": "đồ án chỉ trả lời được khoảng 55–57% số dòng ở chiều mới → cũ" — lệch với tóm tắt/§1.6 ("độ phủ thông tin 0,55–0,68"; 0,569, 0,551, 0,677, 0,580). 55–57% chỉ là tập dự trữ và Vietcombank. Nên sửa (ghi "khoảng 55–68% tùy tập" hoặc nêu rõ hai tập).
- Tr.45 Bảng 2.8 dòng G6: "Giao thức mù, chấm một lần..." — sau khi điểm Nghiêm trọng 3 được sửa (ba tập cuối chỉ duyệt sơ bộ), chữ "mù" ở đây là khẳng định quá mức còn sót. Nên sửa ("Giao thức khai báo trước, đóng băng câu trả lời, chấm một lần...").
- Tr.44 kết luận khảo sát: "không tuyên bố đồ án 'hơn' các công cụ thương mại". Đạt (điểm Nên sửa 11 đã xử lý).
- Tr.48 §3.2.3: câu "Cạnh được phân loại theo bậc hai đầu mút trong đồ thị và không bị ép về loại khác:" kết thúc bằng dấu hai chấm nhưng đoạn sau là đoạn văn mới, không phải danh sách. Có thể bỏ qua (đổi thành dấu chấm).
- Tr.48 Bảng 3.1 (C = 137, tính cả 5 chuyển đổi phi nguyên tử) khác Bảng 2.1 (C = 132); văn bản ngay dưới đã giải thích hai cách đếm. Đạt.
- Tr.48 §3.2.5: nêu "nhãn bán tự động có người duyệt: một mô hình ngôn ngữ lớn soạn nhãn gợi ý..." Điểm Nghiêm trọng 4 đã sửa ở Chương 3.

## Khoảng 4: trang PDF 50–65 (Chương 3 tiếp)

- Tr.50 §3.2.5: nêu rõ mô hình ngôn ngữ lớn soạn nhãn gợi ý, không đọc dự đoán của hệ được chấm, chủ dự án duyệt; nêu thiên lệch neo, số nhãn bị sửa không thống kê, test cùng phân phối train nên "kết quả trong miền". Điểm Nghiêm trọng 4 (và 6) đã sửa đúng.
- Tr.50–51 §3.2.6 + Bảng 3.2: số đại diện 0,862 [0,789; 0,927] / 0,902, số gộp 0,923 được nêu là "bị kéo lên"; "người gán thứ hai là một mô hình ngôn ngữ lớn chứ không phải một người"; "các khoảng tin cậy chồng nhau nhiều nên không phân biệt được". Điểm Nghiêm trọng 5 (đồng thuận) đã sửa.
- Tr.51–52 §3.2.7 + Bảng 3.3: bảy bộ (sáu + BIDV), ba mức duyệt (từng dòng ở TB729/NH-1/NH-2; sơ bộ cả gói ở dự trữ/VCB/S3; BIDV chỉ kiểm tự động), nêu Sửa đổi 2 ngày 21/11/2026 là sai lệch so với khai báo; câu "'kiểm mù' chỉ đúng nghĩa đầy đủ ở ba bộ đầu". Điểm Nghiêm trọng 3 đã sửa đúng ở Chương 3.
- Tr.53 Hình 3.1 (ví dụ T0, BIO): nhãn ô "B-SoNha", "I-PhuongXa" bị ngắt dòng sau dấu gạch ("B-" / "SoNha") nhưng vẫn đọc được, không đè chữ. Có thể bỏ qua.
- Tr.55 Hình 3.2: không đè chữ. Đạt.
- Tr.56–57 §3.5–3.6: một định nghĩa luật mặc định (DEFAULT-MAIN; DEFAULT-FIRST 0,955/0,037), 0,077 và 554/600 lỗi im lặng trên tập 07, 0,40–0,49 trên tập ngoài: nhất quán với Chương 1.
- Tr.58 Hình 3.3: nhãn "vẫn rỗng" đã bỏ, không còn đè chữ; dùng M2-a/M2-b. Chú thích hình dài 5 dòng (xem ghi chú danh mục hình). Đạt.
- Tr.60 Hình 3.4: không đè chữ. Đạt.
- Tr.61 ví dụ Cov = (292+181+25)/875 = 0,569; 264/292 = 0,904; 175/181 = 0,967: tính lại khớp.
- Tr.61 "Hai cách đếm câu đơn": nêu 59 câu đơn BIDV = 52 + 4 + 3, 0,949 không so trực tiếp. Đạt.
- Tr.62 §3.6.5: "đặt tên M2-a và M2-b để không nhầm với giả thuyết H1, H2". Đạt.
- Tr.64 §3.7 mục 8: "(0,9346, dưới 0,95)" bốn chữ số, nơi khác ghi 0,935. Có thể bỏ qua (nên thống nhất 0,935).
- Tr.65: trang cuối Chương 3 chỉ có 2 dòng (do chương mới sang trang). Có thể bỏ qua.

## Khoảng 5: trang PDF 66–80 (Chương 4)

- Tr.68 Bảng 4.2: cột "Đầu ra" căn đều làm giãn chữ ("thống kê nhiễu trong interim/ vqa   và   configs/noise_", "các   tập   benchmark   trong"). Có thể bỏ qua (thẩm mỹ).
- Tr.69 Hình 4.1: không đè chữ; dải script "65–144" đã cập nhật (điểm Nhỏ 6). Đạt.
- Tr.70 cuối §4.2.3: "đường dẫn /mnt/c/...." — bốn dấu chấm (dấu ba chấm trong mã + dấu chấm câu). Có thể bỏ qua.
- Tr.75 Hình 4.2: không đè chữ. Đạt. §4.3.7 nêu rõ ở ba tập cuối công cụ chỉ dùng để xem sơ bộ toàn gói, là sai lệch giao thức; BIDV chưa có kiểm mù của người. Nhất quán với §3.2.7.
- Tr.76 §4.3.8: "Lý do là phép đo ở Nhóm 1: luật mặc định..." — "Nhóm 1" là tên gói công việc nội bộ, chưa được định nghĩa trong báo cáo. Nên sửa (ví dụ "phép đo trên benchmark 07 ở Mục 5.4").
- Tr.76–77 §4.3.9: 1.330 bài kiểm thử, 10 bỏ qua, 5 lỗi (thiếu tệp gitignore); nêu trung thực "chưa xanh hoàn toàn". Cụm "chưa xanh" là tiếng lóng kỹ thuật; Có thể bỏ qua (hoặc "chưa đạt toàn bộ").
- Tr.77 công thức (4.1): ví dụ 0,9492 → 0,949 hợp lệ, 0,950 bị loại: tính lại đúng.
- Tr.78–79 §4.4: các khó khăn (PowerShell làm mất dấu, CRLF, Excel) không nhắc công cụ AI; chấp nhận.
- Tr.80: trang cuối Chương 4 chỉ có 2 dòng. Có thể bỏ qua.

## Khoảng 6: trang PDF 81–96 (Chương 5: thiết lập, T0, T1, T2, kiểm tra ngoài)

- Tr.81 mở chương 5: nêu T1 0,9219 là hệ cơ sở khai báo trước, 0,969 hậu nghiệm; 0,077 trên benchmark 07 và 0,40–0,49 trên tập ngoài; 0,904/0,909/0,869/0,949 kèm "khoảng 33–43% số dòng, không cùng mẫu số". Nhất quán với tóm tắt và Chương 1.
- Tr.82 §5.1.1: nêu nhãn test bán tự động, trong miền; ba mức duyệt đáp án. Đạt.
- Tr.85 Bảng 5.2: tên hệ dùng "PHOBERT-CRF" (chữ hoa) trong khi văn bản Chương 1–3, tóm tắt, danh mục từ viết tắt dùng "PhoBERT-CRF". Bảng 5.3, 5.4, Hình 5.1 cũng dùng "PHOBERT-CRF". Nên sửa (thống nhất một cách viết).
- Tr.86 Bảng 5.3: Deepparse 0,2984 (11 nhãn) trong khi Chương 1 (tr.25) và §3.7 ghi 0,3051 (5 nhãn hỗ trợ); tr.87 giải thích cả hai số. Có thể bỏ qua, nhưng nên ghi "(5 nhãn hỗ trợ)" ngay ở Chương 1 cho khỏi bị hỏi.
- Tr.86 Hình 5.1: không đè chữ. Đạt.
- Tr.88 Bảng 5.5 và văn bản: luật T1 được gọi là "HEUR-JW" (0,922), trong khi §3.4 (tr.55–56) gọi là "HEUR" ("Luật tra bảng gazetteer (HEUR)", "cao hơn HEUR (0,922)"). Từ viết tắt có cả hai mục. Nên sửa (thống nhất tên hệ T1).
- Tr.88 §5.3: "Hệ T1 được chọn là T1-PIPE, và đây là lựa chọn hậu nghiệm", nêu ngày 25/11/2026, +0,047, McNemar p = 0,25 (tính lại 2/2³ = 0,25 đúng). Điểm Nghiêm trọng (T1-PIPE hậu nghiệm) đã sửa đúng ở Chương 5.
- Tr.89 Bảng 5.6: 0,965/0,077, 21 → 554 lỗi im lặng; hiệu 0,888 = 0,965 − 0,077 đúng.
- Tr.91 §5.4.2: "(chi tiết ở Chương A)" — Phụ lục A, không phải chương. Nên sửa ("Phụ lục A").
- Tr.92–93 §5.5.3, Bảng 5.8, 5.9: số S3 ghi bốn chữ số (0,8693 [0,8220; 0,9149], 0,6774, 0,9346) trong khi hai dòng còn lại cùng bảng ghi ba chữ số (0,904 [0,869; 0,936]). Bảng 5.10 cũng trộn ba chữ số (Vietcombank) và bốn chữ số (S3). Nên sửa (thống nhất ba chữ số trong bảng và văn bản).
- Tr.93 tóm lược ba tập: 0,87–0,91; 0,55–0,68; 5/5, 4/5, 3/5; chứa đáp án 0,93–0,97, BIDV 0,870. Nhất quán với tóm tắt.
- Tr.94 Hình 5.2: không đè chữ; chú thích nêu tập dự trữ không vẽ vì thiếu số luật mặc định. Đạt.
- Tr.95 Bảng 5.11: tính lại 252/546 = 0,462; 189/468 = 0,404; 89/181 = 0,492; 292/875 = 0,334; 264/875 = 0,302; 187/546 = 0,342; 170/546 = 0,311; 199/468 = 0,425; 173/468 = 0,370; 59/181 = 0,326; lỗi im lặng mặc định 294/279/92 = số dòng − số đúng. Tất cả khớp.
- Tr.95 Bảng 5.12: 263+9+20 = 292, 240+7+17 = 264, 23+2+3 = 28; 292+181+25 = 498 = 875 − 377. Khớp.
- Tr.96 §5.5.6: gộp ba nguồn sau được nêu trước (0,894; 0,946), gộp sáu chỉ mô tả, biên 0,85 hậu nghiệm được ghi rõ. Đạt (điểm Nên sửa 6, 14).

## Khoảng 7: trang PDF 97–112 (Chương 5 cuối, đầu Chương 6)

- Tr.97 công thức (5.9): ví dụ 670/671 câu đơn khớp lời văn. Đạt.
- Tr.97–98 Bảng 5.13, Hình 5.3: 0,574 → 0,633, 0,914, 0,962, 69/88 = 0,784, U 134 → 32. Khớp tóm tắt và §3.6.5. Không đè chữ.
- Tr.98–99 §5.6.1 + Bảng 5.14: 56/59 = 0,949; +18 dòng có thông tin = (0,5801 − 0,4807) × 181 ≈ 18; +5 câu đúng. Khớp. Bảng 5.14 ghi bốn chữ số (0,9492, 0,5801...) trong khi văn bản ghi ba chữ số: cùng nhóm lỗi thống nhất chữ số ở Khoảng 6.
- Tr.98 §5.6.1: "không đủ công suất cho một kiểm định không kém hơn (cần khoảng 283 dòng)" nhưng tr.104 §5.10.2 ghi "cần khoảng 283 câu đơn". Nên sửa (thống nhất "283 câu đơn").
- Tr.99 §5.7 T3: 972/2.944 = 0,330. Khớp.
- Tr.100 Bảng 5.15: H3 0,933 → 0,217 khớp 0,9329 → 0,2171 ở tr.87.
- Tr.101–102 Bảng 5.16: vắt hai trang có "(Còn tiếp)" và "(tiếp theo)". Đạt.
- **Tr.102 Hình 5.4 (PHẢI SỬA):** trục tung chỉ có nhãn cho 5 thanh đầu; 7 thanh nhạt (nguyên nhân từ chối: 203, 50, 39, 38, 27, 11, 9) không có nhãn, và có các vạch tick thừa ở mép phải. Nguyên nhân trong nguồn (05-evaluation.tex dòng 657–662): `ytick=data` chỉ lấy tọa độ của `\addplot` đầu tiên, và hai `\addplot` của `xbar` bị dịch lệch nhau. Người đọc không biết thanh nào là nguyên nhân nào. Cách sửa gợi ý: thay `ytick=data` bằng `ytick={...}` liệt kê đủ 12 nhãn (hoặc `ytick distance=1`), thêm `bar shift=0pt` cho cả hai `\addplot`.
- Tr.103–104 §5.10.2: nêu đủ giới hạn (cùng loại nguồn, đô thị, sai lệch duyệt đáp án, công suất, tập phát triển dùng nhiều lần, nhãn bán tự động/trong miền, người gán thứ hai là mô hình, chưa ablation từng lớp và hệ đối chứng diện tích). Các điểm Nghiêm trọng 3, 4 đã có ở phần giới hạn.
- Tr.105 §5.10.4 "Giá trị của câu trả lời có từ chối" và tr.111 §6.3.1: "từ chối khoảng 42% đến 45% dòng" / "khoảng 42–45% số dòng". Theo các độ phủ 0,569; 0,551; 0,677; 0,580 thì tỷ lệ không có thông tin là 32–45% (S3 chỉ 32%); chú thích nguồn trong .tex (05-evaluation.tex:700) xác nhận đã bỏ S3. Nên sửa ("khoảng 32–45% tùy tập") cho nhất quán với "độ phủ 0,55–0,68".
- Tr.106 Bảng 5.17: không tràn. Đạt.
- Tr.108–109 §6.1: T0 trong miền; T1 0,9219 khai báo trước, 0,969 hậu nghiệm p = 0,25; đồng thuận 0,862/0,902, số gộp 0,923 kèm định nghĩa; T2 cùng mẫu số; BIDV mô tả, chưa có người duyệt; giới hạn "duyệt đáp án ở ba tập cuối chỉ ở mức sơ bộ". Các điểm Nghiêm trọng 1–5 đã sửa ở Chương 6.
- Tr.109 §6.1 T3 nói "trên cặp dựng từ sáu nguồn" nhưng tr.111 §6.3.1 mục 4 viết "T3: precision 1,000, recall 0,369 trên cặp âm dựng tổng hợp" — sai bản chất: recall đo trên cặp dương lấy từ nguồn, chỉ cặp âm là dựng tổng hợp (§5.7). Nên sửa ("trên 2.944 cặp dương từ sáu nguồn và cặp âm dựng tổng hợp").
- Tr.110 §6.2: các số 14/468, 16/181, 0,23–0,25 / 0,70–0,74, 59–292 câu đơn (292, 187, 199, 59) đều khớp Chương 5.

## Khoảng 8: trang PDF 113–131 (Chương 6 cuối, tài liệu tham khảo, phụ lục A–C)

- Tr.113 Bảng 6.1: không tràn. Đạt. Bài học 1–7 (tr.113–114) nhất quán với Chương 5 (0,932/0,935; 0,86–0,90; 670 câu đơn).
- Tr.115 Bảng 6.2: không tràn. Đạt.
- Tr.116: trang cuối Chương 6 còn 2/3 trống. Có thể bỏ qua.
- Tr.117–122 tài liệu tham khảo (64 mục):
  - Ba cặp mục trùng nguồn: [27] và [49] (vietnamadminunits, cùng URL GitHub); [42] và [43] (qox/vn-address-normalizer, cùng URL); [51] và [52] (undertheseanlp/address, cùng URL). Trong `refs/ch2.bib`: `vietnamadminunits`/`tool_vietnamadminunits`, `qox2025vnaddress`/`tool_qox_normalizer`, `undertheseanlp2025address`/`tool_underthesea_address`. Nên sửa (gộp mỗi cặp về một khóa).
  - Danh từ riêng bị BibTeX hạ chữ thường: [10] "bưu điện việt nam", [12] "chinese", [44] "english", [50] "turkish", [63] "svoboda", "basreh or basra". Nên sửa (bọc `{...}` trong .bib).
  - [3] "ICLR 2024, 2022" (năm hội nghị và năm arXiv trộn). Có thể bỏ qua.
- Tr.123–124 Phụ lục A: Bảng A.1, A.2, công thức (A.1) đúng; E₀·Cov = 264 × 0,433 ≈ 114 đúng.
- **Tr.124–125 (PHẢI SỬA):** tiêu đề "A.3 Độ nhạy của T2 cũ → mới với mức chuẩn hóa tên" nằm một mình ở cuối tr.124 (tiêu đề mồ côi), còn Bảng A.3 trôi sang tr.125 và nằm giữa một trang gần trống. Nguồn appendix-a.tex dòng 63–70: mục A.3 chỉ có tiêu đề và một bảng `[htbp]`, không có câu dẫn. Cách sửa: thêm một câu dẫn và đặt bảng `[H]`/`[!t]`, hoặc `\clearpage` trước A.3.
- Tr.125 Bảng A.3: 5/535/600; 0,008/0,860/0,965; 0/19/21 khớp nguồn 09_t2_baseline_results.md dòng 96.
- Tr.126–127 Phụ lục B: có link kho mã, lệnh tái lập. Đạt.
- Tr.128 Hình C.1: nhãn "01/12–14/12" của Sprint 7 hơi tràn qua khung phải biểu đồ. Có thể bỏ qua.
- Tr.129–131 Bảng C.1, C.2: vắt trang có "(Còn tiếp)", lặp tiêu đề cột; cột phân công đã điền đủ, không còn "[điền]". Đạt.
  - Bảng C.1/C.2 dùng "Nhóm 1", "Nhóm 2–3" (tên gói nội bộ) chưa định nghĩa. Có thể bỏ qua (Phụ lục), nhưng cùng loại với tr.76.
  - Bảng C.2 Sprint 2: "tập test 100 mẫu có duyệt thủ công" — chưa nói nhãn gợi ý bán tự động như Chương 3/5. Nên sửa ("nhãn gợi ý bán tự động, duyệt thủ công") cho nhất quán với điểm Nghiêm trọng 4.
- PDF nộp `build/DACN_261_2313817_NguyenQuangTung_2311202_NguyenQuangHuy.pdf` có nội dung văn bản giống hệt `build/main.pdf` (pdftotext không khác; chỉ khác siêu dữ liệu). Đạt.

---

## Mục 4. Nhất quán số liệu (26 số chủ chốt; 10 tệp nguồn đã mở)

Ký hiệu: TT = Tóm tắt, C1/C3/C5/C6 = chương, PC = Phụ lục C. "✓" = khớp; "✗" = lệch.

| # | Số | Có ở | Nhất quán | Đối chiếu nguồn |
|---|---|---|---|---|
| 1 | T0 PhoBERT-CRF F1 0,9843 | TT, C1, C3, C5, C6, PC | ✓ | sprint_03/49 dòng 17: 98.43% ✓ |
| 2 | DYN 0,9821 | C3, C5, PC | ✓ | sprint_03/49 dòng 18 ✓ |
| 3 | HEUR-JW T0 0,9112; CRF 0,9076 | C1, C3, C5, PC | ✓ | sprint_03/49 dòng 13, 16 ✓ |
| 4 | Deepparse 0,3051 (5 nhãn) / 0,2984 (11 nhãn) | C1, C3, C5, PC | ✓ (C1 chỉ ghi 0,3051, không nói 5 nhãn) | — |
| 5 | T1 luật 0,9219 (macro-F1 0,925) | TT, C1, C3, C5, C6 | ✓ | sprint_03/49 dòng 13: 92.19% / 92.49% ✓ |
| 6 | T1-PIPE 0,969, +0,047, p = 0,25 | TT, C1, C3, C5, C6, PC | ✓ | tính lại 2/2³ ✓ |
| 7 | DYN T1 0,7188 / 0,719 | C3, C5, C6 | ✓ | sprint_03/49 dòng 18: 71.88% ✓ |
| 8 | Đồng thuận 0,862 [0,789; 0,927], 0,902, gộp 0,923 | TT, C3, C6 | ✓ | sprint_05/40 dòng 13, 14, 16 ✓ |
| 9 | Ổn định một người 0,835 [0,761; 0,902], Kappa 0,891, 315 giờ | C3, C6, PC | ✓ | sprint_04/38 dòng 18, 19, 22 ✓ |
| 10 | Luật mặc định 0,077, 554/600 | TT, C1, C3, C5, C6 | ✓ | sprint_04/09 dòng 60 ✓ |
| 11 | Cũ → mới 0,965, 21 lỗi | C3, C5, C6 | ✓ | sprint_04/09 dòng 59 ✓ |
| 12 | Luật mặc định trên tập ngoài 0,404 / 0,462 / 0,492 | TT, C1, C5, C6 | ✓ | 08_s3; 79 dòng 78 (546/252/294); 46 dòng 21 (181/89/92) ✓ |
| 13 | Câu đơn 0,904 / 0,909 / 0,869 / 0,949 | TT, C1, C5, C6 | ✓ | 66 dòng 45; 79 dòng 59; 08 dòng 17; 46 dòng 19 ✓ |
| 14 | Độ phủ 0,569 / 0,551 / 0,677 / 0,580 (khoảng 0,55–0,68) | TT, C1, C5, C6 | ✓ ở TT/C1/C5/C6; ✗ ở C2 tr.43 ("55–57%") và C5 tr.105, C6 tr.111 ("từ chối 42–45%", bỏ S3) | 66 dòng 47; 79 dòng 61; 08 dòng 19; 46 dòng 19 ✓ |
| 15 | Tập chứa đáp án 0,967 / 0,932 / 0,935 / 0,870 | TT, C1, C5, C6 | ✓ (C3 §3.7 và C5 ghi 0,9346 bốn chữ số) | 66 dòng 46; 79 dòng 60; 08 dòng 18; 46 dòng 3 ✓ |
| 16 | Tiêu chí 5/5, 4/5, 3/5 | TT, C1, C3, C5, C6 | ✓ | 66, 79 dòng 70, 08 dòng 17–21 ✓ |
| 17 | Chỉ trả lời một phường cho 33–43% số dòng | TT, C1, C5, C6 | ✓ (0,326–0,425 theo Bảng 5.11) | tính lại ✓ |
| 18 | M2 độ phủ 0,574 → 0,633, câu đơn 0,914; M3 0,668, 69/88 = 0,784 | TT, C3, C5, C6 | ✓ | sprint_05/36 dòng 9, 30–34 ✓ |
| 19 | BIDV 56/59, 40/46 = 0,870, 3 lỗi, 105/181 = 0,580 | TT, C1, C5, C6, PC | ✓ | sprint_05/46 dòng 3, 19 ✓ |
| 20 | Tập dự trữ 292/264/28, 175/181, +128 dòng, +48/+4 | C3, C5, PC | ✓ | sprint_04/66 dòng 45–49 ✓ |
| 21 | Vietcombank 187/170/17, 96/103, tầng xã 168/546 = 30,8% | C3, C5, PC | ✓ | sprint_04/79 dòng 24, 76 ✓ |
| 22 | S3 199/173/26, 100/107, 317/468 | C5, PC | ✓ | sprint_05/08 dòng 17–19, 30 ✓ |
| 23 | T3 recall 0,330 / 0,369, precision 1,000 | C5, C6, PC | ✓ số; ✗ diễn giải ở C6 tr.111 ("trên cặp âm dựng tổng hợp") | — |
| 24 | 95,3% / 4,1%; 10.602 / 10.597 / 10.035 / 3.316 | C1, C2, C3, C5 | ✓ (C3/C5 dùng 10.040 / 3.321 khi tính cả 5 chuyển đổi phi nguyên tử, có giải thích) | — |
| 25 | Thời gian chạy 97,4 s, 22,1 ms, 64,1 địa chỉ/s, 1.363 MB, 296 địa chỉ, BIDV 200 s | C4, C5, PB | ✓ | sprint_05/47 dòng 9, 17, 18, 43 ✓ |
| 26 | Pool 562 (516 track, 30 gán lặp, 14 pilot), pilot 19 | C3, PC | ✓ | — |

Kết luận mục 4: các số chủ chốt khớp giữa Tóm tắt, Chương 1, 5, 6, Phụ lục C và khớp 10 tệp nguồn đã mở (sprint_03/49; sprint_04/09, 38, 66, 79; sprint_05/08, 36, 40, 46, 47). Còn ba chỗ diễn đạt lệch (mục 14 và 23) và việc trộn ba/bốn chữ số thập phân (mục 15, các Bảng 5.8, 5.10, 5.14).

## Mục 5. Kiểm lại các điểm "Nghiêm trọng" của REVIEW_20261204

| Điểm | Kết quả | Bằng chứng (trang PDF) | Còn sót |
|---|---|---|---|
| 1. Cùng mẫu số 0,077 / 0,904 | Đã sửa | TT tr.5; C1 tr.25, 27; C3 tr.57; C5 tr.81, 93–95 (Bảng 5.11, Hình 5.2); C6 tr.108–109, 111, bài học 4 tr.114 | Không |
| 2. Nêu đủ S3 / BIDV | Đã sửa | TT tr.5 (0,869; 0,935; 0,870; 5/5, 4/5, 3/5); C1 tr.27; C5 tr.93; C6 tr.109–110 | Không (chỉ còn "42–45%" và "55–57%" bỏ S3 ở phía độ phủ, xem Nên sửa) |
| 3. Duyệt đáp án sơ bộ, lệch khai báo | Đã sửa | TT tr.5–6; C1 tr.25; C3 tr.52 (Bảng 3.3), tr.63; C4 tr.75; C5 tr.82, 92, 102–103; C6 tr.109–110 | Bảng 2.8 dòng G6 (tr.45) còn "Giao thức mù" |
| 4. Nhãn bán tự động / trong miền; người gán thứ hai là mô hình | Đã sửa | TT tr.5; C1 tr.27; C3 tr.48–51; C5 tr.82–83, 104; C6 tr.108, 110, 114 | Mục từ viết tắt "LLM" (tr.19) và Bảng C.2 Sprint 2 (tr.129) chưa phản ánh |
| 5. T1-PIPE hậu nghiệm | Đã sửa | TT tr.5; C1 tr.25, 27; C3 tr.55–56; C5 tr.81, 88; C6 tr.108; PC tr.131 | Không |
| 6. Đồng thuận dùng 0,862 thay 0,923 | Đã sửa | TT tr.5; C3 tr.50–51; C6 tr.108, 114 | Không |
| 7. Bảy bộ; M2-a / M2-b; một định nghĩa luật mặc định | Đã sửa | TT tr.5; C1 tr.26–27; C3 tr.51–52, 56–58, 62; C5 tr.85; Hình 3.3 | Không |

## Mục 6. Chữ giữ chỗ, TODO, chữ đỏ, "??"

- Không còn "[điền]", "TODO", "FIXME", `\textcolor{red}`/`color{red}` trong .tex.
- `build/main.log`: 0 overfull, 0 cảnh báo tham chiếu/trích dẫn chưa định nghĩa. (Chỉ có cảnh báo font `T5/ptm/m/scit`, không ảnh hưởng hiển thị.)
- "??" duy nhất trên PDF ở tr.78 là chữ cố ý (đếm chuỗi "??" trong tệp Markdown), không phải tham chiếu lỗi.
- "...": tr.70 "/mnt/c/...." (bốn chấm) và tr.59 "..." trong danh sách chặn tên dự án là cố ý.
- Dòng GVPB "......" trên bìa (tr.1) là ô điền tay.

## Mục 7. Khẳng định quá mức và nhắc tới AI

- Không có câu nói việc dùng công cụ AI để viết báo cáo hay hiện thực. Mô hình ngôn ngữ lớn chỉ xuất hiện như thành phần phương pháp (gợi ý nhãn, người gán thứ hai, tầng thử nghiệm 7B). Lời cam đoan (tr.4) dùng cụm trung tính "công cụ hỗ trợ lập trình thông thường".
- Khẳng định quá mức còn sót:
  - Tr.45 Bảng 2.8 G6 "Giao thức mù" (xem trên).
  - Tr.45 Bảng 2.8 G3 "chưa ai đo tỷ lệ lỗi im lặng": khẳng định tuyệt đối; các chỗ khác đã thu hẹp thành "theo khảo sát của nhóm". Nên sửa ("chưa thấy công bố tỷ lệ lỗi im lặng").
- Vai trò "chủ dự án" và "điều phối viên" (tr.50, 52, 92, 102–103, 110) không được định nghĩa trong báo cáo, trong khi nhóm có hai sinh viên. Hội đồng dễ hỏi "điều phối viên là ai". Nên sửa: nêu rõ ai (thành viên nào) giữ vai trò, hoặc viết lại câu mà không cần vai trò này ("kết quả được ghi theo quyết định duyệt cả gói, không tích từng dòng").

---

## Bảng tổng hợp

### Phải sửa trước khi nộp (4)

| # | Trang PDF | Vấn đề | Cách sửa |
|---|---|---|---|
| P1 | 102 | Hình 5.4: 7/12 thanh (nguyên nhân từ chối) không có nhãn trục tung; có vạch tick thừa ở mép phải | 05-evaluation.tex:657–662: thay `ytick=data` bằng danh sách 12 nhãn (hoặc `ytick distance=1`), thêm `bar shift=0pt` |
| P2 | 124–125 | Tiêu đề A.3 mồ côi cuối trang; Bảng A.3 nằm một mình giữa trang gần trống | appendix-a.tex:63–70: thêm câu dẫn, đặt bảng `[H]` hoặc ngắt trang trước A.3 |
| P3 | 111 | §6.3.1 mục 4: "recall 0,369 trên cặp âm dựng tổng hợp" sai bản chất (recall đo trên cặp dương từ sáu nguồn) | 06-conclusion.tex:60: "trên 2.944 cặp dương từ sáu nguồn và cặp âm dựng tổng hợp" |
| P4 | 45 | Bảng 2.8 G6 "Giao thức mù" — sót của điểm Nghiêm trọng 3 | 02-background.tex:438: "Giao thức khai báo trước, đóng băng câu trả lời, chấm một lần..." |

### Nên sửa (16)

1. Tr.43 (02-background.tex:414) "trả lời được khoảng 55–57% số dòng" → khớp 0,55–0,68.
2. Tr.105 và tr.111 (05-evaluation.tex ~700; 06-conclusion.tex:63) "từ chối 42–45%" → "32–45% tùy tập" (S3 chỉ từ chối 32%).
3. Tr.27, 64, 92–93, 94, 99: trộn ba và bốn chữ số thập phân (0,6774; 0,9346; 0,8693 [0,8220; 0,9149]; Bảng 5.8, 5.10, 5.14) → thống nhất ba chữ số.
4. Tr.85–86: "PHOBERT-CRF" (Bảng 5.2, 5.3, 5.4, Hình 5.1) và "PhoBERT-CRF" (văn bản) → một cách viết.
5. Tr.55–56 "HEUR" và tr.88 "HEUR-JW" cho cùng luật T1 → một tên.
6. Tr.91 "(chi tiết ở Chương A)" → "Phụ lục A" (05-evaluation.tex:315, `\Cref{app:additional}` đang ra "Chương").
7. Tr.98 "cần khoảng 283 dòng" ↔ tr.104 "283 câu đơn" → thống nhất "câu đơn".
8. Tr.76 (và Phụ lục C) "Nhóm 1", "Nhóm 2–3" chưa định nghĩa.
9. Tr.50, 52, 92, 102–103, 110: "chủ dự án", "điều phối viên" chưa định nghĩa.
10. Tr.45 Bảng 2.8 G3 "chưa ai đo" → thu hẹp.
11. Tr.19 mục từ viết tắt "LLM": bổ sung vai trò gợi ý nhãn test và người gán thứ hai.
12. Tr.129 Bảng C.2 Sprint 2: thêm "nhãn gợi ý bán tự động".
13. Tr.117–122: ba cặp tài liệu tham khảo trùng ([27]/[49], [42]/[43], [51]/[52]).
14. Tr.117–122: danh từ riêng bị hạ chữ thường trong tài liệu tham khảo ([10], [12], [44], [50], [63]).
15. Tr.36 Bảng 2.3 dòng Hu và cộng sự: câu bắt đầu chữ thường, thiếu chủ ngữ.
16. Tr.13–15: chú thích hình dài vào nguyên danh mục hình (thiếu `\caption[ngắn]{...}`); bảng từ viết tắt đánh số "0.1" lọt vào danh mục bảng; tr.7 tiêu đề cột "Mức hoàn thành nhiệm vụ được giao" bị giãn chữ.

### Có thể bỏ qua (12)

Tóm tắt tràn 2 dòng sang tr.6; trang cuối chương gần trống (tr.28, 65, 80, 107, 116); căn đều làm giãn chữ trong cột hẹp (Bảng 2.3, 2.5, 4.2); "Mục 3.3 và 3.4 và mục 3.6.6" (tr.26); dấu hai chấm treo §3.2.3 (tr.48); "/mnt/c/...." (tr.70); "chưa xanh" (tr.77); nhãn ô BIO bị ngắt dòng (tr.53); mục viết tắt "T4" dễ nhầm T0–T3; "ICLR 2024, 2022" ([3]); nhãn Sprint 7 hơi tràn khung Hình C.1 (tr.128); chức danh "Trưởng Khoa" ở trang chữ ký (tr.2) cần nhóm tự xác nhận.

## Kết luận

**Chưa sẵn sàng nộp** — chỉ vì bốn mục "Phải sửa", đều là sửa nhỏ (một hình, một bố cục phụ lục, hai câu); ước tính dưới một giờ kể cả biên dịch lại. Các điểm Nghiêm trọng của REVIEW_20261204 đã được sửa nhất quán ở tóm tắt, Chương 1, 3, 5, 6; số liệu chủ chốt khớp giữa các chương và với tệp nguồn; không còn chữ giữ chỗ, tham chiếu lỗi hay câu nhắc dùng AI. Sau khi sửa P1–P4 và biên dịch lại (kiểm tr.102, 124–125), báo cáo có thể nộp; các mục "Nên sửa" nên làm nếu còn thời gian, ưu tiên 1–6.

## Đã xử lý 04/12/2026 (sau review)

- 4 mục Phải sửa: đã sửa (Hình 5.4, Phụ lục A.3, câu T3 ở 6.3.1, "Giao thức mù" ở Bảng 2.8).
- Nên sửa đã xử lý: tên PhoBERT-CRF thống nhất; "Chương A" thành "Phụ lục A"; "chưa ai đo" bỏ khẳng định tuyệt đối; bỏ "điều phối viên", định nghĩa "chủ dự án"; gộp ba cặp tài liệu trùng (còn 61 mục); câu 55--57% và 42--45% sửa thành 55--68% và 32--45% (tính cả S3); làm tròn ba chữ số ở các bảng trộn (S3, BIDV); mục LLM nêu đủ vai trò; Bảng C.2 Sprint 2 ghi nhãn bán tự động.
- Biên dịch: 132 trang, 0 lỗi, 0 tham chiếu thiếu, 0 overfull > 3pt.
