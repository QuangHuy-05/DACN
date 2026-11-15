# Prompt cho agent trực quan hoá (Antigravity): bảng theo dõi T2 mới → cũ

Bạn làm việc trong worktree `C:\Users\quang\orca\workspaces\DACN\Research_new_to_old` (repo DACN: chuẩn hoá, phân giải địa chỉ tiếng Việt qua cải cách hành chính 2025).

**Đọc trước:**
1. `AGENTS.md`: quy tắc dự án. Repo **PUBLIC**; không đưa địa chỉ thật vào file commit.
2. `docs/sprints/sprint_04/tracker/t2_tracker.json`: **nguồn số duy nhất** cho bảng theo dõi.
3. Muốn hiểu bối cảnh thì xem `docs/sprints/sprint_04/60_t2_new_to_old_review_research_plan.md`. Không lấy số từ báo cáo; chỉ lấy từ JSON.

## Nhiệm vụ

Viết `scripts/107_build_t2_tracker.py`. Script đọc `t2_tracker.json` và sinh **một file HTML tự chứa** tại `docs/sprints/sprint_04/tracker/index.html`, mở trực tiếp bằng trình duyệt (`file://`), không cần server.

## Ràng buộc kỹ thuật

- **Chỉ dùng thư viện chuẩn Python** (`json`, `pathlib`, `html`, `argparse`). Không cài gì thêm.
- Trong HTML **không dùng CDN hay thư viện JS ngoài**: vanilla JS + SVG/CSS, nhúng dữ liệu JSON vào thẻ `<script type="application/json">`.
- Không đọc bất kỳ file nào trong `data/` (`data/interim` có địa chỉ thật). Chỉ đọc file JSON.
- Mỗi số trên giao diện có tooltip ghi `source` (số báo cáo) và gói. Không tự tính ra số mới ngoài các phép chia hiển thị (tỷ lệ, %).
- Dùng `pathlib.Path`; mặc định đường dẫn tương đối với gốc repo; có `--out` để đổi file ra.
- Viết tiếng Việt trên giao diện; tên hàm và biến bằng tiếng Anh.
- **Test:** thêm `tests/test_t2_tracker.py`:
  - JSON hợp lệ;
  - mọi gói có `id`, `report`, `verdict`;
  - HTML sinh ra chứa đủ id các gói;
  - HTML không chứa chuỗi `data/interim`.

  Chạy `python -m unittest tests.test_t2_tracker`.

## Các phần của bảng theo dõi

1. **Dòng thời gian các gói** (WP1 → A20): mỗi gói là một thẻ có ngày, tiêu đề, `verdict` (màu theo loại), điểm yếu và nguyên nhân. Có lọc theo `kind` (method / evaluation / baseline).
2. **Bảng so sánh hệ theo tập dữ liệu:** chọn tập (DATA07 / TB729 / A15 / A19). Mỗi hệ hiện:
   - thanh ngang xếp chồng: đúng / sai / từ chối;
   - độ chính xác khi trả lời = correct / answered;
   - độ phủ;
   - nếu có `set_rows` thì thêm phần "tập chứa đáp án" và độ phủ thông tin.
3. **Biểu đồ risk–coverage:** trục x = độ phủ, trục y = tỷ lệ lỗi trong câu trả lời. Mỗi điểm là một (tập, hệ); hình dạng theo tập.
4. **Phân rã lý do thất bại:** cột 100% xếp chồng theo `failure_buckets` cho từng tập. Ghi chú rằng A15 là các nhóm từ chối không cộng đủ, và mỗi tập dùng một hệ khác nhau.
5. **Ma trận điểm yếu W1–W7:** heatmap theo `share` cho từng tập; ô trống ghi "chưa đo".
6. **Tiêu chí A19:** bốn thẻ H-A19-1..4 với giá trị, ngưỡng, PASS/FAIL/UNDERPOWERED.
7. **Kế hoạch X0–X8 và FINAL:** dạng kanban theo `status` (PROPOSED / WAITING_PERMISSION / RUNNING / DONE / NEGATIVE), nhóm theo `phase`; đánh dấu mục cần phép.
8. **Kiểm đáp án người:** tổng `gold_check` theo gói (đã kiểm / đúng).

## Phong cách

- Giao diện gọn, nền sáng, đọc được khi in. Bảng màu nhất quán: đúng = xanh lá, sai = đỏ, từ chối = xám, tập = xanh dương.
- Có ngày `updated` của JSON ở đầu trang.
- Có ghi chú cố định: "A15, TB729, A19 nay là tập phát triển; chỉ tập dự trữ là kiểm tra ngoài".

## Cập nhật về sau

Agent điều phối (Claude) sẽ sửa `t2_tracker.json` sau mỗi gói. Muốn cập nhật bảng chỉ cần chạy lại:

```bash
python scripts/107_build_t2_tracker.py
```

Đừng sửa `t2_tracker.json` trừ khi phát hiện lỗi định dạng; nếu thấy số mâu thuẫn, ghi vào báo cáo kết thúc thay vì sửa.

## Kết thúc

- Báo lại: các file đã tạo, lệnh chạy, kết quả test, ảnh chụp hoặc mô tả từng phần.
- **Không commit.**
