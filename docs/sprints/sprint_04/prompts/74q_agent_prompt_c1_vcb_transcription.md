# 74q. Prompt giao việc cho Codex gpt-6.1-sol: C1 giai đoạn 2, chép phụ lục Vietcombank theo từng phần

**Ngày:** 15/11/2026. **Căn cứ:** khai báo [74](../74_c1_rural_external_declaration.md), dò nguồn [74a](../74a_c1_source_scouting.md); quyết định 23 của [24](../24_owner_decisions_20261015.md) (chép Vietcombank).

---

Bạn là implementer DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 9 (từ 12/11), khai báo 74 mục 4, báo cáo 74a. Tiếng Việt, câu ngắn.

## Nguồn

`data/raw/c1_rural_s4_v1/C1-BANK/VCB-QD2221/source.pdf` (28 trang, bản quét, không có lớp chữ; SHA-256 trong `source.pdf.sha256`). Không sửa file gốc.

## Ràng buộc

1. Repo PUBLIC: địa chỉ chỉ nằm trong `data/interim/`. Không ghi địa chỉ vào docs, mã, test.
2. **Không chạy hệ T2 nào, không tách đáp án, không chấm.** Chỉ chép nguyên văn.
3. Chép bằng đọc ảnh: render từng trang thành PNG (Python Windows có PyMuPDF: `py -3`), lưu ở `data/interim/annotation/sprint04/c1_rural_s4_v1/vcb_pages/` (độ phân giải đủ đọc, ví dụ 200 dpi; có thể cắt nửa trang để đọc rõ). Xem ảnh rồi chép. Không dùng OCR, không cài thư viện.
4. Chép **nguyên văn** chữ trong ô, giữ dấu, viết hoa, viết tắt như bản gốc. Không sửa, không chuẩn hoá, không đoán chữ mờ: chữ không đọc được ghi `[?]` và đặt `quality=UNCLEAR`.
5. Mỗi lần gọi chỉ làm **phần trang được giao** (bên dưới). Không làm trang khác. Phải xong trong dưới 60 phút.
6. Không commit, không stash. Không sửa file ngoài danh sách được ghi.

**Được ghi:** `data/interim/annotation/sprint04/c1_rural_s4_v1/vcb_pages/`, `data/interim/annotation/sprint04/c1_rural_s4_v1/vcb_transcription_p<từ>_<đến>.csv`, `data/interim/agent_logs/`.

## Định dạng

CSV `utf-8-sig`, cùng cột với A24 (`data/interim/annotation/sprint04/bank3_reserve_s4_v1/transcription.csv`) cộng hai cột:

`source, page, stt, unit_name, old_text, new_text, quality, note`

- `source = VCB`; `page` = số trang PDF (1–28); `stt` = số thứ tự in trong bảng (nếu không có, ghi số thứ tự dòng trong trang và ghi `note=STT_ASSIGNED`).
- `unit_name` = tên chi nhánh/phòng giao dịch; `old_text`, `new_text` = địa chỉ cũ, địa chỉ mới đúng như cột của bảng.
- `quality` ∈ `OK`, `UNCLEAR`. Dòng kéo sang trang sau: chép ở trang bắt đầu, ghi `note=CONTINUES_NEXT_PAGE` và nối phần còn lại.
- Cột khác của bảng (nếu có, ví dụ ghi chú) gộp vào `note`.

## Kiểm tra cuối mỗi phần

- Số dòng mỗi trang; so với số dòng ước theo đường kẻ trong `geometric_estimate.json` (chỉ đối chiếu, không chỉnh để khớp).
- STT liên tục trong phần; ghi chỗ nhảy số.
- Tự đối chiếu lại 2 trang ngẫu nhiên trong phần (seed 20261115) với ảnh, ghi số ô sai đã sửa.
- Ghi `data/interim/agent_logs/c1_vcb_transcription_p<từ>_<đến>.json`: số dòng, số `UNCLEAR`, chỗ nhảy STT, kết quả tự đối chiếu, SHA-256 của CSV.

## Trả về

Số dòng theo trang; số `UNCLEAR`; chỗ nhảy STT; kết quả tự đối chiếu; SHA-256. Không trích nội dung địa chỉ trong câu trả lời.
