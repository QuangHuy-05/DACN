# 40. ANN2: đồng thuận người – mô hình (chủ dự án và Codex gán mù)

**Ngày chấm:** 25/11/2026. Theo quyết định 36 của [24](../sprint_04/24_owner_decisions_20261015.md). Chỉ mô tả, không có tiêu chí đạt/trượt. Không sửa nhãn nào.

Đây là đồng thuận giữa **một người và một mô hình**, không phải IAA hai người. Chủ dự án là reference, Codex là prediction.

**Nguồn và mã.** Script `scripts/138_ann2_agreement.py` dùng nguyên `src/evaluation/intra_annotator.py` (span so theo (start, end, label); bỏ `khac_type`; không áp cổng 168 giờ vì không phải hai vòng của một người). Test: `tests/test_s5_ann2.py` (3 test, đạt). Chi tiết từng mẫu (có thể chứa địa chỉ): `data/interim/sprint05/ann2/`. Chỉ số đếm: `data/processed/evaluation/sprint05/ann2_agreement_20261125_v1/ann2_agreement.json`, SHA đầu vào ghi trong file. CI: bootstrap theo mẫu, B = 10.000, seed 20261014.

## 1. Bảng thước đo

| Tập | Mẫu | F1 span (micro) [CI 95%] | P / R | tp/fp/fn | Mẫu giống hệt | Kappa token | Kappa T1 (khớp) |
|---|---|---|---|---|---|---|---|
| Codex – chủ dự án vòng 2 | 30 | **0,862** [0,789; 0,927] | 0,853 / 0,871 | 81/14/12 | 19/30 | không đo được (2 mẫu lệch token); hậu nghiệm bỏ 2 mẫu: 0,904 | 0,891 (18/19) |
| Codex – chủ dự án vòng 1 | 30 | **0,902** [0,840; 0,959] | 0,874 / 0,933 | 83/12/6 | 22/30 | 0,879 | 1,000 (16/16) |
| Codex – chủ dự án pilot | 19 | **1,000** [1,000; 1,000] | 1 / 1 | 75/0/0 | 19/19 | 1,000 | 1,000 (12/12) |
| Gộp 49 (vòng 2 + pilot) | 49 | **0,923** [0,878; 0,964] | 0,918 / 0,929 | 156/14/12 | 38/49 | không đo được; hậu nghiệm bỏ 2 mẫu: 0,949 | 0,937 (30/31) |

Nguồn: `ann2_agreement.json`, mục `sets`. Kappa T1 chỉ tính mẫu cả hai bên có nhãn hệ cấp mẫu. Codex để trống hệ cấp mẫu ở 8 mẫu repeat và 7 mẫu pilot (tính theo vòng 2); các mẫu này không vào Kappa T1.

CI pilot [1,0; 1,0] là suy biến vì không có bất đồng nào; không đọc như độ chính xác cao của ước lượng.

F1 theo nhãn (gộp 49; support theo chủ dự án): TenDuong 0,974 (38), SoNha 0,946 (36), PhuongXa 0,941 (52), TinhThanh 0,909 (6), Khac 0,849 (16), QuanHuyen 0,839 (15), Ngo/Hem 1,000 (4), ToaNha/CanHo 0 (1). `GhiChu`, `MocDinhVi`, `HuongDi` không có support phía chủ dự án trong 49 mẫu nên F1 không đánh giá được (Codex dùng `GhiChu` 2 lần, đều là span thừa).

Kappa T1 theo hệ: bất đồng duy nhất ở gộp 49 là mẫu `r1_05` (chủ dự án vòng 2 `cu`, Codex `Lai`). Codex dùng `Lai` đúng một lần.

## 2. So với độ ổn định của một người

Nguồn: [38](../sprint_04/38_intra_annotator_results.md), vòng 1 so với vòng 2 của chủ dự án, 30 mẫu.

| So sánh (30 mẫu repeat) | F1 span [CI 95%] | Kappa T1 | Kappa token |
|---|---|---|---|
| Chủ dự án vòng 1 – vòng 2 (báo cáo 38) | 0,835 [0,761; 0,902] | 0,891 (21/22) | không đo được; hậu nghiệm bỏ 2 mẫu: 0,907 |
| Codex – chủ dự án vòng 2 | 0,862 [0,789; 0,927] | 0,891 (18/19) | không đo được; hậu nghiệm bỏ 2 mẫu: 0,904 |
| Codex – chủ dự án vòng 1 | 0,902 [0,840; 0,959] | 1,000 (16/16) | 0,879 |

Nhận xét (mô tả):
- Cả ba F1 nằm trong cùng dải và các CI chồng nhau nhiều. F1 Codex – chủ dự án (0,862 và 0,902) không thấp hơn F1 hai vòng của chính chủ dự án (0,835).
- Kappa T1 Codex – vòng 2 trùng Kappa T1 của một người (0,891), nhưng mẫu hợp lệ khác nhau (19 so với 22) nên chỉ là trùng số.
- Hai mẫu lệch token (`r1_05`, `r1_19`) nằm ở nhãn vòng 2 của chủ dự án (so với vòng 1 thì không có lệch). Kappa hậu nghiệm bỏ 2 mẫu: 0,904 (Codex – vòng 2) so với 0,907 (vòng 1 – vòng 2), gần như ngang nhau.
- Theo cách đọc ở đầu nhiệm vụ: đồng thuận người – mô hình gần bằng độ ổn định một người, nghĩa là nhãn không kém ổn định hơn khi đổi người gán. Với 30 mẫu và CI rộng, đây là gần đúng, không phải chứng minh.
- Codex gần vòng 1 hơn vòng 2 (0,902 so với 0,862). Vòng 1 và Codex đều ít span hơn ở phần chú thích (xem mục 3), vòng 2 chi tiết hơn (đặc biệt `r1_05`).

## 3. Kiểu bất đồng

Đếm sau khi ghép span chưa khớp theo độ chồng lấn (greedy). Nguồn: `ann2_agreement.json`, `disagreement_counts_*`.

| Kiểu | Codex – vòng 2 + pilot (15 sự kiện, 26 lỗi span) | Codex – vòng 1 (12 sự kiện) |
|---|---|---|
| Ranh giới (cùng nhãn, khác start/end) | 6 | 2 |
| Nhầm nhãn, cùng ranh giới | 5 | 4 |
| Span thừa của Codex | 3 | 6 |
| Codex thiếu span | 1 | 0 |

Toàn bộ 15 sự kiện nằm ở 30 mẫu repeat; pilot không có bất đồng.

Ranh giới (6): lệch 1 ký tự ở `PhuongXa` (2 mẫu), `QuanHuyen` (2 mẫu, gồm `r1_16` và `r1_05`), span `SoNha` của `r1_07`, và một span `Khac` thiếu phần đầu. Phần lớn là lệch một ký tự hoặc khoảng trắng, cùng loại lỗi thao tác đã thấy ở báo cáo 38.

Nhầm nhãn (5), theo cặp chủ dự án → Codex: `TenDuong → SoNha`, `PhuongXa → TenDuong`, `ToaNha/CanHo → Khac`, `PhuongXa → Khac`, `TinhThanh → QuanHuyen` (mỗi cặp 1). Ở vòng 1 có thêm `MocDinhVi → Khac`, `Khac → QuanHuyen`. Nhóm `Khac` ↔ nhãn cấu trúc (`ToaNha/CanHo`, `MocDinhVi`) là điểm bất đồng lặp lại, đúng nhãn kém ổn định nhất ở báo cáo 38.

Span thừa (3): hai `GhiChu` (cụm chức năng ở đầu chuỗi, `r1_17` và `r1_29`) và một `SoNha` (`r1_07`, tách phần trong ngoặc). Thiếu span (1): một span `Khac` ở đầu chuỗi (`r1_13`).

Chủ dự án gần như không dùng `GhiChu` ở 49 mẫu; hầu hết span thừa của Codex là nhãn này.

Những chỗ bất đồng cũng là chỗ chủ dự án tự đổi giữa hai vòng: `r1_07`, `r1_17`, `r1_23`, `r1_29` đều có span khác nhau giữa vòng 1 và vòng 2.

## 4. Đối chiếu 5 câu hỏi trong questions.md và đề xuất

Chỉ nêu nhãn và ranh giới. Mã mẫu là mã hiển thị vòng 1.

1. **`khac_type` (v3 so với cấu hình cũ).** Chủ dự án gán bằng cấu hình v2, không có `khac_type`, nên không có dữ liệu so sánh cho thuộc tính này. Đề xuất: dùng (a), bỏ thuộc tính khi chấm đồng thuận (đã làm ở báo cáo này); lưu `khac_type` của Codex riêng để dùng sau nếu v3 được phát hành.
2. **Chuỗi có phần trong ngoặc chứa địa chỉ cũ (`r1_05`).** Vòng 1: chỉ hai span (`Khac`, `PhuongXa` hệ cũ), hệ cấp mẫu để trống. Vòng 2: gán cả hai phần (5 span, mỗi phần có hệ riêng: một `PhuongXa` hệ mới, một `PhuongXa` và một `QuanHuyen` hệ cũ), nhưng hệ cấp mẫu là `cu`, không phải `Lai`. Đề xuất: (b) gán cả hai phần, hệ theo từng span, như Codex. Phần còn lại cần chủ dự án quyết: hệ cấp mẫu của mẫu này là `Lai` (Codex) hay `cu` (vòng 2); đây là bất đồng T1 duy nhất ở 49 mẫu.
3. **Số nhà cũ trong ngoặc (`r1_07`).** Cả hai vòng đều dùng `SoNha`, không dùng `GhiChu`. Vòng 1 chỉ lấy số chính (không lấy ngoặc); vòng 2 lấy cả cụm gồm ngoặc làm một span `SoNha`. Codex tách hai `SoNha` (số chính và số cũ, không lấy ngoặc). Đề xuất: giữ nhãn `SoNha` cho số cũ (người và mô hình cùng nhãn); ranh giới cần một quy tắc, vì chủ dự án chưa nhất quán (lấy hay bỏ ngoặc, một hay hai span).
4. **Chức năng cơ sở và khu hành chính (`r1_17`, `r1_23`, `r1_29`).** Ở `r1_17` và `r1_29` chủ dự án để cụm chức năng ở đầu chuỗi không gán ở cả hai vòng; Codex gán `GhiChu`. Đề xuất: không gán các cụm này (chọn phương án "không gán"). Ở `r1_23` (khu hành chính) chủ dự án gán `MocDinhVi` ở vòng 1 và `ToaNha/CanHo` ở vòng 2, không dùng `Khac`; Codex gán `Khac`. Chưa có cơ sở chọn giữa ba nhãn; chủ dự án đang tự thay đổi, nên cần quy tắc chung. Đề xuất bổ sung: ở `r1_17` và `r1_29` vòng 2 chủ dự án đổi nhãn số hoặc tên đường (`TenDuong → SoNha`, `TenDuong → PhuongXa`), và Codex trùng với vòng 2 ở `r1_17` nhưng khác ở `r1_29`.
5. **Tên đơn vị không kèm cấp (`r1_16`).** Chủ dự án gán `QuanHuyen` hệ cũ ở cả hai vòng (vòng 2 lệch 1 ký tự do khoảng trắng). Đề xuất: (a) `QuanHuyen` theo ngữ cảnh, như Codex.

Tóm tắt: câu 3 (nhãn) và câu 5 chủ dự án và Codex cùng hướng. Câu 2 lệch ở nhãn hệ cấp mẫu. Câu 4 chủ dự án không dùng `GhiChu`, Codex dùng. Câu 1 không có dữ liệu người để so.

## 5. Giới hạn

- Đồng thuận người – mô hình, không phải IAA hai người. Codex đọc guideline v3 và cấu hình v3 cho `khac_type`; chủ dự án gán bằng v2 ở hai vòng repeat. Hai bên không cùng hướng dẫn.
- 49 mẫu: 30 mẫu repeat chọn phân tầng có chủ đích (nhiều mẫu khó) và 19 mẫu pilot rất đơn giản (75 span, đồng thuận tuyệt đối). Gộp 49 bị kéo lên bởi pilot; số đại diện hơn là hai dòng 30 mẫu.
- Mẫu repeat đã được chủ dự án gán hai lần; vòng 2 so với Codex vì vậy có hai nhãn người khác nhau. Gộp 49 dùng vòng 2 theo yêu cầu, không phải vòng "đúng".
- Kappa token chính không đo được ở vòng 2 và gộp 49 (2 mẫu có span vòng 2 của chủ dự án cắt giữa từ: `r1_19` và `r1_05`). Số hậu nghiệm bỏ 2 mẫu chỉ để tham khảo, không thay số chính.
- T1: Codex bỏ trống hệ cấp mẫu ở nhiều mẫu, nên Kappa T1 dựa trên 19 (vòng 2), 16 (vòng 1), 12 (pilot), 31 (gộp). Lớp `Lai` hầu như vắng (Codex 1, chủ dự án 0).
- Không có phân xử. Các bất đồng chưa được quyết nhãn cuối; agent không đề xuất nhãn thay chủ dự án ngoài phần đề xuất ở mục 4 (dựa trên cách chủ dự án đã gán).
