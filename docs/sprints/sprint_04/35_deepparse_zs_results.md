# 35. Baseline Deepparse không huấn luyện (DP-ZS-FT) — gói A5

**Ngày chạy:** 02/11/2026. **Nhãn:** `POST_HOC_SECONDARY`. Test Sprint 3 (100 mẫu / 446 span) đã bị quan sát; hàng này chỉ lấp bảng T0, không dùng để chọn gì.
**Mã:** `scripts/87_run_deepparse_zs.py`, `tests/test_deepparse_zs.py`. **Đầu ra:** `data/processed/evaluation/sprint04/deepparse_zs_20261103_v1/` (`resource_lock.json`, `run_manifest.json`, `metrics.json`, `tables/*.csv`). Prediction và raw tag có chứa địa chỉ nên chỉ nằm ở `data/interim/modeling/sprint04/deepparse_zs_20261103_v1/` (gitignored).

**Kết luận:** DP-ZS-FT đạt F1 0,3051 trên 5 nhãn hỗ trợ và 0,2984 trên 11 nhãn, không mẫu nào đúng trọn địa chỉ, thấp hơn rõ cả ba baseline. Đây là phép đo hợp lệ của cấu hình DP-ZS-FT cộng mapping khóa `dp_native_literal_v1` trên 100 mẫu test, không phải đánh giá Deepparse nói chung. Mô hình huấn luyện trên địa chỉ của 20 nước (model card); danh sách nước chưa kiểm được trong repo. Không tách được phần do mô hình và phần do mapping: riêng `TinhThanh`, 67/99 span gold không bắt đầu bằng "tỉnh" nên mapping không thể cho đúng, dù mô hình gắn tag thế nào. Số này **không** nói gì về DP-FT-FT, vì DP-FT-FT chưa chạy.

## 1. Giấy phép và tài nguyên (kiểm trước khi tải)

| Thành phần | Phiên bản | Giấy phép | Bằng chứng |
|---|---|---|---|
| Trọng số parser `deepparse/fasttext-base` | commit `fd3d3b5c…`; `model.safetensors` SHA-256 `9cce032b…`, trùng blob ở revision `908f403d…` đã audit Sprint 3 | MIT | Model card (`license: mit`, kiểm 02/11/2026, mục 4 của [24](24_owner_decisions_20261015.md) trước đó chưa kiểm được); GRAAL-Research/deepparse#327, bình luận của collaborator MAYAS3 |
| Embedding `cc.fr.300.bin` | ETag `3d752cc6…-537`, 7.238.894.263 byte sau giải nén | CC-BY-SA 3.0 (nghiên cứu được; có nghĩa vụ ghi nguồn; ShareAlike khi phân phối bản chuyển thể) | Trang fastText crawl-vectors, audit Sprint 3 |
| Thư viện | deepparse 0.11.0, poutyne 1.17.4, torch 2.8.0+cpu, fasttext-wheel 0.9.2, Python 3.11.16 | deepparse: LGPLv3 | `pip freeze` đủ 80 gói trong `run_manifest.json` |

Tổng tải khoảng 4,2 GiB, dưới ngưỡng dừng 15 GiB. Môi trường riêng `~/.venv_deepparse`; không cài gì vào runtime khác.

**Ghi nguồn embedding.** Vector fastText của Facebook Research: E. Grave, P. Bojanowski, P. Gupta, A. Joulin, T. Mikolov, *Learning Word Vectors for 157 Languages* (2018), <https://arxiv.org/abs/1802.06893>. Giấy phép: [CC-BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Gói này không chỉnh sửa hay phân phối embedding.

**Cổng khóa.** Cổng Sprint 3 ban đầu chặn với `RESOURCE_EVIDENCE_PENDING:base_checkpoint` vì template còn `PENDING`. Gói dừng và hỏi; chủ dự án cho phép tạo lock mới với `license_status = "CLEARED"` (chọn "Cho tạo lock mới" trong phiên A5, 02/11/2026). Lock mới là `resource_lock.json` trong thư mục run, liệt kê hash file thật. Template, file evidence, adapter và mã cổng không sửa; cổng vẫn chạy nguyên khi nạp mô hình. Test xác nhận lock `PENDING` ở từng thành phần vẫn bị từ chối, và `infer` dừng trước khi ghi file nào.

Lock mang `model_family: "DP-FT-FT"` chỉ vì cổng zero-shot dùng khóa đó. Đây không phải phép huấn luyện; DP-FT-FT vẫn ngoài phạm vi.

## 2. Kết quả T0 (100 mẫu; CI bootstrap theo mẫu 95%, B = 10.000, seed 20261014 như WP3a)

Hàng baseline tính từ prediction đã freeze (hash khớp, không chạy lại); hàng full11 tái lập đúng điểm công bố và CI ở [11](11_reliability_results.md).

**Tập nhãn hỗ trợ (5 trường, 431 span):** gold và prediction đều chỉ giữ `SoNha`, `TenDuong`, `PhuongXa`, `QuanHuyen`, `TinhThanh`.

| Hệ | tp / fp / fn | P | R | F1 | Đúng trọn mẫu |
|---|---|---|---|---|---|
| DP-ZS-FT | 101 / 130 / 330 | 0,4372 [0,3816; 0,4915] | 0,2343 [0,1995; 0,2682] | **0,3051 [0,2640; 0,3440]** | 0/100 (CI `DEGENERATE`) |
| HEUR-JW | 377 / 19 / 54 | 0,9520 [0,9221; 0,9779] | 0,8747 [0,8326; 0,9129] | 0,9117 [0,8770; 0,9420] | 63/100 [0,54; 0,72] |
| CRF-INDEP | 389 / 33 / 42 | 0,9218 [0,8863; 0,9529] | 0,9026 [0,8548; 0,9443] | 0,9121 [0,8717; 0,9475] | 77/100 [0,68; 0,85] |
| PHOBERT-CRF | 426 / 6 / 5 | 0,9861 [0,9743; 0,9954] | 0,9884 [0,9767; 0,9977] | 0,9873 [0,9758; 0,9965] | 94/100 [0,89; 0,98] |

**Full11 (446 span; gold của nhãn không hỗ trợ tính FN):**

| Hệ | tp / fp / fn | P | R | F1 | Đúng trọn mẫu |
|---|---|---|---|---|---|
| DP-ZS-FT | 101 / 130 / 345 | 0,4372 [0,3816; 0,4915] | 0,2265 [0,1922; 0,2600] | **0,2984 [0,2577; 0,3367]** | 0/100 (CI `DEGENERATE`) |
| HEUR-JW | 390 / 20 / 56 | 0,9512 [0,9212; 0,9779] | 0,8744 [0,8337; 0,9114] | 0,9112 [0,8773; 0,9415] | 63/100 [0,54; 0,72] |
| CRF-INDEP | 398 / 33 / 48 | 0,9234 [0,8886; 0,9539] | 0,8924 [0,8450; 0,9348] | 0,9076 [0,8675; 0,9436] | 77/100 [0,68; 0,85] |
| PHOBERT-CRF | 439 / 7 / 7 | 0,9843 [0,9720; 0,9936] | 0,9843 [0,9720; 0,9936] | 0,9843 [0,9720; 0,9936] | 93/100 [0,88; 0,97] |

**So sánh ghép cặp (DP-ZS-FT − baseline, cùng 100 mẫu):** Holm trong họ 3 phép của từng thước đo; b/c là McNemar trên đúng trọn mẫu (b = DP đúng, baseline sai).

| Thước đo | Baseline | Δ F1 | CI ghép cặp | b/c | p hoán vị Holm | p McNemar Holm |
|---|---|---|---|---|---|---|
| support5 | HEUR-JW | −0,6066 | [−0,6465; −0,5686] | 0/63 | 0,0003 | < 10⁻¹⁸ |
| support5 | CRF-INDEP | −0,6069 | [−0,6484; −0,5664] | 0/77 | 0,0003 | < 10⁻²² |
| support5 | PHOBERT-CRF | −0,6821 | [−0,7212; −0,6449] | 0/94 | 0,0003 | < 10⁻²⁷ |
| full11 | HEUR-JW | −0,6128 | [−0,6532; −0,5739] | 0/63 | 0,0003 | < 10⁻¹⁸ |
| full11 | CRF-INDEP | −0,6093 | [−0,6510; −0,5687] | 0/77 | 0,0003 | < 10⁻²² |
| full11 | PHOBERT-CRF | −0,6859 | [−0,7253; −0,6483] | 0/93 | 0,0003 | < 10⁻²⁷ |

p hoán vị 0,0003 là sàn của 10.000 hoán vị sau Holm, không phải giá trị chính xác.

**Theo nhãn (DP-ZS-FT):**

| Nhãn | Support | tp / fp / fn | F1 |
|---|---|---|---|
| SoNha | 88 | 48 / 18 / 40 | 0,6234 [0,5223; 0,7152] |
| PhuongXa | 89 | 31 / 18 / 58 | 0,4493 [0,3358; 0,5556] |
| QuanHuyen | 56 | 6 / 10 / 50 | 0,1667 [0,0571; 0,2899] |
| TenDuong | 99 | 14 / 73 / 85 | 0,1505 [0,0851; 0,2222] |
| TinhThanh | 99 | 2 / 11 / 97 | 0,0357 [0,0000; 0,0893] |
| Ngo/Hem, Khac | 13, 2 | 0 / 0 / 13, 0 / 0 / 2 | 0 (không hỗ trợ; `Khac` `LOW_SUPPORT`) |

`ToaNha/CanHo`, `MocDinhVi`, `HuongDi`, `GhiChu`: `NOT_EVALUABLE_NO_GOLD_SUPPORT`. T1: `NOT_IMPLEMENTED` (mô hình không có đầu T1). Bảng đầy đủ ở `tables/label_metrics.csv`.

## 3. Căn chỉnh và ánh xạ

| Chỉ số | Giá trị |
|---|---|
| Mẫu căn chỉnh được | 94/100 |
| Mẫu căn chỉnh hỏng (bị từ chối, tính abstain) | 6/100 |
| Coverage căn chỉnh token | 1.137/1.206 = 94,28% |
| Token được ánh xạ sang nhãn schema | 477/1.206 = 39,55% |
| Mẫu abstain | 11/100 (6 hỏng căn chỉnh + 5 căn chỉnh được nhưng không có span) |
| Nhóm tag bị bỏ vì tag mơ hồ/không hỗ trợ | 319 nhóm |
| Nhóm bị bỏ vì nhiều đơn vị hành chính trong một nhóm | 3 nhóm |

**Tag gốc theo token:** `Province` 521, `Municipality` 245, `StreetName` 224, `PostalCode` 108, `StreetNumber` 73, `Unit` 13 (1.184 token của cả 100 mẫu; thiếu 22 token so với 1.206 token thô, đúng bằng tổng độ lệch ở 6 mẫu hỏng).

**Cả 6 mẫu hỏng đều có dấu phẩy dính liền chữ sau, và không mẫu căn chỉnh được nào có dạng này.** Đo được: ở cả 6 mẫu, độ lệch token (4, 3, 4, 4, 3, 4) bằng đúng số dấu phẩy dính, nên token hai bên dấu phẩy bị gộp lại và adapter từ chối theo đúng quy tắc khóa.

## 4. Giới hạn

- Số đo là **mô hình cộng ánh xạ khóa `dp_native_literal_v1`**, không tách được hai phần. `Province` và `Municipality` chỉ thành nhãn khi có tiền tố tường minh; riêng `TinhThanh` chỉ nhận tiền tố `tỉnh`, nên 67/99 span gold của nhãn này (trong đó có dạng "TP. …") không thể đúng. Mapping không được chỉnh theo kết quả test.
- Bước suy luận không đọc gold: đầu vào chỉ gồm `sample_id` và `text`, mọi span dẫn lại được từ raw tag (`score` dừng nếu lệch).
- 6 mẫu hỏng căn chỉnh tính toàn bộ là FN; đây là quy tắc đã khóa, không phải ước lượng riêng cho mô hình.
- Thước đo support5 vẫn tính FP khi Deepparse đặt `TenDuong` lên vùng gold là `Ngo/Hem` (nhãn bị loại khỏi gold ở thước đo này).
- Test nhỏ và đã bị quan sát; không có dev cho hàng này vì không có gì để chọn.
- Không kết luận về DP-FT-FT; quyền fine-tune có trong issue #327 nhưng gói huấn luyện chưa được đưa vào phạm vi (quyết định 10 của [24](24_owner_decisions_20261015.md)).

## 5. Tái lập

```bash
cd /mnt/d/DACN
PY=~/.venv_deepparse/bin/python
$PY -m scripts.87_run_deepparse_zs fetch
$PY -m scripts.87_run_deepparse_zs lock  --output <thư mục mới> --approval-ref "24_owner_decisions_20261015.md#11"
$PY -m scripts.87_run_deepparse_zs infer --output <thư mục mới> --work-dir <thư mục work mới>
~/.venv_dacn/bin/python -m scripts.87_run_deepparse_zs score --output <thư mục mới> --work-dir <thư mục work mới>
```

Chạy lại từ đầu sang thư mục mới (02/11/2026): `resource_lock.json`, `raw_native.jsonl`, `metrics.json`, mọi CSV trùng hash với run chính; `predictions.jsonl` trùng khi bỏ cột độ trễ (trung bình khoảng 31 ms/mẫu căn chỉnh được trên CPU). `fetch` từ chối nếu `main` trên Hub rời commit đã kiểm giấy phép, nhưng chỉ sau khi đã tải về; `lock` không có mặc định: bắt buộc `--approval-ref`, và từ chối embedding sai hash hoặc commit Hub khác.

**Mã sửa sau run.** Sau review độc lập, `scripts/87_run_deepparse_zs.py` được sửa (kiểm hash embedding, kiểm `refs/main`, `--approval-ref`), nên `code_sha256` trong `run_manifest.json` của run (`f2c45527…`) lệch script hiện tại (`aff6ab68…`). Chín file mã còn lại không đổi. Run `deepparse_zs_20261103_v1` giữ nguyên, lock của nó vẫn mang câu phê duyệt cũ; tham chiếu phê duyệt là quyết định 11 của [24](24_owner_decisions_20261015.md).

Các file kết quả đã được chạy lại offline từ mã sửa (`lock`, `infer`, `score` với `HF_HUB_OFFLINE=1`, đầu ra ngoài repo, 02/11/2026): `raw_native.jsonl`, `metrics.json` và 5 CSV trùng hash với run; `predictions.jsonl` trùng khi bỏ độ trễ. Lock tạo mới chỉ khác lock của run ở trường phê duyệt.

Năm CSV đều UTF-8-sig, không bản ghi trùng: `system_metrics` 8 dòng × 24 cột, `label_metrics` 44 × 11, `paired_comparisons` 6 × 21, `alignment` 1 × 9, `native_tags` 6 × 2. Đầu ra trong `data/processed` không chứa chuỗi địa chỉ.

Bộ test (`~/.venv_dacn`): mốc trước gói 713 test; sau gói 727 test, 719 PASS / 8 SKIP / 0 FAIL (14 test của gói).
