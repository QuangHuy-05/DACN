# 70p. Prompt giao việc cho Codex gpt-6.1-sol: gói B0 và B1 (T2 mới → cũ)

**Ngày:** 12/11/2026. **Người giao:** phiên điều phối. **Căn cứ:** kế hoạch [69](../69_t2_next_round_plan.md) mục 3–4; quyết định 20 của [24](../24_owner_decisions_20261015.md) (Sol được đọc dữ liệu nội bộ; chủ dự án duyệt B0, B1).

---

Bạn là implementer của dự án DACN, worktree hiện tại (`Research_new_to_old`, nhánh `QuangHuy-05/Research_new_to_old`). Đọc `AGENTS.md` mục 6, 7, 9 (đoạn 09/11 đến 12/11) trước khi làm. Viết báo cáo bằng tiếng Việt, câu ngắn, mỗi số có nguồn (file hoặc báo cáo).

## Môi trường

- Python dự án chạy trong WSL:
  `wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 <lệnh>'`
- `~/.venv_dacn` có numpy, pandas, shapely, osmium (đã kiểm 12/11); không có pyproj, scipy, sklearn. Phép chiếu dùng lại hàm đã có trong mã T2. Không cài thư viện.
- Dùng git của Windows nếu cần xem trạng thái. Không commit, không push, không stash.
- Lệnh dài hơn 10 phút: chạy và ghi log vào `data/interim/agent_logs/`.

## Ràng buộc (bắt buộc)

1. Repo GitHub PUBLIC. Không ghi địa chỉ thật, số nhà, tên đường cụ thể, toạ độ hay nội dung phụ lục vào mã, test, tài liệu trong `docs/` hay `data/processed/`. Địa chỉ chỉ ở `data/interim/` (gitignored). Test dùng tên tổng hợp.
2. Đa giác GADM và mọi hình học dẫn xuất chỉ ở `data/interim/`.
3. Không sửa `data/raw/`, `third_party/`, các file đã đóng băng có SHA-256 trong báo cáo 65/66 (`data/interim/annotation/sprint04/bank3_reserve_s4_v1/*`), các thư mục run trong `data/processed/evaluation/sprint04/` đã có. Không sửa script 103, 104, 108, 109, 110 (hash của chúng nằm trong manifest A24); viết script mới và import lại hàm.
4. Không chỉnh hệ, tham số hay luật sau khi thấy đáp án. B1 là cổng **không nhãn**: không đọc cột đáp án (`gold`, `gold_status`) hay file kiểm mù khi đếm.
5. Tên hàm/biến mới bằng tiếng Anh, `pathlib`, seed cố định, CSV `utf-8-sig`, thêm test khi thêm logic.
6. Gặp chỗ đặc tả không khớp với mã/dữ liệu thật: dừng phần đó, ghi rõ trong báo cáo, không tự đoán.

## B0. Gộp A24 vào tập phát triển; thước đo bổ sung

**Mục tiêu:** có dump A24 cùng định dạng với dump TB729/A15/A19 để các gói sau chọn tham số ngoài fold trên tập gộp 4 bộ.

1. Đọc `scripts/108_run_t2_a21_dev_pooled.py` (hàm `_collect`, `dump`), `scripts/109_run_t2_x6_old_polygons.py` (`_patch_108`, `POLYGONS`), `scripts/110_run_t2_a24_final_reserve.py` (cách dựng lớp v6/v4 cho tập dự trữ, bộ lọc, đáp án từ `bank3_gold_check_result.csv`).
2. Viết `scripts/111_build_t2_dev_pooled_v2.py`:
   - `--dump-a24 --polygons v6|v4`: dựng dump A24 theo đúng cấu trúc `_collect` (mỗi dòng có `dataset="a24"`, `row_id`, `cluster`, `code`, `kind`, `house`, `street`, `province`, `cands`, `lookup_reason`, `gold`, `gold_status`, `scored`, `L`, `b1`, `head`, `default_key`; thêm `geo`, `lines`, `frozen`, `buffers`). `scored` = bộ chính 875 dòng của báo cáo 66 (một dòng mỗi địa điểm, L2-TB).
   - Ghi vào `data/interim/evaluation/b0_dev_pooled_v2_20261112/{v6,v4}/dump_a24.pkl`; từ chối nếu file đã có.
   - `--check-a24`: từ dump, chạy lại 4 hệ khai báo với tham số đóng băng của A24 (đọc `frozen_outcomes_without_gold.json` và `run_manifest.json` của `t2_a24_final_reserve_20261110_v2`) và so với báo cáo 66: PRIMARY 292 / 264 / 28, tập ≥ 2 phường 181 / 175, tập 1 phường 25 / 23; REF-A18 240 / 216 / 24; REF-A21 250 / 224 / 26; SAFE 282 / 256 / 26. **Phải trùng hoàn toàn**; lệch thì dừng, ghi chênh lệch theo dòng (chỉ `row_id`).
   - `--pooled-summary`: đếm tập gộp TB729 + A15 + A19 (dump v6 hiện có ở `data/interim/evaluation/a23_x6b_v6_20261110/`) + A24: số dòng bộ chính, số cụm (mã phường mới) riêng từng bộ và sau khi gộp, số cụm trùng giữa các bộ.
3. **Thước đo bổ sung** (hàm thuần trong `src/evaluation/t2_extra_metrics.py`, có test tổng hợp):
   - `ambiguity_removed(cands, answer)`: `g = log2(|C|/|S|)`; đơn |S| = 1; tập |S| = cỡ tập; từ chối g = 0; câu sai g = 0 và đếm riêng. Trả trung bình `g` và trung bình `g / log2|C|` (bỏ dòng |C| = 1).
   - `value_added_vs_default(rows)`: trên các dòng hệ trả lời đơn, bảng 2×2 (hệ đúng/sai × DEFAULT-MAIN đúng/sai).
   - `stratified(rows, key)`: số đếm và độ phủ thông tin theo tầng có đường / không đường (`kind`) và theo tỉnh.
   - Áp ba thước đo cho PRIMARY trên A24 và trên tập gộp (chỉ mô tả).
4. **Báo cáo:** `docs/sprints/sprint_04/70_b0_dev_pooled_v2.md`: lệnh đã chạy, kết quả kiểm tái lập, bảng số tập gộp, ba thước đo, SHA-256 các dump mới. Chỉ số đếm và mã phường.

## B1. Cổng đếm mốc ngõ/hẻm và số nhà dạng xuyệt (không nhãn)

**Mục tiêu:** biết có đủ dòng để thử luật "kẹp giữa" (kế hoạch 69, N2) hay không, trước khi viết luật.

1. **Đọc toàn văn Điều 7 Thông tư 08/2024/TT-BXD** (hoặc văn bản hợp nhất 05/VBHN-BXD) từ một trang văn bản pháp luật (thuvienphapluat.vn, moc.gov.vn hoặc luatvietnam.vn). Chỉ đọc một hai trang, không crawl. Ghi vào báo cáo: quy định đặt tên/đánh số ngõ theo số nhà mặt đường (trích ngắn, có URL và ngày truy cập). Nếu không truy cập được web, ghi `NOT_ACCESSED` và làm tiếp phần đếm.
2. Viết `scripts/112_gate_t2_lane_anchors.py` (không đọc đáp án):
   - **Dòng xét:** trên tập gộp 4 bộ (dump v6 của TB729/A15/A19 + dump A24 của B0), các dòng **có tên đường** mà PRIMARY (tham số đóng băng A24) trả **tập** hoặc **từ chối** (không trả đơn).
   - **Số truy vấn:** số nhà nguyên đầu (`house`), hoặc với địa chỉ ngõ (`kind == KIND_LANE`, hiện `house` rỗng) thì lấy số ngõ N từ `head`; với số nhà dạng `N/k` hoặc `N/k/j` thì lấy N. Đếm riêng ba nguồn số này.
   - **Mốc trên cùng đường, trong đa giác phường mới (dải 50 m):**
     (a) way OSM `highway=*` có hiệu lực tại 30/06/2025, tên dạng "Ngõ|Ngách|Hẻm|Kiệt M <tên đường truy vấn>" (so khoá tên đường bằng `street_key` hiện có), mốc = số M tại điểm giao/điểm gần nhất của way với đường chính;
     (b) điểm có `addr:housenumber` trên đường đó (chỉ mục hiện có).
     Nguồn: OSM full-history `data/raw/osm/vietnam-internal.osh.pbf` (chỉ đọc) hoặc catalog/hình học đường đã trích trong `data/interim/osm/`; ghi rõ dùng nguồn nào.
   - **Đếm (mỗi bộ và gộp):** số dòng xét; số dòng có số truy vấn; số dòng có ≥ 1 mốc mỗi phía **cùng chẵn/lẻ** với số truy vấn, tách theo mốc (a), (b), (a)+(b); trong đó số dòng mà hai mốc kẹp gần nhất rơi cùng một đa giác phường cũ v6 (vẫn không nhãn). Thêm phân bố khoảng cách số giữa hai mốc kẹp.
   - **Luật dừng (khai báo trước):** nếu số dòng có mốc kẹp cùng chẵn/lẻ (a)+(b) **< 40** trên tập gộp thì kết luận `GATE_FAIL`, không làm B3.
   - Đầu ra: `data/interim/evaluation/b1_lane_anchor_gate_20261112/` (bảng theo `row_id`, chỉ số đếm và mã) và `counts.json`.
3. Test `tests/test_t2_b0_b1.py`: tách số ngõ/xuyệt trên chuỗi tổng hợp ("Ngõ 12 Phố Tổng Hợp", "34/5/6 Đường Mẫu"), nhận dạng tên way ngõ, logic kẹp giữa cùng chẵn/lẻ, hàm thước đo của B0.
4. **Báo cáo:** `docs/sprints/sprint_04/71_b1_lane_anchor_gate.md`: căn cứ pháp lý (mục 1), định nghĩa, bảng đếm, kết luận `GATE_PASS`/`GATE_FAIL` theo luật dừng. Không địa chỉ.

## Kiểm tra trước khi báo xong

- `python -m unittest tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve tests.test_t2_a21_dev tests.test_t2_x6_polygons -v` PASS.
- `git status` (Windows) không có file mới ngoài: `scripts/111_*.py`, `scripts/112_*.py`, `src/evaluation/t2_extra_metrics.py`, `tests/test_t2_b0_b1.py`, `docs/sprints/sprint_04/70_*.md`, `71_*.md`; còn lại chỉ trong `data/interim/`.
- Tìm trong các file mới: không có tên đường, số nhà hay toạ độ thật.
- Không sửa tracker, README, AGENTS (điều phối làm sau khi review).

## Báo lại (cuối phiên)

Liệt kê: file đã tạo/sửa; lệnh đã chạy và thời gian; kết quả kiểm tái lập B0 (trùng/lệch); bảng đếm B1 và kết luận cổng; mọi chỗ lệch đặc tả; test đã chạy và kết quả.

---

## Lần chạy 2 (12/11/2026)

**Bối cảnh:** lần 1 chạy Codex trên Windows; sandbox chặn WSL (`E_ACCESSDENIED`) nên không chạy được Python. Lần 1 để lại: `scripts/112_gate_t2_lane_anchors.py`, `src/evaluation/t2_extra_metrics.py`, `tests/test_t2_b0_b1.py`, báo cáo trạng thái `70_b0_dev_pooled_v2.md`, `71_b1_lane_anchor_gate.md` (ghi `NOT_RUN`). Script 111 chưa có.

**Lần này Codex chạy ngay trong WSL** (Ubuntu), thư mục làm việc là worktree qua `/mnt/c/...`. Chạy Python trực tiếp:
`source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 python -m ...` (không cần `wsl.exe`). Không dùng git của WSL để xem trạng thái (báo sửa giả do ký tự xuống dòng); nếu cần, dùng `git.exe status --short` hoặc bỏ qua.

**Việc:** rà lại các file lần 1, sửa nếu cần, rồi làm trọn B0 và B1 như mục trên (gồm script 111, kiểm tái lập A24, cổng B1). Viết lại báo cáo 70 và 71 bằng kết quả thật; xoá nội dung `NOT_RUN` khi đã có số.

## Lần chạy 3 (12/11/2026)

**Bối cảnh:** lần 2 dựng xong lớp và so khớp câu trả lời không nhãn với bản đóng băng (674,6 giây), nhưng dừng khi ghi dump: `data/interim` là symlink sang `/mnt/d/DACN/data/interim`, nằm ngoài vùng ghi của sandbox. Lần này `/mnt/d/DACN/data/interim` đã được thêm vào vùng ghi (`--add-dir`).

**Việc:** chạy lại B0 từ bước ghi dump (`--dump-a24 --polygons v6` và `v4`), rồi `--check-a24`, `--pooled-summary`, ba thước đo; sau đó B1 (cổng đếm). Không sửa logic đã viết ở lần 2 trừ khi gặp lỗi; ghi rõ mọi sửa. Trang pháp lý: nếu vẫn lỗi TLS thì giữ `NOT_ACCESSED`, không dùng `curl -k`. Không dùng git trong WSL.

## Lần chạy 4 (15/11/2026)

**Bối cảnh:** lần 3 vẫn lỗi `Read-only file system` khi ghi `data/interim` dù đã `--add-dir`. Theo quyết định 21 của [24](../24_owner_decisions_20261015.md), lần này Codex chạy trên Windows **không sandbox** (`-s danger-full-access`). Giới hạn ghi là luật, không phải sandbox: chỉ ghi vào các đường dẫn liệt kê dưới đây.

**Cách chạy Python:** Codex chạy trên Windows, gọi WSL cho mọi lệnh Python:
`wsl.exe -e bash -lc 'cd "$(wslpath "C:\Users\quang\orca\workspaces\DACN\Research_new_to_old")" && source ~/.venv_dacn/bin/activate && PYTHONIOENCODING=utf-8 <lệnh>'`
Bước đầu tiên: `touch data/interim/agent_logs/.write_probe_20261115` qua lệnh trên rồi xoá; nếu vẫn chỉ đọc thì dừng và báo. Lệnh dài: ghi log vào `data/interim/agent_logs/b0_b1_run4_*.log`. Không dùng git của WSL; không commit, không stash.

**Được ghi:** `data/interim/evaluation/b0_dev_pooled_v2_20261112/`, `data/interim/evaluation/b1_lane_anchor_gate_20261112/`, `data/interim/evaluation/a24_diag_20261115/`, `data/interim/agent_logs/`, `scripts/111_*.py`, `scripts/112_*.py`, `scripts/113_diagnose_t2_a24.py` (mới), `src/evaluation/t2_extra_metrics.py`, `tests/test_t2_b0_b1.py`, `docs/sprints/sprint_04/70_*.md`, `71_*.md`, `72_a24_row_diagnosis.md` (mới). Không ghi nơi khác.

**Việc, theo thứ tự:**
1. B0 như lần 3: `--dump-a24 --polygons v6`, `--dump-a24 --polygons v4`, `--check-a24` (phải trùng hoàn toàn báo cáo 66; lệch thì dừng, ghi `row_id` lệch), `--pooled-summary`, ba thước đo. Viết lại báo cáo 70 bằng số thật, kèm SHA-256 các dump.
2. B1 như mục B1 ở trên (cổng không nhãn, luật dừng < 40 dòng). Pháp lý: lỗi TLS thì giữ `NOT_ACCESSED`, không `curl -k`. Viết lại báo cáo 71.
3. **Mới: chẩn đoán theo dòng trên A24** (chỉ sau khi `--check-a24` trùng). Viết `scripts/113_diagnose_t2_a24.py` đọc dump A24 v6, hệ PRIMARY, bộ chính 875 dòng. Mỗi dòng xếp vào đúng một nhóm theo thứ tự: đơn đúng / đơn sai (theo lớp STREET, B1-BLOCK, PLACE); tập ≥ 2 phường (chứa / không chứa đáp án); tập 1 phường; và với dòng không có thông tin: không có tên đường (chia nhỏ bằng `head_type` của `scripts/106_diagnose_t2_new_to_old.py`: thôn/ấp, toà nhà, khu đô thị/KCN, lô, khác), thiếu đa giác phường cũ, đường không có hình học hoặc không nằm trong phường mới, đường chạm ≥ 4 phường, phường mới thiếu đa giác, khác. Dùng lại tên nhóm của báo cáo 60 mục 2.1 để so được. Thêm: tách theo tỉnh có ≥ 30 dòng và theo nguồn (VietinBank/Sacombank); với nhóm không có tên đường, đếm số dòng có tên thôn/ấp đọc được và số dòng mà tên đó **xuất hiện ở một dòng khác của tập phát triển gộp có đáp án** (cùng tỉnh, khác dòng) — đây là cổng đếm cho hướng "cặp đã kiểm làm điểm neo". Đầu ra: `data/interim/evaluation/a24_diag_20261115/rows.csv` (chỉ `row_id`, mã, nhóm) và `counts.json`; báo cáo `docs/sprints/sprint_04/72_a24_row_diagnosis.md` chỉ số đếm. Đây là chẩn đoán hậu nghiệm trên tập đã dùng; không đổi kết luận của báo cáo 66.
4. Test: `python -m unittest tests.test_t2_b0_b1 tests.test_t2_a24_final_reserve tests.test_t2_a21_dev tests.test_t2_x6_polygons -v` PASS; thêm test tổng hợp cho hàm xếp nhóm của script 113.

**Trả về:** file đã tạo/sửa; lệnh và thời gian; kết quả `--check-a24`; bảng tập gộp; bảng đếm B1 và kết luận cổng; bảng nhóm của A24; mọi chỗ lệch đặc tả; kết quả test.

## Lần chạy 5 (15/11/2026): sửa theo review

**Bối cảnh:** reviewer Opus 5.5 medium soát lần chạy 4: B0, B1, 72 đều `PASS_WITH_NOTES`; mục 4 của báo cáo 72 phải sửa. Không đổi hệ, tham số, ngưỡng cổng đã chạy. Chạy không sandbox như lần 4, cùng danh sách đường dẫn được ghi (thêm `data/interim/evaluation/n10a_gate_20261115/`). Không commit.

**Việc:**
1. **Báo cáo 72 mục 4 (cao):** bỏ câu "không có ngưỡng". Dẫn ngưỡng của kế hoạch 69 Phụ lục A: N10b dừng nếu < 30 dòng, đếm trên **tập gộp 4 bộ**. Sửa khoá so khớp trong `scripts/113_diagnose_t2_a24.py`: khoá = (từ chỉ loại đã chuẩn hoá, tên); không cho "Khu phố 1" khớp "Ấp 1". Báo bảng: A24 và tập gộp × {khoá cũ cùng tỉnh; khoá (loại, tên) cùng tỉnh; bỏ tên chỉ là số; cùng mã phường mới; cùng mã phường mới và bỏ tên số}. Kết luận theo ngưỡng 30 với khoá (loại, tên) cùng tỉnh (reviewer đếm sơ bộ: mọi khoá hợp lý < 30, tức `GATE_FAIL`; tự đếm lại, không chép số). Sửa câu "Giữ tên số…" cho khớp hàm. Thêm test tổng hợp cho khoá mới.
2. **Báo cáo 71 (mô tả, không đổi kết luận):** thêm bảng trần cho B3: số dòng kẹp cùng đa giác cũ (97), lọc khoảng cách số ≤ 100 và ≤ 50, số cụm. Ghi rõ "cùng đa giác cũ" chỉ xét hai điểm mốc, không xét đoạn đường giữa. Đếm số mốc (a) là "Ngách" và phân bố khoảng cách từ điểm mốc tới đường chính (≤ 10, 10–30, 30–100, > 100 m). Không sửa luật cổng trong script 112; nếu cần, thêm cờ/hàm mô tả riêng.
3. **Báo cáo 72:** chạy hàm xếp nhóm của script 113 với PRIMARY (tham số A24 đóng băng) trên A19 (dump v6 ở `data/interim/evaluation/a23_x6b_v6_20261110/`) để có bảng A19 cùng định nghĩa với A24; thêm bảng ánh xạ nhóm sang báo cáo 60 mục 2.1. Nếu PRIMARY không giải được trên dump A19 bằng tham số đóng băng mà không chọn lại, dừng phần này và ghi lý do.
4. **Bảng tỉnh (báo cáo 70, 72):** thay "mã phường đại diện" bằng mã tỉnh mới 2 chữ số hoặc tên tỉnh mới (tên tỉnh là dữ liệu hành chính công khai).
5. **Báo cáo 70 mục 7:** dẫn đúng log có dòng tổng kết (log lần 4 bị cắt). Chạy lại `python -m unittest discover -s tests` ghi log đủ; báo số test, FAIL, ERROR, SKIP và xác nhận là cùng tập lỗi môi trường (so tên test với lần 4).
6. **Cổng N10a (mới, không nhãn về phía truy vấn):** theo kế hoạch 69 Phụ lục A. Trên dòng PRIMARY trả tập hoặc từ chối mà có tên đường và số nhà, đếm số dòng có ≥ 1 điểm neo mỗi phía cùng chẵn/lẻ, lấy từ **dòng khác** của tập gộp (cùng mã phường mới, cùng `street_key`, số nhà khác), loại mọi dòng cùng địa điểm (luật `SAME_SITE` của A15, xem `src/evaluation/t2_external_bank.py`). Điểm neo mang phường cũ là đáp án của dòng neo (`gold_status=RESOLVED`); không đọc đáp án của dòng truy vấn. Báo thêm: số dòng hai neo cùng phường cũ; số cụm. Ngưỡng: dừng nếu < 30 dòng (đếm hai phía cùng chẵn/lẻ). Đầu ra `data/interim/evaluation/n10a_gate_20261115/` (chỉ `row_id`, mã, số đếm) và mục mới trong báo cáo 72. Viết trong script mới `scripts/114_gate_t2_dev_anchors.py` kèm test tổng hợp.

**Trả về:** file đã sửa; các bảng mới; kết luận N10a, N10b; kết quả test toàn repo.
