# 30b. Guideline gán nhãn Sprint 4 — `s4-span-v2` (ĐÃ KHÓA)

**Ngày soạn:** 20/10/2026. **Trạng thái: ĐÃ KHÓA — chủ dự án yêu cầu cập nhật ngày 20/10/2026 ("whole address system có thể bỏ trống do không xác định được cụ thể do địa chỉ quá mơ hồ").** Thay thế `s4-span-v1` ([30](30_guideline_s4_v1.md), giữ nguyên để truy vết); khác biệt duy nhất là quy tắc R1. Vòng 1 gán lặp (G2-5) chỉ bắt đầu sau khi khóa ([18](18_amendment_a3_schedule_shift.md) mục 3 điểm 3).
**Bản chất:** bổ sung cho guideline Sprint 3 [`s3-span-v1.1`](../sprint_03/span_11_annotation_guideline.md); không sửa tài liệu Sprint 3. Mọi điều không nêu ở đây giữ nguyên theo `s3-span-v1.1`.
**Căn cứ:** 7 ca khó của pilot ([29](29_pilot_results.md) §5) và câu trả lời của chủ dự án ngày 20/10/2026 (ghi nguyên ý ở cột "Căn cứ").

Ví dụ trong tài liệu này là chuỗi minh họa dạng (tên "Mẫu", số giả), không phải địa chỉ thật của nguồn.

## 1. Quy tắc bổ sung

| # | Quy tắc `s4-span-v1` | Căn cứ |
|---|---|---|
| R1 | **`address_system` chỉ được để trống khi chuỗi quá mơ hồ để xác định hệ** (ví dụ: không có tên đơn vị hành chính nào, hoặc chỉ có tên trùng giữa hai hệ mà không có dấu hiệu nào khác). Khi để trống bắt buộc: tích `temporal_ambiguity` và ghi lý do một câu trong `review_note`. Để trống mà không có cờ và lý do là bỏ sót và phải sửa. Khi chuỗi đủ căn cứ thì phải chọn `cu` / `moi` / `Lai`. | v1 (HC01): không được để trống. **v2 (20/10/2026)**, chủ dự án: "có thể bỏ trống do không xác định được cụ thể do địa chỉ quá mơ hồ". Mẫu trống được chấm riêng (null), không tính là bất đồng ([26](26_intra_annotator_scorer.md) §3 điểm 4). |
| R2 | **Số không có từ chỉ loại gán theo vai trò thật trong chuỗi**, không theo vị trí. Số đứng ngay trước tên đường và là số nhà → `SoNha` (ví dụ dạng `12 Mẫu, phường Mẫu` → `12` là `SoNha`, `Mẫu` là `TenDuong`, hai span). Số là một phần tên đường (ví dụ `đường 3 Tháng 2`) → nằm trong `TenDuong`. Số chỉ mốc → `MocDinhVi`; chỉ hướng → `HuongDi`; vai trò địa chỉ khác → `Khac`. | HC02. Chủ dự án: "tùy thuộc vào nó là gì, có thể là mốc định vị hay hướng đi, có thể là khác"; pilot P01 sửa `168` thành `SoNha` ở export v2. |
| R3 | **Dấu chấm kết thúc câu/chuỗi để ngoài span.** Dấu chấm thuộc chữ viết tắt vẫn ở trong span: `TP. Mẫu` giữ dấu chấm sau `TP`; chuỗi kết thúc `…, TP. Mẫu.` thì span là `TP. Mẫu` (bỏ dấu chấm cuối). | HC03. Chủ dự án: "phải để ngoài, do tôi gán nhầm". Nhất quán với `s3-span-v1.1` §1 (dấu câu ngoài span; dấu của viết tắt trong span). |
| R4 | **Span không bắt đầu hay kết thúc bằng khoảng trắng.** Khi bôi đen trong Label Studio, kiểm ký tự đầu/cuối của span; nếu dính khoảng trắng thì xóa span và chọn lại. Lỗi mép span đã phát hiện được sửa bằng **version mới** của export, không sửa export đã đóng băng. | HC04. Chủ dự án: "nên sửa"; pilot đã sửa ở export v2. |
| R5 | **Số nhà có `/` hoặc khoảng số có `-` là một span `SoNha`**, gồm cả từ "số" nếu có (dạng `số 9 - 11`, `12/34`, `Số 2/2`). | HC05. Chủ dự án: "đúng" (giữ quy tắc `s3-span-v1.1` §3). |
| R6 | **Đơn vị dưới cấp xã** (ấp, thôn, tổ dân phố, khu phố, xóm…) gán `Khac`, giữ như `s3-span-v1.1`. | HC06. Chủ dự án: "đúng". |
| R7 | **Cùng một chuỗi con phải nhận cùng nhãn ở mọi mẫu**, kể cả phần địa chỉ mới và phần địa chỉ cũ của cùng một dòng nguồn. Tên có tiền tố `phố` / `đường` / `đại lộ` là `TenDuong`, không phải `PhuongXa`. Trước khi Submit, đọc lại các span có tiền tố loại đường. | HC07. Chủ dự án: "là do tôi gán nhầm"; pilot P04, P13 sửa thành `TenDuong` ở export v2. |

## 2. Quy trình cho mỗi mẫu (bổ sung cho how-to [28](28_pilot_package_and_howto.md))

1. Đọc cả chuỗi một lượt trước khi gán.
2. Gán span theo `s3-span-v1.1` và R2–R7; chọn hệ cho từng span.
3. Chọn `address_system`; chỉ để trống khi chuỗi quá mơ hồ, kèm cờ `temporal_ambiguity` và lý do (R1).
4. Trước khi Submit, tự kiểm nhanh ba điểm: không span nào dính khoảng trắng hay dấu chấm cuối (R3, R4); tên đường không mang nhãn `PhuongXa` (R7); `address_system` đã chọn, hoặc để trống có cờ và lý do (R1).
5. Ca khó: tích cờ và ghi một câu trong `review_note`.

## 3. Điều chưa đổi và câu hỏi còn mở

- Ca `temporal_multimention` (một khối có cả địa chỉ mới và "(địa chỉ cũ: …)") **chưa đưa vào gán** ở vòng này: tập ứng viên G2-4a đã tách khối thành phần mới và phần cũ ([27](27_candidate_pool.md)). Nếu sau này gán cả khối, cần quy tắc riêng và version guideline mới.
- Văn bản TB729 chép từ ảnh: giữ quy trình đối chiếu ảnh và cờ `CHEP_SAI:` của how-to 28 §4.
- Hệ của span `TinhThanh` khi tên tỉnh giống nhau ở hai hệ (ví dụ "Thành phố Hồ Chí Minh"): giữ `khong_xac_dinh` theo `s3-span-v1.1` §1 trừ khi có bằng chứng phiên bản (pilot đã làm như vậy).

---

**Phê duyệt:** ĐÃ KHÓA, 20/10/2026 (`s4-span-v2`). Hai vòng gán lặp phải dùng cùng version này; mọi thay đổi sau là `s4-span-v3`.
