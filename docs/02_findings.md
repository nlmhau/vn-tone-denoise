# Kết quả đến nay

Mức độ chắc chắn: **[A]** lặp lại trên nhiều hệ hoặc dữ liệu mới; **[B]** rõ trên một tập nhỏ; **[C]** gợi ý, cần kiểm chứng.
Trừ khi ghi khác: 73 câu FLEURS, WER (%), khoảng tin cậy 95% bootstrap ghép cặp theo câu.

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
