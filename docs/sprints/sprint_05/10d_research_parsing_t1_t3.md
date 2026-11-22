# W4: Phân tích địa chỉ (T0), hệ quy chiếu thời gian (T1), đối sánh (T3) và chất lượng nhãn

Ngày 21/11/2026. Chỉ research, không chạy thực nghiệm, không cài/tải gì. Mọi khẳng định có URL. Mục "Chưa kiểm được" ở cuối liệt kê những gì chỉ đọc qua tóm tắt trang (abstract/model card), chưa đọc toàn văn.

Số nội bộ dùng để đối chiếu: T0 PhoBERT-CRF F1 0,9843 (test 64 mẫu); DYN 0,978 ± 0,011 so với 0,979 ± 0,003 (không phân biệt); HEUR-JW 0,911; Deepparse zero-shot 0,305; T1 luật 0,922, DYN 0,719, Lai F1 = 0; intra-annotator F1 0,835.

## 1. Bảng công trình và dữ liệu

### 1a. Phân tích địa chỉ (T0)

| Công trình / dữ liệu | Năm | Nội dung và số đo công bố | URL |
|---|---|---|---|
| Deepparse (Beauchemin, Yassine) | 2023 | Thư viện BiLSTM-tagger, fine-tune được, đánh giá hơn 60 nước; trung bình khoảng 99% accuracy trên nước có trong huấn luyện. Giấy phép LGPL-3.0. | https://aclanthology.org/2023.nlposs-1.3 |
| Multinational Address Parsing: A Zero-Shot Evaluation | 2021 | Chuyển giao zero-shot sang nước chưa thấy; dùng attention và domain adversarial. Bảng số theo nước không lấy được. Khớp với việc Deepparse zero-shot trên tiếng Việt chỉ 0,305 của ta (chưa thể nói là "phù hợp" nếu chưa đọc bảng). | https://arxiv.org/abs/2112.04008 |
| Is ChatGPT a game changer for geocoding (Yin, Li, Goldberg) | 2023 | Địa chỉ Mỹ. BiLSTM-CRF tốt nhất; transformer gần bằng; GPT-3 few-shot thấp hơn nhưng có tiềm năng. Trang tóm tắt không có số F1. | https://arxiv.org/abs/2310.14360 |
| Comparison of Pre-trained LMs for Turkish Address Parsing | 2023 | BERT/DistilBERT/ELECTRA/RoBERTa; mô hình riêng tiếng Thổ + MLP head nhỉnh hơn mô hình đa ngữ. Không có số trên trang tóm tắt. Là tiền lệ trực tiếp cho "encoder đơn ngữ thắng đa ngữ" ở ngôn ngữ ít tài nguyên. | https://arxiv.org/abs/2306.13947 |
| A System for Name and Address Parsing with LLMs (Tarannum et al.) | 2026 | LLM prompt, không fine-tune, lược đồ 17 trường, có bước kiểm tra. Báo "high field-level accuracy" nhưng không nêu mô hình, ngôn ngữ, số. | https://arxiv.org/abs/2601.18014 |
| Chinese address element segmentation (MacBERT + đặc trưng không gian) | 2025 | Int. J. Digital Earth; thêm đặc trưng không gian vào encoder. Chưa đọc số. | https://doaj.org/article/f9d5f7965dee470cb25423f293a77059 |
| Non-standard Chinese address parsing, CHTopoNER + FSM động | 2023 | Kết hợp NER và máy trạng thái hữu hạn cho địa chỉ không chuẩn; hướng "mô hình + ràng buộc cây hành chính". | https://mdpi.com/2076-3417/13/17/9855 |
| libpostal | liên tục | README bản Senzing nêu 99,45% trên held-out, huấn luyện "hơn 1 tỷ địa chỉ mọi nước"; README không nhắc Việt Nam hay tiếng Việt trong văn bản (chỉ có cờ emoji). Không có số theo nước. Chưa thử trên địa chỉ VN. | https://raw.githubusercontent.com/openvenues/libpostal/master/README.md |
| vnaddress (PyPI) | 2022 (bản 1.0.5 phát hành 14/05/2022) | Sửa chính tả, sắp lại thứ tự, thêm tiền tố. Không có số đo; không nhắc cải cách 2025. | https://pypi.org/project/vnaddress/ |
| vietnamadminunits (GitHub/PyPI) | 2025 | Thư viện parse và chuyển 63 tỉnh sang 34 tỉnh, kèm bảng ánh xạ 63→34. Không có benchmark. Đây là đối thủ/nguồn tham chiếu cho T2 chứ không phải T0 học máy. Mã đã có sẵn trong `third_party/`. | https://github.com/tranngocminhhieu/vietnamadminunits |
| qox/vn-address-normalizer (HF) | 2025-26 | Seq2seq ký tự, 187K địa chỉ chuẩn 34 tỉnh, beam bị ràng buộc theo tỉnh, bảng ánh xạ cũ 13K mục; MIT. Chỉ nêu "coverage 79,3%"; không có F1. Không xử lý phường dạng số ("Phường 14"). | https://huggingface.co/qox/vn-address-normalizer |
| open-thienhang-com/viet-address-v2 (HF) | không rõ | PhoBERT tinh chỉnh, 21 thẻ BIO (PROVINCE, DISTRICT, WARD, ROUTE, STREET_NUMBER, POI...). Dữ liệu "mixed sources" không tên, không kích thước. Macro F1 0,766 trên "gmaps gate"; accuracy địa chỉ ghi 0,000 mâu thuẫn "n/a". Độ tin cậy thấp. | https://huggingface.co/open-thienhang-com/viet-address-v2 |
| PAP_NER, PhoBERT-CRF | không rõ | NER hành chính (cơ quan, văn bản pháp luật), không phải thành phần địa chỉ. 97,95% micro F1. Chỉ tham chiếu việc PhoBERT-CRF mạnh ở NER tiếng Việt. | https://econpapers.repec.org/RePEc:plo:pone00:0353166 |
| VMLU (ACL 2025) | 2025 | Bộ đánh giá LLM tiếng Việt (Llama-3, Qwen2.5, GPT-4o, SeaLLM, Vistral). Không có NER hay địa chỉ. | https://aclanthology.org/2025.acl-long.563 |

Kết luận 1a: không tìm thấy bộ dữ liệu địa chỉ tiếng Việt công khai có benchmark đáng tin, và không tìm thấy công trình đã công bố đánh giá LLM (GPT-4o, Qwen2.5, SeaLLM, Vistral) cho tách địa chỉ tiếng Việt. Đây vừa là khoảng trống vừa là điểm đóng góp của đồ án, nhưng cũng nghĩa là phải tự đo nếu muốn có số LLM.

### 1b. Hệ quy chiếu thời gian (T1) và gazetteer thời gian

| Công trình | Năm | Nội dung | URL |
|---|---|---|---|
| Historical collaborative geocoding (Cura et al.) | 2017 | Gazetteer đối tượng địa lịch sử; chấm điểm ứng viên bằng khớp chuỗi mờ, khớp thời gian mờ, mức chi tiết, độ chính xác vị trí. Thử trên Paris thế kỷ 19-20. Không có số. | https://arxiv.org/abs/1703.07138 |
| Gazetteer thời gian Châu Âu (năm loại thay đổi: lập mới, sáp nhập, tách, đổi tên, đổi quan hệ cha-con; "change bridge", OWL-Time) | 2024 | Mô hình dữ liệu tương ứng với `s3_v2` của ta (chuyển đổi nguyên tử/phi nguyên tử). | https://www.lre.epita.fr/dload/papers/bernard.24.ekaw.pdf |
| Geocoding lịch sử như toponym resolution (ACL SRW 2024) | 2024 | Đặt bài toán là entity linking tới toponym, dùng cây cấp hành chính để khử nhập nhằng. Chưa đọc được toàn văn (PDF nén). | https://aclanthology.org/2024.acl-srw.33.pdf |
| CHGIS (Harvard) | 2008-2014 | Mỗi lần đổi tên là một thể hiện lịch sử có ngày bắt đầu/kết thúc. Hình mẫu dữ liệu. | https://chgis.fairbank.fas.harvard.edu/work/docs/papers/AAG_GazIntegration_Revised_2014.pdf |
| Digital gazetteers: review and prospects | 2025 | Tổng quan; đề xuất "time-enable" GeoNames bằng thuộc tính thời gian và cây hành chính. | https://arxiv.org/abs/2507.08553 |
| Chuyển đổi địa chỉ Hàn Quốc (địa chỉ lô đất sang địa chỉ tên đường, dùng đồng thời) | 2011-2014 | Hai hệ cùng tồn tại ("dual address system"); chuyển 1-1 không bảo đảm vì địa chỉ cũ chưa được gán hết sang hệ mới. Giống ca "Lai" và T2 không đầy đủ của ta. Không có thuật toán chi tiết. | https://isprs-archives.copernicus.org/articles/XLII-4-W9/321/2018/isprs-archives-XLII-4-W9-321-2018.pdf ; https://en.wikipedia.org/wiki/Addresses_in_South_Korea |

Không tìm thấy công trình về chuẩn hoá địa chỉ sau cải cách Pháp 2015 (régions) hay Indonesia, và không tìm thấy công trình phân loại "địa chỉ thuộc hệ cũ/mới/lai" như một bài toán phân loại. Nghĩa là T1 như đề bài có vẻ mới, nhưng "chưa tìm thấy" không bằng "không tồn tại". Chưa kiểm được qua tìm tiếng Pháp/Indonesia chuyên sâu.

### 1c. Đối sánh địa chỉ (T3)

| Công trình | Năm | Nội dung | URL |
|---|---|---|---|
| Improving Address Matching using Siamese Transformer Networks (Duarte, Oliveira) | 2023 | Bi-encoder siamese + bước xếp hạng; địa chỉ Bồ Đào Nha; hơn 95% accuracy mức cửa nhà; suy luận nhanh gấp 4,5 lần BM25 trên GPU. Không nêu tên/kích thước tập. | https://arxiv.org/abs/2307.02300 |
| GeoRoBERTa (DARLI-AP) | 2023 | RoBERTa cho khớp ngữ nghĩa địa chỉ, tăng cường tri thức địa lý, địa chỉ vùng nói tiếng Pháp. | https://ceurspt.wikidata.dbis.rwth-aachen.de/Vol-3379/DARLI-AP_2023_1.cermine |
| Methods for Matching English Language Addresses | 2024 | Dùng kiến trúc đáp-hội-thoại cho khớp địa chỉ, so nhiều phương pháp. | https://arxiv.org/abs/2403.12092 |
| Geo-Encoder / MGEO (khớp và xếp hạng địa lý tiếng Trung) | 2023 | Bi-encoder chunk-argument; MGEO làm cả căn chỉnh thực thể địa lý và gán thẻ yếu tố địa chỉ. | https://arxiv.org/abs/2309.01606 |
| Entity resolution siamese có blocking (Li et al.) | 2021 | Mô-đun blocking lọc cặp khác xa trước khi so khớp chi tiết. Không riêng địa chỉ. | https://ojs.aaai.org/index.php/AAAI/article/view/17562/17369 |
| TriBERTa | 2024 | Triplet loss cho biểu diễn thực thể; gợi ý dùng cho blocking. | https://arxiv.org/abs/2411.10629 |
| Machop | 2022 | Siamese cho entity matching tổng quát; biểu diễn tính trước được, nhưng có báo cáo cho rằng kém kiến trúc ghép chuỗi. | https://arxiv.org/abs/2206.04853 |

Không tìm thấy bộ dữ liệu khớp địa chỉ công khai đi kèm cặp theo thời gian, cũng không tìm thấy công trình tích hợp gazetteer thời gian vào address matching bằng mô hình học (phần "geocoding lịch sử" ở 1b gần nhất, nhưng dùng khoảng cách thời gian chứ không dùng chuỗi cải cách).

### 1d. Chất lượng nhãn và gán nhãn một người

| Công trình | Năm | Nội dung | URL |
|---|---|---|---|
| Confident Learning (Northcutt, Jiang) | 2019/2021 | Ước lượng phân bố chung giữa nhãn cho và nhãn thật theo giả định nhiễu phụ thuộc lớp; thiết kế cho phân loại, NER phải thích nghi. | https://arxiv.org/abs/1911.00068 |
| Noisy-Labeled NER with Confidence Estimation (Liu et al.) | 2021 | Điểm tin cậy từng token từ động học huấn luyện, loại nhãn tin cậy thấp khỏi CRF; có mã. | https://aclanthology.org/2021.naacl-main.269 |
| Span-aware denoising cho NER (Findings NAACL) | 2024 | Phương pháp chung bỏ sót lỗi biên span; đề xuất bộ phân biệt dùng prompt cho lỗi span và lỗi nhãn. | https://aclanthology.org/2024.findings-naacl.14.pdf |
| Are LLMs Better than Reported? (Nahum et al.) | 2024-25 | Ensemble LLM làm giám khảo phát hiện nhãn sai; sửa nhãn nâng điểm báo cáo; một phần "lỗi LLM" thực ra là lỗi nhãn. Miền tóm tắt văn bản, không phải NER. | https://arxiv.org/abs/2410.18889 |
| Can LLMs Replace Manual Annotation of SE Artifacts? (Ahmed et al.) | 2024-25 | 6 LLM, 10 tác vụ; đồng thuận mô hình-mô hình dự báo được tác vụ có hợp LLM không; độ tin cậy mô hình chọn mẫu có thể thay người. Miền kỹ nghệ phần mềm. | https://arxiv.org/abs/2408.05534 |
| LLMs in the Loop: active learning cho ngôn ngữ ít tài nguyên | 2024 | Dùng nhãn LLM; kết quả không ổn định giữa các lần chạy; Llama 2 70B kém nhất quán. | https://arxiv.org/abs/2404.02261 |
| Bài Label Studio "LLM as second annotator" | không rõ | Bài thực hành, không phải nghiên cứu; nêu mất thông tin từ phân tích bất đồng giữa hai người. | https://labelstud.io/blog/how-yext-built-an-ai-in-the-loop-benchmark-with-label-studio-enterprise |
| COMEDI 2025: cải thiện hướng dẫn gán nhãn bằng LLM | 2025 | IAA trên WNUT-17 từ 0,593 lên 0,84 nhờ chỉnh guideline. | https://aclanthology.org/2025.comedi-1.13.pdf |

## 2. Đối chiếu với kết quả nội bộ

- T0 đã sát trần (0,984). Hai mô hình chênh 0,001 nằm trong độ lệch chuẩn. Cải thiện T0 chỉ có ý nghĩa nếu đổi cách đánh giá (nhiều seed, CI cụm, thêm tập khó) chứ không phải thêm mô hình. Test 64 mẫu quá nhỏ để thấy chênh 0,005.
- Tiền lệ Thổ Nhĩ Kỳ và Trung Quốc cho thấy hướng ổn định nhất là encoder đơn ngữ + ràng buộc từ cây hành chính (CHTopoNER + FSM, qox beam ràng buộc tỉnh). Điều này đã khớp với DYN (mask T0/T1) nhưng DYN chưa chứng minh ưu thế.
- T1 Lai F1 = 0 vì nhãn Lai của dữ liệu sinh trùng nguyên văn địa chỉ cũ hợp lệ: đây là lỗi định nghĩa nhãn, không phải lỗi mô hình. Không bài báo nào giải quyết; hướng gần nhất là "nhiễu nhãn phụ thuộc lớp" (Confident Learning) và hệ hai địa chỉ của Hàn Quốc.

## 3. Phương án cải thiện

### P1 (T0): Đo LLM zero/few-shot làm mốc so sánh, có ràng buộc đầu ra

- Cơ chế: GPT-4o/Qwen2.5/Vistral/SeaLLM nhận chuỗi địa chỉ, xuất JSON 11 nhãn kèm offset; kiểm tra offset bằng `span_trace.py`; abstain khi không khớp. Chạy few-shot k=5-10 lấy từ train, không từ test.
- Dữ liệu: chỉ text của dev/test hiện có, không dữ liệu mới.
- Chi phí: thấp-vừa (64 test × vài prompt); API tính tiền hoặc chạy model cục bộ GPU. Cần quyết định API hay local.
- Rủi ro: rò rỉ test vào prompt; LLM bất ổn giữa lần chạy (cần chạy lặp 3 lần); số liệu LLM trên một test 64 mẫu chỉ là chỉ báo. Đây chỉ là mốc so sánh, không kỳ vọng vượt 0,984.
- Cần cài/tải: có (SDK API hoặc tải model, cả hai cần xin phép). Cũng là mốc để trả lời "LLM có thay được PhoBERT-CRF không" mà đề cương có thể bị hỏi.

### P2 (T1): Sửa định nghĩa nhãn Lai và đo bằng tập con phân biệt được

- Cơ chế: tách mẫu Lai thành hai nhóm: (a) Lai mà cặp (đơn vị) cũ-mới trộn cho kết quả khác mọi địa chỉ cũ hợp lệ, (b) Lai trùng nguyên văn địa chỉ cũ hợp lệ (không phân biệt được bằng văn bản; về nguyên tắc là `AMBIGUOUS`). Báo F1 Lai chỉ trên (a); (b) báo như "không xác định được". Có thể dùng đầu ra abstain đã có (báo cáo 40) và Confident Learning để quét nhãn nghi sai trong tập sinh.
- Dữ liệu: dữ liệu sinh sẵn, gazetteer `s3_v2`; không thêm dữ liệu.
- Chi phí: thấp, chủ yếu phân tích và tài liệu. Confident Learning cần thư viện `cleanlab` (xin phép) hoặc tự hiện thực phiên bản đếm đơn giản bằng numpy.
- Rủi ro: đổi cách chấm sau khi thấy kết quả là "mở lại nhãn"; phải khai báo trước (`DECLARED_BEFORE_SCORING`) và ghi là phân tích thứ cấp, không thay số chính thức. Với lớp hiếm nên báo CI bootstrap theo cụm và số mẫu thật của từng lớp.
- Cần cài/tải: không cho phương án tự hiện thực; có nếu dùng cleanlab.

### P3 (T3): Khung đối sánh có gazetteer, không học

- Cơ chế: chuẩn hoá hai địa chỉ về cùng hệ qua `t2_lookup`, rồi so khớp trên khoá hành chính chuẩn; blocking theo tỉnh đích rồi so khớp mờ trên số nhà, đường (mô hình kiểu Duarte & Oliveira là nâng cấp tuỳ chọn, bi-encoder + xếp hạng). Điểm số kết hợp: khớp chuỗi mờ, khớp hành chính qua đồ thị cạnh, và hình phạt khi cạnh thuộc A/M (nhiều đích) giống cách chấm ứng viên của Cura et al.
- Dữ liệu: cặp sinh từ tập 07 và `hybrid_address`; cặp dương = cùng địa chỉ nhưng hai thời điểm; cặp âm cứng = cùng tên phường khác huyện. Chưa có nhãn người cho T3.
- Chi phí: vừa; bản không học rẻ, bản bi-encoder cần PhoBERT (đã có) và huấn luyện contrastive trên CPU rất chậm.
- Rủi ro: tập cặp sinh dễ tự khẳng định (vòng luẩn quẩn nếu cặp dương sinh từ chính bảng tra); cần tập đánh giá độc lập; không có nguồn công khai đối chứng. Cần ghi rõ phần chưa có ground truth.
- Cần cài/tải: không cho bản luật; bi-encoder cần thư viện huấn luyện (sentence-transformers hoặc tự viết bằng torch đã có trong runtime neural).

### P4 (nhãn): Ước chất lượng khi một người gán

- Cơ chế: (1) lượng hoá ổn định intra-annotator theo từng nhãn (đã có 0,835) và chỉ ra nhãn nào kém; (2) dùng mô hình đã huấn luyện (PhoBERT-CRF) làm bộ rà soát: danh sách mẫu bất đồng giữa nhãn người và dự đoán mô hình, người xét lại có kiểm chứng ("adjudication một chiều") và báo tỉ lệ bất đồng thật sự là lỗi nhãn; (3) có thể thêm một LLM làm bộ rà soát độc lập, chỉ báo cáo "đồng thuận với LLM" không gọi là IAA; (4) thuê hoặc nhờ người thứ hai gán lại 10-15% (khoảng 50-80 mẫu của track 516) để có Kappa/F1 người-người thật.
- Dữ liệu: track 516 và pool đã có.
- Chi phí: (1)(2) thấp; (3) thấp-vừa; (4) cần nhân lực, quan trọng nhất.
- Rủi ro: mô hình và người cùng thiên lệch (mô hình học từ chính nhãn người nên đồng thuận cao giả); LLM bất ổn giữa lần chạy và có thể thiên lệch về mẫu quen, nên không thay người thứ hai (Ahmed et al. chỉ chứng minh cho tác vụ cụ thể của họ, không cho NER địa chỉ). Chỉ báo cáo IAA khi có người thứ hai.
- Cần cài/tải: không cho (1)(2)(4); có cho (3).

Thứ tự đề xuất theo giá trị trên chi phí: P4 (4), rồi P2, rồi P1, cuối cùng P3.

## 4. Chưa kiểm được

- Toàn bộ số liệu bảng 1 đều lấy từ trang tóm tắt hoặc model card; chưa đọc toàn văn bài nào. Nhiều dòng ghi "không có số" vì trang tóm tắt không có, không có nghĩa bài không có.
- Chưa có số F1 cho: Deepparse zero-shot theo nước, GPT-3 của Yin et al., BERT Thổ Nhĩ Kỳ, Tarannum et al. Cần tải PDF để lấy.
- Chưa kiểm tra libpostal trên địa chỉ VN thật; việc README không nhắc Việt Nam không chứng minh libpostal không hỗ trợ.
- Không tìm thấy dữ liệu công khai nào về địa chỉ VN có nhãn span (mọi bộ ứng viên chưa rõ nguồn). Chưa rà HuggingFace datasets, Kaggle, GitHub theo từ khoá tiếng Việt; chỉ rà model hub qua tìm kiếm web.
- Chưa tìm nguồn riêng cho Pháp 2015, Indonesia, Trung Quốc về chuyển đổi địa chỉ qua cải cách; kết luận "không có" chỉ từ một lượt tìm.
- Bài ACL SRW 2024 (srw.33) PDF nén không đọc được; chỉ biết từ kết quả tìm kiếm rằng nó coi geocoding lịch sử là entity linking.
- Chưa có số đo LLM tiếng Việt cho NER/địa chỉ; VMLU không đo tác vụ này.
- Giấy phép: Deepparse LGPL-3.0, qox MIT, vnaddress MIT, viet-address-v2 apache-2.0 (theo trang, chưa kiểm). Nếu dùng làm cơ sở cần xác minh lại trước khi đưa vào đồ án.
