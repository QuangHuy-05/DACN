# 00. Kế hoạch Sprint 5: nguồn hành chính mới cho T2 mới → cũ

**Ngày:** 18/11/2026. **Căn cứ:** quyết định 27 của [24](../sprint_04/24_owner_decisions_20261015.md) (mở Sprint 5, cho phép ba nguồn); kết luận Sprint 4: giới hạn chủ yếu do dữ liệu, A1–A4 đều âm [R4-82]; rà soát Gemini [R4-80] hướng B1, B2.

Ký hiệu nguồn: `R4-xx` là báo cáo xx trong `docs/sprints/sprint_04/`.

## 1. Mục tiêu

Tăng độ phủ thông tin của PRIMARY mà không hạ độ chính xác câu đơn dưới 0,90, nhất là ở tầng xã và địa chỉ không có tên đường, rồi kiểm một lần trên một tập ngoài có địa chỉ nông thôn.

Mốc so sánh là PRIMARY+S1 (PRIMARY-v2 của [R4-82]). Tập phát triển gồm 5 bộ: TB729, A15, A19, A24, C1, tổng 2.476 dòng ở 860 cụm [R4-82].

## 2. Ba luồng việc

| Mã | Nguồn | Nhắm vào | Căn cứ |
|---|---|---|---|
| **S1** | Nghị quyết UBTVQH sắp xếp cấp xã 2019–2025 của các tỉnh chưa chép | Đa giác phường cũ thiếu hoặc lệch mốc (lớp 2 của X6). Đã chép 74 trường hợp ở Hà Nội và TP.HCM [R4-64]. | Thiếu đa giác cũ 50/875 dòng A24 [R4-72]; 23/58 lỗi đơn ở đa giác khớp tên [R4-77] |
| **S2** | Danh mục thôn/ấp/tổ dân phố → xã cũ từ văn bản tỉnh | Địa chỉ không có tên đường, ghi tên thôn | Không tên đường 203/875 dòng A24 [R4-72]; tầng không đường của C1 có độ phủ 0,228 [R4-79] |
| **S3** | Tập kiểm tra ngoài mới, có địa chỉ nông thôn | Đánh giá cuối, một lần | Tầng xã của C1 chỉ chiếm 30,8% [R4-79]; không còn tập kiểm tra sạch [R4-82] |

## 3. Thứ tự và luật chống rò rỉ

1. **Dò nguồn song song (giai đoạn 0):** S1, S2, S3 lập danh mục tài liệu (số hiệu, ngày, cơ quan, URL, số trang, có đủ cột cần thiết không). Chưa chép.
2. **S3 chọn trước:** chọn tài liệu cho tập kiểm tra bằng seed cố định và khai báo trước tiêu chí (theo khung của [R4-74]), **trước** khi hiện thực S1/S2. Không ai xem đáp án S3 cho đến khi chấm.
3. **S1, S2 hiện thực trên tập phát triển:** mỗi lớp có cổng đếm không nhãn (dừng nếu < 30 dòng), khai báo tiêu chí, đóng băng câu trả lời kèm SHA-256 rồi mới chấm ngoài fold theo cụm.
4. **Tách nguồn:** tài liệu dùng dựng danh mục thôn (S2) hoặc bảng nghị quyết (S1) không được là tài liệu của tập S3. Trùng tỉnh thì được, vì danh mục là tri thức hành chính, không phải đáp án.
5. **Chấm S3 một lần:** chỉ với hệ đã đóng băng (PRIMARY-v3 = PRIMARY+S1 cộng các lớp S1/S2 đạt tiêu chí). Kiểm mù đáp án trước khi chấm.

## 4. Vai (quyết định 20, 26)

- Điều phối và review: Claude Opus 5.5 medium.
- Implementer: Codex `gpt-6.1-terra` (chủ dự án đổi từ `gpt-6.1-sol` ngày 20/11) khi còn hạn mức; khi hết hạn mức thì dùng Claude Sonnet 5.5 (quyết định 26).
- Rà soát thứ hai cho thiết kế khó: Gemini argon.
- Chép văn bản bằng đọc ảnh: implementer, kiểm mù bởi chủ dự án (từng dòng với S3).

## 5. Ràng buộc

- Repo PUBLIC. File gốc chỉ ở `data/raw/sprint05_*/`. Bản chép, danh mục, đáp án chỉ ở `data/interim/sprint05/`. Tài liệu commit chỉ chứa số đếm, mã, số hiệu văn bản.
- Không cài thư viện mới khi chưa xin phép.
- Mỗi số trong báo cáo có nguồn.

## 6. Sản phẩm

- `01a_s1_scouting.md`, `01b_s2_scouting.md`, `01c_s3_scouting.md`: danh mục nguồn.
- `02_s3_declaration.md`: khai báo trước tập kiểm tra.
- Báo cáo kết quả từng lớp S1, S2; báo cáo chấm S3; tổng hợp cuối sprint.
