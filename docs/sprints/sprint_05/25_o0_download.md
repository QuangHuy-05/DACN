# Gói O0: tải Overture Maps và Google Open Buildings (23/11/2026)

Căn cứ: quyết định 33 của `docs/sprints/sprint_04/24_owner_decisions_20261015.md`. File gốc nằm ở `data/raw/` (gitignored). Không cài thư viện mới. Chỉ dùng `pyarrow` (S3 ẩn danh) và `curl`.

## 1. Overture Maps, lớp transportation, kiểu segment

- Release: `2026-11-18.0` (mới nhất trong bucket; các bản trước: 2026-09-23.0/.1, 2026-10-21.0).
- Nguồn: `s3://overturemaps-us-west-2/release/2026-11-18.0/theme=transportation/type=segment/` (ẩn danh, vùng us-west-2).
- Bộ lọc: `subtype = road` và bbox của Overture nằm trong lon 102.1–109.5, lat 8.4–23.4. Không tải toàn cầu.
- Cột giữ: `id, geometry (WKB), names, class, subtype, sources, bbox`.
- Đầu ra: `data/raw/sprint05_overture/transportation_segments_vn.parquet` (892 MB, zstd). SHA-256 `4c80070b...86db`. Nhật ký: `download_log.csv` cùng thư mục.
- Giấy phép: ODbL, ghi công "© OpenStreetMap contributors"; có dữ liệu TomTom (trang attribution của Overture, cập nhật 15/05/2026).

Số đếm:

| Chỉ số | Giá trị |
|---|---|
| Segment road trong khung | 6.523.515 |
| Có `names.primary` | 807.662 (12,4%) |
| Có tên tiếng Việt `names.common.vi` | 27.336 (0,4%) |

Phân bố `class` (lớn nhất): residential 3.681.536; service 1.011.429; unclassified 412.831; tertiary 384.460; track 259.342; secondary 220.224; footway 160.704; trunk 141.177; primary 136.322.

Lưu ý:
- Khung bbox gồm cả phần Lào, Campuchia, Thái Lan, Trung Quốc lân cận. 6,52 triệu là số trong khung, chưa phải số trong lãnh thổ Việt Nam. Cần cắt theo đa giác GADM (ở `data/raw/gadm/`) bằng shapely ở bước dẫn xuất.
- Tên đường thiếu nhiều (chỉ 12% có tên). Phần tên tiếng Việt ở `common.vi` rất ít; `primary` thường đã là tên địa phương. Cần kiểm chất lượng trước khi dùng cho dòng thiếu đường.
- Lần chạy đầu bị lỗi timeout mạng giữa chừng; đã chạy lại theo từng fragment, có retry, ghi file tạm rồi đổi tên.

## 2. Google Open Buildings v3 (polygons)

- Nguồn: bảng ô `https://openbuildings-public-dot-gweb-research.uw.r.appspot.com/public/tiles.geojson` (333 ô S2 cấp 4). Link tải: `https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/<tile>_buildings.csv.gz`.
- Chọn ô: giao hình học của ô với khung Việt Nam. Có 8 ô: 311, 313, 315, 317, 319, 31b, 36b, 36d.
- Dung lượng: 10,4 GB (nén). Dưới ngưỡng 20 GB.
- Giấy phép (theo trang nguồn): CC BY-4.0; có thể dùng theo ODbL v1.0 khi kết hợp với dữ liệu ODbL.
- Nhật ký: `data/raw/sprint05_openbuildings/download_log.csv` (SHA-256 từng file).

| Ô | Số toà nhà | Dung lượng (MB) |
|---|---|---|
| 311 | 34.450.503 | 3.282 |
| 313 | 39.426.781 | 3.724 |
| 315 | 6.222.368 | 575 |
| 317 | 20.380.767 | 1.913 |
| 319 | 278.718 | 25 |
| 31b | 8.571.202 | 831 |
| 36b | 525.032 | 49 |
| 36d | 2.642.054 | 247 |
| Tổng | 112.497.425 | 10.647 |

Độ tin cậy (`confidence`), toàn bộ 8 ô, trung bình 0,782 (v3 chỉ phát hành toà nhà có confidence từ 0,65):

| Khoảng | Số toà nhà |
|---|---|
| 0,6–0,7 | 17.651.739 |
| 0,7–0,8 | 47.188.570 |
| 0,8–0,9 | 43.477.454 |
| 0,9–1,0 | 4.179.662 |

Cột: `latitude, longitude, area_in_meters, confidence, geometry, full_plus_code`.

Lưu ý: các ô S2 cấp 4 rất rộng, phủ cả nước láng giềng và biển. Hầu hết 112 triệu toà nhà nằm ngoài Việt Nam. Cần cắt theo GADM trước khi tính mật độ cho phường/xã.

## 3. Vấn đề và bước tiếp

- Chưa cắt theo biên giới Việt Nam (cả hai nguồn). Việc này thuộc bước dẫn xuất ở `data/interim/`.
- Chưa mở lại hay sửa nhãn, split, gold. Không có file nào khác trong repo bị sửa; chưa commit.
