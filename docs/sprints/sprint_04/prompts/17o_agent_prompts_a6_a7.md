# Prompt A6 và A7 (Sonnet 5.5 high)

Mỗi gói một phiên riêng: Khối chung của [07](07_agent_prompts_group1.md) + đúng một khối dưới đây. Hai gói chạy song song trong cùng thư mục, sở hữu file tách biệt. Phiên điều phối review trực tiếp (yêu cầu của chủ dự án ngày 03/11/2026). **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 788 test, 780 PASS / 8 SKIP / 0 FAIL, 03/11/2026). Chủ dự án yêu cầu: báo rõ kết quả có cải thiện hay không; nếu không thì phân tích vì sao. Kết quả âm được chấp nhận ([24](../24_owner_decisions_20261015.md) quyết định 2).

Quy tắc chung cho cả hai gói:
- Không chọn gì trên test Sprint 3; số trên test ghi `POST_HOC_SECONDARY`.
- Luật, biến thể, tiêu chí cải thiện và cách chọn phải ghi vào `run_manifest.json` (trạng thái `DECLARED_BEFORE_SCORING`) **trước** khi chấm tập báo cáo. Đổi sau đó thì tăng version run, **giữ** bản cũ, ghi lý do. Không xoá run.
- Không sửa mã hay run cũ của gói khác (`t1_pipeline.py`, `t1_context.py`, `t2_lookup.py`, `t2_reverse.py`, `t2_scorer.py`, `stats.py`, mọi thư mục run đã có). Chỉ import.
- Không tạo nhãn mới, không sửa gold, Data 06, Data 07, gazetteer, edges.csv.
- `data/processed` không chứa chuỗi địa chỉ ngoài những gì Data 07 đã công khai; test chỉ dùng chuỗi bịa.

---

## A6. T1-PIPE từ chối khi tên trùng giữa hai hệ

Số do điều phối kiểm ngày 03/11/2026 (tự đo lại):
- `src/evaluation/t1_pipeline.py`: `pipe_predict` tra từng span hành chính bằng `_resolve` của HEUR-JW. Span có ứng viên ở cả hai hệ nhận `UNKNOWN_SPAN_SYSTEM`. `combine_systems`: cu + moi → `Lai`; đúng một hệ → hệ đó; không có → `khong_ro` (abstain).
- Báo cáo [31](../31_t1_context_results.md): A1 thêm `R_HOMONYM` (ưu tiên đọc `Lai` khi chuỗi đọc được theo cả hai hệ) và làm hại 11/11 mẫu `cu` có tên phường trùng trên test (0,922 → 0,750). Lý do: cùng dạng văn bản "phường trùng tên + quận cũ + tỉnh" mang nhãn `cu` ở test và nhãn `Lai` ở data06 (nhãn theo cách sinh). Hiện T1-PIPE trả `cu` cho dạng này: đúng ở test (11/11), sai ở data06 (nhóm "C và D": 3/355 đúng) và synth_eval (C và D: 10/520).
- Tập: `t1_synth_dev` 273 (cu 8 / moi 29 / `Lai` 236), `t1_synth_eval` 2.195, `t1_data06_heldout` 580 (`t1_sets_20261015_v1`); dev Sprint 3 có 60 mẫu (`Lai` 8, `cu` 31, `moi` 15, null 6); test Sprint 3 64 mẫu eligible. Thẻ tình huống A–D ở `src/evaluation/t1_situations.py`. Run A1: `data/processed/evaluation/sprint04/t1_context_20261021_v1/`, script 85.

```text
NHIỆM VỤ: thêm vào T1-PIPE cơ chế TỪ CHỐI CÓ CẢNH BÁO khi kết luận hệ chỉ dựa trên cách đọc một tên trùng giữa hai hệ, thay vì đoán (đúng tinh thần quyết định 13 của tài liệu 24: mơ hồ thì báo, không đoán). Mục tiêu đo: giảm lỗi im lặng và tăng độ chính xác khi trả lời; giá phải trả là độ phủ.

File bạn sở hữu: src/evaluation/t1_abstain.py, scripts/90_run_t1_abstain.py, tests/test_t1_abstain.py, data/processed/evaluation/sprint04/t1_abstain_20261103_v1/, docs/sprints/sprint_04/40_t1_abstain_results.md.

Yêu cầu:
1. Tái lập trước: T1-PIPE trên span HEUR-JW và CRF-INDEP (file span đã có của WP2/A1) phải trùng số của báo cáo 10 và 31 trên synth_eval, data06 và test. Lệch thì dừng.
2. Biến thể (khai báo trước, tối đa 3). Mỗi biến thể chỉ thêm điều kiện từ chối, không đổi cách đọc hệ:
   - ABS-WARD: từ chối khi span PhuongXa có ứng viên ở cả hai hệ và kết luận cuối dựa trên các span còn lại.
   - ABS-ANY: từ chối khi BẤT KỲ span hành chính nào trùng giữa hai hệ.
   - Một biến thể thứ ba bạn đề xuất có lý do miền (ví dụ chỉ từ chối khi tên trùng là phường và có quận cũ đi kèm). Ghi lý do trước khi chạy.
   Đầu ra từ chối là `khong_ro`, kèm mã lý do (ví dụ HOMONYM_WARD) trong predictions.jsonl.
3. Chọn trên dev (t1_synth_dev và dev Sprint 3 60 mẫu, span HEUR-JW vì CRF không có span dev). Luật chọn khai báo trước, ví dụ: chỉ nhận biến thể làm số lỗi im lặng không tăng ở mọi lớp; trong đó chọn biến thể có độ chính xác khi trả lời cao nhất, hòa thì độ phủ cao hơn. Ghi rõ giới hạn: dev có 8 cu tổng hợp, gần như không có cu tên trùng.
4. Báo cáo trên synth_eval, data06 (tập chính, không dùng để chọn) và test Sprint 3 (POST_HOC_SECONDARY), cho span HEUR-JW, CRF-INDEP, và ORACLE (cận trên, tách bảng). Với mỗi hệ: accuracy, độ phủ, độ chính xác khi trả lời, lỗi im lặng (trả lời sai), recall và precision từng lớp, macro-F1; CI bootstrap theo cụm như A1; so ghép cặp với T1-PIPE (Δ lỗi im lặng, Δ độ chính xác khi trả lời, Δ accuracy). Theo thẻ tình huống A–D như bảng 5 của báo cáo 31.
5. TIÊU CHÍ CẢI THIỆN (khai báo trước): "cải thiện" nếu trên synth_eval và data06 số lỗi im lặng giảm có CI theo cụm không chứa 0, đồng thời độ chính xác khi trả lời không giảm trên test. Accuracy toàn phần CÓ THỂ giảm vì từ chối tính là không đúng; phải báo rõ điều này, không giấu.
6. PHÂN TÍCH nếu không cải thiện: lỗi còn lại thuộc loại nào (tên trùng ở cấp nào, span tách sai, tỉnh/quận thiếu); bao nhiêu lỗi do span của mô hình (so với ORACLE); bao nhiêu mẫu bị từ chối oan (trả lời đúng trước đó); vì sao. Dùng số đếm theo mẫu, không suy diễn.
7. Báo cáo 40: tiêu đề nêu kết luận đo được; bảng trước/sau; mục "Có cải thiện không" trả lời thẳng; giới hạn; lệnh tái lập; số test.

XONG KHI: có số hoặc lý do dừng; test PASS; bộ test cũ không đổi. Không commit, không push.
```

---

## A7. T2 mới→cũ: chọn trên phần cụm, điểm liên tục, dải số nhà

Số do điều phối kiểm ngày 03/11/2026 (tự đo lại):
- Báo cáo [33](../33_t2_reverse_results.md), run `t2_reverse_20261021_v2`, mã `src/evaluation/t2_reverse.py`, `scripts/86_run_t2_reverse.py`. Bộ lọc chính L2 (8.706 dòng chỉ mục). ABSTAIN: độ phủ 0,433 (260/600), đúng 236, lỗi im lặng 24; STRONG: 0,240, 14 lỗi; HN-ABSTAIN (chẵn/lẻ gần nhất): 0,573, 59 lỗi; MAIN: 264 lỗi ở độ phủ 1. Mốc ngẫu nhiên của STREET-REV-MAIN ở độ phủ 0,433 ≈ 114 lỗi.
- 24 lỗi của ABSTAIN: 16 "Hợp nhất toàn bộ", 6 "Tách — một phần", 2 "Tách — nhập chủ yếu"; 14/24 thuộc phường mới `00004`; 8/24 có hỗ trợ đúng 1 dòng; tập trung ở trục dài (Lý Thái Tổ 5, Hoàng Diệu 5, Lê Hồng Phong 4, Trần Hưng Đạo 2).
- Data 07: 600 dòng, 23 mã phường mới; `00004` 328/356 dòng M. ABSTAIN chỉ có câu trả lời ở 14/23 cụm.
- Hai bẫy đã biết: (a) chọn ngưỡng trên toàn Data 07 rồi báo trên chính nó là chọn trên tập báo cáo; (b) đề xuất "trục liên ranh giới" của research R6 có lỗi logic: 16 lỗi đó có độ thuần 1 trong phạm vi ứng viên, nên quét cùng snapshot trong phạm vi ứng viên không bắt được. Không làm theo R6 nguyên văn.

```text
NHIỆM VỤ: cải thiện T2 mới→cũ trên Data 07 theo ba hướng, với quy trình chọn không dùng tập báo cáo:
(1) điểm tin cậy liên tục thay bộ ba từ điển, báo đường risk–coverage và AURC;
(2) kiểm DẢI SỐ NHÀ: với đường đi qua nhiều phường cũ ứng viên, dùng khoảng [min, max] số nhà cùng chẵn/lẻ của từng phường cũ trên đường đó trong chỉ mục; trả lời khi số nhà truy vấn nằm trong đúng một khoảng (có biên độ khai báo trước), còn lại từ chối;
(3) từ chối theo biên độ giữa ứng viên thứ nhất và thứ hai (margin), thay cho chỉ dùng độ thuần.

File bạn sở hữu: src/evaluation/t2_reverse_v2.py, scripts/91_run_t2_reverse_v2.py, tests/test_t2_reverse_v2.py, data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1/, docs/sprints/sprint_04/41_t2_reverse_v2_results.md.

Yêu cầu:
1. Tái lập trước: dựng lại STRICT, DEFAULT-MAIN, STREET-REV-MAIN, ABSTAIN, STRONG, HN-ABSTAIN trên L2 bằng hàm của t2_reverse.py; phải trùng số báo cáo 33 (đúng, độ phủ, lỗi im lặng). Lệch thì dừng.
2. CHỌN KHÔNG RÒ RỈ: chia 23 cụm MaPhuongXaMoi thành K fold theo cụm (khai báo K và seed trước; `00004` là một cụm nên luôn nằm trọn một fold). Mọi ngưỡng (độ tin, biên độ dải số nhà, margin) chọn trên các fold còn lại, áp lên fold giữ lại; báo số gộp ngoài fold (out-of-fold). Hàm mục tiêu chọn khai báo trước, ví dụ: tối thiểu lỗi im lặng với ràng buộc độ phủ ≥ 0,40 trên phần chọn. Ngoài ra báo bảng "không chọn" cho các điểm vận hành cố định chọn trước theo lý do miền (không tinh chỉnh).
3. Hệ báo cáo: ABSTAIN (mốc), RANGE (dải số nhà), MARGIN, RANGE+MARGIN, SCORE-OOF (điểm liên tục với ngưỡng chọn ngoài fold). Mỗi hệ: độ phủ, đúng, độ chính xác khi trả lời [CI cụm], lỗi im lặng [CI], so ghép cặp với ABSTAIN (Δ lỗi im lặng, Δ độ phủ) với CI cụm (k = 23) và McNemar chỉ tham khảo. Đường risk–coverage và AURC cho điểm liên tục, kèm mốc ngẫu nhiên của STREET-REV-MAIN như báo cáo 33. Phân tầng: B/M, "Hợp nhất toàn bộ" / "nhập chủ yếu" / "một phần", ba bộ lọc L1/L2/L3.
4. TIÊU CHÍ CẢI THIỆN (khai báo trước): "cải thiện" nếu, trên số ngoài fold, có hệ đạt (a) ít lỗi im lặng hơn ABSTAIN ở độ phủ không thấp hơn 0,433, hoặc (b) độ phủ cao hơn ABSTAIN với số lỗi im lặng không nhiều hơn 24; và CI cụm của Δ lỗi im lặng hoặc Δ độ phủ không chứa 0. Báo cả khi chỉ cải thiện về điểm nhưng CI chứa 0 (ghi "không phân biệt được").
5. PHÂN TÍCH nếu không cải thiện: với từng lỗi im lặng còn lại, ghi ID_Node, cụm, dạng sáp nhập, số dòng chỉ mục của đáp án và của gold trên cùng đường, dải số nhà của từng ứng viên, khoảng cách số nhà; phân nhóm nguyên nhân (chỉ mục chỉ thấy một đoạn đường; ranh giới cắt ngang đường; số nhà không có trong chỉ mục; nhãn OSM của gold khác các nhà lân cận). Đếm, không suy diễn; ghi chỗ nào là suy luận.
6. Không dùng đa giác P1 (gói A10 riêng). Không dùng test Sprint 3 (gói này không chạm T0/T1).
7. Báo cáo 41: tiêu đề nêu kết luận đo được; mục "Có cải thiện không" trả lời thẳng; bảng; đường risk–coverage dạng bảng; giới hạn (một cụm chiếm phần lớn, rò rỉ hàng xóm, Data 07 vòng lặp); lệnh tái lập; số test.

XONG KHI: có số hoặc lý do dừng; test PASS; bộ test cũ không đổi. Không commit, không push.
```
