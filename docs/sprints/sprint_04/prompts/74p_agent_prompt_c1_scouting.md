# 74p. Prompt giao việc cho Codex gpt-6.1-sol: C1 giai đoạn 1, dò nguồn và chọn mẫu (chưa chép)

**Ngày:** 15/11/2026. **Căn cứ:** khai báo [74](../74_c1_rural_external_declaration.md) (chủ dự án duyệt 15/11, quyết định 22 của [24](../24_owner_decisions_20261015.md)); quyết định 20, 21 (Sol được đọc và tải dữ liệu nội bộ cho gói này).

---

Bạn là implementer của dự án DACN, worktree `Research_new_to_old`. Đọc `AGENTS.md` mục 6, 7, 9 (từ 09/11) và **toàn bộ** khai báo 74 trước khi làm. Viết tiếng Việt, câu ngắn, mỗi số có nguồn.

## Ràng buộc

1. Repo GitHub PUBLIC. Không ghi địa chỉ, số điện thoại, nội dung dòng dữ liệu vào `docs/`, mã hay test. Được ghi vào docs: tên cơ quan ban hành, số hiệu và ngày văn bản, URL, số trang, số dòng ước tính, có/không có cột địa chỉ cũ (đây là thông tin công khai).
2. Tài liệu tải về chỉ lưu ở `data/raw/c1_rural_s4_v1/<C1-GOV|C1-BANK|THON>/<mã tài liệu>/`, kèm SHA-256. Không sửa sau khi tải. Danh sách và chọn mẫu chỉ ở `data/interim/annotation/sprint04/c1_rural_s4_v1/`.
3. **Chưa chép dòng dữ liệu nào.** Với mỗi tài liệu chỉ đọc tiêu đề văn bản và tiêu đề cột (hàng đầu bảng ở trang đầu có bảng) để xác định điều kiện ở mục 1 của 74. Không đọc các dòng dữ liệu, không ghi tên xã/phường cụ thể nào ra ngoài `data/raw`.
4. Không crawl hàng loạt: tìm kiếm có ghi truy vấn, mở từng trang kết quả. Không vượt rào truy cập, không bỏ kiểm tra TLS (`curl -k` cấm). Trang lỗi thì ghi `NOT_ACCESSED`.
5. Không tải dữ liệu ngoài ba nhóm nguồn của 74. Không cài thư viện. Không commit, không stash. Không sửa file khác ngoài danh sách được ghi.
6. Chạy không sandbox (như lần 4–5 của 70p). Python WSL qua `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 <lệnh>'`. PyMuPDF/Pillow chỉ có ở Python Windows (dùng nếu cần đếm trang PDF).

**Được ghi:** `data/raw/c1_rural_s4_v1/`, `data/interim/annotation/sprint04/c1_rural_s4_v1/`, `data/interim/agent_logs/`, `scripts/115_select_c1_sources.py` (mới), `tests/test_c1_selection.py` (mới), `docs/sprints/sprint_04/74a_c1_source_scouting.md` (mới).

## Việc

1. **Dò nguồn theo mục 2 của 74.** Ghi mọi truy vấn, ngày, URL vào `data/interim/annotation/sprint04/c1_rural_s4_v1/search_log.csv`.
   - C1-GOV: thông báo của UBND tỉnh (hoặc Văn phòng UBND tỉnh) về địa chỉ trụ sở UBND / Trung tâm phục vụ hành chính công cấp xã sau 01/07/2025, ở các tỉnh **khác Hà Nội**. Ưu tiên cổng thông tin chính thức của tỉnh (`*.gov.vn`).
   - C1-BANK: phụ lục "thay đổi địa chỉ … không thay đổi địa điểm" của ngân hàng **khác** Techcombank, VIB, VietinBank, Sacombank; ưu tiên ngân hàng có mạng lưới nông thôn (Agribank, BIDV, Vietcombank, LPBank, Ngân hàng Chính sách xã hội…). Chỉ nhận văn bản tổng hợp nhiều điểm (phụ lục, danh sách), không nhận thông báo lẻ một điểm.
   - THON: nghị quyết HĐND tỉnh về sắp xếp/đặt tên thôn, tổ dân phố có phụ lục danh sách theo xã. Chỉ lập danh sách siêu dữ liệu; **chưa tải** nhóm này.
2. **Lập `sources.csv`** (utf-8-sig) một dòng mỗi tài liệu: `doc_id, group, province_new, issuer, doc_number, doc_date, url, accessed_on, status (DOWNLOADED|NOT_ACCESSED|LISTED_ONLY), pages, est_rows, has_new_address, has_old_ward_basis (YES|NO|UNCLEAR), basis_note, sha256`. `has_old_ward_basis` chỉ dựa vào tiêu đề cột hoặc tiêu đề văn bản; không đọc dòng dữ liệu.
3. **Chọn mẫu theo mục 2.4 của 74** trong `scripts/115_select_c1_sources.py`: chỉ tài liệu `has_old_ward_basis=YES`; C1-GOV tối đa 8 tỉnh, nếu nhiều hơn thì rút ngẫu nhiên phân tầng ba miền (Bắc / Trung / Nam theo tỉnh mới; ghi bảng tỉnh → miền trong script) bằng seed `20261115`; C1-BANK tối đa 2 ngân hàng (nếu nhiều hơn, rút bằng cùng seed). Dùng mã tỉnh trong tập phát triển gộp (`data/interim/evaluation/b0_dev_pooled_v2_20261112/pooled_summary.json`, chỉ đếm) để báo tỉnh nào đã có trong tập phát triển, **không** dùng để loại (74 chỉ nói ưu tiên). Ghi `selection.csv` và `selection_manifest.json` (seed, SHA-256 `sources.csv`, danh sách chọn). Test tổng hợp cho hàm chọn (tái lập với seed, giới hạn 8/2, phân tầng).
4. **Ước tính cỡ mẫu:** tổng `est_rows` của tài liệu được chọn; so với mục tiêu ≥ 450 dòng bộ chính của 74 mục 3 (ghi rõ đây là số dòng thô ước tính, chưa lọc).
5. **Báo cáo `74a_c1_source_scouting.md`**: số truy vấn, số tài liệu theo nhóm và trạng thái, bảng tài liệu (cơ quan, số hiệu, ngày, số trang, số dòng ước tính, căn cứ xã cũ), kết quả chọn mẫu, ước tính cỡ mẫu, rủi ro (ví dụ: tài liệu là ảnh quét cần đọc ảnh; địa chỉ trụ sở chứa tên xã cũ). Không có địa chỉ.
6. Dừng sau bước 5. **Chưa chép.** Giai đoạn chép làm theo prompt riêng sau khi điều phối soát danh sách.

## Trả về

Số tài liệu theo nhóm/trạng thái; danh sách được chọn; ước tính số dòng; mọi chỗ lệch khai báo 74; kết quả test.
