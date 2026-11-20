# Prompt A5: baseline Deepparse không huấn luyện (DP-ZS-FT) (Sonnet 5.5 high)

Dùng như [17](17_agent_prompts_group2_group3.md): Khối chung của [07](07_agent_prompts_group1.md) + khối dưới đây. **Mốc test:** đo lại khi bắt đầu (lần đo gần nhất 713 test, 705 PASS / 8 SKIP / 0 FAIL, 21/10/2026). Chủ dự án cho phép cài thư viện Deepparse (tin nhắn trong phiên điều phối); bằng chứng giấy phép ở [24](../24_owner_decisions_20261015.md) mục 4.

```text
NHIỆM VỤ: chạy baseline Deepparse FastText không huấn luyện (DP-ZS-FT) trên test T0 Sprint 3 để lấp hàng còn thiếu trong bảng T0. Chỉ suy luận. DP-FT-FT (huấn luyện lại) NGOÀI phạm vi gói này.

File bạn sở hữu: scripts/87_run_deepparse_zs.py, tests/test_deepparse_zs.py, data/processed/evaluation/sprint04/deepparse_zs_20261103_v1/, docs/sprints/sprint_04/35_deepparse_zs_results.md.
Runtime mới, riêng: tạo môi trường Python 3.11 tại ~/.venv_deepparse trong WSL (không đụng ~/.venv_dacn, runtime CRF, runtime neural, không sửa requirements.txt). Cache trọng số đặt trong data/interim/modeling/sprint04/deepparse_cache_v1/ (gitignored).

Đọc: src/evaluation/adapters/deepparse_adapter.py, deepparse_locked_adapter.py (mapping đã khóa dp_native_literal_v1, căn chỉnh token), docs/sprints/sprint_03/model_matrix.md (DP-ZS-FT), data/interim/modeling/sprint03/deepparse_terms_audit_20261005_v1/ (audit cũ), docs/sprints/sprint_04/11_reliability_results.md (cách tính CI T0), 14_group1_summary.md b1.

Thứ tự bắt buộc:
1. TRƯỚC KHI TẢI: đọc model card trên Hugging Face và trang issue GRAAL-Research/deepparse#327; ghi giấy phép của cả trọng số parser lẫn embedding FastText mà package tải (có thể là giấy phép riêng). Ước lượng dung lượng tải. Nếu tổng tải > 15 GiB hoặc giấy phép embedding cấm dùng nghiên cứu thì DỪNG và báo, không tải.
2. Cài deepparse phiên bản cố định (ghi version và pip freeze vào manifest). Nếu xung đột Python/torch thì dừng và báo.
3. Không sửa mã khóa của Sprint 3. Nếu adapter hoặc cổng tài nguyên chặn vì trạng thái license cũ thì dừng và báo; không vòng qua cổng, không sửa cờ khóa.
4. Chạy suy luận trên test T0 Sprint 3 (100 mẫu), chỉ nhận văn bản; lưu raw tag trước mọi ánh xạ; dùng mapping đã khóa, không chỉnh mapping theo kết quả test. Ghi predictions vào data/interim (gitignored).
5. Chấm trong runtime chính: báo DP-ZS-FT trên tập nhãn hỗ trợ (5 trường) và full11 (nhãn không hỗ trợ tính FN), CI bootstrap theo mẫu như WP3a, coverage căn chỉnh token, số mẫu căn chỉnh hỏng. So với HEUR-JW, CRF-INDEP, PHOBERT-CRF cùng thước đo (dùng prediction đã freeze, không chạy lại).
6. Báo cáo 35: nhãn POST_HOC_SECONDARY (test đã bị quan sát); mô hình huấn luyện cho địa chỉ phương Tây nên kết quả thấp là hợp lệ; không kết luận về DP-FT-FT.

XONG KHI: có số DP-ZS-FT hoặc lý do dừng rõ ràng; run_manifest đủ hash; test PASS; bộ test cũ không đổi. Không commit, không push, không dùng git của WSL.
```
