# A4: khai báo phân tầng T1 trước khi đo

Ngày 22/11/2026. Đây là phân tích mô tả, không có tiêu chí đạt/trượt. Không sửa nhãn, split, prediction; không huấn luyện, chọn hệ hay điều chỉnh luật trên test.

Thẻ được gán cho mọi văn bản, không đọc nhãn hoặc span gold. Cắt theo dấu phẩy, chấm phẩy và xuống dòng. Tra chính xác tên và alias đã kiểm toán trong gazetteer hai thời điểm `s3_v4_nso_dual_snapshot_release2`, theo loại đơn vị khi có tiền tố; bỏ số trần. Chỉ xét ba đoạn cuối theo thứ tự hành chính thông thường. Đoạn cuối tra tỉnh; đoạn kế tra phường hoặc huyện; đoạn thứ ba tra phường. Không dùng độ tương đồng hay prediction để gán thẻ.

- `DISTINGUISHABLE`: có ít nhất một đoạn chỉ có ứng viên hệ cũ và ít nhất một đoạn khác chỉ có ứng viên hệ mới. Đây là bằng chứng theo tên trong gazetteer, không xác nhận quan hệ địa lý giữa chúng.
- `INDISTINGUISHABLE`: không thuộc tầng trên và có đủ chuỗi phường–huyện–tỉnh cũ hoặc phường–tỉnh mới ở các đoạn cuối; các ứng viên cùng hệ có quan hệ cha khớp. Đây là bằng chứng cho một cách đọc một hệ, không chứng minh ý định người viết.
- `UNRESOLVED`: các trường hợp còn lại, kể cả thiếu đoạn, không khớp hoặc chưa xác minh quan hệ. Không gọi nhóm này là không phân biệt được.

Đối với mẫu nhãn `Lai`, hai tầng đầu được báo là `LAI_DISTINGUISHABLE` và `LAI_INDISTINGUISHABLE`; tên đó chỉ được ghép sau khi đã lưu thẻ văn bản và SHA-256. Các nhãn `cu`/`moi` cũng được mô tả theo cùng thẻ. Toàn bộ ba tầng là rời nhau và phủ tập.

Tính accuracy, macro-F1, F1 `Lai` và số lỗi im lặng (dự đoán khác gold và khác `khong_ro`) theo từng tầng và gộp. Accuracy tính từ chối là sai. Macro-F1 theo quy ước WP2: không tính khi chỉ có một lớp gold; F1 `Lai` không tính khi không có gold `Lai`. Kèm ma trận đếm gold × prediction để kiểm tra; các chỉ số là dẫn xuất từ số đếm. Nguồn: prediction và gold WP2 đã đóng băng; synth_eval, data06 và test Sprint 3, test chỉ mô tả hậu nghiệm. Không chạy lại mô hình. Với từng hệ chỉ báo các tập có prediction đầy đủ. Lưu thẻ theo ID trong `data/interim/`; đầu ra công khai chỉ gồm số đếm, hash và chỉ số dẫn xuất.

Giới hạn: tên trùng, tiền tố không chuẩn, địa chỉ không có dấu phân tách, thiếu cấp hoặc gazetteer thiếu dữ liệu có thể đưa mẫu vào `UNRESOLVED`. Phân tầng không sửa tính hợp lệ của nhãn và không chứng minh nguyên nhân của lỗi mô hình.
