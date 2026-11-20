# Review độc lập gói A5 (DP-ZS-FT) — 02/11/2026

**Người review:** phiên review độc lập, Opus 5.5. **Hợp đồng:** [17k](../prompts/17k_agent_prompt_deepparse_zs.md) + Khối chung của [07](../prompts/07_agent_prompts_group1.md). **Báo cáo được rà:** [35](../35_deepparse_zs_results.md). Chỉ có file này được tạo; không sửa file nào khác, không commit, không gọi mạng, không cài thư viện. Dữ liệu tạm nằm trong scratchpad ngoài repo và đã xóa. File này không chứa chuỗi địa chỉ, chỉ dẫn `sample_id`.

## 1. Phán quyết

**CHẤP NHẬN CÓ ĐIỀU KIỆN.** Mọi con số đúng và tái lập được, cổng khóa còn nguyên, không rò gold, không rò dữ liệu ra repo PUBLIC. Điều kiện trước khi commit: sửa hai điểm QUAN TRỌNG, gồm `lock` tự ghi `CLEARED` không điều kiện và câu "Kết quả thấp là hợp lệ" trong phần kết luận.

**Số phát hiện:** CHẶN 0, QUAN TRỌNG 2, NHỎ 4.

## 2. Bảng 8 bước

| Bước | Kết quả | Bằng chứng ngắn |
|---|---|---|
| 1. Phạm vi file | Đạt | Git của Windows: chỉ 4 mục chưa track của gói (ngoài hai thư mục được miễn); không file tracked nào đổi, `requirements.txt`, `configs/`, `src/` sạch. Manifest: corpus 14, test gold 10, gazetteer 13 + 12 hash khớp, 0 lệch. Không file nào trong `data/raw`, `third_party`, `data/processed/{annotation,gazetteer,benchmark}`, `configs`, `data/interim/modeling/sprint03` mới hơn 10:05 ngày 02/11. Ba runtime cũ không có file mới. |
| 2. Bộ test | Đạt một phần | Tự chạy trong `~/.venv_dacn`: **719 test, OK (skipped=8)**, tức 711 PASS / 8 SKIP / 0 FAIL. Sáu test của gói PASS, nhưng 4/6 đột biến sống sót (N1). |
| 3. Tái lập | Đạt | Chạy lại `infer` + `score` offline, mọi socket bị chặn, ghi vào scratchpad: mọi file trùng hash (mục 5). `lock`, `infer`, `score` từ chối ghi đè run hiện có. |
| 4. Con số | Đạt | Script riêng, không import `src/` hay `scripts/`: 0 lệch so với `metrics.json` và báo cáo (mục 5). |
| 5. Rò rỉ, thiết kế | Đạt | Đầu vào `infer` chỉ `sample_id`, `text`; thêm `spans` hoặc `address_system` bị từ chối. Không tham số nào chọn trên test. Dùng lại mapping Sprint 3. |
| 6. Hợp đồng | Đạt | Bảng ở mục 7. |
| 7. Diễn giải | Đạt một phần | Q2 ở câu kết luận; phần còn lại thận trọng đúng mức, `POST_HOC_SECONDARY` nhất quán. |
| 8. Mã nguồn | Đạt một phần | Không có lỗi ảnh hưởng kết quả. Có Q1 và N2 về tính ràng buộc của `lock`/`fetch`. |

## 3. Phát hiện

### CHẶN

Không có.

### QUAN TRỌNG

**Q1. Stage `lock` ghi `CLEARED` và câu phê duyệt cho bất kỳ ai chạy lại, không kiểm embedding và commit.**
- **Vị trí:** `scripts/87_run_deepparse_zs.py:124`, `:128`, `:110-119`; hướng dẫn tái lập ở `35_deepparse_zs_results.md:99`.
- **Tái lập (ĐÃ KIỂM):** dùng cache giả trong thư mục tạm có weight hash đúng theo hằng đã vá và một `cc.fr.300.bin` nội dung bất kỳ; gọi `write_lock`.
- **Quan sát:** lock ra `license_status = "CLEARED"` cùng câu "Chủ dự án chọn tạo lock mới…02/11/2026", dù embedding không phải bản đã kiểm. `cache_files` không đọc `refs/main`, và script không có hằng hash embedding; `EMBEDDING_ETAG` chỉ là chuỗi ghi lại, không được đối chiếu.
- **Kỳ vọng:** phê duyệt của chủ dự án là sự kiện một lần cho lock này (điều khoản 3 của 17k, quyết định của phiên A5), không phải thuộc tính sinh ra mỗi lần chạy.
- **Không phải vi phạm điều khoản 3:** template, evidence, adapter và mã cổng không đổi; cổng chạy thật khi nạp mô hình. Lock hiện có đúng: hash khớp file thật. Không ảnh hưởng số nào.
- **Ảnh hưởng:** một người chạy lại, kể cả với cache khác, nhận một lock trông như được chủ dự án duyệt ở ngày cũ. Hash cổng khi đó chỉ chứng minh lock khớp cache, không chứng minh đó là bản đã xét giấy phép.
- **Cách sửa:** thêm hằng `EMBEDDING_SHA256 = "e2c87273d7ac43ad…"` và kiểm trong `cache_files`; kiểm `refs/main == HF_REVISION`; bắt buộc tham số `--approval-ref` để `lock` không có mặc định `CLEARED`, hoặc đổi hướng dẫn mục 5 thành dùng lại lock đã commit. Sau khi sửa phải cập nhật `code_sha256`: chạy lại `lock`/`infer`/`score` sang thư mục mới, hoặc giữ nguyên run và ghi rõ mã sửa sau run.

**Q2. Câu "Kết quả thấp là hợp lệ" trộn hai nguyên nhân chưa tách được và có một vế chưa có nguồn.**
- **Vị trí:** `35_deepparse_zs_results.md:6`.
- **Vế "20 nước":** có nguồn, nhưng báo cáo không dẫn. Model card ở `deepparse_cache_v1/…/README.md` (gitignored) ghi "addresses of 20 countries" (ĐÃ KIỂM).
- **Vế "không có tiếng Việt":** **chưa kiểm được**. Model card không liệt kê tên nước, gói `deepparse` không có chuỗi "vietnam", và tài liệu nguồn ở mạng tôi không được đọc. Câu này có thể đúng, nhưng là suy ra từ nguồn ngoài repo. `research/R10_baselines_libraries.md:219` đã ghi "20 nước phương Tây", cũng chưa có nguồn cho phần "phương Tây".
- **Vế nguyên nhân:** câu kết luận nêu "mô hình" và "ánh xạ khóa" như lời giải thích, trong khi mục 4 nói đúng là không tách được hai phần. Ánh xạ tự nó chặn phần lớn `TinhThanh`: chỉ 32/99 span gold bắt đầu bằng "tỉnh" (20 dạng TP, 47 dạng khác), nên ít nhất 67/99 không thể đúng dù mô hình gắn tag ra sao. Vậy `TinhThanh` F1 0,0357 phản ánh ánh xạ không kém gì mô hình.
- **Nguy cơ đọc sai:** đọc thành "Deepparse không phù hợp với tiếng Việt". `R10_…:219` đã viết "Đã chứng minh không hiệu quả". Model card còn báo zero-shot 41 nước 83,46% (36,26%–96,02%) theo độ đo khác, cho thấy biên độ rộng và không so được với số này.
- **Cách sửa:** viết lại, ví dụ: "Con số là hợp lệ như phép đo của cấu hình DP-ZS-FT cộng mapping khóa `dp_native_literal_v1` trên 100 mẫu test; nó không phải đánh giá Deepparse nói chung. Mô hình huấn luyện trên địa chỉ 20 nước (model card); việc danh sách đó không có Việt Nam chưa kiểm được trong repo. Không tách được phần do mô hình và phần do mapping." Ghi model card thành nguồn; nếu muốn giữ "không có tiếng Việt" thì chủ dự án kiểm danh sách nước ở nguồn gốc rồi dẫn.

### NHỎ

**N1. Test của gói không buộc script với cổng và không phủ `score`.** Test `PENDING` là thật: gọi `validate_resource_lock` và phá cổng thì bắt được. Nhưng nó kiểm **cổng**, không kiểm **script đi qua cổng**. Đột biến chạy trong bộ nhớ trên `tests/test_deepparse_zs.py` (ĐÃ KIỂM):

| Đột biến | Kết quả |
|---|---|
| `infer` dùng adapter không khóa, bỏ cổng | **Sống sót** |
| `score` bỏ kiểm prediction khớp raw tag | **Sống sót** |
| `score` bỏ kiểm tái lập điểm công bố baseline | **Sống sót** |
| `token_alignment_coverage` cố định 1,0 | **Sống sót** |
| `build_lock` ghi `PENDING` | Bị bắt |
| `exact` tính trên nhãn sai | Bị bắt |

Việc "`infer` đi qua cổng" hiện dựa vào đọc `scripts/87_run_deepparse_zs.py:187` và lần chạy lại của tôi. Vị trí: `tests/test_deepparse_zs.py`. Sửa: một test patch `LockedDeepparseFastTextAdapter` để lock `PENDING` làm `infer` dừng trước khi ghi `work`; thêm assert coverage; một test `score` với fixture nhỏ. 17k không liệt kê test bắt buộc nên không tính là thiếu hợp đồng. Mức `embedding` `PENDING` cũng chưa có test riêng, dù tôi thử thì cổng từ chối đúng.

**N2. `fetch` tải `main` rồi mới kiểm commit.** `scripts/87_run_deepparse_zs.py:97-101`. Nội dung chưa xét giấy phép đã xuống đĩa trước khi bị từ chối, và `fetch` sẽ không chạy được khi Hub rời commit dù commit cũ còn tồn tại. Báo cáo mục 5 có nêu hành vi này. Sửa: `revision=HF_REVISION`, sau đó kiểm Deepparse offline còn nạp được từ cache đó (Deepparse có thể cần `refs/main`; chưa kiểm).

**N3. Nghĩa vụ ghi nguồn được nêu nhưng chưa thực hiện trong báo cáo.** `35_deepparse_zs_results.md:13` nói có nghĩa vụ; câu ghi công Grave et al. 2018 và đường dẫn CC-BY-SA 3.0 chỉ có trong `resource_lock.json` và evidence Sprint 3. Giấy phép nêu đúng: MIT cho trọng số (model card cục bộ `license: mit`, ĐÃ KIỂM), CC-BY-SA 3.0 cho embedding, LGPLv3 cho thư viện (evidence Sprint 3, ĐÃ KIỂM). Dự án không phân phối bản chuyển thể nên ShareAlike chưa kích hoạt. Sửa: thêm một dòng ghi nguồn cùng link giấy phép vào báo cáo 35 và chương `docs/report/` khi đưa số vào.

**N4. Lock mới cũng mở cổng DP-FT-FT.** `model_family: "DP-FT-FT"` là bắt buộc vì `zero_shot_gate` dùng chính khóa này (`deepparse_locked_adapter.py:14-18`); `status` chỉ để đọc, cổng không xét. Không sai ở gói này, nhưng DP-FT-FT chưa được đưa vào phạm vi (quyết định 10), nên lock này không phải là phép huấn luyện. Sửa: ghi một câu trong báo cáo 35 hoặc quyết định của chủ dự án; không đổi mã cổng.

**Ghi nhận, không tính phát hiện:**
- Thư mục mang ngày 20261103 trong khi chạy 02/11, đúng tên prompt quy định.
- `POST_HOC_SECONDARY` có trong báo cáo, `metrics.json`, `run_manifest.json`; năm CSV không có cột này, nên ai đọc CSV riêng lẻ cần xem manifest.
- Báo cáo mục 3 viết cơ chế dấu phẩy là "suy luận từ mã"; thực ra đã đo được, mục 5 bên dưới.
- `configs/deepparse_native_mapping_v1.json` còn `status` cũ `IMPLEMENTED_NOT_VALIDATED_WITH_REAL_MODEL_BLOCKED_RAM`. Là file khóa, không sửa; chỉ lưu ý khi đọc.

## 4. Kiểm riêng cho A5

| # | Mục | Kết quả | Mức |
|---|---|---|---|
| 1 | Cổng khóa không đổi | Template, evidence, hai adapter, `resources.py`, `deepparse_training.py`: không có diff so với HEAD, commit cuối 13/10. Hash trong `run_manifest.json` khớp file hiện tại. | ĐÃ KIỂM |
| 1 | Lock có hash thật | 11 file thường khớp `sha256sum` độc lập. 5 mục còn lại là symlink, `find -type f` của Git Bash không thấy; `validate_resource_lock` hash đủ 16 mục trong lần tôi chạy lại và qua. Chạy lại `lock` cho file giống từng byte. | ĐÃ KIỂM |
| 1 | Script nạp qua cổng | `infer` gọi `LockedDeepparseFastTextAdapter`, adapter gọi `zero_shot_gate` trước `construct_parser` với `checkpoint=None`. | ĐỌC MÃ + chạy thật |
| 1 | Cổng từ chối | `PENDING` ở từng thành phần, thiếu revision, sai family, sai hash, file không khai báo đều bị từ chối. | ĐÃ KIỂM |
| 1 | `lock` tự ghi `CLEARED` | **Có**, xem Q1. | ĐÃ KIỂM |
| 2 | Không rò gold | `infer` chỉ đọc `test_input.jsonl` có kiểm hash; `score` là tiến trình riêng và đòi manifest `DECLARED_BEFORE_SCORING`. | ĐÃ KIỂM |
| 2 | Mapping không đổi | `MAPPING_VERSION = dp_native_literal_v1`; `deepparse_adapter.py` và `configs/deepparse_native_mapping_v1.json` không có commit mới. | ĐÃ KIỂM |
| 2 | Không chọn trên test | Không có ngưỡng, seed huấn luyện hay biến thể; tham số đều cố định từ adapter Sprint 3. Thư mục chỉ có `_v1`. Bản chạy lại của agent không còn nên không loại trừ tuyệt đối được, nhưng không có tham số nào để chọn. | ĐÃ KIỂM + ĐỌC MÃ |
| 3 | support5 công bằng | **Có.** Cùng một bộ lọc 5 nhãn áp cho gold và prediction của cả bốn hệ, gold 431 cho mọi hệ. Prediction `Ngo/Hem` của baseline (14 / 9 / 14) bị bỏ như nhau; DP không có prediction ngoài 5 nhãn. 4/73 FP `TenDuong` của DP chồng gold `Ngo/Hem` (`s3_5230a7d17ed4760a`, `s3_876e4794db1a2ac5`, `s3_c37e081c3cf296c2`, `s3_ef1a4fc427e9e5da`), đúng như mục 4 báo cáo nêu, ảnh hưởng nhỏ. | ĐÃ KIỂM |
| 3 | full11 tái lập báo cáo 11 | P, R, F1, CI và đúng trọn mẫu của ba baseline khớp `11_reliability_results.md:31-33`. | ĐÃ KIỂM |
| 3 | Hash prediction đã freeze | Ba file khớp `all_test_predictions_frozen.json`. | ĐÃ KIỂM |
| 3 | Run PHOBERT-CRF | `…/dacn-s3-final-infer-20261005-v4/pcrf_test/predictions.jsonl`, đúng run Sprint 3 đã công bố (100 mẫu `ok`). | ĐÃ KIỂM |
| 4 | Giấy phép | Đúng, xem N3. Bình luận issue #327 chưa kiểm lại vì không gọi mạng. | ĐÃ KIỂM một phần |
| 5 | "Chạy lại trùng hash" | Thư mục chạy lại của agent không còn. Tôi tự chạy lại offline và xác nhận tuyên bố (mục 5). | ĐÃ KIỂM |
| 6 | Rò dữ liệu | 11 file (8 trong run, script, test, báo cáo): 0 chuỗi đầy đủ, 0 span gold ≥ 9 ký tự, 0 số điện thoại. `metrics.json` không chứa `sample_id`. Đường dẫn máy duy nhất là `cd /mnt/d/DACN` trong khối lệnh báo cáo, không có tên người dùng. Lớn nhất 24 KiB, tổng 8 file run khoảng 44 KiB. `TEXT` trong test là chuỗi tổng hợp. Prediction và cache bị `.gitignore` dòng 12 chặn. | ĐÃ KIỂM |
| 7 | AGENTS.md mục 7 | `pathlib`, kiểm hash đầu vào, `utf-8-sig` cả 5 CSV, từ chối ghi đè, không đường dẫn tuyệt đối trong mã. Seed bootstrap cố định; suy luận không lấy mẫu. `score` lỗi rõ khi thiếu file. | ĐÃ KIỂM |

## 5. Bảng đối chiếu số

"Mẫu căn chỉnh" và các số dưới đây tính từ `predictions.jsonl`, `raw_native.jsonl`, gold và prediction đã freeze, gồm một bộ ánh xạ viết lại riêng từ raw tag. Bootstrap, hoán vị và Holm viết lại bằng numpy, cùng seed 20261014, B = 10.000. Script đối chiếu tự động mọi ô P/R/F1/CI, Δ, CI ghép cặp và p Holm với `metrics.json`: **0 lệch** ở dung sai 1e-9.

| Chỉ số | Báo cáo | Tự tính | Khớp |
|---|---|---|---|
| Gold test | 100 mẫu / 446 span; support5 431 | 100 / 446; 431 | Có |
| DP support5 tp/fp/fn | 101/130/330 | 101/130/330 | Có |
| DP support5 P, R, F1 | 0,4372; 0,2343; 0,3051 [0,2640; 0,3440] | như vậy | Có |
| DP full11 tp/fp/fn, F1 | 101/130/345; 0,2984 [0,2577; 0,3367] | như vậy | Có |
| HEUR-JW support5 | 377/19/54; F1 0,9117 [0,8770; 0,9420]; 63/100 [0,54; 0,72] | như vậy | Có |
| CRF-INDEP support5 | 389/33/42; F1 0,9121 [0,8717; 0,9475]; 77/100 [0,68; 0,85] | như vậy | Có |
| PHOBERT-CRF support5 | 426/6/5; F1 0,9873 [0,9758; 0,9965]; 94/100 [0,89; 0,98] | như vậy | Có |
| Ba baseline full11 | 390/20/56; 398/33/48; 439/7/7; F1 0,9112; 0,9076; 0,9843 | như vậy | Có |
| Đúng trọn mẫu DP | 0/100, `DEGENERATE` | 0, `DEGENERATE` | Có |
| Δ support5 | −0,6066; −0,6069; −0,6821 | như vậy, CI khớp | Có |
| Δ full11 | −0,6128; −0,6093; −0,6859 | như vậy, CI khớp | Có |
| McNemar b/c | 0/63; 0/77; 0/94 (full11 0/93) | như vậy | Có |
| p McNemar Holm | < 10⁻¹⁸; < 10⁻²²; < 10⁻²⁷ | 2,17e-19; 2,65e-23; 3,03e-28 (full11: 6,06e-28) | Có |
| p hoán vị Holm | 0,0003, là sàn | 0 hoán vị cực trị, 3/10.001 = 0,0003 | Có |
| Theo nhãn DP | SoNha 48/18/40 F1 0,6234; PhuongXa 31/18/58 0,4493; QuanHuyen 6/10/50 0,1667; TenDuong 14/73/85 0,1505; TinhThanh 2/11/97 0,0357 | như vậy, CI khớp | Có |
| Nhãn không hỗ trợ | Ngo/Hem 0/0/13; Khac 0/0/2 `LOW_SUPPORT`; 4 nhãn không support | như vậy | Có |
| Căn chỉnh | 94/100; 6 hỏng; 1.137/1.206 = 94,28% | như vậy | Có |
| Token ánh xạ | 477/1.206 = 39,55% | 477 | Có |
| Abstain | 11 = 6 + 5 | 6 hỏng + 5 không span | Có |
| Nhóm bị bỏ | 319 và 3 | 319 và 3; 153 direct + 78 prefix | Có |
| Tag theo token | Province 521, Municipality 245, StreetName 224, PostalCode 108, StreetNumber 73, Unit 13; tổng 1.184 | như vậy | Có |
| Lệch token | 22, lệch 3–4 mỗi mẫu | 4, 3, 4, 4, 3, 4; tổng 22 | Có |
| Dấu phẩy dính liền | cả 6 mẫu hỏng, không mẫu căn chỉnh được nào | Cả 6 có 3–4 dấu phẩy dính; 0/94 mẫu căn chỉnh được có; không mẫu nào có khoảng trắng trước phẩy | Có |
| Cơ chế dấu phẩy | "suy luận từ mã" | **Đo được:** ở cả 6 mẫu, độ lệch token bằng đúng số dấu phẩy dính và token gốc bằng đúng chuỗi bỏ phẩy, hạ chữ, tách khoảng trắng | Có, mạnh hơn báo cáo |
| Độ trễ | khoảng 31 ms/mẫu căn chỉnh | 30,79 ms trên 94 mẫu | Có |
| `pip freeze` | 80 gói | 80 | Có |
| Tổng tải | khoảng 4,2 GiB | archive 4.496.886.212 byte = 4,19 GiB | Có |
| Embedding sau giải nén | 7.238.894.263 byte | như vậy | Có |
| CSV | 8×24, 44×11, 6×21, 1×9, 6×2; UTF-8-sig; không trùng | như vậy | Có |
| Bộ test | 719, 711 PASS / 8 SKIP / 0 FAIL | 719, OK (skipped=8) | Có |

**Chạy lại offline.** `infer` trong `~/.venv_deepparse`, `score` trong `~/.venv_dacn`, mọi socket bị từ chối, `HF_HUB_OFFLINE=1`, đầu ra trong scratchpad, cache không đổi mtime:

| Kiểm | Kết quả |
|---|---|
| `raw_native.jsonl` | Trùng hash |
| `predictions.jsonl` | Trùng khi bỏ `latency_ms` |
| `metrics.json`, 5 CSV | Trùng hash |
| `resource_lock.json` chạy lại `lock` | Giống từng byte |
| `pip_freeze`, `code_sha256`, `inputs_sha256`, hash freeze, hash gold | Giống manifest |

Chẩn đoán thêm (không có trong báo cáo, không cần thêm): 6 mẫu hỏng chứa 29 span gold, 28 thuộc support5. Trên 94 mẫu căn chỉnh được, DP support5 F1 là 0,3186, nên căn chỉnh hỏng không phải nguyên nhân chính của số thấp.

## 6. Chưa kiểm

| Mục | Lý do |
|---|---|
| Thư mục chạy lại của agent | Không còn; đã thay bằng lần chạy lại của tôi. Tôi không chạy lại `fetch`. |
| Thứ tự "đọc model card trước khi tải" của 17k bước 1 | Không có vết trong repo; chỉ thấy `fetch` kiểm commit sau khi tải. |
| Bình luận trong issue #327 và model card trên Hub ở thời điểm hiện tại | Không gọi mạng. Bản model card cục bộ đã đọc. |
| Việc gói có dừng và hỏi trước khi tạo lock | Không có vết trong repo ngoài câu trong báo cáo và lock. Phiên giao việc xác nhận chủ dự án đã cho phép. |
| "Không có tiếng Việt" trong dữ liệu huấn luyện | Xem Q2. |
| Thu hẹp `fetch` về `revision=HF_REVISION` có nạp được offline không | Chưa thử, cần mạng. |

## 7. Đối chiếu hợp đồng 17k

| Yêu cầu | Trạng thái |
|---|---|
| Bước 1: giấy phép, ngưỡng 15 GiB | Đáp ứng; thứ tự không kiểm được |
| Bước 2: bản cố định, version + freeze trong manifest | Đáp ứng; `~/.venv_deepparse` Python 3.11.16 |
| Bước 3: không sửa mã khóa, không vòng cổng | Đáp ứng; lock mới theo phép chủ dự án, xem Q1 về cách sinh |
| Bước 4: chỉ văn bản, raw tag trước ánh xạ, mapping khóa, prediction trong interim | Đáp ứng |
| Bước 5: support5, full11, CI như WP3a, coverage, mẫu hỏng, so ba baseline từ freeze | Đáp ứng |
| Bước 6: `POST_HOC_SECONDARY`, kết quả thấp hợp lệ, không kết luận DP-FT-FT | Đáp ứng một phần: câu hợp lệ cần viết lại (Q2) |
| XONG KHI: số, manifest đủ hash, test PASS, bộ test cũ không đổi, không commit | Đáp ứng |
| Không đụng `requirements.txt` và runtime khác | Đáp ứng |

## 8. Bước tiếp theo

**Gửi lại agent với danh sách sửa:** Q1, Q2 là điều kiện commit; N1 và N3 nên làm cùng lượt vì rẻ; N2, N4 tùy điều phối. Q2 và N3 chỉ sửa báo cáo. Q1 và N1 chạm `scripts/87` và test: nếu sửa `scripts/87`, hash mã trong manifest sẽ lệch file. Khuyến nghị giữ nguyên run và ghi rõ trong báo cáo "mã sửa sau run, logic sinh số không đổi", hoặc chạy lại sang `_v2` (không cần mạng, khoảng vài phút). Không đổi con số nào.

**Việc tài liệu còn thiếu, điều phối làm khi commit, không tính lỗi của gói:**
- `24_owner_decisions_20261015.md`: thêm quyết định "cho tạo lock mới `CLEARED` trong phiên A5, 02/11/2026"; hiện phê duyệt chỉ ghi trong báo cáo 35 và lock. Đóng ý "Chưa kiểm model card" của mục 4 và mục "Điều mở lại".
- `AGENTS.md`: mục 5 thêm `87_run_deepparse_zs.py`, `test_deepparse_zs.py`; mục 9 thêm trạng thái A5, `~/.venv_deepparse` là runtime thứ tư; số test 719 / 711 / 8 / 0.
- `docs/data_quality.md`, `README.md`: thêm dòng run DP-ZS-FT và giới hạn.
- `14_group1_summary.md`: bảng T0 thêm hàng DP-ZS-FT, nhãn `POST_HOC_SECONDARY`.
- `docs/sprints/sprint_04/README.md`: mục lục thêm 17k, 35, review này.
- `docs/report/`: thêm số vào chương kết quả, ghi nguồn embedding (N3), cập nhật nguồn cho `79_check_report_numbers.py` nếu có số mới.
- `research/R10_baselines_libraries.md:219` và các câu kế thừa cùng ý: rà lại "phương Tây", "đã chứng minh không hiệu quả" theo Q2 trước khi dẫn vào báo cáo.
