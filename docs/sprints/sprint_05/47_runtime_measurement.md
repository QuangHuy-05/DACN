# R1 - Đo thời gian chạy và bộ nhớ trên CPU

Gói đo hiệu năng cho mục "tính thực tế" của báo cáo. Không chấm điểm, không đọc nhãn hay đáp án, không chỉnh hệ. Các thành phần dùng đúng mã và checkpoint đã đóng băng.

## Dữ liệu và quy trình đo

- 300 chuỗi địa chỉ phân biệt, seed 20261203, lấy từ hai cột văn bản `old_text`, `new_text` của tập BIDV (tập phát triển đã dùng; địa chỉ mới đã chuẩn hóa tỉnh như script 141). Không mở cột đáp án. Tập BIDV chỉ có 199 địa chỉ mới nên phải gộp cả địa chỉ cũ để đủ 300.
- Khởi động nóng 20 mẫu. Mỗi phép đo chạy 3 lần; bảng ghi trung vị. Tải mô hình và RAM đỉnh đo trên 3 tiến trình mới riêng; độ trễ đo trên 3 lượt trong mỗi tiến trình (trung vị của các lượt).
- T0: bộ căn chỉnh của PhoBERT-CRF từ chối 4/300 chuỗi (adapter sẽ bỏ phiếu trống). Bốn chuỗi này bị loại khỏi tập đo T0 và T1-PIPE (n = 296) để batch 1 và batch 16/32 đo đúng cùng các chuỗi.
- Mã: `scripts/142_runtime_bench.py` (T1-PIPE, demo, T2 M2, tổng hợp), `scripts/142a_runtime_bench_neural.py` (T0, chạy trong runtime neural), `src/evaluation/s5_runtime.py` (thống kê thuần), `tests/test_s5_runtime_bench.py`.
- Đầu ra số liệu (không có địa chỉ): `data/processed/evaluation/sprint05/runtime_20261203_v1/runtime_metrics.json`, `runtime_table.csv`. Dữ liệu trung gian có địa chỉ ở `data/interim/sprint05/runtime_bench/` (gitignored).

## Kết quả

| Thành phần | Nạp | p50 | p95 | Thông lượng | RAM đỉnh |
|---|---:|---:|---:|---:|---:|
| T0 PhoBERT-CRF, batch 1 (n = 296) | 97,4 s | 22,1 ms | 26,9 ms | 44,6 địa chỉ/s | 1.363 MB |
| T0 PhoBERT-CRF, batch 16 | (như trên) | - | - | 64,1 địa chỉ/s | (như trên) |
| T0 PhoBERT-CRF, batch 32 | (như trên) | - | - | 62,2 địa chỉ/s | (như trên) |
| T1-PIPE (luật gazetteer trên span PhoBERT-CRF) | 0,91 s | 0,038 ms | 0,10 ms | 20.656 địa chỉ/s | 109 MB |
| Demo không neural (T0 HEUR-JW + T1 + T2 tra bảng), mỗi địa chỉ | 1,76 s | 0,148 ms | 0,327 ms | 5.982 địa chỉ/s | 226 MB |
| T2 mới → cũ chế độ M2 (lô 181 dòng BIDV chính) | xem dưới | không có theo địa chỉ | - | 0,90 địa chỉ/s (1,11 s/dòng) | 436 MB |

Ghi chú theo hàng:

- T0: tải mô hình gồm nạp checkpoint, tokenizer và bộ tách từ Java (VnCoreNLP); 96,8 / 97,5 / 97,4 s ở ba tiến trình. Batch 16/32 cho span giống hệt batch 1 trên 296/296 chuỗi ở cả ba lần chạy. Batch lớn hơn 16 không tăng thêm thông lượng. RAM đỉnh tính cả tiến trình Python (khoảng 200 MB trước khi nạp).
- T1-PIPE: p50/p95 là trung vị của 9 lượt (3 tiến trình x 3 lượt). Tra tên dùng `lru_cache` nên các lượt sau nhanh hơn lượt đầu. Lượt đầu mỗi tiến trình: p50 0,055 ms, p95 0,41 ms, trung bình 0,109 ms. Số trong bảng là trạng thái nóng; thời gian của T1-PIPE nhỏ hơn T0 khoảng 500 lần nên không phải điểm nghẽn.
- Demo: lượt đầu mỗi tiến trình: p50 0,227 ms, p95 3,47 ms, trung bình 0,75 ms. Thời gian gồm T0 HEUR-JW trong tiến trình, T1-PIPE, thẻ tình huống A-D và T2 tra bảng STRICT. Không gồm neural.
- T2 M2: xem mục sau.

### T2 mới → cũ chế độ M2

M2 không có hàm gọi theo từng địa chỉ. Nó là một lô chạy trên cả tập (181 dòng chính + 18 dòng khác trong 199 cặp). Đo bằng cách chạy lại đường trả lời đã đóng băng của script 141 (chỉ đọc văn bản địa chỉ mới) vào thư mục tạm, có bấm giờ theo giai đoạn. Kết quả có SHA-256 trùng `answers_v1` đã đóng băng (`cb1dda9b...badf`), nên đây đúng là cùng đường chạy.

| Giai đoạn | Trung vị 3 lần (s) |
|---|---:|
| Suy luận v6, gồm nạp bảng, dựng lớp hình học theo phường (`build_layers_v4/v6`) | 122,8 |
| Dựng lớp theo dòng (hai lượt: gốc và H1) | 62,0 |
| Bằng chứng H2 (tập 4-5 phường) | 9,7 |
| Danh mục hình học + dựng hình học | 4,7 |
| Giải quyết (`resolve`) | 0,10 |
| Khác (kiểm SHA, nạp span, ghi kết quả) | 1,4 |
| Tổng | 200,4 (199,7 / 202,0 / 200,4) |

- Không đo được thời gian theo địa chỉ "khi cache đã có": cache hình học (`s5_geom_cache`) chỉ tồn tại trong tiến trình, không lưu ra đĩa (báo cáo 12), và đường script 141 dựng lại lớp hình học mỗi lần chạy. Giai đoạn dựng chiếm phần lớn (khoảng 185 s trên 200 s). Phần thật sự chỉ giải quyết dòng (resolve) là 0,10 s cho 181 dòng, nhưng phần này không đại diện cho chi phí của một địa chỉ mới vì địa chỉ mới cần dựng lớp theo phường của nó.
- Do đó con số trung thực cho M2 là chi phí lô: khoảng 3,3 phút cho 181 dòng, tức khoảng 1,1 giây mỗi dòng gồm cả dựng, trên một máy. Không nên quy thành độ trễ theo yêu cầu.
- Số thời gian dựng ban đầu của báo cáo 12 (A24 452,97 s cho 875 dòng, một lượt, có tải đồng thời) không so trực tiếp được với phép đo này (tập khác, chế độ khác).
- RAM đỉnh 436 MB là của tiến trình Python chính (không gồm runtime neural, vì H1 dùng span PhoBERT-CRF đã sinh sẵn ở `pcrf_spans.jsonl`; thời gian suy luận T0 của 181 chuỗi đó không nằm trong 200 s).

## Cấu hình máy

- CPU: Intel Core i7-12700H (12th Gen), 20 CPU logic, một socket, 2 luồng mỗi lõi. WSL2, nhân 6.6.87.2-microsoft-standard-WSL2.
- RAM của WSL: 5.923 MB (5,8 GiB), swap 2 GB. Không có GPU.
- Python: runtime chính 3.14.4 với numpy 2.5.3, pandas 2.3.3, shapely 2.1.2. Runtime neural: Python 3.11, torch 2.8.0+cpu. Số luồng T0: `OMP_NUM_THREADS=6`, `MKL_NUM_THREADS=6`, `torch.set_num_threads(6)`.

## Giới hạn

- Một máy, WSL2 trên Windows, không có GPU; số tuyệt đối không chuyển sang máy khác. Hệ điều hành chủ vẫn chạy các việc khác trong lúc đo; không cô lập bộ xử lý.
- Thời gian tải T0 (97 s) cao so với suy luận vì đọc checkpoint và tokenizer từ ổ `/mnt/d` qua WSL và nạp bộ tách từ Java; ba lần đều gần nhau (96,8-97,5 s) nên không phải hiệu ứng bộ nhớ đệm lần đầu. Trên đĩa gốc Linux có thể nhanh hơn; chưa đo.
- Độ trễ T0 tính cả tách từ (VnCoreNLP), căn chỉnh, mô hình và giải mã CRF cho batch 1. Với batch 16/32 các chuỗi được đệm; chưa đo trường hợp địa chỉ dài hơn mẫu.
- Mẫu 300 chuỗi gồm cả địa chỉ cũ và mới của BIDV, độ dài và kiểu viết thiên về địa chỉ chi nhánh ngân hàng; không đại diện cho mọi đầu vào.
- Thành phần T1-PIPE và demo nhỏ hơn 1 ms; ở mức này nhiễu của đồng hồ và bộ nhớ đệm có ảnh hưởng. Đã ghi riêng lượt đầu.
- Tính toán M2 theo lô như trên; không có độ trễ từng địa chỉ. Đo T3 và các chế độ M1/M3 (V-RAG dùng LLM cục bộ 7-9 token/giây, báo cáo 30) không nằm trong gói này.
- Worktree được checkout dạng CRLF nên hash gazetteer đóng băng không khớp (bẫy 1). Script tạo một bản sao LF trong `data/interim/sprint05/runtime_bench/lf_view/` để kiểm hash; tệp đóng băng không bị sửa.
