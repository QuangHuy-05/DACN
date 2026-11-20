# 01a. Dò nguồn S1: nghị quyết UBTVQH sắp xếp cấp xã 2019–2025

**Ngày:** 19/11/2026. **Phạm vi:** giai đoạn 0 (dò nguồn), chưa chép nội dung bảng. **Căn cứ phép:** quyết định 27 của [24](../sprint_04/24_owner_decisions_20261015.md). **Kế hoạch:** [00](00_sprint5_plan.md), luồng S1.

Chỉ có số đếm, số hiệu văn bản và tên tỉnh. Không có địa chỉ cụ thể.

Ký hiệu: `[CAT]` là `data/interim/sprint05/s1/resolution_catalog.csv` (105 dòng); `[LOG]` là `data/raw/sprint05_s1_resolutions/download_log.csv` (SHA-256 và URL từng file).

## 1. Kết quả đếm

| Mục | Số | Nguồn |
|---|---|---|
| Nghị quyết 2023–2025 (UBTVQH15) có bản chính thức | 51, mỗi tỉnh/thành một nghị quyết, 51 tỉnh/thành | [CAT] |
| trong đó đã chép ở lớp 2 của X6 (Hà Nội 1286, TP.HCM 1278) | 2 | [R4-64] |
| trong đó chưa chép | 49 | [CAT] |
| Nghị quyết 2019–2021 (UBTVQH14) | 54 dòng, 48 tên tỉnh | [CAT] |
| trong đó định vị được bản chính thức (vanban.chinhphu.vn) | 40 | [CAT] |
| trong đó chỉ có số hiệu từ Wikipedia, chưa định vị bản chính thức | 14 | [CAT] |
| Tổng nghị quyết trong danh mục | 105 | [CAT] |
| Đã tải bản chính thức | 29 file nguồn + 18 bản Công báo = 47 file PDF | [LOG] |
| Tên tỉnh khác nhau trong danh mục (Huế tính hai lần) | 61 | [CAT] |

Ghi chú về nguồn số hiệu:

- 2023–2025: cổng `vanban.chinhphu.vn` (dò theo docid, tiêu đề và ngày ban hành đọc trực tiếp từ trang) và Công báo `congbao.chinhphu.vn`. Các đợt: 23/07/2024 (1104–1106), 28/09/2024 (1191–1203), 24/10/2024 (1232, 1237–1257), 14/11/2024 (1277–1288), 30/11/2024 (1314 Huế), 10/12/2024 (1318 Ninh Bình). Số 1249 và các số 1258–1276 không thấy tiêu đề sắp xếp trong phạm vi dò; chưa kết luận có hay không có nghị quyết khác.
- Bản trong dãy 1654–1687 (16/06/2025, 34 nghị quyết cho đơn vị cấp xã mới theo mô hình hai cấp) **không** thuộc phạm vi S1: đó là phía "mới" mà bảng `edges.csv` đã phản ánh. Chỉ ghi nhận để tránh nhầm. Nguồn liệt kê: luatvietnam.vn (tổng hợp 34 nghị quyết).
- 2019–2021: 40 số hiệu đọc từ trang `vanban.chinhphu.vn` (ngày 10/2019 đến 02/2020). 14 số còn lại (623, 767, 768, 787, 820, 829, 837, 857, 865, 1107–1111) lấy từ Wikipedia "Đợt sắp xếp 2019–2021", chưa đối chiếu; số 1111 (TP.HCM) đã chép ở X6. Wikipedia ghi nhầm 786/788 so với vanban.chinhphu.vn (786 là Thanh Hóa, 788 là Hải Dương theo cổng chính thức); cần coi số liệu Wikipedia là chỉ dẫn.
- Các tỉnh chỉ có nghị quyết 2019–2021, không có 2023–2025 trong danh mục: Bình Dương, Bắc Kạn, Cao Bằng, Hà Giang, Hòa Bình, Hậu Giang, Lai Châu, Tây Ninh, Điện Biên (và Thừa Thiên Huế, trùng với "Huế" của 2023–2025).

## 2. Phân biệt "nhập toàn bộ" và "điều chỉnh một phần"

Văn bản 2023–2025 dùng hai cụm cố định: "Nhập toàn bộ diện tích tự nhiên ... vào ..." và "Điều chỉnh một phần diện tích tự nhiên ... để nhập vào ...". Việc phân biệt là đọc được từ văn bản. Đếm cụm từ trên 18 bản Công báo có lớp văn bản [CAT, cột `n_wards_merged`, `has_partial_adjustment`]:

- Cụm "nhập toàn bộ": 198 điều khoản trên 18 nghị quyết. Đây là số điều khoản, không phải số đơn vị: một điều khoản có thể nhập hai đơn vị trở lên.
- Cụm "điều chỉnh một phần": có ở 9/18 nghị quyết (Bắc Giang 1191, Gia Lai 1195, Hải Phòng 1232, Thanh Hóa 1238, Nghệ An 1243, Hải Dương 1250, Đà Nẵng 1251, Cà Mau 1252, Bạc Liêu 1254), tổng 15 điều khoản.
- Cột `n_wards_merged` để trống và `has_partial_adjustment=UNKNOWN` với mọi nghị quyết chưa tải hoặc chưa đọc được.

Đây là đếm bằng biểu thức chính quy, chưa kiểm tay; coi là ước lượng độ lớn.

## 3. Tỉnh ưu tiên và lý do

Căn cứ số dòng tập phát triển: bảng theo tỉnh mới của A24 (các tỉnh ≥ 30 dòng) [R4-72, mục 3] và `province_dev_counts.csv` của C1. Hai nguồn đếm khác nhau nên ghi cả hai, không cộng.

Nghị quyết áp dụng cho tỉnh cũ trước 01/07/2025, nên mỗi tỉnh mới kéo theo nghị quyết của các tỉnh cũ gộp vào.

| Tỉnh mới (số dòng) | Nghị quyết 2023–2025 đã tải | Nghị quyết 2019–2021 đã tải |
|---|---|---|
| Hải Phòng (C1: 77) | 1232 (Hải Phòng), 1250 (Hải Dương) | 872, 788 |
| Đà Nẵng (C1: 62; A24: 32) | 1251, 1241 (Quảng Nam) | 863 |
| Bắc Ninh (A24: 40) | 1255, 1191 (Bắc Giang) | 813 |
| Gia Lai (C1: 39) | 1195, 1257 (Bình Định) | 859 |
| Quảng Ninh (A24: 39) | 1199 | 837 chưa định vị |
| Vĩnh Long (C1: 40) | 1203, 1237 (Bến Tre), 1277 (Trà Vinh) | 860, 856 |
| Thanh Hóa (C1: 38) | 1238 | 786 |
| Nghệ An (A24: 32) | 1243 | 831 |
| Phú Thọ (A24: 32) | 1282, 1287 (Vĩnh Phúc) | 828, 868 |
| Cà Mau (C1: 24) | 1252, 1254 (Bạc Liêu) | chưa dò |

Lý do chọn 10 tỉnh này: đứng đầu về số dòng tập phát triển trong hai bảng nói trên, ngoài Hà Nội và TP.HCM đã chép. Hà Nội (A24: 120) và TP.HCM (A24: 196) có nhiều dòng nhất nhưng đã ở lớp 2; phần còn thiếu của hai tỉnh này là 27 đơn vị "điều chỉnh một phần" [R4-64], không phải nghị quyết mới.

Chưa tải nhưng đáng chú ý: Quảng Ngãi 1279 (C1: 21), Lào Cai 1197 và Yên Bái 1239 (C1: 15), Tuyên Quang 1106 (C1: 12), Hà Nội 2019–2021 (895).

## 4. Ước tính số trường hợp nhập toàn bộ có thể ghép đa giác

- 18 nghị quyết 2023–2025 đã tải có 198 điều khoản nhập toàn bộ. Đây là trần trên của số trường hợp ghép "hợp các đa giác xã cũ thành đa giác mới" cho 10 tỉnh ưu tiên.
- Đa giác xã cũ lấy từ GADM 4.1 (đã có ở `data/raw/gadm/`, theo quyết định 17). Khớp tên với GADM có thể thất bại (ở A22/A23 vẫn còn dòng thiếu đa giác sau khớp tên [R4-63, R4-64]). Vì vậy số ghép được thực tế nhỏ hơn 198; chưa ước lượng cụ thể.
- Với 2019–2021: chưa đếm được. 10/11 bản tải về là ảnh quét; chỉ 863 (Quảng Nam) có lớp văn bản.
- Đơn vị "điều chỉnh một phần" (15 điều khoản ở 9 nghị quyết) không dựng được đa giác chỉ từ văn bản, vì văn bản chỉ ghi diện tích (km²) và dân số, không ghi ranh giới. Hướng B1 của [R4-80] (lõi cộng vùng đệm) áp dụng cho nhóm này, không phải ghép đơn giản.

## 5. Rủi ro

1. **Bản scan.** 10/11 PDF 2019–2021 đã tải là ảnh quét (khoảng 147 ký tự mỗi file, chỉ có chữ ký số). Cần đọc ảnh, giống cách chép TB729. Bản Công báo 2023–2025 thì có lớp văn bản (3.000–28.000 ký tự mỗi file).
2. **Văn bản không có phụ lục tên đơn vị mới theo tên cũ.** Các nghị quyết 2023–2025 liệt kê điều khoản theo huyện; mỗi điều khoản có tên đơn vị cũ, đơn vị mới, diện tích, dân số. Không có phụ lục bản đồ.
3. **Mốc thời gian của GADM 4.1.** GADM 4.1 phát hành năm 2022; chưa kiểm xem nó phản ánh ranh giới trước hay sau đợt 2019–2021. Nếu đã sau, nghị quyết 2019–2021 không giúp dựng đa giác cũ hơn.
4. **Số liệu Wikipedia.** 14 số hiệu 2019–2021 chưa có bản chính thức; Wikipedia đã sai ở ít nhất hai số (786/788).
5. **Hai nghị quyết cho một tỉnh.** Huế, Ninh Bình, Tuyên Quang có nghị quyết 2023–2025 và nghị quyết năm 2025 (mô hình hai cấp); không lẫn.
6. **Công cụ.** Lần dò dùng PyMuPDF của Python Windows (chạy chế độ cô lập, chỉ đọc). Chưa cài thư viện nào.
7. **Mẫu chính quy chưa kiểm tay.** Số điều khoản ở mục 2 là ước lượng.

## 6. Đề xuất bước chép tiếp theo

1. Chép bảng của 10 tỉnh ưu tiên từ bản Công báo có lớp văn bản (18 file) bằng trích tự động theo cụm cố định, đối chiếu tay tổng số đơn vị sau sắp xếp với số trong văn bản (ví dụ số xã sau sắp xếp ở điều khoản tổng kết của từng huyện). Đầu ra ở `data/interim/sprint05/s1/`.
2. Đặt cổng đếm không nhãn trước khi hiện thực: số dòng tập phát triển rơi vào khoá cũ đang thiếu đa giác hoặc đang dùng đa giác khớp tên ở 10 tỉnh này; dừng nếu < 30 dòng (theo kế hoạch 00, mục 3).
3. Với 2019–2021: chỉ làm tiếp nếu bước 1 có hiệu ứng; trước hết kiểm mốc GADM (rủi ro 3).
4. Định vị bản chính thức cho 14 số còn lại, ưu tiên 837 (Quảng Ninh), 829 (Hà Nam), 820 (Bình Thuận).
5. Chép tiếp 39 nghị quyết 2023–2025 còn lại (Quảng Ngãi, Lào Cai, Yên Bái, Tuyên Quang trước) chỉ khi bước 2 qua cổng.
6. Chủ dự án xin phép riêng nếu cần tải nguồn ngoài `vanban.chinhphu.vn`, `congbao.chinhphu.vn`.

## 7. File đã tạo

- `data/raw/sprint05_s1_resolutions/` (47 PDF và `download_log.csv`, 16 MB; thư mục `data/raw/` không commit theo quy ước của repo).
- `data/interim/sprint05/s1/resolution_catalog.csv` (UTF-8-sig, 105 dòng).
