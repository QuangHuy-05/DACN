# 24. Quyết định của chủ dự án ngày 15/10/2026 (phiên điều phối Nhóm 2–3)

Ghi từ tin nhắn của chủ dự án trong phiên điều phối. Không thay decision log v2 ([04](04_step1_decision_and_protocol_amendment.md)); bổ sung cho Amendment A3 ([18](18_amendment_a3_schedule_shift.md)).

| # | Quyết định | Trạng thái |
|---|---|---|
| 1 | **Phạm vi sử dụng:** đồ án chỉ dùng nội bộ trường, không phát hành, không upload công khai. Quyền `local_research` và `annotation` (đã APPROVED) là đủ; `cloud_upload` và `redistribution` không dùng, giữ `PENDING`. Muốn đưa TB243 lên Kaggle private cần quyết định riêng và decision log v3. | Xác nhận bằng chữ của chủ dự án |
| 2 | **Kết quả âm được chấp nhận** (H5, H1 không kiểm được, H4 không kết luận, E2, T2 loại A/C). Ghi là chủ dự án chấp nhận; chưa có ghi nhận GVHD xác nhận riêng. | Chủ dự án xác nhận |
| 3 | **Kiểm 298 dòng OSM "tên phường mới không nhận ra"** trước khi xin nguồn mới cho E2: CÓ. Gói G2-7a ([17c](17c_agent_prompts_batch2.md)). | Chủ dự án xác nhận |
| 4 | **Deepparse mở lại.** Upstream trả lời (GRAAL-Research/deepparse#327, bình luận của MAYAS3, collaborator, 06/10/2026): trọng số chia sẻ theo giấy phép MIT, được dùng cho đánh giá; model card đã được cập nhật. Đã kiểm trang issue công khai: issue do tài khoản QuangHuy-05 mở ngày 05/10/2026, bình luận có nội dung trên. **Chưa kiểm** model card (trang issue không hiển thị). | Bằng chứng điều kiện sử dụng đã có (AGENTS.md mục 9); chưa hiện thực |
| 5 | **VQA/E4:** chủ dự án trích lại phương án `NOT_RUN` khi trả lời; ghi `NOT_RUN`. | Hiểu từ tin nhắn; chủ dự án nên báo nếu hiểu sai |
| 6 | **G2-1 thu gọn: XONG.** Việc C (phạm vi nội bộ) xác nhận 15/10. Việc A và B xác nhận ngày 19/10/2026 bằng chữ của chủ dự án: "TB729 đúng là Thông báo 729/TB-UBND ngày 25/06/2025 có dấu; hai trang chỉ yêu cầu ghi nguồn khi phát hành lại." Giữ decision log v2; không cần v3. | Chủ dự án xác nhận |
| 7 | **Pilot bắt đầu 20/10/2026** (sớm hơn mốc 27/10 của A3; không cổng nào phụ thuộc ngày bắt đầu pilot, cổng 168 giờ của gán lặp không đổi). Gói dùng: `pilot_package_20261020_neutral_v1` (dẫn xuất từ `_v1`, mã hiển thị trung tính P01–P19 thay hậu tố a/b, review G2-3a N3; mapping trong `id_mapping.csv`, thư mục gitignored); thư mục làm việc `pilot_export_20261020/`. Điều phối chọn mã trung tính theo khuyến nghị; chủ dự án có thể dùng `_v1` nếu muốn. | Chủ dự án yêu cầu bắt đầu gán 20/10 |
| 8 | **Vòng 1 gán lặp bắt đầu 20/10/2026** theo yêu cầu của chủ dự án (sớm hơn mốc 3/11 của A3), sau khi guideline `s4-span-v1` khóa cùng ngày. Cổng giữ nguyên: vòng 2 chỉ mở khi export vòng 1 đã đóng băng (hash) và mỗi mẫu cách vòng 1 ≥ 168 giờ (sớm nhất khoảng 27/10); vòng 2 dùng mã hiển thị xáo mới. Gói: `repeat_round1_20261020_v1` (30 mẫu: 15 TB729 + 15 TB243, mã `r1_01…r1_30`, gitignored). | Chủ dự án yêu cầu |
| 9 | **Đơn vị dưới cấp xã:** chọn "Cách 2": giữ nhãn `Khac`, thêm ô `khac_type` (`duoi_cap_xa` / `khu_chuc_nang` / `khac`); không thêm nhãn thứ 12. Guideline `s4-span-v3` ([30c](30c_guideline_s4_v3.md)) cho track; vòng 2 gán lặp giữ `s4-span-v2`. **Ngân sách gán track:** khoảng 3 giờ/ngày; track gán theo thứ tự ưu tiên đã đóng băng (gói `track_package_20261020_v1`, 516 mẫu, mã `t001…t516`), dừng khi hết thời gian (hạn 16/11), track = phần đầu đã gán. | Chủ dự án xác nhận 20/10/2026 |
| 10 | **Cho phép cài thư viện Deepparse** (tin nhắn của chủ dự án ngày 03/11/2026) để chạy baseline không huấn luyện. Cài trong môi trường riêng; gói A5 ([17k](17k_agent_prompt_deepparse_zs.md)). DP-FT-FT chưa được đưa vào phạm vi. | Chủ dự án xác nhận |

## Điều mở lại do quyết định 4 (chưa làm, cần chủ dự án cho phép từng bước)

- Hiện thực Deepparse (`DP-ZS-FT` và `DP-FT-FT`, [model_matrix](../sprint_03/model_matrix.md)) cần cài thư viện Deepparse (mới), tải trọng số/embedding qua mạng và dung lượng ổ D. Dung lượng ổ D hiện 14,3 GiB; kích thước tải **chưa đo** (cần kiểm trước khi hứa). `requirements.txt` hiện không có Deepparse và AGENTS.md không cho cài mới nếu chưa có phép.
- Kết quả Deepparse trên test Sprint 3 là hậu nghiệm (test đã bị quan sát); hàng này báo riêng, không dùng để chọn gì.
