# 31. Khai báo gói LLM1: tầng hai bằng LLM cục bộ có từ chối (trước khi hiện thực)

**Ngày:** 24/11/2026. **Căn cứ:** quyết định 34 của [24](../sprint_04/24_owner_decisions_20261015.md); runtime [30](30_llm0_runtime.md) (Qwen2.5-7B-Instruct Q4_K_M, llama.cpp `llama-server`, 127.0.0.1, 7–9 token/giây); research [23a](23a_research_gemini_hydrogen.md) (PA7).

**Mục tiêu:** tăng độ phủ thông tin của T2 mới → cũ bằng cách trả lời một phần các dòng hệ nền đang từ chối, giữ độ chính xác câu đơn ≥ 0,90. Bằng chứng phát triển, đánh giá leave-one-source-out (LOSO) trên sáu nguồn (TB729, A15, A19, A24, C1, S3).

## 1. Phạm vi (cố định)

- **Hệ nền:** PRIMARY+S1 với đa giác `v6`, câu trả lời đã đóng băng. Chỉ xử lý các dòng hệ nền **không có thông tin** (không câu đơn, không tập). Không đổi câu trả lời đã có.
- **Tập ứng viên** của mỗi dòng: các phường cũ của phường mới theo bảng sáp nhập (không dùng đáp án). Bỏ dòng có đúng một ứng viên (đã bị lọc khỏi bộ chính).
- Mô hình chỉ nhận chuỗi địa chỉ mới và ngữ cảnh mô tả ở mục 2; không gửi dữ liệu ra ngoài máy.

## 2. Hai biến thể

**V-RAG (RAG đóng):** ngữ cảnh gồm danh sách ứng viên (tên phường cũ kèm quận/huyện cũ) và tối đa 10 thực thể truy xuất được trong phường mới từ dữ liệu sẵn có: đối tượng có tên của OSM (mốc ≤ 30/06/2025) và tên đường OSM, xếp theo độ trùng token với chuỗi địa chỉ (sau chuẩn hoá tiếng Việt), mỗi thực thể ghi phường cũ chứa nó (theo đa giác `v6`) nếu xác định được. Mô hình phải chọn một phường kèm `evidence_id` thuộc danh sách thực thể, hoặc từ chối. Câu trả lời không trích `evidence_id` hợp lệ, hoặc phường không khớp phường của thực thể được trích, bị coi là từ chối.

**V-KNOW (tri thức của mô hình, chọn trong tập):** ngữ cảnh chỉ gồm chuỗi địa chỉ và danh sách ứng viên đánh nhãn A, B, C…, thêm lựa chọn "Không xác định". Mô hình chọn một nhãn. Độ tin cậy = xác suất của nhãn được chọn, lấy từ log-prob token (llama.cpp `n_probs`).

Cả hai: nhiệt độ 0, prompt tiếng Việt có dấu, đầu ra JSON theo grammar; cùng một mẫu prompt cố định ghi kèm SHA trước khi chạy.

## 3. Quyết định và chọn ngưỡng

- V-RAG: trả câu đơn khi mô hình chọn và kiểm `evidence_id` hợp lệ; không có ngưỡng.
- V-KNOW: trả câu đơn khi độ tin cậy ≥ θ. Với mỗi nguồn giữ lại, chọn θ nhỏ nhất trong {0,50; 0,60; 0,70; 0,80; 0,90; 0,95} sao cho trên năm nguồn còn lại độ chính xác câu đơn mới ≥ 0,91 và có ≥ 20 câu; không đạt thì không trả lời ở nguồn giữ lại.
- **Kết hợp (mô tả, chọn trước):** lấy V-RAG trước, rồi V-KNOW cho dòng còn lại.

## 4. Tiêu chí (gộp LOSO, so hệ nền trên cùng dòng)

| Mã | Tiêu chí |
|---|---|
| LLM-C1 | Độ chính xác câu đơn mới ≥ 0,90 (kèm cận dưới Wilson một phía 95% và CI bootstrap cụm) |
| LLM-C2 | Δ dòng có thông tin ≥ +30 (gộp), trải ≥ 10 cụm |
| LLM-C3 | Độ chính xác câu đơn toàn hệ của mỗi nguồn giảm không quá 0,01 |

Báo riêng từng biến thể; mỗi biến thể kết luận `SUPPORTED_ON_DEV` hoặc `NEGATIVE`. Báo thêm: tỷ lệ từ chối, tỷ lệ JSON hỏng, thời gian chạy, và lỗi theo nhóm dòng (không đường, thiếu đa giác, …).

## 5. Thứ tự

Dựng prompt và ngữ cảnh (không nhãn) kèm SHA → chạy mô hình, lưu đầu ra thô và quyết định kèm SHA trước khi nối nhãn → chọn θ LOSO → chấm → báo cáo `32_llm1_results.md`.

## 6. Giới hạn

- Tri thức của mô hình về hệ cũ có thể sai hoặc lỗi thời; V-KNOW dễ tạo câu trả lời tự tin nhưng sai, nên chỉ được chấp nhận qua ngưỡng chọn bằng LOSO.
- Sáu nguồn đã dùng để phát triển hệ nền; LOSO chỉ giảm rủi ro lạc quan.
- Mô hình có thể đã thấy một phần địa chỉ công khai trên mạng khi huấn luyện; không loại trừ được.

## 7. Sửa đổi (diễn giải vận hành, ghi TRƯỚC khi chạy mô hình; 24/11/2026)

Các điểm dưới đây là diễn giải chưa có luật ở mục 1–6. Chúng được cố định trước khi gọi mô hình. Không đổi tiêu chí, ngưỡng hay lưới θ.

1. **Hệ nền và tập dòng.** Dòng "không có thông tin" = `answered=0` và `set_size=0` trong câu trả lời đóng băng PRIMARY+S1 (v6 cho năm nguồn; `systems.PRIMARY+S1` cho S3, chỉ dòng `main`). Chỉ dòng có chấm điểm. Dòng có dưới hai ứng viên bị bỏ (tb729: 3 dòng, không có danh sách ứng viên để đưa cho mô hình). Kết quả: 1.211 dòng (tb729 100, a15 96, a19 235, a24 377, c1 245, s3 158).
2. **Chuỗi địa chỉ đưa cho mô hình.** Năm nguồn: phần đầu địa chỉ gốc (`head`) + tên phường/xã mới + tên tỉnh mới. S3: `new_text`. Không gửi chuỗi hệ cũ và không gửi nhãn.
3. **Ứng viên.** Là các phường cũ của phường mới trong bảng sáp nhập (`row["cands"]` với năm nguồn; tra gazetteer s3_v2 với S3). Xếp theo khoá (tỉnh, quận/huyện, phường/xã) tăng dần, gán nhãn A, B, C, … Lựa chọn "Không xác định" có nhãn `0`.
4. **Thực thể của V-RAG.**
   - Nguồn: đối tượng có tên của OSM (mốc ≤ 30/06/2025, `places.pkl`) nằm trong đa giác phường mới, cộng tên đường trong danh mục đường OSM đã dựng (đường trong dump năm nguồn và `s3_streets_s5_v1`) có đoạn nằm trong phường mới.
   - Đa giác phường mới: từ dump nếu có; không có thì hợp đa giác các phường cũ ứng viên.
   - Phường cũ của thực thể (`v6`): đối tượng điểm nằm đúng một đa giác ứng viên thì ghi phường đó. Đường: đúng một ứng viên có đoạn đường thuộc phường mới nằm trong đa giác ứng viên dài ≥ 30 m thì ghi phường đó. Còn lại: "chưa xác định".
   - Độ trùng token: chuẩn hoá chữ thường, giữ dấu, tách chữ và số, bỏ từ chung (đường, phố, ngõ, xã, phường, khu, ấp, thôn, …; danh sách `STOP_TOKENS` trong `s5_llm1.py`) và bỏ token của tên phường/tỉnh mới khỏi chuỗi địa chỉ. Thực thể đủ điều kiện khi ≥ 50% token nội dung của tên nằm trong địa chỉ và không chỉ khớp bằng chữ số (trừ khi mọi token nội dung đều khớp).
   - Xếp hạng: độ phủ giảm dần, số token khớp giảm dần, thực thể có phường cũ xác định trước, rồi tên. Loại bản trùng (tên, phường). Giữ tối đa 10, `evidence_id` = E1…E10.
   - **Dòng không có thực thể đủ điều kiện:** V-RAG ghi từ chối `NO_ENTITY`, không gọi mô hình. V-KNOW vẫn gọi.
5. **Đầu ra V-RAG.** JSON `{evidence_id, ward, abstain}` theo grammar (`evidence_id` ∈ E… hoặc `none`; `ward` ∈ nhãn hoặc `0`). Trả câu đơn khi `abstain=false`, `evidence_id` thuộc danh sách, thực thể có phường cũ xác định và nhãn `ward` bằng nhãn phường của thực thể. Mọi trường hợp khác là từ chối (lý do được ghi: ABSTAIN, INVALID_EVIDENCE_ID, EVIDENCE_WITHOUT_WARD, WARD_MISMATCH, BAD_JSON).
6. **Đầu ra V-KNOW.** JSON `{choice}` với `choice` ∈ nhãn hoặc `0`. Độ tin cậy = `exp(logprob)` của token nhãn được sinh, lấy từ `logprobs.content` của llama-server (`logprobs=true`, `top_logprobs=5`). Đây là xác suất thô của mô hình trước grammar, không chuẩn hoá lại trên tập nhãn. Chọn `0` thì từ chối.
7. **Gọi mô hình.** `temperature=0`, `seed=1`, `max_tokens=80`, `cache_prompt=true`, `response_format=json_schema` (strict), một yêu cầu tại một thời điểm. Kết thúc khác `stop` bị coi là JSON hỏng. Lỗi HTTP không được ghi vào đầu ra thô, lượt resume gọi lại.
8. **Chọn θ và chấm.** Đúng mục 3. Độ chính xác để chọn θ tính trên các dòng V-KNOW chọn một nhãn với độ tin cậy ≥ θ ở năm nguồn còn lại. LLM-C1 xét điểm ước tính ≥ 0,90 (Wilson dưới và CI bootstrap cụm báo kèm, cụm = mã phường mới; B = 10.000; seed 20261014). LLM-C2: số dòng mới trả lời (kể cả sai) ≥ 30 và ≥ 10 cụm. LLM-C3: độ chính xác câu đơn của mỗi nguồn (baseline cộng câu mới) giảm không quá 0,01 so với baseline.
9. **Nhãn.** Năm nguồn: trường `gold` của `development_v7/scored_rows.json`. S3: khoá cũ phân giải từ `old_text` bằng `old_site` của script 121 (đây là nhãn chưa qua rà soát tay vì đợt kiểm 337 dòng chỉ gồm dòng có thông tin ở hệ nền). Nhãn chỉ nối trong `--score`, sau khi `decisions_v1.jsonl` đã có SHA trong `decisions_manifest_v1.json`.
10. **SHA cố định trước khi chạy.** Mẫu prompt (system, V-KNOW, V-RAG, số thực thể tối đa): `6f8e84c1423625789a92acd8b79e6ee000c01a9e07b78536c36cc3978c017ebe`. File ngữ cảnh `context_v1.jsonl`: `d7b08f5289f7e6e6e4b739a53b3dbef3a3f385be3168a1b383efe0c25e5a66b7`. Mã: `scripts/133_llm1_tier2.py`, `src/evaluation/s5_llm1.py`.
