# Gói A6: T1-PIPE từ chối khi tên trùng hai hệ giảm lỗi im lặng, nhưng trả giá bằng độ phủ và không phục hồi `Lai`

Ngày 03/11/2026. Run: `data/processed/evaluation/sprint04/t1_abstain_20261103_v1/`. Mã: `src/evaluation/t1_abstain.py`, `scripts/90_run_t1_abstain.py`, `tests/test_t1_abstain.py`. Số trên test Sprint 3 là `POST_HOC_SECONDARY`; không chọn gì trên test và data06.

## 1. Có cải thiện không

**Có, theo đúng tiêu chí đã khai báo trước, nhưng chỉ ở nghĩa hẹp "ít trả lời sai hơn".**

Tiêu chí (khai báo trong `run_manifest.json`, trạng thái `DECLARED_BEFORE_SCORING`): trên `synth_eval` và `data06` số lỗi im lặng giảm với CI cụm không chứa 0, và độ chính xác khi trả lời trên test không giảm. Kết quả cho hai nguồn span chính:

| Nguồn span | synth_eval: Δ lỗi im lặng (CI của Δ tỉ lệ) | data06: Δ lỗi im lặng (CI) | test: Δ độ chính xác khi trả lời | Kết luận |
|---|---|---|---|---|
| HEUR-JW | 631 → 162 (−469) [−0,326; −0,054] | 409 → 58 (−351) [−0,763; −0,288] | +0,012 [−0,006; +0,062] | IMPROVED |
| CRF-INDEP | 621 → 155 (−466) [−0,324; −0,052] | 408 → 57 (−351) [−0,763; −0,288] | 0,000 (1,000 → 1,000) | IMPROVED |

Nhưng những điều sau đều đo được và không được giấu:

- **Độ phủ giảm mạnh.** synth_eval 0,785 → 0,540; data06 1,000 → 0,395; test 0,953 → 0,766 (HEUR-JW). CI của Δ độ phủ không chứa 0 ở cả ba tập.
- **Accuracy toàn phần giảm** vì từ chối tính là không đúng: synth_eval −0,032 [−0,068; −0,010]; test −0,172 [−0,370; −0,029] (0,922 → 0,750). Trên data06 accuracy **không đổi** (0,2948): từ chối chỉ biến câu trả lời sai thành "không rõ", không biến thành `Lai` đúng.
- **`Lai` recall không tăng** (synth_eval 0,295; data06 0,295, y hệt T1-PIPE). Mục tiêu "nhận ra địa chỉ lai" của T1 chưa được giải quyết; A6 chỉ làm hệ thống ngừng khẳng định sai.
- **Test: mất 11 câu trả lời đúng để tránh 1 lỗi.** Cả 11/11 mẫu `cu` có tên phường trùng (thẻ D) đều bị từ chối (đúng dạng văn bản mà A1 đã làm sai 11/11). McNemar chính xác 0 so 11 (p = 0,001). Lỗi im lặng trên test chỉ giảm 2 → 1 (HEUR-JW) và 0 → 0 (CRF-INDEP), nên "không giảm độ chính xác khi trả lời" trên test là hiệu ứng trần (đã 0,967 và 1,000), không phải bằng chứng ủng hộ mạnh.

## 2. Biến thể, chọn trên dev, số trước/sau

Biến thể khai báo trước (chỉ thêm điều kiện từ chối; cách đọc hệ không đổi; đầu ra `khong_ro` kèm mã lý do):

| Biến thể | Điều kiện từ chối | Lý do miền |
|---|---|---|
| ABS-WARD | span `PhuongXa` có ứng viên ở cả hai hệ **và** đọc phường là `cu` hay `moi` cho kết luận khác nhau | kết luận hiện tại bỏ qua phường mơ hồ; chỉ từ chối khi chính phường quyết định |
| ABS-ANY | bất kỳ span hành chính nào (phường, quận, tỉnh) trùng hai hệ | cận phủ thấp nhất, không xét phụ thuộc |
| ABS-WARD-DIST (đề xuất của tôi) | như ABS-WARD, và chuỗi có thêm span quận/huyện đọc là hệ cũ | khi có quận cũ, cách đọc `cu` và `Lai` của cùng văn bản không phân biệt được (xung đột A1); chuỗi không có quận mang dạng hai cấp của hệ mới nên giữ kết luận |

Luật chọn (khai báo trước): trên dev gộp = `t1_synth_dev` 273 + dev Sprint 3 có nhãn 54 (327 mẫu: cu 39, moi 44, `Lai` 244; span HEUR-JW). Biến thể chỉ được nhận nếu lỗi im lặng không tăng ở lớp nào và tổng giảm hẳn so với T1-PIPE; trong số đó chọn độ chính xác khi trả lời cao nhất, hòa thì độ phủ cao hơn.

| Dev gộp | Lỗi im lặng | Độ phủ | Độ chính xác khi trả lời | Accuracy |
|---|---|---|---|---|
| T1-PIPE | 157 | 0,899 | 0,466 | 0,419 |
| **ABS-WARD (chọn)** | 89 | 0,679 | 0,599 | 0,407 |
| ABS-ANY | 49 | 0,180 | 0,170 | 0,031 |
| ABS-WARD-DIST | 90 | 0,682 | 0,596 | 0,407 |

Giới hạn của việc chọn: ràng buộc "không tăng ở lớp nào" đúng theo cấu trúc (từ chối không thêm câu trả lời nên không thể tăng lỗi), nên chỉ điều kiện "giảm hẳn" có tác dụng. ABS-WARD thắng ABS-WARD-DIST chỉ vì 0,599 so với 0,596 (khác một mẫu); ABS-ANY ít lỗi nhất nhưng phần câu trả lời còn lại hầu như đều sai nên độ chính xác khi trả lời thấp. Dev có ít `cu` có tên trùng, nên dev không kiểm được cái giá phải trả ở lớp `cu`.

Bảng báo cáo (T1-PIPE → T1-PIPE-ABS = ABS-WARD, cùng span; [CI cụm 95%]):

| Tập | Nguồn span | Độ phủ | Độ chính xác khi trả lời | Lỗi im lặng | Accuracy | Macro-F1 |
|---|---|---|---|---|---|---|
| synth_eval (n=2195) | HEUR-JW | 0,785 → 0,540 | 0,634 → 0,863 [0,781; 0,921] | 631 → 162 | 0,498 → 0,466 | 0,397 → 0,436 |
| | CRF-INDEP | 0,781 → 0,540 | 0,638 → 0,869 [0,788; 0,926] | 621 → 155 | 0,498 → 0,470 | 0,396 → 0,439 |
| data06 (n=580) | HEUR-JW | 1,000 → 0,395 | 0,295 → 0,747 [0,557; 0,882] | 409 → 58 | 0,295 → 0,295 | không tính (một lớp) |
| | CRF-INDEP | 0,998 → 0,393 | 0,295 → 0,750 [0,561; 0,885] | 408 → 57 | 0,295 → 0,295 | không tính |
| test (n=64) | HEUR-JW | 0,953 → 0,766 | 0,967 → 0,980 [0,960; 1,000] | 2 → 1 | 0,922 → 0,750 | 0,925 → 0,881 |
| | CRF-INDEP | 0,938 → 0,766 | 1,000 → 1,000 | 0 → 0 | 0,938 → 0,766 | 0,985 → 0,937 |

Recall `cu`: synth_eval 0,835 → 0,765 (HEUR-JW); test 0,936 → 0,702 (HEUR-JW) và 0,915 → 0,681 (CRF-INDEP). Recall `Lai` không đổi; recall `moi` chỉ đổi ở synth_eval HEUR-JW (0,030 → 0,027, mất 1 mẫu); precision `Lai` không đổi (0,963 / 0,981 / 1,000 theo ba tập). Số từng lớp, CI và so ghép cặp đầy đủ ở `tables/main.csv`; ORACLE (cận trên, không dùng để so sánh hệ) cho kết quả gần như trùng: synth_eval 626 → 157, data06 408 → 57, test 0 → 0 với độ phủ 0,969 → 0,781.

Theo thẻ tình huống (HEUR-JW, `tables/by_situation.csv`):

| Nhóm | Tập | T1-PIPE: trả lời / đúng / sai | T1-PIPE-ABS: trả lời / đúng / sai |
|---|---|---|---|
| C và D | synth_eval (520) | 519 / 10 / 509 | 51 / 10 / 41 |
| C và D | data06 (355) | 355 / 3 / 352 | 4 / 3 / 1 |
| `cu` và D | test (11) | 11 / 11 / 0 | 0 / 0 / 0 |
| C, không D | cả ba tập | không đổi | không đổi |

Nghĩa là ABS tác động đúng vào vùng D, đúng như thiết kế, và không chạm các mẫu khác.

## 3. Phân tích: lỗi im lặng còn lại và từ chối oan (số đếm theo mẫu)

**Từ chối oan** (T1-PIPE đúng, ABS từ chối; `tables/transitions.csv`): synth_eval 70 mẫu (HEUR-JW: `cu` 69, `moi` 1; trên 1.093 câu đúng, 6,4%), CRF-INDEP 63; test 11 (cả 11 là `cu`+D); data06 0. **Lỗi tránh được:** synth_eval 469 (`Lai` 468, `cu` 1), data06 351 (đều `Lai`), test 1 (`moi`). Tỉ lệ tránh/oan là 469/70 ở dữ liệu sinh, 351/0 ở data06 và 1/11 ở test: dấu của lợi ích đảo ngược giữa tập sinh và tập thật vì cùng dạng văn bản mang nhãn ngược nhau (đã biết từ A1). Từ chối là phản ứng nhất quán với việc đó chứ không phải cách sửa nhãn.

**Lỗi im lặng còn lại, HEUR-JW synth_eval (162):** (`tables/remaining_silent_errors_summary.csv`)
- 79 mẫu `Lai` không có tên trùng nào (không có phường trùng ở bất kỳ cấp nào): chuỗi có quận+tỉnh (43) hoặc quận+tỉnh+phường (36) được đọc như một hệ duy nhất. Nhãn gold `Lai` ở đây dựa vào việc thành phần nằm ở hai hệ, nhưng gazetteer tra ra một hệ. ORACLE cũng sai cả 79.
- 65 mẫu `Lai` có **tên tỉnh trùng hai hệ** (ABS-WARD không xét cấp tỉnh; ORACLE cũng sai): 39 (quận+tỉnh+phường) + 26 (tỉnh+phường); thêm 7 mẫu cùng dạng nhưng do span sai (xem dưới). Đây là loại mà ABS-ANY sẽ chặn, nhưng ABS-ANY phủ 0,06, nên không nhận.
- 11 mẫu do span của mô hình tách sai (ORACLE đúng): `Lai` 7 + `cu` 4; 3 mẫu `cu` mà ORACLE cũng từ chối. Còn lại `cu` 4 mẫu ORACLE sai.
- CRF-INDEP (155): 79 `Lai` không có tên trùng, 64 `Lai` tỉnh trùng mà ORACLE cũng sai, 8 do span (ORACLE đúng: `Lai` 7, `cu` 1), 4 `cu` mà ORACLE cũng sai.

Kết luận từ số đếm: **span của mô hình giải thích ≤ 11/162 (HEUR-JW) và 8/155 (CRF-INDEP) lỗi còn lại**; phần còn lại là tên trùng ở cấp tỉnh (chưa có luật từ chối) và các chuỗi `Lai` mà gazetteer đọc ra đúng một hệ (giới hạn của luật tra, không phải của mô hình tách span).

**data06 (HEUR-JW, 58 lỗi còn lại):** 56 mẫu có tên tỉnh trùng (52 quận+tỉnh+phường, 2 quận+tỉnh, 1 tỉnh+phường, 1 do ORACLE từ chối), 2 mẫu không có tên trùng; không mẫu nào do span (so với ORACLE). **Test (HEUR-JW, 1 lỗi còn lại):** một mẫu `moi` do span của mô hình (ORACLE đúng).

## 4. Giới hạn

- Dev (327 mẫu) chỉ có 39 `cu` và hầu như không có `cu` có tên phường trùng; việc chọn ABS-WARD thay vì ABS-WARD-DIST dựa trên chênh một mẫu. Hai biến thể cho kết quả gần như trùng trên báo cáo (độ phủ synth_eval 0,540 so 0,544; test 0,766 so 0,781 và 2 so 1 lỗi), nên đừng đọc "chọn ABS-WARD" như phát hiện khoa học.
- Số lỗi tránh được ở data06 và synth_eval phụ thuộc vào nhãn theo cách sinh: nhãn `Lai` của các dạng văn bản trùng với nhãn `cu` của test. Bằng chứng không độc lập hai chiều; chỉ test là dữ liệu thật và ở đó kết quả là âm (mất 11 đúng, tránh 1 lỗi).
- CI cụm chỉ có 33 cụm ở test và 48 ở data06; CI của chênh lỗi im lặng rất rộng ở data06 ([−0,763; −0,288] trên tỉ lệ). Lỗi im lặng đi vào CI dưới dạng tỉ lệ (sai/n), còn số đếm ở các bảng là chính xác.
- Chỉ đánh giá span HEUR-JW và CRF-INDEP đã có; không chạy lại mô hình, không có span dev của CRF (biến thể chọn trên HEUR-JW được áp nguyên). ORACLE chỉ là cận trên và tách riêng.
- ABS không trả lời thay cho `khong_ro`: người dùng của hệ thống vẫn cần quy trình xử lý các mẫu bị từ chối (chưa thiết kế ở đây).

## 5. Tái lập

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.90_run_t1_abstain            # ~45 giây; từ chối ghi đè thư mục run đã có
python -m unittest tests.test_t1_abstain -v
```

Đã chạy lại từ đầu vào một thư mục tạm (xóa sau đó): `main.csv`, `transitions.csv`, `remaining_silent_errors.csv`, `predictions.jsonl`, `metrics.json` trùng byte với run chính. Bước tái lập đầu run kiểm số T1-PIPE trùng WP2 (HEUR-JW, T1-PIPE-CRF) và `t1_context_20261021_v1/tables/main.csv` (số đúng theo từng nguồn span và cột): tất cả `agree = n`.

Bộ test (03/11/2026, `~/.venv_dacn`): 807 test, 799 PASS / 8 SKIP / 0 FAIL, trong đó 19 test mới của `tests/test_t1_abstain.py` (mốc trước 788 / 780 / 8 / 0); các test cũ không đổi.
