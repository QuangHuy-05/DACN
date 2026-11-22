# 13. Đánh giá hậu nghiệm trên số đã chấm

Không chạy hệ, không đối chiếu dự đoán với đáp án. Không thay kết luận các gói cũ. Số phát triển dùng PRIMARY+S1 v6; A24, C1 dùng PRIMARY; S3 dùng PRIMARY-v3. Nguồn từng dòng: `tables/by_source.csv` của run A1; cột provenance chỉ file số gốc.

| Nguồn | Hệ | Đơn đúng/n | Wilson 95% | Bootstrap cụm 95% | Tập ≥2 chứa/n | Wilson 95% | Bootstrap cụm 95% | Phủ thông tin |
|---|---|---:|---|---|---:|---|---|---:|
| TB729 | PRIMARY+S1 (v6) | 68/72 | 0.866–0.978 | —–— | 13/13 | 0.772–1.000 | —–— | 0.452 |
| A15 | PRIMARY+S1 (v6) | 146/159 | 0.865–0.952 | —–— | 73/76 | 0.890–0.986 | —–— | 0.710 |
| A19 | PRIMARY+S1 (v6) | 172/186 | 0.878–0.955 | —–— | 112/115 | 0.926–0.991 | —–— | 0.562 |
| A24 | PRIMARY | 264/292 | 0.865–0.933 | 0.869–0.936 | 175/181 | 0.930–0.985 | 0.938–0.990 | 0.569 |
| C1 | PRIMARY | 170/187 | 0.859–0.942 | 0.864–0.949 | 96/103 | 0.866–0.967 | 0.880–0.978 | 0.551 |
| S3 | PRIMARY-v3 | 173/199 | 0.815–0.909 | 0.822–0.915 | 100/107 | 0.871–0.968 | 0.878–0.981 | 0.677 |
| A24_VIETINBANK | PRIMARY | 189/211 | 0.847–0.930 | 0.853–0.935 | 118/123 | 0.908–0.983 | 0.920–0.992 | 0.544 |
| A24_SACOMBANK | PRIMARY | 75/81 | 0.848–0.966 | 0.862–0.976 | 57/58 | 0.909–0.997 | 0.941–1.000 | 0.639 |
| S3_ACB | PRIMARY-v3 | 129/151 | 0.789–0.902 | 0.796–0.909 | 80/86 | 0.856–0.968 | 0.873–0.978 | 0.704 |
| S3_KLB | PRIMARY-v3 | 28/31 | 0.751–0.967 | 0.786–1.000 | 17/18 | 0.742–0.990 | 0.821–1.000 | 0.567 |
| S3_SHB | PRIMARY-v3 | 16/17 | 0.730–0.990 | 0.800–1.000 | 3/3 | 0.439–1.000 | 1.000–1.000 | 0.700 |

Bootstrap trích nguyên bảng gốc; dấu — là chưa có số, không phải 0. Các câu tập một phường được tính thành câu đơn ở PRIMARY+S1, còn PRIMARY/PRIMARY-v3 tính riêng; độ phủ gồm tập một phường.

## Không kém hơn, hậu nghiệm

Wilson một phía 95%, chỉ mô tả; không tính phụ thuộc cụm và không sửa đa kiểm định. Đạt nếu cận dưới lần lượt ≥ 0,85 cho câu đơn và ≥ 0,90 cho tập ≥2.

| Nguồn | Cận dưới đơn | Kết luận | Cận dưới tập | Kết luận |
|---|---:|---|---:|---|
| TB729 | 0.882 | đạt | 0.828 | chưa đạt |
| A15 | 0.875 | đạt | 0.905 | đạt |
| A19 | 0.886 | đạt | 0.937 | đạt |
| A24 | 0.872 | đạt | 0.937 | đạt |
| C1 | 0.868 | đạt | 0.879 | chưa đạt |
| S3 | 0.825 | chưa đạt | 0.884 | chưa đạt |
| A24_VIETINBANK | 0.856 | đạt | 0.919 | đạt |
| A24_SACOMBANK | 0.863 | đạt | 0.926 | đạt |
| S3_ACB | 0.801 | chưa đạt | 0.871 | chưa đạt |
| S3_KLB | 0.781 | chưa đạt | 0.785 | chưa đạt |
| S3_SHB | 0.774 | chưa đạt | 0.526 | chưa đạt |

## Gộp hiệu ứng ngẫu nhiên

DL trên logit; hiệu chỉnh 0,5 hai ô khi có tỷ lệ 0 hoặc 1. CI Hartung–Knapp dùng t(k−1), không chặn hệ số HK tại 1. Khoảng dự báo dùng t(k−2), phương sai HK cộng τ². Phương sai đầu vào nhị thức, không hiệu chỉnh cụm. Hai bản dùng nguồn cấp tập, không tách ba ngân hàng S3 thành nghiên cứu độc lập.

| Nhóm | Chỉ số | Gộp | CI HK 95% | I² | τ² logit | Khoảng dự báo 95% |
|---|---|---:|---|---:|---:|---|
| all_six | single | 0.905 | 0.878–0.927 | 0.070 | 0.005 | 0.869–0.932 |
| all_six | set | 0.952 | 0.928–0.969 | 0.000 | 0.000 | 0.925–0.970 |
| three_later | single | 0.894 | 0.830–0.936 | 0.016 | 0.001 | 0.619–0.978 |
| three_later | set | 0.946 | 0.862–0.980 | 0.079 | 0.014 | 0.371–0.998 |

TB729/A15/A19 đã dùng phát triển hệ cuối. A24 và C1 cũng đã trở thành dữ liệu phát triển; S3 được đánh giá sau cùng. Vì vậy bản ba tập chỉ độc lập hơn theo thời điểm chấm, không khẳng định độc lập tuyệt đối. Hệ khác nhau giữa các nguồn; kết quả gộp là mô tả, có nguy cơ lạc quan.

## Công suất

Xấp xỉ chuẩn một mẫu, một phía α = 0,05, công suất 0,80: phân biệt 0,90 với 0,87 cần 670 câu đơn; không kém hơn 0,85 khi p = 0,90 cần 283; tập ≥2 0,90 so với 0,95 cần 184. Công thức dùng phương sai riêng dưới H0 và H1; giả định dòng độc lập, chưa tính hiệu ứng thiết kế cụm. Cỡ từng nguồn ở bảng trên. Đây là gần đúng, không bảo đảm công suất Wilson theo cụm.

## Dịch chuyển: chưa xác định

Không có cờ đúng/sai từng dòng đã chấm của tập phát triển trong tệp được kiểm. Chỉ có dự đoán kèm đáp án và tổng số; dùng hai trường đó để tạo cờ sẽ là chấm lại. Các bảng tổng không đủ nối tầng bằng chứng × có đường × loại đơn vị để chuẩn hóa trực tiếp. Vì vậy chưa tách được phần cơ cấu và phần thay đổi trong tầng. Không suy luận nguyên nhân từ chênh lệch chung.

Riêng S3, PRIMARY-v3 có đường đúng 161/184, không đường 12/15; phường mới 153/178, xã mới 18/19. Đây là các phân tầng riêng lẻ, không phải so sánh với tập phát triển; mẫu nhỏ và tầng có thể chồng nhau. Nguồn: `tables/s3_subsets.csv` trong run S3 đã kiểm SHA.

## Giới hạn

Wilson, meta và công suất dựa giả định nhị thức độc lập, trong khi dòng có cụm. Số ít nguồn làm HK và khoảng dự báo bất ổn. Tệp metrics phát triển chưa có SHA độc lập trong manifest đã tìm; SHA tệp dòng kèm đáp án được đối chiếu với metrics. S3 và C1 có kiểm chép sơ bộ toàn gói, không kiểm từng dòng. Không xác nhận bootstrap phát triển hay phân rã dịch chuyển. Số và nguồn máy đọc trong `metrics.json` và `run_manifest.json` của gói này.

## Kiểm thử

`tests.test_s5_meta`: 5/5 đạt. Toàn bộ repository: 1.195 test, 5 FAIL, 14 ERROR, 9 SKIP; tên 19 lỗi trùng log S3 `data/interim/sprint05/s3/score_full_tests_v1.log`. Log mới: `data/interim/agent_logs/a1_honest_full_tests_20261122.log`. Kiểm chuỗi hai dấu hỏi liên tiếp trên báo cáo: 0.
