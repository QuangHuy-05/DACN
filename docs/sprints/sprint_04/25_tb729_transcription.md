# 25. G2-2b — Chép tay (đọc ảnh) bảng địa điểm trụ sở của TB729 (Hà Nội) làm document group `doc_hanoi_tb729`

**Ngày:** 18/10/2026, sửa theo review 19/10/2026 ([review](reviews/review_g2_2b_20261019.md): chấp nhận có điều kiện, N1–N3 đã xử lý). **Trạng thái gói: PASS** (chép văn bản bằng đọc ảnh; không gán nhãn span, không tạo gold, không sửa chính tả, không nhóm site/split — việc của G2-4).
Kết quả: **199 dòng địa chỉ, đủ 126/126 đơn vị** (STT 1–126 liền nhau), 199/199 dòng `CLEAR`, 0 `PARTIAL`, 0 `ILLEGIBLE`; 14/14 mẫu pilot trùng nguyên văn.

Đầu ra chính thức: `data/interim/annotation/sprint04/tb729_candidates_20261019_v2/` gồm `transcription_raw.csv` (bản chép tay, đầu vào; giống từng byte bản ở `v1`), `candidates.csv` (199 dòng, 31 cột), `unit_reconciliation.csv` (126 dòng), `pilot_crosscheck.csv` (14 dòng), `transcription_manifest.json`. `v1` là bản trước review (30 cột, chưa có cờ `old_gazetteer_check` và phép kiểm cặp trụ sở), giữ nguyên, không ghi đè. Thư mục nằm dưới `data/interim/` nên bị `.gitignore` bỏ qua; tài liệu này không chứa địa chỉ nào, chỉ `row_id` và mô tả dạng.

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
D=data/interim/annotation/sprint04/tb729_candidates_20261019_v2
python -m scripts.80_check_tb729_transcription check --dir $D                                   # kiểm lại, chỉ đọc; mã 0
python -m scripts.80_check_tb729_transcription build --transcript $D/transcription_raw.csv \
       --out-dir data/interim/annotation/sprint04/tb729_candidates_20261019_v3                  # dựng lại; từ chối ghi đè (mã 3)
python -m unittest tests.test_tb729_transcription -v
```

Chỉ dùng thư viện chuẩn, runtime chính. Mã thoát: 0 đạt, 1 kiểm thất bại (kể cả đơn vị có cặp trụ sở không đủ, §3), 2 lỗi đầu vào (thiếu file/cột, hash PDF lệch, quyền nguồn không còn APPROVED), 3 từ chối ghi đè. Quyền: decision log v2 có dòng `hanoi_tb729` với `local_research`/`annotation` APPROVED và `evidence_sha256` trùng hash PDF; script từ chối chạy nếu điều này không còn đúng.

## 1. Tái lập số "đo 18/10"

| Số điều phối | Tái lập | Ghi chú |
|---|---|---|
| Mốc test 585 test, 577 PASS / 8 SKIP / 0 FAIL | **khớp** | Đo lại đầu gói trong `~/.venv_dacn` |
| 19 file `hanoi_tb729_page0NN.txt` đều 0 byte; `hanoi_tb729_pages.json` có `text` rỗng | **khớp** (19/19 file 0 byte, 19/19 trang `text` = "") | |
| Không có tesseract hay thư viện OCR | **khớp** | Không có `tesseract` trên PATH, không có `pytesseract` |
| 14 mẫu pilot TB729 `AI_VISUAL_TRANSCRIPTION`, `HUMAN_REVIEW_REQUIRED` | **khớp** | 7 dòng bảng × (phần mới `a` + phần cũ `b`), tất cả ở trang 2, dòng 1–7 |
| TB729 có khối "(địa chỉ cũ: …)" kèm quận/huyện | **khớp** | 198/199 dòng có cụm "địa chỉ cũ" tường minh; xem §2 |
| Hà Nội có 126 mã phường mới trong `edges.csv` | **khớp** (126 mã, 126 tên khác nhau: 51 phường, 75 xã) | |
| Trang 1 là công văn, các trang sau là phụ lục bảng | **khớp** | Trang 1 không có hàng bảng; bảng ở trang 2–19 (số trang in 1–18) |

Một điểm không làm được đúng chữ của prompt: "hash ảnh khớp fetch_manifest". `fetch_manifest_additional.json` chỉ ghi SHA-256 của **PDF** (khớp: `664cf37a…97d1`, cũng khớp `evidence_sha256` của decision log); ảnh PNG là sản phẩm render (`inspect_pdfs.py`, scale 1,5) nên không có hash trong manifest. Script ghi hash 19 ảnh vào `transcription_manifest.json` và mỗi dòng `candidates.csv`, và đối chiếu hash ảnh trang 2 với locator của 14 mẫu pilot (khớp).

## 2. Bảng đếm

| Đại lượng | Số |
|---|---|
| Đơn vị tham chiếu (Hà Nội, `edges.csv`) | 126 |
| Đơn vị có ít nhất một dòng | **126** (thiếu 0, trùng STT 0, ngoài danh sách 0) |
| Dòng địa chỉ (`candidates.csv`) | **199** |
| Theo legibility: CLEAR / PARTIAL / ILLEGIBLE | **199 / 0 / 0** |
| Có địa chỉ cũ tường minh (`has_old_address`) | **198** (`SPLIT` 192, `SPLIT_UNCLOSED` 6) |
| Ngoặc đơn không có cụm "địa chỉ cũ" (không tách) | 1 (`tb729_p12_r03`) |
| Địa chỉ cũ có quận/huyện/thị xã | 195 / 198; không có: `p03_r09`, `p03_r10` (không ghi quận), `p18_r04` (ghi tên huyện không có chữ "huyện") |
| Địa chỉ cũ có tên tỉnh/thành | 2 (`p14_r02`, `p14_r03`); địa chỉ mới: 0/199 |
| Đơn vị có nhiều trụ sở (`multi_location`) | 73 đơn vị / 146 dòng (đều 2 dòng: trụ sở Đảng ủy và trụ sở UBND) |
| Dòng nối trang (ô STT và tên đơn vị trống) | 1 (`tb729_p04_r01`, nối đơn vị STT 15 từ trang 3) |
| Phần địa chỉ mới không ghi phường/xã của đơn vị (`new_part_names_unit` = False) | 3 (`p02_r09`, `p04_r03`, `p18_r10`) |
| Khớp tên với `edges.csv`: EXACT / TONE_VARIANT / NOT_FOUND | 198 / 1 (`p10_r03`, cột 1 viết "oà") / 0 |
| Trùng mẫu pilot | 7 dòng (`p02_r01`…`p02_r07`) = 14 mẫu; nguyên khối 14/14, phần cắt 14/14, offset pilot 14/14 nhất quán |
| Cặp trụ sở mỗi đơn vị | 53 đơn vị một trụ sở "Đảng ủy – UBND" + 73 đơn vị đủ cặp Đảng ủy/UBND = 126; 0 đơn vị thiếu một nửa |
| Phần cũ so với phía cũ `edges.csv` (`old_gazetteer_check`) | MATCH 188, DISTRICT_MISMATCH 2, WARD_NOT_FOUND 2, NOT_PARSED 6, NO_OLD_ADDRESS 1 (xem §5) |
| Dòng có ghi chú người chép | 31 |
| Thiếu so với 126 | 0 |

Số dòng theo trang (2→19): 9, 12, 12, 11, 12, 12, 13, 11, 12, 11, 11, 11, 12, 12, 12, 11, 11, 4.

**Địa chỉ trùng giữa các dòng (cho G2-4 nhóm site):** `p02_r01` và `p02_r09` cùng một địa điểm (phần mới của `r09` không ghi phường; phần cũ chỉ khác chữ hoa đầu); `p04_r02` và `p04_r03` có cùng phần địa chỉ cũ (cùng một khối số nhà cũ; phần mới ghi hai số nhà khác nhau). Đây là quan sát, script không gộp.

## 3. Cách chép và quy tắc

- **Chép:** đọc từng ảnh trang (công cụ đọc ảnh), và cắt phóng 1,5× cột địa chỉ để đọc lại từng nửa trang. Mỗi dòng bảng (một ô "Địa chỉ") là một dòng ứng viên; các dòng chữ trong ô được nối bằng **một khoảng trắng**, NFC, **không sửa chính tả**: giữ chữ hoa/thường lạ ("Xã" viết hoa giữa câu ở `p14_r10`, `p14_r11`; tên phố viết thường chữ đầu ở `p03_r10`), dấu thanh kiểu cũ/mới đúng như ảnh (oà/òa, uỵ/ụy — có dòng dùng cả hai, ví dụ `p11_r05`, `p18_r06`), khoảng trắng lạ (sau gạch nối ở `p06_r08`, trước dấu phẩy ở `p19_r03`), dấu chấm cuối và ngoặc thiếu. Ghi chú từng trường hợp nằm ở cột `transcriber_note`.
- Cột 1 (tên đơn vị) chép nguyên văn vào `unit_col`; dòng nối trang để trống và được điền tiếp ở `unit_resolved` (cờ `stt_cell_empty`). Loại đơn vị (phường/xã) lấy từ cột "Trụ sở". Cột "Trụ sở" chép vào `office_label` (tên cơ quan, không phải địa chỉ).
- **Tách mới/cũ:** chỉ khi có cụm `(địa chỉ cũ:` tường minh, cắt theo vị trí, không viết lại. Thiếu `)` đóng ở cuối → `SPLIT_UNCLOSED` (6 dòng: `p11_r02`, `p13_r08`, `p16_r04`, `p16_r10`, `p18_r04`, `p18_r06`), phần cũ giữ nguyên đuôi nguồn (kể cả dấu chấm). Ngoặc không có cụm "địa chỉ cũ" → `NO_MARKER_PAREN`, không tách, `has_old_address` = False (dòng `p12_r03`: nội dung trong ngoặc có dạng địa chỉ hệ cũ nhưng nguồn không ghi rõ — để người gán quyết định).
- **Cặp trụ sở (thêm sau review, N3):** mỗi đơn vị phải có đúng một dòng "Đảng ủy – UBND" hoặc đúng một dòng "Đảng ủy" và một dòng "UBND"; nếu không, `build` dừng mã 1. Phép kiểm này bắt được hàng bị bỏ sót kể cả khi người chép đánh số lại `row_position` liền nhau.
- **Phần cũ so với gazetteer (thêm sau review, N2):** tách "phường/xã/thị trấn X" và "quận/huyện/thị xã Y" cuối cùng trong phần cũ, so với cặp (quận/huyện cũ, phường/xã cũ) Hà Nội của `edges.csv` (gộp dấu thanh). Chỉ là cờ cho người gán; văn bản chép không bao giờ bị sửa theo gazetteer.
- **Đối chiếu tên:** `loại + cột 1` so với 126 tên Hà Nội của `edges.csv`; dấu thanh oà/òa, uỵ/ụy chỉ được gộp khi so khớp, không ghi ra. Bảng chỉ để kiểm tên, không sinh hay bổ sung địa chỉ.
- **Không có số điện thoại** trong bảng nguồn; script vẫn từ chối mọi chuỗi giống số điện thoại trong các cột văn bản.
- `bbox_normalized` là khung gần đúng của ô "Địa chỉ" (tọa độ chuẩn hóa theo kích thước ảnh, cùng cách pilot); `image_sha256` là hash ảnh trang.
- Mọi dòng: `extraction_method=AI_VISUAL_TRANSCRIPTION`, `source_text_review=HUMAN_REVIEW_REQUIRED`, `document_group=doc_hanoi_tb729`.

## 4. Kiểm chéo

- **14 mẫu pilot:** bản chép mới so với `source_review_queue.json` (pilot v2) theo trang/dòng: 14/14 trùng nguyên khối và trùng phần cắt (`a` = phần mới, `b` = phần cũ); không có khác biệt nào để báo. Bản pilot không bị sửa.
- **Đọc lại mẫu ngẫu nhiên 20 dòng (seed 42)** trên ảnh cắt theo `bbox_normalized`, phóng 1,6×: 20/20 khớp `address_block`, khung chứa đúng hàng. Mẫu: `p02_r07, p02_r08, p02_r09, p04_r02, p04_r03, p04_r06, p04_r08, p05_r03, p06_r12, p07_r02, p07_r04, p07_r07, p08_r03, p11_r05, p14_r03, p15_r03, p16_r03, p17_r01, p18_r05, p18_r06`. Đây là đọc lại của cùng một agent, **không** phải kiểm độc lập.
- Script không đọc ảnh như văn bản; mọi kiểm nội dung là bằng mắt.

## 5. Giới hạn

- **Không có kiểm độc lập**: không OCR, không text layer, không người thứ hai. Lỗi đọc có hệ thống của agent (nhất là vị trí dấu thanh oà/òa, uỵ/ụy, dấu hỏi/ngã ở ảnh 1,5×) sẽ không bị phát hiện bởi mẫu đọc lại. `HUMAN_REVIEW_REQUIRED` phải được giữ cho tới khi chủ dự án so ảnh.
- "Không có dòng PARTIAL" là đánh giá của người chép trên ảnh độ phân giải render 1,5×; không phải phép đo độ tin cậy.
- Cờ tách mới/cũ và `new_part_names_unit` là quy tắc chuỗi; không gán nhãn T1. **TB729 không chỉ có địa chỉ hệ mới**: 198 phần cũ (195 có quận/huyện/thị xã) có thể thành mẫu `cu`, khác với ghi chú A3 §3 điểm 2 (như "Đính chính" của 17e đã nêu).
- 146/199 dòng là cặp trụ sở của cùng đơn vị, và mỗi dòng có cả phần mới lẫn phần cũ của cùng một địa điểm: 199 dòng không tương đương 199 mẫu độc lập; nhóm site do G2-4 làm.
- **Bốn dòng nguồn tự mâu thuẫn với gazetteer** (reviewer đã đọc ảnh: chép đúng nguồn, lệch là của văn bản nguồn; không sửa): `p02_r02`, `p05_r10` — phần cũ ghi phường cũ thuộc một quận khác với quận mà `edges.csv` xếp phường đó (`DISTRICT_MISMATCH`); `p04_r05`, `p04_r09` — tên phường cũ viết có gạch nối giữa hai thành phần, `edges.csv` viết không gạch (`WARD_NOT_FOUND`). Nếu các phần cũ này thành mẫu `cu`, khóa (quận, phường) cũ không tra được trong gazetteer: người gán/G2-4 nên gắn cờ ca khó, không "sửa" theo gazetteer.
- `NOT_PARSED` 6 dòng là do nguồn không ghi đủ cấp hoặc viết tắt, không phải mâu thuẫn: `p03_r09`, `p03_r10` (không ghi quận), `p06_r03`, `p07_r03` (không ghi phường), `p11_r01` (viết tắt "TT" cho thị trấn), `p18_r04` (tên huyện không có chữ "huyện").
- Không so với corpus Sprint 3, không kiểm gần-trùng (G2-4).

## 6. Kiểm thử

`tests/test_tb729_transcription.py`: 31 test PASS — hàm thuần (tách theo cụm "địa chỉ cũ" đủ bốn trạng thái, gộp dấu thanh chỉ khi so khớp, nhận dạng số điện thoại không bắt nhầm số nhà, loại đơn vị từ cột Trụ sở, năm trạng thái `old_gazetteer_check` kể cả "thị xã" không bị đọc thành "xã", cặp trụ sở), dựng trên bố cục tổng hợp 3 trang/3 đơn vị (dòng nối trang, `TONE_VARIANT`, `PARTIAL` với `[?]`, bbox, hash ảnh, khác biệt pilot được báo không sửa, từ chối ghi đè, chạy hai lần giống từng byte, chế độ `check` phát hiện sửa `candidates.csv` và ảnh đổi), kiểm hợp lệ (bỏ một trụ sở rồi đánh số lại vẫn bị chặn, PARTIAL thiếu `[?]`, trang/dòng sai, số điện thoại, khoảng trắng đôi, đơn vị thiếu/ngoài danh sách, hash PDF lệch, thiếu cột), và 2 test dữ liệu thật (tự bỏ qua khi thư mục `data/interim` không có). Dữ liệu trong test là tổng hợp ("Tỉnh Mẫu", "phường Mẫu Một", số nhà "Số 1-3", "Số 9/999", số điện thoại `028.0000.0001`); sau review đã bỏ các mảnh số nhà/tên đường trùng nguồn (N1); test dữ liệu thật không chứa địa chỉ.
Toàn bộ bộ test sau sửa theo review (19/10): 630 test, 622 PASS / 8 SKIP / 0 FAIL (mốc ban đầu đo lại 18/10: 585 test, 577 PASS / 8 SKIP / 0 FAIL). Số tăng gồm 31 test của gói này và 14 test của phiên G2-5a chạy song song.
