# A4: phân tầng nhãn Lai của T1

Ngày 22/11/2026. Phân tích mô tả theo [khai báo trước](18_a4_declaration.md). Không sửa nhãn, split, prediction; không huấn luyện, chọn luật hay hệ trên test. Nguồn toàn bộ số: `data/processed/evaluation/sprint05/a4_lai_strata_20261122_v1/strata_counts.csv`, `metrics.csv`, `confusion_counts.csv`.

## 1. Số mẫu

`D`: có bằng chứng tên chỉ thuộc mỗi hệ; `I`: có ít nhất một chuỗi phường–huyện–tỉnh cũ hoặc phường–tỉnh mới hợp lệ theo cha trong gazetteer; `U`: chưa đủ bằng chứng. Ba thẻ được gán trước khi nối nhãn. `I` không có nghĩa nhãn sai; `U` không có nghĩa không phân biệt được.

| Tập | D: tổng (Lai/cu/moi) | I: tổng (Lai/cu/moi) | U: tổng (Lai/cu/moi) | Tổng |
|---|---:|---:|---:|---:|
| synth_eval | 251 (248/3/0) | 1.770 (536/905/329) | 174 (95/79/0) | 2.195 |
| data06 | 113 (113/0/0) | 406 (406/0/0) | 61 (61/0/0) | 580 |
| test Sprint 3, hậu nghiệm | 4 (4/0/0) | 46 (0/34/12) | 14 (1/13/0) | 64 |

Nhãn Lai trong tầng I lần lượt là 536/879 ở synth_eval và 406/580 ở data06. Có 3 mẫu nhãn `cu` ở tầng D của synth_eval; thẻ chỉ là bằng chứng từ tên, không phải phán quyết nhãn.

## 2. Kết quả theo hệ và tầng

Mỗi ô là **accuracy / macro-F1 / F1 Lai / lỗi im lặng**. `—`: không tính theo quy ước WP2; macro-F1 không tính khi tầng chỉ có một lớp gold, F1 Lai không tính nếu không có gold Lai. Macro-F1 khi có ít nhất hai lớp là trung bình trên cả ba lớp, kể cả lớp không có support. Từ chối tính sai ở accuracy, không tính vào lỗi im lặng. Không so sánh trực tiếp F1 giữa các tầng có thành phần nhãn khác nhau.

| Tập | Hệ | Gộp | D | I | U |
|---|---|---|---|---|---|
| synth_eval | HEUR-JW | 0,498 / 0,397 / 0,451 / 631 | 0,733 / 0,282 / 0,846 / 67 | 0,441 / 0,255 / 0,011 / 535 | 0,736 / 0,539 / 0,832 / 29 |
| synth_eval | T1-PIPE-CRF | 0,498 / 0,396 / 0,449 / 621 | 0,733 / 0,282 / 0,846 / 66 | 0,441 / 0,252 / 0,004 / 531 | 0,741 / 0,547 / 0,845 / 24 |
| synth_eval | T1-FEAT | 0,892 / 0,911 / 0,870 / 236 | 1,000 / 0,667 / 1,000 / 0 | 0,881 / 0,892 / 0,792 / 211 | 0,856 / 0,583 / 0,936 / 25 |
| data06 | HEUR-JW | 0,295 / — / 0,455 / 409 | 0,982 / — / 0,991 / 2 | 0,000 / — / 0,000 / 406 | 0,984 / — / 0,992 / 1 |
| data06 | T1-PIPE-CRF | 0,295 / — / 0,455 / 408 | 0,982 / — / 0,991 / 2 | 0,000 / — / 0,000 / 406 | 0,984 / — / 0,992 / 0 |
| data06 | T1-FEAT | 0,548 / — / 0,708 / 262 | 1,000 / — / 1,000 / 0 | 0,357 / — / 0,526 / 261 | 0,984 / — / 0,992 / 1 |
| test | HEUR-JW | 0,922 / 0,925 / 0,909 / 2 | 1,000 / — / 1,000 / 0 | 0,957 / 0,632 / — / 2 | 0,786 / 0,623 / 1,000 / 0 |
| test | T1-PIPE-CRF | 0,938 / 0,985 / 1,000 / 0 | 1,000 / — / 1,000 / 0 | 1,000 / 0,667 / — / 0 | 0,714 / 0,606 / 1,000 / 0 |
| test | T1-PIPE-DYN | 0,969 / 0,982 / 1,000 / 0 | 1,000 / — / 1,000 / 0 | 0,978 / 0,652 / — / 0 | 0,929 / 0,653 / 1,000 / 0 |
| test | PROPOSED-DYN | 0,719 / 0,563 / 0,000 / 6 | 0,000 / — / 0,000 / 3 | 0,783 / 0,587 / — / 1 | 0,714 / 0,278 / 0,000 / 2 |
| test | T1-FEAT | 0,703 / 0,664 / 0,417 / 19 | 1,000 / — / 1,000 / 0 | 0,848 / 0,628 / — / 7 | 0,143 / 0,122 / 0,222 / 12 |

Các hệ baseline, T1-FEAT-NOGAZ và T1-PIPE-PCRF cùng kết quả đầy đủ trong `metrics.csv`. WP2 tier 1 không có prediction DYN head trên hai tập sinh; không suy diễn giá trị thiếu. T1-PIPE-DYN dùng span DYN và luật gazetteer, khác đầu phân loại `PROPOSED-DYN`.

## 3. Nhận xét

- Trên test, F1 Lai của DYN bằng 0 không thể giải thích bằng tầng I: không có mẫu Lai nào thuộc I. Bốn mẫu Lai ở D và một ở U đều không được DYN dự đoán đúng; D có ba lỗi im lặng và một từ chối. Cỡ mẫu Lai chỉ là 5, nên không khái quát nguyên nhân.
- Với HEUR-JW trên data06, cả 406 mẫu I nhãn Lai đều bị dự đoán sai có trả lời; ở D đúng 111/113. Với synth_eval, F1 Lai ở I là 0,011 so với 0,846 ở D; I chứa cả ba lớp, D chỉ có Lai và 3 mẫu cu. Các chênh lệch mô tả này phụ thuộc nhãn của dữ liệu sinh và thành phần tầng.
- T1-FEAT vẫn dự đoán Lai ở tầng I: F1 Lai 0,792 trên synth_eval, 0,526 trên data06. Kết quả này không chứng minh văn bản phân biệt ý định cũ và lai: quy tắc sinh và tương quan trong dữ liệu có thể được học.
- Test có 46 mẫu I, nhưng không có Lai; 34 cu và 12 moi. Số liệu phù hợp cảnh báo tại [báo cáo 40](../sprint_04/40_t1_abstain_results.md): cùng một cách đọc một hệ có thể đi với nhãn khác theo nguồn. Không thể đánh giá F1 Lai của nhóm I trên test.

## 4. Giới hạn và tái lập

Luật chỉ xét ba đoạn cuối tách bằng phẩy, chấm phẩy hoặc xuống dòng, tra chính xác và xét loại đơn vị. Tên trùng khác cấp, địa chỉ không có dấu phân cách, thiếu đơn vị hoặc gazetteer thiếu dữ liệu có thể bị phân tầng chưa phù hợp. Quan hệ cha chỉ kiểm tra cho tầng I; D là bằng chứng tên riêng hệ, không kiểm tra tính tương thích địa lý. Không có kiểm tra thủ công hoặc khoảng tin cậy; phân tích mang tính hậu nghiệm đối với test và không xác lập quan hệ nhân quả.

File thẻ ID nằm trong `data/interim/evaluation/sprint05/a4_lai_strata_20261122_v1/text_strata.csv`. `freeze_manifest.json` ghi hash thẻ, khai báo, văn bản, gazetteer, mã, gold và prediction. Input text chỉ có `key` và `text`; 100 dòng test được gán thẻ trước, rồi mask WP2 giữ 64 dòng có nhãn. Gold và prediction WP2 được kiểm hash với manifest; input văn bản được kiểm theo manifest tier 2. Trong worktree này file prediction WP2 thiếu và một số file CSV bị đổi dòng CRLF, nên run đọc bản gốc khớp hash tại thư mục dự án gốc, không sửa các file đó. Đầu ra công khai chỉ gồm số đếm, chỉ số dẫn xuất và hash.

Chạy `python scripts/127_t1_lai_strata.py --wp2 <thư-mục-WP2-khớp-hash>` trong WSL; script từ chối ghi đè thư mục đã có. Kiểm thử: `python -m unittest tests.test_s5_lai_strata -v` và `python -m unittest discover -s tests -v`.

Chạy lại vào thư mục tạm: SHA-256 của file thẻ, `strata_counts.csv` và `metrics.csv` trùng run chính. Năm test module A4 và một test tích hợp gazetteer mới đều qua. Bộ toàn repo chạy 1.210 test: 5 thất bại, 14 lỗi, 9 bỏ qua. Các lỗi bao gồm hash file đóng băng không khớp trong worktree, khác CRLF/LF và thiếu file prediction; đây là 19 lỗi môi trường đã biết. Test tích hợp mới được thêm sau khi bộ toàn repo đã bắt đầu và được chạy riêng.
