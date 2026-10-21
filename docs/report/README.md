# Báo cáo ĐACN — chương kết quả (G3-1, B1)

Chương "Kết quả thực nghiệm và phân tích", đủ hai phần:

- **Phần 1 (G3-1):** thiết lập đánh giá, T2 (hai chiều, chuẩn hóa, lỗi im lặng, E2, E3), T1 và H5, phân tích lỗi, evaluation card, giới hạn.
- **Phần 2 (B1):** T0 (test, đa seed `LOCAL_CPU_RETRAINED`), bảng trạng thái giả thuyết, H3 và E1 (Tầng 1 + Tầng 2 neural của báo cáo 32), H2, H4, ablation ràng buộc và H1 (báo cáo 13), T1-PIPE-CTX (báo cáo 31, kết quả âm), đoạn E2 sau G2-7a (báo cáo 23).

Trạng thái giả thuyết giữ đúng báo cáo 14; đề xuất của báo cáo 32 (H3, E1) chỉ được nêu như bằng chứng bổ sung. Sau review, chương thêm tiểu mục T2 mới→cũ có từ chối (gói A2, báo cáo 33, run `t2_reverse_20261021_v2`; bản v1 là trước sửa, không dùng): T2-STREET-REV-MAIN/-ABSTAIN, tách phần đóng góp của bằng chứng đường và của từ chối có chọn lọc, đường risk–coverage, độ nhạy L3 và giới hạn.

| File | Vai trò |
|---|---|
| `main.tex` | Khung tối thiểu (lớp `report`, A4, Times New Roman, polyglossia tiếng Việt) và các macro của chương. Khi trường có mẫu, chỉ thay phần mở đầu. |
| `chapter_results.tex` | Nội dung chương. |
| `number_sources.csv` | Một dòng cho **mỗi lần xuất hiện** của một con số trong chương: `key`, `printed` (giá trị như in), `source` (file nguồn, đường dẫn tương đối từ gốc repo), `locator`, `scale`, `note`. |
| `../../scripts/79_check_report_numbers.py` | Kiểm số: đọc giá trị từ nguồn, so với giá trị in, và kiểm mọi số trong chương đều có dòng nguồn. |
| `../../tests/test_report_numbers.py` | Test của bộ kiểm số và của chương hiện tại. |
| `build/` | Đầu ra biên dịch. **Không commit** thư mục này (`.aux`, `.log`, `.out`, `.toc`, `main.pdf`); khi commit hãy bỏ qua `docs/report/build/` (không sửa `.gitignore` trong gói này). |

## Biên dịch (Windows, MiKTeX)

```bash
cd docs/report && xelatex --disable-installer -interaction=nonstopmode -halt-on-error -output-directory=build main.tex && xelatex --disable-installer -interaction=nonstopmode -halt-on-error -output-directory=build main.tex
```

Chạy hai lần để mục lục và tham chiếu chéo đúng. `--disable-installer` ngăn MiKTeX tự tải gói (cấu hình máy đang bật AutoInstall); nếu thiếu gói, lệnh dừng và báo tên gói thay vì cài. Gói dùng: fontspec, polyglossia, geometry, booktabs, tabularx, longtable, array, enumitem, caption, xurl, hyperref (đều đã có, đo 18/10/2026). Font: Times New Roman, Consolas (font Windows).

## Kiểm số

```bash
cd /mnt/d/DACN && source ~/.venv_dacn/bin/activate
python -m scripts.79_check_report_numbers        # mã thoát 0 nếu khớp hết, 1 nếu lệch/thiếu
python -m unittest tests.test_report_numbers -v
```

Script chỉ dùng thư viện chuẩn và không ghi file. Trên Python Windows, `python -m scripts.…` có thể bị một gói `scripts` khác trong site-packages che; khi đó chạy trong WSL như trên.

Quy tắc của bộ kiểm:

- Số được nhận dạng theo kiểu Việt: `0,965`, `10.597`, `−0,203`, `+0,028`, `92,3\%`. Giá trị in được so với giá trị nguồn nhân `scale`, chỉ cho phép sai lệch do làm tròn tới số chữ số thập phân đã in (ví dụ file `−0,388889` in `−0,389`, như báo cáo 14).
- `locator`: CSV/JSONL dùng `cột=giá trị&cột=giá trị -> cột đích` (đúng một dòng phải khớp; dấu `->` cuối cùng tách cột đích; `%26` trong giá trị thay cho ký tự `&`, ví dụ `group=gold=cu%26D`); JSON dùng đường dẫn chấm `a.b.0`; báo cáo `.md` dùng `section=<tiêu đề mục>` và kiểm giá trị in xuất hiện nguyên văn trong mục đó (dùng cho vài số chỉ có trong báo cáo gốc).
- Số trong đối số của các macro sau **không** được coi là số kết quả: `\data` (tên tập), `\bc` (số hiệu báo cáo), `\src` (tham chiếu mục), `\ngay` (ngày), `\rel` (tên quan hệ như B/N-1), `\lbl`, `\idm`, `\file`, `\texttt`, `\path` (nhãn, ID, đường dẫn), `\addr` (địa chỉ ví dụ trích nguyên văn), `\sprint`, `\phan`, `\Phan`, `\tang`, `\Tang`, `\nhom` (tên sprint/phần/tầng/nhóm), `\hang` (hằng số định nghĩa: chỉ bọc số 0 trong các cụm "CI chứa 0", "CI loại 0", "CI sát/chạm 0"; test kiểm `\hang` không bọc giá trị nào khác), cùng các macro bố cục (`\cmidrule`, `\multicolumn`, `\label`, `\ref`, …). Số dính chữ cái (T2, H5, N2, C3, G2-6) là định danh. Khi thêm nội dung, **không** dùng các macro này để giấu một số đo.
- Mỗi lần xuất hiện cần một dòng riêng: nếu chương in `0,965` năm lần thì CSV phải có năm dòng có `printed = 0,965` (khóa khác nhau). Dòng không còn được dùng cũng là lỗi.
- Với nguồn `.md`, giá trị in phải xuất hiện như một token số trọn vẹn trong mục (`10` không khớp bên trong `105` hay `0,10`).

**Giới hạn của bộ kiểm.** Script ghép số trong chương với dòng nguồn **theo giá trị, không theo vị trí**: nó bảo đảm mỗi số in ra có đủ số dòng nguồn cùng giá trị và mỗi dòng nguồn khớp file, nhưng không chứng minh một lần xuất hiện cụ thể trong câu được gán đúng dòng (ví dụ hai số `0,965` ở hai ngữ cảnh khác nhau có thể bị tráo nguồn mà script không phát hiện). Thứ tự dòng trong CSV xấp xỉ thứ tự xuất hiện trong chương, và `key`/`note` mô tả ngữ cảnh; việc khớp ngữ cảnh vẫn cần người review đọc. Script cũng không kiểm lời văn (ví dụ "ở cả ba seed") có đúng với số hay không.

## Nguồn số liệu (chỉ đọc)

`data/processed/evaluation/sprint04/` — phần 1: run `t2_baseline_20261014_v1`, `t1_h5_20261015_v1`, `t1_h5_tier2_local_20261016_v1`, `data_feasibility_20261016_v3`; phần 2: `reliability_20261014_v1`, `multiseed_20261015_v1`, `cpu_hypotheses_20261016_v1`, `cpu_hypotheses_20261016_v2`, `cpu_hypotheses_tier2_20261021_v1`, `constraint_ablation_20261017_v1`, `t1_context_20261021_v1`, `unresolved_new_wards_20261016_v1`, `t2_reverse_20261021_v2`. Báo cáo `docs/sprints/sprint_04/09`–`14`, `19`, `20`, `23`, `31`, `32`, `33` (số chỉ có trong báo cáo gốc được kiểm theo mục). Trạng thái giả thuyết lấy theo `group1_summary_20261015_v2/tables/hypotheses.csv` (test kiểm bảng trạng thái của phần 2 và H5, E2, E3).

Chỗ chương làm tròn khác báo cáo gốc (file là nguồn; ghi ở cột `note`): T1-PIPE-CTX trên test −0,172 [−0,365; −0,029] (báo cáo 31 in −0,171 và −0,028); hiệu PHOBERT-CRF − DYN seed 2025 +0,0091 (báo cáo 11 b3 in +0,0090); AUG-MISSING − AUG-FULL cận dưới −0,013 như báo cáo 14 (file −0,0135).
