# Tài liệu tham khảo: đã kiểm tra tới đâu

Cập nhật 28/12/2026. Danh mục dùng trong bài nằm ở `paper/refs.bib`. Tác giả nên tự đọc lại các bài được trích trước khi nộp, nhất là nhóm 2.

## Nhóm 1: đã mở bản gốc và đọc phần được trích
| Tài liệu | Dùng để nói điều gì |
|---|---|
| [Iwamoto và cộng sự, Interspeech 2022](https://arxiv.org/abs/2201.06685) | Méo do xử lý là nguyên nhân chính làm ASR kém đi; cộng lại tín hiệu gốc ("observation adding") giảm tác hại. **Trộn 50% của ta chính là kỹ thuật này**, không phải ý mới |
| [Ochiai và cộng sự, 2024](https://arxiv.org/abs/2404.14860) | Phân tích đầy đủ hơn của cùng nhóm. Bản tạp chí: IEEE/ACM TASLP 32, 3589–3602 (2024) |
| [Iwamoto và cộng sự, ICASSP 2024](https://arxiv.org/abs/2311.11599) | Trộn lại tín hiệu gốc vẫn có lợi với ASR mạnh hơn. Huấn luyện bộ khử nhiễu qua ASR làm giảm méo và tăng nhiễu còn sót, giống như trộn |
| [Li và cộng sự, Interspeech 2026](https://arxiv.org/abs/2602.20967) | Tỷ lệ trộn lấy từ ước lượng độ dễ hiểu của chính ASR |
| [Chondhekar và cộng sự, 2025](https://arxiv.org/abs/2512.17562) | Khử nhiễu làm tăng lỗi ở cả 40 cấu hình ASR y khoa. Bài này chỉ *nêu* ngôn điệu như một khả năng, không đo; đừng trích như bằng chứng về ngôn điệu |
| [Islam và cộng sự, 2026](https://arxiv.org/abs/2603.04710) | WER tăng ở mọi cấu hình, tiếng Bengal và tiếng Anh. **Không còn trích trong bài** (bỏ ngày 25/12/2026 để đủ chỗ; hai bài khác đã nói cùng ý) |
| [Huo và cộng sự, 2026](https://arxiv.org/abs/2607.11157) | Mức thay đổi tốt nhất về biên độ và về pha tùy hệ nhận dạng; có hệ được lợi |
| [Ho và cộng sự, NAaLoss, 2023](https://arxiv.org/abs/2308.12615) | Ca minh họa: méo rơi đúng dải tần của phụ âm và nguyên âm bị nhận sai |
| [Fan và cộng sự, 2020](https://arxiv.org/abs/2011.04249) | Đưa cả đặc trưng nhiễu và đặc trưng đã khử nhiễu vào một ASR huấn luyện chung; mức lợi công bố (10% tương đối) là so với hệ chỉ nghe đặc trưng đã khử nhiễu. **Tiền lệ của "hai góc nhìn" và của hai kiến trúc hai luồng.** Số tập và số trang lấy từ [DBLP](https://dblp.org/rec/journals/taslp/FanYTTLW21) |
| [Hu và cộng sự, IFF-Net, ICASSP 2022](https://arxiv.org/abs/2110.05267) | Đọc cả hai đặc trưng, vì tín hiệu có nhiễu còn giữ phần tiếng nói mà khử nhiễu làm mất. Trích lại từ ngày 28/12/2026 |
| [Yang và cộng sự, FAT-HuBERT, ASRU 2023](https://arxiv.org/abs/2311.17790) | Một hệ nữa cho mô hình đọc cả đặc trưng nhiễu và đặc trưng đã khử nhiễu; ở đó một hệ số trộn duy nhất tốt gần bằng cách hợp nhất phức tạp hơn. Tiền lệ của hai kiến trúc hai luồng |
| [Cui và cộng sự, 2025](https://arxiv.org/abs/2501.02452) | Ca ngược lại: với Whisper-small trong nhiễu mô phỏng, mọi bản trộn cố định đều kém tín hiệu nhiễu (bảng II: 8,5 đến 11,2% so với 7,5%) |
| [de Oliveira và cộng sự, 2026](https://arxiv.org/abs/2605.12107) | Trên cùng tín hiệu, khử nhiễu giúp một hệ nhận dạng âm vị nhưng làm Whisper và người nghe kém đi. Tiếng Anh, thí nghiệm nghe với 20 người |
| [Dinh và cộng sự, ViMD, EMNLP 2024](https://arxiv.org/abs/2410.03458) | Bộ dữ liệu của phép lặp lại: lời phỏng vấn người dân, cắt từ chương trình của đài ở 63 tỉnh thành; ba vùng là ba nhóm tỉnh, bài không nêu tiêu chí chia |
| [Liang và Levow, SIGTYP 2025](https://aclanthology.org/2025.sigtyp-1.11) | San phẳng cao độ làm ASR ngôn ngữ có thanh điệu kém đi nhiều hơn |
| [Kim và cộng sự, ICASSP 2026](https://arxiv.org/abs/2511.12285) | Mô hình tiếng nói mã hóa thanh điệu; tiếng Việt cần khoảng 180 ms |
| [Bharadwaj và cộng sự, 2024](https://arxiv.org/abs/2412.08306) | Gần nhất về cách làm: khử nhiễu và trọng âm tiếng Anh, dùng bộ phát hiện trọng âm |
| [PESEM-VS, 2026](https://github.com/hkha0801-sketch/PESEM-VS) | Gần nhất về tiếng Việt: 10 mô hình khử nhiễu, 20 câu, 10 dB, đo F0 và chất lượng; không nhận dạng thanh, không ASR. Mới là bản thảo kèm mã, chưa có thông tin xuất bản |
| [GTCRN](https://github.com/Xiaobin-Rong/gtcrn), [DPDFNet](https://arxiv.org/abs/2512.16420), [HarmoChrono](https://github.com/vovanphuc/HarmoChrono) | Ba mô hình khử nhiễu đang dùng |
| [VietASR](https://arxiv.org/abs/2505.21527), [Zipformer](https://arxiv.org/abs/2310.11230), [PhoWhisper](https://arxiv.org/abs/2406.02555), [Whisper](https://arxiv.org/abs/2212.04356) | Các hệ nhận dạng và dữ liệu huấn luyện của chúng. Với VietASR, 70.000 giờ là tiếng nói **không có nhãn** (huấn luyện trước), sau đó tinh chỉnh trên 50 giờ có nhãn. VietASR trích theo bản chính thức: [Interspeech 2025, tr. 1163–1167](https://www.isca-archive.org/interspeech_2025/zhuo25_interspeech.html) (số trang thấy qua kết quả tìm kiếm, trang gốc không mở được từ môi trường này) |
| [Shen và cộng sự, NAACL 2024](https://aclanthology.org/2024.naacl-long.239) | Bộ dò tuyến tính cho thấy mô hình tiếng nói tự giám sát mã hóa thanh điệu, cả tiếng Quan Thoại và tiếng Việt. Thêm ngày 28/12/2026 |
| [Monir và cộng sự, *Trends in Hearing*, 2024](https://arxiv.org/abs/2401.13548) | Phụ âm tắc khó với mô hình khử nhiễu đa kênh, âm mũi và âm xít được lợi. Thêm ngày 28/12/2026 |
| [CREPE](https://arxiv.org/abs/1802.06182) | Bộ trích cao độ thứ hai, dùng cho phần C (cao độ so với bản ghi sạch) |
| [ViCocktail, Interspeech 2025](https://arxiv.org/abs/2506.04635) | Bản ghi YouTube có nhiễu tự nhiên, phần V |
| [Montreal Forced Aligner](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner) | Tách âm đầu và vần. Trích theo yêu cầu ở trang mã nguồn của MFA cho bản 3.x: McAuliffe, Gunter, Wagner, Sonderegger, Interspeech 2026. Mới đọc trang mã nguồn, chưa đọc toàn văn bài báo |
| [WORLD](https://github.com/mmorise/World) | Tách nguồn giọng và đường bao phổ (phần B). Trích Morise, Yokomori, Ozawa, *IEICE Trans. Inf. Syst.* E99-D(7), 2016, theo hướng dẫn trích dẫn ở trang mã nguồn; chưa đọc toàn văn bài báo |
| [FLEURS](https://arxiv.org/abs/2205.12446), [wav2vec 2.0](https://arxiv.org/abs/2006.11477), [CTC-segmentation](https://arxiv.org/abs/2007.09127) | Dữ liệu và căn chỉnh |

## Nhóm 2: chỉ đọc được tóm tắt, qua kết quả tìm kiếm
Trang của nhà xuất bản không mở được từ môi trường làm việc này. **Cần đọc bản gốc trước khi nộp.** Bài chỉ nói đúng điều có trong tóm tắt.

| Tài liệu | Dùng để nói điều gì |
|---|---|
| Wang và cộng sự, *Amer. J. Audiology*, 2026, doi 10.1044/2026_AJA-25-00294 | Máy trợ thính khử nhiễu bằng mạng nơ-ron: người nghe vẫn tri nhận phạm trù hai thanh tiếng Quan Thoại. **Không còn trích trong bài** (bỏ ngày 24/12/2026 để đủ chỗ) |
| [Monir và cộng sự, 2025](https://arxiv.org/abs/2506.18691) | Với khử nhiễu đa kênh, giọng nữ được lợi nhiều hơn giọng nam ở một số nhóm âm. Mới đọc tóm tắt. Thêm ngày 28/12/2026 |
| Li và cộng sự, *JASA* 129(5), 2011, doi 10.1121/1.3571422 | Thuật toán giảm nhiễu cổ điển hiếm khi tăng độ dễ hiểu với người nghe tiếng Trung. Mới đọc tóm tắt và trích đoạn. Trích lại từ ngày 28/12/2026 |
| Brunelle, *J. Phonetics* 37(1), 2009, doi 10.1016/j.wocn.2008.09.003 | Giọng Bắc có sáu thanh kèm chất giọng, giọng Nam năm thanh |
| Kirby, *JIPA* 41(3), 2011 | Mô tả ngữ âm tiếng Hà Nội |
| [Shams và cộng sự, BlackboxNLP 2024](https://aclanthology.org/2024.blackboxnlp-1.16) | Dò thành phần âm tiết bên trong Whisper; tiền lệ của phép thử M4. Đã đọc tóm tắt và thông tin xuất bản trong kho dữ liệu chính thức của ACL Anthology trên GitHub, chưa đọc toàn văn |

## Nhóm 3: chỉ kiểm tra thông tin xuất bản
Đây là công cụ, dữ liệu hoặc công thức quen dùng, bài không dựa vào nhận định nào của chúng: ESC-50 (Piczak 2015), VIVOS (Luong và Vu 2016), Parselmouth (Jadoul và cộng sự 2018), STOI (Taal và cộng sự 2011), PESQ (Rix và cộng sự 2001; thông tin xuất bản đối chiếu qua danh mục tham khảo của hai bài trên arXiv, chưa đọc bản gốc), bootstrap cho ASR (Bisani và Ney 2004). Ngày 25/12/2026, tên bài và tác giả của 22 tài liệu có bản arXiv đã được đối chiếu với trang arXiv: đều khớp.

## Đã xem nhưng không trích
- [Zorilă và Doddipatla, ICASSP 2022](https://arxiv.org/abs/2205.04433): trộn lại tín hiệu gốc theo tỷ lệ cố định làm WER giảm (ở 0 dB: 13,2 và 12,7 so với 16,4 và 15,5), cùng ý với hai bài của Iwamoto. Từng trích, đã bỏ để bài vừa 6 trang.
- [ToneCL](https://arxiv.org/abs/2609.24903): phân loại thanh theo âm tiết với ít dữ liệu, tiếng Quan Thoại và tiếng Việt, không có nhiễu.
- [Vietnamese ASR: A Revisit](https://arxiv.org/abs/2603.14779): bộ dữ liệu ASR 500 giờ. [ASR Under Noise](https://arxiv.org/abs/2509.25878): tiếng Sunda và tiếng Java trong nhiễu. [Whisper bịa chữ](https://arxiv.org/abs/2501.11378).
- Một bài tiếng Việt về mô hình hóa nhiễu cho ASR (DOAJ, 12/2025) chỉ thấy qua đoạn trích tìm kiếm, chưa mở được.

## Phạm vi tìm kiếm
Đã tìm bằng tiếng Anh và tiếng Việt theo các cụm: khử nhiễu và ASR; khử nhiễu và thanh điệu (Quan Thoại, Quảng Đông, Thái, Việt); nhận dạng thanh trong nhiễu; khử nhiễu và trọng âm. Không thấy nghiên cứu nào đo cả việc nhận thanh và ASR trên cùng tín hiệu đã khử nhiễu. Đây không phải tổng quan có hệ thống, nên bài chỉ viết "to our knowledge".
