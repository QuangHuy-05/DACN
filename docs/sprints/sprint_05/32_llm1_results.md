# 32. Kết quả gói LLM1: tầng hai bằng LLM cục bộ có từ chối

**Ngày:** 24/11/2026. **Khai báo:** [31](31_llm1_declaration.md) (kể cả mục 7 "Sửa đổi", ghi trước khi chạy). **Runtime:** [30](30_llm0_runtime.md), Qwen2.5-7B-Instruct Q4_K_M, `llama-server` 127.0.0.1.
**Mã:** `scripts/133_llm1_tier2.py`, `src/evaluation/s5_llm1.py`, `tests/test_s5_llm1.py`. **Số đếm:** `data/processed/evaluation/sprint05/llm1_20261124_v1/llm1_counts.json` (SHA trong file `.sha256` cùng thư mục). Đầu ra thô và địa chỉ chỉ ở `data/interim/sprint05/llm1/` (gitignored).

## 1. Kết luận

- **V-RAG: `NEGATIVE`.** Trả thêm 135 câu đơn (đạt LLM-C2) nhưng độ chính xác 0,778, thấp hơn nhiều so với 0,90 (LLM-C1 không đạt). Độ chính xác toàn hệ giảm hơn 0,01 ở 5/6 nguồn (LLM-C3 không đạt).
- **V-KNOW: `NEGATIVE`.** Không θ nào trong lưới đạt độ chính xác ≥ 0,91 trên năm nguồn còn lại, nên θ LOSO là "không có" ở cả sáu nguồn và không trả lời dòng nào. Tri thức của mô hình về hệ cũ không đủ tin cậy.
- **Kết hợp: `NEGATIVE`**, trùng V-RAG vì V-KNOW không trả lời dòng nào.
- Không nên đưa tầng hai này vào hệ chính. Độ phủ thông tin tăng nhưng câu đơn mới sai khoảng 1/5.

## 2. Phạm vi và vận hành

Nguồn số: `llm1_counts.json` (khóa `context_rows_by_source`, `operational`, `context_flags`).

| Mục | Giá trị |
|---|---|
| Dòng hệ nền không có thông tin (có chấm điểm, ≥ 2 ứng viên) | 1.211 (tb729 100, a15 96, a19 235, a24 377, c1 245, s3 158) |
| Dòng bỏ vì dưới 2 ứng viên | 3 (tb729) |
| Dòng có ít nhất một thực thể đủ điều kiện | 666 (55%) |
| Dòng có thực thể gán được phường cũ | 421 |
| Dòng có ứng viên thiếu đa giác | 233 |
| Dòng thiếu đa giác phường mới (lấy hợp ứng viên) | 17 |
| Số lượt gọi V-RAG / V-KNOW | 666 / 1.211 |
| V-RAG bỏ gọi vì không có thực thể (`NO_ENTITY`) | 545 |
| Thời gian chạy V-RAG / V-KNOW (tổng thời gian chờ từng lượt) | 1.465 s (2,2 s/lượt) / 1.059 s (0,87 s/lượt) |
| JSON hỏng | 0 / 0 (grammar `json_schema`) |

Mỗi lệnh nền chạy dưới 60 phút. Toàn bộ chạy xong trong một đợt, không cần resume.

## 3. Bảng tiêu chí (gộp LOSO, so hệ nền trên cùng dòng)

| Biến thể | Câu đơn mới (đúng/trả lời) | Độ chính xác | Wilson dưới (95% một phía) | CI bootstrap cụm 95% | Δ dòng có thông tin | Cụm | C1 (≥ 0,90) | C2 (≥ +30, ≥ 10 cụm) | C3 (giảm ≤ 0,01) | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|
| V-RAG | 105/135 | 0,7778 | 0,7138 | 0,7054–0,8473 | +135 | 126 | không đạt | đạt | không đạt | NEGATIVE |
| V-KNOW | 0/0 | không có | không có | không có | 0 | 0 | không đạt | không đạt | đạt | NEGATIVE |
| Kết hợp | 105/135 | 0,7778 | 0,7138 | 0,7054–0,8473 | +135 | 126 | không đạt | đạt | không đạt | NEGATIVE |

Bootstrap: B = 10.000, seed 20261014, cụm = mã phường mới theo nguồn. "Δ dòng có thông tin" đếm mọi câu đơn mới, kể cả sai.

### 3.1 V-RAG theo nguồn

| Nguồn | Mới đúng/trả lời | Độ chính xác mới | Độ chính xác hệ nền | Độ chính xác sau cộng | Giảm | C3 (≤ 0,01) |
|---|---|---|---|---|---|---|
| tb729 | 7/9 | 0,778 | 0,942 | 0,923 | 0,019 | không đạt |
| a15 | 7/12 | 0,583 | 0,913 | 0,888 | 0,025 | không đạt |
| a19 | 16/22 | 0,727 | 0,925 | 0,903 | 0,022 | không đạt |
| a24 | 32/37 | 0,865 | 0,904 | 0,900 | 0,004 | đạt |
| c1 | 26/32 | 0,813 | 0,909 | 0,895 | 0,014 | không đạt |
| s3 | 17/23 | 0,739 | 0,877 | 0,863 | 0,014 | không đạt |

Cận dưới Wilson từng nguồn trong `llm1_counts.json`; nguồn nào cũng dưới 0,90 (cao nhất a24: 0,747).

### 3.2 V-RAG: lý do quyết định (1.211 dòng)

| Lý do | Số dòng |
|---|---|
| `NO_ENTITY` (không gọi mô hình) | 545 |
| `ABSTAIN` (mô hình từ chối) | 492 |
| `OK` (trả câu đơn) | 135 |
| `EVIDENCE_WITHOUT_WARD` (trích thực thể chưa gán phường cũ) | 23 |
| `WARD_MISMATCH` (phường không khớp thực thể) | 16 |

Tỷ lệ từ chối cuối cùng: 0,8885. Gồm cả 39 dòng bị loại vì `evidence_id` không hợp lệ về mặt phường (23 + 16), tức mô hình vẫn chọn dù bằng chứng không dùng được.

### 3.3 V-KNOW và chọn θ

V-KNOW gọi mô hình cho cả 1.211 dòng: 446 dòng chọn một nhãn, 765 dòng chọn "Không xác định". Trên các dòng chọn nhãn, độ chính xác theo ngưỡng (gộp sáu nguồn, chỉ để mô tả; θ được chọn LOSO):

| θ | Số dòng chọn | Đúng | Độ chính xác |
|---|---|---|---|
| 0,50 | 428 | 137 | 0,320 |
| 0,60 | 398 | 131 | 0,329 |
| 0,70 | 353 | 118 | 0,334 |
| 0,80 | 318 | 110 | 0,346 |
| 0,90 | 263 | 97 | 0,369 |
| 0,95 | 230 | 87 | 0,378 |

Độ chính xác tăng chậm theo θ và không bao giờ gần 0,91. Mô hình tự tin nhưng sai, đúng như cảnh báo ở mục 6 của khai báo. Độ tin cậy lấy từ xác suất thô của token nhãn (xem 31, mục 7.6).

## 4. Lỗi theo nhóm dòng (V-RAG = kết hợp)

Nhóm do `classify_row` của script 113 (năm nguồn) hoặc có/không đường (S3). Nguồn: `llm1_counts.json`, khóa `groups`.

| Nhóm | Số dòng | Trả lời | Đúng | Độ chính xác |
|---|---|---|---|---|
| NO_STREET | 571 | 46 | 38 | 0,826 |
| GEOM_UNUSABLE:WARD_INCOMPLETE | 147 | 20 | 13 | 0,650 |
| STREET_NOT_IN_NEW_WARD | 109 | 11 | 8 | 0,727 |
| S3_STREET | 111 | 17 | 13 | 0,765 |
| NO_STREET_GEOMETRY | 100 | 16 | 14 | 0,875 |
| OTHER | 86 | 14 | 12 | 0,857 |
| S3_NO_STREET | 47 | 6 | 4 | 0,667 |
| MULTI_TOUCHED_4+ | 27 | 4 | 2 | 0,500 |
| GEOM_UNUSABLE:NO_NEW_POLYGON | 13 | 1 | 1 | 1,000 |

Nhóm có đa giác phường cũ chưa đầy đủ (`WARD_INCOMPLETE`) sai nhiều nhất trong nhóm đủ lớn. Cỡ mẫu từng nhóm nhỏ, không kết luận được hơn xu hướng.

## 5. Trình tự và toàn vẹn

1. Ngữ cảnh dựng không đọc nhãn: SHA `d7b08f52…a66b7`; mẫu prompt SHA `6f8e84c1…017ebe` (khớp mục 7.10 của 31).
2. Đầu ra thô và quyết định không nhãn lưu trước khi nối nhãn: `decisions_manifest_v1.json` ghi SHA quyết định `e59cedc1…25f69e`, SHA từng file thô và SHA prompt. `--score` từ chối chạy nếu SHA lệch.
3. Nhãn nối sau đó: `gold` của `development_v7/scored_rows.json` (năm nguồn); S3 phân giải từ `old_text` bằng `old_site` của script 121.
4. Không chạy lại mô hình sau khi thấy nhãn. Không đổi mẫu prompt, lưới θ hay tiêu chí.

## 6. Giới hạn

- **Nhãn S3 của các dòng hệ nền không có thông tin chưa được rà tay.** Đợt kiểm 337 dòng của S3 chỉ gồm dòng có thông tin ở hệ nền, nên 158 dòng ở đây dùng khoá cũ do bộ phân tích của script 121 tính. Độ chính xác S3 của câu mới (17/23) chịu rủi ro nhãn sai.
- Sáu nguồn đã dùng để phát triển hệ nền; LOSO chỉ giảm rủi ro lạc quan của θ. Với V-KNOW kết luận không phụ thuộc điều này vì không θ nào đạt.
- Đa giác phường cũ chưa đầy đủ ở 233 dòng; thực thể ở đó có thể không gán được phường. Đây là cận trên cho hiệu quả của V-RAG với dữ liệu hiện có.
- Danh mục đường OSM chỉ gồm tên đường trong dump các nguồn và `s3_streets_s5_v1`, không phải toàn bộ OSM.
- Mô hình có thể đã thấy địa chỉ công khai khi huấn luyện; không loại trừ được.
- Một mẫu prompt, một seed, một mô hình 4-bit. Kết quả âm không loại trừ mô hình hay prompt khác, nhưng bất kỳ hệ nào khác cần tập kiểm tra ngoài mới (quy tắc "chấm một lần").
- 545 dòng không có thực thể đủ điều kiện nên V-RAG không có gì để làm. Dù mô hình tốt hơn, trần độ phủ của V-RAG với dữ liệu hiện có là 666/1.211 dòng.
