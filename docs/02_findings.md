# Kết quả đến nay

Mức độ chắc chắn: **[A]** lặp lại trên nhiều hệ hoặc dữ liệu mới; **[B]** rõ trên một tập nhỏ; **[C]** gợi ý, cần kiểm chứng.
Trừ khi ghi khác: 73 câu FLEURS, WER (%), khoảng tin cậy 95% bootstrap ghép cặp theo câu.

> **Khoảng tin cậy từ ngày 25/12/2026:** bài báo và mọi file thống kê của tập 500 câu giờ lấy mẫu lại **theo người nói** (19 người nói VIVOS; FLEURS không ghi người nói nên lấy theo câu). Các mục 5 đến 19 dưới đây được viết trước đó, với khoảng lấy mẫu theo câu, nên chữ số cuối của khoảng tin cậy có thể khác trong bài. Ước lượng thì giống hệt; trong 6.489 khoảng, 90 khoảng đổi kết luận "có chứa số 0 hay không" (`results/paper/unit_compare.txt`). Một trong số đó là phép kiểm tra M2 (mục 10): tính theo người nói, thanh không còn hơn nguyên âm một cách rõ rệt với DPDFNet2.

> **Đọc trước:** các câu "khử nhiễu giúp thanh điệu" ở mục 1, 5, 6, 7, 8 nói về **bộ phân loại làm việc trên đặc trưng âm học**. Bên trong các hệ nhận dạng thì không có lợi ích này (mục 11, kết quả ngày 24/12/2026). Bài báo dùng mục 6 trở đi; mục 1 đến 4 là thí nghiệm thử.

## 1. Khử nhiễu giúp thanh điệu [B]
Độ đúng thanh (%), bộ phân loại huấn luyện đa điều kiện. Giọng sạch: 58,0. Nguồn: `results/logs/02_tone_classifier.txt`

| Điều kiện | Để nguyên nhiễu | GTCRN | DPDFNet2 |
|---|---|---|---|
| Môi trường 0 dB | 34,9 | 55,1 | 56,7 |
| Môi trường 5 dB | 41,5 | 57,1 | 57,6 |
| Nhiều người nói 0 dB | 35,2 | 37,6 | 43,5 |
| Nhiều người nói 5 dB | 45,1 | 47,8 | 54,1 |

Cả 8 mức tăng có khoảng tin cậy trên 0.

## 2. Khử nhiễu hoàn toàn làm hại ASR [A khi nhiều người nói; B với tạp âm môi trường]
Nguồn: `01_pilot_zipformer.txt`, `05_phowhisper_small.txt`, `04_whisper_small.txt`

| Điều kiện | Zipformer: gốc / GTCRN / DPDFNet2 | PhoWhisper-small | Whisper-small |
|---|---|---|---|
| Môi trường 0 dB | 12,0 / 19,6 / 13,7 | 21,9 / 28,9 / 24,5 | 48,7 / 54,8 / 45,7 |
| Môi trường 5 dB | 7,4 / 9,8 / 8,7 | 12,3 / 16,5 / 13,2 | 36,6 / 37,0 / 33,4 |
| Nhiều người nói 0 dB | 30,2 / 44,1 / 44,5 | 45,7 / 65,3 / 57,7 | 81,4 / 137,3 / 104,8 |
| Nhiều người nói 5 dB | 8,1 / 12,4 / 15,3 | 16,3 / 24,8 / 22,7 | 36,5 / 75,7 / 44,4 |
| Giọng sạch | 6,0 | 6,9 | 22,0 |

- Khi nhiều người nói: tăng rõ trên cả ba ASR. Với tạp âm môi trường, Whisper-small **không** cho khác biệt rõ.
- Whisper-small bịa chữ nhiều hơn sau khử nhiễu: số câu bị chèn quá nửa độ dài ở babble 0 dB là 5 (gốc), 11 (DPDFNet2), 21 (GTCRN) trên 73.
- Âm đầu, nguyên âm, âm cuối đều sai nhiều hơn; ở babble 0 dB, zipformer bỏ sót thêm khoảng 10 âm tiết trên 100. Chạy `code/seg.py work` để tính lại.

## 3. Trộn cố định 50% giảm WER so với tín hiệu gốc [A với zipformer, B với PhoWhisper]
Trộn DPDFNet2 với tín hiệu gốc.

| Tập | ASR | Gốc | Trộn 50% | Chênh |
|---|---|---|---|---|
| 73 câu, gộp 4 điều kiện | Zipformer | 14,7 | 13,6 | −1,1 (−1,7 đến −0,5) |
| 73 câu, gộp 4 điều kiện | PhoWhisper | 24,0 | 21,9 | −2,1 (−3,1 đến −1,1) |
| 80 câu mới, gộp 4 điều kiện | Zipformer | 15,5 | 13,5 | −2,0 (−2,5 đến −1,5) |

Độ đúng thanh ở mức 50% cao hơn tín hiệu gốc 2,6–8,9 điểm tùy điều kiện. Nguồn: `06_*.txt`, `07_*.txt`, `code/ana_mix.py`.
Tỷ lệ 50% được phát hiện trên 73 câu rồi xác nhận trên 80 câu, nhưng xác nhận đó mới có zipformer.

## 4. Thích nghi không giúp thêm [B]
- **Theo câu** (`06_adaptive_per_sentence.txt`): trần lý thuyết thấp hơn mốc 50% là 1,6 điểm (zipformer) và 3,0 điểm (PhoWhisper), nhưng tỷ lệ tốt nhất của ASR này không giúp ASR kia (+0,4 và +0,6). Độ tự tin của ASR và mô hình học đều không thắng mốc.
- **Trong câu** (`07_*`, `08_*`): 21 cấu hình thích nghi so với 5 mức cố định, chọn trên 80 câu, chấm một lần trên 73 câu. Ứng viên tốt nhất: −0,2 (−0,5 đến 0,0) trên zipformer, 0,0 (−1,0 đến +1,1) trên PhoWhisper.
- [C] Trộn theo dải tần (75% dưới 2 kHz, 50% trên) đạt độ đúng thanh ngang mức cố định 75% (50,1 so với 50,0) với WER thấp hơn (14,4 so với 15,1). Chưa tính khoảng tin cậy, chưa chấm trên PhoWhisper.

## 5. Xác nhận trên 500 câu mới: H1, H2, H3 đều đạt [A]
Thiết kế chốt trước: `protocol_500.md`. Nguồn: `results/results_500.txt`. Gộp 4 điều kiện nhiễu, chênh so với tín hiệu gốc, khoảng tin cậy 95%.

| | Gốc | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|
| **H1** Độ đúng thanh (%) | 33,2 | +9,2 (8,3 đến 10,0) | +19,8 (18,6 đến 21,0) | +7,1 (6,5 đến 7,7) |
| **H2, H3** WER zipformer | 12,0 | +5,5 (4,9 đến 6,3) | +3,4 (2,9 đến 3,9) | −0,5 (−0,8 đến −0,3) |
| **H2, H3** WER PhoWhisper-small | 19,0 | +9,2 (8,4 đến 10,1) | +3,9 (3,1 đến 4,6) | −1,7 (−2,1 đến −1,3) |
| Độ vững: WER Whisper-large-v3 | xem `10_*.txt` | +12,0 (9,9 đến 14,1) | +5,3 (3,5 đến 7,1) | −0,7 (−2,1 đến +0,7), **không đạt** |

Giọng sạch: độ đúng thanh 60,4; WER zipformer 4,9, PhoWhisper 5,2, Whisper-large-v3 7,3.

- **H1 và H2 đúng ở cả 4 điều kiện**, ở cả VIVOS và FLEURS, và khi bootstrap theo 19 người nói của VIVOS.
- **H3:** với PhoWhisper, đúng ở cả 4 điều kiện. Với zipformer, chỉ rõ với tạp âm môi trường; khi nhiều người nói thì không khác biệt. Mức giảm nhỏ, nên viết là "có thể giảm nhẹ WER, tùy ASR".
- **Lỗi theo thành phần âm tiết:** sau khử nhiễu, âm đầu, nguyên âm, âm cuối và cả thanh trong văn bản ASR đều sai nhiều hơn. Khi nhiều người nói, zipformer còn bỏ sót nhiều âm tiết hơn (6,8 lên 10,0–12,5 trên 100 từ).

### Cách đọc đúng con số thanh điệu
- Đây là khả năng **máy** khôi phục thanh từ F0 và năng lượng, không phải khả năng nghe của người. Một phần mức tăng có thể do bộ dò F0 hoạt động kém trên tín hiệu nhiễu. Chưa có kiểm chứng bằng người nghe thì không được viết "người nghe nhận thanh tốt hơn".
- Luôn đoán thanh phổ biến nhất (ngang) cho 26,1%. Tín hiệu gốc ở babble 0 dB (23,2%) còn thấp hơn mức này, tức bộ phân loại không lấy được thông tin thanh nào đáng kể ở đó. GTCRN ở babble 0 dB (25,6%) cũng vậy, nên mức tăng 2,5 điểm của nó không có ý nghĩa thực tế.
- Recall từng thanh trên giọng sạch: sắc 73, ngang 70, huyền 62, nặng 58, hỏi 35, **ngã 8**. Không kết luận gì về hỏi/ngã với bộ phân loại này.
- Chạy lại `big5.py` từ đặc trưng đã lưu cho độ đúng thanh lệch tối đa 0,7 điểm và recall từng thanh lệch tối đa 2 điểm. WER khớp hoàn toàn. Nguyên nhân lệch chưa được tìm; có thể do đặc trưng được lưu ở float32.

## 6. Bộ phân loại thanh v2: H1 vẫn đúng, nhưng mức tăng nhỏ hơn [A cho hướng; đây là phân tích sau]
Thiết kế chốt trước khi chấm: `protocol_tone_v2.md`. Nguồn: `results/tone_v2/tone_v2_500.txt`. Chấm một lần trên 500 câu, 7.883 âm tiết mỗi điều kiện. Luôn đoán thanh phổ biến nhất: 25,9%.

| Bộ phân loại | Giọng sạch | Nhiễu, không xử lý | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|---|
| v1 (ExtraTrees, ranh giới theo ASR) | 60,4 | 33,2 | +9,2 | +19,8 | +7,1 |
| Đặc trưng v1 + ranh giới mới + dữ liệu mới | 76,8 | 46,0 | +10,4 (9,6 đến 11,2) | +23,8 (22,6 đến 24,9) | +9,9 |
| **A**: CNN trên cao độ, năng lượng, HNR | 83,0 | 63,4 | +6,5 (5,8 đến 7,2) | +14,1 (13,1 đến 15,0) | +7,8 (7,2 đến 8,3) |
| **B**: CNN trên phổ mel, không dùng bộ dò cao độ | 80,5 | 64,3 | +1,4 (0,8 đến 2,0) | +8,7 (7,7 đến 9,6) | +4,9 (4,5 đến 5,4) |
| **C**: A và B gộp | 83,5 | 64,0 | +5,5 (4,7 đến 6,3) | +11,9 (10,9 đến 12,9) | +7,1 (6,5 đến 7,6) |

Các cột khử nhiễu là chênh so với cột "không xử lý", gộp 4 điều kiện nhiễu, khoảng tin cậy 95% theo câu.

- **H1 lặp lại với cả ba biến thể.** DPDFNet2 giúp rõ ở mọi điều kiện, cả hai bộ dữ liệu, và khi bootstrap theo người nói của VIVOS.
- **Mức tăng nhỏ hơn v1.** Bộ phân loại càng mạnh thì tín hiệu nhiễu càng được nhận đúng hơn (33% lên 64%), nên phần "được lợi nhờ khử nhiễu" co lại. Một phần hiệu ứng v1 là do bộ dò cao độ và bộ phân loại yếu trong nhiễu.
- **GTCRN gần như không giúp khi bỏ bộ dò cao độ** (B: +1,4), và ở nhiều người nói 0 dB còn làm giảm (B: −3,0; −4,0 đến −2,0. C: +0,3; −0,8 đến +1,5).
- **Hỏi và ngã:** recall trên giọng sạch là hỏi 61–71%, ngã 36–52% (v1: 35 và 8). Gộp hai thanh, độ đúng giọng sạch là 82,4–85,7%. Vẫn chưa đủ để kết luận riêng về ngã.
- **Nguồn cải thiện:** riêng ranh giới âm tiết mới và dữ liệu huấn luyện mới đã đưa giọng sạch từ 60,4 lên 76,8; mạng CNN thêm khoảng 6–7 điểm.
- Tập phát triển cho giọng sạch 87,6–89,2%, cao hơn tập kiểm tra khoảng 5–7 điểm. Chưa tìm nguyên nhân. Giả thuyết chưa kiểm tra: FLEURS không có mã người nói, nên người nói FLEURS có thể trùng giữa phần huấn luyện và phần phát triển.
- Ranh giới âm tiết lấy từ căn chỉnh trên **giọng sạch với câu tham chiếu**, dùng chung cho mọi phiên bản của câu. Cách này cô lập ảnh hưởng của khử nhiễu lên đặc trưng thanh, nhưng chưa phải một hệ nhận dạng thanh chạy được trên tín hiệu nhiễu.
- Chạy lại `tscore.py` lần hai với cùng mô hình cho số liệu giống hệt. Dự đoán từng âm tiết: `results/tone_v2/tone_v2_500_syllables.csv.gz`.
- Vẫn là phép đo bằng máy. Chưa có người nghe.

## 7. Ranh giới âm tiết lấy từ chính tín hiệu: kết quả không đổi [A cho hướng; phân tích sau, thiết kế ghi trước]
Thiết kế: `protocol_tone_v2.md`, Amendment 2. Nguồn: `results/tone_v2/tone_v2_own.txt`. Câu tham chiếu được căn chỉnh lại trên **từng đoạn** trong 8.500 đoạn (GPU Kaggle, khoảng 8 phút); không đoạn nào thất bại. Ba mô hình đã chốt, không huấn luyện lại.

Độ đúng thanh điệu (%), gộp 4 điều kiện nhiễu, ranh giới lấy từ chính đoạn được chấm. Trong ngoặc vuông là cùng phép đo với ranh giới từ giọng sạch (mục 6).

| Biến thể | Nhiễu, không xử lý | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|
| **C** (chính) | 63,5 [64,0] | +5,3 (4,5 đến 6,1) [+5,5] | **+11,9 (11,0 đến 12,9)** [+11,9] | +7,2 (6,6 đến 7,7) [+7,1] |
| A | 63,1 [63,4] | +6,3 (5,5 đến 7,0) [+6,5] | +14,0 (13,1 đến 14,8) [+14,1] | +7,7 (7,2 đến 8,3) [+7,8] |
| B | 64,1 [64,3] | +1,0 (0,4 đến 1,6) [+1,4] | +8,5 (7,6 đến 9,5) [+8,7] | +4,8 (4,3 đến 5,2) [+4,9] |

- **Phép thử chính đạt:** biến thể C, DPDFNet2 trừ không xử lý = +11,9 điểm, khoảng tin cậy không chứa 0. Một bộ nhận dạng thanh chỉ có tín hiệu nhiễu (và biết câu được đọc) đi từ 63,5% lên 75,4% khi đặt DPDFNet2 phía trước.
- **Ranh giới hầu như không dịch chuyển:** độ lệch tâm âm tiết so với căn chỉnh trên giọng sạch có trung vị 0 ms; 90% âm tiết lệch không quá 10–20 ms. Bộ căn chỉnh wav2vec2 chịu được nhiễu ở 0–5 dB, nên việc lấy ranh giới từ giọng sạch ở mục 6 không làm sai kết luận.
- **GTCRN khi nhiều người nói ở 0 dB:** C −1,0 (−2,3 đến +0,2), B −4,2 (−5,4 đến −3,0). Tức GTCRN không giúp, có khi làm hại thanh điệu ở điều kiện khó nhất.
- Lặp lại ở mọi điều kiện nhiễu, cả hai bộ dữ liệu, và khi bootstrap theo người nói VIVOS (C, DPDFNet2: +10,2; 8,6 đến 11,8).
- Kiểm tra: dự đoán với ranh giới giọng sạch trùng 100% với lần chấm đã chốt (134.011 âm tiết). Căn chỉnh giọng sạch trên Kaggle trùng căn chỉnh tại máy ở 474/500 câu, lệch không quá 20 ms ở 499/500 câu.
- Giới hạn: câu được đọc vẫn phải biết trước (tình huống đọc theo mẫu, chấm phát âm), chưa phải nhận dạng tự do. Vẫn là phép đo bằng máy.

## 8. Mô hình khử nhiễu thứ ba (HarmoChrono): cùng một nghịch lý [A; mở rộng sau thí nghiệm xác nhận, dự đoán ghi trước]
Chi tiết và bảng: `04_harmochrono.md`. Trên 500 câu, HarmoChrono làm WER tăng với cả ba ASR (zipformer +2,0; PhoWhisper-small +2,5; Whisper-large-v3 +3,4), nhưng tăng độ đúng thanh điệu (C +10,2; 9,4 đến 11,0). Trộn 50% với tín hiệu gốc làm WER giảm với cả ba ASR (−0,5; −1,3; −1,4) và vẫn giữ được 6,4 điểm thanh điệu.

- Nghịch lý "thanh rõ hơn nhưng ASR kém hơn" giờ đúng với **ba** mô hình khử nhiễu × **ba** ASR.
- Gộp 4 điều kiện nhiễu, cách trộn 50% giúp ở mọi tổ hợp đã đo, trừ DPDFNet2 với Whisper-large-v3 (−0,7; −2,1 đến +0,7). Mức giúp nhỏ: 0,5 đến 1,7 điểm WER.
- Trộn 50% là đánh đổi: thanh điệu chỉ được khoảng 60% mức tăng của tín hiệu khử nhiễu hoàn toàn (C: 7,1 so với 11,9; 6,4 so với 10,2).

## 9. Phân tích bổ sung khi viết bài [C: thăm dò, trừ khi ghi khác]
Nguồn: `results/paper/asr_stats.json`, `tone_stats.json`, `speaker_stats.json`; mã `code/paper_asr.py`, `paper_tone.py`, `paper_speaker.py`. Gộp 4 điều kiện nhiễu, khoảng tin cậy 95%.

- **ASR mất từ, không phải mất thanh.** Âm tiết *chỉ* sai thanh rất ít: 0,3 đến 1,0 trên 100 từ, và khử nhiễu làm con số này đổi không quá 0,13 (8 trong 9 cặp có khoảng tin cậy chứa 0; ngoại lệ PhoWhisper với GTCRN: +0,13; 0,01 đến 0,24). Phần lỗi tăng thêm là âm tiết sai phụ âm hoặc nguyên âm: +1,1 đến +7,3 trên 100 từ; 34 đến 64% trong số đó sai cả thanh.
- **Cả sáu thanh đều được lợi** với cả ba mô hình khử nhiễu (18/18 khoảng tin cậy trên 0, biến thể C). Thanh ngã khó nhất: nhận ra 52% trên giọng sạch, 27% trong nhiễu, 38% sau DPDFNet2; khoảng 26% bị nhận thành hỏi trong cả ba trường hợp.
- **Gộp hỏi và ngã thành một lớp** không đổi mức tăng: GTCRN +5,6; DPDFNet2 +12,1; HarmoChrono +10,7.
- **Lấy mẫu lại theo người nói** (19 người của VIVOS): cả 9 khoảng tin cậy của WER và cả 3 của thanh điệu vẫn trên 0.
- **Riêng điều kiện nhiều người nói** (không trùng dữ liệu huấn luyện của HarmoChrono và PhoWhisper): cả 12 khoảng tin cậy vẫn cùng chiều.

## 10. Thí nghiệm cơ chế: M1 đạt, M2 đạt theo câu nhưng chưa rõ theo người nói (so với nguyên âm), M3 KHÔNG đạt [A cho hướng; tiêu chí ghi trước]
> **Sửa ngày 25/12/2026.** Bản thiết kế quy định lấy mẫu theo câu; theo cách đó M2 đạt. Lấy mẫu theo người nói, hiệu "thanh trừ nguyên âm" với DPDFNet2 là +7,7 [−1,3; +16,5], tức là chưa rõ; hai hiệu còn lại vẫn rõ (âm đầu +31 [21; 39], âm cuối +19 [10; 27]). M1 không đổi: +9,3 [7,8; 10,7]. Bài báo ghi cả hai khoảng của M2.

Thiết kế: `protocol_mechanism.md`. Số: `results/mechanism/mech_stats.txt`, `mech_extra.txt`. Mã: `code/mech_ana.py`, `mech_extra.py`. Chạy trên Kaggle ngày 24/12/2026; dữ liệu đủ 260.139 dòng (33 điều kiện × 7.883 âm tiết).

- **M1 (lệch điều kiện huấn luyện): đạt.** Bộ phân loại thanh C chưa từng thấy tiếng nói khử nhiễu vẫn tăng **+9,3 điểm [8,3; 10,2]** với DPDFNet2; HarmoChrono +9,6 [8,8; 10,4]; GTCRN chỉ +2,9 [2,1; 3,7] và **giảm** 3,5 điểm khi có tiếng nhiều người nói ở 0 dB. Biến thể B với GTCRN cũng giảm nhẹ (−0,8).
- **M2 (thanh so với âm đoạn): đạt khi lấy mẫu theo câu.** Biến thể B, huấn luyện tự nhiên, DPDFNet2 lấy lại 29% phần mất do nhiễu cho thanh, 21% cho nguyên âm, 10% cho âm cuối, −2% cho âm đầu. Hiệu "thanh trừ âm đoạn" đều có khoảng tin cậy trên 0 (âm đầu +31, nguyên âm +8, âm cuối +19 điểm phần trăm).
  - Theo quy tắc đã ghi: nguyên âm (+3,7) và âm cuối (+1,4) **tăng nhẹ** ngay cả khi huấn luyện tự nhiên, nên **đặc tính âm học của âm đoạn không giải thích hết tác hại với ASR**. Bài phải nói rõ điều này.
  - Âm đầu: không tăng khi huấn luyện tự nhiên, tăng trở lại khi huấn luyện đa điều kiện (+5,7), tức là chủ yếu do lệch điều kiện; riêng GTCRN vẫn âm (−1,5), tức là có mất thông tin.
- **M3 (hai góc nhìn): KHÔNG đạt.** Trung bình xác suất của bản nhiễu và bản DPDFNet2: 75,1% so với 75,4% khi chỉ dùng DPDFNet2, hiệu −0,3 [−0,7; +0,1]. Trên tập phát triển thì có lợi (84,0 so với 83,0), nên nếu không chốt trước rất dễ kết luận sai. **Không đề xuất làm phương pháp.**

Phân tích phụ (thăm dò, có ghi trước trong thiết kế):
- **S1, tỷ lệ trộn:** độ đúng thanh tăng đều theo tỷ lệ tín hiệu đã khử (64,0; 67,5; 71,1; 74,4; 75,9 với 0, 25, 50, 75, 100%). WER không cao hơn tín hiệu nhiễu cho đến 75% và chỉ tăng vọt ở 100%. Trộn 75% giữ được +10,4 trong +11,9 điểm thanh điệu mà WER không tăng (Zipformer 0,0; PhoWhisper −0,8).
- **S2:** PhoWhisper bản 16 bit cho mọi đoạn; chênh với bản int8 không quá 0,7 điểm trên tín hiệu nhiễu.
- **S3:** STOI và PESQ của HarmoChrono tăng ở cả bốn điều kiện, giống DPDFNet2, trong khi WER tăng.
- **S4, cùng một từ, hai "người nghe":** xét đúng các từ mà ASR nhận đúng trên bản nhiễu nhưng sai sau DPDFNet2. Ở các từ đó, độ đúng thanh **tăng** (Zipformer +5,9; PhoWhisper +9,8; Whisper-large +7,6) còn độ đúng âm đầu **giảm** khoảng 12 điểm ở cả ba.
- **Theo loại phụ âm đầu** (huấn luyện tự nhiên, DPDFNet2): âm mũi −8,2; âm tắc −1,9; âm xát +7,0. Nhưng số từ ASR mất thêm trải đều trên mọi loại phụ âm (âm mũi chỉ hơn phần còn lại 0 đến 1,6 điểm), nên **không được viết rằng âm mũi giải thích WER tăng**.
- Ghép DPDFNet2 với HarmoChrono cho +1,3 [1,0; 1,7] so với DPDFNet2 một mình (tìm ra sau khi xem kết quả, chỉ để gợi ý).

## 11. Bộ dò bên trong hệ nhận dạng: M4 KHÔNG cho thấy thanh được lợi [A cho hướng; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 1. Số: `results/mechanism/enc_stats.txt`; dự đoán lớp cuối: `results/mechanism/enc/`. Mã: `code/enc_ana.py`; đếm lại độc lập trong `scripts/verify_results.py`. Chạy trên Kaggle ngày 24/12/2026.

Bộ dò tuyến tính trên trạng thái bộ mã hóa, huấn luyện trên tiếng sạch và nhiễu, kiểm định chéo 5 phần, không trùng người nói VIVOS. Thay đổi sau DPDFNet2 so với tín hiệu nhiễu ở **lớp cuối** (điểm, khoảng tin cậy 95%):

| | Thanh trong nhiễu (%) | Thanh | Âm đầu | Nguyên âm | Âm cuối |
|---|---|---|---|---|---|
| Zipformer | 86,7 | −1,1 [−1,5; −0,7] | −3,2 | −1,1 | −2,2 |
| PhoWhisper-small | 86,8 | −0,3 [−0,7; +0,2] | −4,7 | −2,6 | −2,1 |
| Whisper-large-v3 | 87,8 | −1,2 [−1,7; −0,7] | −4,3 | −2,8 | −2,6 |

- **Hệ quả đã ghi trước:** kết quả không giống nhau ở ba hệ, và không hệ nào có thanh tăng. Vì vậy câu "khử nhiễu làm thanh rõ hơn" **chỉ đúng cho bộ phân loại làm việc trên đặc trưng âm học**, và bài phải nói điều này ngay trong tóm tắt.
- **Theo độ sâu:** ở các lớp đầu thanh vẫn được lợi (PhoWhisper lớp 0 và 2: +2,7 và +3,8; Whisper-large lớp 0 và 8: +3,6 và +2,1), sau đó mất dần. Trong nhiễu, độ đúng thanh tăng từ 59% ở đầu vào lên 87% ở lớp cuối của PhoWhisper: hệ nhận dạng tự học được cách chống nhiễu, nên phần lợi không còn cần thiết. Âm đầu mất từ sớm (PhoWhisper lớp 2: −1,3; lớp 4: −4,8).
- Âm đầu mất nhiều nhất ở cả 9 cặp mô hình khử nhiễu và hệ nhận dạng; thanh mất ít nhất hoặc ngang mức ít nhất.
- Trộn 50% làm cả bốn thứ tăng nhẹ ở PhoWhisper (+0,7 đến +1,3) và gần như không đổi ở Zipformer, khớp với WER.
- Nguyên âm và âm cuối giảm trong hệ nhận dạng dù M2 cho thấy đặc trưng âm học của chúng không kém đi: phần tác hại này nảy sinh bên trong hệ nhận dạng.
- **Lưu ý:** trạng thái bộ mã hóa chứa cả ngữ cảnh, nên bộ dò cho biết hệ nhận dạng *biết* gì, không cho biết *nghe được* gì.
- Kiểm tra trích xuất Zipformer: 477 trên 500 bản chép lời trùng khớp với sherpa-onnx.

## 12. Chèn nhiễu của câu khác: M5 KHÔNG đạt, và cho biết vì sao trộn có ích [A; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 2. Số: `results/mechanism/fill_stats.txt`; bản chép lời: `results/mechanism/fill/`. Mã: `code/fill_ana.py`; đếm lại độc lập trong `scripts/verify_results.py`. Chạy trên Kaggle ngày 24/12/2026.

Câu hỏi: trộn lại 25% tín hiệu gốc xóa được tác hại với ASR. Đó là nhờ **tiếng nói** được trả lại, hay nhờ **nhiễu** che bớt méo và khoảng lặng? Thử bằng cách cộng vào đầu ra DPDFNet2 nhiễu của một câu khác, đúng bằng mức nhiễu có trong bản trộn 75%.

| WER, gộp 4 điều kiện | DPDFNet2 | + nhiễu câu khác (mức 25%) | Trộn 75% | Chênh khi thêm nhiễu |
|---|---|---|---|---|
| Zipformer | 15,4 | 16,7 | 12,0 | +1,3 [0,9; 1,8] |
| PhoWhisper-small | 23,0 | 25,0 | 17,9 | +2,0 [1,4; 2,5] |
| Whisper-large-v3 | 25,2 | 26,3 | 19,8 | +1,1 [−0,4; +2,4] |

- **Theo quy tắc đã ghi:** không khoảng tin cậy nào nằm dưới 0, nên cách giải thích "nhiễu che méo" không được ủng hộ. Lợi ích của việc trộn đến từ **phần tiếng nói được trả lại**. Thêm nhiễu ở mức 50% còn hại nhiều hơn (+3,9 và +5,7).
- Đối chứng: thêm cùng lượng nhiễu vào giọng sạch làm WER tăng 0,6 và 0,9 điểm, tức nhiễu này không tự làm giảm WER.
- Độ đúng thanh (C) giảm 3,7 điểm so với DPDFNet2 nhưng vẫn cao hơn tín hiệu nhiễu 8,2 điểm.
- Kiểm tra: 4 trên 2.000 đoạn có nhiễu thêm vào tương quan trên 0,1 với nhiễu gốc (hai câu bốc trúng cùng bản ghi nhiễu); nhiễu vẫn không chứa tiếng nói của câu. Chép lại 200 đoạn cũ: PhoWhisper và Whisper-large giống hệt 200/200; Zipformer giống 178/200 do CPU khác nhau, nhưng tổng lỗi gần như không đổi (495 so với 493).

## 13. Bản trộn 25% và 75% với Whisper-large-v3 [C: thăm dò; cách đọc kết quả ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 4. Số: `results/mechanism/large75_stats.txt`; bản chép lời: `results/mechanism/large75/`. Mã: `code/large75_ana.py`; đếm lại độc lập trong `scripts/verify_results.py`.

| WER so với tín hiệu nhiễu (điểm) | Trộn 25% | Trộn 50% | Trộn 75% | DPDFNet2 |
|---|---|---|---|---|
| Zipformer | −0,5 [−0,7; −0,3] | −0,5 [−0,8; −0,3] | 0,0 [−0,4; +0,3] | +3,4 |
| PhoWhisper-small (fp16) | −1,0 [−1,3; −0,7] | −1,6 [−2,0; −1,2] | −0,8 [−1,4; −0,3] | +4,2 |
| Whisper-large-v3 | −0,6 [−1,5; +0,1] | −0,7 [−2,1; +0,7] | −0,1 [−1,8; +1,6] | +5,3 |

- **Theo quy tắc đã ghi:** WER của Whisper-large-v3 trên bản trộn 75% không cao hơn tín hiệu nhiễu, nên lời khuyên giữ lại ít nhất một phần tư tín hiệu gốc không phải giới hạn ở hai hệ nhận dạng tiếng Việt. Khoảng tin cậy của mô hình này rộng.
- **Cảnh báo:** số trung bình che mất một khác biệt. Với tiếng nhiều người nói, Zipformer đã thiệt ở bản trộn 75%: +0,8 [0,3; 1,4], riêng 0 dB là +1,3 [0,4; 2,3]. Bản trộn 50% không làm tăng WER ở điều kiện nào với hai hệ nhận dạng tiếng Việt. Vì vậy bài khuyên dùng bản trộn 50%.
- Zipformer chép lại trên máy Kaggle: 10.007 trên 10.500 bản chép giống hệt; WER lệch nhiều nhất 0,04 điểm. Loại CPU không ảnh hưởng đến kết luận nào.

## 14. Hai phần của bản trộn 75%: riêng nhiễu gốc KHÔNG có ích, tiếng nói mới có ích (M6) [A; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 5. Số: `results/mechanism/split_stats.txt`; bản chép lời: `results/mechanism/split/`. Mã: `code/split_ana.py`; đếm lại độc lập trong `scripts/verify_results.py`.

Vì sao phải làm: M5 dùng nhiễu của *câu khác*. Nhiễu quay lại cùng bản trộn là nhiễu *gốc*, to nhất đúng ở chỗ mô hình khử nhiễu phải xóa nhiều nhất, nên về lý thuyết nó có thể che méo tốt hơn. M5 chưa loại trừ khả năng này. Ở đây tín hiệu nhiễu được tách thành tiếng nói và nhiễu, rồi mỗi lần chỉ thêm một phần tư của một trong hai vào đầu ra DPDFNet2.

| WER (%), gộp 4 điều kiện nhiễu | Nhiễu | DPDFNet2 | Trộn 75% | Chỉ thêm nhiễu | Chỉ thêm tiếng nói |
|---|---|---|---|---|---|
| Zipformer | 12,0 | 15,4 | 12,0 | 19,4 | 6,4 |
| PhoWhisper-small (fp16) | 18,8 | 23,0 | 17,9 | 28,9 | 8,7 |
| Whisper-large-v3 | 19,9 | 25,2 | 19,8 | 30,9 | 10,2 |

| So với DPDFNet2 (điểm) | Chỉ thêm nhiễu | Chỉ thêm tiếng nói |
|---|---|---|
| Zipformer | +4,0 [3,6; 4,5] | −9,0 [−10,3; −7,8] |
| PhoWhisper-small (fp16) | +5,9 [5,3; 6,5] | −14,3 [−15,7; −12,9] |
| Whisper-large-v3 | +5,7 [4,2; 7,2] | −15,1 [−17,2; −13,2] |

- **Theo quy tắc đã ghi:** WER khi chỉ thêm nhiễu không thấp hơn DPDFNet2 ở hệ nhận dạng nào, nên câu "trộn có ích nhờ phần tiếng nói được trả lại" giữ nguyên. Nó còn cao hơn rõ rệt ở cả ba hệ nhận dạng. Không điều kiện nào cho thấy nhiễu có ích.
- Phần nhiễu trong bản trộn có hại: bản trộn 75% kém bản chỉ thêm tiếng nói 5,6; 9,2 và 9,7 điểm.
- **Giới hạn:** muốn chỉ thêm tiếng nói thì phải có bản ghi sạch. Đây là phép phân tích, không phải phương pháp dùng được trong thực tế.
- Kiểm tra: chép lại các đoạn đã biết cho kết quả giống hệt ở 378 trên 400 đoạn (Zipformer), 398 trên 400 (PhoWhisper) và 400 trên 400 (Whisper-large-v3). Dùng bản chép DPDFNet2 mới của Zipformer thì kết quả không đổi (+4,0 [3,5; 4,5]).

## 15. Huấn luyện chung: cổng trộn học được không hơn bản trộn 50%; tinh chỉnh chỉ giảm một nửa tác hại (J1 đến J4) [A; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 3, 6 và 7. Số: `results/mechanism/joint_stats.txt`; bản chép lời, nhật ký huấn luyện: `results/mechanism/joint/run0` đến `run2`. Mã: `kaggle/joint_body.py`, `code/joint_ana.py`; đếm lại độc lập trong `scripts/verify_results.py`.

Câu hỏi: (1) học tỷ lệ trộn qua hệ nhận dạng có hơn tỷ lệ cố định 50% không; (2) tác hại của khử nhiễu có hết khi hệ nhận dạng đã được huấn luyện trên tiếng nói khử nhiễu không. Mỗi biến thể huấn luyện 3 lần với hạt giống khác nhau; số dưới đây là trung bình, trong ngoặc tròn là từng lượt.

| WER (%), gộp 4 điều kiện nhiễu | Sạch | Nhiễu | DPDFNet2 | Trộn 50% | Cổng (nhận dạng) | Cổng (nhận dạng + thanh) | Cổng của `jfull` |
|---|---|---|---|---|---|---|---|
| Zipformer (chưa từng dùng khi huấn luyện) | 4,9 | 12,0 | 15,4 | 11,5 | 11,5 | 11,7 | 11,5 |
| PhoWhisper bản phát hành | 5,0 | 18,8 | 23,0 | 17,2 | 17,4 | 17,7 | 17,3 |
| Whisper-large-v3 (chỉ lượt 0) | 7,3 | 19,9 | 25,2 | 19,2 | 18,7 | 18,4 | – |
| PhoWhisper, tinh chỉnh trên sạch + nhiễu (`ftn`) | 4,7 | 16,5 | 20,9 | 15,2 | – | – | – |
| PhoWhisper, tinh chỉnh trên sạch + nhiễu + DPDFNet2 (`fte`) | 4,9 | 16,9 | 18,7 | 14,9 | – | – | – |
| PhoWhisper, huấn luyện cùng cổng trộn (`jfull`) | 4,8 | 16,7 | – | – | – | – | 15,0 |
| Độ đúng thanh (C) | 83,5 | 64,0 | 75,9 | 71,1 | 70,0 | 72,6 | 69,3 |

- **J1, cổng học theo nhận dạng so với trộn 50%:** PhoWhisper +0,2 [0,0; +0,5] (+0,5; +0,1; +0,1), Zipformer 0,0 [−0,1; +0,1] (0,0; 0,0; 0,0). Kết luận theo quy tắc: không hơn bản trộn cố định, kể cả với chính hệ nhận dạng dùng để huấn luyện nó. Whisper-large-v3 (một lượt): −0,5 [−1,6; +0,4].
- **J2, thanh so với trộn 50%:** cổng nhận dạng −1,1 [−1,4; −0,8] (−1,0; −1,4; −0,9) (C), −1,1 [−1,4; −0,8] (−0,9; −1,4; −1,1) (A); cổng nhận dạng + thanh +1,6 [+1,2; +1,9] (+1,5; +2,1; +1,2) (C), +1,3 [+1,0; +1,6] (+1,1; +1,8; +0,9) (A).
- Cổng nhận dạng + thanh làm WER **tăng** so với trộn 50%: PhoWhisper +0,5 [+0,3; +0,8] (+0,6; +0,5; +0,5), Zipformer +0,2 [0,0; +0,3] (+0,3; +0,2; +0,1). **Quy tắc đề xuất phương pháp không đạt với cả hai cổng.**
- Hai mục tiêu kéo ngược nhau: từ mức xuất phát 50%, tỷ lệ trung bình của tín hiệu đã khử nhiễu giảm còn 44% (43; 43; 45) khi chỉ học nhận dạng và tăng lên 62% (61; 65; 61) khi thêm mục tiêu thanh.
- **J3, PhoWhisper đã tinh chỉnh trên tiếng nói khử nhiễu, DPDFNet2 trừ nhiễu:** +1,7 [+1,0; +2,4] (+1,9; +1,5; +1,7), so với +4,2 [+3,5; +5,0] trước khi tinh chỉnh và +4,4 [+3,7; +5,0] (+4,1; +4,5; +4,5) khi chỉ tinh chỉnh trên tiếng nói nhiễu. Theo quy tắc: tác hại không chỉ là chuyện huấn luyện. Mức giảm so với bản phát hành là thật (thăm dò): −2,5 [−3,2; −1,8] (−2,3; −2,7; −2,5). Theo điều kiện: nhiều người nói 0 dB +5,1 [+2,4; +7,5] (trước: +9,9); nhiều người nói 5 dB +2,5 [+1,5; +3,7] (trước: +3,9); môi trường 0 dB −0,8 [−1,5; −0,1] (trước: +1,8); môi trường 5 dB +0,1 [−0,4; +0,6] (trước: +1,3). Tức là trong nhiễu môi trường ở 0 dB, hệ đã tinh chỉnh nghe tín hiệu khử nhiễu còn tốt hơn nghe tín hiệu nhiễu; so với hệ chỉ tinh chỉnh trên nhiễu (`ftn` nghe tín hiệu nhiễu) thì: nhiều người nói 0 dB +6,2 [+4,2; +8,3]; nhiều người nói 5 dB +2,6 [+1,5; +3,8]; môi trường 0 dB −0,6 [−1,5; +0,2]; môi trường 5 dB +0,4 [−0,1; +0,9] (gộp: +2,2 [+1,5; +2,8] (+1,7; +2,4; +2,4)).
- **J4, huấn luyện cùng cổng trộn so với tinh chỉnh trên tiếng nói nhiễu, mỗi hệ nghe đầu vào của mình:** −1,5 [−1,9; −1,1] (−1,9; −1,3; −1,2). Theo quy tắc: khử nhiễu có mang lại thứ mà huấn luyện trên nhiễu không có. Nhưng phần lợi này đến từ việc trộn: bản trộn 50% cố định cho hệ `ftn` mức lợi −1,3 [−1,7; −0,9] (−1,7; −1,2; −1,0), cho hệ `fte` −2,1 [−2,7; −1,6] (−1,8; −2,5; −2,0); `jfull` không hơn hai hệ đó khi chúng nghe bản trộn 50% (−0,2 [−0,4; 0,0] (−0,2; −0,2; −0,2) và +0,2 [0,0; +0,4] (+0,1; +0,3; +0,1); thăm dò).
- Trộn 50% tốt hơn dùng toàn bộ đầu ra DPDFNet2 ở mọi hệ: Zipformer −3,9 [−4,4; −3,4], PhoWhisper −5,8 [−6,4; −5,2], Whisper-large-v3 −6,0 [−7,8; −4,2], `ftn` −5,7 [−6,2; −5,1] (−5,8; −5,7; −5,5), `fte` −3,8 [−4,4; −3,2] (−3,7; −4,0; −3,7).
- Kiểm tra độ vững (thăm dò), giới hạn số lỗi của mỗi đoạn ở số từ của nó để chữ bịa không quyết định kết quả: J1 PhoWhisper +0,2 [0,0; +0,4] (+0,2; +0,2; +0,1); J3 +1,9 [+1,4; +2,4] (+1,7; +1,9; +2,0); J4 −1,3 [−1,6; −1,1] (−1,5; −1,3; −1,2). Kết luận không đổi.
- **Cạnh bản trộn 75% (bổ sung 4):** bản trộn 75% là điểm cố định giữ được nhiều lợi ích về thanh hơn. So với nó, cổng nhận dạng có WER thấp hơn (Zipformer −0,5 [−0,8; −0,3] (−0,5; −0,5; −0,5), PhoWhisper −0,5 [−0,9; −0,1] (−0,3; −0,6; −0,7)) nhưng thanh kém hơn (−4,4 [−4,9; −4,0] (−4,4; −4,7; −4,2), C); cổng nhận dạng + thanh cũng vậy (WER: Zipformer −0,3 [−0,5; −0,2] (−0,3; −0,3; −0,4), PhoWhisper −0,2 [−0,6; +0,1] (−0,2; −0,2; −0,3); thanh −1,8 [−2,1; −1,4] (−1,9; −1,2; −2,2)). Không cổng nào vừa hơn về WER vừa không kém về thanh so với một điểm cố định.
- **Chép lời lần hai (bổ sung 4):** Zipformer 8 bit cho kết quả hơi khác giữa các loại CPU, nên các tín hiệu đã biết được chép lời lại trên cùng máy với đầu ra của cổng. WER của lần hai: sạch 4,9, nhiễu 12,1, DPDFNet2 15,4, trộn 50% 11,5 (lần đầu: 4,9; 12,0; 15,4; 11,5). Mọi phép so cổng với bản trộn ở trên dùng bản chép cùng máy.
- **Dự đoán ghi trước và kết quả:** J1 dự đoán thấp hơn ở PhoWhisper: sai. J3 dự đoán lớn hơn 0 nhưng nhỏ hơn trước: đúng. J4 dự đoán chứa 0: sai.
- **Giới hạn:** một hệ nhận dạng được huấn luyện (PhoWhisper-small), một mô hình khử nhiễu (DPDFNet2), 3 lượt mỗi biến thể. PhoWhisper đã biết các câu huấn luyện của VIVOS; FLEURS không có nhãn người nói nên có thể trùng người nói với tập kiểm tra.
- **Ghi chú kỹ thuật:** (a) các biến thể chạy trong hai notebook mỗi lượt. (b) Nửa sau của lượt 0 dừng giữa chừng ở bước áp dụng cổng trộn: một câu kiểm tra dài 42 giây, mã chỉ nhận tới 30 giây. Sửa xong thì chạy lại; cổng đã huấn luyện xong được dùng tiếp sau khi kiểm tra sai số trên tập phát triển đúng bằng số đã lưu. Trước khi sửa chỉ mới thấy sai số trên tập phát triển trong nhật ký, chưa xem kết quả nào trên tập kiểm tra. (c) Số đoạn huấn luyện thật là 6.795 và phát triển là 238 (kế hoạch: 6.834 và 240), vì script bỏ các bản ghi dài hơn 20 giây đúng như bộ lọc đã ghi. (d) Với PhoWhisper, mỗi lượt giải mã lại 200 đoạn trộn 50% đã biết: đúng lời cũ ở 200 trên 200 đoạn, cả ba lượt.

## 16. Hệ nhận dạng đọc cả hai tín hiệu: KHÔNG hơn bản trộn 50% cố định (J5, J6) [A; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 8 và phần "Reading rules". PhoWhisper-small tinh chỉnh 1.000 bước, 3 lượt (hạt giống 0 đến 2), kiểm tra trên 500 câu × 4 điều kiện nhiễu. File: `results/mechanism/two_stats.txt`, dữ liệu thô ở `results/mechanism/two/`.

WER (%), trung bình 3 lượt. Mốc so sánh: `fte` (tinh chỉnh trên tiếng nói sạch, nhiễu, đã khử nhiễu) nghe bản trộn 50% cố định = 14,85.

| Mô hình | Sạch | Tín hiệu nhiễu ở cả hai luồng | Nhiễu + DPDFNet2 | J5: so với mốc, khoảng 97,5% | Từng lượt |
|---|---|---|---|---|---|
| `dual`, hợp nhất sớm | 5,04 | 17,75 | 16,07 | **+1,22** [+0,78; +1,72] | +1,20; +1,49; +0,97 |
| `late`, hợp nhất muộn | 4,82 | 16,53 | 15,07 | +0,22 [−0,18; +0,67] | +0,26; +0,01; +0,38 |

- **J5 không đạt** với cả hai kiến trúc, đúng như dự đoán ghi trước. Hợp nhất sớm kém hơn bản trộn cố định ở cả ba lượt và ở cả bốn điều kiện nhiễu; hợp nhất muộn ngang bằng.
- **J6 đạt so với chính mô hình đó khi hai luồng đều là tín hiệu nhiễu:** −1,68 [−2,25; −1,13] và −1,46 [−1,93; −1,02]. Vậy cả hai mô hình có dùng được tín hiệu đã khử nhiễu.
- So với `ftn` (tinh chỉnh trên sạch và nhiễu) nghe tiếng nói nhiễu: hợp nhất sớm −0,44 [−1,02; +0,14] (chưa rõ), hợp nhất muộn −1,44 [−1,93; −0,96].
- Giá phải trả trên tiếng nói sạch: hợp nhất sớm +0,33 [+0,13; +0,54]; hợp nhất muộn +0,11 [−0,04; +0,28].
- **Cách hiểu:** đọc cả hai tín hiệu mang lại đúng mức lợi mà phép trộn 50% đơn giản đã cho (khoảng 1,5 điểm). Không cần kiến trúc phức tạp hơn. Các bài báo thấy hệ hai luồng tốt hơn thường so với mốc *chỉ nghe tín hiệu đã khử nhiễu* và huấn luyện lâu hơn, nên kết quả này không bác bỏ chúng.
- Huấn luyện 4.000 bước (bổ sung 9) và đối chứng `ftm`, tinh chỉnh trên chính bản trộn 50% (bổ sung 10, J7): mục 19.

## 17. Lặp lại trên ViMD theo ba vùng, và trên bản ghi có nhiễu tự nhiên [A; tiêu chí ghi trước]
Thiết kế: `protocol_replication.md`. File: `results/replication/rep_stats.txt`, dữ liệu thô cùng thư mục. ViMD: lời phỏng vấn người dân, cắt từ chương trình của đài ở 63 tỉnh thành (trước khi sáp nhập năm 2025). Khoảng tin cậy 95%, bootstrap theo bản ghi (mỗi người nói một bản).

**Tập có trộn nhiễu:** 300 bản ghi, ngưỡng SNR cuối cùng T = 20 dB. Bắc 100 bản ghi, 25 tỉnh, 29 nữ, SNR ước lượng 20,0 đến 41,8 dB (trung vị 27,5); Trung 100, 19, 33, 20,0 đến 48,8 (32,0); Nam 100, 19, 34, 20,2 đến 97,4 (26,4). Không bản ghi nào thiếu âm tiết dùng được.

Độ đúng thanh, bộ phân loại C đã chốt (%), gộp bốn điều kiện nhiễu:

| Vùng | Sạch | Nhiễu | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|---|
| Tất cả | 61,3 | 47,6 | +4,4 [+3,8; +5,0] | +8,9 [+8,1; +9,8] | +5,3 [+4,9; +5,8] |
| Bắc | 58,8 | 45,8 | +4,7 [+3,5; +5,8] | +8,6 [+7,2; +10,1] | +4,8 [+4,1; +5,6] |
| Trung | 56,6 | 45,8 | +2,9 [+1,8; +4,0] | +7,1 [+5,6; +8,6] | +4,4 [+3,7; +5,2] |
| Nam | 68,5 | 51,2 | +5,6 [+4,5; +6,6] | +11,0 [+9,6; +12,4] | +6,7 [+5,9; +7,6] |

WER (%), gộp bốn điều kiện nhiễu:

| Hệ nhận dạng | Vùng | Sạch | Nhiễu | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|---|---|
| Zipformer | Tất cả | 11,0 | 18,8 | +6,1 [+5,4; +6,8] | +4,3 [+3,8; +4,8] | −0,8 [−1,1; −0,5] |
| Zipformer | Bắc | 9,3 | 18,2 | +6,2 [+5,2; +7,3] | +4,7 [+3,9; +5,6] | −0,6 [−1,2; 0,0] |
| Zipformer | Trung | 13,2 | 21,5 | +6,9 [+5,6; +8,6] | +4,7 [+3,8; +5,7] | −1,1 [−1,7; −0,5] |
| Zipformer | Nam | 10,5 | 16,7 | +5,1 [+4,1; +6,1] | +3,5 [+2,7; +4,3] | −0,7 [−1,1; −0,3] |
| PhoWhisper | Tất cả | 15,8 | 35,9 | +9,4 [+8,7; +10,2] | +4,9 [+4,2; +5,6] | −1,9 [−2,4; −1,4] |
| PhoWhisper | Bắc | 12,8 | 32,6 | +9,6 [+8,4; +10,8] | +5,6 [+4,4; +6,7] | −1,6 [−2,2; −1,0] |
| PhoWhisper | Trung | 20,3 | 41,8 | +9,5 [+8,0; +11,0] | +5,1 [+4,0; +6,3] | −1,9 [−3,0; −1,0] |
| PhoWhisper | Nam | 14,3 | 33,5 | +9,3 [+8,0; +10,6] | +4,0 [+2,7; +5,2] | −2,1 [−2,9; −1,3] |
| Whisper-large-v3 | Tất cả | 17,8 | 37,5 | +9,6 [+7,2; +12,0] | +5,3 [+2,9; +7,5] | −3,0 [−4,6; −1,4] |
| Whisper-large-v3 | Bắc | 15,9 | 34,2 | +11,3 [+8,0; +14,9] | +7,0 [+3,7; +10,4] | −1,6 [−4,3; +0,9] |
| Whisper-large-v3 | Trung | 23,2 | 44,0 | +12,1 [+6,8; +17,7] | +4,6 [+0,1; +9,3] | −1,8 [−4,2; +0,6] |
| Whisper-large-v3 | Nam | 14,5 | 34,5 | +5,4 [+2,0; +8,8] | +4,1 [+0,2; +8,1] | −5,6 [−9,1; −2,5] |

**Không trộn thêm nhiễu** (bản ghi có SNR ước lượng thấp nhất; 150 bản ghi ViMD, trung vị 19,7 dB; 150 bản ghi FLEURS, trung vị 17,5 dB):

| Tập | Đo gì | Không xử lý | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|---|
| ViMD | Độ đúng thanh | 58,6 | +2,2 [+1,2; +3,3] | +2,1 [+1,0; +3,3] | +1,1 [+0,4; +1,8] |
| ViMD | WER Zipformer | 9,9 | +0,2 [−0,2; +0,6] | +0,4 [0,0; +0,7] | 0,0 [−0,2; +0,2] |
| ViMD | WER PhoWhisper | 14,0 | +1,7 [+0,9; +2,6] | +0,1 [−0,9; +1,1] | −0,5 [−1,0; −0,1] |
| ViMD | WER Whisper-large-v3 | 15,1 | +1,1 [−3,0; +5,2] | +1,5 [−2,7; +5,5] | +0,1 [−0,7; +1,4] |
| FLEURS | Độ đúng thanh | 85,1 | +2,7 [+1,6; +3,8] | +2,0 [+0,8; +3,1] | +1,7 [+1,0; +2,4] |
| FLEURS | WER Zipformer | 3,3 | +0,1 [0,0; +0,2] | +0,5 [+0,2; +0,8] | 0,0 [0,0; +0,1] |
| FLEURS | WER PhoWhisper | 4,0 | −0,1 [−0,3; +0,2] | −0,1 [−0,4; +0,1] | 0,0 [−0,1; +0,1] |
| FLEURS | WER Whisper-large-v3 | 3,5 | 0,0 [−0,2; +0,2] | 0,0 [−0,3; +0,2] | 0,0 [−0,2; +0,1] |

**Kết luận theo quy tắc ghi trước** (không hiệu chỉnh cho số phép thử):
- **R-H1, R-H2, R-H3 đều lặp lại được** trên cả tập. Vậy hiện tượng "thanh dễ phân loại hơn, từ khó nhận dạng hơn trên cùng tín hiệu" cũng có trên bộ dữ liệu thứ hai, với lời nói tự nhiên hơn.
- **Cả ba vùng:** mức tăng về thanh và mức tăng WER có ở cả ba vùng, với cả hai mô hình khử nhiễu và cả hai hệ nhận dạng. Lợi ích của bản trộn 50% (R-H3) thì không: với Zipformer ở miền Bắc, khoảng tin cậy chạm 0.
- **Nhiễu tự nhiên yếu:** N1 (DPDFNet2 làm thanh tăng) thấy ở cả hai nguồn. N2 (WER tăng) thấy với Zipformer ở cả hai nguồn, không thấy với PhoWhisper. N3 (bản trộn làm WER giảm) chỉ thấy với PhoWhisper trên ViMD.
- Whisper-large-v3 là phép thử phụ: cả tập thì cùng hướng; theo vùng thì lợi ích của bản trộn chỉ rõ ở miền Nam.

**Thăm dò** (`results/replication/rep_stats.txt`, `rep_extra.txt`):
- Gộp hỏi và ngã thành một thanh: mọi khoảng tin cậy về thanh vẫn trên 0, ở cả ba vùng.
- Không trộn thêm nhiễu, biến thể B (chỉ phổ mel) không thấy thanh tăng rõ: +0,3 [−0,7; +1,4] trên ViMD, +0,9 [−0,4; +2,2] trên FLEURS.
- Giới hạn WER mỗi bản ghi ở 100% gần như không đổi kết quả của PhoWhisper (+9,4; +4,9; −1,8) và Whisper-large-v3 (+8,9; +5,0; −2,0). Vậy mức tăng không phải do bịa chữ.
- Với DPDFNet2, tác hại lớn khi có tiếng nhiều người nói (Zipformer +6,9; PhoWhisper +7,6; Whisper-large-v3 +10,3) và nhỏ hơn nhiều với tạp âm môi trường (+1,7; +2,2; +0,3).

**Đối chiếu:** một kho mã công khai báo WER của PhoWhisper-small trên tập kiểm tra ViMD sạch là 11,6 / 17,0 / 14,0 (Bắc / Trung / Nam). Ở đây là 12,8 / 20,3 / 14,3 trên tập con đoạn 3 đến 15 giây: cùng thứ tự, cùng cỡ.

**Giới hạn:** vùng là nhãn của bộ dữ liệu (nhóm tỉnh), không phải phương ngữ đã kiểm chứng; bản chép lời của ViMD là kết quả nhận dạng tự động đã sửa tay; không loại trừ được việc các hệ nhận dạng đã thấy dữ liệu này khi huấn luyện.

## 18. Tách theo loại nhiễu: gộp hai loại nhiễu che mất khác biệt [C: thăm dò, thêm sau khi có người đọc độc lập góp ý]
Số: `results/mechanism/by_noise.txt`. Mã: `code/by_noise.py`. Mỗi loại nhiễu gộp 0 và 5 dB, khoảng tin cậy 95%, bootstrap theo câu, không hiệu chỉnh cho số phép so sánh.

Thay đổi độ đúng của các bộ phân loại (biến thể B, chưa từng thấy tiếng nói đã khử nhiễu), điểm; trong ngoặc tròn là phần mất do nhiễu được trả lại, %:

| Nhiễu | Mô hình | Thanh | Âm đầu | Nguyên âm | Âm cuối |
|---|---|---|---|---|---|
| tiếng nhiều người nói | GTCRN | −2,6 [−3,4; −1,8] (−12) | −11,0 [−11,9; −10,0] (−40) | −5,8 [−6,7; −5,0] (−31) | −4,7 [−5,5; −4,0] (−31) |
| tiếng nhiều người nói | DPDFNet2 | +7,1 [+5,9; +8,3] (33) | −4,7 [−5,8; −3,7] (−17) | −0,1 [−1,0; +0,9] (0) | −1,2 [−2,0; −0,3] (−8) |
| tiếng nhiều người nói | HarmoChrono | +6,7 [+5,8; +7,7] (31) | −0,3 [−1,3; +0,8] (−1) | +1,3 [+0,3; +2,2] (7) | +1,5 [+0,8; +2,2] (10) |
| tạp âm môi trường | GTCRN | +0,9 [−0,1; +1,9] (8) | −1,9 [−2,9; −0,8] (−8) | +1,8 [+0,9; +2,7] (11) | −0,4 [−1,2; +0,4] (−3) |
| tạp âm môi trường | DPDFNet2 | +2,5 [+1,1; +3,8] (21) | +3,8 [+2,8; +4,8] (16) | +7,4 [+6,4; +8,5] (45) | +3,9 [+3,0; +4,8] (32) |
| tạp âm môi trường | HarmoChrono | +3,3 [+2,1; +4,4] (28) | +0,5 [−0,6; +1,7] (2) | +2,8 [+1,8; +3,9] (17) | +2,3 [+1,4; +3,1] (19) |

Lớp cuối của bộ mã hóa, sau DPDFNet2 (bộ dò học từ tiếng nói sạch và có nhiễu), điểm:

| Hệ nhận dạng | Nhiễu | Thanh | Âm đầu | Nguyên âm | Âm cuối |
|---|---|---|---|---|---|
| Zipformer | tiếng nhiều người nói | −2,9 [−3,5; −2,3] | −6,1 [−6,8; −5,4] | −2,8 [−3,4; −2,2] | −4,6 [−5,3; −4,0] |
| Zipformer | tạp âm môi trường | +0,7 [+0,2; +1,3] | −0,3 [−1,0; +0,3] | +0,7 [+0,1; +1,2] | +0,3 [−0,3; +0,8] |
| PhoWhisper | tiếng nhiều người nói | −1,3 [−2,1; −0,5] | −7,3 [−8,0; −6,6] | −4,5 [−5,2; −3,7] | −3,7 [−4,4; −3,0] |
| PhoWhisper | tạp âm môi trường | +0,8 [+0,3; +1,3] | −2,2 [−2,7; −1,6] | −0,8 [−1,3; −0,3] | −0,5 [−1,0; −0,1] |
| Whisper-large-v3 | tiếng nhiều người nói | −2,7 [−3,4; −1,9] | −7,0 [−7,7; −6,2] | −4,7 [−5,5; −4,0] | −4,2 [−4,9; −3,5] |
| Whisper-large-v3 | tạp âm môi trường | +0,3 [−0,2; +0,7] | −1,7 [−2,3; −1,1] | −0,9 [−1,5; −0,5] | −1,0 [−1,5; −0,5] |

WER so với tín hiệu có nhiễu, điểm; cột cuối là mức tăng khi có tiếng nhiều người nói trừ mức tăng với tạp âm môi trường:

| Hệ nhận dạng | Mô hình | Tiếng nhiều người nói | Tạp âm môi trường | Chênh lệch |
|---|---|---|---|---|
| Zipformer | GTCRN | +7,7 [+6,6; +8,8] | +3,4 [+2,7; +4,1] | +4,3 [+3,1; +5,4] |
| Zipformer | DPDFNet2 | +5,4 [+4,6; +6,3] | +1,3 [+0,8; +1,7] | +4,2 [+3,3; +5,1] |
| Zipformer | HarmoChrono | +1,4 [+0,9; +2,0] | +2,6 [+2,0; +3,2] | −1,1 [−1,9; −0,4] |
| PhoWhisper fp16 | GTCRN | +13,8 [+12,4; +15,2] | +5,5 [+4,7; +6,4] | +8,2 [+6,6; +9,9] |
| PhoWhisper fp16 | DPDFNet2 | +6,9 [+5,7; +8,1] | +1,6 [+0,9; +2,2] | +5,3 [+4,1; +6,6] |
| PhoWhisper fp16 | HarmoChrono | +1,1 [+0,2; +2,0] | +3,9 [+3,2; +4,7] | −2,8 [−4,0; −1,6] |
| Whisper-large-v3 | GTCRN | +17,8 [+14,3; +21,7] | +6,1 [+4,0; +7,9] | +11,7 [+7,7; +16,0] |
| Whisper-large-v3 | DPDFNet2 | +9,9 [+6,8; +13,2] | +0,7 [−1,1; +2,1] | +9,2 [+5,8; +12,8] |
| Whisper-large-v3 | HarmoChrono | +2,2 [+0,2; +3,9] | +4,6 [+1,8; +8,1] | −2,3 [−6,3; +1,0] |

**Cách hiểu:**
- Kết quả gộp "thanh phục hồi nhiều hơn mọi loại âm đoạn" (M2) đạt theo cách tính đã chốt (theo câu; theo người nói thì chưa rõ so với nguyên âm, xem mục 10), nhưng với DPDFNet2 nó đến từ tiếng nhiều người nói. Với tạp âm môi trường, nguyên âm lấy lại 45% phần mất còn thanh 21%. Với biến thể C (có cao độ), thanh vẫn dẫn đầu ở cả hai loại nhiễu (62% so với 49% của nguyên âm, tạp âm môi trường).
- Tác hại với âm đầu có hai phần. Khi có tiếng nhiều người nói, một phần đã nằm trong tín hiệu (bộ dò âm đầu −4,7 [−5,8; −3,7]). Với tạp âm môi trường, tín hiệu lại rõ âm đầu hơn (+3,8 [+2,8; +4,8]) mà âm đầu vẫn giảm trong hai bộ mã hóa Whisper: phần này nảy sinh trong hệ nhận dạng. Câu trước đây trong bài, "các bộ dò không thấy phần nào mất rõ ngay trong tín hiệu", chỉ đúng khi gộp, và đã được sửa.
- Bên trong hệ nhận dạng, DPDFNet2 làm thanh giảm ở cả ba hệ khi có tiếng nhiều người nói và chỉ nhích lên (nhiều nhất 0,8 điểm) với tạp âm môi trường.
- Phép kiểm tra đã ghi trong bổ sung 1 mà bản thảo quên báo cáo: bộ dò được học thêm trên tiếng nói đã khử nhiễu cũng không thấy thanh rõ hơn (−0,8 [−1,2; −0,4], −0,3 [−0,8; +0,2], −0,8 [−1,2; −0,3]) và vẫn thấy âm đầu mất nhiều (−2,9 [−3,3; −2,4], −3,8 [−4,3; −3,3], −3,5 [−4,0; −3,0]; Zipformer, PhoWhisper, Whisper-large-v3).
- WER tăng nhiều hơn khi có tiếng nhiều người nói với GTCRN và DPDFNet2; với HarmoChrono thì không.

## 19. Huấn luyện dài gấp 4 (4.000 bước) và đối chứng tinh chỉnh trên chính bản trộn (J3, J5, J6, J7) [A; tiêu chí ghi trước]
Thiết kế: `protocol_mechanism.md`, bổ sung 9 (kèm phần thêm về J3), bổ sung 10 và các quy tắc đọc kết quả. File: `results/mechanism/long_stats.txt` (4.000 bước và mọi so sánh giữa hai mức), `two_stats.txt` (1.000 bước). PhoWhisper-small, 3 lượt huấn luyện mỗi mô hình, 500 câu, gộp bốn điều kiện nhiễu.

Quyết định chạy được đưa ra lúc 10:55 UTC ngày 24/12, trước khi kết quả 1.000 bước của hệ hai luồng được tải về hay xem. Phép kiểm tra khởi đầu đã hẹn trước đều đạt: cả 15 lượt 4.000 bước bắt đầu giống hệt lượt 1.000 bước cùng hạt giống. Không lượt nào bỏ sót bước cập nhật.

WER (%), trung bình các lượt:

| Mô hình | 1.000 bước: sạch | nhiễu | DPDFNet2 | trộn 50% / hai luồng | 4.000 bước: sạch | nhiễu | DPDFNet2 | trộn 50% / hai luồng |
|---|---|---|---|---|---|---|---|---|
| `ftn`: sạch, nhiễu | 4,71 | 16,51 | 20,88 | 15,23 | 4,77 | 16,26 | 20,81 | 15,34 |
| `fte`: sạch, nhiễu, DPDFNet2 | 4,94 | 16,95 | 18,67 | 14,85 | 5,12 | 17,07 | 18,21 | 15,27 |
| `ftm`: sạch, trộn 50% | 4,87 | 16,54 | 20,19 | 14,93 | 4,93 | 16,73 | 19,74 | 14,99 |
| `dual`: hợp nhất sớm | 5,04 | 17,75 | – | 16,07 | 4,97 | 17,62 | – | 15,78 |
| `late`: hợp nhất muộn | 4,82 | 16,53 | – | 15,07 | 5,06 | 16,46 | – | 14,99 |

(Cột "nhiễu" của `dual` và `late`: tín hiệu nhiễu ở cả hai luồng.)

**J5, J7: hệ hai luồng trừ đi mốc chỉ nghe bản trộn 50%** (khoảng tin cậy 97,5%):

| So sánh | 1.000 bước | Từng lượt | 4.000 bước | Từng lượt |
|---|---|---|---|---|
| hợp nhất sớm − `fte` (J5) | +1,22 [+0,78; +1,72] | +1,20; +1,49; +0,97 | +0,51 [−0,23; +1,13] | +1,18; +0,06; +0,29 |
| hợp nhất sớm − `ftm` (J7) | +1,15 [+0,69; +1,66] | +1,26; +1,33; +0,85 | +0,79 [+0,26; +1,34] | +1,38; +0,42; +0,57 |
| hợp nhất muộn − `fte` (J5) | +0,22 [−0,18; +0,67] | +0,26; +0,01; +0,38 | −0,28 [−0,82; +0,16] | −0,27; +0,22; −0,80 |
| hợp nhất muộn − `ftm` (J7) | +0,14 [−0,22; +0,57] | +0,32; −0,15; +0,26 | 0,00 [−0,40; +0,37] | −0,06; +0,58; −0,52 |

**J3 (tinh chỉnh trên tiếng nói khử nhiễu có xóa được tác hại không):** với `fte`, WER trên đầu ra DPDFNet2 trừ WER trên tiếng nói nhiễu là +1,72 [+1,03; +2,42] sau 1.000 bước và +1,14 [+0,52; +1,71] sau 4.000 bước; mức thay đổi −0,57 [−1,22; +0,03].
Với cùng mô hình, bản trộn 50% trừ DPDFNet2: −3,81 [−4,40; −3,25] và −2,94 [−3,46; −2,32].

**J6 (có dùng tín hiệu đã khử nhiễu không), 4.000 bước:** hợp nhất sớm: so với hai luồng đều nhiễu −1,84 [−2,39; −1,31], so với `ftn` nghe tiếng nói nhiễu −0,48 [−0,95; 0,00], giá trên tiếng nói sạch +0,20 [−0,04; +0,44]; hợp nhất muộn: so với hai luồng đều nhiễu −1,47 [−1,85; −1,09], so với `ftn` nghe tiếng nói nhiễu −1,27 [−1,63; −0,87], giá trên tiếng nói sạch +0,29 [+0,10; +0,49].

**Huấn luyện thêm làm gì** (4.000 trừ 1.000 bước, 95%): `ftn` trên đầu vào của nó −0,25 [−0,61; +0,08], trên tiếng nói sạch +0,06 [−0,17; +0,31]; `fte` trên đầu vào của nó +0,42 [+0,02; +1,01], trên tiếng nói sạch +0,18 [−0,07; +0,45]; `ftm` trên đầu vào của nó +0,06 [−0,25; +0,43], trên tiếng nói sạch +0,06 [−0,18; +0,31]; `dual` trên đầu vào của nó −0,29 [−0,75; +0,17], trên tiếng nói sạch −0,07 [−0,34; +0,17]; `late` trên đầu vào của nó −0,08 [−0,50; +0,34], trên tiếng nói sạch +0,24 [0,00; +0,49].

`ftm` trừ `fte`, đều trên bản trộn 50%, 1.000 bước: +0,07 [−0,13; +0,29]; `ftm` trừ `ftn` trên tiếng nói sạch: +0,16 [+0,01; +0,32].

`ftm` trừ `fte`, đều trên bản trộn 50%, 4.000 bước: −0,28 [−0,85; +0,18]; `ftm` trừ `ftn` trên tiếng nói sạch: +0,16 [−0,01; +0,33].

**Kết luận theo quy tắc ghi trước:**
- **J5 và J7 không đạt:** không kiểu hai luồng nào hơn bản trộn 50% cố định. So với `fte`, hợp nhất sớm kém hơn ở mức 1.000 bước và không khác biệt rõ ở mức 4.000 bước; hợp nhất muộn không khác biệt ở cả hai mức. So với `ftm`, hợp nhất sớm kém hơn ở cả hai mức, hợp nhất muộn ngang bằng. Khuyến nghị dùng bản trộn 50% giữ nguyên, kể cả khi huấn luyện lâu gấp bốn.
- **J3:** huấn luyện lâu gấp bốn cũng không xóa được tác hại của tín hiệu đã khử nhiễu, và bản trộn vẫn tốt hơn tín hiệu đó ở mức 4.000 bước.
- **Thay đổi của J5 từ 1.000 lên 4.000 bước** (97,5%): hợp nhất sớm −0,71 [−1,53; −0,04], cùng dấu ở cả ba lượt; hợp nhất muộn −0,50 [−1,28; +0,12]. Khoảng cách của hợp nhất sớm hẹp lại, nhưng chưa thể nói nó tốt hơn nhờ huấn luyện lâu hơn: ở 4.000 bước nó vẫn kém `fte` 1.000 bước 0,93 điểm [+0,46; +1,46]. Hơn một nửa mức hẹp lại là do `fte` kém đi trên bản trộn (+0,42 [+0,02; +1,01]), điều mà tiêu chí ghi trước gọi là quá khớp.
- **Giá trên tiếng nói sạch** (chỉ xét khoảng tin cậy): hợp nhất sớm ở 1.000 bước (+0,33 [+0,13; +0,54]), hợp nhất muộn ở 4.000 bước (+0,29 [+0,10; +0,49]), `ftm` ở 1.000 bước (+0,16 [+0,01; +0,32], một trong ba lượt trái dấu).
- **So với dự đoán ghi trước.** Đúng: J5 ở 4.000 bước chứa 0 với cả hai kiểu; J3 vẫn trên 0; bản trộn vẫn tốt hơn tín hiệu đã khử nhiễu; `ftm` cách `fte` dưới nửa điểm và khoảng tin cậy chứa 0; `ftn` và `fte` thay đổi dưới một điểm (cả khoảng tin cậy của `ftn` nằm trong −1 đến +1, của `fte` thì chạm +1,01). Đúng một phần: J3 được dự đoán là gần mức 1.000 bước, thực tế thấp hơn 0,57 điểm nhưng mức thay đổi chưa rõ. Sai: J7 của hợp nhất sớm được dự đoán là chứa 0, thực tế nằm trên 0 ở cả hai mức.

**Cách hiểu:**
- Tín hiệu đã khử nhiễu có ích cho hệ nhận dạng khi đi kèm tín hiệu nhiễu (J6), nhưng một phép cộng đơn giản hai tín hiệu đã cho mức lợi không kém. Chưa thấy mạng hai luồng, vốn nặng hơn, lấy thêm được gì.
- Nếu muốn tinh chỉnh, tinh chỉnh trên chính bản trộn (`ftm`) cho WER gần như không đổi giữa hai mức huấn luyện (14,93% và 14,99%). So với `fte` thì chưa thấy khác biệt rõ.
- Thăm dò: khi giới hạn WER mỗi câu ở 100%, hợp nhất sớm vẫn kém `fte` ở 4.000 bước (+0,51 [+0,17; +0,84], khoảng 97,5%). Vậy chữ "không còn rõ" ở trên một phần do vài câu bị bịa chữ làm khoảng tin cậy rộng ra.
- Giới hạn: 4.000 bước là nghe lại cùng 12,9 giờ tiếng nói nhiều vòng hơn, không phải có thêm dữ liệu; mới thử một hệ nhận dạng và một mô hình khử nhiễu.

## 20. Can thiệp vào tín hiệu, cao độ so với bản sạch, nhiễu chưa gặp, nhiễu tự nhiên [A cho phép kiểm tra đã đạt; tiêu chí ghi trước]

Viết sau bản phản biện ngày 25/12/2026 (`06_review_response.md`). Thiết kế và cách đọc kết quả nằm trong `protocol_intervention.md`, commit trước khi chạy. Khoảng tin cậy 95% lấy mẫu lại theo người nói (VIVOS), theo câu (FLEURS), theo video (ViCocktail). Mọi con số lấy từ `results/intervention/iv_stats.json`; tính lại bằng `code/iv_counts.py` rồi `code/iv_ana.py`.

### 26 phép kiểm tra đã chốt trước

| Mã | Dự đoán | Hệ hoặc mô hình | Kết quả (điểm) | p sau Holm | Đạt? |
|---|---|---|---|---|---|
| A1 | Chỉ khử nhiễu âm đầu làm WER tăng | Zipformer | +2,38 [+1,93; +2,84] | 0,0026 | đạt |
| A2 | Âm đầu thiệt hơn phần vần dài bằng nó | Zipformer | +1,18 [+0,83; +1,54] | 0,0026 | đạt |
| A1 | Chỉ khử nhiễu âm đầu làm WER tăng | PhoWhisper | +4,42 [+3,74; +5,05] | 0,0026 | đạt |
| A2 | Âm đầu thiệt hơn phần vần dài bằng nó | PhoWhisper | +2,08 [+1,54; +2,61] | 0,0026 | đạt |
| B1 | San phẳng cao độ làm WER tăng | Zipformer | +20,99 [+19,42; +22,64] | 0,0026 | đạt |
| B2 | Khử nhiễu vẫn làm WER tăng khi hai tín hiệu mang cùng cao độ sạch | Zipformer | +2,59 [+2,00; +3,17] | 0,0026 | đạt |
| B3 | Đường bao phổ sạch giúp nhiều hơn nguồn giọng sạch | Zipformer | +8,48 [+7,13; +9,93] | 0,0026 | đạt |
| B1 | San phẳng cao độ làm WER tăng | PhoWhisper | +24,87 [+23,31; +26,47] | 0,0026 | đạt |
| B2 | Khử nhiễu vẫn làm WER tăng khi hai tín hiệu mang cùng cao độ sạch | PhoWhisper | +3,24 [+2,33; +4,17] | 0,0026 | đạt |
| B3 | Đường bao phổ sạch giúp nhiều hơn nguồn giọng sạch | PhoWhisper | +14,14 [+12,63; +15,71] | 0,0026 | đạt |
| C1 | Cao độ tiến gần hơn tới bản sạch (CREPE) | GTCRN | +2,09 [+1,72; +2,47] | 0,0026 | đạt |
| C1 | Cao độ tiến gần hơn tới bản sạch (CREPE) | DPDFNet2 | +8,83 [+7,90; +9,88] | 0,0026 | đạt |
| C2 | Cao độ tiến gần hơn tới bản sạch (Praat) | GTCRN | +12,76 [+11,25; +14,27] | 0,0026 | đạt |
| C2 | Cao độ tiến gần hơn tới bản sạch (Praat) | DPDFNet2 | +21,73 [+19,17; +24,27] | 0,0026 | đạt |
| D1 | Thanh dễ phân loại hơn, nhiễu chưa gặp | GTCRN | +4,99 [+4,09; +5,90] | 0,0026 | đạt |
| D1 | Thanh dễ phân loại hơn, nhiễu chưa gặp | DPDFNet2 | +12,79 [+11,29; +14,26] | 0,0026 | đạt |
| D2 | Thanh phục hồi nhiều hơn âm đầu, nhiễu chưa gặp | DPDFNet2 | +34,09 [+26,75; +41,09] | 0,0026 | đạt |
| E1 | PhoWhisper chọn đúng âm đầu ít đi | PhoWhisper | −1,53 [−1,83; −1,23] | 0,0026 | đạt |
| E2 | Thanh thay đổi tốt hơn âm đầu khi chọn | PhoWhisper | +1,31 [+1,02; +1,59] | 0,0026 | đạt |
| F1 | Nhiễu càng yếu, WER tăng càng ít | Zipformer | +4,01 [+2,98; +5,02] | 0,0026 | đạt |
| F1 | Nhiễu càng yếu, WER tăng càng ít | PhoWhisper | +5,41 [+4,12; +6,71] | 0,0026 | đạt |
| G1 | Bản trộn 75% không thua tín hiệu có nhiễu quá 1 điểm (ViMD) | Zipformer | +0,19 [−0,19; +0,56] | 0,0026 | đạt |
| G1 | Bản trộn 75% không thua tín hiệu có nhiễu quá 1 điểm (ViMD) | PhoWhisper | −1,33 [−1,92; −0,78] | 0,0026 | đạt |
| G1 | Bản trộn 75% không thua tín hiệu có nhiễu quá 1 điểm (ViMD) | Whisper-large-v3 | −0,48 [−1,63; +0,68] | 0,0107 | đạt |
| V1 | WER tăng trên nhiễu tự nhiên (ViCocktail) | Zipformer | +0,62 [+0,34; +1,07] | 0,0026 | đạt |
| V1 | WER tăng trên nhiễu tự nhiên (ViCocktail) | PhoWhisper | +0,82 [+0,45; +1,44] | 0,0026 | đạt |

### A. Phần nào của âm tiết làm mất từ? (DPDFNet2, WER %)

Đạt với cả hai hệ nhận dạng tiếng Việt. Khi chỉ âm đầu được khử nhiễu, WER đã tăng 2,4 điểm với Zipformer (1,9 đến 2,8) và 4,4 điểm với PhoWhisper (3,7 đến 5,0). Khi chỉ một đoạn vần dài đúng bằng âm đầu được khử nhiễu, WER chỉ tăng 1,2 điểm với Zipformer và 2,3 điểm với PhoWhisper. Vậy với cùng thời lượng, khử nhiễu âm đầu làm mất nhiều từ hơn khử nhiễu vần: chênh lệch 1,2 điểm với Zipformer (0,8 đến 1,5) và 2,1 điểm với PhoWhisper (1,5 đến 2,6). Chia cả mức tăng WER cho từng phần, âm đầu gánh 56 đến 77% dù chỉ chiếm 34% thời gian của âm tiết; với GTCRN là 42 đến 45% (thăm dò). Khử nhiễu ở khoảng lặng không gây thiệt hại. Lưu ý: tác động của từng phần khi đứng riêng cộng lại thì lớn hơn tác động của cả câu (Zipformer 4,0 so với 3,4 điểm; PhoWhisper 8,1 so với 4,2 điểm), có thể vì tín hiệu lúc được khử nhiễu lúc không cũng gây khó cho hệ nhận dạng. Vì vậy phần đóng góp được lấy trung bình trên mọi thứ tự ghép, còn phép so âm đầu với vần thì hai bên có cùng kiểu ghép nên không bị ảnh hưởng. Không được hiểu là vần vô hại: vần dài hơn nên cả vần sạch lấp được 76 đến 85% khoảng cách tới tiếng nói sạch, còn âm đầu sạch lấp 58 đến 68%.

| Hệ | Có nhiễu | Đã khử nhiễu | Chỉ khử nhiễu âm đầu | … phần vần dài bằng âm đầu | … cả vần | … phần còn lại | Phần của mức tăng: âm đầu / vần / còn lại (%) |
|---|---|---|---|---|---|---|---|
| Zipformer | 12,1 | 15,4 | 14,4 | 13,3 | 13,7 | 12,0 | 56 / 46 / -1 |
| PhoWhisper | 18,8 | 23,0 | 23,2 | 21,1 | 22,4 | 18,9 | 68 / 50 / -18 |
| Whisper-large-v3 | 19,9 | 25,2 | 26,2 | 23,1 | 24,3 | 20,1 | 77 / 46 / -24 |

| Hệ | Sạch | Âm đầu sạch | Vần sạch | Phần giữa vần sạch, dài bằng âm đầu | Khoảng cách lấp được: âm đầu (%) | vần (%) | phần giữa vần (%) |
|---|---|---|---|---|---|---|---|
| Zipformer | 4,9 | 8,2 | 6,4 | 9,3 | 68 [64; 72] | 85 [82; 88] | 58 [54; 62] |
| PhoWhisper | 5,0 | 12,6 | 9,3 | 14,8 | 58 [55; 61] | 76 [73; 79] | 46 [43; 49] |
| Whisper-large-v3 | 7,3 | 13,2 | 10,7 | 16,4 | 67 [63; 71] | 81 [77; 84] | 49 [43; 54] |

### B. Cao độ, nguồn giọng, đường bao phổ (DPDFNet2, WER %)

Đạt. Hệ nhận dạng cần cao độ: san phẳng cao độ của tín hiệu đã khử nhiễu làm WER tăng 21,0 điểm với Zipformer và 24,9 điểm với PhoWhisper. Nhưng cao độ bị hỏng chỉ giải thích được một phần nhỏ số từ bị mất: khi tín hiệu có nhiễu và tín hiệu đã khử nhiễu mang cùng một đường cao độ sạch, khử nhiễu vẫn làm WER tăng 2,6 điểm với Zipformer (2,0 đến 3,2) và 3,2 điểm với PhoWhisper (2,3 đến 4,2), tức còn lại 86 đến 97% mức tăng ban đầu (DPDFNet2). Với GTCRN cũng vậy (thăm dò): còn lại 87% (80 đến 94) với Zipformer và 93% (86 đến 101) với PhoWhisper. Với DPDFNet2, phần tăng còn lại chủ yếu đến từ tiếng nhiều người nói (4,6 và 6,5 điểm); với nhiễu môi trường, mức tăng vốn nhỏ nên không tách được (0,6 [0,1; 1,2] và 0,0 [−0,6; 0,6]; thăm dò). Với Whisper-large-v3 thì chưa rõ: còn lại 64% (23 đến 107). Thanh dễ phân loại hơn cũng không tự lấy lại được từ (thăm dò): trên tín hiệu có nhiễu, cao độ sạch làm độ đúng thanh tăng 7,1 [6,3; 8,0] điểm mà WER không đổi rõ rệt (−0,1 [−0,4; 0,3] và −0,5 [−1,1; 0,0] điểm). Đường bao phổ sạch giúp nhiều hơn nguồn giọng sạch: riêng đường bao phổ sạch lấp được 95% khoảng cách tới tiếng nói sạch, riêng nguồn giọng sạch lấp 22 đến 26%. Khoảng cách này gồm cả phần do chính nhiễu gây ra; phần S bên dưới tách riêng phần của mô hình khử nhiễu. Kiểm tra phép thay: bộ phân loại A thấy cao độ sạch là tốt hơn và cao độ phẳng là kém hơn, đúng như mong đợi (bảng dưới).

| Hệ | Có nhiễu: cao độ của nó / sạch / phẳng | Đã khử nhiễu: cao độ của nó / sạch / phẳng | Mức tăng do khử nhiễu, mỗi tín hiệu giữ cao độ của nó | Mức tăng khi cả hai mang cao độ sạch | Phần còn lại của mức tăng (%) | Khoảng cách tới sạch mà cao độ sạch lấp được (%) |
|---|---|---|---|---|---|---|
| Zipformer | 13,1 / 13,0 / 31,1 | 16,1 / 15,6 / 37,1 | +3,0 [+2,4; +3,7] | +2,6 [+2,0; +3,2] | 86 [75; 97] | 5 [2; 7] |
| PhoWhisper | 20,3 / 19,8 / 44,3 | 23,7 / 23,0 / 48,5 | +3,3 [+2,5; +4,2] | +3,2 [+2,3; +4,2] | 97 [74; 128] | 4 [−1; 7] |
| Whisper-large-v3 | 21,0 / 22,1 / 44,4 | 25,8 / 25,2 / 53,6 | +4,8 [+3,3; +6,2] | +3,1 [+1,0; +4,9] | 64 [23; 107] | 3 [−2; 9] |

| Hệ | Cả hai đã khử nhiễu | Nguồn giọng sạch | Đường bao phổ sạch | Cả hai sạch | Riêng nguồn giọng sạch lấp được (%) | Riêng đường bao phổ sạch lấp được (%) | Chia đều hai thứ tự thay (Shapley): nguồn giọng / đường bao phổ (%) |
|---|---|---|---|---|---|---|---|
| Zipformer | 17,4 | 14,1 | 5,6 | 5,0 | 26 [23; 30] | 95 [93; 96] | 16 / 84 |
| PhoWhisper | 25,6 | 20,9 | 6,7 | 5,6 | 24 [21; 27] | 95 [93; 96] | 15 / 85 |
| Whisper-large-v3 | 28,6 | 24,0 | 8,4 | 7,4 | 22 [14; 30] | 95 [94; 97] | 13 / 87 |

| Bộ phân loại thanh | có nhiễu | có nhiễu + cao độ sạch | đã khử nhiễu | đã khử nhiễu + cao độ sạch | đã khử nhiễu + cao độ phẳng | sạch |
|---|---|---|---|---|---|---|
| A | 62,3 | 72,6 | 77,3 | 79,7 | 32,4 | 82,6 |
| B | 63,7 | 65,2 | 72,9 | 74,4 | 40,0 | 79,7 |
| C | 63,4 | 70,5 | 75,9 | 77,6 | 36,7 | 83,4 |

### A và B với HarmoChrono (thăm dò, viết vào bản thiết kế trước khi chạy)

Bốn tập này chỉ chạy với hai hệ nhận dạng tiếng Việt và không nằm trong 26 phép kiểm tra. Riêng kết luận về cao độ thì **chưa rõ** với HarmoChrono. Với cao độ sạch ở cả hai tín hiệu, WER vẫn tăng 0,8 điểm với Zipformer (0,4 đến 1,3) và 1,2 điểm với PhoWhisper (0,6 đến 1,8). Nhưng mức tăng ban đầu của mô hình này nhỏ, nên không biết chắc bao nhiêu phần của nó còn lại: 60% (34 đến 91) với Zipformer và 90% (46 đến 160) với PhoWhisper. Quy tắc chốt trước đòi cận dưới phải trên một nửa, và cả hai hệ đều không đạt. Đường bao phổ sạch cũng giúp nhiều hơn nguồn giọng sạch (7,1 điểm với Zipformer và 12,7 điểm với PhoWhisper). Âm đầu cũng thiệt hơn phần vần dài bằng nó (0,7 điểm với Zipformer và 1,6 điểm với PhoWhisper).

| Hệ | Có nhiễu | HarmoChrono | Chỉ khử nhiễu âm đầu | … phần vần dài bằng âm đầu | Âm đầu trừ phần vần | Mức tăng khi cả hai mang cao độ sạch | Phần còn lại của mức tăng (%) | Nguồn giọng sạch trừ đường bao phổ sạch |
|---|---|---|---|---|---|---|---|---|
| Zipformer | 12,1 | 14,0 | +1,8 [+1,4; +2,2] | +1,1 [+0,8; +1,4] | +0,7 [+0,4; +1,0] | +0,8 [+0,4; +1,3] | 60 [34; 91] | +7,1 [+5,7; +8,5] |
| PhoWhisper | 18,8 | 21,3 | +3,4 [+2,9; +3,9] | +1,8 [+1,3; +2,3] | +1,6 [+1,0; +2,1] | +1,2 [+0,6; +1,8] | 90 [46; 160] | +12,7 [+11,1; +14,2] |

### S. Thiệt hại do chính mô hình khử nhiễu nằm ở đâu, và phần nào trong tác động của nó giúp thanh?

Vì sao có phần này: phần B so tín hiệu đã khử nhiễu với bản ghi *sạch*. Đường bao phổ sạch lấp được 95% khoảng cách đó, nhưng khoảng cách gồm cả phần do chính nhiễu gây ra, nên con số này chưa cho biết *mô hình khử nhiễu* làm hỏng cái gì. Một lượt đọc độc lập đã chỉ ra lỗ hổng này. Thiết kế của phần S được commit trước khi tạo tín hiệu, nhưng viết sau khi đã biết kết quả của mọi phần khác; bài ghi rõ là một bản thiết kế viết sau.

**Đạt cả ba phép kiểm tra** (hiệu chỉnh Holm riêng cho ba phép; hiệu chỉnh chung với 26 phép kia cũng đạt).
- **Đường bao phổ.** Khi tín hiệu có nhiễu và tín hiệu đã khử nhiễu dùng chung một nguồn giọng sạch và chỉ khác nhau ở đường bao phổ, đường bao phổ đã khử nhiễu vẫn làm WER tăng 2,0 điểm với Zipformer (1,4 đến 2,6) và 1,6 điểm với PhoWhisper (0,8 đến 2,3). Tác động này chỉ thấy khi có tiếng nhiều người nói (tăng 4,5 và 5,4 điểm); trong nhiễu môi trường thì không (−0,6 và −2,3 điểm). Phép so trong nhiễu môi trường kém rõ hơn, vì ở đó chính nguồn giọng sạch đã làm WER của tín hiệu có nhiễu tăng 2,0 và 3,5 điểm (thăm dò). Phần do riêng đường bao phổ bằng 59% (45 đến 73) mức tăng WER với Zipformer và 37% (20 đến 53) với PhoWhisper. Vì vậy chưa thể nói đó là *phần lớn* mức tăng: quy tắc chốt trước đòi cận dưới phải trên một nửa với cả hai hệ.
- Các hệ khác (thăm dò): riêng đường bao phổ của GTCRN làm WER tăng 3,4 [2,8; 4,1] và 5,6 [4,6; 6,7] điểm, rõ ở cả hai loại nhiễu; của DPDFNet2 với Whisper-large-v3 là 4,5 [3,3; 6,0], cũng chỉ khi có tiếng nhiều người nói (9,7 [7,4; 12,4]; trong nhiễu môi trường −0,6 [−1,6; 0,5]); của HarmoChrono là 0,6 [0,2; 1,1] và 0,5 [−0,2; 1,2], trong đó khi có tiếng nhiều người nói là 1,1 [0,5; 1,8] và 0,8 [−0,2; 1,8] (số sau chưa rõ).
- **Hai phần của mức khuếch đại.** Riêng phần mịn trong mức khuếch đại của DPDFNet2 (các họa âm và chi tiết hẹp) đã làm độ đúng thanh tăng 11,5 điểm, bằng 97% (90 đến 103) mức tăng của cả mô hình, nhưng đứng một mình nó cũng làm WER tăng 2,2 điểm với Zipformer và 4,1 điểm với PhoWhisper (thăm dò). Riêng phần thô (mức to nhỏ và hình dạng trơn theo tần số) chỉ làm độ đúng thanh tăng 3,2 điểm và làm WER tăng 2,9 và 4,8 điểm. Chênh lệch về thanh giữa hai phần là 8,3 điểm (7,0 đến 9,7). Cả hai phần cùng lúc chỉ làm WER tăng 2,5 và 2,9 điểm, ít hơn nhiều so với tổng của hai phần, nên không thể chia số từ bị mất cho từng phần.
- **Pha và mức sàn.** Áp lại chính mức khuếch đại của DPDFNet2 lên tín hiệu có nhiễu, giữ pha của tín hiệu có nhiễu và không giảm tần số nào quá 50 dB, thì WER *thấp hơn* đầu ra của DPDFNet2: −0,8 [−1,1; −0,6] điểm với Zipformer, −1,3 [−1,7; −1,0] điểm với PhoWhisper (thăm dò). Hai thay đổi này chưa được tách riêng. Đo trên 200 đoạn (`gain_check.json`): tính theo năng lượng, pha chỉ lệch trung bình 3,2 độ; mức sàn −50 dB chạm tới 14% số ô thời gian–tần số (25% trong nhiễu môi trường, 3% khi có tiếng nhiều người nói).
- Giới hạn: ở 16 kHz, WORLD mô tả độ không tuần hoàn bằng một con số cho mỗi khung, nên "nguồn giọng sạch" cũng có nghĩa là họa âm sạch. Cách chia ở 1,9 ms là một quy ước, đặt từ lần thử đầu và không được chỉnh.

| Mã | Dự đoán | Hệ | Kết quả (điểm) | p sau Holm (3 phép) | p sau Holm (cả 29 phép) | Đạt? |
|---|---|---|---|---|---|---|
| S1 | Cùng nguồn giọng sạch, đường bao phổ đã khử nhiễu làm mất nhiều từ hơn đường bao phổ có nhiễu | PhoWhisper | +1,55 [+0,81; +2,31] | 0,0003 | 0,0029 | đạt |
| S1 | Cùng nguồn giọng sạch, đường bao phổ đã khử nhiễu làm mất nhiều từ hơn đường bao phổ có nhiễu | Zipformer | +1,97 [+1,39; +2,57] | 0,0003 | 0,0029 | đạt |
| S2 | Phần mịn giúp độ đúng thanh nhiều hơn phần thô | bộ phân loại C | +8,30 [+7,03; +9,69] | 0,0003 | 0,0029 | đạt |

| Hệ | Nguồn giọng của chính nó: có nhiễu / DPDFNet2 | Nguồn giọng sạch: đường bao có nhiễu / đã khử nhiễu / sạch | Mức tăng đầy đủ | Mức tăng do riêng đường bao phổ (S1) | Tỷ lệ (%) | … khi có tiếng nhiều người nói | … trong nhiễu môi trường |
|---|---|---|---|---|---|---|---|
| Zipformer | 12,1 / 15,4 | 12,2 / 14,2 / 5,0 | +3,4 [+2,8; +4,0] | +2,0 [+1,4; +2,6] | 59 [45; 73] | +4,5 [+3,6; +5,5] | −0,6 [−1,2; 0,0] |
| PhoWhisper | 18,8 / 23,0 | 19,2 / 20,7 / 5,6 | +4,2 [+3,4; +5,1] | +1,6 [+0,8; +2,3] | 37 [20; 53] | +5,4 [+4,1; +6,6] | −2,3 [−3,1; −1,5] |
| Whisper-large-v3 | 19,9 / 25,2 | 19,8 / 24,3 / 7,3 | +5,3 [+3,4; +7,2] | +4,5 [+3,3; +6,0] | 85 [55; 150] | +9,7 [+7,4; +12,4] | −0,6 [−1,6; +0,5] |

| So với tín hiệu có nhiễu | Phần thô | Phần mịn | Cả hai phần, pha của tín hiệu có nhiễu | DPDFNet2 đầy đủ |
|---|---|---|---|---|
| Độ đúng thanh, bộ phân loại C | +3,2 [+2,2; +4,3] | +11,5 [+10,1; +12,9] | 75,6% (chênh với DPDFNet2: −0,3 [−0,5; 0,0]) | +11,9 [+10,7; +13,2] |
| Độ đúng thanh, bộ phân loại A | +6,1 [+5,1; +7,1] | +11,5 [+10,5; +12,6] | 77,7% (chênh với DPDFNet2: +0,2 [0,0; +0,4]) | +14,1 [+13,0; +15,1] |
| Độ đúng thanh, bộ phân loại B | −2,2 [−3,2; −1,1] | +8,0 [+6,7; +9,4] | 72,4% (chênh với DPDFNet2: −0,5 [−0,8; −0,3]) | +8,7 [+7,5; +9,8] |
| WER, Zipformer | +2,9 [+2,4; +3,4] | +2,2 [+1,6; +2,8] | +2,5 [+1,9; +3,1] | +3,4 [+2,8; +4,0] |
| WER, PhoWhisper | +4,8 [+4,1; +5,6] | +4,1 [+3,2; +4,9] | +2,9 [+2,1; +3,7] | +4,2 [+3,4; +5,1] |
| WER, Whisper-large-v3 | +5,9 [+4,0; +8,0] | +4,2 [+2,5; +5,7] | +3,9 [+2,1; +5,6] | +5,3 [+3,4; +7,2] |
| Độ đúng thanh C, tiếng nhiều người nói | +2,4 [+1,2; +3,6] | +10,1 [+8,3; +12,0] | | +10,6 [+8,8; +12,5] |
| WER, Zipformer, tiếng nhiều người nói | +3,5 [+2,7; +4,3] | +2,7 [+1,8; +3,5] | | +5,3 [+4,4; +6,3] |
| WER, PhoWhisper, tiếng nhiều người nói | +4,7 [+3,5; +6,0] | +4,0 [+2,9; +5,2] | | +6,9 [+5,4; +8,5] |
| Độ đúng thanh C, nhiễu môi trường | +4,0 [+2,5; +5,7] | +12,9 [+11,4; +14,4] | | +13,2 [+11,8; +14,8] |
| WER, Zipformer, nhiễu môi trường | +2,3 [+1,8; +2,9] | +1,8 [+1,2; +2,4] | | +1,4 [+0,9; +1,8] |
| WER, PhoWhisper, nhiễu môi trường | +5,0 [+4,2; +5,7] | +4,1 [+3,2; +5,1] | | +1,6 [+1,0; +2,2] |

| Mô hình (thăm dò) | Hệ | Mức tăng WER đầy đủ | Do riêng đường bao phổ (nguồn giọng sạch) | Tỷ lệ (%) | Phần thô | Phần mịn |
|---|---|---|---|---|---|---|
| GTCRN | Zipformer | +5,5 [+4,7; +6,3] | +3,4 [+2,8; +4,1] | 63 [55; 70] | +3,6 [+3,0; +4,2] | +0,9 [+0,6; +1,2] |
| GTCRN | PhoWhisper | +9,7 [+8,6; +10,7] | +5,6 [+4,6; +6,7] | 58 [50; 66] | +6,8 [+5,9; +7,6] | +2,4 [+1,9; +2,9] |
| HarmoChrono | Zipformer | +1,9 [+1,5; +2,4] | +0,6 [+0,2; +1,1] | 33 [10; 53] | +2,3 [+1,9; +2,8] | +0,9 [+0,6; +1,3] |
| HarmoChrono | PhoWhisper | +2,5 [+1,9; +3,1] | +0,5 [−0,2; +1,2] | 21 [−8; 49] | +4,1 [+3,4; +4,7] | +1,7 [+1,2; +2,3] |

| Độ đúng thanh C (thăm dò) | Phần thô | Phần mịn | Đầy đủ | Phần mịn chiếm (%) | Phần thô chiếm (%) |
|---|---|---|---|---|---|
| DPDFNet2 | +3,2 [+2,2; +4,3] | +11,5 [+10,1; +12,9] | +11,9 [+10,7; +13,2] | 97 [90; 103] | 27 [19; 34] |
| GTCRN | +2,7 [+1,9; +3,5] | +4,5 [+3,8; +5,3] | +5,5 [+4,7; +6,4] | 82 [73; 91] | 48 [38; 58] |
| HarmoChrono | +2,9 [+2,1; +3,8] | +9,9 [+8,6; +11,2] | +10,2 [+9,2; +11,2] | 97 [88; 105] | 28 [21; 36] |

| Hệ (thăm dò) | Thay nguồn giọng của chính nó bằng nguồn giọng sạch, WER đổi: có nhiễu | DPDFNet2 | chỉ phần thô | chỉ phần mịn | Với nguồn giọng sạch, so với tín hiệu có nhiễu: chỉ phần thô | chỉ phần mịn |
|---|---|---|---|---|---|---|
| Zipformer | +0,2 [−0,4; +0,7] | −1,2 [−1,7; −0,8] | −0,7 [−1,3; −0,2] | −0,9 [−1,5; −0,4] | +2,0 [+1,4; +2,6] | +1,1 [+0,7; +1,6] |
| PhoWhisper | +0,4 [−0,5; +1,3] | −2,3 [−2,8; −1,7] | −1,6 [−2,3; −0,9] | −1,3 [−2,1; −0,4] | +2,8 [+2,1; +3,6] | +2,4 [+1,5; +3,3] |
| Whisper-large-v3 | −0,1 [−1,7; +1,2] | −0,9 [−2,7; +0,9] | −1,2 [−2,7; −0,1] | −1,6 [−2,6; −0,5] | +4,8 [+3,9; +5,7] | +2,7 [+1,7; +3,8] |

Hai mốc kiểm tra. Tái tổng hợp bản ghi sạch bằng WORLD làm WER đổi +0,2 [0,0; +0,3] (Zipformer); +0,5 [+0,2; +0,8] (PhoWhisper); 0,0 [−0,3; +0,3] (Whisper-large-v3). Khi chỉ cao độ và tính hữu thanh lấy từ bản sạch, còn độ không tuần hoàn và đường bao phổ là của chính tín hiệu, khử nhiễu làm WER đổi +1,8 [+1,2; +2,4] (Zipformer); +1,4 [+0,7; +2,1] (PhoWhisper); +3,3 [+2,3; +4,3] (Whisper-large-v3).

### C. Cao độ so với bản ghi sạch

Đạt với cả hai mô hình khử nhiễu và cả hai bộ trích cao độ. Phép đo này không dùng bộ phân loại nào, nên nó trả lời trực tiếp nghi ngờ của phản biện rằng "thanh rõ hơn" chỉ là chuyện của bộ phân loại: khử nhiễu thật sự đưa cao độ tới gần cao độ của bản ghi sạch. Khung được tính là khung hữu thanh trong bản sạch mà hai bộ trích khớp nhau (91% số khung hữu thanh). Bộ trích thứ ba (Harvest của WORLD, 50 câu, tính riêng, `code/harvest_check.py`) cho cùng hướng: 54,9% ở tín hiệu có nhiễu, 62,4% sau GTCRN, 80,2% sau DPDFNet2. Không có người nghe, nên không nói gì về điều người nghe thấy.

| Thước đo | có nhiễu | GTCRN | DPDFNet2 | HarmoChrono | bản trộn 50% |
|---|---|---|---|---|---|
| CREPE: khung lệch không quá 50 cent (%) | 85,5 | 87,5 | 94,3 | 93,3 | 91,7 |
| CREPE: khung lệch quá 6 nửa cung (%) | 6,6 | 5,6 | 1,9 | 2,3 | 3,5 |
| CREPE: tương quan đường nét trong âm tiết | 0,71 | 0,75 | 0,91 | 0,89 | 0,83 |
| Praat: khung lệch không quá 50 cent (%) | 72,2 | 85,0 | 93,9 | 93,2 | 83,6 |
| Praat: khung lệch quá 6 nửa cung (%) | 19,0 | 8,3 | 2,1 | 2,1 | 11,0 |
| Praat: sai cao độ thô, trên 20% (%) | 17,2 | 8,3 | 2,2 | 2,7 | 9,6 |
| Praat: quyết định hữu thanh sai (%) | 18,9 | 11,7 | 7,9 | 7,9 | 11,4 |
| Praat: tương quan đường nét trong âm tiết | 0,66 | 0,79 | 0,91 | 0,90 | 0,81 |
| Praat: sai số tỷ số hài trên nhiễu (dB) | 8,2 | 6,6 | 5,2 | 4,5 | 6,3 |

### D. Bộ phân loại huấn luyện với nhiễu chưa gặp

Đạt cả ba phép kiểm tra. Phản biện đúng ở chỗ câu "có lợi như nhau cho cả hai bản" của bài cũ chưa được kiểm chứng, và câu đó sai. Nhưng sai theo chiều ngược với lo ngại: nhiễu trùng nhau giúp tín hiệu *có nhiễu* nhiều hơn, nên lợi ích của khử nhiễu bị đánh giá *thấp*. Với nhiễu chưa gặp, độ đúng thanh sau DPDFNet2 tăng 12,8 điểm (11,3 đến 14,3), so với 9,3 điểm khi nhiễu trùng nhau; sau GTCRN tăng 5,0 điểm (4,1 đến 5,9), so với 2,9 điểm khi nhiễu trùng nhau. Ba lần huấn luyện cho kết quả rất gần nhau: 12,1 đến 13,3 và 4,5 đến 5,3 điểm. Một điểm không đổi: chỉ dùng log-mel (biến thể B) thì GTCRN không có lợi (+0,0 điểm (−0,8 đến 0,9)).

| Bộ phân loại | Nhiễu huấn luyện | Có nhiễu (%) | GTCRN | DPDFNet2 | HarmoChrono |
|---|---|---|---|---|---|
| thanh C, tự nhiên | cũ | 62,2 | +2,9 [+2,0; +3,8] | +9,3 [+7,8; +10,8] | +10,0 [+8,9; +11,1] |
| thanh C, tự nhiên | chưa gặp | 58,7 | +5,0 [+4,1; +5,9] | +12,8 [+11,3; +14,3] | +13,2 [+12,0; +14,4] |
| thanh A, tự nhiên | cũ | 62,1 | +4,7 [+3,9; +5,5] | +13,1 [+12,0; +14,2] | +13,1 [+12,1; +14,1] |
| thanh A, tự nhiên | chưa gặp | 60,2 | +6,4 [+5,6; +7,2] | +15,4 [+14,4; +16,5] | +15,8 [+14,5; +17,0] |
| thanh B, tự nhiên | cũ | 62,5 | −0,8 [−1,6; −0,1] | +4,8 [+3,5; +6,1] | +4,7 [+3,8; +5,5] |
| thanh B, tự nhiên | chưa gặp | 60,1 | +0,0 [−0,8; +0,9] | +7,1 [+5,6; +8,6] | +6,9 [+5,8; +8,0] |
| thanh C, đa điều kiện | cũ | 63,6 | +5,2 [+4,5; +6,0] | +12,1 [+11,0; +13,3] | +10,2 [+9,4; +11,0] |
| thanh C, đa điều kiện | chưa gặp | 60,4 | +6,7 [+5,9; +7,4] | +15,1 [+14,0; +16,3] | +13,1 [+12,1; +14,1] |

| Phần mất được DPDFNet2 trả lại (%) | thanh | nguyên âm | âm cuối | âm đầu |
|---|---|---|---|---|
| nhiễu cũ | 29 [22; 36] | 22 [18; 26] | 3 [−2; 8] | −3 [−7; −0] |
| nhiễu chưa gặp | 37 [30; 44] | 28 [24; 31] | 12 [8; 16] | 3 [−0; 5] |

### E. Cặp tối thiểu: PhoWhisper chọn đúng bao nhiêu (%)

E1 đạt, E2 đạt. PhoWhisper được cho nghe đoạn âm thanh và biết trước các từ đúng ở bên trái, rồi phải chọn giữa âm tiết đúng và các âm tiết chỉ khác thanh, hoặc chỉ khác âm đầu. Tỷ lệ chọn đúng âm đầu: 96,7% với tín hiệu có nhiễu, 95,1% sau DPDFNet2; chọn đúng thanh: 98,3% và 98,1%. Vậy khi chính hệ nhận dạng quyết định, khử nhiễu không làm nó chọn thanh tốt hơn, còn âm đầu thì mất rõ rệt: âm đầu mất nhiều hơn thanh 1,3 điểm (1,0 đến 1,6). Bản trộn 50% thì cải thiện nhẹ cả hai lựa chọn (+0,2 điểm với âm đầu, +0,2 điểm với thanh; thăm dò). **Phần đoán theo ngữ cảnh (thăm dò):** khi chỉ được nghe im lặng, PhoWhisper vẫn chọn đúng 86,7% số thanh và 70,5% số âm đầu, tức là nó đoán được nhiều từ ngữ cảnh. Vì vậy mình xét riêng những âm tiết mà ngữ cảnh một mình đoán sai: DPDFNet2 làm âm đầu mất 3,0 điểm, thanh thay đổi −0,5 điểm (−1,3 đến 0,4), chênh lệch 2,5 điểm (1,5 đến 3,5). Kết luận không đổi mà còn rõ hơn.

|  | sạch | có nhiễu | GTCRN | DPDFNet2 | bản trộn 50% | im lặng (chỉ ngữ cảnh) |
|---|---|---|---|---|---|---|
| chọn thanh | 99,2 | 98,3 | 97,7 | 98,1 | 98,6 | 86,7 |
| chọn âm đầu | 99,2 | 96,7 | 94,8 | 95,1 | 96,9 | 70,5 |
| khoảng cách điểm số, thanh (nat) | 17,05 | 15,71 | 15,13 | 15,68 | 15,97 | 7,63 |
| khoảng cách điểm số, âm đầu (nat) | 17,25 | 14,76 | 13,35 | 13,96 | 14,94 | 3,44 |

### F. Nhiễu yếu hơn (DPDFNet2 trừ tín hiệu có nhiễu)

Đạt với cả hai hệ nhận dạng. Nhiễu càng yếu thì khử nhiễu càng ít làm mất từ: từ 0 đến 20 dB, mức tăng WER thu hẹp từ 4,8 xuống 0,8 điểm với Zipformer và từ 5,8 xuống 0,4 điểm với PhoWhisper. Lợi ích về thanh cũng thu hẹp. Mức SNR ở đây là SNR khi trộn; bộ ước lượng của chúng tôi cho con số cao hơn, nên các bản ghi có nhiễu tự nhiên tương ứng với khoảng 8 đến 16 dB trên thang này.

| SNR (dB) | WER Zipformer | WER PhoWhisper | Độ đúng thanh C |
|---|---|---|---|
| 0 | +4,8 [+3,8; +5,8] | +5,8 [+4,6; +7,2] | +14,6 [+13,1; +16,1] |
| 5 | +2,0 [+1,5; +2,4] | +2,6 [+1,9; +3,3] | +9,2 [+8,1; +10,4] |
| 10 | +1,0 [+0,7; +1,3] | +1,2 [+0,8; +1,6] | +5,0 [+4,1; +5,9] |
| 15 | +0,8 [+0,5; +1,0] | +0,9 [+0,5; +1,2] | +1,8 [+1,1; +2,6] |
| 20 | +0,8 [+0,5; +1,0] | +0,4 [+0,2; +0,7] | +0,9 [+0,2; +1,6] |

### G. Bản trộn 75% trên ViMD

Đạt với cả ba hệ nhận dạng: giới hạn chốt trước là không thua tín hiệu có nhiễu quá 1 điểm WER. Với PhoWhisper, bản trộn 75% còn tốt hơn hẳn. Với Whisper-large-v3, phép kiểm tra dùng WER giới hạn 100% mỗi đoạn; WER thô cho kết quả tương tự nhưng khoảng tin cậy rộng hơn.

| Hệ | Có nhiễu | Bản trộn 75% | Thay đổi |
|---|---|---|---|
| Zipformer | 18,8 | 19,0 | +0,2 [−0,2; +0,6] |
| PhoWhisper | 36,0 | 34,6 | −1,3 [−1,9; −0,8] |
| Whisper-large-v3 | 35,9 | 35,4 | −0,5 [−1,6; +0,7] |

### V. Nhiễu tự nhiên trong video (ViCocktail)

Đạt với cả hai hệ nhận dạng: DPDFNet2 làm WER thay đổi +0,6 điểm (0,3 đến 1,1) với Zipformer và +0,8 điểm (0,4 đến 1,4) với PhoWhisper. Đơn vị lấy mẫu là 20 video, không phải từng đoạn, nên khoảng tin cậy đã tính tới việc các đoạn cùng video giống nhau. Các video này không ồn lắm (SNR ước lượng trung vị 24,4 dB). Ở một phần ba số đoạn ồn nhất, cả hai tác động đều rõ (thăm dò): độ đúng thanh tăng 2,2 điểm (0,5 đến 3,5), WER tăng 0,9; 1,8 và 4,5 điểm với Zipformer, PhoWhisper và Whisper-large-v3. Với bản trộn 50%, không thấy WER tăng ở hệ nào. **Whisper-large-v3 bịa câu (thăm dò):** sau DPDFNet2, ở 53 trong 1.160 đoạn, hệ này viết một câu kết video kiểu "Hãy subscribe cho kênh…" thay cho lời nói; không khử nhiễu thì chỉ 11 đoạn, với bản trộn 50% là 10 đoạn. Gần như toàn bộ mức tăng WER 5,3 điểm (3,4 đến 7,5) của Whisper-large-v3 nằm ở các đoạn này (`results/intervention/invented.json`, chỉ có số đếm). Kho mã không chứa âm thanh, nhãn hay bản chép lời nào của ViCocktail vì trang dữ liệu không ghi giấy phép.

| Hệ | Để nguyên | GTCRN | DPDFNet2 | Bản trộn 50% |
|---|---|---|---|---|
| Zipformer | 9,5 | +0,5 [+0,3; +0,8] | +0,6 [+0,3; +1,1] | +0,0 [−0,1; +0,1] |
| PhoWhisper | 14,1 | +1,6 [+1,0; +2,2] | +0,8 [+0,4; +1,4] | +0,1 [−0,1; +0,4] |
| Whisper-large-v3 (WER mỗi đoạn tối đa 100%) | 14,4 | +1,4 [+0,5; +2,6] | +5,3 [+3,4; +7,5] | −0,2 [−0,6; +0,2] |
| Độ đúng thanh C | 62,1 | +1,2 [+0,3; +2,6] | +1,1 [−0,3; +2,9] | +1,0 [+0,2; +1,8] |

### H. Cùng mức âm lượng (−26 dB)

Phản biện hỏi: khử nhiễu làm tín hiệu nhỏ đi, vậy có phải chênh lệch chỉ do âm lượng? Không. Khi mọi tín hiệu có cùng mức −26 dB, mọi chênh lệch giữ nguyên dấu và chỉ đổi vài phần mười điểm.

| So sánh | Zipformer: mức gốc | Zipformer: cùng mức | PhoWhisper: mức gốc | PhoWhisper: cùng mức |
|---|---|---|---|---|
| GTCRN trừ có nhiễu | +5,5 [+4,8; +6,4] | +5,4 [+4,6; +6,3] | +9,7 [+8,6; +10,7] | +9,5 [+8,5; +10,6] |
| DPDFNet2 trừ có nhiễu | +3,4 [+2,8; +4,0] | +3,4 [+2,8; +4,0] | +4,2 [+3,4; +5,1] | +4,3 [+3,5; +5,1] |
| bản trộn 50% trừ có nhiễu | −0,5 [−0,8; −0,3] | −0,6 [−0,9; −0,4] | −1,6 [−2,0; −1,2] | −1,5 [−1,9; −1,1] |
| bản trộn 75% trừ có nhiễu | −0,0 [−0,4; +0,4] | −0,1 [−0,5; +0,3] | −0,8 [−1,4; −0,3] | −1,0 [−1,6; −0,5] |
| bản trộn 75% trừ DPDFNet2 | −3,4 [−3,9; −2,9] | −3,5 [−4,0; −3,0] | −5,1 [−5,7; −4,4] | −5,3 [−6,0; −4,7] |
| chỉ trả lại tiếng nói, trừ DPDFNet2 | mục 14 | −9,0 [−10,3; −7,8] | mục 14 | −14,3 [−15,8; −12,9] |
| chỉ trả lại nhiễu, trừ DPDFNet2 | mục 14 | +3,9 [+3,4; +4,5] | mục 14 | +6,1 [+5,4; +6,7] |

### Điều các phép thử này không cho biết
- Người nghe có thấy thanh rõ hơn hay không: chưa hỏi người nghe nào.
- Chuyện gì xảy ra với nhiễu lớn ngoài thực địa: các bản ghi có nhiễu tự nhiên đã thử đều không ồn lắm.
- Trong đường bao phổ, chi tiết nào bị hỏng: phép thay ở đây đổi cả đường bao phổ một lần.
- Tái tổng hợp tự nó cũng làm mất từ. Vì vậy mọi so sánh ở phần B đều dùng mốc cũng đã tái tổng hợp, và phần trăm là tỷ lệ trong thang đó.

## 21. Phần T và các phân tích trả lời bản phản biện thứ hai [A cho bốn phép kiểm tra đã đạt; phần còn lại là phép đo hoặc thăm dò]

Viết sau bản phản biện thứ hai ngày 25/12/2026 (`06_review_response.md`, nửa sau). Phần T của `protocol_intervention.md` được commit lúc 11:40 UTC, trước khi tạo tín hiệu. Bốn phép kiểm tra (T1 và T2, mỗi phép cho hai hệ nhận dạng) dùng hiệu chỉnh Holm riêng; hiệu chỉnh chung cho cả 33 phép kiểm tra của bản thiết kế cũng được in ra, và cả 33 đều đạt. Lượt chạy T gồm hai notebook, mỗi notebook 250 câu; mỗi hệ nhận dạng chép lời 30.500 đoạn, và mọi tín hiệu của một câu được chép lời trong cùng một notebook. Các tín hiệu cũ cần cho phép so (tín hiệu có nhiễu, tín hiệu đã khử nhiễu, âm đầu, phần giữa vần, đường cao độ sạch và phẳng) được tạo lại, nên mọi so sánh nằm trong lượt này. Số liệu: `results/intervention/iv_stats.json` (khóa bắt đầu bằng `T|` và `T4|`), `onset_extra.json`, `selectivity.json`, `invented.json`.

### T1. Ranh giới âm đầu bị dịch; ba phần của vần (WER, điểm)
| So sánh | Zipformer | PhoWhisper |
|---|---|---|
| **T1 (đã chốt trước):** trung bình bốn đoạn âm đầu đã dịch (10 và 20 ms về mỗi phía) trừ phần giữa vần | +1,21 [+0,88; +1,53], đạt | +2,07 [+1,60; +2,53], đạt |
| dịch −20 ms trừ phần giữa vần | +0,99 [+0,61; +1,37] | +1,55 [+1,01; +2,11] |
| dịch −10 ms trừ phần giữa vần | +0,99 [+0,63; +1,36] | +2,08 [+1,51; +2,64] |
| dịch +10 ms trừ phần giữa vần | +1,31 [+0,97; +1,65] | +2,12 [+1,62; +2,60] |
| dịch +20 ms trừ phần giữa vần | +1,55 [+1,19; +1,91] | +2,54 [+1,95; +3,10] |
| âm đầu trừ phần đầu vần | +1,23 [+0,90; +1,59] | +1,76 [+1,23; +2,28] |
| âm đầu trừ phần giữa vần | +1,18 [+0,83; +1,54] | +2,08 [+1,54; +2,61] |
| âm đầu trừ phần cuối vần | +0,99 [+0,66; +1,34] | +2,00 [+1,43; +2,57] |
| khi có tiếng nhiều người nói: âm đầu trừ phần đầu, giữa, cuối vần | +1,27; +1,42; +1,23 (đều rõ) | +3,12; +3,50; +3,67 (đều rõ) |
| trong nhiễu môi trường: âm đầu trừ phần đầu, giữa, cuối vần | +1,20; +0,95; +0,76 (đều rõ) | +0,41 [−0,19; +0,98]; +0,67 [+0,05; +1,28]; +0,33 [−0,23; +0,87] |

Đọc theo quy tắc đã chốt: kết quả về âm đầu đứng vững khi ranh giới bị dịch tới 20 ms, và âm đầu là đoạn gây thiệt hại nhiều nhất trong các đoạn được so. Giới hạn: trong nhiễu môi trường, với PhoWhisper, chênh lệch so với phần đầu và phần cuối vần chưa rõ.

### T2. Phần chậm và phần nhanh của đường cao độ (trên tín hiệu đã khử nhiễu bằng DPDFNet2)
Phần chậm là trung bình của đường cao độ sạch trong một giây (ngữ điệu của câu); phần nhanh là phần còn lại (chuyển động của thanh).

| So với đường cao độ sạch (WER, điểm) | Zipformer | PhoWhisper |
|---|---|---|
| **T2 (đã chốt trước):** chỉ giữ phần chậm | +18,84 [+17,31; +20,41], đạt | +23,44 [+21,85; +25,04], đạt |
| đường phẳng | +21,52 [+19,82; +23,26] | +25,49 [+23,90; +27,12] |
| chỉ giữ phần nhanh | +2,62 [+2,19; +3,06] | +3,76 [+3,01; +4,44] |
| phần thiệt hại của đường phẳng đã có khi chỉ mất phần nhanh | 87,5% [84,6; 90,7] | 92,0% [89,2; 94,7] |
| cùng tỷ lệ đó trên bản ghi sạch | 84,8% [77,9; 92,7] | 98,4% [93,3; 103,8] |

Phép kiểm chứng thao tác đạt: độ đúng của bộ phân loại A là 79,7% với đường sạch, 74,9% khi chỉ có phần nhanh, 37,1% khi chỉ có phần chậm và 32,4% với đường phẳng. Đọc theo quy tắc đã chốt: hệ nhận dạng cần chuyển động nhanh của cao độ, và phần lớn thiệt hại của đường phẳng đến từ việc mất chuyển động đó (cận dưới của tỷ lệ trên 50% với cả hai hệ).

### T3. Các phép can thiệp chọn lọc đến đâu (100 câu, 400 đoạn; phép đo, không phải phép kiểm tra)
Quy tắc chốt trước: một tính chất không được nhắm tới coi là đổi ít nếu mức đổi dưới một phần tư thước đo (thước đo là cặp tín hiệu mà thí nghiệm bàn tới). Kết quả nằm trong `selectivity.json`; bảng đầy đủ ở mục 6 của tài liệu bổ sung ("Các can thiệp chọn lọc đến mức nào?").
- Áp đường cao độ sạch lên tín hiệu đã khử nhiễu hoặc tín hiệu có nhiễu, và thay nguồn giọng: chỉ đổi thứ cần đổi.
- Áp đường cao độ phẳng: mức âm lượng cũng đổi, vừa quá ngưỡng (0,77 dB so với ngưỡng 0,70 dB).
- Thay đường bao phổ (ở phần B và ở phần S): tính hữu thanh, độ tuần hoàn và mức âm lượng đo được ở đầu ra cũng đổi; ở phần B cả cao độ đo được cũng đổi. Các tham số nguồn giọng đưa vào bộ mã hóa giọng thì giống hệt nhau ở hai tín hiệu; khác biệt nằm ở đầu ra.

Vì vậy bài viết "thay một nhóm tham số", không viết "thay đúng một tính chất", và đọc phần S là thí nghiệm về đường bao phổ theo định nghĩa của bộ mã hóa giọng.

### T4. Cặp tối thiểu với xác suất đoán mò bằng nhau (thăm dò)
Thước đo: tỷ lệ ứng viên mà âm tiết đúng thắng, tức 50% nếu đoán mò, cho cả thanh lẫn âm đầu. Bảng ghi mức thay đổi do DPDFNet2 của thanh trừ của âm đầu.

| Tập so sánh | Thanh trừ âm đầu (điểm) |
|---|---|
| (a) mọi từ | +0,26 [+0,15; +0,37] |
| (b) chỉ các từ có ứng viên cả hai loại (6.830 từ; mỗi từ 2,5 thanh khác và 10,5 âm đầu khác) | +0,23 [+0,12; +0,34] |
| (c) như (b), ứng viên có cùng số token | +0,36 [+0,14; +0,59] |
| (d) như (b), ứng viên có tần suất không thấp hơn | +0,99 [+0,52; +1,48] |

Âm đầu vẫn mất nhiều hơn thanh khi hai phép chọn dễ như nhau.

### T5. Ba phân tích thăm dò trên kết quả đã có
- **Nhiễu chưa gặp.** Trên tín hiệu có nhiễu, bộ phân loại huấn luyện với nhiễu chưa gặp kém bản đối chứng 3,5 điểm [2,6; 4,3]; sau DPDFNet2 hai bộ ngang nhau (71,4% với nhiễu cũ, 71,5% với nhiễu chưa gặp). Mức tăng lớn hơn ở phần D là do điểm xuất phát thấp hơn, không phải do điểm đến cao hơn.
- **Loại phụ âm và SNR cục bộ** (`onset_extra.json`; **tính lại ngày 28/12/2026** vì script cũ đọc các từ của câu theo thứ tự ngược). Tính theo số từ mất thêm trên 100 từ, âm đầu trừ phần giữa vần là +1,1 [+0,8; +1,5] với Zipformer và +1,4 [+0,9; +1,9] với PhoWhisper; rõ với phụ âm tắc, xát và mũi ở cả hai hệ; với âm l và âm tiết không có âm đầu thì chưa rõ (435 và 240 từ). SNR cục bộ của âm đầu thấp hơn (1,6 so với 5,3 dB). Trong ba khoảng SNR cục bộ từ thấp đến cao, chênh lệch là +0,9 [+0,2; +1,6], +0,4 [−0,1; +0,8], +0,4 [0,0; +0,9] với Zipformer và +1,5 [+0,3; +2,6], +0,8 [0,0; +1,7], +0,1 [−0,5; +0,8] với PhoWhisper. **Kết quả nằm giữa hai cách đọc đã chốt:** ước lượng dương ở cả ba khoảng với cả hai hệ, nhưng khoảng tin cậy chạm 0 ở khoảng giữa với Zipformer và ở khoảng giữa và cao nhất với PhoWhisper. Khi so ở cùng SNR cục bộ (mười nhóm; thêm sau khi sửa, thăm dò), chênh lệch còn +0,5 [+0,2; +0,9] và +0,7 [+0,2; +1,2], tức 47% và 50%. Vậy khoảng một nửa phần thiệt hơn của âm đầu có thể đến từ SNR thấp hơn, nửa còn lại thì không.
- **Câu kết video do Whisper-large-v3 bịa** (ViCocktail, 1.160 đoạn; `invented.json`). Không khử nhiễu: 13 đoạn có câu như vậy, trong đó 11 đoạn mất hẳn lời nói. Sau DPDFNet2: 55 và 53. Trong 55 đoạn đó, 49 đoạn là mới (không có câu bịa khi để nguyên); 55 đoạn đến từ 15 trong 20 video (khi để nguyên: 8 video).

### Lỗi tự phát hiện
Lần tính đầu, phép hiệu chỉnh Holm chung đếm 56 phép kiểm tra thay vì 33, vì danh sách 26 phép đầu bị đưa vào hai lần và ba phép của phần S bị bỏ sót. Năm con số đổi sau khi sửa (bốn giá trị p hiệu chỉnh chung, từ 0,0056 thành 0,0033, và số phép trước đó, từ 52 thành 29); không kết luận nào đổi, và phép hiệu chỉnh riêng của phần T, là phép quyết định, không bị ảnh hưởng. Mã nay kiểm tra số lượng (26, 3 và 4).

## 22. Các phân tích thêm sau bản đánh giá ngày 28/12/2026 [mọi kết quả ở mục này là thăm dò]
Viết khi đã biết mọi kết quả; chỉ dùng dữ liệu đã có, không chạy mô hình nào. Mã: `code/eval_extra.py` (khoảng 10 giây); số liệu: `results/paper/eval_extra.json`, `.txt`. Bảng theo loại lỗi lấy từ `results/paper/asr_stats.json`.

- **Giọng nền toàn nam.** Tiếng nhiều người nói trong mọi thí nghiệm được rút từ 361 bản ghi của phần phát triển FLEURS tiếng Việt, tất cả do nam đọc (`results/paper/babble_pool.csv`).
- **Nam và nữ.** Khi có tiếng nhiều người nói, DPDFNet2 làm WER của câu do nữ đọc tăng nhiều hơn câu do nam đọc: Zipformer +6,7 so với +3,9; PhoWhisper +9,7 so với +3,2; trên ViMD cùng hướng (+9,3 so với +5,9; +12,7 so với +5,4). Với HarmoChrono thì không có khác biệt rõ. Hướng của các kết quả chính và của các can thiệp khi có tiếng nhiều người nói giống nhau ở hai nhóm. Hai nhóm còn khác nhau về câu, người nói và tỷ lệ của mỗi bộ dữ liệu, nên chưa thể quy hết cho giới tính.
- **Phần mức tăng WER còn lại khi hai tín hiệu mang cùng đường cao độ sạch.** 86% và 97% là tính trên các tín hiệu đã tái tổng hợp; tính trên tín hiệu nguyên bản thì là 77% và 77% (cận dưới 66% và 59%). Khi có tiếng nhiều người nói: 88% và 107%, hoặc 85% và 95%. Câu cũ "cao độ giải thích nhiều nhất khoảng một phần tư" vì vậy **không đứng vững** và đã bỏ khỏi bài.
- **Loại lỗi tăng thêm.** Số từ chỉ sai thanh không tăng khi dùng DPDFNet2; mức tăng là từ bị mất, từ sai phụ âm hoặc nguyên âm, và từ sai cả hai.
- **Bộ phân loại thanh của bản kế hoạch đầu:** +9,2 [+8,3; +10,0] điểm với GTCRN và +19,8 [+18,3; +21,3] với DPDFNet2. Bài dùng bộ phân loại C, chọn sau.
