# 34. Tổng hợp Sprint 4 (Nhóm 1, 2, 3) để làm slide báo cáo

**Ngày tổng hợp:** 02/11/2026. **Nhánh:** `sprint4_group1`. **Nguồn:** các báo cáo 09–14, 19–33 và review trong `docs/sprints/sprint_04/reviews/`. Không có thí nghiệm mới trong tài liệu này; mọi số đọc từ báo cáo đã commit, nguồn ghi ở từng mục. Tài liệu không chứa địa chỉ thật từ TB729/TB243.

**Cách đọc số.** Test Sprint 3 (100 mẫu / 446 span) đã bị quan sát từ Sprint 3, nên mọi số trên test là **hậu nghiệm**. Tập tổng hợp là **stress track**. Hàng `LOCAL_CPU_RETRAINED` là checkpoint huấn luyện lại trên CPU, không trộn với hàng Kaggle. Kết quả âm được giữ nguyên.

---

## 0. Bức tranh một trang

**Đề tài:** chuẩn hóa, phân tích và phân giải địa chỉ tiếng Việt qua cải cách hành chính 2025 (bỏ cấp huyện, sáp nhập tỉnh và xã từ 01/07/2025).

**Bốn bài toán:** T0 tách span 11 nhãn; T1 phân loại hệ quy chiếu `cu` / `moi` / `Lai`; T2 ánh xạ đơn vị hành chính hai chiều; T3 đối sánh hai địa chỉ qua thời gian (ĐACN chỉ đặc tả, ĐATN hiện thực).

**Sprint 4 làm ba nhóm việc:**

| Nhóm | Mục tiêu | Kết quả chính |
|---|---|---|
| 1. Khoa học | Lấp khoảng trống giả thuyết, đo độ tin cậy | Lần đầu có số T2; 7/9 giả thuyết và thí nghiệm đã kiểm (H1, E4 chưa kiểm được); mô hình đề xuất kém baseline luật ở T1 |
| 2. Dữ liệu | Track địa chỉ cơ quan thật, kiểm độ ổn định của người gán | Tập 562 mẫu từ hai văn bản hành chính, pilot 19 mẫu, guideline S4, vòng 1 gán lặp xong; track và vòng 2 đang chờ gán |
| 3. Đóng sản phẩm | Đặc tả T3, demo, chương báo cáo | Đặc tả T3, demo CLI, chương kết quả 22 trang có kiểm số tự động |
| Cải thiện (thêm) | Dùng lại dữ liệu có sẵn để cải thiện kết quả cũ | A1 âm, A2 dương một phần, A3 củng cố H3 |

**Ba thông điệp nên nhấn khi bảo vệ:**
1. Bất đối xứng T2 là **cấu trúc của cải cách**, không phải độ khó của mô hình: cũ→mới 0,965 nhưng mới→cũ 0,077.
2. Với T1, **tri thức có cấu trúc (gazetteer) thắng mô hình học**: T1-PIPE 0,969 so với mô hình đề xuất 0,719.
3. **Trung thực về giới hạn**: cải thiện trên dữ liệu tổng hợp cùng bộ sinh có thể là ảo (A1 là bằng chứng cụ thể).

---

## 1. Nhóm 1 — Lấp khoảng trống khoa học (WP0–WP6)

Nguồn: [14_group1_summary.md](14_group1_summary.md), [08](08_amendment_a2_group1_scope.md), [09](09_t2_baseline_results.md), [10](10_t1_h5_results.md), [11](11_reliability_results.md), [12](12_cpu_hypothesis_results.md), [13](13_constraint_ablation_and_h1.md).

### 1.1 Các gói việc

| Gói | Nội dung | Đầu ra |
|---|---|---|
| WP0 | Nền dùng chung, Amendment A2 | `leak_guard` (loại trùng train/dev/test, khóa nhóm hành chính), `stats` (bootstrap mẫu/cụm, ghép cặp, hoán vị, McNemar) |
| WP1 | T2 baseline hai chiều, E2, E3 | Tra bảng STRICT/DEFAULT/SINGLE-VERSION/STREET, đo lỗi im lặng |
| WP2 | T1 và H5 | T1-PIPE, T1-FEAT, tập T1 tổng hợp tách nhóm, thẻ tình huống A–D |
| WP3a | Độ tin cậy trên prediction đã freeze | CI T0/T1, so ghép cặp |
| WP3b | Đa seed trên CPU cục bộ | Ba seed 42/1337/2025 cho PhoBERT-CRF và DYN |
| WP4 | H2, H3, H4, E1 trên CRF và HEUR-JW | Nhiễu đầu vào có ánh xạ offset khả nghịch |
| WP5 | Ablation ràng buộc giải mã, H1 | Giải mã lại emission đã lưu, không cần suy luận mới |
| WP6 | Tổng hợp | Báo cáo 14: 191 hash và 54 số tiêu đề đối chiếu, 0 lệch |

### 1.2 Bảng giả thuyết (trạng thái theo báo cáo đã review)

| Mã | Phân công | Trạng thái | Bằng chứng chính |
|---|---|---|---|
| H1 | ĐATN | **NOT_TESTABLE** | Chưa có type/gazetteer adapter; dư địa ràng buộc 0/25 mẫu gold-new |
| H2 | ĐACN | **PARTLY_SUPPORTED** | Thiếu trường làm tụt F1 `gt` 0,948 → 0,641 (giảm 32,4%; theo `surface` chỉ 6,8%); thêm dữ liệu thiếu trường không hơn thêm dữ liệu đầy đủ (Δ −0,001 [−0,013; 0,011]) |
| H3 | ĐACN | **SUPPORTED** | CRF-INDEP 0,933 → 0,217 khi đảo thứ tự; Tầng 2 neural xem mục 4.3 |
| H4 | ĐATN | **INCONCLUSIVE** | Chỉ 2/5 hệ có CI loại 0; nhóm mốc support 0 |
| H5 | ĐACN | **NOT_SUPPORTED** | T1 DYN 0,719 so với HEUR-JW 0,922 (Δ −0,203 [−0,389; −0,058]); `Lai` recall data06 0,048 |
| E1 | ĐACN | **PARTLY_SUPPORTED** | Bỏ phẩy: CRF Δ −0,317, HEUR-JW Δ −0,134; huấn luyện cùng điều kiện còn Δ −0,058 |
| E2 | ĐATN | **INCONCLUSIVE** | T2-STREET 0,993 so với 0,965, nhưng mỗi đơn vị cũ của Data 07 chỉ có một đích |
| E3 | ĐACN | **SUPPORTED** | Δ hai chiều 0,888 [0,776; 0,930], 23 cụm |
| E4 | — | **NOT_RUN** | VQA đang HOLD; chủ dự án quyết `NOT_RUN` |

### 1.3 T0 (test Sprint 3, 100 mẫu / 446 span)

| Hệ | F1 [CI 95%] | Exact-match toàn địa chỉ |
|---|---|---|
| HEUR-JW | 0,9112 [0,8773; 0,9415] | 0,63 |
| CRF-INDEP | 0,9076 [0,8675; 0,9436] | 0,77 |
| PHOBERT-CRF | 0,9843 [0,9720; 0,9936] | 0,93 |
| PROPOSED-DYN | 0,9821 [0,9691; 0,9933] | 0,92 |
| PROPOSED-NO-CONSTRAINT | 0,9843 [0,9724; 0,9935] | 0,93 |

Ba seed cục bộ (`LOCAL_CPU_RETRAINED`): PHOBERT-CRF 0,9787 ± 0,0030; PROPOSED-DYN 0,9783 ± 0,0111.

**Kết luận:** neural hơn hai baseline (CI ghép cặp loại 0). Mô hình đề xuất và PhoBERT-CRF **không phân biệt được** (Δ +0,0022 [−0,0091; +0,0137]; không phải "tương đương"). Hiệu đổi dấu theo seed.

### 1.4 T1 (test: 64 eligible, `Lai` support 5, LOW_SUPPORT)

| Hệ | Accuracy [CI cụm] | Macro-F1 | `Lai` recall |
|---|---|---|---|
| HEUR-JW | 0,922 [0,837; 0,979] | 0,925 | 1,000 |
| DYN gốc (Kaggle) | 0,719 [0,542; 0,846] | 0,563 | 0,000 |
| T1-PIPE-CRF | 0,938 [0,841; 0,988] | 0,985 | 1,000 |
| T1-PIPE-PCRF | 0,969 [0,906; 1,000] | 0,982 | 1,000 |
| T1-PIPE-DYN | 0,969 [0,906; 1,000] | 0,982 | 1,000 |
| T1-FEAT | 0,703 [0,477; 0,846] | 0,664 | 1,000 |

Stress track: HEUR-JW synth_eval 0,498, data06 `Lai` recall 0,295; T1-FEAT 0,892 và 0,548. Điểm yếu nằm ở tên phường trùng giữa hai hệ: nhóm "C và D" đúng 3/355, "C không D" đúng 168/225.

**Kết luận:** T1 tốt nhất đến từ **ghép span với gazetteer**, không phải đầu phân loại của mô hình đề xuất. Đầu T1 của DYN biến thiên theo seed chủ yếu do tỷ lệ từ chối dưới ngưỡng cố định (argmax 0,880 ± 0,018, có ngưỡng 0,740 ± 0,092).

### 1.5 T2 (Data 07: 600 cặp, B 244, M 356; oracle-segmentation, N2)

| Hệ | Cũ→mới [CI cụm] | Lỗi im lặng | Mới→cũ [CI cụm] | Lỗi im lặng |
|---|---|---|---|---|
| STRICT | 0,407 [0,158; 0,927] | 0 | 0,000 (luôn từ chối) | 0 |
| DEFAULT-MAIN | 0,965 [0,831; 1,000] | 21 | 0,077 [0,040; 0,224] | 554 |
| DEFAULT-FIRST | 0,955 [0,812; 0,997] | 27 | 0,037 [0,013; 0,196] | 578 |
| SINGLE-VERSION | 0,087 [0,016; 0,297] | 8 | 0,087 [0,017; 0,419] | 89 |
| T2-VNADMIN (geocoder tắt) | 0,962 [0,823; 1,000] | 21 | không hỗ trợ | — |

Pipeline span từ mô hình rồi DEFAULT-MAIN (cũ→mới): HEUR-JW 0,950 (phủ 0,988); CRF-INDEP 0,935 (phủ 0,970).

**Phát hiện:**
- 95,3% khóa cũ giải tất định so với 4,1% khóa mới; trung bình 3,20 phường cũ/phường mới.
- Chuẩn hóa tên quan trọng hơn mọi luật chọn: cũ→mới 0,008 (N0) → 0,860 (N1) → 0,965 (N2).
- Mức 0,965 là do cách lấy mẫu Data 07: đúng 335/335 cặp "nhập chủ yếu", sai 21/21 cặp "một phần". Không được đọc là chất lượng chung.
- Đồ thị hành chính: 10.597 cạnh (B 9.432, M 1.030, C 132, A 3), 10.035 khóa cũ, 3.316 khóa mới, 5 chuyển đổi phi nguyên tử (huyện → đặc khu).

### 1.6 Các phát hiện xuyên gói

1. T2 bất đối xứng do cấu trúc.
2. Mô hình đề xuất không hơn PhoBERT-CRF ở T0 và kém baseline luật ở T1.
3. Lớp CRF gần như không được dùng (suy luận): tham số transitions tối đa 0,092 so với khoảng cách emission trung vị 3,29.
4. Ràng buộc giải mã không có dư địa trên dữ liệu sạch: 0/25 mẫu gold-new; kích hoạt 20 mẫu, đổi 1 mẫu và làm hại.
5. H2 phụ thuộc thước đo: `gt` tụt 32,4%, `surface` tụt 6,8%.

### 1.7 Giới hạn của Nhóm 1

Test đã bị quan sát; gold một người gán có AI hỗ trợ, IAA `NOT_MEASURED`; Data 07 chỉ có B và M, 441/600 dòng ở Hà Nội, 23 mã phường mới, tính vòng lặp bảng–benchmark; dữ liệu lai cùng một generator; nhãn `ToaNha/CanHo`, `MocDinhVi`, `HuongDi`, `GhiChu` support 0 trên test; ba seed là ước lượng thô.

---

## 2. Nhóm 2 — Dữ liệu

Nguồn: [15](15_group2_group3_plan.md), [18](18_amendment_a3_schedule_shift.md), [24](24_owner_decisions_20261015.md), [19](19_data_feasibility_g2_6.md), [21](21_tb243_extraction.md), [23](23_unresolved_new_wards.md), [25](25_tb729_transcription.md), [26](26_intra_annotator_scorer.md), [27](27_candidate_pool.md), [28](28_pilot_package_and_howto.md), [29](29_pilot_results.md), [30c](30c_guideline_s4_v3.md).

### 2.1 Quản trị và quyền nguồn

- **Amendment A3 (duyệt 15/10):** dời hạn dữ liệu sang 16/11, hạn cứng 23/11; giữ mọi cổng. Có đính chính sau duyệt: TB729 có địa chỉ cũ.
- **Phạm vi:** đồ án chỉ dùng nội bộ trường. Quyền `local_research` và `annotation` đủ; `cloud_upload`, `redistribution` giữ `PENDING`.
- **G2-1 tự kiểm quyền nguồn:** xong 19/10. TB729 là văn bản hành chính có số hiệu; hai trang web chỉ yêu cầu ghi nguồn khi phát hành lại.
- **Quyết định khác:** kết quả âm được chấp nhận; VQA/E4 `NOT_RUN`; Deepparse có bằng chứng giấy phép MIT từ upstream (issue #327), chưa hiện thực.

### 2.2 Kiểm khả năng có dữ liệu (G2-6, G2-7a): kết quả âm

| Việc | Trạng thái | Số liệu |
|---|---|---|
| E2 | `NEEDS_NEW_SOURCE` | 0 đơn vị có ≥ 2 đích hợp lệ khớp cạnh gazetteer; 15/21 đơn vị thô chưa đánh giá được vì dòng bị loại |
| T2 loại A | `NOT_FEASIBLE` | 3 cạnh, 0 dòng quan sát hợp lệ; cấm dựng từ snapshot |
| T2 loại C | `NEEDS_NEW_SOURCE` | 132 cạnh, 0 dòng quan sát hợp lệ |
| `MocDinhVi`, `HuongDi`, `ToaNha/CanHo`, `Lai` thật | `NEEDS_NEW_SOURCE` | Chưa có nguồn đã duyệt annotation nêu nhãn này |
| `GhiChu` | `RIGHTS_OK_SUPPORT_UNMEASURED` | Có quyền, chưa đo support |

**G2-7a phân loại 298 dòng OSM "tên phường mới không nhận ra":** 115 dòng thiếu alias (9 alias đề xuất, chưa áp dụng), 158 dòng nhãn không phải đơn vị mới, 0 dòng do bảng nguồn thiếu, 25 chưa phân loại. Kết luận E2 vẫn `NEEDS_NEW_SOURCE`.

### 2.3 Nguồn mới và tập ứng viên

| Nguồn | Phương pháp | Kết quả | Kiểm chứng |
|---|---|---|---|
| **TB243** (TP.HCM, Phụ lục II) | Trích text layer, bỏ số điện thoại | 161 đơn vị / 165 dòng; bản PDF chỉ có 162 đơn vị, thiếu 6 xã (chưa đối chiếu bản gốc) | Reviewer tái lập độc lập, 0 số điện thoại trong đầu ra |
| **TB729** (Hà Nội, 126 phường/xã) | Bản scan không có text layer, không có OCR; chép bằng đọc ảnh | 199 dòng, 126/126 đơn vị; 198 dòng có khối "địa chỉ cũ" | Reviewer đọc lại 63 dòng, 63/63 khớp từng ký tự (cận trên tỷ lệ lỗi khoảng 4,8%) |

**G2-4a tập ứng viên:** 562 mẫu = pilot 14 + gán lặp 30 + track 516 + loại trùng nội bộ 2. Site group bảo thủ theo đơn vị hành chính mới; 0 trùng với corpus Sprint 3; đóng băng seed 42.

**Đặc điểm:** chữ "thôn" xuất hiện ở 205/562 mẫu, nên đơn vị dưới cấp xã là vấn đề thực.

### 2.4 Pilot 19 mẫu (20/10, chủ dự án gán, không gợi ý mô hình)

- 14 mẫu TB729 + 5 mẫu QH-KT; mã hiển thị trung tính P01–P19; mẫu `qh06` bị chặn annotation nên không gán.
- **QA:** 0 lỗi toàn vẹn, 19/19 chuyển đổi được; 14 cảnh báo, sửa bằng export v2 (8 mẫu, đúng các chỗ đã liệt kê).
- **Phút/mẫu:** trung vị 1,55, p90 2,07 (gồm đối chiếu ảnh ước lượng); chỉ tính Label Studio trung vị 0,62. Đồng hồ thực 23 phút cho 19 mẫu, nên số gồm đối chiếu ảnh là cận trên.
- **Kịch bản track:** ở 60 phút/ngày làm được khoảng 353–516 mẫu; 3 giờ/ngày đủ cho toàn bộ 516 mẫu trong khoảng 4–7 ngày (ước lượng, chưa gồm phân xử và QA).

### 2.5 Guideline Sprint 4 (khóa 20/10)

| Bản | Nội dung |
|---|---|
| `s4-span-v1` | R1 `address_system` bắt buộc; R2 số không từ chỉ loại gán theo vai trò; R3 dấu chấm cuối ngoài span; R4 không dính khoảng trắng; R5 số nhà `/`, `-` là một span; R6 dưới cấp xã là `Khac`; R7 cùng chuỗi con cùng nhãn |
| `s4-span-v2` | R1 cho phép để trống khi quá mơ hồ, kèm cờ và lý do |
| `s4-span-v3` | R8 thêm ô `khac_type` (`duoi_cap_xa`, `khu_chuc_nang`, `khac`); R9 đặc khu là `PhuongXa` (Luật 72/2025/QH15 Điều 1) |

**Quyết định thiết kế đáng trình bày:** không thêm nhãn thứ 12 cho thôn/ấp, vì thôn không phải đơn vị hành chính và schema 11 nhãn là hợp đồng của đề cương; dùng thuộc tính phụ để vẫn tách được khi phân tích.

### 2.6 Gán lặp đo intra-annotator

- Thay IAA hai người (một người gán): 30 mẫu phân tầng (15 TB729 + 15 TB243), hai vòng cách ít nhất 168 giờ để trí nhớ không làm đẹp chỉ số.
- **Vòng 1:** xong 20/10, export đã đóng băng; 30/30 task, 0 lỗi kỹ thuật. Lỗi nhãn để lại cho phân xử sau vòng 2.
- **Bộ chấm G2-5a:** exact-span P/R/F1, Kappa token, T1; kiểm 168 giờ theo từng mẫu. Reviewer tính tay khớp.
- **Vòng 2:** gói sẵn, được phép từ 27/10; **chưa có export** (02/11). Chỉ số thật hiện vẫn `NOT_MEASURED`.

### 2.7 Track địa chỉ cơ quan

Gói 516 mẫu (366 TB729 + 150 TB243), mã `t001…t516`, guideline v3. Review: đúng mẫu, không rò rỉ. **Chưa có export** (02/11). Chưa phải gold đã phát hành; không gọi là holdout đại diện.

---

## 3. Nhóm 3 — Đóng sản phẩm

### 3.1 Đặc tả T3 ([20](20_t3_specification.md))

- **Đầu vào:** hai chuỗi địa chỉ, có thể kèm mốc thời gian.
- **Đầu ra bốn nhãn:** `SAME_PLACE`, `SAME_CONDITIONAL` (nhất quán nhưng cần giả định, gặp ở M-N), `DIFFERENT_PLACE`, `UNDETERMINED`, kèm mã lý do truy vết được.
- **Khác T2:** T2 ánh xạ một đơn vị; T3 so hai chuỗi và chỉ cần kiểm chồng lấn lãnh thổ, không cần chọn một đích.
- **Dữ liệu đánh giá từ Data 07:** gold cặp dương gồm 182 `SAME_PLACE` (B), 349 `SAME_CONDITIONAL` (M), 69 `UNDETERMINED` (chỉ có đường); cặp âm dựng từ gazetteer.
- **Metric:** không báo một accuracy gộp; tách khớp nhầm, tách nhầm, cam kết quá mức, hạ mức; báo theo tầng.
- Không hiện thực trong ĐACN.

### 3.2 Demo CLI ([22](22_demo_readme.md))

`python -m scripts.77_demo_address "địa chỉ" [--t0 heur|crf] [--default] [--json]`: chuỗi → span T0 → hệ T1 → tình huống A–D → T2.

**Thiết kế từ kết quả đo:** vì 554/600 lỗi im lặng, demo **không chọn im lặng**. Khi mơ hồ trả toàn bộ ứng viên với cờ `AMBIGUOUS`; gợi ý mặc định chỉ hiện khi bật `--default`, kèm nhãn CHƯA XÁC MINH. Chạy CPU, không neural.

### 3.3 Chương kết quả ([docs/report/](../../report/README.md))

LaTeX/XeLaTeX, 22 trang: T2, T1/H5, T0, H2–H4, E1, ablation/H1, A1, A2, A3, phân tích lỗi, evaluation card, giới hạn. 799 số đều có dòng nguồn, kiểm bằng `scripts/79`.

---

## 4. Gói cải thiện kết quả (dữ liệu có sẵn, không cần gán nhãn)

### 4.1 A1 — T1 gỡ tên phường trùng bằng ngữ cảnh: **kết quả âm** ([31](31_t1_context_results.md))

Luật CTX-V3 chọn trên `t1_synth_dev` (273 dòng).

| Tập | T1-PIPE | T1-PIPE-CTX |
|---|---|---|
| data06 `Lai` recall | 0,295 | **0,903** |
| Nhóm "C và D" | 3/355 | **354/355** |
| Test accuracy (span HEUR-JW) | 0,922 | **0,750** (Δ −0,171 [−0,365; −0,028]) |
| Mẫu `cu` có tên trùng trên test | 11/11 đúng | **0/11 đúng** |

**Ý nghĩa:** luật thực chất chỉ ưu tiên đọc là lai khi mơ hồ, hợp với bộ sinh dữ liệu nhưng sai với địa chỉ thật. 11 mẫu bị hại thuộc 4 cụm phường ở Bắc Ninh. Bài học: **cải thiện đo trên dữ liệu cùng bộ sinh có thể là ảo.**

### 4.2 A2 — T2 mới→cũ dùng tên đường và cho phép từ chối: **PARTLY_SUPPORTED** ([33](33_t2_reverse_results.md))

| Hệ | Accuracy | Độ phủ | Đúng khi trả lời | Lỗi im lặng /600 |
|---|---|---|---|---|
| DEFAULT-MAIN | 0,077 | 1,000 | 0,077 | **554** |
| STRICT | 0,000 | 0,000 | — | **0** |
| T2-STREET-REV-MAIN | 0,560 [0,487; 0,723] | 1,000 | 0,560 | **264** |
| **T2-STREET-REV-ABSTAIN** | 0,393 [0,335; 0,438] | 0,433 | **0,908** [0,829; 0,958] | **24** |
| T2-STREET-REV-STRONG | 0,217 | 0,240 | 0,903 | **14** |

**Tách đóng góp:** ở cùng độ phủ 0,433, nếu chỉ từ chối ngẫu nhiên trên STREET-REV-MAIN thì còn khoảng 114 lỗi; từ chối có chọn lọc đưa xuống 24. Phần lớn là công của bằng chứng tên đường. Δ accuracy so với DEFAULT-MAIN +0,317 [+0,143; +0,362].

**Giới hạn:** chỉ trên Data 07; câu trả lời đến từ 14/23 cụm phường; hỏng ở lát "Tách — một phần"; không ngoại suy.

### 4.3 A3 — Tầng 2 neural của H3 và E1 ([32](32_tier2_h3_e1_results.md))

6 checkpoint `LOCAL_CPU_RETRAINED`, 6/6 trùng prediction WP3b trên văn bản gốc.

| Nhiễu | PHOBERT-CRF (Δ F1) | PROPOSED-DYN (Δ F1) | CRF-INDEP | HEUR-JW |
|---|---|---|---|---|
| Đảo ngược thứ tự | −0,455 ± 0,058 | −0,382 ± 0,064 | −0,716 | −0,159 |
| Bỏ phẩy | −0,241 ± 0,017 | −0,257 ± 0,014 | −0,317 | −0,134 |
| Hạ chữ | −0,063 ± 0,011 | −0,066 ± 0,008 | −0,019 | 0,000 |
| Bỏ phẩy + hạ chữ | −0,536 ± 0,082 | −0,440 ± 0,055 | −0,251 | −0,134 |

**Phát hiện:** H3 phủ cả mô hình neural (24/24 CI loại 0). **Hạ chữ có hại với neural**, gấp khoảng 3 lần CRF, nên khuyến nghị "chuẩn hóa chữ thường là an toàn" chỉ đúng với CRF/HEUR. Hai nhiễu cộng hưởng ở neural (so sánh điểm trung bình, chưa kiểm định tương tác). Trạng thái H3 và E1 ở báo cáo 14 không đổi; phủ neural là đề xuất của báo cáo 32.

---

## 5. Quy trình bảo đảm chất lượng

- **Rà prompt trên dữ liệu thật trước khi làm:** agent phải tái lập số đã đo; bắt được nhiều giả định sai (ví dụ TB729 không có OCR, số "5/21 đơn vị" không tái lập).
- **Review độc lập mọi gói:** chỉ đọc, tự tính lại số bằng đường khác. Ví dụ phát hiện thật: lỗi logic luật T3, câu "gần 0 ở cả ba seed" sai, số điện thoại thật trong file test.
- **Cách ly test:** không chọn mô hình, ngưỡng, luật bằng test Sprint 3; suy luận chỉ nhận văn bản.
- **Tái lập:** run có manifest SHA-256, từ chối ghi đè, chạy lại giống từng byte.
- **Kiểm số báo cáo tự động:** `scripts/79` (giới hạn: so theo giá trị, không theo vị trí).
- **Bộ test:** từ 453 lên 713 test, 705 PASS / 8 SKIP / 0 FAIL (đo 21/10).
- **Bảo vệ dữ liệu:** repo GitHub đang PUBLIC, nên địa chỉ từ TB729/TB243 và gói gán nhãn chỉ nằm ở `data/interim/`.

---

## 6. Việc còn lại (02/11)

| Việc | Ai | Hạn |
|---|---|---|
| Vòng 2 gán lặp (đã đủ 168 giờ) | Chủ dự án | Sớm nhất có thể |
| Gán track, export theo đợt | Chủ dự án | 16/11 |
| Chọn cách xử lý 14 mẫu track "anh em" của tập gán lặp | Chủ dự án | Trước khi chấm vòng 2 |
| Bộ QA track đọc `khac_type` | Agent | Trước export track đầu tiên |
| Chấm intra-annotator, phân xử | Agent chấm, chủ dự án phân xử | Sau vòng 2 |
| QA track, chạy 5 hệ có CI, quyết cổng holdout | Agent, chủ dự án quyết | 16/11 |
| Các chương còn lại của báo cáo, ghép báo cáo | Agent viết, chủ dự án duyệt | Tuần 13–14 |
| Slide, ghi chú người nói | Agent dựng, chủ dự án trình bày | Tuần 14 |
| Push 23 commit, cân nhắc repo private, merge PR #1 | Chủ dự án quyết | Khi sẵn sàng |

**Không đưa vào slide như kết quả đã có:** intra-annotator, kết quả trên track, holdout, Deepparse, E4, H1.

---

## 7. Gợi ý cấu trúc slide (khoảng 18 trang)

| # | Slide | Lấy từ |
|---|---|---|
| 1 | Tiêu đề | — |
| 2 | Bối cảnh: cải cách 2025, vì sao địa chỉ khó | Mục 0 |
| 3 | Bốn bài toán T0–T3 và phân công ĐACN/ĐATN | Mục 0 |
| 4 | Dữ liệu: benchmark, gazetteer, đồ thị 10.597 cạnh | 1.5 |
| 5 | Phương pháp: các hệ và cách đánh giá | 1.1, mục 5 |
| 6 | Kết quả T0 | 1.3 |
| 7 | Kết quả T1: gazetteer thắng mô hình | 1.4 |
| 8 | Kết quả T2: bất đối xứng do cấu trúc | 1.5 |
| 9 | T2 mới→cũ: giảm lỗi im lặng (A2) | 4.2 |
| 10 | Độ bền: H3, E1 (A3) | 4.3 |
| 11 | Bảng giả thuyết | 1.2 |
| 12 | Kết quả âm có giá trị: A1, H5 | 4.1, 1.2 |
| 13 | Dữ liệu mới: TB729, TB243, tập 562 mẫu | 2.3 |
| 14 | Quy trình gán: pilot, guideline, gán lặp | 2.4–2.6 |
| 15 | Đặc tả T3 | 3.1 |
| 16 | Demo | 3.2 |
| 17 | Giới hạn và đe dọa tính hợp lệ | 1.7, 4.2 |
| 18 | Kết luận và hướng ĐATN | Mục 0, 6 |
