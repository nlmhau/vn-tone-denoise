# Trạng thái

Cập nhật: 28/12/2026 (bài v8: sửa theo việc 2 đến 6 của bản đánh giá `08_evaluation.md`; chỉ tính lại từ dữ liệu đã có, không chạy thí nghiệm mới). Lần chạy thí nghiệm gần nhất: 25/12/2026.

## Tóm tắt một dòng
Bài báo bản v8 (một cột: tiếng Việt 14 trang, tiếng Anh 13 trang; bản hai cột mẫu IEEE 7 và 6 trang để nộp, lược ba bảng và vài câu; kèm tài liệu bổ sung tiếng Anh 17 trang, tiếng Việt 18 trang) đã sửa theo hai bản phản biện ngày 25/12 và theo việc 2 đến 6 của bản đánh giá ngày 28/12, và đã có mọi kết quả đã đăng ký, kể cả các thí nghiệm can thiệp, phần S (thiệt hại của chính mô hình khử nhiễu ở đường bao phổ) và phần T (ranh giới âm đầu, phần chậm và phần nhanh của cao độ); cả bốn lệnh kiểm tra đều in "ALL OK". Việc còn lại là của tác giả: xem `03_next_steps.md` mục 1.

## Đã xong
Khoảng tin cậy trong các dòng viết trước ngày 25/12 được tính theo câu. Bài báo và mọi dòng từ ngày 25/12 tính theo người nói. Hai cách cho cùng ước lượng; trong 6.489 khoảng, 90 khoảng đổi kết luận "có chứa số 0 hay không" (`results/paper/unit_compare.txt`). Một trong số đó là phép kiểm tra M2: tính theo người nói, thanh không còn hơn nguyên âm một cách rõ rệt với DPDFNet2.

**Sửa lỗi ngày 25/12, 08:44 UTC:** file `results/mechanism/mech_stats.json` đã bị bỏ sót khi tính lại theo người nói, nên bản v6 đầu tiên (07:41 UTC) vẫn viết "không kết luận nào của bài phải đổi" và "thanh phục hồi nhiều hơn mọi âm đoạn". Cả hai câu đều sai và đã được sửa.

| Việc | Kết quả ngắn | Chi tiết |
|---|---|---|
| Thí nghiệm thử 73 câu, trộn tín hiệu, hai vòng trộn thích nghi | Trộn 50% giúp nhẹ; trộn thích nghi không thắng mức cố định | `02_findings.md` mục 1 đến 4 |
| Thí nghiệm xác nhận 500 câu | H1, H2, H3 đều đạt | mục 5 |
| Bộ phân loại thanh v2 | H1 vẫn đúng với cả ba biến thể | mục 6, 7 |
| HarmoChrono trên 500 câu | Bốn dự đoán ghi trước đều đạt | mục 8, `04_harmochrono.md` |
| Thống kê thêm cho bài | Bộ ASR mất từ chứ không mất riêng thanh | mục 9 |
| M1: có phải do huấn luyện khớp điều kiện? | Đạt: không phải (+9,3 điểm khi chưa từng thấy tiếng nói khử nhiễu) | mục 10 |
| M2: thanh so với âm đầu, nguyên âm, âm cuối | Đạt theo cách tính đã chốt (lấy mẫu theo câu). Lấy mẫu theo người nói thì thanh hơn âm đầu và âm cuối rõ rệt, còn hơn nguyên âm thì chưa rõ: +8 điểm phần trăm [−1; +17]. Kết quả còn phụ thuộc loại nhiễu | mục 10, 18 |
| M3: hai góc nhìn | **Không đạt**, không đề xuất | mục 10 |
| M4: bộ dò trong bộ mã hóa của ASR | Khử nhiễu không làm thanh rõ hơn bên trong ASR; âm đầu mất nhiều nhất | mục 11 |
| M5: chèn nhiễu của câu khác | **Không đạt**: trộn có ích là nhờ tiếng nói được trả lại | mục 12 |
| Bổ sung 4: bản trộn 25% và 75% với Whisper-large-v3 | Bản trộn 75% không làm WER cao hơn tín hiệu nhiễu ở cả ba hệ nhận dạng (tính trung bình) | mục 13 |
| M6: hai phần của bản trộn 75% | Riêng nhiễu gốc không có ích (WER +4,0 đến +5,9 điểm so với DPDFNet2); riêng tiếng nói làm WER giảm 9,0 đến 15,1 điểm. Trộn có ích nhờ tiếng nói được trả lại | mục 14 |
| Huấn luyện chung (J1 đến J4) | Cổng trộn học qua hệ nhận dạng **không hơn** bản trộn 50% cố định (PhoWhisper +0,2 [0,0; +0,5], Zipformer 0,0); thêm mục tiêu thanh thì thanh tăng 1,6 điểm nhưng WER tăng 0,5 điểm: không đề xuất cổng nào. Tinh chỉnh PhoWhisper trên tiếng nói khử nhiễu làm tác hại của DPDFNet2 giảm từ +4,2 xuống +1,7 điểm, **không hết**. Huấn luyện cùng cổng trộn lợi 1,5 điểm so với chỉ tinh chỉnh trên nhiễu, nhưng bản trộn 50% cố định đã cho gần bằng (1,3). Trung bình 3 lượt huấn luyện | mục 15 |
| Hệ nhận dạng đọc cả hai tín hiệu, 1.000 bước (J5, J6) | **Không đạt J5:** hợp nhất sớm kém bản trộn 50% cố định 1,2 điểm WER, hợp nhất muộn ngang bằng (+0,2 [−0,2; +0,7]). J6 đạt: cả hai có dùng tín hiệu đã khử nhiễu. 3 lượt | mục 16 |
| Huấn luyện lâu gấp bốn (4.000 bước) và đối chứng `ftm` tinh chỉnh trên chính bản trộn (J3, J5, J7) | **J5 và J7 không đạt ở cả hai mức huấn luyện.** J5: với 1.000 bước, hợp nhất sớm kém 1,2 điểm WER, hợp nhất muộn ngang bằng; với 4.000 bước, không kiểu nào khác biệt rõ (sớm +0,5 [−0,2; +1,1], muộn −0,3 [−0,8; +0,2]), một phần vì chính mốc so sánh `fte` kém đi 0,4 điểm trên bản trộn (quá khớp). J7 (1.000 và 4.000 bước): hợp nhất sớm kém hơn ở cả hai mức huấn luyện, +1,1 [+0,7; +1,7] và +0,8 [+0,3; +1,3]; hợp nhất muộn ngang bằng, +0,1 [−0,2; +0,6] và 0,0 [−0,4; +0,4]. J3: sau 4.000 bước tác hại vẫn còn: +1,1 [+0,5; +1,7] | mục 19 |
| Lặp lại H1 đến H3 trên lời phỏng vấn của 63 tỉnh thành (ViMD) | **Cả ba lặp lại được:** thanh +4,4 và +8,9 điểm; WER +4,3 đến +9,4 điểm; bản trộn 50% −0,8 và −1,9. Thanh tăng và WER tăng ở cả ba vùng; lợi ích của bản trộn không rõ với Zipformer ở miền Bắc | mục 17 |
| Bản ghi có nhiễu tự nhiên yếu, không trộn thêm nhiễu | Thay đổi nhỏ hơn nhiều: DPDFNet2 làm thanh tăng khoảng 2 điểm và WER của Zipformer tăng 0,4 đến 0,5 điểm; với PhoWhisper không thấy WER tăng | mục 17 |
| Tách theo loại nhiễu (thăm dò) | Với DPDFNet2, tiếng nhiều người nói làm hỏng âm đầu ngay trong tín hiệu; với tạp âm môi trường thì không, nhưng âm đầu vẫn giảm trong bộ mã hóa của Whisper | mục 18 |
| Hai lượt đọc độc lập bản thảo (tiếng Việt 17 điểm, tiếng Anh 12 điểm) | Đã kiểm chứng từng điểm và sửa cả hai bản: bỏ các câu nói quá, thêm hai kết quả đã chốt mà bản thảo chưa báo cáo, thêm các thông số còn thiếu | `paper/`, mục 18 |
| Lượt đọc độc lập trưa 25/12 (30 điểm, cả hai bản) | Đối chiếu từng điểm với số liệu, sửa cả 30: hai lỗi thật (hai giá trị gán nhầm hệ nhận dạng; một câu chỉ đúng với bộ phân loại C cố định), còn lại là câu nói quá hoặc dễ hiểu sai. Bản tiếng Anh bỏ hình bộ dò theo độ sâu để đủ 6 trang | `06_review_response.md` mục 5 |
| Lượt đọc độc lập ngày 28/12 sau khi sửa việc 2 đến 6 (30 điểm, cả hai bản) | Đối chiếu từng điểm rồi sửa cả 30. Không số liệu nào sai; phần lớn là câu nói rộng hơn bằng chứng: chỗ nào chỉ thử ở đầu ra bộ mã hóa, chỉ với DPDFNet2, chỉ với bản trộn 75% hay chỉ với hai hệ nhận dạng tiếng Việt thì nay ghi rõ. Bài nêu thêm ngoại lệ Whisper-large-v3 trên ViCocktail và mức chênh 0,2 điểm khi xác suất đoán mò ngang nhau. Bản hai cột lược thêm vài câu để đủ 6 trang; các câu đó có trong tài liệu bổ sung | `paper/` |
| Đếm lại các con số chính bằng mã viết riêng | 74 giá trị và khoảng tin cậy khớp, gồm cả phần S | `scripts/independent_check.py` |
| Phản biện ngày 25/12: kiểm từng điểm, viết bản thiết kế can thiệp trước khi chạy | 26 trên 26 phép kiểm tra đạt sau hiệu chỉnh Holm | `06_review_response.md`, `protocol_intervention.md` |
| Khoảng tin cậy lấy mẫu theo người nói | Mọi file thống kê đã tính lại (file cuối cùng lúc 08:44 UTC). Kết luận phải đổi: M2 so với nguyên âm | `results/paper/unit_compare.txt` |
| A: âm đầu hay vần? | Đạt. Chỉ khử nhiễu âm đầu: WER Zipformer +2,4 [+1,9; +2,8], PhoWhisper +4,4 [+3,7; +5,0]. Âm đầu trừ phần vần dài bằng nó: Zipformer +1,2 [+0,8; +1,5], PhoWhisper +2,1 [+1,5; +2,6] | mục 20 |
| B: cao độ, nguồn giọng, đường bao phổ | Đạt. Khi cả hai tín hiệu mang cao độ sạch, khử nhiễu vẫn làm WER tăng: Zipformer +2,6 [+2,0; +3,2], PhoWhisper +3,2 [+2,3; +4,2], tức còn 86% và 97% mức tăng (DPDFNet2). GTCRN cũng vậy; với HarmoChrono và Whisper-large-v3 thì vai trò của cao độ chưa rõ (thăm dò) | mục 20 |
| S: thiệt hại của chính mô hình khử nhiễu, và hai phần của mức khuếch đại (bản thiết kế viết sau, 3 phép kiểm tra) | Đạt cả ba. Cùng nguồn giọng sạch, đường bao phổ đã khử nhiễu làm WER tăng 2,0 [1,4; 2,6] (Zipformer) và 1,6 [0,8; 2,3] (PhoWhisper), chỉ khi có tiếng nhiều người nói. Phần mịn làm độ đúng thanh tăng 11,5 điểm, phần thô 3,2; riêng phần mịn cũng làm WER tăng 2,2 [1,6; 2,8] và 4,1 [3,2; 4,9] | mục 20 |
| C: cao độ so với bản ghi sạch | Đạt. Số khung lệch không quá 50 cent (CREPE): DPDFNet2 +8,8 [+7,9; +9,9], GTCRN +2,1 [+1,7; +2,5] điểm | mục 20 |
| D: nhiễu huấn luyện không trùng nhiễu kiểm tra | Đạt. Độ đúng thanh: DPDFNet2 +12,8 [+11,3; +14,3], GTCRN +5,0 [+4,1; +5,9] điểm, lớn hơn khi nhiễu trùng nhau | mục 20 |
| E: cặp tối thiểu với PhoWhisper | E1: đạt, −1,5 [−1,8; −1,2] điểm. E2: đạt, +1,3 [+1,0; +1,6] điểm | mục 20 |
| F: nhiễu 0 đến 20 dB | Đạt. Mức tăng WER ở 0 dB trừ mức tăng ở 20 dB: Zipformer +4,0 [+3,0; +5,0], PhoWhisper +5,4 [+4,1; +6,7] | mục 20 |
| G: bản trộn 75% trên ViMD không thua quá 1 điểm | Đạt. Zipformer +0,2 [−0,2; +0,6], PhoWhisper −1,3 [−1,9; −0,8], Whisper-large-v3 −0,5 [−1,6; +0,7] | mục 20 |
| V: ViCocktail, nhiễu tự nhiên trong video | Đạt. DPDFNet2: Zipformer +0,6 [+0,3; +1,1], PhoWhisper +0,8 [+0,4; +1,4] | mục 20 |
| H: mọi tín hiệu cùng mức âm lượng (thăm dò) | Các chênh lệch gần như không đổi: âm lượng không phải nguyên nhân | mục 20 |
| Phản biện thứ hai (25/12, chấm 8,1/10): kiểm từng điểm, chốt phần T trước khi chạy | Cả bảy vấn đề đều có lý. 4 trên 4 phép kiểm tra mới đạt; cả 33 phép của bản thiết kế can thiệp đạt, cả khi hiệu chỉnh Holm chung | `06_review_response.md` (nửa sau), `protocol_intervention.md` phần T |
| T1: dịch ranh giới âm đầu 10 và 20 ms; phần đầu, giữa, cuối của vần | Đạt. Bốn đoạn đã dịch trừ phần giữa vần: Zipformer +1,2 [+0,9; +1,5], PhoWhisper +2,1 [+1,6; +2,5]. Âm đầu thiệt hơn cả ba phần của vần (1,0 đến 2,1 điểm). Trong nhiễu môi trường các chênh lệch nhỏ hơn; với PhoWhisper, so với phần đầu và phần cuối vần thì chưa rõ | mục 21 |
| T2: phần chậm và phần nhanh của đường cao độ | Đạt. Chỉ giữ phần chậm (ngữ điệu câu): WER +18,8 và +23,4 điểm so với đường sạch, bằng 87,5% [84,6; 90,7] và 92,0% [89,2; 94,7] thiệt hại của đường phẳng. Hệ nhận dạng cần chuyển động nhanh của thanh | mục 21 |
| T3: các phép can thiệp chọn lọc đến đâu (phép đo, 100 câu) | Áp cao độ sạch và thay nguồn giọng: chỉ đổi thứ cần đổi. Thay đường bao phổ: tính hữu thanh, độ tuần hoàn và mức âm lượng đo được cũng đổi. Bài viết "thay một nhóm tham số" | mục 21 |
| T4: cặp tối thiểu với xác suất đoán mò bằng nhau (thăm dò) | Âm đầu vẫn mất nhiều hơn thanh: +0,2 [+0,1; +0,3] điểm | mục 21 |
| T5: nhiễu chưa gặp, SNR cục bộ, câu kết video bịa (thăm dò) | Mức tăng lớn hơn với nhiễu chưa gặp là do điểm xuất phát thấp hơn. **Cách đọc "SNR cục bộ không giải thích được chênh lệch âm đầu và vần" không đạt:** ở cùng SNR cục bộ còn khoảng một nửa chênh lệch (47% và 50%; tính lại ngày 28/12/2026 sau khi sửa lỗi script). Câu bịa: 49 trong 55 đoạn là mới; 55 đoạn đến từ 15 trong 20 video | mục 21 |
| Tài liệu bổ sung của bài | 17 trang (tiếng Anh) và 18 trang (tiếng Việt), sinh từ file kết quả: bảng tổng quan các thí nghiệm, loại lỗi, kết quả theo nam và nữ, các thiết lập, mốc thời gian của các bản kế hoạch, 33 và 70 dòng phép kiểm tra kể cả 6 dòng không đạt, WER của mọi tín hiệu tái tổng hợp, tính chọn lọc, các câu chuyển từ bài sang | `paper/supplement.pdf`, `paper/supplement_vi.pdf`, `code/paper_supp.py` |
| Đánh giá công tâm bài báo (28/12/2026) | Mười hai vai, vòng cố bác, ba chủ tọa, một người chấm đối chứng (đều là phiên AI). Điểm chung 7/10; hội nghị trong nước: nhận, có điều kiện; hội nghị quốc tế hàng đầu: từ chối nhẹ. Không kết luận chính nào đảo chiều; 8 điểm yếu lớn, 47 nhỏ, 19 trình bày. Bài đã sửa theo việc 2 đến 6; việc 1 (khai báo AI) và việc 7 (thí nghiệm mới) chưa làm | `07_evaluation_prompt.md`, `08_evaluation.md`, `evaluation/` |
| Sửa bài theo việc 2 đến 6 của bản đánh giá (28/12/2026) | Bảng SNR cục bộ tính lại đúng; bỏ câu "nhiều nhất một phần tư"; thu hẹp tóm tắt, Thảo luận, Kết luận; nêu giọng nền toàn nam và kết quả theo nam, nữ; thêm bảng tổng quan, bảng loại lỗi, phần thiết lập | `02_findings.md` mục 22, `code/eval_extra.py` |
| Bộ kiểm tra bằng người nghe | Đã thiết kế và làm sẵn trang nghe; chưa có người nghe | `protocol_listening.md`, `listening/` |

Thiết kế ghi trước: `protocol_500.md`, `protocol_tone_v2.md`, `protocol_mechanism.md` (M1 đến M3, bổ sung 1 đến 10 và các quy tắc đọc kết quả), `protocol_replication.md`, `protocol_intervention.md` (phần A đến H và V: 26 phép kiểm tra; phần S: 3 phép kiểm tra; phần T: 4 phép kiểm tra; hiệu chỉnh Holm riêng cho mỗi nhóm, và in thêm hiệu chỉnh chung cho cả 33).

## Đang chạy
Không còn việc nào đang chạy. Mọi thí nghiệm đã đăng ký đều xong và đã vào bài.

**Lỗi tìm thấy khi đánh giá ngày 28/12/2026, đã sửa cùng ngày:** `code/onset_extra.py` đọc danh sách từ của `ali()` theo thứ tự ngược, làm sai các dòng chia nhóm của bảng SNR cục bộ và loại phụ âm trong tài liệu bổ sung. Đã sửa mã, tính lại, viết lại đoạn văn ở hai ngôn ngữ, ghi đính chính trong tài liệu bổ sung và trong `protocol_intervention.md`. Không phép kiểm tra đã chốt trước nào dùng script này.

**Còn lại trước khi nộp:** việc 1 ở mục 8 của `08_evaluation.md` (khai báo dùng AI, đọc lại và tự viết lại câu chữ theo quy định của hội nghị, điền tên) chỉ các tác giả làm được. Việc 7 (thí nghiệm mới: giọng nền nữ, can thiệp trên hệ đã tinh chỉnh, mô hình khử nhiễu lớn) là tùy chọn.

## Kiểm tra
```bash
.venv/bin/python scripts/verify_results.py   # tính lại các con số chính từ file thô
.venv/bin/python scripts/check_paper.py      # mọi con số trong lời văn của hai bản bài báo
.venv/bin/python scripts/recompute_stats.py  # tính lại mọi file thống kê (khoảng 54.600 con số) rồi so với file đang lưu
.venv/bin/python scripts/independent_check.py # tính lại các con số chính từ bản chép lời thô bằng mã viết riêng
```
Cả bốn phải in "ALL OK".

## File kết quả
| File | Nội dung |
|---|---|
| `results/results_500.txt`, `results/results_500.jsonl` | WER và thanh điệu v1 trên 500 câu |
| `results/whisper_large_v3_500.jsonl`, `results/logs/10_*.txt` | Whisper-large-v3 |
| `results/tone_v2/` | Bộ phân loại v2: kết quả 500 câu (`tone_v2_500.*`), kết quả với ranh giới từ chính tín hiệu (`tone_v2_own.*`, căn chỉnh: `al_own.json.xz`), nhật ký tập phát triển, danh sách chia tập |
| `results/harmochrono/` | HarmoChrono trên 500 câu: bản chép lời của ba ASR, dự đoán thanh |
| `results/paper/` | Thống kê dùng trong bài (sinh bằng `code/paper_*.py`) |
| `results/mechanism/` | M1 đến M6 và huấn luyện chung: `mech_stats`, `mech_extra`, `enc_stats`, `fill_stats`, `split_stats`, `joint_stats`, `large75_stats` (`.txt` để đọc, `.json` để dùng), kèm file thô |
| `results/intervention/` | Bản thiết kế ngày 25/12: `iv_stats` (`.txt` để đọc, `.json` để dùng), số lỗi theo từng câu (`counts_*.csv.gz`), bản chép lời thô (`raw/`, trừ ViCocktail), cao độ, quyết định của bộ phân loại, `review_extra` (thăm dò, trả lời phản biện); phần T: `counts_robust.csv.gz`, `raw/robust_*.jsonl.gz`, `tone_robust.npz`, `selectivity.json` (T3), `pairs_all.npz` (T4), `local_snr.csv.gz` và `onset_extra` (T5b), `invented.json` (T5c) |
| `results/replication/` | Phép lặp lại: danh sách bản ghi, bản chép lời của ba hệ nhận dạng, quyết định về thanh, `rep_stats` (`.txt`, `.json`), `rep_extra.txt` (thăm dò) |
| `models/tone_v2/` | Ba mô hình v2 đã chốt (khoảng 1,4 MB mỗi mô hình). `code/tscore.py` đọc chúng từ `<thư mục làm việc>/t2/models/` |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu v1 |

Âm thanh đã trộn (1,5 GB) và đặc trưng khung của v2 (1,2 GB) không nằm trong repo. Tạo lại bằng `code/ctcalign.py` và `code/tfeat.py`; âm thanh có bản riêng tư trên Kaggle (`vn-tone-audio500`, `vn-tone-tonefeat`, tài khoản của người dùng).
