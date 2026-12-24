# Tóm tắt nghiên cứu (đọc file này đầu tiên)

Cập nhật: 24/12/2026.

## Chủ đề
**Khử nhiễu bằng học sâu ảnh hưởng thế nào tới tiếng nói tiếng Việt: thanh điệu so với nhận dạng tiếng nói (ASR).**

Bốn câu hỏi của bài:
1. Trong nhiễu, khử nhiễu giúp hay hại việc nhận ra thanh điệu?
2. Trên cùng các tín hiệu đó, ASR có đi cùng chiều không?
3. Nếu không, có phải chỉ vì bộ nhận thanh đã quen tiếng nói khử nhiễu còn ASR thì chưa? Khử nhiễu có đối xử với thanh khác với phụ âm và nguyên âm không?
4. Bản thân hệ nhận dạng có được lợi từ thanh rõ hơn không, và một hệ thống nên dùng tín hiệu nào?

## Kết quả chính (500 câu, 4 điều kiện nhiễu, tiêu chí ghi trước khi có kết quả)
| | Không xử lý | GTCRN | DPDFNet2 | HarmoChrono | Trộn 50% |
|---|---|---|---|---|---|
| Độ đúng thanh, bộ phân loại C (%) | 64,0 | +5,5 | +11,9 | +10,2 | +7,1 |
| WER Zipformer | 12,0 | +5,5 | +3,4 | +2,0 | −0,5 |
| WER PhoWhisper-small | 19,0 | +9,2 | +3,9 | +2,5 | −1,7 |
| WER Whisper-large-v3 | 19,9 | +12,0 | +5,3 | +3,4 | −0,7 (chưa rõ) |

1. **Thanh dễ phân loại hơn, từ khó nhận dạng hơn**, trên cùng tín hiệu, với cả ba mô hình khử nhiễu và cả ba hệ nhận dạng.
2. **Không phải do huấn luyện khớp điều kiện:** bộ phân loại chưa từng thấy tiếng nói khử nhiễu vẫn tăng 9,3 điểm (DPDFNet2). Tính gộp mọi loại nhiễu, thanh phục hồi nhiều hơn nguyên âm, âm cuối và âm đầu (xem thêm điểm 3b).
3. **Giới hạn quan trọng:** lợi ích này chỉ có ở đặc trưng âm học. Bên trong các hệ nhận dạng, thanh đã đọc được từ tín hiệu có nhiễu với độ đúng 87 đến 88%, và khử nhiễu không nâng thêm; âm đầu thì mất 3 đến 5 điểm.
   **3b. Loại nhiễu quyết định nhiều (thăm dò, DPDFNet2):** khi có tiếng nhiều người nói, âm đầu đã mất ngay trong tín hiệu (−4,7 điểm) và WER tăng mạnh (+5,4 đến +9,9). Với tạp âm môi trường, âm đầu trong tín hiệu lại rõ hơn (+3,8) và WER chỉ tăng 0,7 đến 1,6; ở đây nguyên âm phục hồi nhiều hơn thanh.
4. Giữ lại một phần tư tín hiệu gốc (trộn 75%) là đủ để WER trung bình không tăng ở cả ba hệ nhận dạng mà vẫn còn 10,4 điểm lợi về thanh. Khi có tiếng nhiều người nói, Zipformer vẫn thiệt 0,8 điểm, nên trộn 50% an toàn hơn.
5. Trộn có ích nhờ **phần tiếng nói** mà tín hiệu gốc trả lại, không phải nhờ nhiễu che méo (M5, M6): chỉ thêm nhiễu làm WER tăng 4,0 đến 5,9 điểm so với DPDFNet2, chỉ thêm tiếng nói làm WER giảm 9,0 đến 15,1 điểm.
6. **Huấn luyện không thay được việc trộn** (J1 đến J4, 3 lượt mỗi cách): tinh chỉnh PhoWhisper trên tiếng nói khử nhiễu làm tác hại của DPDFNet2 giảm từ +4,2 xuống +1,7 điểm WER nhưng không hết (sau 4.000 bước tác hại vẫn còn: +1,1 [+0,5; +1,7]); tỷ lệ trộn học qua hệ nhận dạng không hơn mức cố định 50%; huấn luyện chung cổng trộn và hệ nhận dạng không hơn việc đưa bản trộn 50% cho hệ đã tinh chỉnh.

7. **Lặp lại được trên dữ liệu khác:** 300 đoạn phỏng vấn người dân ở cả 63 tỉnh thành (ViMD), trộn cùng loại nhiễu. Thanh tăng 4,4 (GTCRN) và 8,9 điểm (DPDFNet2); WER tăng 6,1 và 4,3 điểm với Zipformer, 9,4 và 4,9 điểm với PhoWhisper; bản trộn 50% làm WER giảm 0,8 và 1,9 điểm. Thanh tăng và WER tăng ở cả ba vùng Bắc, Trung, Nam.
8. **Bản ghi có nhiễu tự nhiên yếu (không trộn thêm):** thay đổi nhỏ hơn nhiều. DPDFNet2 làm thanh tăng khoảng 2 điểm, WER của Zipformer tăng 0,4 đến 0,5 điểm; với PhoWhisper không thấy WER tăng.
9. **Kiến trúc hai luồng không hơn bản trộn 50% cố định** (J5, 3 lượt mỗi mức huấn luyện): với 1.000 bước, hợp nhất sớm kém 1,2 điểm WER, hợp nhất muộn ngang bằng; với 4.000 bước, không kiểu nào khác biệt rõ (sớm +0,5 [−0,2; +1,1], muộn −0,3 [−0,8; +0,2]), một phần vì chính mốc so sánh `fte` kém đi 0,4 điểm trên bản trộn (quá khớp). So với hệ nhận dạng tinh chỉnh trên chính bản trộn (J7): hợp nhất sớm kém hơn ở cả hai mức huấn luyện, +1,1 [+0,7; +1,7] và +0,8 [+0,3; +1,3]; hợp nhất muộn ngang bằng, +0,1 [−0,2; +0,6] và 0,0 [−0,4; +0,4]. Cả hai có dùng tín hiệu đã khử nhiễu (J6), nhưng chỉ đạt mức lợi mà phép trộn đơn giản đã cho.

Chi tiết và khoảng tin cậy: `02_findings.md`.

## Loại bài
**Bài phân tích**, có thêm phần thử phương pháp. Bốn phương pháp tự đề xuất hoặc thử lại trong quá trình làm không đạt tiêu chí đã ghi trước và được báo là không đạt: trộn thích nghi (hai vòng), "hai góc nhìn" (M3), cổng trộn học qua hệ nhận dạng (J1, J2) và hệ nhận dạng đọc cả hai tín hiệu (J5).

## Bài báo không được khẳng định
- "Người nghe nhận thanh tốt hơn": mới đo bằng máy, chưa có người nghe.
- "Hệ nhận dạng nghe thanh rõ hơn": M4 cho thấy không.
- "Huấn luyện hệ nhận dạng trên tiếng nói khử nhiễu là đủ": J3 cho thấy tác hại chỉ giảm; và mới thử một hệ nhận dạng với một mô hình khử nhiễu.
- "Thanh luôn phục hồi nhiều nhất" hay "tác hại chỉ nảy sinh trong hệ nhận dạng": cả hai phụ thuộc loại nhiễu (`02_findings.md` mục 18).
- Âm đầu là âm mũi giải thích WER tăng: số từ mất trải đều trên mọi loại âm đầu.
- "Trộn 50% luôn tốt": mức giảm nhỏ và chưa rõ trên Whisper-large-v3. Kỹ thuật này là observation adding, không phải ý mới.
- Kết quả cho nhiễu lớn thu thật: nhiễu ở 0 và 5 dB đều là trộn nhân tạo; các bản ghi có nhiễu tự nhiên chỉ có nhiễu yếu (trung vị khoảng 18 đến 20 dB).
- "Phương ngữ": vùng của ViMD là nhãn nhóm tỉnh của bộ dữ liệu, không phải phương ngữ đã kiểm chứng.
- "Đầu tiên": chỉ viết "theo hiểu biết của chúng tôi", vì chưa có tổng quan tài liệu có hệ thống.

## Điểm yếu phản biện sẽ hỏi trước
1. Phép đo thanh là bằng máy; cần người nghe để chốt.
2. Nhiễu lớn đều là trộn nhân tạo. (Giọng đọc và vùng miền đã được giải quyết một phần bằng ViMD.)
3. Luận điểm "khử nhiễu hại ASR" không mới; điểm mới là đo thanh và ASR trên cùng tín hiệu, các đối chứng, và phần nhìn vào bên trong hệ nhận dạng.
