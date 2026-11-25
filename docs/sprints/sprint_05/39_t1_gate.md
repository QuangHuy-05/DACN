# 39. Cổng T1G: dữ liệu huấn luyện đầu T1 của DYN

Cổng mô tả. Không huấn luyện, không sửa nhãn, không đổi split, không đọc nhãn test.

## Nguồn

- Corpus: `data/processed/annotation/sprint03/corpus_train_dev_v2` (`train.jsonl` 240, `dev.jsonl` 60). Đây là corpus mà `src/modeling/cli.py` nạp.
- Nhãn T1: trường `address_system`. Mặt nạ: `t1_target` trong `src/modeling/labels.py` (nhãn ngoài `cu/moi/Lai` hoặc ID trong `evaluation_exclusions.t1` bị che).
- Thẻ tầng: `StrataTagger` của A4 (`src/evaluation/s5_lai_strata.py`), chỉ từ văn bản + gazetteer `s3_v4_nso_dual_snapshot_release2`.
- Script: `scripts/137_t1_train_strata.py` (chạy trong WSL, chỉ đếm).

## Phân bố nhãn T1

| Tập | n | cu | moi | Lai | null (bị che) | moi bị che (ngoại lệ) |
|---|---|---|---|---|---|---|
| train | 240 | 119 | 71 | 16 | 34 | 0 |
| dev | 60 | 31 | 15 | 8 | 6 | 1 |

Số mẫu có giám sát T1: train 206, dev 53. Lai chiếm 16/206 (7,8%) ở train.

## Tầng của mẫu Lai (thẻ A4)

| Tập | Lai | DISTINGUISHABLE | INDISTINGUISHABLE (có cách đọc một hệ) | UNRESOLVED (chưa đủ bằng chứng) |
|---|---|---|---|---|
| train | 16 | 13 | 1 | 2 |
| dev | 8 | 4 | 0 | 4 |

Train: tầng một-hệ = 1/16 = 6,3%. Ngưỡng 30% không bị vượt.

## Cổng

- Điều kiện 1: tầng một-hệ ≥ 30% mẫu Lai train. Kết quả 6,3%. Không đạt.
- Điều kiện 2: số Lai phân biệt được trong train < 20. Kết quả 13. Đạt.

Kết luận: **CÓ LÝ DO huấn luyện lại hoặc bổ sung dữ liệu Lai phân biệt được**, chỉ theo điều kiện 2 (số lượng). Không theo điều kiện 1.

## Diễn giải

- Nguyên nhân dữ liệu là thiếu số lượng: 13 mẫu Lai phân biệt được, 16 mẫu Lai tổng, so với 190 mẫu cu/moi.
- Phân bố tầng của train khác tập đánh giá sinh của A4 (nơi tầng một-hệ chiếm đa số). Vì vậy tầng không giải thích được việc Lai F1 = 0 từ phía train. Đây là chỗ lệch, cần thận trọng khi gộp hai kết luận.
- Giới hạn: cổng chỉ chứng minh dữ liệu ít. Cổng không chứng minh huấn luyện lại sẽ sửa được Lai F1.

## Khuyến nghị

1. Dùng T1-PIPE-DYN (0,969 trên test Sprint 3, báo cáo 19) làm hệ T1 chính. Đầu T1 của DYN (0,719) giữ làm tham chiếu.
2. Chỉ huấn luyện lại đầu T1 nếu có thêm mẫu Lai phân biệt được từ nguồn có truy xuất. Cần tối thiểu 20 mẫu Lai phân biệt được ở train (hiện 13). Không sinh nhãn ngẫu nhiên để đạt chỉ tiêu.
3. Nếu huấn luyện lại, dùng seed cố định, giữ split và tập test đóng băng, báo cáo riêng Lai F1 theo tầng A4.
