# Vietnamese Address Benchmark (DACN)

Dự án xây dựng benchmark địa chỉ tiếng Việt trước và sau thay đổi hành chính năm 2025.

**Kết quả Sprint 3 (05/10/2026):** trạng thái SPRINT3_PARTIAL_DP_BLOCKED. Trên test 100 mẫu, T0 span F1: HEUR-JW 91,12%, CRF-INDEP 90,76%, PhoBERT-CRF 98,43%, PROPOSED-DYN 98,21%; ablation không constraint đạt 98,43%. DYN T1 macro-F1 56,26%, Lai F1 bằng 0; Deepparse chưa được chạy do chưa xác minh điều kiện sử dụng checkpoint (02/11/2026: DP-ZS-FT đã chạy hậu nghiệm, F1 29,84%, xem `docs/sprints/sprint_04/35_deepparse_zs_results.md`). Bộ kiểm thử nghiệm thu có 266 PASS / 8 SKIP / 0 FAIL.

- [Kết quả cuối và giới hạn](docs/sprints/sprint_03/49_sprint3_final_results.md)
- [Tái lập inference, scoring và bàn giao](docs/sprints/sprint_03/50_sprint3_reproduction_and_handoff.md)
- [Báo cáo tổng kết Sprint 3 và định hướng Sprint 4](docs/sprints/sprint_03/53_sprint3_end_to_end_report_20261005.md)
- [Prompt đánh giá cuối Sprint 3](docs/sprints/sprint_03/48_agent_prompt_finish_sprint3_final_evaluation.md)
- [Protocol Sprint 4 hiện hành](docs/sprints/sprint_04/02_s4_protocol_v1.md) — một người phụ trách, nguồn mới và holdout có điều kiện; lịch dữ liệu đã dời sang 16/11/2026 theo [Amendment A3](docs/sprints/sprint_04/18_amendment_a3_schedule_shift.md) (cổng giữ nguyên). Thực nghiệm Nhóm 1 đã chạy; dữ liệu Nhóm 2 đang gán, xem ngay dưới.
- **Kết quả Nhóm 1 (15/10/2026):** [báo cáo tổng hợp](docs/sprints/sprint_04/14_group1_summary.md) — T2 baseline đã thực thi (tra bảng cũ→mới đúng 96,5%, mới→cũ 7,7% với 92,3% lỗi im lặng, do cấu trúc của cải cách); T1/H5 và độ tin cậy (CI, ba seed cục bộ): mô hình đề xuất không phân biệt được với PhoBERT-CRF ở T0 và kém baseline luật ở T1; ablation ràng buộc: dư địa bằng 0 trên dữ liệu sạch; H1 `NOT_TESTABLE`, H3 và E3 được ủng hộ, E4 chưa chạy. Chi tiết theo gói: [09](docs/sprints/sprint_04/09_t2_baseline_results.md), [10](docs/sprints/sprint_04/10_t1_h5_results.md), [11](docs/sprints/sprint_04/11_reliability_results.md), [12](docs/sprints/sprint_04/12_cpu_hypothesis_results.md), [13](docs/sprints/sprint_04/13_constraint_ablation_and_h1.md).
- **Nhóm 2–3 và gói cải thiện (đến 21/10/2026):** [mục lục Sprint 4](docs/sprints/sprint_04/README.md). Dữ liệu: track địa chỉ cơ quan từ hai văn bản hành chính (TB729 Hà Nội, TB243 TP.HCM), pool 562 mẫu (track 516, tập gán lặp 30), pilot 19 mẫu đã gán; track và gán lặp đang gán, chưa phải gold, IAA `NOT_MEASURED`. Dữ liệu nguồn chỉ nằm trong `data/interim/` (repo công khai). Kết quả: T1-PIPE-CTX là kết quả âm; T2 mới→cũ có từ chối giảm lỗi im lặng 554 → 24/600 khi trả lời 43,3% (chỉ trên Data 07); Tầng 2 neural của H3/E1 đã chạy. Nhóm 3: chương kết quả LaTeX ([docs/report](docs/report/README.md)), đặc tả T3, demo CLI. Phạm vi nội bộ trường; Deepparse có bằng chứng giấy phép nhưng chưa hiện thực; VQA/E4 `NOT_RUN`. Giới hạn dữ liệu: [data_quality](docs/data_quality.md).

## Cấu trúc dự án

```text
DACN/
├── configs/
│   ├── noise_params.json                      Tham số và thống kê nhiễu hóa đơn
│   ├── label_studio_span11.xml                Cấu hình gán nhãn T0 11 span
│   ├── span11_rare_seed_examples.json          Ví dụ tổng hợp có kiểm soát cho pilot
│   ├── annotation/sprint04/                   Protocol và source register Sprint 4
│   ├── colab/, kaggle/                        Cấu hình chạy cloud Sprint 3
│   ├── evaluation/, experiments/, modeling/   Cấu hình đánh giá, thí nghiệm và mô hình Sprint 3
│   └── deepparse_native_mapping_v1.json       Ánh xạ nhãn Deepparse (chưa chạy)
├── data/
│   ├── raw/                                  Dữ liệu nguồn OSM/Viet-Receipt-VQA; không chỉnh sửa
│   ├── reference/administrative_units/       Bảng sáp nhập hành chính 2025
│   ├── interim/osm/                          Snapshot cũ đầy đủ/cân bằng, dữ liệu hiện hành và lịch sử OSM
│   ├── interim/vqa/                          Hóa đơn thật sau lọc, chỉ dùng đo phân bố nhiễu/kiểm tra ngoài
│   ├── interim/annotation/sprint03/          Batch ứng viên T0, manifest và import pilot Label Studio
│   ├── interim/modeling/sprint03/            Alignment, khóa lựa chọn và bằng chứng nghiệm thu Sprint 3
│   └── processed/
│       ├── osm/                              Địa chỉ sạch và OSM diff
│       ├── benchmark/                        Các tập benchmark đầu ra (01–07; 05 chưa có nguồn)
│       ├── annotation/sprint03/              Pilot gold và corpus/test release2 đã duyệt
│       ├── gazetteer/s3_v1/                  Gazetteer đa phiên bản một phần
│       ├── gazetteer/s3_v2/                  Gazetteer thời gian v2 (source register, phi nguyên tử)
│       ├── gazetteer/s3_v4_nso_dual_snapshot_release2/ Gazetteer hai snapshot, mã cũ còn partial
│       └── evaluation/                       Run và bảng đánh giá baseline; evaluation/sprint04/ là các run Nhóm 1
├── docs/
│   ├── sprints/sprint_02/                   Tài liệu tổng kết Sprint 2
│   ├── sprints/sprint_03/                   Hồ sơ, kết quả và slide tổng kết Sprint 3
│   ├── sprints/sprint_04/                   Protocol, kế hoạch, báo cáo 09–14 và review của Nhóm 1
│   ├── proposal/                             Đề cương đồ án và tài liệu yêu cầu
│   ├── data_quality.md                       Số lượng và giới hạn chất lượng dữ liệu
│   ├── runs/<run_id>/                        Báo cáo, dashboard và tài liệu sinh từ một run
│   └── VERSIONING.md                         Quy ước phiên bản và dọn output cũ
├── notebooks/exploration/                    Notebook kiểm tra dữ liệu
├── notebooks/sprint03/                       Notebook/entry Colab và Kaggle của Sprint 3
├── scripts/
│   ├── 01_extract_osm.py                     Trích xuất snapshot và OSM diff
│   ├── 02_filter_vqa_receipts.py             Lọc địa chỉ từ Viet-Receipt-VQA
│   ├── 03_generate_benchmarks.py             Sinh các tập benchmark
│   ├── 04_audit_osm_diff_filters.py          Audit lý do giữ/loại từng OSM diff
│   ├── 05_run_baseline_pilot.py              Pilot phân tầng
│   ├── 06_run_baseline_full.py               Chạy toàn bộ baseline
│   ├── 07_generate_baseline_report.py        Sinh báo cáo từ prediction CSV
│   ├── 08_generate_report_materials.py       Sinh bảng phân tích theo run
│   ├── 09_audit_baseline_runs.py             Kiểm kê và xác minh run baseline
│   ├── 10_prepare_span_annotation.py         Chọn batch 01 T0 (ghi output cố định)
│   ├── 11_convert_label_studio_pilot.py      QA/chuyển export pilot thành canonical
│   ├── 12_prepare_vqa_review.py              Tạo queue rà soát VQA
│   ├── 13_build_temporal_gazetteer.py        Dựng/tra cứu gazetteer s3_v1
│   ├── 14_prepare_pilot_answer_key.py        Tạo đáp án ứng viên cho pilot
│   ├── 15_import_pilot_predictions.py        Import prediction pilot vào Label Studio
│   ├── 16_prepare_t0_corpus_batch.py         Sinh batch 02 train/dev (232 mẫu) và task Label Studio
│   ├── 17_convert_span_annotation_batch.py   QA/chuyển export Label Studio theo batch/role
│   ├── 18_audit_corpus_split.py              Audit rò rỉ group, benchmark và gần trùng SequenceMatcher
│   ├── 19_build_temporal_gazetteer_v2.py     Dựng/tra cứu gazetteer s3_v2 độc lập, tách mã cũ candidate
│   ├── 20_prepare_batch02_predictions.py     Gợi ý span từ text cho batch 02 train/dev
│   ├── 21_prepare_source_reannotation.py      Candidate 68/232 có trace nguồn và kiểm ranh giới
│   ├── 22_review_and_package_train_dev.py     Log nội dung, audit split và candidate train/dev có cách ly
│   ├── 23_run_span_dev.py                    Inference dev nhận text-only; từ chối corpus chưa duyệt
│   ├── 24_score_span_dev.py                  Chấm T0/T1 dev riêng sau khi freeze prediction
│   ├── 25_publish_train_dev.py               Phát hành version processed từ candidate đã duyệt, giữ hash và mask T1
│   ├── 26–29                                 Sprint 3: CRF độc lập, sweep HEUR-JW, thí nghiệm 5 trường, audit thí nghiệm
│   ├── 30–38                                 Sprint 3: dữ liệu huấn luyện, Deepparse/PhoBERT-CRF/DYN, audit artifact, kiểm tra Gazetteer
│   ├── 39–48                                 Sprint 3: snapshot NSO, handoff Colab, nghiệm thu trước Colab
│   ├── 49–62                                 Sprint 3: test100, Kaggle, chạy/chấm test và đánh giá cuối
│   ├── 63–64                                 Sprint 4: chuẩn bị và rà soát pilot nguồn mới
│   ├── 65_prepare_group1_guards.py           Nhóm 1: báo cáo loại trừ rò rỉ (leak_guard)
│   ├── 66_run_t2_baseline.py                 Nhóm 1: T2 baseline hai chiều, E2, E3
│   ├── 67–68c                                Nhóm 1: tập T1 tổng hợp, đánh giá T1/H5, tầng 2 trên checkpoint cục bộ
│   ├── 69_bootstrap_frozen_results.py        Nhóm 1: CI và kiểm định ghép cặp trên prediction đã freeze
│   ├── 70_run_multiseed_local.py             Nhóm 1: đa seed trên CPU cục bộ
│   ├── 71_run_cpu_hypothesis_experiments.py  Nhóm 1: H2, H3, E1, H4
│   ├── 72_run_constraint_ablation.py         Nhóm 1: ablation ràng buộc bằng giải mã lại
│   ├── 73_generate_group1_report.py          Nhóm 1: kiểm chéo hash/số tiêu đề và sinh bảng báo cáo 14
│   ├── 74–84                                 Sprint 4 Nhóm 2–3: khả thi dữ liệu, đặc tả T3, TB243/TB729, demo, kiểm số báo cáo, intra-annotator, pool, pilot
│   ├── 85_run_t1_context.py                  Gói A1: T1-PIPE-CTX gỡ tên phường trùng (kết quả âm)
│   ├── 86_run_t2_reverse.py                  Gói A2: T2 mới→cũ bằng tên đường và từ chối
│   └── build_baseline_dashboard.py            Sinh dashboard theo run
├── src/
│   ├── data/administrative_mapping.py       Đồ thị ánh xạ đơn vị hành chính 2025
│   ├── data/administrative_alias.py          Alias OSM đã xác minh, có vết audit
│   ├── data/coverage_reporter.py             Báo cáo độ phủ benchmark đa chiều
│   ├── data/osm_extractor.py                 Đọc lịch sử OSM và làm sạch tag
│   ├── data/noise_profiler.py                Thống kê dạng nhiễu địa chỉ
│   ├── data/synthetic/                       Sinh dữ liệu thiếu, lai và cặp ánh xạ
│   ├── evaluation/                            Adapter, contract, scorer, runner, manifest run; stats/leak_guard và T2/T1/ablation của Nhóm 1
│   ├── modeling/                              Alignment, BIO, CRF, PhoBERT-CRF, DYN và checkpoint
│   └── utils/text_normalize.py                Chuẩn hóa văn bản và vùng miền
├── tests/                                     Kiểm thử pipeline, evaluation, span và các gói Nhóm 1 (test_group1_*, test_t1_*, test_t2_*)
├── third_party/                              Mã và bảng đơn vị hành chính bên thứ ba
├── requirements.txt                          Phụ thuộc Python
└── README.md                                 Hướng dẫn dự án
```

Các thư mục `.venv/`, `.venv_wsl/`, `__pycache__/` và dữ liệu nguồn lớn phục vụ chạy cục bộ, không phải mã nguồn cần chỉnh sửa.

## Hướng dẫn Cài đặt và Chạy từ Đầu (Step-by-Step Guide)

### 1. Yêu cầu hệ thống (Prerequisites)
- **Hệ điều hành:** Linux, macOS, hoặc Windows (khuyến nghị sử dụng **WSL2 Ubuntu** để tối ưu hóa việc cài đặt thư viện NLP và Libpostal).
- **Python:** Phiên bản `>= 3.10` (khuyến nghị Python 3.10 hoặc 3.11).
- **Git:** Để quản lý mã nguồn và kéo dự án về máy.
- **(Tùy chọn) XeLaTeX / MiKTeX / TeX Live:** Nếu muốn chỉnh sửa và biên dịch slide báo cáo thuyết trình `docs/sprints/sprint_02/slides_hcmut.tex`.

---

### 2. Tải mã nguồn về máy (Clone Repository)
Mở Terminal trên máy tính của bạn và chạy lệnh:
```bash
git clone https://github.com/<username>/<repo-name>.git
cd <repo-name>
```

---

### 3. Khởi tạo môi trường ảo Python và Cài đặt Thư viện

#### Cách A: Trên WSL2 / Linux (Môi trường khuyến nghị)
```bash
# Tạo môi trường ảo
python3 -m venv .venv

# Kích hoạt môi trường
source .venv/bin/activate

# Nâng cấp pip và cài đặt toàn bộ dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### Cách B: Trên Windows (PowerShell)
```powershell
# Tạo môi trường ảo
python -m venv .venv

# Kích hoạt môi trường (nếu gặp lỗi policy, chạy: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)
.venv\Scripts\Activate.ps1

# Nâng cấp pip và cài đặt dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

### 4. Kiểm thử Xác thực Môi trường (Verify Setup)
Trước khi chạy bất kỳ pipeline nào, hãy chạy bộ kiểm thử hồi quy tự động để đảm bảo môi trường và các hàm xử lý hoạt động chuẩn xác:
```bash
python -m unittest discover -s tests -v
```
Kết quả cần là toàn bộ test hiện có vượt qua (`OK`); số lượng test có thể thay đổi theo phiên bản repository.

---

### 5. Hướng dẫn Chạy Thử nghiệm & Baseline (Dành cho Thành viên Mới / Partner)

Dự án đã tích hợp sẵn **Bộ 6 tập dữ liệu Benchmark v2.0** ($5.500$ mẫu chuẩn) tại thư mục `data/processed/benchmark/`. Bạn **không cần tải các file thô nặng Gigabyte** mà có thể bắt đầu chạy đánh giá ngay lập tức:

#### Bước 5.1: Chạy thử nghiệm mẫu nhỏ (Pilot Run - 20 mẫu/tập)
Dùng để kiểm tra nhanh luồng chạy của các bộ phân tích địa chỉ mà không tốn nhiều thời gian:
```bash
python -m scripts.05_run_baseline_pilot --run-id baseline_v2_pilot
```

#### Bước 5.2: Chạy đánh giá toàn diện ($13.000$ lượt dự đoán)
Chạy toàn bộ dữ liệu trên các baseline đã tích hợp:
```bash
python -m scripts.06_run_baseline_full --run-id baseline_v2
```

#### Bước 5.3: Xuất báo cáo, bảng chỉ số và Dashboard trực quan
Sau khi chạy xong dự đoán, sinh toàn bộ bảng phân tích thống kê và giao diện dashboard HTML:
```bash
# Sinh báo cáo Markdown chi tiết
python -m scripts.07_generate_baseline_report --run-id baseline_v2

# Tổng hợp bảng so sánh, ma trận đối đầu và nghiên cứu ca lỗi
python -m scripts.08_generate_report_materials --run-id baseline_v2

# Xây dựng Dashboard HTML trực quan
python -m scripts.build_baseline_dashboard --run-id baseline_v2
```
*Kết quả:* Mở file `docs/runs/baseline_v2/baseline_dashboard.html` bằng trình duyệt web để xem biểu đồ và các ca lỗi.

---

### 6. (Tùy chọn) Tái tạo Toàn bộ Pipeline Dữ liệu Thô từ Đầu (Full Raw Data Reproduction)

Chỉ thực hiện phần này nếu bạn muốn tự trích xuất lại dữ liệu từ tệp lịch sử OpenStreetMap và Parquet hóa đơn gốc:

1. **Chuẩn bị file nguồn:**
   - Tải file OSM full-history `vietnam-internal.osh.pbf` (khoảng 756 MB) đặt vào thư mục `data/raw/osm/`.
   - Tải các file Parquet Viet-Receipt-VQA đặt vào thư mục `data/raw/viet_receipt_vqa/`.
2. **Chạy tuần tự các script trích xuất:**
   ```bash
   # Bước 1: Quét lịch sử OSM, trích snapshot cũ mốc 30/06/2025 và OSM diff
   python -m scripts.01_extract_osm

   # Bước 2: Lọc địa chỉ hóa đơn Viet-Receipt-VQA và đo phân bố nhiễu
   python -m scripts.02_filter_vqa_receipts

   # Bước 3: Sinh 6 tập benchmark chính thức (Data 01-07)
   python -m scripts.03_generate_benchmarks

   # Bước 4: Xuất báo cáo audit chi tiết lý do giữ/loại từng OSM diff
   python -m scripts.04_audit_osm_diff_filters
   ```

---

### 7. (Tùy chọn) Cài đặt Thư viện C Libpostal trên WSL/Ubuntu

Để chạy baseline CRF của **Libpostal** thật sự, bạn cần biên dịch thư viện C theo tài liệu OpenVenues trên WSL:
```bash
# Cài đặt công cụ biên dịch
sudo apt-get update
sudo apt-get install -y build-essential libsnappy-dev autoconf automake libtool pkg-config git curl

# Clone và build Libpostal C library (cần ~2GB RAM & dung lượng ổ cứng để tải model dữ liệu)
git clone https://github.com/openvenues/libpostal
cd libpostal
./bootstrap.sh
./configure --datadir=$HOME/.local/share
make -j4
make install
sudo ldconfig

# Nạp đường dẫn thư viện động trước khi chạy code Python
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

---

### 8. Biên dịch Slide Báo cáo Thuyết trình (Beamer HCMUT)

Slide báo cáo tiến độ đồ án được thiết kế chuyên nghiệp bằng LaTeX Beamer theo template chuẩn Trường Đại học Bách Khoa - ĐHQG-HCM:
- **File mã nguồn:** `docs/sprints/sprint_02/slides_hcmut.tex`
- **File ảnh nền & logo:** `docs/assets/`

Để biên dịch slide ra file PDF:
```bash
cd docs
xelatex -output-directory=sprints/sprint_02 -interaction=nonstopmode sprints/sprint_02/slides_hcmut.tex
```
*Kết quả xuất ra tại:* `docs/sprints/sprint_02/slides_hcmut.pdf`.

## Kiểm thử

`tests/test_data_pipeline.py` là bộ kiểm thử hồi quy cho pipeline. File này không sinh benchmark; nó tạo dữ liệu nhỏ tạm thời để kiểm tra các quy tắc quan trọng trước khi chạy trên dữ liệu lớn:

- Làm sạch tag OSM, giữ tiếng Việt và loại chữ ngoài Latin.
- Không tạo cặp khi phiên bản mới bị xóa hoặc không còn tag địa chỉ.
- Sinh dữ liệu thiếu trường đúng tỷ lệ, giữ `GT_*` và cho kết quả lặp lại với cùng seed.
- Sinh Data 2 nhiễu tổng hợp có ground truth, cân bằng hai hệ quy chiếu và không giữ nguyên chuỗi sạch.
- Tra cứu tỉnh mới và từ chối tỉnh không xác định.
- Kiểm tra thống kê nhiễu có mẫu số rõ ràng.
- Kiểm tra đồ thị ánh xạ giữ đúng quan hệ 1-N, N-1 và M-N; chỉ dữ liệu có bằng chứng trực tiếp mới dùng đích của ca mơ hồ.
- Giữ cặp OSM diff có ID chỉ nằm trong snapshot đầy đủ, không làm mất chúng vì snapshot cân bằng của tập 03.
- Ghi vết alias hành chính và không nhầm "chưa có hình học" với "hình học không đổi" trong audit.

Chạy kiểm thử từ thư mục gốc:

```powershell
python -m unittest discover -s tests -v
```

## Nguyên tắc chất lượng

- Không làm giả dữ liệu quan sát. Riêng Data 2 là nhiễu tổng hợp có kiểm soát: phải giữ chuỗi gốc, `GT_*`, seed và loại nhiễu để phục vụ đo độ bền baseline.
- `configs/noise_params.json` là ước lượng regex trên chuỗi hóa đơn, không phải nhãn xác nhận thủ công.
- Data 03 là benchmark sạch hoàn toàn của hệ cũ: 1.500 dòng đủ cả 5 trường (`SoNha`, `TenDuong`, `PhuongXa`, `QuanHuyen`, `TinhThanh`), không có dòng thiếu tự nhiên.
- Data 04 là benchmark thiếu trường có kiểm soát: 800 dòng (400 cũ, 400 mới) sinh từ nguồn sạch rồi mới xóa trường theo `KieuThieu`, bảo toàn nguyên vẹn `GT_*` trước khi xóa; `QuanHuyen` rỗng ở hệ mới phản ánh cấu trúc hai cấp (không tính là lỗi).
- `vietnam-sap-nhap-phuong-xa.csv` là nguồn chuẩn duy nhất cho ánh xạ 2025. Mỗi dòng là một cạnh: tỉnh cũ + quận/huyện cũ + phường/xã cũ → tỉnh mới + phường/xã mới.
- Không thu gọn đồ thị thành từ điển tên phường. Quan hệ được tính bằng bậc hai đầu mút: `C/1-1`, `A/1-N`, `B/N-1`, `M/M-N`.
- Cặp từ OSM diff có thể thuộc mọi quan hệ, vì đối tượng OSM đã ghi nhận đích thực tế. Cặp dựng từ snapshot cũ chỉ dùng khi đơn vị cũ có đúng một đích xác minh (`B` hoặc `C`); `A` và `M` không được suy đoán khi không có hình học/toạ độ.
- CSV xuất UTF-8-sig; generator dùng seed cố định để tái lập.

## Trạng thái nguồn hiện tại

- Snapshot hệ cũ đầy đủ: 26.961 đối tượng hợp lệ trước 30/06/2025, dùng để đối chiếu ID OSM diff.
- Snapshot hệ cũ cân bằng: 16.242 đối tượng (10.000 Bắc, 1.317 Trung, 4.925 Nam), trong đó có 8.848 đối tượng sạch đủ cả 5 trường dùng để lấy mẫu cho tập 03 và các tập con dựng an toàn.
- Hệ mới hai cấp: 1.000 địa chỉ đã xác minh và lấy mẫu có seed cố định.
- Data 2: 1.000 chuỗi nhiễu tổng hợp (500 hệ cũ/500 hệ mới), sinh tái lập bằng seed `42` từ nguồn sạch; baseline chỉ đọc `ChuoiDiaChi`, còn `GT_*` là đáp án chấm điểm.
- Hóa đơn thật: 146 chuỗi sau lọc từ 1.659 bản ghi thô, dùng để ước lượng phân bố nhiễu và làm kiểm tra ngoài, không còn là Data 2 chính thức.
- Bảng chuẩn có 10.602 cạnh, 10.040 đơn vị cũ và 3.321 đơn vị mới: 137 cạnh 1-1, 3 cạnh 1-N, 9.432 cạnh N-1 và 1.030 cạnh M-N.
- Audit OSM diff hiện có 1.631 dòng: 612 cặp quan sát được xác minh; không còn nhóm `not_in_old_snapshot` vì audit tra ID trên snapshot đầy đủ. Alias được ghi trong `AliasDaApDung`; các cạnh không xác minh được không bị ép ghép.
- Tập 07 hiện có 600 cặp OSM diff trực tiếp đã lấy mẫu phân tầng: 244 `B/N-1`, 356 `M/M-N`, 0 `C/1-1`, 0 `A/1-N`. Tập không nhân bản mẫu để đạt quota; xem [báo cáo coverage](docs/benchmark_coverage_report.md) để biết các khoảng trống bằng chứng và độ lệch vùng miền.
- Tập 05 địa chỉ dựa trên mốc chưa có nguồn đã xác minh nên chưa xuất.
- Tập 06 sau kiểm tra nhãn không còn chuỗi đầu vào trùng giữa C2/C3.

## Đánh giá baseline

Baseline dùng `vietnamadminunits==1.0.4` và Libpostal thật qua `postal==1.1.11`. Python binding cần thư viện C và model data Libpostal được cài trước theo [hướng dẫn chính thức của OpenVenues](https://github.com/openvenues/libpostal#installation-maclinux) và [Python binding](https://github.com/openvenues/pypostal#installation). Trong WSL hiện tại, thư viện C và model mặc định nằm dưới `~/.local`; nạp thư viện động trước khi chạy:

Bản C dùng cho lần đánh giá này lấy từ commit `25099c506612b34b23b1bfe286ca6321fcf06f35` của OpenVenues; model mặc định (không dùng bản Senzing). Hệ thống cần vài GB dung lượng trống và Python development headers để build binding.

```bash
cd /mnt/d/DACN
source ~/.venv_dacn/bin/activate
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m scripts.05_run_baseline_pilot --run-id baseline_v2_pilot
python -m scripts.06_run_baseline_full --run-id baseline_v2
python -m scripts.07_generate_baseline_report --run-id baseline_v2
python -m scripts.08_generate_report_materials --run-id baseline_v2
python -m scripts.build_baseline_dashboard --run-id baseline_v2
```

`05` và `06` kiểm tra schema, BOM, hash, nhãn và tính duy nhất của 6 CSV trước khi gọi công cụ. Pilot chọn phân tầng 20 dòng/tập; full run lưu prediction 9 cột, raw response và manifest riêng tại `data/processed/evaluation/runs/<run_id>/`. Cùng run ID, `07`, `08` và dashboard sinh report/tables/case có truy vết tại `docs/runs/<run_id>/`. Data 01/02/03/04 cung cấp trước mode hệ quy chiếu cho VietnamAdminUnits; Data 06 thử cả hai mode; Data 07 chỉ chấm chuyển đổi cũ → mới trên phường/xã và tỉnh/thành. Không có phép đo tự động T1 hoặc chiều chuyển đổi ngược. Runner từ chối ghi đè run trừ khi truyền `--overwrite-run` rõ ràng.

#### Đánh giá theo protocol fuzzy mới

Run `baseline_v2` là kết quả frozen theo protocol cũ. Để tạo kết quả mới, dùng run ID riêng; script báo cáo sẽ từ chối áp dụng protocol mới lên manifest cũ. Protocol mới giữ exact match và thêm normalized Levenshtein similarity liên tục, báo rõ mẫu số, chuẩn hóa NFC/casefold/khoảng trắng và giữ dấu cùng tiền tố loại đơn vị. Data 07 vẫn xác định đúng đích hành chính bằng đối chiếu exact sau chuẩn hóa an toàn; độ giống chuỗi chỉ là chẩn đoán.

Kiểm toán Sprint 3 đã xác nhận `baseline_v3_fuzzy` là mốc baseline 5 trường theo protocol này; `baseline_v2` vẫn frozen và chưa xác minh được toàn bộ snapshot mã lịch sử. Xem [báo cáo kiểm toán](docs/sprints/sprint_03/baseline_run_audit.md) và [ma trận mô hình Sprint 3](docs/sprints/sprint_03/model_matrix.md) trước khi so các cấu hình tiếp theo.

T0/T1 hiện dùng corpus và test gold release2: 240 train / 60 dev / 100 test; test giữ 446 span T0 và mask/null T1 theo manifest. Xem [kết quả cuối](docs/sprints/sprint_03/49_sprint3_final_results.md), [protocol nhãn](docs/sprints/sprint_03/span_11_annotation_guideline.md) và [mục lục Sprint 3](docs/sprints/sprint_03/README.md).

```bash
python -m unittest discover -s tests -v
python -m scripts.05_run_baseline_pilot --run-id baseline_v3_fuzzy_pilot
python -m scripts.06_run_baseline_full --run-id baseline_v3_fuzzy
python -m scripts.07_generate_baseline_report --run-id baseline_v3_fuzzy
python -m scripts.08_generate_report_materials --run-id baseline_v3_fuzzy --materials-id v4_fuzzy
```

Materials v4 xuất metric theo điều kiện/trường và hai bảng chẩn đoán tách biệt: strata cấu trúc `KieuThieu`/`KieuLai` và trace converter không gian Data 07. Đây không phải xác suất uncertainty, calibration/ECE hay bằng chứng gần ranh giới. Report v4 chỉ chạy với manifest mang scoring protocol mới; không ghi đè hoặc tái diễn giải run v2.

## Trạng thái Sprint 3

Bản phát hành hiện hành là [corpus_v1_release2](data/processed/annotation/sprint03/corpus_v1_release2/manifest.json) và [test_gold_v1_release2](data/processed/annotation/sprint03/test_gold_v1_release2/manifest.json). Tập test có 100 địa chỉ, 446 span T0; T1 gồm 64 mẫu đủ điều kiện, 20 mẫu null và 16 mẫu được mask. Giữ toàn bộ đánh giá T0 và các ngoại lệ T1 theo manifest.

Gazetteer còn trạng thái một phần vì provenance/license của một số mã cũ chưa được xác minh. Agreement độc lập giữa người gán chưa đo; track 5 trường là development/compatibility; T2 chưa thực thi. Không mở lại nhãn, tune trên test hay suy rộng kết quả ngoài support đã báo cáo.

Xem [mục lục Sprint 3](docs/sprints/sprint_03/README.md), [kết quả cuối](docs/sprints/sprint_03/49_sprint3_final_results.md) và [kế hoạch Sprint 4](docs/sprints/sprint_04/README.md).
Đề cương: [docs/proposal/de-cuong-dacn-dia-chi-tieng-viet.pdf](docs/proposal/de-cuong-dacn-dia-chi-tieng-viet.pdf).
