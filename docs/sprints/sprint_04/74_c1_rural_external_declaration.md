# 74. Gói C1, khai báo trước (giai đoạn 0, bản nháp): tập kiểm tra ngoài mới có địa chỉ nông thôn cho T2 mới → cũ

**Ngày:** 15/11/2026. **Căn cứ:** quyết định 21 của [24](24_owner_decisions_20261015.md) (cho thu C1 và danh mục thôn → xã cũ); chủ dự án chọn **cả hai nguồn** (trụ sở xã và phụ lục ngân hàng) ngày 15/11; kế hoạch [69](69_t2_next_round_plan.md) mục 5.

**Tính chất:** giai đoạn 0, **chủ dự án duyệt 15/11/2026** (quyết định 22 của [24](24_owner_decisions_20261015.md)). Khai báo nguồn, cách lấy mẫu và luật dừng **trước khi mở nội dung bất kỳ tài liệu nào**. Hệ, tham số và ngưỡng của tiêu chí chấm sẽ được đóng băng ở một sửa đổi sau (mục 6), **trước** khi chạy hệ trên C1. Mọi số trong mục 1 là kết quả dò nguồn ngày 15/11, mức TÓM TẮT.

## 1. Nguồn ứng viên

| Mã | Nguồn | Dò ngày 15/11 (TÓM TẮT) | Điều kiện dùng làm tập kiểm tra |
|---|---|---|---|
| **C1-GOV** | Thông báo của UBND tỉnh về địa chỉ trụ sở UBND/Trung tâm phục vụ hành chính công cấp xã sau 01/07/2025, tương tự TB729 Hà Nội | Có ở nhiều tỉnh (ví dụ Đà Nẵng TB 73/TB-UBND ngày 27/06/2025); khoảng 1 dòng mỗi xã mới, nên cần nhiều tỉnh | Mỗi dòng phải có **địa chỉ mới** và **căn cứ xác định phường/xã cũ** (cột địa chỉ cũ, hoặc ghi rõ "trụ sở xã X cũ"). Không có căn cứ thì dòng không có đáp án. |
| **C1-BANK** | Phụ lục đổi địa chỉ chi nhánh/phòng giao dịch "không đổi địa điểm" của ngân hàng **chưa dùng** (khác Techcombank, VIB, VietinBank, Sacombank), ưu tiên mạng lưới nông thôn | Agribank: chỉ thấy thông báo lẻ từng chi nhánh, chưa thấy phụ lục tổng hợp | Có cột địa chỉ cũ và mới của cùng địa điểm, như A15/A19. |
| **THON** (không phải tập kiểm tra) | Nghị quyết HĐND tỉnh về sắp xếp, đặt tên thôn/tổ dân phố, hoặc phụ lục đề án | Chưa thấy phụ lục năm 2025; ví dụ cũ: Nam Định NQ 63/2021/NQ-HĐND | Là **nguồn bằng chứng** (lớp thôn → xã cũ), không phải đáp án. Xem mục 5. |

## 2. Giao thức dò nguồn (cố định trước khi mở nội dung)

1. Lập danh sách tài liệu ứng viên bằng tìm kiếm có ghi lại truy vấn, ngày, URL. Chỉ ghi **siêu dữ liệu**: cơ quan, số văn bản, ngày, số trang, có cột địa chỉ cũ không (đọc tiêu đề cột của trang đầu). Không đọc dòng dữ liệu.
2. Loại tỉnh Hà Nội (TB729 đã dùng). TP.HCM chỉ nhận ở C1-BANK.
3. Ưu tiên tỉnh có ít dòng trong tập phát triển gộp và có tỷ lệ xã cao. Danh sách tỉnh trong tập phát triển lấy từ dump B0 (`--pooled-summary`), chỉ đếm.
4. Chọn tài liệu: mọi tài liệu C1-GOV đạt điều kiện ở mục 1, tối đa 8 tỉnh; nếu nhiều hơn 8 tỉnh đạt điều kiện, rút ngẫu nhiên 8 tỉnh bằng seed `20261115`, phân tầng theo ba miền. C1-BANK: tối đa 2 ngân hàng; nếu tài liệu dài, rút trang ngẫu nhiên bằng seed `20261115` như A19.
5. Mỗi tài liệu tải về lưu ở `data/raw/c1_rural_s4_v1/<nguồn>/` (gitignored), kèm SHA-256. Không sửa sau khi tải.

## 3. Cỡ mẫu và luật dừng

- **Mục tiêu:** bộ chính ≥ 450 dòng sau lọc, để hệ chính có ≥ 150 câu đơn (theo tỷ lệ A24: 292 câu đơn / 875 dòng [R-66]).
- **Tầng nông thôn:** khai báo trước tầng "xã" (đơn vị mới là xã) và tầng "không có tên đường". Mục tiêu: tầng xã ≥ 40% bộ chính. Báo riêng từng tầng.
- **Luật dừng thu:** khi đủ 450 dòng bộ chính ước tính, hoặc khi hết tài liệu đạt điều kiện. Nếu dưới 300 dòng: báo `UNDERPOWERED` trước khi chấm, không thu thêm sau khi đã chạy hệ.
- **Cân bằng nguồn:** C1-GOV và C1-BANK báo riêng và gộp; không nguồn nào quá 70% bộ chính nếu cả hai đều có.

## 4. Tách địa chỉ, đáp án, bộ lọc, kiểm mù

- Bộ lọc giữ như A19/A24 (`GOLD_*`, `ADDRESS_CHANGED`, `NO_NEW_WARD`, `NEW_WARD_INCONSISTENT`, `SINGLE_CANDIDATE`, `OVERLAP_USED_SET`, một dòng mỗi địa điểm) [R-58, R-66].
- **Rò rỉ đặc thù C1-GOV:** địa chỉ mới của trụ sở có thể chứa tên xã cũ (ví dụ trụ sở đặt tại "UBND xã X cũ"). Đếm và báo riêng số dòng có tên đơn vị cũ trong chuỗi mới; B1 trên nhóm này báo riêng.
- Đáp án từ địa chỉ cũ hoặc căn cứ ghi trong văn bản, không từ OSM.
- **Kiểm mù tick từng dòng** như A15, A19 (A24 chỉ được xác nhận sơ bộ [R-66 mục 8]). Danh sách kiểm: mọi dòng có câu trả lời đơn hoặc tập của ít nhất một hệ khai báo + 20 dòng ngẫu nhiên.

## 5. Danh mục thôn → xã cũ (THON)

- Là nguồn bằng chứng cho hệ mới, không phải đáp án. Phải **chốt danh mục và đóng băng (SHA-256) trước khi chạy hệ trên C1**.
- Không lấy danh mục từ chính tài liệu C1 (tránh dùng đáp án làm bằng chứng).
- Cổng đếm trên tập phát triển gộp: số dòng không có tên đường có tên thôn khớp danh mục. Dừng lớp này nếu < 30 dòng.

## 6. Việc để lại cho sửa đổi sau (trước khi chạy hệ trên C1)

- Hệ PRIMARY-v2 (gộp các gói B đạt tiêu chí) và đối chiếu: PRIMARY của A24 đóng băng, DEFAULT-MAIN.
- Tiêu chí: giữ C1–C5 của A24 [R-65 mục 3], thêm độ phủ thông tin của tầng xã và tầng không đường (mô tả), và ba thước đo bổ sung của B0.
- Thứ tự bắt buộc như A24: chép → câu trả lời không nhãn đóng băng (SHA-256) → kiểm mù → chấm một lần.

## 7. Vai

- Dò nguồn, tải, chép, tách: Codex `gpt-6.1-sol` (quyết định 20, 21), sau khi gói B0/B1 xong (một phiên ghi mỗi checkout).
- Kiểm mù: chủ dự án, tick từng dòng.
- Review khai báo và kết quả: Opus 5.5 medium.

## 8. Giới hạn đã biết

- Thông báo trụ sở xã chỉ có khoảng một dòng mỗi xã, và trụ sở thường đặt tại trụ sở cũ của một xã thành phần, nên có thể lệch về xã cũ "chính" (DEFAULT-MAIN có thể đúng nhiều hơn ở bộ ngân hàng).
- Ngân hàng tự ánh xạ phường mới, có thể là đích mặc định [R-47].
- Chép bằng đọc ảnh nếu tài liệu là bản quét (máy không có OCR).

## 9. Sửa đổi 1 (15/11/2026): hệ, tiêu chí và thứ tự cho phần Vietcombank — ghi trước khi chạy bất kỳ hệ nào trên C1

**Bối cảnh:** dò nguồn [74a](74a_c1_source_scouting.md) không tìm được thông báo trụ sở xã nào có căn cứ xã cũ; chỉ phụ lục Vietcombank 2221/QĐ-VCB-TCNS đạt. Đã chép bằng đọc ảnh toàn bộ 28 trang: `data/interim/annotation/sprint04/c1_rural_s4_v1/vcb_transcription.csv`, **670 dòng thô**, SHA-256 `315260c9…38cb` (ghép bốn phần p01_07, p08_14, p15_21, p22_28); 1 dòng `UNCLEAR` (chữ bị cắt trong bản gốc); 2 dòng gán STT vì ô nguồn in `#N/A`. Điều phối đã đối chiếu ảnh trang 5 (8/8 dòng) và trang 17 (7/7 dòng, trang rút bằng seed 20261115), khớp từng chữ. Chưa chạy hệ, chưa tách đáp án. Prompt chép: [74q](prompts/74q_agent_prompt_c1_vcb_transcription.md).

**Hệ (đóng băng, không chọn lại):**
- **PRIMARY:** đúng hệ đã chấm ở A24 ([65](65_a24_final_reserve_declaration.md) mục 2 và 6; [66](66_a24_final_reserve_results.md)): VOTE-AXIS + B1-BLOCK + vị trí X1 + tập X3b, đa giác v6, tham số đóng băng của A24 (`tau = 0,15`). Không chọn lại tham số trên tập phát triển gộp 1.930 dòng; mọi gói sau A24 (B3, N10, N1) đều âm hoặc chưa hiện thực nên **không** vào hệ.
- **Đối chiếu (mô tả):** DEFAULT-MAIN; REF-A18 (như A24). Báo thêm PRIMARY+S1 (tập 1 phường tính là câu đơn) theo [73](73_n1_design_synthesis.md), chỉ mô tả.

**Tách, đáp án, bộ lọc:** như A24 (bộ tách `src/evaluation/t2_external_bank.py`, luật đáp án và bộ lọc của A19/A24 không đổi). `OVERLAP_USED_SET` mở rộng: bỏ địa điểm trùng với TB729, A15, A19, **A24**. Dòng `UNCLEAR` vẫn đưa vào kiểm mù; người kiểm ghi bản sửa nếu đọc được (luật Sửa đổi 1 của 65 mục 7).

**Tiêu chí:** giữ C1–C5 của 65 mục 3 (C4 so REF-A18). Thêm (mô tả, khai báo trước): độ phủ thông tin và độ chính xác theo tầng **xã / phường** (loại đơn vị mới) và tầng **có đường / không đường**; ba thước đo bổ sung của B0 (`g`, bảng 2×2 so DEFAULT-MAIN, phân tầng).

**Cỡ mẫu và luật dừng (sửa mục 3):** C1 hiện chỉ có một nguồn (C1-BANK). Bước tiếp theo đếm **không nhãn** số dòng bộ chính và tỷ lệ tầng xã. Nếu bộ chính ≥ 450 dòng: đủ cỡ mẫu. Tỷ lệ tầng xã < 40% thì **không** chặn chấm, nhưng ghi giới hạn "chưa đạt mục tiêu nông thôn"; quyết định có chờ thêm nguồn hay không thuộc về chủ dự án trước khi chạy hệ.

**Thứ tự bắt buộc:** (1) dựng `candidates.csv` và đếm không nhãn (bộ chính ước tính, tầng); (2) chủ dự án quyết chấm với một nguồn hay chờ thêm nguồn; (3) chạy hệ không nhãn, lưu câu trả lời kèm SHA-256; (4) gói kiểm mù, chủ dự án **tick từng dòng**; (5) chấm một lần.

## 10. Sửa đổi 2 (16/11/2026): ghi lệch so với khai báo, sau review báo cáo 79

1. **Kiểm mù:** mục 4 và mục 9 ghi "tick từng dòng". Thực tế chủ dự án duyệt sơ bộ toàn bộ gói và xác nhận đúng; điều phối điền 670/670 `DUNG` (quyết định 25 của [24](24_owner_decisions_20261015.md)). Ghi trước khi chấm.
2. **Danh sách kiểm phủ cả 670 dòng** vì DEFAULT-MAIN được đưa vào hợp các hệ khai báo (A24 không có DEFAULT-MAIN trong hợp); chỉ còn 11 dòng ngẫu nhiên thay vì 20. Lệch an toàn (kiểm nhiều hơn).
3. **Bộ loại rò rỉ của PRIMARY chỉ dùng phía địa chỉ mới**, khác A24 (A24 dùng cả cặp số nhà, đường của địa chỉ cũ), do yêu cầu "không đọc old_text" ở bước câu trả lời. Reviewer đo độ nhạy: 2 câu đơn đúng của PRIMARY thành tập chứa đáp án; kết luận C1–C5 không đổi.
4. **Bộ tách đáp án không nhận viết tắt "TP.HCM"**: 27/58 dòng `GOLD_NOT_IN_TABLE` là TP.HCM viết tắt. Đúng bộ tách đã khai báo nên không sửa sau chấm; ghi là giới hạn (bộ chính thiếu khoảng 27 dòng TP.HCM). Tập sau thêm "HCM" vào bí danh tỉnh trước khi chấm.
