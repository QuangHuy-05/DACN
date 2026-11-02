# 37. Hướng dẫn chi tiết các việc của chủ dự án (02/11/2026)

Chỉ chứa đường dẫn và mã mẫu, không chứa địa chỉ. Mọi thư mục `data/interim/...` là cục bộ, gitignored.

## Thứ tự nên làm

| Thứ tự | Việc | Thời gian | Ưu tiên |
|---|---|---|---|
| 1 | Trả lời 3 quyết định ngắn (mục 1) | 5 phút | Cao |
| 2 | Vòng 2 gán lặp, 30 mẫu (mục 2) | 45–60 phút | Cao, làm **trước** khi gán tiếp track |
| 3 | Gán track, tối đa khoảng 3 giờ/ngày tới 16/11 (mục 3) | khoảng 13 giờ nếu gán hết 516 mẫu | Cao |
| 4 | Duyệt nguồn và thu 30 địa chỉ `Lai` thật (mục 4) | 2–3 giờ | Cao |
| 5 | Duyệt amendment huấn luyện có nhiễu khi điều phối gửi (mục 5) | 10 phút | Cao |
| 6 | 50 mẫu nhãn hiếm (mục 6) | 3 giờ | Trung bình |
| 7 | Bản gốc phân định phường bị tách, chỉ khi gói đa giác P1 không giải quyết được (mục 7) | 3–5 giờ | Trung bình, chờ P1 |
| 8 | Việc hành chính (mục 8) | 30 phút | Thấp |

## 1. Ba quyết định trả lời ngay

**Đã trả lời 02/11/2026:** (b), `AMBIGUOUS`, không làm DP-FT-FT, giữ 161 đơn vị. Ghi ở [24](24_owner_decisions_20261015.md), quyết định 12–15.

Dán câu trả lời vào phiên điều phối (sửa nếu chọn khác):

```text
Q2 track: chọn (b).
Chính sách phường bị tách thiếu đường/số nhà: trả AMBIGUOUS.
Deepparse: không làm DP-FT-FT trong ĐACN. TB243: giữ 161 đơn vị.
```

- **Q2 (14 mẫu track "anh em" của tập gán lặp)**, review B5:
  - (a) hoãn 14 task đó tới sau vòng 2;
  - (b) giữ thứ tự, khi chấm vòng 2 thì báo riêng nhóm có tiếp xúc;
  - (c) chỉ ghi là giới hạn.

  Khuyên chọn (b), vì rẻ nhất và giữ được thứ tự. Các hạng liên quan: 5, 53, 131, 157, 158, 190, 228, 253, 264, 287, 335, 419, 423, 478. Nếu làm vòng 2 trước khi gán tiếp track thì vấn đề này nhỏ đi nhiều.
- **Phường bị tách mà chuỗi không có đường hoặc số nhà:**
  - `AMBIGUOUS` = từ chối kèm danh sách ứng viên (khuyên chọn);
  - `DEFAULT-MAIN` có cờ = đoán đích lớn nhất.
- **DP-FT-FT và TB243:** khuyên không làm DP-FT-FT, và giữ 161 đơn vị TB243 (6 xã thiếu ghi là giới hạn của nguồn).

## 2. Vòng 2 gán lặp (30 mẫu, guideline `s4-span-v2`)

Cổng 168 giờ đã mở từ 27/10/2026 11:10. Vòng 2 phải giống vòng 1 về cấu hình. **Không dùng guideline v3 và không có ô `khac_type`.**

1. **Không mở** project vòng 1 (`S4 repeat round1 20261020`), file export vòng 1 hay `round1_qa_issues.json`. Không xem lại nhãn cũ.
2. Đọc lại [30b](30b_guideline_s4_v2.md) (R1–R7) và how-to [28](28_pilot_package_and_howto.md) mục 4–5, 7.
3. Khởi động Label Studio trong WSL:

   ```bash
   cd /mnt/d/DACN && source ~/.venv_labelstudio311/bin/activate && label-studio start --host http://localhost:8080 --port 8080 --no-browser
   ```

   Mở `http://localhost:8080` trên trình duyệt Windows.
4. Tạo project mới tên `S4 repeat round2 20261027`.
5. **Labeling Setup → Code**: dán nguyên nội dung `D:\DACN\data\interim\annotation\sprint04\repeat_round2_20261027_v1\label_config.xml`, rồi Save. Kiểm có 11 nhãn, `span_system`, `address_system`, `review_flag`, `review_note`; **không** có `khac_type`.
6. **Data Import**: chọn `...\repeat_round2_20261027_v1\round2_import.json`. Kiểm có đúng 30 task, cột Predictions = 0.
7. **Settings**: không kết nối ML backend nào; tắt *Use predictions to prelabel tasks*, *Live predictions* và *Auto-annotation*.
8. Sắp task theo **ID tăng dần**, gán lần lượt `r2_01 … r2_30`.
9. Với mẫu có trong `...\repeat_round2_20261027_v1\tb729_image_check.csv`:
   - mở ảnh ở cột `image_path`, tìm đúng trang và dòng (`row_position`, `bbox_normalized`), so text với ảnh;
   - nếu text chép sai: không sửa text, vẫn gán; tích `unreadable_ocr` và ghi `review_note` bắt đầu bằng `CHEP_SAI:`.
10. Gán theo R1–R7 của v2:
    - `address_system` chỉ để trống khi quá mơ hồ, và khi đó phải tích `temporal_ambiguity` và ghi lý do;
    - span không dính khoảng trắng hay dấu chấm cuối;
    - tên có tiền tố phố, đường là `TenDuong`.
11. Submit từng mẫu. Không quay lại sửa mẫu đã Submit, trừ khi nhầm ngay lúc đó.
12. Khi đủ 30 mẫu: **Export → JSON** (không chọn JSON-MIN hay CSV). Đặt file vào `D:\DACN\data\interim\annotation\sprint04\repeat_round2_export_20261027\` và không đổi nội dung.
13. Báo phiên điều phối: "Đã export vòng 2". Điều phối sẽ đóng băng hash rồi chấm bằng `scripts/81_score_intra_annotator.py`, báo riêng nhóm 14 mẫu có tiếp xúc nếu bạn chọn (b). Sau khi chấm mới mở lỗi chi tiết của vòng 1 cho bạn xem.

## 3. Gán track (516 mẫu, guideline `s4-span-v3`)

1. Đọc [30c](30c_guideline_s4_v3.md). Khác v2 ở hai điểm:
   - R8: mỗi span `Khac` chọn thêm `khac_type`;
   - R9: đặc khu là `PhuongXa` hệ `moi`, huyện đảo cũ là `QuanHuyen` hệ `cu`.
2. Nếu chưa có project track: tạo project `S4 track 20261020`.
   - **Labeling Setup → Code**: dán `...\track_package_20261020_v1\label_config.xml`. Kiểm có ô `khac_type`.
   - **Data Import**: `...\track_package_20261020_v1\track_import.json`, kiểm 516 task, Predictions = 0.
   - Tắt mọi gợi ý mô hình như mục 2 bước 7.

   Nếu đã có project và đã gán một phần thì tiếp tục, không tạo lại.
3. Sắp theo ID tăng dần và gán **đúng thứ tự** `t001 → t516`, không nhảy cóc. Track được định nghĩa là phần đầu đã gán liên tục. Nếu phải bỏ một mẫu (không phải địa chỉ, chép sai nặng), vẫn Submit, tích cờ phù hợp và ghi `review_note`; đừng Skip.
4. Mẫu TB729 (366 mẫu, có dòng trong `...\track_package_20261020_v1\tb729_image_check.csv`): đối chiếu ảnh như mục 2 bước 9. Mẫu TB243 không có ảnh trong file này.
5. Trước mỗi Submit, tự kiểm bốn điểm:
   - mọi span `Khac` đã chọn `khac_type`;
   - không span nào dính khoảng trắng hay dấu chấm cuối;
   - tên đường không mang nhãn `PhuongXa`;
   - `address_system` đã chọn, hoặc để trống có cờ và lý do.
6. Ghi thời gian theo buổi, không cần theo mẫu: tạo `D:\DACN\data\interim\annotation\sprint04\track_export_20261020\session_log.csv` với các cột `date,start,end,break_minutes,first_id,last_id`. Ví dụ dòng: `2026-11-03,20:00,22:50,10,t001,t085`.
7. **Export giữa chừng** sau khoảng 50 mẫu đầu: Export JSON, đặt vào `track_export_20261020\` với tên có ngày, rồi báo điều phối. Mục đích là chạy QA (`khac_type`, offset, mép span) sớm để sửa thói quen trước khi gán tiếp. Bộ QA đọc `khac_type` đang được làm (việc A3 của agent). Không xóa hay sửa các bản export trước đó.
8. **Dừng** khi hết ngân sách hoặc tới hạn cứng 16/11/2026. Export JSON lần cuối vào cùng thư mục và báo điều phối ID cuối cùng đã gán.

Tốc độ tham chiếu từ pilot là 1,55 phút/mẫu (cận trên). 516 mẫu ≈ 13,3 giờ, tức khoảng 5 buổi 3 giờ nếu giữ tốc độ đó.

## 4. Địa chỉ `Lai` thật (30 mẫu, tập kiểm tra ngoài)

Mục tiêu là đo T1 trên địa chỉ do người viết. Hiện `Lai` chỉ có 5 mẫu trong test, còn mọi mẫu `Lai` tổng hợp đều do bộ sinh tạo ra.

**Bước 1. Duyệt**, dán vào phiên điều phối:

```text
Duyệt nguồn: công bố thông tin doanh nghiệp niêm yết (HOSE/HNX/Vietstock) và thông báo đổi địa chỉ chi nhánh, phòng giao dịch ngân hàng, đăng sau 01/07/2025, dùng nội bộ trường (local_research, annotation).
Xác nhận: phường/xã hệ mới đi cùng quận/huyện hệ cũ trong cùng chuỗi là Lai.
Không dùng TopCV, không dùng cổng đăng ký kinh doanh.
```

**Bước 2. Thu thập thủ công** (bạn tự duyệt web, không chạy script tải):
- Tạo `D:\DACN\data\interim\annotation\sprint04\external_lai_20261102\raw_candidates.csv`, UTF-8, cột:

  ```text
  ext_id,text,source_url,publisher,published_date,location_in_doc,note
  ```

- **Chép nguyên văn** một khối địa chỉ liền mạch, không sửa chính tả, không thêm bớt dấu phẩy.
- **Không ghép** địa chỉ ở chân trang, đầu trang với địa chỉ trong thân văn bản; mỗi dòng phải là một chuỗi có thật nguyên vẹn trong nguồn.
- **Không lọc theo cảm giác "trông giống Lai"**: lấy **mọi** khối địa chỉ trong mỗi văn bản đã mở (tối đa khoảng 5 khối mỗi văn bản), kể cả khối thuần cũ hay thuần mới. Nhãn sẽ quyết ở bước gán. Thu khoảng 60–80 khối để có khoảng 30 mẫu `Lai`.
- Không chép tên người, số điện thoại, email, mã số thuế cá nhân.
- `published_date` là ngày của văn bản; chỉ lấy văn bản từ 01/07/2025.
- Không mở file bằng Excel nếu có mã số, hoặc lưu lại đúng dạng CSV UTF-8.

**Bước 3.** Báo điều phối. Agent dựng gói Label Studio trung tính (không gợi ý, mã hiển thị `x01…`), sau đó bạn gán như mục 3 với guideline v3. Agent không gán nhãn hộ.

## 5. Amendment huấn luyện có nhiễu

Điều phối sẽ gửi bản amendment A4 cho thí nghiệm tăng độ bền T0. Nội dung dự kiến:
- huấn luyện lại PhoBERT-CRF trên tập train cộng bản đảo thứ tự, bỏ phẩy, hạ chữ;
- chọn cấu hình chỉ trên dev;
- chạy test Sprint 3 một lần, ghi hậu nghiệm;
- không sửa số cũ đã đóng băng.

Bạn đọc rồi trả lời "Duyệt A4", hoặc ghi điều muốn đổi.

## 6. 50 mẫu nhãn hiếm (H4)

Hiện test có 0 mẫu cho `ToaNha/CanHo`, `MocDinhVi`, `HuongDi`, `GhiChu`; train chỉ có 5–6 mẫu mỗi nhãn. Tập này chỉ **đo** được, không cải thiện mô hình.

1. Duyệt: dán câu "Duyệt nguồn: trang liên hệ, chỉ dẫn đường của bệnh viện công, trường đại học, trung tâm thương mại; dùng nội bộ trường."
2. Thu như mục 4 bước 2, vào `D:\DACN\data\interim\annotation\sprint04\external_rare_20261102\raw_candidates.csv`.
   - Ưu tiên chuỗi có tầng, tòa, phòng, mốc ("đối diện…", "cạnh…") và chỉ dẫn ("rẽ trái…").
   - Vẫn lấy mọi khối trong trang đã mở, không chọn lọc.
3. Báo điều phối để dựng gói rồi gán như mục 3.

## 7. Bản gốc phân định phường bị tách (chờ kết quả gói P1)

Chỉ làm nếu báo cáo 36 cho thấy đa giác OSM không giải quyết được nhóm "Tách — một phần". Báo cáo research R2 **không** dùng được: quy tắc số nhà trong đó chép từ chính 21 dòng Data 07, nguồn là trang tin. Nếu cần, bạn tìm văn bản gốc mô tả ranh giới các phường mới Ba Đình và Ngọc Hà (Hà Nội), rồi gửi URL. Điều phối sẽ kiểm mô tả có độc lập với Data 07 không, trước khi dùng.

## 8. Việc hành chính

- **Xác nhận phân công và ngày báo cáo** trên slide (`presentation_v1/`). Hai file `.tex` và `.pdf` của slide đang có thay đổi chưa commit; nếu do bạn sửa thì báo để commit riêng.
- **Push** khi muốn (hiện khoảng 34 commit chưa push):

  ```bash
  git -c credential.helper= -c "credential.helper=!gh auth git-credential" push origin sprint4_group1
  ```

- **Merge PR** QuangHuy-05/DACN#1 trên GitHub khi muốn đóng Nhóm 1.
- **Repo private:** GitHub → repo → Settings → General → Danger Zone → Change visibility. Nên làm, vì địa chỉ thật nằm trong `data/interim/`; hiện chưa commit nhưng dễ lỡ tay.
- **Hỏi GVHD** hai điều: có chấp nhận trình bày kết quả âm (H5, A1, E2, T2 loại A/C) không, và cách khai báo việc dùng công cụ AI theo quy định của trường.
- **9 alias đề xuất** (`data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1/proposed_aliases.csv`): ưu tiên thấp. Theo báo cáo 23, áp dụng alias cũng không làm E2 chạy được. Duyệt từng dòng khi có thời gian.
