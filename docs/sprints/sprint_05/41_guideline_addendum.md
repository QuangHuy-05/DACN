# 41. Phụ lục hướng dẫn gán nhãn (bổ sung cho guideline s4-span-v3)

**Ngày:** 25/11/2026. **Căn cứ:** phân tích bất đồng người – mô hình [40](40_ann2_agreement.md); chủ dự án chốt ngày 25/11/2026. Guideline v3 ([sprint_04/30c](../sprint_04/30c_guideline_s4_v3.md)) đã khoá ngày 20/10 nên giữ nguyên; phụ lục này áp dụng cho các lượt gán **sau** ngày 25/11/2026. Nhãn đã gán (pilot, gán lặp, corpus) **không** được sửa theo phụ lục.

## Quy tắc bổ sung

1. **Chuỗi có địa chỉ chính kèm địa chỉ cũ trong ngoặc** (ví dụ "Thôn 4 – …, xã … (thôn 4, xã …, huyện …)"): gán span cho cả hai phần, mỗi span theo hệ của nó; nhãn hệ quy chiếu cấp mẫu (T1) là **Lai**.
2. **Số nhà có số cũ trong ngoặc** (ví dụ "306 (số cũ 304)"): **hai span SoNha riêng**: số hiện tại ("306") và số cũ ("304"), không lấy dấu ngoặc và chữ "số cũ".
3. **Khu hành chính / khu chức năng** (ví dụ "khu hành chính …"): gán **ToaNha/CanHo**.

## Các điểm đã thống nhất theo cách chủ dự án đã gán

4. Tên đơn vị cấp huyện không kèm chữ "huyện"/"quận" nhưng ngữ cảnh rõ: gán **QuanHuyen** (hệ cũ).
5. Cụm chỉ chức năng cơ sở ("Trụ sở chính", "Điểm tiếp nhận thứ nhất"): **không gán**.
6. Thuộc tính `khac_type` của v3: cấu hình Label Studio phải có control tương ứng; khi so với nhãn gán bằng cấu hình v2 thì bỏ thuộc tính này.
