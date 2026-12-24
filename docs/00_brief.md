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
2. **Không phải do huấn luyện khớp điều kiện:** bộ phân loại chưa từng thấy tiếng nói khử nhiễu vẫn tăng 9,3 điểm (DPDFNet2). Thanh phục hồi nhiều hơn nguyên âm, âm cuối và âm đầu.
3. **Giới hạn quan trọng:** lợi ích này chỉ có ở đặc trưng âm học. Bên trong các hệ nhận dạng, thanh đã đọc được từ tín hiệu nhiễu với độ đúng 87 đến 88%, và khử nhiễu không nâng thêm; âm đầu thì mất 3 đến 5 điểm.
4. Giữ lại một phần tư tín hiệu gốc (trộn 75%) là đủ để WER trung bình không tăng ở cả ba hệ nhận dạng mà vẫn còn 10,4 điểm lợi về thanh. Khi có tiếng nhiều người nói, Zipformer vẫn thiệt 0,8 điểm, nên trộn 50% an toàn hơn.
5. Trộn có ích nhờ **phần tiếng nói** mà tín hiệu gốc trả lại, không phải nhờ nhiễu che méo (M5, M6): chỉ thêm nhiễu làm WER tăng 4,0 đến 5,9 điểm so với DPDFNet2, chỉ thêm tiếng nói làm WER giảm 9,0 đến 15,1 điểm.
6. **Huấn luyện không thay được việc trộn** (J1 đến J4, 3 lượt mỗi cách): tinh chỉnh PhoWhisper trên tiếng nói khử nhiễu làm tác hại của DPDFNet2 giảm từ +4,2 xuống +1,7 điểm WER nhưng không hết; tỷ lệ trộn học qua hệ nhận dạng không hơn mức cố định 50%; huấn luyện chung cổng trộn và hệ nhận dạng không hơn việc đưa bản trộn 50% cho hệ đã tinh chỉnh.

Chi tiết và khoảng tin cậy: `02_findings.md`.

## Loại bài
**Bài phân tích**, có thêm phần thử phương pháp. Ba phương pháp tự đề xuất trong quá trình làm không đạt tiêu chí đã ghi trước và được báo là không đạt: trộn thích nghi (hai vòng), "hai góc nhìn" (M3) và cổng trộn học qua hệ nhận dạng (J1, J2).

## Bài báo không được khẳng định
- "Người nghe nhận thanh tốt hơn": mới đo bằng máy, chưa có người nghe.
- "Hệ nhận dạng nghe thanh rõ hơn": M4 cho thấy không.
- "Huấn luyện hệ nhận dạng trên tiếng nói khử nhiễu là đủ": J3 cho thấy tác hại chỉ giảm; và mới thử một hệ nhận dạng với một mô hình khử nhiễu.
- Âm đầu là âm mũi giải thích WER tăng: số từ mất trải đều trên mọi loại âm đầu.
- "Trộn 50% luôn tốt": mức giảm nhỏ và chưa rõ trên Whisper-large-v3. Kỹ thuật này là observation adding, không phải ý mới.
- Kết quả cho nhiễu thật: mới thử nhiễu trộn nhân tạo ở 0 và 5 dB.
- "Đầu tiên": chỉ viết "theo hiểu biết của chúng tôi", vì chưa có tổng quan tài liệu có hệ thống.

## Điểm yếu phản biện sẽ hỏi trước
1. Phép đo thanh là bằng máy; cần người nghe để chốt.
2. Nhiễu nhân tạo, giọng đọc; chưa có nhiễu thật và chưa tách vùng miền.
3. Luận điểm "khử nhiễu hại ASR" không mới; điểm mới là đo thanh và ASR trên cùng tín hiệu, các đối chứng, và phần nhìn vào bên trong hệ nhận dạng.
