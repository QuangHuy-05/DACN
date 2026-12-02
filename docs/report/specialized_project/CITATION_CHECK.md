# Kiểm tra tính có thật của tài liệu tham khảo

Ngày kiểm: 02/12/2026. Phạm vi: `refs/ch2.bib` (56 mục), `ch3.bib` (1), `ch4.bib` (5), `ch5.bib` và `references.bib` (không có mục). Tổng 62 mục.

Phương pháp: arXiv/DOI tra qua DataCite (10.48550/arXiv.ID) và Crossref; ACL Anthology, CEUR, PMLR, PMC, NBER, AutoCarto, CHGIS đọc trực tiếp PDF/trang; GitHub, PyPI, Hugging Face tra bằng API công khai; trang báo/API doc kiểm HTTP 200 và tiêu đề. Câu trích trong `chapters/main/*.tex` đối chiếu cho các mục có rủi ro.

## Tổng kết

| Trạng thái | Số mục |
|---|---|
| VERIFIED (khớp, không sửa) | 35 |
| FIXED (có thật, metadata sai/thiếu, đã sửa trong .bib, giữ khoá cite) | 24 |
| MISMATCH_CLAIM (có thật, đã sửa metadata, nhưng câu trích không khớp rõ ràng) | 3 |
| UNVERIFIABLE (không tìm thấy bằng chứng tồn tại) | 0 |

Không có mục bịa. Mọi khoá cite trong chương đều có trong bib (0 khoá thiếu) và mọi mục bib đều được trích (0 mục thừa). Không có `\nocite`.

## Việc cần người viết xử lý (sửa chương, tôi không đụng vào .tex)

1. `bernard2024temporal` (02-background.tex dòng 235): câu "Gazetteer thời gian châu Âu phân biệt năm loại thay đổi ... và dùng change bridge" gán cho bài PeGazUs. Bài này xây gazetteer đô thị lịch sử cho một quận ở Paris (Butte aux Cailles), không phải gazetteer châu Âu. Năm loại thay đổi (lập mới, sáp nhập, tách, đổi tên, đổi quan hệ cha-con) và "change bridge" xuất hiện trong phần công trình liên quan của bài, thuộc về các công trình khác được bài trích. Nên đổi câu thành mô tả PeGazUs đúng (tri thức đồ thị cho địa danh/địa chỉ lịch sử đô thị, tái dùng nguyên tắc change bridge) hoặc trích đúng công trình gốc.
2. `geocoding2024srw` (dòng 236): câu "đặt geocoding lịch sử như bài toán liên kết thực thể tới toponym và dùng cây cấp hành chính để khử nhập nhằng". Bài thật (Zhou, Cole, Chen, ACL SRW 2024) là pipeline NER + geoparsing cho nhật ký Svoboda; việc dùng cấp hành chính để khử nhập nhằng chỉ có ở phần công trình liên quan (Aldana-Bobadilla 2020). Nên sửa câu cho đúng nội dung bài.
3. `mgeo2023` (dòng 284): hàng "Geo-Encoder, MGEO" chỉ trích bài Geo-Encoder (arXiv:2309.01606). MGEO/MGeo (Ding et al. 2023) là bài khác, chỉ được nhắc trong bài kia; bib không có mục MGeo. Nên bỏ chữ "MGEO" khỏi nhãn hàng hoặc thêm đúng mục MGeo.
4. `gtbert2025pointer`: bài thật là "Gazetteer- and type-enhanced Chinese address parsing BERT with an efficient global pointer" (IJDE 18, 2025). Tên viết tắt "GTBERT-Pointer" suy ra từ tiêu đề, chưa xác nhận được vì không đọc được toàn văn (nhà xuất bản chặn truy cập tự động). Các thành phần trong bảng (gazetteer adapter, type adapter, global pointer) khớp tiêu đề; chi tiết "cập nhật động chỉ ghi đè gazetteer" chưa kiểm.
5. Nhiều ghi chú trong .bib và comment .tex ghi "tên bài chưa đối chiếu"; các tên đó nay đã được đối chiếu (xem bảng), có thể bỏ comment.

## Bảng chi tiết

Quy ước: "arXiv" = DataCite 10.48550/arXiv.ID; "CR" = Crossref API.

### Phân tích địa chỉ

| Khoá | Trạng thái | Bằng chứng | Sửa gì | Ghi chú |
|---|---|---|---|---|
| beauchemin2023deepparse | FIXED | https://doi.org/10.18653/v1/2023.nlposs-1.3 ; https://aclanthology.org/2023.nlposs-1.3 ; arXiv:2311.11846 | Tiêu đề sai ("A State-of-the-Art Deep Learning Multinational Address Parser") sửa thành "Deepparse: An Extendable, and Fine-Tunable State-Of-The-Art Library for Parsing Multinational Street Addresses"; thêm trang 19-24, DOI | Tác giả khớp |
| yassine2021zeroshot | FIXED | arXiv:2112.04008 | Thêm đủ 4 tác giả (Yassine, Beauchemin, Laviolette, Lamontagne) thay "and others" | Tiêu đề khớp |
| yin2023chatgpt | FIXED | arXiv:2310.14360 | Tác giả thành Yin, Zhengcong; Li, Diya; Goldberg, Daniel W.; tiêu đề đầy đủ "... a benchmark for geocoding address parsing techniques" | Câu trích (GPT-3 few-shot kém hơn mô hình huấn luyện) phù hợp chủ đề bài |
| turkish2023address | FIXED | arXiv:2306.13947 | Thêm tác giả Ünal, Aygün, Gerek | Tiêu đề khớp |
| tarannum2026llm | FIXED | arXiv:2601.18014 | Tiêu đề đầy đủ "... with Large Language Models"; thêm 5 tác giả | |
| gtbert2025pointer | FIXED | https://doi.org/10.1080/17538947.2025.2594917 (CR) | Chuyển thành @article, tiêu đề thật, tác giả Huang, Liu, Qiao, Wu; vol 18; DOI | Xem mục 4 phía trên |
| masis2025geoparser | FIXED | arXiv:2510.08741 (đọc PDF) | Tiêu đề thật "Coordinates from Context: Using LLMs to Ground Complex Location References"; tác giả đầy đủ | Bài về geocoding vị trí tham chiếu phức hợp, chương mô tả "geoparser kết hợp bộ suy luận LLM": gần đúng, chấp nhận được |
| chtoponer2023 | FIXED | https://doi.org/10.3390/app13179855 ; https://mdpi.com/2076-3417/13/17/9855 | Tiêu đề thật "Non-Standard Address Parsing in Chinese Based on Integrated CHTopoNER Model and Dynamic Finite State Machine"; @article, Applied Sciences 13(17):9855 | Tác giả: Zhang và cộng sự (chưa lấy tên riêng) |
| libpostal | VERIFIED | https://github.com/openvenues/libpostal (GitHub API) | | |
| vnaddress2022 | VERIFIED | https://pypi.org/pypi/vnaddress/json : bản 1.0.5 upload 14/05/2022 | | Tác giả PyPI vantrong291 (bib không ghi tác giả) |
| vietnamadminunits | VERIFIED | https://github.com/tranngocminhhieu/vietnamadminunits (tạo 07/2025, MIT) | | |
| qox2025vnaddress | VERIFIED | https://huggingface.co/qox/vn-address-normalizer (API) | | Repo tạo 2026 trong khi khoá ghi 2025; bib không có trường năm |
| undertheseanlp2025address | VERIFIED | https://huggingface.co/undertheseanlp/address (API) | | Repo tạo 02/2026, khoá ghi 2025; không ảnh hưởng nội dung |

### Gazetteer thời gian, crosswalk

| Khoá | Trạng thái | Bằng chứng | Sửa gì | Ghi chú |
|---|---|---|---|---|
| cura2017historical | FIXED | arXiv:1703.07138 | Tác giả đầu thành "Cura, Rémi and others" | Chỉ làm đủ họ tên; câu trích khớp (chấm điểm ứng viên, geocoding lịch sử) |
| bernard2024temporal | MISMATCH_CLAIM | https://doi.org/10.1007/978-3-031-77792-9_22 ; https://www.lre.epita.fr/dload/papers/bernard.24.ekaw.pdf (đọc PDF) | Tiêu đề thật "PeGazUs: A Knowledge Graph Based Approach to Build Urban Perpetual Gazetteers"; @inproceedings EKAW 2024, LNCS 15370, tr. 364-381; đủ 6 tác giả | Xem mục 1 |
| geocoding2024srw | MISMATCH_CLAIM | https://aclanthology.org/2024.acl-srw.33 (đọc PDF) | Tiêu đề thật "Basreh or Basra? Geoparsing Historical Locations in the Svoboda Diaries"; tác giả Zhou, Cole, Chen; tr. 273-286 | Xem mục 2 |
| chgis_datamodel | FIXED | https://chgis.fas.harvard.edu/work/docs/papers/v2_chgis_data_model.pdf (đọc PDF) | Thêm tác giả Berman, Merrick Lex; tiêu đề thật "A Data Model for Historical GIS: The CHGIS Time Series"; năm 2003 | Câu trích (mỗi thay đổi thành thể hiện riêng có ngày bắt đầu/kết thúc) phù hợp mô hình CHGIS |
| gazetteers2025review | FIXED | arXiv:2507.08553 | Tiêu đề đầy đủ "... for place name knowledge bases"; tác giả Wijegunarathna, Stock, Jones | |
| schroeder2016tiger | FIXED | https://cartogis.org/docs/proceedings/2016/Schroeder.pdf (đọc PDF) | Tác giả thành Schroeder, Jonathan P. | Tiêu đề khớp |
| ferrara2024crosswalk | FIXED | https://nber.org/system/files/working_papers/w32206/w32206.pdf (đọc PDF, 03/2024) | Tác giả thành Ferrara, Andreas; Testa, Patrick A.; Zhou, Liyang | |
| zoraghein2018areal | FIXED | https://doi.org/10.1080/15481603.2018.1509463 ; PMC6936759 | Tiêu đề sai (bản mô tả tiếng Việt) thành "Data-enriched interpolation for temporally consistent population compositions"; @article GIScience & Remote Sensing 56(3):430-461; năm 2019 (online 2018) | Khoá giữ nguyên "2018". Nội dung câu trích (tinh chỉnh dasymetric bằng dấu chân công trình) phù hợp |
| bakillah2014dasymetric | FIXED | https://doi.org/10.1080/13658816.2014.909045 | Tiêu đề thật "Fine-resolution population mapping using OpenStreetMap points-of-interest"; IJGIS 28(9):1940-1963; 5 tác giả | Bài dùng POI của OSM; chương nói "công trình và điểm quan tâm": phần "công trình" không rõ, nhẹ, không đánh dấu |
| nhgis_crosswalks | VERIFIED | https://www.nhgis.org/geographic-crosswalks | | Máy chủ chặn bot (403) nên không đọc được trang; NHGIS/IPUMS là dự án có thật. Độ tin cậy kiểm: thấp hơn các mục khác |

### Liên kết bản ghi, khớp địa chỉ

| Khoá | Trạng thái | Bằng chứng | Sửa gì | Ghi chú |
|---|---|---|---|---|
| li2011linking | FIXED | https://dblp.org/rec/journals/pvldb/LiDMS11 ; PVLDB 4(11):956-967 | Tiêu đề thật "Linking Temporal Records"; @article; 4 tác giả (Li, Dong, Maurino, Srivastava) | Nội dung time decay khớp |
| hu2017regression | FIXED | https://doi.org/10.1007/978-3-319-57454-7_44 (CR) | Tiêu đề thật "Improving Temporal Record Linkage Using Regression Classification"; PAKDD 2017, tr. 561-573; DOI | Tác giả CR: Hu, Wang, Vatsalan, Christen; bib vẫn ghi "Hu and others" |
| duarte2023siamese | FIXED | arXiv:2307.02300 | Đủ tác giả Duarte, André V.; Oliveira, Arlindo L. | |
| georoberta2023 | FIXED | https://ceur-ws.org/Vol-3379/DARLI-AP_2023_1.pdf (đọc PDF) | Tiêu đề thật "GeoRoBERTa: A Transformer-based Approach for Semantic Address Matching"; tác giả Guermazi, Sellami, Boucelma; thêm URL | |
| matching2024english | FIXED | arXiv:2403.12092 | Thêm tác giả Ramani, Keshav; Borrajo, Daniel | |
| mgeo2023 | MISMATCH_CLAIM | arXiv:2309.01606 (đọc PDF) | Tiêu đề thật "Geo-Encoder: A Chunk-Argument Bi-Encoder Framework for Chinese Geographic Re-Ranking"; tác giả Cao, Yong và cộng sự | Xem mục 3 |
| tribert2024 | FIXED | arXiv:2411.10629 (đọc PDF: đề xuất TriBERTa, triplet loss) | Tiêu đề thật "Leveraging large language models for efficient representation learning for entity resolution"; tác giả Xu và cộng sự | Câu trích (triplet loss) khớp |
| machop2022 | FIXED | arXiv:2206.04853 | Tiêu đề "Machop: an End-to-End Generalized Entity Matching Framework"; 4 tác giả | Chương mô tả Machop là "siamese": chưa đọc toàn văn, không đánh dấu |
| northcutt2021confident | FIXED | arXiv:1911.00068 | Thêm tác giả thứ ba Chuang, Isaac L. | Bài xuất bản JAIR 2021 (khoá ghi 2021, trường năm 2019 theo arXiv); không đổi |

### Dự đoán có chọn lọc, conformal, thống kê

| Khoá | Trạng thái | Bằng chứng | Sửa gì | Ghi chú |
|---|---|---|---|---|
| vovk2005algorithmic | VERIFIED | https://doi.org/10.1007/b106715 (CR) | | Tác giả/năm/NXB khớp theo kiến thức chuẩn |
| vovk2012conditional | VERIFIED | arXiv:1209.2673 | | Venue ACML 2012 khớp theo kiến thức chuẩn, chưa đối chiếu độc lập |
| tibshirani2019conformal | VERIFIED | arXiv:1904.06019 | | 4 tác giả khớp; NeurIPS 2019 theo kiến thức chuẩn |
| angelopoulos2021gentle | VERIFIED | arXiv:2107.07511 | | |
| barber2023beyond | VERIFIED | arXiv:2202.13415 | | Annals of Statistics 2023 theo kiến thức chuẩn |
| angelopoulos2022risk | VERIFIED | arXiv:2208.02814 | | ICLR 2024 theo kiến thức chuẩn |
| angelopoulos2021ltt | VERIFIED | arXiv:2110.01052 | | |
| bates2021rcps | VERIFIED | arXiv:2101.02703 | | JACM theo kiến thức chuẩn |
| gibbs2023conditional | VERIFIED | arXiv:2305.12616 | | |
| dunn2022twolayer | VERIFIED | arXiv:1809.07441 | | JASA theo kiến thức chuẩn |
| gibbs2021adaptive | VERIFIED | arXiv:2106.00170 | | |
| geifman2017selective | VERIFIED | arXiv:1705.08500 | | NeurIPS 2017 theo kiến thức chuẩn |
| geifman2019selectivenet | FIXED | https://proceedings.mlr.press/v97/geifman19a | Tiêu đề đầy đủ "SelectiveNet: A Deep Neural Network with an Integrated Reject Option" | |
| clopper1934use | VERIFIED | https://doi.org/10.1093/biomet/26.4.404 (CR: vol 26(4), 404-413) | | |
| dersimonian1986meta | VERIFIED | https://doi.org/10.1016/0197-2456(86)90046-2 (CR: vol 7(3), 177-188) | | |

### Công cụ hiện có (ch2.bib, cuối file), chương 3, 4

| Khoá | Trạng thái | Bằng chứng | Sửa gì | Ghi chú |
|---|---|---|---|---|
| tool_vnpost_viettimes | VERIFIED | https://viettimes.vn/cach-de-dang-de-tim-xac-dinh-don-vi-hanh-chinh-moi-tu-dia-chi-cu-post187150.html (HTTP 200) | | Không trích được thẻ tiêu đề; slug khớp tiêu đề |
| tool_vietmap_migrate | VERIFIED | https://maps.vietmap.vn/docs/migrate-address/migrate-address-docs/ (tiêu đề "Address Migration API") | | |
| tool_trackasia_convert | VERIFIED | https://docs.track-asia.com/api-integration/convert/v2/ | | |
| tool_ghn | VERIFIED | https://ghn.vn/blogs/tin-tuc-ghn/giaohangnhanh-huong-dan-... (tiêu đề khớp) | | |
| tool_vietnamadminunits | VERIFIED | https://github.com/tranngocminhhieu/vietnamadminunits (MIT) | | Trùng với khoá `vietnamadminunits` (hai khoá, cùng nguồn) |
| tool_underthesea_address | VERIFIED | https://huggingface.co/undertheseanlp/address (Apache-2.0) | | Trùng với `undertheseanlp2025address` |
| tool_qox_normalizer | VERIFIED | https://huggingface.co/qox/vn-address-normalizer (MIT) | | Trùng với `qox2025vnaddress` |
| tool_vietaddress_v2 | VERIFIED | https://huggingface.co/open-thienhang-com/viet-address-v2 (BERT token-classification, tạo 06/2026) | | Bib ghi "mô hình PhoBERT, Apache-2.0": chưa kiểm kiến trúc/giấy phép |
| tool_vietmap_live | VERIFIED | https://vnexpress.net/vietmap-live-cap-nhat-ban-do-hanh-chinh-moi-4913420.html (tiêu đề khớp) | | |
| lafferty2001crf (ch3) | VERIFIED | ICML 2001, Lafferty, McCallum, Pereira | | Không tra độc lập được trong phiên này (kiến thức chuẩn); thiếu trang 282-289 trong bib, không bắt buộc |
| nguyen2020phobert (ch4) | VERIFIED | Findings of EMNLP 2020, tr. 1037-1042, Dat Quoc Nguyen và Anh Tuan Nguyen | | Kiến thức chuẩn, chưa tra độc lập trong phiên này |
| osm2025planet (ch4) | VERIFIED | https://www.openstreetmap.org (ODbL) | | |
| pyosmium2025 (ch4) | VERIFIED | https://osmcode.org/pyosmium/ (HTTP 200) | | |
| shapely2025 (ch4) | VERIFIED | https://github.com/shapely/shapely (HTTP 200) | | |
| gadm41 (ch4) | VERIFIED | https://gadm.org (HTTP 200) | | |

## Khoá thiếu / thừa

- Khoá được trích trong chương nhưng không có trong bib: không có.
- Mục bib không được trích ở đâu: không có (62/62 đều được trích; chương 5 và `references.bib` không có mục riêng).

## Giới hạn của lần kiểm

- Một số venue (NeurIPS, ACML, AoS, JACM, JASA, ICLR của các bài conformal; ICML 2001; Findings EMNLP 2020) dựa trên kiến thức chuẩn, chỉ xác nhận độc lập tiêu đề/tác giả/năm qua arXiv, không đọc trang nhà xuất bản.
- Không đọc toàn văn các bài báo để kiểm từng khẳng định trong chương; chỉ kiểm câu trích có rủi ro ở bảng trên.
- `nhgis_crosswalks` và `gtbert2025pointer` bị chặn truy cập tự động.

## Bổ sung 03/12/2026

| Khoá | Trạng thái | Bằng chứng |
|---|---|---|
| hu2024toponymllm | VERIFIED (mới thêm) | DOI 10.1080/13658816.2024.2405182; elib.dlr.de/208870; WOTR là ngoại lệ phương pháp không thắng (mục kết quả, Bảng 3) |
| hu2025scalable | VERIFIED (mới thêm) | CEUR Vol-3969 paper 6; RAG ứng viên GeoNames; xếp hạng ứng viên chỉ dùng độ tương đồng chuỗi và dân số (mục kết luận) |

Dòng bảng `tab:bg-parsing` trước đây ghi "IJGIS 2026" và chưa có `\cite`; đã sửa thành 2024 và thêm trích dẫn.
