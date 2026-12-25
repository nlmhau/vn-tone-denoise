# Trả lời bản phản biện ngày 25/12/2026

Bản phản biện chấm bài 7,1/10 và nêu bảy vấn đề lớn, tám điểm nhỏ, năm thí nghiệm nên làm. Tài liệu này ghi lại cho từng điểm: đúng hay không khi đối chiếu với số liệu gốc, đã làm gì, và kết quả ra sao.

**Tóm tắt**
- Cả bảy vấn đề lớn đều có lý ít nhất một phần. Hai vấn đề nặng nhất (chữ "thanh rõ hơn", và câu nhân quả ở phần kết luận) là đúng hoàn toàn; các câu đó đã bị bỏ.
- Trong năm thí nghiệm được đề xuất, ba đã làm đủ và một làm được một phần (nhiễu thực tế, nhưng không mạnh). Trong ba thí nghiệm làm đủ có thí nghiệm mà phản biện chọn "nếu chỉ được làm một": khôi phục riêng từng thành phần của âm tiết. Thiết kế và cách đọc kết quả được chốt trước khi chạy (`protocol_intervention.md`, 26 phép kiểm tra rồi thêm 3 phép của phần S, hiệu chỉnh Holm riêng cho mỗi nhóm).
- Chưa làm được: thí nghiệm người nghe (đã làm sẵn bộ kiểm tra trong `listening/`, chưa có người nghe) và nhiễu lớn thu ngoài thực địa. Hai việc này cần người thật.

**Kết quả chính của các thí nghiệm mới**
- Khử nhiễu đưa cao độ tới gần cao độ của bản ghi sạch (85% → 94% số khung với DPDFNet2), nên mức tăng về thanh không chỉ là chuyện của bộ phân loại.
- Với nhiễu chưa gặp khi huấn luyện, mức tăng về thanh không giảm mà còn lớn hơn.
- Trả lại cao độ sạch cho cả hai tín hiệu, khử nhiễu bằng DPDFNet2 vẫn làm mất phần lớn số từ đó: còn 86 đến 97% mức tăng WER.
- Riêng đường bao phổ bị hỏng đã làm mất từ, ngay cả khi hai tín hiệu dùng chung nguồn giọng sạch (chỉ thấy khi có tiếng nhiều người nói). Với cùng thời lượng, âm đầu thiệt hơn vần.
- Mức tăng về thanh đến từ phần mịn trong tác động của mô hình khử nhiễu, tức là việc khôi phục các họa âm; nhưng phần này cũng không vô hại với từ.
- Mọi khoảng tin cậy đã tính lại theo người nói. Một kết luận phải đổi: với DPDFNet2, thanh phục hồi nhiều hơn âm đầu và âm cuối, nhưng không còn chắc là nhiều hơn nguyên âm (xem vấn đề 6).

## 1. Bảy vấn đề lớn

### Vấn đề 1. "Thanh rõ hơn" mới chỉ là độ đúng của một bộ phân loại
**Đúng.** Bài cũ dùng một chữ rộng hơn phép đo.
- Sửa cách viết: tên bài và mọi chỗ trong bài giờ nói "dễ phân loại hơn", không nói "rõ hơn" theo nghĩa người nghe.
- Thêm phép đo không cần bộ phân loại: so cao độ với bản ghi sạch bằng hai công cụ độc lập (CREPE và Praat).
- Kết quả (đã chốt trước, đạt với cả hai công cụ và cả hai mô hình khử nhiễu): tỷ lệ khung có cao độ lệch không quá 50 cent so với bản ghi sạch tăng từ 85,5% lên 87,5% (GTCRN) và 94,3% (DPDFNet2) theo CREPE; theo Praat, từ 72,2% lên 85,0% và 93,9%.
- Các thước đo mà phản biện nêu tên đều tốt lên sau DPDFNet2 (Praat): sai cao độ thô 17,2% → 2,2%, quyết định hữu thanh sai 18,9% → 7,9%, tương quan đường nét trong âm tiết 0,66 → 0,91, sai số tỷ số hài trên nhiễu 8,2 → 5,2 dB (thăm dò).
- Nhận xét rằng lợi ích đo bằng đặc trưng ngôn điệu lớn gần 2,7 lần lợi ích đo bằng log-mel là chính xác (12,9 so với 4,8 điểm). Một phần lợi ích đúng là nằm ở chỗ bộ trích cao độ làm việc tốt hơn. Phép đo mới cho biết cao độ trích ra có gần bản sạch hơn hay không.
- Chưa làm: hỏi người nghe bản ngữ. Bài nói rõ điều này và không kết luận gì về người nghe.

### Vấn đề 2. Câu nhân quả đi xa hơn bằng chứng
**Đúng.** Câu "Thanh bị hỏng không phải lý do chính…" dựa trên tương quan. Câu này đã bị bỏ và chỉ được thay bằng điều mà phép can thiệp cho phép nói.
- **Phép can thiệp.** Mỗi lần thay đúng một tính chất của tín hiệu rồi đếm lại số từ sai. Cả sáu điều kiện mà phản biện đề nghị đều có, kèm đối chứng tái tổng hợp (mọi tín hiệu được so đều đi qua cùng một phép tái tổng hợp) và đối chứng chỗ ghép (cùng số chỗ nối, cùng thời lượng thay).
  - *Âm đầu và vần (đã chốt trước).* Đạt với cả hai hệ nhận dạng tiếng Việt. Khi chỉ âm đầu được khử nhiễu, WER đã tăng 2,4 điểm với Zipformer (1,9 đến 2,8) và 4,4 điểm với PhoWhisper (3,7 đến 5,0). Khi chỉ một đoạn vần dài đúng bằng âm đầu được khử nhiễu, WER chỉ tăng 1,2 điểm với Zipformer và 2,3 điểm với PhoWhisper. Vậy với cùng thời lượng, khử nhiễu âm đầu làm mất nhiều từ hơn khử nhiễu vần: chênh lệch 1,2 điểm với Zipformer (0,8 đến 1,5) và 2,1 điểm với PhoWhisper (1,5 đến 2,6). Chia cả mức tăng WER cho từng phần, âm đầu gánh 56 đến 77% dù chỉ chiếm 34% thời gian của âm tiết; với GTCRN là 42 đến 45% (thăm dò). Khử nhiễu ở khoảng lặng không gây thiệt hại. Lưu ý: tác động của từng phần khi đứng riêng cộng lại thì lớn hơn tác động của cả câu (Zipformer 4,0 so với 3,4 điểm; PhoWhisper 8,1 so với 4,2 điểm), có thể vì tín hiệu lúc được khử nhiễu lúc không cũng gây khó cho hệ nhận dạng. Vì vậy phần đóng góp được lấy trung bình trên mọi thứ tự ghép, còn phép so âm đầu với vần thì hai bên có cùng kiểu ghép nên không bị ảnh hưởng. Không được hiểu là vần vô hại: vần dài hơn nên cả vần sạch lấp được 76 đến 85% khoảng cách tới tiếng nói sạch, còn âm đầu sạch lấp 58 đến 68%.
  - *Cao độ (đã chốt trước).* Đạt. Hệ nhận dạng cần cao độ: san phẳng cao độ của tín hiệu đã khử nhiễu làm WER tăng 21,0 điểm với Zipformer và 24,9 điểm với PhoWhisper. Nhưng cao độ bị hỏng chỉ giải thích được một phần nhỏ số từ bị mất: khi tín hiệu có nhiễu và tín hiệu đã khử nhiễu mang cùng một đường cao độ sạch, khử nhiễu vẫn làm WER tăng 2,6 điểm với Zipformer (2,0 đến 3,2) và 3,2 điểm với PhoWhisper (2,3 đến 4,2), tức còn lại 86 đến 97% mức tăng ban đầu (DPDFNet2). Với GTCRN cũng vậy (thăm dò): còn lại 87% (80 đến 94) với Zipformer và 93% (86 đến 101) với PhoWhisper. Với DPDFNet2, phần tăng còn lại chủ yếu đến từ tiếng nhiều người nói (4,6 và 6,5 điểm); với nhiễu môi trường, mức tăng vốn nhỏ nên không tách được (0,6 [0,1; 1,2] và 0,0 [−0,6; 0,6]; thăm dò). Với Whisper-large-v3 thì chưa rõ: còn lại 64% (23 đến 107). Thanh dễ phân loại hơn cũng không tự lấy lại được từ (thăm dò): trên tín hiệu có nhiễu, cao độ sạch làm độ đúng thanh tăng 7,1 [6,3; 8,0] điểm mà WER không đổi rõ rệt (−0,1 [−0,4; 0,3] và −0,5 [−1,1; 0,0] điểm). Đường bao phổ sạch giúp nhiều hơn nguồn giọng sạch: riêng đường bao phổ sạch lấp được 95% khoảng cách tới tiếng nói sạch, riêng nguồn giọng sạch lấp 22 đến 26%.
  - *Đường bao phổ, tách riêng phần do mô hình khử nhiễu gây ra (phần S, đã chốt trước trong một bản thiết kế viết sau).* Con số 95% ở trên có một lỗ hổng: khoảng cách tới tiếng nói sạch gồm cả phần do chính nhiễu gây ra. Bản gửi lần đầu chưa nói rõ điều này. Phép kiểm tra mới lấp lỗ hổng đó: đạt với cả hai hệ. Khi tín hiệu có nhiễu và tín hiệu đã khử nhiễu dùng chung một nguồn giọng sạch và chỉ khác nhau ở đường bao phổ, đường bao phổ đã khử nhiễu vẫn làm WER tăng 2,0 điểm với Zipformer (1,4 đến 2,6) và 1,6 điểm với PhoWhisper (0,8 đến 2,3). Tác động này chỉ thấy khi có tiếng nhiều người nói (tăng 4,5 và 5,4 điểm); trong nhiễu môi trường thì không (−0,6 và −2,3 điểm). Phép so trong nhiễu môi trường kém rõ hơn, vì ở đó chính nguồn giọng sạch đã làm WER của tín hiệu có nhiễu tăng 2,0 và 3,5 điểm (thăm dò). Phần do riêng đường bao phổ bằng 59% (45 đến 73) mức tăng WER với Zipformer và 37% (20 đến 53) với PhoWhisper. Vì vậy chưa thể nói đó là *phần lớn* mức tăng: quy tắc chốt trước đòi cận dưới phải trên một nửa với cả hai hệ.
  - *Phần nào trong tác động của mô hình khử nhiễu giúp thanh (phần S, đã chốt trước).* Đạt. Riêng phần mịn trong mức khuếch đại của DPDFNet2 (các họa âm và chi tiết hẹp) đã làm độ đúng thanh tăng 11,5 điểm, bằng 97% (90 đến 103) mức tăng của cả mô hình, nhưng đứng một mình nó cũng làm WER tăng 2,2 điểm với Zipformer và 4,1 điểm với PhoWhisper (thăm dò). Riêng phần thô (mức to nhỏ và hình dạng trơn theo tần số) chỉ làm độ đúng thanh tăng 3,2 điểm và làm WER tăng 2,9 và 4,8 điểm. Chênh lệch về thanh giữa hai phần là 8,3 điểm (7,0 đến 9,7). Cả hai phần cùng lúc chỉ làm WER tăng 2,5 và 2,9 điểm, ít hơn nhiều so với tổng của hai phần, nên không thể chia số từ bị mất cho từng phần.
  - *HarmoChrono (thăm dò).* Riêng kết luận về cao độ thì **chưa rõ** với HarmoChrono. Với cao độ sạch ở cả hai tín hiệu, WER vẫn tăng 0,8 điểm với Zipformer (0,4 đến 1,3) và 1,2 điểm với PhoWhisper (0,6 đến 1,8). Nhưng mức tăng ban đầu của mô hình này nhỏ, nên không biết chắc bao nhiêu phần của nó còn lại: 60% (34 đến 91) với Zipformer và 90% (46 đến 160) với PhoWhisper. Quy tắc chốt trước đòi cận dưới phải trên một nửa, và cả hai hệ đều không đạt. Đường bao phổ sạch cũng giúp nhiều hơn nguồn giọng sạch (7,1 điểm với Zipformer và 12,7 điểm với PhoWhisper). Âm đầu cũng thiệt hơn phần vần dài bằng nó (0,7 điểm với Zipformer và 1,6 điểm với PhoWhisper).
- **Ví dụ giả định của phản biện** (90% âm tiết dễ được lợi, 10% âm tiết quan trọng bị thiệt, nên số trung bình đánh lừa) kiểm được trên số liệu có sẵn. Chúng tôi lấy mọi âm tiết được chấm, không chọn theo kết quả nhận dạng. Với DPDFNet2, 10% số âm tiết bị phân loại thanh kém đi. Chúng gánh 21% số từ sai tăng thêm của Zipformer, 18% của PhoWhisper và 17% của Whisper-large-v3 (thăm dò). Vậy tình huống đó có thật nhưng chỉ giải thích khoảng một phần năm; bốn phần năm còn lại rơi vào âm tiết có thanh được phân loại không kém trước. Âm đầu gánh nhiều hơn: 14% số âm tiết bị kém đi ở âm đầu gánh 26 đến 29%.
- Phân tích 2.549 âm tiết được chọn theo chính lỗi nhận dạng đã bị bỏ khỏi bài, vì đúng là có nguy cơ sai lệch do cách chọn mẫu.

### Vấn đề 3. Bộ dò tuyến tính không cho biết hệ nhận dạng dùng thông tin nào
**Đúng.** Bài giờ viết rõ: bộ dò cho biết điều gì *đọc được*, không cho biết điều gì *được dùng*.
- Thêm phép thử cặp tối thiểu như phản biện đề nghị: để chính PhoWhisper chọn giữa các âm tiết chỉ khác thanh, và giữa các âm tiết chỉ khác âm đầu.
- Kết quả (đạt): PhoWhisper được cho nghe đoạn âm thanh và biết trước các từ đúng ở bên trái, rồi phải chọn giữa âm tiết đúng và các âm tiết chỉ khác thanh, hoặc chỉ khác âm đầu. Tỷ lệ chọn đúng âm đầu: 96,7% với tín hiệu có nhiễu, 95,1% sau DPDFNet2; chọn đúng thanh: 98,3% và 98,1%. Vậy khi chính hệ nhận dạng quyết định, khử nhiễu không làm nó chọn thanh tốt hơn, còn âm đầu thì mất rõ rệt: âm đầu mất nhiều hơn thanh 1,3 điểm (1,0 đến 1,6). Bản trộn 50% thì cải thiện nhẹ cả hai lựa chọn (+0,2 điểm với âm đầu, +0,2 điểm với thanh; thăm dò). **Phần đoán theo ngữ cảnh (thăm dò):** khi chỉ được nghe im lặng, PhoWhisper vẫn chọn đúng 86,7% số thanh và 70,5% số âm đầu, tức là nó đoán được nhiều từ ngữ cảnh. Vì vậy mình xét riêng những âm tiết mà ngữ cảnh một mình đoán sai: DPDFNet2 làm âm đầu mất 3,0 điểm, thanh thay đổi −0,5 điểm (−1,3 đến 0,4), chênh lệch 2,5 điểm (1,5 đến 3,5). Kết luận không đổi mà còn rõ hơn.
- Về độ ổn định qua nhiều lần huấn luyện: các bộ dò này không có phần ngẫu nhiên (trọng số bắt đầu từ 0, mỗi bước dùng toàn bộ dữ liệu), nên huấn luyện lại cho đúng kết quả cũ. Bản huấn luyện ngắn hơn bốn lần cũng đã được báo cáo từ trước (`protocol_mechanism.md`).
- Chưa làm: can thiệp thẳng vào biểu diễn bên trong hệ nhận dạng. Phép can thiệp trên tín hiệu ở vấn đề 2 trả lời câu hỏi chính theo cách trực tiếp hơn.

### Vấn đề 4. Nhiễu huấn luyện và nhiễu kiểm tra trùng nhau
**Đúng, và mức trùng là toàn bộ:** 307 trên 307 bản ghi ESC-50 và 361 trên 361 bản ghi FLEURS dùng làm nhiễu kiểm tra cũng có trong nhiễu huấn luyện. Câu "có lợi như nhau cho cả hai bản" là một giả định chưa kiểm chứng; câu đó đã bị bỏ.
- Huấn luyện lại các bộ phân loại với nhiễu không chung bản ghi nào, lớp âm thanh nào và người nói nào với nhiễu kiểm tra, cạnh một bản đối chứng dùng nhiễu cũ, mỗi bản ba lần.
- Kết quả (đã chốt trước, đạt cả ba phép kiểm tra): với nhiễu chưa gặp, độ đúng thanh sau DPDFNet2 tăng 12,8 điểm (11,3 đến 14,3), so với 9,3 điểm khi nhiễu trùng nhau; sau GTCRN tăng 5,0 điểm (4,1 đến 5,9), so với 2,9 điểm khi nhiễu trùng nhau. Vậy nhiễu trùng nhau đã làm lợi ích trông *nhỏ đi*, không phải lớn lên. Từng lần trong ba lần huấn luyện cũng cho kết quả gần nhau (12,1 đến 13,3 và 4,5 đến 5,3 điểm).
- Thứ tự phục hồi cũng giữ nguyên: DPDFNet2 trả lại 37% phần mất của thanh, 28% của nguyên âm, 12% của âm cuối và 3% của âm đầu.

### Vấn đề 5. Bằng chứng trên nhiễu tự nhiên yếu hơn
**Đúng.** Bài giờ dành riêng một đoạn cho việc này, và thêm hai thí nghiệm.
- *Nhiễu yếu dần (đã chốt trước).* Nhiễu càng yếu thì khử nhiễu càng ít làm mất từ: từ 0 đến 20 dB, mức tăng WER thu hẹp từ 4,8 xuống 0,8 điểm với Zipformer và từ 5,8 xuống 0,4 điểm với PhoWhisper. Lợi ích về thanh cũng thu hẹp. Mức SNR ở đây là SNR khi trộn; bộ ước lượng của chúng tôi cho con số cao hơn, nên các bản ghi có nhiễu tự nhiên tương ứng với khoảng 8 đến 16 dB trên thang này.
- *ViCocktail, video YouTube có nhiễu tự nhiên (đã chốt trước).* Đạt với cả hai hệ nhận dạng: DPDFNet2 làm WER thay đổi +0,6 điểm (0,3 đến 1,1) với Zipformer và +0,8 điểm (0,4 đến 1,4) với PhoWhisper. Đơn vị lấy mẫu là 20 video, không phải từng đoạn, nên khoảng tin cậy đã tính tới việc các đoạn cùng video giống nhau. Các video này không ồn lắm (SNR ước lượng trung vị 24,4 dB). Ở một phần ba số đoạn ồn nhất, cả hai tác động đều rõ (thăm dò): độ đúng thanh tăng 2,2 điểm (0,5 đến 3,5), WER tăng 0,9; 1,8 và 4,5 điểm với Zipformer, PhoWhisper và Whisper-large-v3. Với bản trộn 50%, không thấy WER tăng ở hệ nào. **Whisper-large-v3 bịa câu (thăm dò):** sau DPDFNet2, ở 53 trong 1.160 đoạn, hệ này viết một câu kết video kiểu "Hãy subscribe cho kênh…" thay cho lời nói; không khử nhiễu thì chỉ 11 đoạn, với bản trộn 50% là 10 đoạn. Gần như toàn bộ mức tăng WER 5,3 điểm (3,4 đến 7,5) của Whisper-large-v3 nằm ở các đoạn này (`results/intervention/invented.json`, chỉ có số đếm). Kho mã không chứa âm thanh, nhãn hay bản chép lời nào của ViCocktail vì trang dữ liệu không ghi giấy phép.
- Hai phép thử này không tách hết được hai khả năng mà phản biện nêu (do nhiễu yếu, hay do nhiễu thật khác nhiễu trộn). Nhiễu lớn thu ngoài thực địa vẫn là việc cần làm.

### Vấn đề 6. Một số kết luận thống kê quá mạnh
**Phần lớn đúng.**
- **Lấy mẫu theo người nói.** Mọi khoảng tin cậy trong bài đã được tính lại, lấy mẫu theo 19 người nói của VIVOS (FLEURS không ghi người nói nên vẫn theo câu). Trong 6.489 khoảng, độ rộng gần như không đổi (trung vị 1,02 lần), nhưng 90 khoảng đổi kết luận về việc có chứa số 0 hay không (`results/paper/unit_compare.txt`).
  - **Một trong 90 khoảng đó là phép kiểm tra đã chốt trước M2.** Câu hỏi là thanh có phục hồi nhiều hơn từng loại âm đoạn không. Với DPDFNet2, phần phục hồi của thanh lớn hơn của nguyên âm 7,7 điểm phần trăm: lấy mẫu theo câu, như bản thiết kế viết, khoảng tin cậy là 1,1 đến 14,3; lấy mẫu theo người nói là −1,3 đến 16,5. So với âm đầu (+31) và âm cuối (+19) thì vẫn rõ. Bài giờ ghi cả hai khoảng và không còn nói thanh hơn *mọi* âm đoạn.
  - Bản trả lời gửi lần đầu viết "không kết luận nào phải đổi". Câu đó sai: một file thống kê đã bị bỏ sót khi tính lại. Lượt đọc kiểm tra sau đó phát hiện ra.
- **Giữ mọi điều kiện của một câu trong cùng lần lấy mẫu:** đã làm như vậy từ đầu; bài giờ nói rõ.
- **Nhiều phép kiểm tra.** Hiệu chỉnh Holm cho 26 phép kiểm tra mới, cho riêng 3 phép của phần S (gộp cả 29 phép thì vẫn đạt), và cho riêng nhóm H1 đến H3 (tất cả vẫn đạt, p sau hiệu chỉnh là 0,0008).
- **Nhiều hạt giống:** bộ phân loại mới (vấn đề 4) chạy ba lần mỗi bản; mọi mô hình tinh chỉnh cũng chạy ba lần từ trước.
- **Bản trộn 75%:** chữ "xóa hoàn toàn" đúng là quá mạnh và đã bị bỏ. Thay vào đó là phép kiểm tra "không thua kém" với ngưỡng 1 điểm, chốt trước, chạy trên 300 bản ghi ViMD mà bản trộn này chưa từng được thử: Zipformer +0,2 (−0,2 đến +0,6), PhoWhisper −1,3 (−1,9 đến −0,8), Whisper-large-v3 −0,5 (−1,6 đến +0,7, WER mỗi câu giới hạn ở 100%). Cả ba đều dưới ngưỡng.
- **Tách phần xác nhận và phần thăm dò:** trong bài, mỗi kết quả giờ ghi "đã chốt trước" hoặc "thăm dò".

### Vấn đề 7. Thí nghiệm trộn chưa tách được cơ chế
**Đúng một phần.** Các thông tin mà phản biện yêu cầu:
- Căn chỉnh thời gian: đầu ra của GTCRN và DPDFNet2 trùng khớp với tín hiệu vào (lệch 0 mẫu ở 3.999 trên 4.000 đoạn; `results/intervention/alignment.json`). Bài đã thêm câu này.
- Mức tín hiệu: phép thử chính không chuẩn hóa mức. Mô hình khử nhiễu làm chính tiếng nói nhỏ đi: trung vị 3,55 dB với GTCRN và 1,05 dB với DPDFNet2 (cùng file).
- Kiểm soát năng lượng:
  - Đưa mọi tín hiệu về cùng mức −26 dB rồi chép lời lại (thăm dò): các chênh lệch gần như không đổi. DPDFNet2 vẫn làm WER tăng 3,4 điểm với Zipformer và 4,3 điểm với PhoWhisper. Âm lượng không phải nguyên nhân.
  - Cũng ở cùng mức, chỉ trả lại một phần tư tiếng nói làm WER đổi −9,0 và −14,3 điểm, còn chỉ trả lại một phần tư nhiễu làm WER đổi +3,9 và +6,1 điểm. Vậy lợi ích của bản trộn đến từ phần tiếng nói mà mô hình khử nhiễu đã xóa, không phải từ năng lượng hay từ nhiễu.
- Thành phần âm học nào có ích: phép can thiệp ở vấn đề 2 trả lời một phần (đường bao phổ so với nguồn giọng, phần thô so với phần mịn). Về pha: áp lại chính mức khuếch đại của DPDFNet2 lên tín hiệu có nhiễu, giữ pha của tín hiệu có nhiễu và không giảm tần số nào quá 50 dB, thì WER *thấp hơn* đầu ra của DPDFNet2: −0,8 [−1,1; −0,6] điểm với Zipformer, −1,3 [−1,7; −1,0] điểm với PhoWhisper (thăm dò); hai thay đổi này chưa được tách riêng. Riêng tỷ lệ tín hiệu trên méo thì vẫn chưa tách.

## 2. Các điểm nhỏ
Tám dòng đầu là tám điểm trong bảng "điểm bất thường nhỏ" của bản phản biện; hai dòng cuối nằm ở các mục khác của nó.

| Điểm | Kiểm tra | Đã làm |
|---|---|---|
| 7.977 từ nhưng chỉ chấm 7.883 âm tiết | 94 từ còn lại là tên riêng nước ngoài và chữ viết tắt, không có thanh tiếng Việt | Ghi trong mục III-C |
| 8 bit và 16 bit dùng xen kẽ (3,85 so với 4,2) | Đúng: 3,85 là lần chạy đã chốt trước (8 bit), 4,2 là bản 16 bit | Mọi con số của PhoWhisper trong bài giờ dùng 16 bit; con số 8 bit của phép thử đã chốt trước được ghi cạnh bên. Hai bản lệch nhau nhiều nhất 0,4 điểm |
| Whisper giảm từ 13,4 xuống 12,9 với DPDFNet2 | Đúng, ở nhiễu môi trường 5 dB; khoảng tin cậy có chứa 0 | Bài viết: không điều kiện nào có mức giảm vượt sai số |
| GTCRN làm biến thể B giảm 0,8 điểm | Đúng | Nêu trong lời văn, không nói mọi cấu hình đều được lợi |
| Thanh và nguyên âm đảo chiều theo loại nhiễu | Đúng. Chênh lệch giữa hai loại nhiễu là 56 điểm phần trăm (42 đến 72), rất rõ | Nêu ngay cạnh kết quả gộp, ghi "thăm dò" |
| Khoảng tin cậy 97,5% | Dùng khi hai mô hình được so với cùng một mốc | Giải thích ngay tại chỗ |
| ViMD sạch chỉ đạt 61,3% | Không phải do nhiễu: miền Trung 56,6%, miền Bắc 58,8%, miền Nam 68,5%. Tốc độ nói và chất lượng căn chỉnh chỉ giải thích vài điểm; gộp hỏi với ngã chỉ thêm 1 đến 2 điểm | Thêm giải thích. Nếu lấy quyết định của bộ phân loại trên bản sạch làm chuẩn thay cho chính tả, DPDFNet2 vẫn làm độ đúng tăng 13,3 điểm |
| Nguồn là bản thảo, preprint, GitHub | Đúng | Thêm số phiên bản arXiv, mã commit và ngày truy cập. Một bài ghi là preprint thực ra đã đăng ở ICASSP 2025; đã sửa |
| WER tính theo âm tiết | Đúng | Ghi ngay trong tóm tắt và ở mục III-B |
| Bản thiết kế nằm trong kho riêng | Đúng | Bài nói rõ đây không phải nơi đăng ký công khai. Đưa kho mã lên GitHub sẽ cho dấu thời gian kiểm chứng được; việc này cần tác giả |

## 3. Năm thí nghiệm được đề xuất
| Thí nghiệm | Tình trạng |
|---|---|
| 1. Độ trung thực của cao độ và chất giọng so với bản sạch | Đã làm (phần C). Chất giọng mới đo bằng tỷ số hài trên nhiễu |
| 2. Tách hoàn toàn nhiễu huấn luyện và nhiễu kiểm tra | Đã làm (phần D) |
| 3. Phục hồi riêng thanh và âm đầu | Đã làm (phần A và B), xem bảng dưới |
| 4. Người nghe bản ngữ | Chưa làm, cần người thật |
| 5. Nhiễu thực tế mạnh, nhiều môi trường | Mới làm một phần: nhiễu tự nhiên trong video YouTube (phần V), không mạnh |

Sáu điều kiện của phản biện và tỷ lệ phục hồi R = (WER đã khử nhiễu − WER sau khi phục hồi) / (WER đã khử nhiễu − WER có nhiễu), gộp bốn điều kiện nhiễu, DPDFNet2:

| Điều kiện | Tín hiệu | Zipformer: WER (%) và R | PhoWhisper: WER (%) và R | Whisper-large-v3: WER (%) và R |
|---|---|---|---|---|
| A | Có nhiễu | 12,1 | 18,8 | 19,9 |
| B | Đã khử nhiễu | 15,4 | 23,0 | 25,2 |
| D | B, âm đầu sạch | 8,2; R = 214% (179 đến 262) | 12,6; R = 246% (205 đến 306) | 13,2; R = 226% (177 đến 335) |
| E | B, vần sạch | 6,4; R = 269% (223 đến 330) | 9,3; R = 323% (267 đến 404) | 10,7; R = 272% (210 đến 416) |
| A′ | Có nhiễu, tái tổng hợp | 13,1 | 20,3 | 21,0 |
| B′ | Đã khử nhiễu, tái tổng hợp | 16,1 | 23,7 | 25,8 |
| C | B′, cao độ sạch | 15,6; R = 17% (8 đến 28) | 23,0; R = 19% (−3 đến 39) | 25,2; R = 13% (−10 đến 32) |
| F | B′, cao độ sạch và âm đầu sạch | 7,9; R = 273% (222 đến 345) | 12,2; R = 342% (274 đến 453) | 13,4; R = 259% (203 đến 365) |

Điều kiện C và F đi qua phép tái tổng hợp nên được so với A′ và B′, là hai tín hiệu gốc cũng đã tái tổng hợp.

Tỷ lệ 100% nghĩa là WER trở về mức của tín hiệu có nhiễu; lớn hơn 100% nghĩa là tốt hơn cả tín hiệu có nhiễu, vì phần được thay lấy từ bản ghi sạch. Vì vậy bài dùng một thước đo khác: phần khoảng cách tới tiếng nói sạch mà mỗi phép phục hồi lấp được.

## 4. Tên bài và kết luận
- Tên bài theo tinh thần phương án 1 của phản biện: *Tones Easier to Classify, Words Harder to Recognise: What Speech Enhancement Does to Vietnamese* (bản gửi lần đầu có thêm chữ "Neural" và "Speech"; đã rút gọn để tên còn hai dòng).
- Phần kết luận viết lại theo hướng thận trọng mà phản biện đề nghị. Khác biệt: nay đã có phép can thiệp nên kết luận được nói thêm đúng những điều mà phép kiểm tra đã chốt trước cho phép.

## 5. Những điều tự phát hiện khi kiểm tra
- **Một lượt đọc độc lập nữa (trưa 25/12)** đối chiếu cả hai bản bài với số liệu và nêu 30 điểm. Kiểm lại thì điểm nào cũng có lý, và cả 30 đã được sửa ở cả hai bản. Hai lỗi thật: ở mục về bộ mã hóa, mức giảm của âm đầu với PhoWhisper và với Whisper-large-v3 bị đặt ngược nhau (đúng là 4,7 và 4,3 điểm); và câu "khi có tiếng nhiều người nói, mọi mô hình khử nhiễu vẫn làm tăng độ đúng thanh điệu" chỉ đúng với bộ phân loại C cố định. Phần lớn các điểm còn lại là câu nói rộng hơn số liệu (ví dụ lời khuyên dùng bản trộn 50% thiếu điều kiện "khi nhiễu mạnh") hoặc câu dễ hiểu sai. Bài giờ cũng nói rõ rằng kho mã còn những phép kiểm tra không đưa vào bài, trong đó có phép không đạt.
- **Đếm lại bằng mã riêng.** Để một lỗi trong mã phân tích không thể tự xác nhận chính nó, các con số chính (WER, độ đúng thanh, khoảng tin cậy) đã được tính lại từ bản chép lời thô bằng một đoạn mã viết riêng (`scripts/independent_check.py`): khớp cả. Ngoài ra `scripts/recompute_stats.py` tính lại mọi file thống kê trong một bản sao rồi so từng con số.
- **Một lỗi của chính bản v6 đầu tiên:** thống kê của phép kiểm tra M2 chưa được tính lại theo người nói, nên bài khi đó vẫn khẳng định thanh phục hồi nhiều hơn mọi âm đoạn. Hai lượt đọc độc lập sau khi sửa bài đã phát hiện ra. Đã tính lại, sửa cả hai bản bài, và thêm một câu kiểm tra tự động để lỗi này không lặp lại.
- Một ý tưởng nảy ra khi thiết kế các phép can thiệp đã bị bỏ: chỉ giữ lại phần tác động của mô hình khử nhiễu lên cấu trúc hài. Trên 40 câu dễ, cách này có vẻ vừa giữ được thanh vừa không làm mất từ; trên 198 câu phát triển thì không (WER 22,0% so với 16,0% của tín hiệu có nhiễu). Phần S xác nhận trên 500 câu: WER tăng 2,2 và 4,1 điểm. Ghi trong `protocol_intervention.md`.
- Lời khuyên "đừng thêm mô hình chỉ để tăng quy mô" được làm theo: không thêm hệ nhận dạng hay mô hình khử nhiễu nào.
- Câu cũ "nhiễu trùng nhau có lợi như nhau cho cả hai bản" không chỉ chưa được kiểm chứng mà còn sai: nhiễu trùng nhau có lợi cho tín hiệu *có nhiễu* nhiều hơn.
- Một rủi ro thực tế mà WER trung bình che mất: trên video YouTube, sau khi khử nhiễu bằng DPDFNet2, Whisper-large-v3 thay hẳn lời nói bằng một câu kết video tự bịa ở 53 trong 1.160 đoạn, so với 11 đoạn khi để nguyên. Bài có nêu (thăm dò).

---

# Trả lời bản phản biện thứ hai (25/12/2026, trên bản v6)

Bản phản biện thứ hai chấm bài 8,1/10 (chấp nhận yếu) và nêu bảy vấn đề còn lại, hai nhận xét riêng (mục 4.3 và mục 6 của bản phản biện), một nhận xét về trình bày, và năm việc nên làm trước khi nộp. Cách làm như lần trước: đối chiếu từng điểm với số liệu gốc, sửa cả hai bản bài, và chạy các phép kiểm tra còn thiếu mà làm được. Các phép kiểm tra mới được chốt trong `protocol_intervention.md` (phần T) trước khi chạy.

**Tóm tắt**
- Cả bảy vấn đề đều có lý. Hai điểm đúng hoàn toàn: tỷ lệ 86% và 97% không tính lại được từ các bảng trong bài (vấn đề 3), và mức tăng lớn hơn với nhiễu chưa gặp là do điểm xuất phát thấp hơn (mục 4.3). Năm điểm còn lại là chuyện câu chữ nói rộng hơn bằng chứng, thiếu phép đối chứng, hoặc thiếu minh bạch.
- Cả năm việc nên làm trước khi nộp đều đã làm. Lời khuyên không thêm hệ nhận dạng hay mô hình khử nhiễu được làm theo.
- Bốn phép kiểm tra mới đã chốt trước (phần T) đều đạt. Một cách đọc đã chốt trước thì **không đạt**: SNR cục bộ thấp hơn của âm đầu có thể giải thích một phần chênh lệch giữa âm đầu và vần; bài nói đúng như vậy.
- Bài nay kèm một tài liệu bổ sung (`paper/supplement.pdf` 13 trang, `paper/supplement_vi.pdf` 14 trang), sinh tự động từ file kết quả.
- Vẫn chưa làm được: kiểm tra bằng người nghe, nhiễu mạnh thu ngoài thực địa, và một mốc thời gian công khai cho bản kế hoạch. Cả ba cần người thật hoặc một bên thứ ba.

## 1. Bảy vấn đề còn lại

### Vấn đề 1. "Mỗi lần thay đúng một tính chất của tín hiệu" là nói quá
**Đúng.** Phép tái tổng hợp thay một nhóm tham số, không bảo đảm các tính chất khác đứng yên.
- Câu chữ: cả hai bản nay viết "mỗi lần thay một nhóm tham số" (tóm tắt, đóng góp 2, chú thích Hình 2).
- Đo tính chọn lọc (phần T3, 100 câu, 400 đoạn): với mỗi phép thay, đo xem cao độ, tính hữu thanh, đường bao phổ, mức âm lượng và độ tuần hoàn của đầu ra đổi bao nhiêu, so với một thước đo là cặp tín hiệu mà thí nghiệm bàn tới. Quy tắc chốt trước: thay đổi dưới một phần tư thước đo thì coi là nhỏ.
- Kết quả: áp đường cao độ sạch (lên tín hiệu có nhiễu hoặc đã khử nhiễu) và thay nguồn giọng thì chỉ đổi đúng thứ cần đổi. Áp đường cao độ phẳng làm mức âm lượng đổi 0,77 dB, vừa quá ngưỡng 0,70 dB. Thay đường bao phổ thì tính hữu thanh, độ tuần hoàn và mức âm lượng đo được ở đầu ra cũng đổi theo; ở phép thay trong bộ mã hóa giọng (phần B), cả cao độ đo được cũng đổi. Cách hiểu của chúng tôi: mức âm lượng thuộc về đường bao phổ theo định nghĩa của bộ mã hóa giọng, và bộ dò cao độ quyết định theo mức âm lượng và hình dạng phổ.
- Bài nói rõ điều này ở phần phương pháp và phần hạn chế, và dẫn sang bảng đầy đủ trong tài liệu bổ sung (mục 6). Thí nghiệm S1 vì vậy được đọc là thí nghiệm về "đường bao phổ theo định nghĩa của bộ mã hóa giọng".

### Vấn đề 2. Cao độ không phải là toàn bộ thanh điệu; đường phẳng xóa cả ngữ điệu
**Đúng.**
- Câu chữ: dùng đúng hướng viết mà phản biện đề nghị. Tiêu đề đoạn nay là "Phần lớn không phải do đường cao độ"; phần tóm tắt và kết luận viết "thay đổi về đường cao độ không giải thích được phần lớn số từ bị mất, trong các điều kiện đã kiểm tra". Phần hạn chế thêm: chất giọng, trường độ và cường độ chưa được thay.
- Phép kiểm tra mới T2 (đã chốt trước, 500 câu): tách đường cao độ sạch thành phần chậm (trung bình trong một giây, tức ngữ điệu của câu) và phần nhanh (phần còn lại, tức chuyển động của thanh). Chỉ giữ phần chậm thì WER tăng 18,8 điểm (Zipformer) và 23,4 điểm (PhoWhisper) so với đường sạch, bằng 87,5% (84,6 đến 90,7) và 92,0% (89,2 đến 94,7) thiệt hại của đường phẳng. Chỉ giữ phần nhanh thì WER tăng 2,6 và 3,8 điểm. Vậy thiệt hại của đường phẳng chủ yếu là do mất chuyển động của thanh, không phải do mất ngữ điệu.
- Phép kiểm chứng thao tác đạt: độ đúng của bộ phân loại A là 79,7% với đường sạch, 74,9% khi chỉ có phần nhanh, 37,1% khi chỉ có phần chậm và 32,4% với đường phẳng.

### Vấn đề 3. Tỷ lệ 86% và 97% không tính lại được; khoảng tin cậy của PhoWhisper rộng
**Đúng hoàn toàn.** Hai tỷ lệ này tính từ bốn tín hiệu đã tái tổng hợp, không có trong Bảng I.
- Bài nay in công thức kèm bốn giá trị WER: (15,58 − 12,99)/(16,11 − 13,08) với Zipformer và (23,01 − 19,77)/(23,66 − 20,31) với PhoWhisper.
- Tài liệu bổ sung có bảng WER của mọi tín hiệu tái tổng hợp (mục 5) và giải thích vì sao mẫu số là mức tăng giữa hai tín hiệu đã tái tổng hợp: riêng việc tái tổng hợp đã làm WER đổi một ít, nên cả tử số lẫn mẫu số phải cùng đi qua bước này.
- Khoảng tin cậy: phần tóm tắt nay ghi "khoảng tin cậy 95% từ 74% trở lên"; phần kết quả viết "đường cao độ chỉ có thể giải thích nhiều nhất khoảng một phần tư mức tăng". Bài không có câu nào nói cao độ chỉ đóng góp 3%.

### Vấn đề 4. So sánh âm đầu với phần giữa vần còn lẫn yếu tố khác
**Đúng một phần.** Đã làm bốn trong các phép đối chứng được đề nghị:
- *Dịch ranh giới* (T1, đã chốt trước): dịch đoạn âm đầu đi 10 và 20 ms về mỗi phía. Tính trung bình bốn đoạn đã dịch, WER vẫn tăng nhiều hơn phần giữa vần 1,2 điểm (0,9 đến 1,5) với Zipformer và 2,1 điểm (1,6 đến 2,5) với PhoWhisper. Vậy kết quả không phụ thuộc vào sai số căn chỉnh cỡ 20 ms.
- *Phần đầu, giữa và cuối vần*: âm đầu gây thiệt hại nhiều hơn cả ba phần (1,0 đến 2,1 điểm, gộp bốn điều kiện nhiễu, khoảng tin cậy đều trên 0).
- *Theo loại nhiễu*: khi có tiếng nhiều người nói, mọi chênh lệch đều rõ. Trong nhiễu môi trường các chênh lệch nhỏ hơn, và với PhoWhisper thì chênh lệch so với phần đầu vần (+0,4; −0,2 đến +1,0) và phần cuối vần (+0,3; −0,2 đến +0,9) không rõ. Bài ghi rõ giới hạn này.
- *Loại phụ âm*: chênh lệch có ở cả phụ âm tắc, xát và mũi, với cả hai hệ nhận dạng.
- *SNR cục bộ*: âm đầu có SNR cục bộ thấp hơn (1,6 so với 5,3 dB). Chia các âm tiết thành ba khoảng theo SNR cục bộ thì trong từng khoảng âm đầu vẫn mất nhiều hơn, nhưng không phải khoảng nào cũng rõ (Zipformer ở khoảng thấp nhất: +0,7; −0,0 đến +1,5; PhoWhisper ở khoảng cao nhất: +0,4; −0,3 đến +1,0). Bản kế hoạch ghi: chỉ được nói "SNR thấp hơn không giải thích được kết quả" khi mọi khoảng đều rõ. Điều kiện đó **không đạt**, nên bài viết: SNR cục bộ thấp hơn có thể giải thích một phần chênh lệch.
- Chưa làm: cân bằng năng lượng, tính hữu thanh và mật độ thông tin. Tên đoạn trong bài vẫn là "âm đầu gây thiệt hại nhiều hơn tỷ lệ thời gian của nó", không nói âm đầu "quan trọng hơn" theo nghĩa nào khác.

### Vấn đề 5. Cặp tối thiểu: số ứng viên của thanh và của âm đầu khác nhau
**Đúng một phần.** Trung bình mỗi từ có 2,5 thanh khác nhưng 10,5 âm đầu khác, nên hai phép chọn không dễ như nhau.
- Phép so mới (thăm dò, phần T4): cho hệ chọn giữa âm tiết đúng và *từng* ứng viên một, tức xác suất đoán mò là 50% ở cả hai phép. Trên cùng các từ, âm đầu vẫn mất nhiều hơn thanh 0,2 điểm (0,1 đến 0,3).
- Hai phép chặt hơn cho cùng hướng: chỉ lấy ứng viên có cùng số token (+0,4; 0,1 đến 0,6) và chỉ lấy ứng viên có tần suất không thấp hơn âm tiết đúng (+1,0; 0,5 đến 1,5).
- Bài in phép so công bằng này cạnh phép kiểm tra đã chốt trước; bảng đầy đủ nằm ở mục 9 của tài liệu bổ sung.

### Vấn đề 6. Bằng chứng trên nhiễu tự nhiên vẫn yếu
**Đúng, và không sửa được nếu không thu âm mới.** Bài tiếp tục ghi đây là hạn chế chính và là việc cần làm tiếp.
- Thêm (thăm dò): ở một phần ba số đoạn ồn nhất của ViCocktail, độ đúng thanh tăng 2,2 điểm (0,5 đến 3,5) và WER của cả ba hệ nhận dạng đều tăng.
- Cách ước lượng SNR được định nghĩa ngay trong bài (hiệu giữa phân vị thứ 95 và phân vị thứ 8 của năng lượng các khung) và được đối chiếu với nhiễu trộn đã biết: nó cho ra 19 dB với nhiễu trộn ở 10 dB. Theo thang đo thô này, các bản ghi tự nhiên ồn tương đương nhiễu trộn ở khoảng 8 đến 16 dB, nên nhiễu yếu hơn có thể giải thích phần lớn khoảng cách so với thí nghiệm chính. Bài cũng nói rõ nhiễu tự nhiên và nhiễu trộn còn khác nhau ở nhiều điểm ngoài cường độ.

### Vấn đề 7. Cần phụ lục liệt kê mọi phép kiểm tra đã chốt trước
**Đúng.** Tài liệu bổ sung nay có:
- Bảng 33 phép kiểm tra của bản kế hoạch can thiệp (26 phép chính, 3 phép của phần S, 4 phép của phần T): mã, giả thuyết, ước lượng, khoảng tin cậy, p thô, p sau hiệu chỉnh Holm, kết luận. Cả 33 đều đạt, cả khi hiệu chỉnh riêng từng nhóm lẫn khi hiệu chỉnh chung.
- Bảng 70 dòng của ba bản kế hoạch trước, gồm cả 6 dòng **không đạt**: H3 với Whisper-large-v3, M2 (nguyên âm), M2 (quy tắc), M3, quy tắc để đề xuất cổng trộn (J1, J2), và phép lặp lại theo từng vùng.
- Bảng mốc thời gian: bản kế hoạch nào được chốt ở commit nào, lúc nào. Tài liệu ghi rõ bốn giới hạn, trong đó: kho mã không công khai, nên người ngoài chưa kiểm chứng được các mốc này.
- Danh sách phép kiểm tra không được in trong bài (M3, J2, J4, J6, J7) và lý do: thiếu chỗ, không phụ thuộc kết quả.

## 2. Các nhận xét khác

- **Mục 4.3 (nhiễu chưa gặp).** *Đúng hoàn toàn.* Trên tín hiệu có nhiễu, bộ phân loại huấn luyện với nhiễu chưa gặp kém bản đối chứng 3,5 điểm (2,6 đến 4,3); sau DPDFNet2 hai bộ ngang nhau (71,4% với nhiễu cũ, 71,5% với nhiễu chưa gặp). Bài nay viết: mức tăng lớn hơn là do điểm xuất phát thấp hơn, không phải do điểm đến cao hơn.
- **Mục 6 (câu kết video do Whisper bịa).** Đã đếm kỹ hơn trên 1.160 đoạn ViCocktail: khi không khử nhiễu có 13 đoạn chứa câu như vậy (11 đoạn mất hẳn lời nói); sau DPDFNet2 là 55 đoạn (53 đoạn mất hẳn lời nói). Trong 55 đoạn đó, 49 đoạn là mới; 55 đoạn đến từ 15 trong 20 video, tức không phải chuyện của riêng một video. Bài giữ đây là phát hiện phụ; chi tiết ở mục 11 của tài liệu bổ sung. Chưa kiểm bằng tai từng đoạn xem trong âm thanh có câu đó hay không.
- **Mục 7 (bài quá dày).** Nhiều chi tiết đã chuyển sang tài liệu bổ sung. Các câu chuyển đi vẫn được đối chiếu số tự động (`scripts/check_paper.py` nay chấp nhận một câu nằm trong bài hoặc trong tài liệu bổ sung, nhưng phải cùng chỗ ở cả hai ngôn ngữ). Bản tiếng Anh vừa 6 trang, còn trống khoảng 11 dòng; bản tiếng Việt 7 trang.

## 3. Năm việc nên làm trước khi nộp
| Việc | Tình trạng |
|---|---|
| 1. Kiểm tra tính chọn lọc của các phép can thiệp | Đã làm (phần T3, mục 6 của tài liệu bổ sung) |
| 2. Công bố bảng WER đầy đủ của các thí nghiệm cao độ và WORLD | Đã làm (mục 5 của tài liệu bổ sung; công thức in trong bài) |
| 3. Phụ lục về các phép kiểm tra đã chốt trước, mã và bản kế hoạch | Đã làm (mục 2 đến 4 của tài liệu bổ sung). Kho mã chưa công khai |
| 4. Độ nhạy với ranh giới âm đầu và vần | Đã làm (T1 và các phần của vần) |
| 5. Bớt các kết luận đi xa hơn bằng chứng | Đã làm ở tóm tắt, kết quả, bàn luận và kết luận của cả hai bản |

## 4. Những điều tự phát hiện trong vòng này
- **Đếm sai số phép kiểm tra.** Lần đầu, phép hiệu chỉnh Holm chung cho mọi phép kiểm tra đếm 56 phép thay vì 33, vì danh sách 26 phép đầu bị đưa vào hai lần và ba phép của phần S bị bỏ sót. Kết luận không đổi (cả 33 đều đạt), nhưng con số in ra sai. Đã sửa và thêm lệnh kiểm tra số lượng vào mã.
- **Một cách đọc không đạt** (SNR cục bộ, xem vấn đề 4) được báo đúng như bản kế hoạch quy định.
- **Thuật ngữ.** Bản tiếng Việt của bài và của tài liệu bổ sung từng gọi vocoder bằng hai tên khác nhau; nay thống nhất là "bộ mã hóa giọng".
- `scripts/verify_results.py` nay đếm lại cả các kết quả của phần T từ bản chép lời thô và từ quyết định của bộ phân loại, không qua mã thống kê của phần này (`iv_counts.py`, `iv_ana.py`).

## 5. Còn mở
- **Người nghe.** Bộ kiểm tra đã soạn sẵn (`code/listening/`, `protocol_listening.md`), cần nhóm mời người nghe.
- **Nhiễu mạnh ngoài thực địa.** Cần thu âm mới.
- **Mốc thời gian công khai của bản kế hoạch.** Kho mã đã ở GitHub từ ngày 25/12/2026 nhưng để riêng tư. Từ lúc đó trở đi mới có bên thứ ba ghi nhận thời gian; các mốc trước đó vẫn chỉ kiểm được qua lịch sử commit.
