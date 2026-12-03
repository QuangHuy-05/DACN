# 22. Demo tối thiểu: địa chỉ → T0 → T1 → T2

**Gói:** G3-3 (Nhóm 3). **Ngày:** 15/10/2026. **Phạm vi:** bản demo tối thiểu theo đề cương: nhập một chuỗi địa chỉ, in span T0, hệ quy chiếu T1, tình huống A–D và kết quả T2 tra bảng hai chiều. Chạy trên CPU, không dùng adapter neural, không cài thư viện. Không phải sản phẩm: không có T3, API, giao diện web hay Docker.

## 1. Cách chạy

Từ WSL (xem AGENTS.md mục 2):

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.77_demo_address "12C, Phố Hàng Cót, Phường Hoàn Kiếm, Thành phố Hà Nội"
python -m scripts.77_demo_address "..." --t0 crf        # CRF-INDEP (tiến trình con trong runtime CRF)
python -m scripts.77_demo_address "..." --default       # thêm gợi ý mặc định (chưa xác minh)
python -m scripts.77_demo_address "..." --json          # JSON thay vì văn bản
```

| Tham số | Ý nghĩa |
|---|---|
| `--t0 heur` (mặc định) | HEUR-JW với cấu hình đã khóa của Sprint 3 (chạy trong runtime chính). |
| `--t0 crf` | CRF-INDEP đã khóa (checkpoint `ctx1_c10.1_c21`), chạy bằng tiến trình con trong `data/interim/evaluation/sprint03/runtime_py311`. Kiểm SHA-256 checkpoint và metadata theo `model_config.json` đã khóa. Thiếu runtime hoặc checkpoint thì thoát với mã lỗi và thông báo, **không** tự đổi sang heur. |
| `--default` | Khi một khóa có nhiều ứng viên, in thêm một "gợi ý mặc định" (T2-LOOKUP-DEFAULT-MAIN) có nhãn CHƯA XÁC MINH. Không áp dụng cho địa chỉ lai. |
| `--json` | In toàn bộ báo cáo dạng JSON (cùng nội dung). |

Mã thoát: 0 xong; 2 đầu vào rỗng hoặc quá 400 ký tự; 3 thiếu runtime CRF; 4 thiếu hoặc sai hash checkpoint/cấu hình CRF; 5 tiến trình CRF lỗi; 6 thiếu tài nguyên khác (gazetteer, cấu hình HEUR-JW).

## 2. Đầu ra gồm gì

1. **T0**: các span (nhãn, bề mặt, offset) của mô hình đã chọn.
2. **T1** (T1-PIPE): hệ `cu` / `moi` / `Lai` / `khong_ro`, cùng hệ của từng span hành chính theo gazetteer. T1-PIPE là các span hành chính của T0 rồi tra gazetteer của HEUR-JW (Nhóm 1, báo cáo 10). Với span của HEUR-JW, hệ quy chiếu trùng hệ của chính HEUR-JW: đã kiểm trên 1.800 chuỗi (Data 06 và hai phía Data 07), 0 chuỗi khác; test `test_t1_pipe_on_heur_spans_equals_locked_heur_t1` kiểm lại 120 chuỗi.
3. **Tình huống A–D** (`src/evaluation/t1_situations.py`): A = chuỗi cũ mà đơn vị cũ có nhiều đích; B = chuỗi mới mà phường mới nhận nhiều đơn vị cũ; C = chuỗi lai; D = tên phường trùng giữa hai hệ trong cùng tỉnh. Có thể mang nhiều thẻ (ví dụ `B/D`). **Khác bộ benchmark:** benchmark gán thẻ theo nhãn vàng, demo không có nhãn vàng nên gán theo hệ T1 *dự đoán*; sai T1 kéo theo sai thẻ. `Tình huống: NONE` nghĩa là chuỗi không mang thẻ A–D nào (ví dụ chuỗi hệ cũ mà đơn vị cũ chỉ có một đích và tên không trùng giữa hai hệ), tức tra tất định; không phải lỗi hay thiếu dữ liệu.
4. **T2**: theo hệ T1: `cu` → tra cũ→mới; `moi` → tra mới→cũ; `Lai` → hai cách đọc (coi phần hành chính là cũ, coi là mới) vì không biết chiều; `khong_ro` → không chạy T2. Mỗi kết quả có trạng thái `UNIQUE` / `AMBIGUOUS` / `NO_MATCH` / `NON_ATOMIC`, số ứng viên, mã lý do, danh sách ứng viên (kèm quan hệ A/B/C/M và hình thức sáp nhập; chỉ mã phường mới được in, mã cũ chưa xác minh nên không in). Mức khớp N2: khóa chuẩn hóa, thử lại một lần với alias đã kiểm chứng, không khớp mờ.
5. **Cảnh báo** và dòng **GIỚI HẠN**.

## 3. Quy tắc "không chọn im lặng"

Nhóm 1 đo được T2 mới→cũ với luật mặc định chỉ đúng 0,077, với 554/600 lỗi im lặng; cũ→mới 0,965 với 21/600 lỗi im lặng (báo cáo 09, 14 mục b3). Nguyên nhân là cấu trúc cải cách: 95,3% khóa cũ giải tất định nhưng chỉ 4,1% khóa mới. Vì vậy demo:

- trả **toàn bộ** ứng viên với cờ `AMBIGUOUS` và cảnh báo, không trả một đáp án;
- chỉ nêu "gợi ý mặc định" khi người dùng bật `--default`, kèm nhãn CHƯA XÁC MINH và số lỗi im lặng đã đo; danh sách ứng viên vẫn in đủ (ví dụ B bên dưới cho thấy gợi ý mặc định sai);
- không dùng tên đường hay số nhà để chọn ứng viên (E2 chưa kết luận được).

## 4. Bốn ví dụ từ dữ liệu thật

Mỗi chuỗi lấy nguyên văn từ cột nêu ở từng ví dụ; "dòng" là số dòng trong file CSV (dòng 1 là tiêu đề). Đầu ra là đầu ra thật của lệnh, không chỉnh sửa, trừ dòng `GIỚI HẠN` ở ví dụ B–D được lược vì giống hệt ví dụ A (đánh dấu `[...]`). Cặp quan sát của Data 07 chỉ được nhắc ở phần bình luận để so sánh sau, không đi vào suy luận.

### Ví dụ A: chuỗi hệ cũ, một đơn vị cũ có nhiều đích

Nguồn: `data/processed/benchmark/07_bidirectional_pairs_verified.csv`, dòng 2 (`way:1216036378`), cột `DiaChi_Cu`.

```bash
python -m scripts.77_demo_address "11, Phố Khúc Hạo, Phường Điện Biên, Quận Ba Đình, Hà Nội"
```

```text
Địa chỉ: 11, Phố Khúc Hạo, Phường Điện Biên, Quận Ba Đình, Hà Nội
T0 (HEUR-JW) — span:
  SoNha      '11' [0:2]
  TenDuong   'Phố Khúc Hạo' [4:16]
  PhuongXa   'Phường Điện Biên' [18:34]
  QuanHuyen  'Quận Ba Đình' [36:48]
  TinhThanh  'Hà Nội' [50:56]
T1 (T1-PIPE): hệ = cu
  TinhThanh  → khong_xac_dinh (cấp province)
  QuanHuyen  → cu (cấp district)
  PhuongXa   → cu (cấp ward)
Tình huống: A  (suy từ hệ T1 dự đoán 'cu' và tên đơn vị; không dùng nhãn vàng)
T2: khóa tra = tỉnh 'Hà Nội', quận/huyện 'Quận Ba Đình', phường/xã 'Phường Điện Biên'
  [hệ cũ] cũ→mới: 4 ứng viên, mã lý do AMBIGUOUS [AMBIGUOUS]
    1. Phường Ba Đình, Thành phố Hà Nội  (mã 00004, quan hệ M, Tách — nhập chủ yếu)
    2. Phường Hoàn Kiếm, Thành phố Hà Nội  (mã 00070, quan hệ M, Tách — một phần)
    3. Phường Ô Chợ Dừa, Thành phố Hà Nội  (mã 00190, quan hệ M, Tách — một phần)
    4. Phường Văn Miếu - Quốc Tử Giám, Thành phố Hà Nội  (mã 00226, quan hệ M, Tách — một phần)
CẢNH BÁO [AMBIGUOUS]: [hệ cũ] 4 ứng viên; không chọn im lặng. Luật mặc định sai im lặng 21/600 ở chiều cũ→mới (Data 07).
GIỚI HẠN: Demo tối thiểu, không phải sản phẩm: tra bảng theo TÊN đơn vị (không dùng hình học/tọa độ). Gazetteer chỉ là hai bản chụp 30/06 và 01/07/2025, chưa phải khoảng hiệu lực pháp lý; mã phường/xã cũ chưa xác minh nên không xuất. Chiều mới→cũ phần lớn mơ hồ (95,3% khóa cũ giải tất định so với 4,1% khóa mới); kết quả là DANH SÁCH ứng viên, không phải một đáp án. Không dùng tên đường/số nhà để chọn ứng viên (E2 chưa kết luận được); không xử lý T3.
```

Bình luận: có 4 ứng viên và demo không chọn. Cặp quan sát của dòng này có đích `Phường Ba Đình` (ứng viên 1).

### Ví dụ B: chuỗi hệ mới, một phường mới nhận nhiều phường cũ

Nguồn: Data 07, dòng 3 (`node:11675985421`), cột `DiaChi_Moi`.

```bash
python -m scripts.77_demo_address "12C, Phố Hàng Cót, Phường Hoàn Kiếm, Thành phố Hà Nội"
```

```text
Địa chỉ: 12C, Phố Hàng Cót, Phường Hoàn Kiếm, Thành phố Hà Nội
T0 (HEUR-JW) — span:
  SoNha      '12C' [0:3]
  TenDuong   'Phố Hàng Cót' [5:17]
  PhuongXa   'Phường Hoàn Kiếm' [19:35]
  TinhThanh  'Thành phố Hà Nội' [37:53]
T1 (T1-PIPE): hệ = moi
  TinhThanh  → khong_xac_dinh (cấp province)
  PhuongXa   → moi (cấp ward)
Tình huống: B  (suy từ hệ T1 dự đoán 'moi' và tên đơn vị; không dùng nhãn vàng)
T2: khóa tra = tỉnh 'Thành phố Hà Nội', quận/huyện '', phường/xã 'Phường Hoàn Kiếm'
  [hệ mới] mới→cũ: 14 ứng viên, mã lý do AMBIGUOUS [AMBIGUOUS]
    1. Phường Điện Biên, Quận Ba Đình, Thành phố Hà Nội  (quan hệ M, Tách — một phần)
    2. Phường Cửa Nam, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — một phần)
    3. Phường Cửa Đông, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — nhập chủ yếu)
    4. Phường Hàng Buồm, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    5. Phường Hàng Bông, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — nhập chủ yếu)
    6. Phường Hàng Bạc, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    7. Phường Hàng Bồ, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    8. Phường Hàng Gai, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    9. Phường Hàng Mã, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    10. Phường Hàng Trống, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — nhập chủ yếu)
    11. Phường Hàng Đào, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    12. Phường Lý Thái Tổ, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ B, Hợp nhất toàn bộ)
    13. Phường Tràng Tiền, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — một phần)
    14. Phường Đồng Xuân, Quận Hoàn Kiếm, Thành phố Hà Nội  (quan hệ M, Tách — nhập chủ yếu)
CẢNH BÁO [AMBIGUOUS]: [hệ mới] 14 ứng viên; không chọn im lặng. Luật mặc định sai im lặng 554/600 ở chiều mới→cũ (Data 07).
GIỚI HẠN: [...]
```

Bình luận: 14 phường cũ cùng đi về `Phường Hoàn Kiếm`. Cặp quan sát của dòng này có nguồn `Phường Hàng Mã` (ứng viên 9). Với `--default`, đầu ra đổi như sau (chỉ in phần khác):

```text
    >> GỢI Ý MẶC ĐỊNH (T2-LOOKUP-DEFAULT-MAIN), CHƯA XÁC MINH: luật chọn một ứng viên theo thứ tự hình thức sáp nhập; trên Data 07 luật này sai im lặng 21/600 (cũ→mới) và 554/600 (mới→cũ).
    >> gợi ý: Phường Hàng Buồm, Quận Hoàn Kiếm, Thành phố Hà Nội
CẢNH BÁO [AMBIGUOUS]: [hệ mới] 14 ứng viên; không chọn im lặng. Luật mặc định sai im lặng 554/600 ở chiều mới→cũ (Data 07).
GIỚI HẠN: [...]
```

Gợi ý mặc định (`Phường Hàng Buồm`) **sai** so với cặp quan sát (`Phường Hàng Mã`), đúng kiểu lỗi im lặng đã đo; đó là lý do `--default` mặc định tắt.

### Ví dụ C: chuỗi lai (phường mới, huyện cũ)

Nguồn: `data/processed/benchmark/06_hybrid_addresses_600.csv`, dòng 3, cột `ChuoiDiaChi` (`KieuLai` = `C1_PhuongMoi_QuanCu_TinhCu`; cột này chỉ dùng để mô tả ở đây).

```bash
python -m scripts.77_demo_address "55, Đường Trần Hưng Đạo, Phường Quế Võ, Thị xã Quế Võ, Bắc Ninh"
```

```text
Địa chỉ: 55, Đường Trần Hưng Đạo, Phường Quế Võ, Thị xã Quế Võ, Bắc Ninh
T0 (HEUR-JW) — span:
  SoNha      '55' [0:2]
  TenDuong   'Đường Trần Hưng Đạo' [4:23]
  PhuongXa   'Phường Quế Võ' [25:38]
  QuanHuyen  'Thị xã Quế Võ' [40:53]
T1 (T1-PIPE): hệ = Lai
  QuanHuyen  → cu (cấp district)
  PhuongXa   → moi (cấp ward)
Tình huống: C  (suy từ hệ T1 dự đoán 'Lai' và tên đơn vị; không dùng nhãn vàng)
T2: khóa tra = tỉnh '', quận/huyện 'Thị xã Quế Võ', phường/xã 'Phường Quế Võ'
  [giả định phần hành chính là hệ cũ] cũ→mới: 0 ứng viên, mã lý do NO_MATCH
  [giả định phần hành chính là hệ mới (kiểm tra đơn vị mới)] kiểm tra đơn vị mới: 1 ứng viên, mã lý do OK_UNIQUE
    1. Phường Quế Võ, Tỉnh Bắc Ninh  (mã 09247, quan hệ B, Hợp nhất toàn bộ)
CẢNH BÁO [MIXED_SYSTEM]: Địa chỉ trộn hệ cũ và hệ mới: không có chiều T2 xác định, trả cả hai cách đọc.
CẢNH BÁO [NO_MATCH]: [giả định phần hành chính là hệ cũ] không có đơn vị khớp trong bảng ánh xạ (có thể sai chính tả, thiếu cấp hoặc sai hệ).
CẢNH BÁO [MISSING_PROVINCE]: [giả định phần hành chính là hệ cũ] thiếu tỉnh/thành: trường trống được coi là ký tự đại diện nên số ứng viên có thể nhiều hơn.
GIỚI HẠN: [...]
```

Bình luận: T1 nhận ra chuỗi lai; không có chiều T2 xác định nên demo trả hai cách đọc. Cách đọc "cũ" không có khóa khớp (`NO_MATCH`, phường `Quế Võ` thuộc hệ mới), cách đọc "mới" có đúng một đơn vị. HEUR-JW không tách span tỉnh `Bắc Ninh` nên khóa thiếu tỉnh và demo cảnh báo; đây là hành vi thật của T0, không sửa tay.

### Ví dụ D: tên phường trùng giữa hai hệ trong cùng tỉnh

Nguồn: Data 07, dòng 365 (`way:1233782893`), cột `DiaChi_Moi`.

```bash
python -m scripts.77_demo_address "450, Trường Chinh, Phường Tân Bình, Thành phố Hồ Chí Minh"
```

```text
Địa chỉ: 450, Trường Chinh, Phường Tân Bình, Thành phố Hồ Chí Minh
T0 (HEUR-JW) — span:
  SoNha      '450' [0:3]
  TenDuong   'Trường Chinh' [5:17]
  PhuongXa   'Phường Tân Bình' [19:34]
  TinhThanh  'Thành phố Hồ Chí Minh' [36:57]
T1 (T1-PIPE): hệ = moi
  TinhThanh  → khong_xac_dinh (cấp province)
  PhuongXa   → moi (cấp ward)
Tình huống: B/D  (suy từ hệ T1 dự đoán 'moi' và tên đơn vị; không dùng nhãn vàng)
T2: khóa tra = tỉnh 'Thành phố Hồ Chí Minh', quận/huyện '', phường/xã 'Phường Tân Bình'
  [hệ mới] mới→cũ: 3 ứng viên, mã lý do AMBIGUOUS [AMBIGUOUS]
    1. Phường 13, Quận Tân Bình, Thành phố Hồ Chí Minh  (quan hệ B, Hợp nhất toàn bộ)
    2. Phường 14, Quận Tân Bình, Thành phố Hồ Chí Minh  (quan hệ B, Hợp nhất toàn bộ)
    3. Phường 15, Quận Tân Bình, Thành phố Hồ Chí Minh  (quan hệ M, Tách — một phần)
CẢNH BÁO [HOMONYM]: Tên phường/xã trùng giữa hai hệ trong cùng tỉnh (tình huống D): hệ quy chiếu và ứng viên có thể bị nhầm.
CẢNH BÁO [AMBIGUOUS]: [hệ mới] 3 ứng viên; không chọn im lặng. Luật mặc định sai im lặng 554/600 ở chiều mới→cũ (Data 07).
GIỚI HẠN: [...]
```

Bình luận: tên `Tân Bình` có ở cả hai hệ trong cùng thành phố, nên có thẻ D và cảnh báo `HOMONYM`; đồng thời là tình huống B (3 phường cũ). Cặp quan sát của dòng này có nguồn `Phường 13, Quận Tân Bình` (ứng viên 1).

## 5. Giới hạn

- Tra theo **tên đơn vị** (khóa tỉnh + quận/huyện + phường/xã đã chuẩn hóa), không dùng hình học hay tọa độ; một phường cũ tách thành nhiều phần chỉ được liệt kê đủ các đích, không phân định phần lãnh thổ.
- Gazetteer là **hai bản chụp 30/06 và 01/07/2025**, chưa phải khoảng hiệu lực pháp lý. **Mã phường/xã cũ chưa xác minh** (còn partial) nên không được in.
- Chiều mới→cũ phần lớn mơ hồ do cấu trúc cải cách; kết quả là danh sách. Tỷ lệ 0,965 / 0,077 đo trên Data 07 (600 cặp, chỉ B và M, oracle-segmentation); không ngoại suy sang địa chỉ viết tay thật.
- T0 là HEUR-JW hoặc CRF-INDEP (F1 0,911 / 0,908 trên test Sprint 3, đã bị quan sát); span sai kéo theo T1/T2 sai. Lưu ý với `--t0 crf`: trên chuỗi chỉ có phường và tỉnh, CRF-INDEP có thể gán `TenDuong` cho phần phường; khi đó T1 ra `khong_ro` và demo không chạy T2. Đây là hành vi thật của mô hình, không phải lỗi của demo, và không được sửa tay. Mô hình neural và Deepparse không nằm trong demo.
- Loại A và C của T2 hầu như không có support (gazetteer có 3 cạnh A và 132 cạnh C); `Lai` do người thật viết chưa có dữ liệu.
- Ngoài phạm vi: T3 (đối sánh hai địa chỉ theo thời gian, xem `20_t3_specification.md`), API, giao diện web, Docker, neural. Dự án chỉ dùng nội bộ trường.
- Gazetteer T2 (`s3_v4_nso_dual_snapshot_release2`) và tài nguyên HEUR-JW (`s3_v4_nso_dual_snapshot`) giữ đúng như script 66/68 của Nhóm 1.

## Giao diện web

Lớp giao diện cục bộ cho pipeline T0 → T1 → T2, dùng được mô hình chính PhoBERT-CRF (checkpoint `pcrf_seed42` đã đóng băng) hoặc luật HEUR-JW. Web server chỉ dùng thư viện chuẩn (`http.server`), chỉ bind `127.0.0.1`, CSS/JS inline, không CDN, không ghi log địa chỉ.

```bash
# trong WSL, runtime chính (~/.venv_dacn)
python -m scripts.144_demo_web                # http://127.0.0.1:8090/ ; Ctrl+C hoặc SIGTERM để tắt
python -m scripts.144_demo_web --no-neural    # chỉ luật HEUR-JW, không khởi động PhoBERT
curl -s localhost:8090/api/status
curl -s -XPOST localhost:8090/api/analyze -H 'Content-Type: application/json' -d '{"text":"...","model":"pcrf"}'
```

Kiến trúc: PhoBERT chỉ chạy được trong runtime neural (`data/interim/modeling/sprint03/runtime_neural_d_v1/bin/python`, `OMP_NUM_THREADS=6`, `MKL_NUM_THREADS=6`). Web server khởi động MỘT tiến trình con bền (`scripts/144a_demo_neural_worker.py`, quản lý bởi `src/demo/neural_worker.py`) nạp mô hình một lần qua đúng đường adapter của script 141a/142a, rồi nhận từng yêu cầu bằng JSON một dòng qua stdin/stdout. Tiến trình con tự thoát khi stdin đóng và bị tắt cùng server (không mồ côi). Nếu `data/interim` là junction sang checkout khác, server tự đặt `DACN_CODE_ROOT` tới checkout thực chứa `data/interim`.

- Công tắc "Mô hình": PhoBERT-CRF (mặc định) / Luật HEUR-JW; API nhận `"model": "pcrf" | "heur"` (thiếu thì mặc định `heur`, giữ tương thích cũ). T1 là T1-PIPE trên span của bộ tách đã chọn; T2 giữ nguyên đường tra bảng hai chiều (câu đơn / tập ứng viên / từ chối, không chọn im lặng).
- Thời gian nạp: tiến trình con báo ~97–105 s khi bộ nhớ đệm nóng; lần nguội trên ổ `/mnt/d` có thể 5–8 phút (I/O). Trong lúc nạp, trang hiện trạng thái "đang nạp mô hình" (thăm dò `/api/status`), chế độ luật dùng được ngay; yêu cầu PhoBERT lúc đó tự lùi về luật kèm cảnh báo `NEURAL_FALLBACK`.
- Thời gian mỗi yêu cầu: hiển thị T0 (ms), cả pipeline phía máy chủ và tính cả mạng. PhoBERT: yêu cầu đầu ~9–10 s (khởi động nóng), các yêu cầu sau ~20–30 ms; HEUR-JW dưới 1 ms.
- Lùi về luật: thiếu runtime neural, tiến trình con lỗi, quá hạn hoặc chết giữa chừng thì server không sập; chuyển sang HEUR-JW, ghi `meta.fallback_reason` và cảnh báo `NEURAL_FALLBACK`, trạng thái thành `unavailable`.
- Span PhoBERT trùng span chạy trực tiếp adapter (`parse_spans`, và `batch_parse` của 142a): kiểm 5/5 chuỗi giả định. Khi bộ căn chỉnh từ chối chuỗi, adapter trả `abstain` và không có span (như script đóng băng).
- JSON trả về như `analyze` cộng khóa `meta` (`model_requested`, `model_used`, `fallback`, `fallback_reason`, `t0_ms`, `total_ms`); đầu vào rỗng hoặc quá 300 ký tự trả HTTP 400.
- Giới hạn M2: chế độ M2 đầy đủ (lớp hình học) chạy theo lô, chưa phục vụ từng yêu cầu; T2 trong demo là tra bảng theo tên đơn vị. Worker xử lý tuần tự (một yêu cầu một lúc); mô hình chiếm khoảng 1 GB RAM.

Mã: `src/demo/web_server.py`, `src/demo/neural_worker.py`, `scripts/144a_demo_neural_worker.py`, `src/demo/web/index.html`; test: `tests/test_demo_web.py` (chế độ luật, lùi về luật với worker giả, thiếu runtime; test PhoBERT tự bỏ qua nếu không có runtime neural).

## 6. Kiểm thử và tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m unittest tests.test_demo_pipeline -v
python -m unittest discover -s tests
```

Mã: `scripts/77_demo_address.py`, `src/demo/pipeline.py`. Test: `tests/test_demo_pipeline.py` (hàm thuần trên bảng cạnh tự dựng, từ chối khi thiếu CRF, đầu cuối HEUR-JW trên các dòng thật, một test CRF trong runtime thật nếu có). `src/demo/pipeline.py` không import `torch`, `pycrfsuite`, `numpy`, `pandas` ở mức module (có test kiểm), nên tiến trình CRF chỉ cần thư viện chuẩn và `pycrfsuite`.
