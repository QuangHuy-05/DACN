# 30 - LLM0: runtime LLM cục bộ (quyết định 34)

Ngày dựng: 24/11/2026. Chỉ dựng và thử khói trên dữ liệu tổng hợp (địa chỉ giả). Chưa chạy trên dữ liệu dự án.

## 1. Vị trí và lý do

- Runtime ở `D:\DACN_llm\` (Windows), ngoài repo. Lý do: máy Windows có 15,6 GB RAM, WSL chỉ cấp khoảng 5 GB (không đủ nạp model 4,4 GiB cùng hệ điều hành). GPU RTX 3050 Laptop 4 GB (khoảng 2 GB đã bị màn hình chiếm); ổ D còn khoảng 143 GB.
- Không đụng `~/.venv_dacn`, `runtime_py311`, `runtime_neural_d_v1`, `~/.venv_deepparse`, và không cài vào Python hệ thống.
- Cấu trúc:
  - `D:\DACN_llm\llama_cpp_bin\` - llama.cpp bản dựng sẵn b12651 (commit f5e6915c2), CUDA 12.4, kèm `cudart` (runtime CHÍNH).
  - `D:\DACN_llm\models\` - model GGUF (hai mảnh) và `SHA256.txt`.
  - `D:\DACN_llm\venv\` - venv Python 3.11 có `llama-cpp-python` 0.3.37 (wheel CUDA 12.4, index abetlen) + `nvidia-cuda-runtime-cu12` 12.4, `nvidia-cublas-cu12` 12.4, `huggingface_hub` 2.4.0, `numpy` 2.4.6. **Không dùng được** (xem mục 6).
  - `start_server.sh`, `smoke_server.py`, `smoke_abstain.py`, `smoke.py`, `load_env.py` - script khởi động và thử khói.

## 2. Model

- Qwen2.5-7B-Instruct, GGUF Q4_K_M (4,36 GiB, 7,62 B tham số), hai mảnh.
- Nguồn: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF (repo chính thức Qwen).
- Giấy phép: Apache-2.0 (API Hugging Face `license: apache-2.0`, repo có file `LICENSE`).
- SHA-256:
  - `qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf`: `dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db`
  - `qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf`: `539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a`
- Bản 3B không tải: 7B đạt tốc độ trên ngưỡng 2 token/giây. (Lưu ý nếu phải lùi: Qwen2.5-3B dùng giấy phép riêng "qwen-research", chỉ nghiên cứu phi thương mại.)
- llama.cpp b12651: MIT. Zip `llama-b12651-bin-win-cuda-12.4-x64.zip` SHA-256 `1a6c090f…20a29`; `cudart-llama-bin-win-cuda-12.4-x64.zip` SHA-256 `8c79a9b2…1d6`.

## 3. Kết quả đo (RTX 3050 4 GB, i7-12700H, 8 luồng)

`llama-bench` (pp128 / tg32, độ nhiễu lớn vì GPU còn khoảng 2 GB trống):

| n_gpu_layers | tg (token/s) | pp (token/s) |
| --- | --- | --- |
| 0 | 2,85 | 119 |
| 12 | 5,27 | 137 |
| 16 | **6,69** | 71 |
| 20 | 4,16 | 78 |
| 24 | 3,09 | 97 |

Từ 20 lớp trở lên chậm hơn vì VRAM đầy, tràn sang bộ nhớ chia sẻ. Chọn **16 lớp**.

Thử khói với `llama-server` (ngl 16, ctx 4096): sinh 7,8-9,3 token/s; prefill khoảng 150 token mất dưới 1 giây khi nóng. RAM tiến trình (working set) khoảng 4,7 GB; VRAM toàn máy 3,9 GB (gồm khoảng 2,1 GB của màn hình). Tải model khoảng 20-30 giây.

Định dạng JSON: dùng `response_format` kiểu `json_schema` (grammar của llama.cpp), 100% hợp lệ trong mọi lượt thử (4/4), đủ ba khoá `answer`, `evidence`, `abstain` (bool).

Hành vi trên ví dụ giả: có bằng chứng "xã Gia A cũ sáp nhập vào Xã Đỏ" thì trả `Xã Đỏ`, `abstain=false`; bằng chứng "(không có)" thì `abstain=true`. Chỉ là thử khói, không phải đánh giá chất lượng.

## 4. Cấu hình khuyến nghị

`-ngl 16 -c 4096 -t 8`, nhiệt độ 0, `max_tokens` 150-200, luôn dùng `json_schema` có `additionalProperties:false`. Prompt có dấu tiếng Việt; prompt không dấu làm model lạc sang tiếng Trung. Ghi cứng `seed` nếu cần tái lập (nhiệt độ 0 đã gần xác định). Đóng các ứng dụng dùng GPU để tăng VRAM trống. Khoảng 10 giây cho mỗi lượt (150 token vào, 45 ra): 1.000 lượt khoảng 1-2 giờ.

## 5. Cách gọi

```bash
# Bật server (chỉ lắng nghe 127.0.0.1:8085, không ra mạng)
bash /d/DACN_llm/start_server.sh 16 4096 &
curl localhost:8085/health
# Thử khói
PYTHONIOENCODING=utf-8 python D:/DACN_llm/smoke_abstain.py
# Tắt
taskkill //F //IM llama-server.exe
```

Gọi từ Python (chỉ cần `urllib`, API tương thích OpenAI): POST `http://127.0.0.1:8085/v1/chat/completions` với `messages`, `temperature:0`, `response_format:{"type":"json_schema","json_schema":{"name":"a","strict":true,"schema":{...}}}`. Xem `D:\DACN_llm\smoke_server.py`.

## 6. Giới hạn và vấn đề

- `llama-cpp-python` 0.3.37 (wheel CUDA dựng sẵn) **không chạy** trên máy này: bản CPU trong wheel biên dịch với AVX512 (`AVX512 = 1`), mà i7-12700H không có AVX512, nên tạo context báo `0xc000001d` (illegal instruction), kể cả `n_gpu_layers=0`. Import và phát hiện GPU vẫn thành công. Wheel cũng thiếu DLL CUDA nên phải cài `nvidia-*-cu12` vào venv. Cách khắc phục đã dùng: llama.cpp chính thức, nạp CPU backend động (`ggml-cpu-alderlake.dll`). Muốn dùng lại thư viện Python cần tự dựng từ nguồn (cần MSVC + CUDA toolkit, chưa có) hoặc thay `ggml-cpu.dll`; chưa thử.
- VRAM trống chỉ khoảng 2 GB nên chỉ offload được khoảng 16/28 lớp; tốc độ 7-9 token/s.
- Qwen2.5 có xu hướng trả lời tiếng Trung khi prompt không dấu; luôn ép bằng prompt tiếng Việt có dấu.
- Dữ liệu dự án không được gửi ra dịch vụ ngoài: server chỉ bind 127.0.0.1. Việc tải model/binary là lần duy nhất dùng mạng.
- Chưa chạy trên dữ liệu thật; chất lượng tầng hai (RAG đóng, từ chối) cần khai báo và đánh giá riêng.
