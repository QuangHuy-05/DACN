# 16. Khai báo gói B1: crosswalk topo giữa đa giác phường cũ và đa giác 3.321 xã mới (trước khi hiện thực)

**Ngày:** 22/11/2026. **Căn cứ:** quyết định 32 của [24](../sprint_04/24_owner_decisions_20261015.md) (cho tải, chỉ dùng nội bộ); kế hoạch [10](10_project_review_and_improvement_plan.md) mục 4 (B1); research [10a](10a_research_boundaries.md).

**Nguồn mới:** `data/raw/sprint05_b1_new_wards/geojson_11Mar2026.zip` (repo `ThangLeQuoc/vietnamese-provinces-database`, giấy phép MIT; dữ liệu dựng từ bản đồ sáp nhập chính thức; 3.425 mục), SHA-256 `c809677283b48cf40bd4fac82a1482c89cd57d635e8f4c8bf612698e7bd92f47`. Dữ liệu dẫn xuất chỉ ở `data/interim/`.

**Tính chất:** đánh giá trên sáu nguồn đã dùng (TB729, A15, A19, A24, C1, S3). Không chọn tham số trên kết quả; mọi ngưỡng cố định dưới đây. Kết quả là bằng chứng phát triển.

## 1. Cơ chế (cố định)

Đầu vào: đa giác phường cũ `v6` (GADM + ghép theo nghị quyết), bảng sáp nhập, đa giác xã mới.

1. **Ghép mã:** nối đa giác xã mới với mã phường mới của bảng sáp nhập theo mã đơn vị; không khớp mã thì khớp tên chuẩn hoá trong cùng tỉnh; không khớp thì bỏ (có số đếm).
2. **Cắt (clip):** đa giác của mỗi phường cũ được cắt bằng hợp đa giác các phường mới mà nó thuộc về theo bảng sáp nhập. Phần nằm ngoài bị bỏ.
3. **Gắn cờ lệch mốc:** một đa giác phường cũ khớp tên (lớp 1) mà tỷ lệ diện tích nằm trong các phường mới tương ứng < 0,5 thì coi là lệch mốc và loại (thành thiếu đa giác).
4. **Bù phần thiếu:** với một phường mới mà đúng một phường cũ thành phần thiếu đa giác (sau bước 3), đa giác của phường cũ đó = đa giác phường mới trừ hợp các thành phần còn lại, chỉ khi phần còn lại có diện tích ≥ 5% phường mới. Phường cũ bị tách sang nhiều phường mới (quan hệ M) không được bù.
5. **Hệ:** PRIMARY+S1 với đa giác `v8` (kết quả các bước 2–4) thay `v6`; mọi tham số giữ nguyên A24 (`tau = 0,15`). Không dùng luật S1b.

## 2. Cổng không nhãn

Đếm số dòng của sáu nguồn mà tập ứng viên chứa ít nhất một phường cũ có đa giác bị đổi bởi các bước 2–4 (cắt làm đổi diện tích > 1%, bị loại, hoặc được bù). Dừng nếu < 30 dòng.

## 3. Tiêu chí (so PRIMARY+S1 `v6` trên cùng dòng, gộp sáu nguồn)

| Mã | Tiêu chí |
|---|---|
| B1-C1 | Câu đơn mới (dòng trước không có câu đơn) đúng ≥ 0,90 |
| B1-C2 | Tập ≥ 2 mới chứa đáp án ≥ 0,95 |
| B1-C3 | Δ dòng có thông tin ≥ +15, trải ≥ 5 cụm |
| B1-C4 | Câu trả lời cũ bị đổi: lỗi mới sinh ≤ lỗi được sửa |

Đạt cả bốn thì `SUPPORTED_ON_DEV`, ngược lại `NEGATIVE`. Báo theo nguồn và gộp; tách tác động của bước 2, 3, 4. CI bootstrap cụm B = 10.000, seed `20261014`.

## 4. Thứ tự

Dựng `v8` kèm SHA → cổng → chạy hệ chỉ trên địa chỉ mới, đóng băng câu trả lời kèm SHA (dùng đường chạy nhanh của A3, script 122) → chấm → báo cáo `17_b1_results.md`.

## 5. Giới hạn

- Ranh giới xã mới là dữ liệu cộng đồng dựng từ bản đồ chính thức; độ chính xác hình học chưa được kiểm độc lập.
- Bù phần thiếu giả định ranh giới phường mới bằng hợp các phường cũ thành phần, sai ở nơi có điều chỉnh một phần.

## Sửa đổi

Ngày 22/11/2026: dùng các tệp `data/raw/sprint05_b1_new_wards/repo_sparse/json/geojson/<tinh>/wards/<MA5SO>_<ten>.geojson` tại commit `8b78ba5118715e1fa81769286724db79346abf52`, theo `download_log.csv`. Trường `id` của feature là mã phường mới chính thức 5 chữ số, cùng hệ mã với bảng sáp nhập; đọc mã dưới dạng chuỗi và nối theo mã. Không dùng ZIP: tên tệp trong ZIP bỏ dấu và ID thuộc máy chủ GIS. Báo số mã khớp và không khớp; không suy đoán mã từ tên tệp ZIP.

Diễn giải vận hành: lớp 1 gồm các basis `GADM_*`, `X6_CANON_*` và `X6_TYPEFREE`; các basis hợp theo nghị quyết thuộc lớp 2. Nếu thiếu đa giác của bất kỳ đích nào của một phường cũ, giữ đa giác cũ vì chưa đủ hợp đích để cắt; ghi số mã thiếu. Tỷ lệ diện tích tính trên cùng hệ tọa độ gốc của hai nguồn. Bù xét đồng thời sau bước cắt và loại, không dùng một đa giác vừa bù để bù tiếp.

Ngày 22/11/2026, trước khi chạy v8: dùng quy ước chấm S1 trong `s5_resolution_layer.development_summary`: tập một phần tử tính là câu đơn; tập mới là tập từ hai phần tử có nội dung khác v6; dòng có thông tin là câu đơn hoặc tập không rỗng. C1 và C2 không đạt nếu mẫu số bằng 0. C4 đếm lỗi câu đơn mới sinh và lỗi câu đơn được sửa trên các dòng v6 có thông tin và câu trả lời thay đổi. C3 đếm số cụm có dòng mới có thông tin; delta trừ cả dòng mất thông tin. Khoảng tin cậy dùng bootstrap theo mã xã mới, cùng mã qua các nguồn là một cụm. Tác động riêng các bước 2–4 chỉ báo khi xác định được từ dữ liệu đã đóng băng; nếu phải chạy thêm hệ trung gian thì ghi chưa tách.

Ngày 22/11/2026, sau lượt v8 bị lỗi trước khi có câu trả lời: 9.698 đa giác v8 đều hợp lệ ở hệ gốc, nhưng 293 đa giác không hợp lệ sau phép chiếu dùng trong tính hình học; v6 có 0/9.302 trường hợp. Khi chạy v8, sau phép chiếu, áp dụng `shapely.make_valid` trong bộ nhớ chỉ với kết quả không hợp lệ; từ chối nếu kết quả vẫn không hợp lệ hoặc rỗng. Không sửa tệp `old_wards.csv` hay thay ngưỡng. Đây là xử lý số học có thể ảnh hưởng kết quả hình học, không phải xác minh ranh giới. Chạy lại từ đầu và đóng băng SHA sau khi hoàn thành.
