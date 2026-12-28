# Tóm tắt nghiên cứu (đọc file này đầu tiên)

Cập nhật: 28/12/2026, ứng với bài báo bản v8 (sửa theo việc 2 đến 6 của `08_evaluation.md`; hai bản phản biện trước ở `06_review_response.md`; kèm tài liệu bổ sung `paper/supplement.pdf`).

## Chủ đề
**Khử nhiễu bằng học sâu ảnh hưởng thế nào tới tiếng nói tiếng Việt: thanh điệu so với nhận dạng tiếng nói (ASR).**

Trên cùng một tín hiệu, khử nhiễu làm thanh **dễ phân loại hơn** (bằng một bộ phân loại âm học) và làm từ **khó nhận dạng hơn**. Bài đặt ba câu hỏi:
1. Mức tăng về thanh có thật không, hay chỉ do cách huấn luyện bộ phân loại?
2. Tính chất nào của tín hiệu đã khử nhiễu làm mất từ: cao độ, nguồn giọng, đường bao phổ, âm đầu hay vần?
3. Một hệ thống nên đưa tín hiệu nào vào hệ nhận dạng?

## Kết quả chính (500 câu, 4 điều kiện nhiễu, tiêu chí ghi trước khi có kết quả)
| | Không xử lý | GTCRN | DPDFNet2 | HarmoChrono | Trộn 50% |
|---|---|---|---|---|---|
| Độ đúng thanh, bộ phân loại C (%) | 64,0 | +5,5 | +11,9 | +10,2 | +7,1 |
| WER Zipformer | 12,0 | +5,5 | +3,4 | +2,0 | −0,5 |
| WER PhoWhisper-small | 18,8 | +9,7 | +4,2 | +2,5 | −1,6 |
| WER Whisper-large-v3 | 19,9 | +12,0 | +5,3 | +3,4 | −0,7 (chưa rõ) |

**Câu hỏi 1: mức tăng về thanh**
- **Có thật, theo mọi đối chứng đã làm.** Bộ phân loại chưa từng thấy tiếng nói đã khử nhiễu vẫn tăng 9,3 điểm với DPDFNet2. Khi nhiễu huấn luyện không trùng gì với nhiễu kiểm tra, mức tăng còn lớn hơn (12,8 điểm); đó là do điểm xuất phát trên tín hiệu có nhiễu thấp hơn, không phải do điểm đến cao hơn (thăm dò).
- Không cần bộ phân loại cũng thấy: số khung có cao độ lệch không quá 50 cent so với bản sạch tăng từ 85% lên 94% (DPDFNet2, đo bằng CREPE).
- Trong bốn thành phần của âm tiết, thanh phục hồi nhiều hơn hẳn âm đầu và âm cuối; âm đầu gần như không phục hồi. So với nguyên âm thì chưa rõ với DPDFNet2 (+8 điểm phần trăm, −1 đến +17), và còn tùy loại nhiễu: thanh hơn khi có tiếng nhiều người nói, nguyên âm hơn khi có nhiễu môi trường.
- Đây là "dễ phân loại hơn", không phải "người nghe rõ hơn": chưa hỏi người nghe nào. Bên trong các hệ nhận dạng, thanh cũng không rõ hơn.

**Câu hỏi 2: điều gì làm mất từ**
- **Thay đổi về đường cao độ không giải thích được phần lớn số từ bị mất** (với DPDFNet2 và GTCRN, chủ yếu khi có tiếng nhiều người nói). Thiệt hại của đường phẳng chủ yếu là do mất chuyển động nhanh của thanh (88 đến 92%), không phải do mất ngữ điệu của câu. Hệ nhận dạng cần cao độ: san phẳng nó làm WER tăng 21,0 điểm với Zipformer và 24,9 điểm với PhoWhisper. Nhưng khi tín hiệu có nhiễu và tín hiệu đã khử nhiễu mang cùng một đường cao độ sạch, mức tăng WER vẫn còn 77 đến 97% tùy hệ và tùy cách tính (DPDFNet2); phép thay cao độ chưa trọn vẹn. Với HarmoChrono và với Whisper-large-v3 thì chưa rõ còn lại bao nhiêu phần.
- **Khi có tiếng nhiều người nói, riêng đường bao phổ bị hỏng đã làm mất từ** (đường bao phổ là thứ phân biệt phụ âm và nguyên âm). Cho hai tín hiệu dùng chung nguồn giọng sạch, khử nhiễu vẫn làm WER tăng 4,5 và 5,4 điểm. Trong nhiễu môi trường thì không thấy tăng. Tính chung, phần này bằng 59% và 37% mức tăng WER, nên chưa thể nói đó là phần lớn.
- So với tiếng nói sạch: riêng đường bao phổ sạch lấp được 95% khoảng cách, riêng nguồn giọng sạch chỉ 22 đến 26%. Khoảng cách này gồm cả phần do chính nhiễu gây ra.
- **Thanh được lợi nhờ các họa âm được khôi phục.** Riêng phần này trong tác động của DPDFNet2 mang lại 97% mức tăng về thanh, nhưng đứng một mình nó cũng làm mất từ (WER tăng 2,2 và 4,1 điểm).
- **Với cùng thời lượng, âm đầu thiệt hơn vần:** chỉ khử nhiễu âm đầu làm WER tăng 2,4 và 4,4 điểm (Zipformer và PhoWhisper), một đoạn vần dài bằng nó chỉ làm tăng 1,2 và 2,3 điểm. Tính cả vần thì vần vẫn nặng, vì vần dài hơn. Kết quả đứng vững khi dịch ranh giới đi 10 đến 20 ms và khi so với phần đầu, phần cuối của vần; trong nhiễu môi trường thì chênh lệch nhỏ hơn. SNR cục bộ thấp hơn của âm đầu có thể giải thích khoảng một nửa chênh lệch (thăm dò).
- Bên trong các hệ nhận dạng, thanh đã đọc được từ tín hiệu có nhiễu với độ đúng 87 đến 88%; khử nhiễu không nâng thêm, còn âm đầu mất 3 đến 5 điểm.

**Câu hỏi 3: nên dùng tín hiệu nào**
- **Khi nhiễu mạnh: bản trộn 50%** (một nửa tín hiệu đã khử nhiễu, một nửa tín hiệu có nhiễu). Nó làm WER của cả hai hệ nhận dạng tiếng Việt giảm và vẫn giữ 7,1 điểm lợi về thanh. Khi nhiễu yếu (15 đến 20 dB) thì bản trộn hầu như không làm WER thay đổi.
- Bản trộn 75% là mức cao nhất mà WER trung bình không tăng; trên lời phỏng vấn, phép kiểm tra "không thua quá 1 điểm" đạt với cả ba hệ nhận dạng. Khi có tiếng nhiều người nói, Zipformer vẫn thiệt 0,8 điểm.
- Trộn có ích nhờ **phần tiếng nói** được trả lại, không phải nhờ nhiễu che méo hay nhờ âm lượng.
- **Huấn luyện không thay được việc trộn:** học tỷ lệ trộn hay cho hệ nhận dạng đọc cả hai tín hiệu đều không hơn bản trộn 50% cố định. Tinh chỉnh trên tiếng nói đã khử nhiễu thì có ích, nhưng hệ đã tinh chỉnh vẫn nhận dạng tốt nhất khi được cho nghe bản trộn (tốt hơn 2,1 điểm so với khi nghe tín hiệu có nhiễu).

**Ngoài tập chính**
- **Giọng nền toàn nam:** mọi tiếng nhiều người nói được trộn từ giọng nam; ở đó DPDFNet2 làm câu do nữ đọc mất nhiều từ hơn câu do nam đọc (thăm dò).
- **Lời phỏng vấn ở cả 63 tỉnh thành (ViMD), trộn thêm nhiễu:** cả ba giả thuyết lặp lại được; thanh tăng và WER tăng ở cả ba vùng.
- **Nhiễu yếu hơn:** từ 0 đến 20 dB, mức tăng WER thu hẹp từ 4,8 xuống 0,8 điểm với Zipformer và từ 5,8 xuống 0,4 điểm với PhoWhisper.
- **Bản ghi có nhiễu tự nhiên, không trộn thêm:** trên video YouTube (ViCocktail), WER tăng 0,6 điểm với Zipformer và 0,8 điểm với PhoWhisper; trên ViMD và FLEURS, mức tăng nhỏ hơn và chỉ thấy ở Zipformer. Ở một phần ba số đoạn YouTube ồn nhất, cả hai tác động đều rõ: thanh +2,2 điểm, WER +0,9 đến +4,5 điểm.
- **Rủi ro bịa câu:** trên video YouTube, sau DPDFNet2, Whisper-large-v3 viết câu kết video tự bịa ("Hãy subscribe cho kênh…") thay cho lời nói ở 53 trong 1.160 đoạn; để nguyên thì chỉ 11 đoạn.

Chi tiết và khoảng tin cậy: `02_findings.md` (mục 20 và 21 cho các kết quả ngày 25/12).

## Loại bài
**Bài phân tích thực nghiệm.** Điểm mới nằm ở việc đo thanh và nhận dạng từ trên cùng tín hiệu, và ở các phép can thiệp đổi từng nhóm tham số của tín hiệu; không có thuật toán mới. Bốn phương pháp tự đề xuất hoặc thử lại trong quá trình làm không đạt tiêu chí đã ghi trước và được báo là không đạt: trộn thích nghi (hai vòng), "hai góc nhìn" (M3), cổng trộn học qua hệ nhận dạng (J1, J2) và hệ nhận dạng đọc cả hai tín hiệu (J5).

## Bài báo không được khẳng định
- "Người nghe nhận thanh tốt hơn": mới đo bằng máy, chưa có người nghe. Vì vậy tên bài nói "dễ phân loại hơn", không nói "rõ hơn".
- "Hệ nhận dạng nghe thanh rõ hơn": bộ dò trong bộ mã hóa cho thấy không.
- "Hệ nhận dạng không cần cao độ": có cần; điều được chứng tỏ là thay đổi về *đường cao độ* không giải thích được phần lớn số từ bị mất. Cao độ cũng chưa phải toàn bộ thanh điệu: chất giọng, trường độ và cường độ chưa được thay.
- "Mỗi phép can thiệp chỉ đổi đúng một tính chất": phép thay đường bao phổ còn làm đổi tính hữu thanh, độ tuần hoàn và mức âm lượng đo được (đã đo trên 100 câu).
- "Âm đầu là nguyên nhân chính": chỉ được nói là với cùng thời lượng thì âm đầu thiệt hơn vần.
- "Huấn luyện hệ nhận dạng trên tiếng nói khử nhiễu là đủ": tác hại chỉ giảm; và mới thử một hệ nhận dạng với một mô hình khử nhiễu.
- "Thanh phục hồi nhiều hơn mọi âm đoạn": so với nguyên âm thì chưa rõ khi lấy mẫu theo người nói, và phụ thuộc loại nhiễu (`02_findings.md` mục 10 và 18).
- "Cao độ giải thích nhiều nhất một phần tư mức tăng WER": con số này không đứng vững (`02_findings.md` mục 22).
- "Khử nhiễu bằng học sâu nói chung": mới thử ba mô hình nhỏ gọn, nhân quả; các can thiệp chủ yếu làm với DPDFNet2 và với hệ nhận dạng chưa tinh chỉnh.
- "Trộn 50% luôn tốt": mức giảm nhỏ và chưa rõ trên Whisper-large-v3. Kỹ thuật này là observation adding, không phải ý mới.
- Kết quả cho nhiễu lớn thu thật, hay cho phương ngữ đã kiểm chứng (vùng của ViMD là nhãn nhóm tỉnh).
- "Đầu tiên": chỉ viết "theo hiểu biết của chúng tôi", vì chưa có tổng quan tài liệu có hệ thống.

## Điểm yếu phản biện sẽ hỏi trước
1. Mọi phép đo thanh là bằng máy. Bộ kiểm tra bằng người nghe đã làm sẵn (`protocol_listening.md`, `listening/`) nhưng chưa có người nghe.
2. Nhiễu lớn đều là trộn nhân tạo; các bản ghi có nhiễu tự nhiên đã thử đều không ồn lắm.
3. Luận điểm "khử nhiễu hại ASR" không mới. Điểm mới là đo thanh và ASR trên cùng tín hiệu, các đối chứng, và các phép can thiệp.
4. Phép can thiệp đầy đủ chỉ làm với DPDFNet2; GTCRN và HarmoChrono được kiểm tra ở mức thăm dò, và vai trò của cao độ còn chưa rõ với HarmoChrono, với Whisper-large-v3 và trong nhiễu môi trường. Cặp tối thiểu chỉ làm với PhoWhisper.
5. Không phải mọi phép kiểm tra đều nằm trong bài: vì giới hạn 6 trang, vài phép (M3, J2, J4, J6, J7) chỉ có trong tài liệu bổ sung, nơi liệt kê mọi phép kiểm tra đã chốt trước, kể cả 6 dòng không đạt.
6. Các bản kế hoạch chỉ có mốc thời gian trong kho mã riêng, chưa có bên thứ ba nào ghi nhận.
7. So sánh âm đầu với vần còn lẫn yếu tố khác: âm đầu có SNR cục bộ thấp hơn; năng lượng và mật độ thông tin chưa được cân bằng.
