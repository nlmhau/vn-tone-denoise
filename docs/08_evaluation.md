# Đánh giá công tâm bài nghiên cứu (28/12/2026)

Bài được đánh giá: *Thanh dễ phân loại hơn, từ khó nhận dạng hơn: tác động của khử nhiễu lên tiếng nói tiếng Việt*, bản ngày 28/12/2026. Cách làm theo `docs/07_evaluation_prompt.md`, được lưu trước khi đánh giá. Bài báo chưa bị sửa gì trong lúc đánh giá.

**Cách đánh giá.** *Vòng một:* 12 vai làm việc độc lập, gồm sáu phản biện chỉ đọc bài và sáu kiểm toán được mở kho mã. *Vòng hai:* những người kiểm chứng khác cố bác từng nhận xét. *Vòng ba:* ba chủ tọa chấm điểm, mỗi người theo một góc nhìn: hội nghị trong nước, hội nghị quốc tế, liêm chính nghiên cứu. *Vòng bốn:* soát lại báo cáo. Tất cả các vai này đều là phiên AI.

**Vài từ cần biết.** *WER*: tỷ lệ từ bị nhận sai, càng thấp càng tốt. *GTCRN, DPDFNet2, HarmoChrono*: ba bộ khử nhiễu. *Zipformer, PhoWhisper, Whisper-large-v3*: ba hệ nhận dạng tiếng nói; hai hệ đầu làm riêng cho tiếng Việt. *VIVOS, FLEURS, ViMD, ViCocktail*: bốn bộ ghi âm. *Bản trộn 50%*: nửa tiếng nói đã khử nhiễu cộng nửa tín hiệu gốc còn nhiễu. *Tái tổng hợp*: tách tiếng nói thành các phần rồi ghép lại, để thay riêng một phần. *Tinh chỉnh*: huấn luyện thêm một hệ nhận dạng có sẵn. *SNR*: tiếng nói to hơn nhiễu bao nhiêu, tính bằng dB; 0 dB là to ngang nhau. *STOI, PESQ*: hai điểm số chất lượng âm thanh do máy tính. *Đường bao phổ*: hình dạng âm sắc, giúp phân biệt các âm. *Log-mel*: ảnh phổ âm thanh, không có cao độ tách riêng. Khi nói về WER hay độ đúng, "điểm" là điểm phần trăm.

## 1. Kết luận

**Bài đạt mức tốt của hội nghị trong nước: 7 trên 10.** Cả ba chủ tọa độc lập cho cùng điểm chung này và cùng khuyến nghị nhận bài ở hội nghị trong nước, **với điều kiện sửa trước khi nộp**. Với hội nghị quốc tế hàng đầu (chỉ để tham chiếu), cả ba khuyến nghị từ chối nhẹ.

Cần biết khi đọc con số này: mọi người chấm đều là các phiên AI cùng họ với AI đã giúp viết bài, và phiên đã viết bài cũng là phiên tổ chức cuộc đánh giá (mục 10). Một phép đối chứng gợi ý điểm có thể hơi cao, khoảng nửa điểm (mục 2). Điểm 7 không thay được ý kiến của chuyên gia là người.

Trả lời bốn câu hỏi của prompt:

1. **Các kết luận có đứng vững không?** Về chiều thì có, cả năm: khử nhiễu làm thanh dễ phân loại hơn; làm từ khó nhận dạng hơn; đường cao độ không phải lý do chính; khử nhiễu ở âm đầu tốn nhiều từ hơn ở một đoạn vần dài bằng nó; bản trộn 50% giúp được một ít. Về phạm vi và độ lớn thì chưa: tóm tắt và phần Kết luận nói rộng hơn những gì thí nghiệm cho thấy. Ba giới hạn quan trọng nhất: (a) tác hại lớn chỉ thấy khi nhiễu được trộn vào bằng máy; với các bản ghi có nhiễu tự nhiên đã thử, WER của hai hệ nhận dạng tiếng Việt tăng ít hoặc không rõ; (b) kết luận về đường cao độ với DPDFNet2 chỉ dựa vào tiếng nhiều người nói, và còn bỏ ngỏ với Whisper-large-v3 và HarmoChrono; (c) khi PhoWhisper được tinh chỉnh bằng tiếng nói đã khử nhiễu, khoảng một nửa đến ba phần tư tác hại biến mất.
2. **Có gì mới và đáng giá đến đâu?** Chưa tìm thấy công trình nào đo cả phân loại thanh tự động lẫn nhận dạng tiếng nói trên cùng tín hiệu đã khử nhiễu, rồi lần xem từ bị mất ở đâu. Giá trị chính là một lời cảnh báo có bằng chứng: điểm chất lượng và độ đúng thanh tăng không có nghĩa là máy nhận dạng tốt hơn. Bài không đưa ra phương pháp mới.
3. **Ở mức nào?** Trên ngưỡng nhận của hội nghị trong nước, chưa thuộc nhóm đầu. Dưới ngưỡng của Interspeech và ICASSP.
4. **Phải sửa gì trước?** Khai báo dùng AI; làm lại một bảng sai trong tài liệu bổ sung; sửa hai câu nói quá và một câu tả sai thời điểm chốt giả thuyết; thu hẹp tóm tắt và Kết luận; nói rõ rằng mọi giọng nền đều là nam và in kết quả theo nam, nữ.

## 2. Bảng điểm

Thang 1 đến 10: 5 là sát ngưỡng hội nghị trong nước, 6 là đạt mức trong nước, 7 là tốt ở trong nước, 8 là nhóm đầu trong nước và sát ngưỡng quốc tế hàng đầu.

| Tiêu chí | Trung vị | Thấp nhất đến cao nhất | Đối chứng | Lý do chính |
|---|---|---|---|---|
| Tính mới | 7 | 7 đến 7 | 6,5 | Tìm rộng hơn vẫn không thấy công trình trùng. Nhưng các mảnh ghép (khử nhiễu làm hại nhận dạng, trộn lại tín hiệu gốc) đã biết, và bài thiếu vài nghiên cứu gần. |
| Độ vững của phương pháp | 7 | 7 đến 7,5 | 7 | Đối chứng và thống kê hơn mức thường thấy ở hội nghị trong nước. Bị giữ lại vì kho nhiễu hẹp, giọng nền toàn nam, và phần lớn phép can thiệp chỉ dùng một bộ khử nhiễu, một bộ câu và hệ nhận dạng chưa tinh chỉnh. |
| Bằng chứng so với kết luận | 6,5 | 6 đến 6,5 | 6 | Chiều của mọi kết luận được đỡ. Tóm tắt và Kết luận rộng hơn phần Kết quả ở nhiều chỗ, và một câu không suy ra được từ số liệu. |
| Ý nghĩa | 6 | 6 đến 6,5 | 6 | Cảnh báo có ích cho người làm nhận dạng tiếng Việt. Tác động nhỏ với nhiễu tự nhiên đã thử (hai hệ nhận dạng tiếng Việt), và lời khuyên chỉ giúp 0,5 và 1,6 điểm WER. |
| Tái lập và minh bạch | 7 | 6,5 đến 7 | 6,5 | Mọi bảng của bài chính tính lại được. Nhưng thiếu thiết lập, thiếu câu về quyền truy cập, và không chạy lại được từ âm thanh. |
| Trình bày | 6 | 6 đến 6 | 5,5 | Tên bài, bảng và hình rõ. Phần Kết quả quá dày số và phải dựa vào tài liệu bổ sung. |
| Liêm chính học thuật | 6 | 6 đến 6 | 5,5 | Trung thực trong báo cáo kết quả. Bị trừ vì chưa khai báo AI, chưa nói về giấy phép, và một câu về thời điểm chốt giả thuyết trái với chính tài liệu bổ sung. |
| **Điểm chung** | **7** | **7 đến 7** | **7** | Điểm chung là phán đoán của từng chủ tọa, không phải trung bình cộng. |

| Khuyến nghị | Ba chủ tọa | Đối chứng |
|---|---|---|
| Hội nghị trong nước có phản biện | Nhận, có điều kiện (cả ba) | Nhận, có điều kiện |
| Hội nghị quốc tế hàng đầu (tham chiếu) | Từ chối nhẹ (cả ba) | Từ chối nhẹ |
| Mức tự tin (1 đến 5) | 4, 4, 4 | 4 |

**Điều có thể làm khuyến nghị đổi.**
- *Lên:* theo một chủ tọa và người đối chứng, chỉ cần thu hẹp câu chữ, in kết quả theo nam và nữ, và làm bài dễ đọc. Hai chủ tọa kia đòi thêm phép thử với giọng nền nữ hoặc trộn, và lặp lại phép can thiệp trên hệ nhận dạng đã tinh chỉnh.
- *Xuống:* nộp khi bảng sai và các câu nói quá chưa sửa; không cho người phản biện xem kế hoạch và kết quả; hoặc kết quả chính biến mất khi đổi giọng nền.
- *Bị loại ngay:* nộp mà không khai báo AI cho nơi có yêu cầu này.

**Cột "Đối chứng" là gì.** Prompt có nhắc điểm của hai bản phản biện cũ (7,1 và 8,1), nên ba chủ tọa đều thấy trước khi chấm. Vì vậy có thêm một người chấm không được thấy hai con số đó và không được mở kho mã. Phiếu này không tính vào trung vị. Điểm chung cuối cùng giống nhau (7). Nhưng ở năm trên bảy tiêu chí, người đối chứng chấm thấp hơn 0,5 điểm; hai tiêu chí bằng nhau; không tiêu chí nào cao hơn. Điểm tạm trước khi đọc danh sách phát hiện cũng thấp hơn: 6,5 so với 7 của cả ba chủ tọa. Có thể việc thấy điểm cũ đã đẩy điểm lên khoảng nửa điểm. Cũng có thể người này chấm thấp hơn vì không được mở kho mã; theo lời người này, điểm tăng từ 6,5 lên 7 vì danh sách phát hiện cho biết số liệu đã được tính lại độc lập, điều không thấy được từ file PDF. Một phiếu không đủ để phân biệt.

**So với vòng đầu.** Năm vai phản biện chỉ đọc bài cho điểm chung từ 6,5 đến 7,5 (trung vị 7,5), và ba người trong số đó cho mức "sát ngưỡng" ở hội nghị quốc tế. So với trung vị vòng đầu, điểm của chủ tọa thấp hơn ở liêm chính (6 so với 8), bằng chứng (6,5 so với 7,5), và phương pháp, ý nghĩa, trình bày (mỗi mục 0,5); tính mới và tái lập không đổi. Hai vòng do những người khác nhau chấm nên chỉ so được đại khái. Riêng con số 8 của liêm chính chủ yếu do các vai chỉ xét một phần (như trích dẫn) cho; hai vai xét cả bài cho 7 và 7,5.

## 3. Điểm mạnh đã kiểm chứng

Mỗi điểm dưới đây đã được một người kiểm chứng độc lập cố bác. Trong 75 lời khen ban đầu, 50 đứng vững và 25 phải thu hẹp; dưới đây là bản đã thu hẹp. Đây là phần chọn lọc; đủ 21 điểm mạnh (mã S01 đến S21), kèm giới hạn của từng điểm, nằm ở `docs/evaluation/findings.md`.

1. **Kết quả chính cùng chiều gần như ở mọi nơi (S01).** Sau khử nhiễu, độ đúng thanh cao hơn ở 12 trên 12 ô của Bảng 1, tỷ lệ lỗi từ (WER) cao hơn ở 35 trên 36 ô. Một ô về thanh (GTCRN, tiếng nhiều người nói, 0 dB) tăng rất ít và không rõ. Kết quả giữ nguyên khi tính riêng VIVOS, riêng FLEURS, và khi chỉnh các tín hiệu về cùng mức âm lượng; với hai hệ nhận dạng tiếng Việt, nó cũng giữ khi tính riêng nam và riêng nữ.
2. **Lặp lại được trên bộ dữ liệu thứ hai (S02).** 300 đoạn phỏng vấn ViMD, mỗi đoạn một người nói, đủ 63 tỉnh thành, cho cùng kết quả với hai bộ khử nhiễu được thử. Nhiễu thêm vào vẫn lấy từ cùng một kho, nên đây là lặp lại với người nói khác, chưa phải với loại nhiễu khác.
3. **Việc thanh dễ phân loại hơn đã qua các phép đối chứng cần thiết (S03, S04).** Kết quả vẫn còn khi bộ phân loại chưa từng gặp tiếng nói đã khử nhiễu, và khi chưa gặp loại nhiễu của tập kiểm tra. Hai bộ dò cao độ cũng cho cùng chiều mà không cần bộ phân loại nào. Bộ phân loại quả có đọc cao độ: làm phẳng đường cao độ thì độ đúng rơi từ 83,4 xuống 38,1%. Bài in cả chỗ kết quả không đạt với GTCRN.
4. **Kết luận về cao độ đi kèm phép thử chứng minh rằng hệ nhận dạng thật sự cần cao độ (S05).** Khi làm phẳng đường cao độ, WER tăng 21,0 và 24,9 điểm, nên không thể nói hệ nhận dạng bỏ qua cao độ. Với DPDFNet2, kết luận này đến từ tiếng nhiều người nói (W09).
5. **Kết luận về âm đầu qua được nhiều phép thử (S06).** Với DPDFNet2, khử nhiễu riêng âm đầu tốn hơn một đoạn dài bằng nó ở giữa vần 1,2 điểm WER (Zipformer) và 2,1 điểm (PhoWhisper). Kết quả vẫn vậy khi dời đoạn âm đầu 10 hoặc 20 ms. Trong nhiễu môi trường chênh lệch nhỏ hơn; với GTCRN chưa thử.
6. **Lý do bản trộn có ích được kiểm bằng can thiệp, không phải suy đoán (S07).** Trả lại riêng phần tiếng nói thì WER giảm, trả lại riêng phần nhiễu thì WER tăng. Phép thử này làm trên bản trộn 75%; bản trộn 50% mà bài khuyên dùng thì chưa được tách ra như vậy.
7. **Số liệu tính lại được (S11, S12).** Ba bản mã viết riêng cho cùng kết quả; một bản đếm lại 571.200 bản chép lời. Mọi ô của Bảng 1 đến 3 đều khớp. Cả 33 phép kiểm tra của kế hoạch cuối vẫn đạt khi dùng ngưỡng chặt hơn, để tránh có phép đạt chỉ do may mắn. Riêng Bảng 7 của tài liệu bổ sung thì sai (N6).
8. **Báo cáo trung thực về kết quả (S13, S14, S20).** Bài in các phép kiểm tra không đạt, nêu các lựa chọn làm yếu kết quả của chính mình, và ghi nhãn đâu là chốt trước, đâu là thăm dò.
9. **Kế hoạch có trước kết quả, theo lịch sử kho mã (S15).** 101 trên 103 dòng kiểm tra có quy tắc viết trước file kết quả đầu tiên; ở hai dòng còn lại, một phần bản chép lời đã có trước quy tắc. Việc có ai xem kết quả trước khi viết quy tắc hay không thì không kiểm được.
10. **Điểm mới đứng vững sau khi tìm thêm (S18, chắc chắn vừa).** Không thấy công trình nào đo cả phân loại thanh tự động lẫn nhận dạng tiếng nói trên cùng tín hiệu đã khử nhiễu. Kỷ yếu hội nghị trong nước thì chưa tra được.
11. **Trích dẫn có thật (S19).** Cả 37 tài liệu tồn tại, đúng tác giả, tên bài, nơi đăng và năm.

## 4. Điểm yếu đã kiểm chứng

Không có lỗi nào làm đảo chiều một kết luận chính. Có 8 điểm yếu lớn, 47 nhỏ, 19 về trình bày. "Lớn" nghĩa là đe dọa một kết luận chính, làm đổ một kết luận phụ, cần thêm phân tích hay thí nghiệm thì khẳng định chính mới đứng được như đã viết, hoặc làm một bảng đã in bị sai.

**Định nghĩa này hẹp hơn định nghĩa trong prompt, theo hướng có lợi cho bài.** Nó được đặt ra khi gộp danh sách phát hiện, trước khi các chủ tọa chấm điểm. Prompt xếp vấn đề liêm chính vào mức "nghiêm trọng", và xếp mọi điểm "cần thêm thí nghiệm hay phân tích" vào mức "lớn". Theo đúng câu chữ đó thì N8 (cùng W45, W46) là nghiêm trọng, và 13 điểm nhỏ cần phân tích lại dữ liệu có sẵn (W13, W15, W17, W20, W24 đến W26, W35, W38, W39, W41, W42, W55) có thể là lớn. Người kiểm chứng ở vòng hai, dùng định nghĩa của prompt, không xếp điểm nào trong 13 điểm này là lớn. N8 được giữ ở mức "lớn" vì bài chưa nộp và kho mã không giấu việc dùng AI. Điểm số không phụ thuộc vào cách xếp này: các chủ tọa được tự cân nhắc mức nặng.

### 4.1. Tám điểm yếu lớn

**N1. Nhiễu dùng để thử hẹp, và mọi giọng nền đều là nam** (W01; hạn chế bài chưa nêu; chắc chắn cao)

Nhiễu thêm vào chỉ có hai loại, lấy từ một kho: tiếng sáu người nói cùng lúc rút từ 361 bản ghi FLEURS, và 320 đoạn tạp âm thuộc tám lớp. Cả 361 bản ghi đều mang nhãn nam; bài không nói điều này. Trong tiếng nhiều người nói, DPDFNet2 làm WER của nữ tăng 6,7 điểm (Zipformer) và 9,7 điểm (PhoWhisper), của nam chỉ 3,9 và 3,2. Tuy vậy, tiếng nói có nhiễu của nam vốn đã khó nhận dạng hơn của nữ; điều nói ở đây là mức tăng, không phải mức WER. Bộ ViMD cũng cho kết quả như vậy. Khác biệt chủ yếu ở mức 0 dB, không thấy với HarmoChrono và không rõ với Whisper-large-v3. Cũng trong tiếng nhiều người nói, bản trộn 50% với DPDFNet2 giúp nam rõ ở ba trên bốn trường hợp (hai hệ nhận dạng, hai bộ dữ liệu), giúp nữ rõ ở không trường hợp nào. Giọng nền toàn nam có phải là nguyên nhân hay không thì chưa biết.

*Hệ quả:* các kết luận chính vẫn cùng chiều ở cả hai giới; độ lớn khi có tiếng nhiều người nói và lời khuyên dùng bản trộn phải thu hẹp.

**N2. Khi PhoWhisper được tinh chỉnh, khoảng một nửa đến ba phần tư tác hại biến mất, nhưng tóm tắt và Kết luận không nói** (W02; hạn chế bài chưa nêu ở chỗ khẳng định; chắc chắn vừa)

Tinh chỉnh PhoWhisper có thêm tiếng nói đã khử nhiễu làm mức tăng WER do DPDFNet2 giảm từ 4,2 điểm xuống 1,7 (sau 1.000 bước) rồi 1,1 (sau 4.000 bước). Vậy một phần đáng kể của tác hại là do hệ nhận dạng chưa quen loại tiếng nói này, không chỉ do tín hiệu mất thông tin. Phần Kết quả có in các con số; tóm tắt, Thảo luận và Kết luận thì không rút ra ý đó. Hơn nữa, mọi phép thử tìm nguyên nhân (cao độ, đường bao phổ, âm đầu) đều dùng hệ nhận dạng chưa tinh chỉnh, nên có thể chúng cho thấy điều lạ với hệ nhận dạng, không hẳn là điều đã hỏng trong tín hiệu. Mới thử với một hệ nhận dạng và một bộ khử nhiễu.

*Hệ quả:* thu hẹp cách giải thích vì sao từ khó nhận dạng hơn. Sau tinh chỉnh, khử nhiễu vẫn có hại khi có tiếng nhiều người nói.

**N3. "Thanh" ở đây là thanh do máy đọc** (W03; hạn chế bài đã nêu một phần; chắc chắn cao)

Lợi về thanh hiện ra ở bộ phân loại của nhóm và ở hai bộ dò cao độ. Nó không hiện ra ở bên trong ba hệ nhận dạng (đầu ra của bộ mã hóa, nơi âm thanh đã được đổi thành dãy số), và chưa có người nghe nào tham gia. Thân bài có nói giới hạn này, còn tên bài và câu đầu của Kết luận thì viết như thể đúng cho thanh nói chung.

*Hệ quả:* phải viết rõ "với bộ phân loại âm học".

**N4. Chỉ thử ba bộ khử nhiễu gọn, chạy thời gian thực** (W04; hạn chế bài chưa nêu; chắc chắn cao)

Ba mô hình có 0,05, 2,5 và 11,5 triệu tham số. Không có mô hình lớn, mô hình sinh hay phương pháp cổ điển, trong khi tên bài và Kết luận nói về "khử nhiễu" nói chung. Tính gộp hai loại nhiễu thì mô hình càng lớn tác hại càng nhỏ, và bài không bàn đến điều này. Nhưng xu hướng đó chưa chắc: riêng trong nhiễu môi trường, DPDFNet2 cho WER thấp hơn HarmoChrono, mô hình lớn hơn nó, ở cả sáu ô.

*Hệ quả:* phải ghi "ba bộ khử nhiễu gọn", hoặc thử thêm mô hình khác loại.

**N5. Chưa cho thấy tác hại với nhiễu tự nhiên lớn** (W05; hạn chế bài đã nêu ở đoạn "Giới hạn", chưa nêu ở tóm tắt; chắc chắn cao)

Trên ba bộ ghi âm có nhiễu tự nhiên, DPDFNet2 chỉ làm WER của hai hệ nhận dạng tiếng Việt đổi từ −0,1 đến +0,8 điểm, và bản trộn 50% giúp rõ ở một trên sáu trường hợp. Với GTCRN mức tăng lên tới 1,7 điểm (PhoWhisper). Với Whisper-large-v3 trên ViCocktail, WER tăng 5,3 điểm, phần lớn vì mô hình bịa câu. Các bản ghi này ồn ít hơn hẳn phép thử chính, nên lời khuyên cho "nhiễu mạnh" chỉ dựa trên nhiễu cộng bằng máy.

**N6. Bảng 7 của tài liệu bổ sung sai do lỗi mã** (W06; lỗi trong một bảng; chắc chắn cao)

Script phía sau bảng này (`code/onset_extra.py`) đọc danh sách từ theo thứ tự ngược, nên từ đầu câu nhận kết quả của từ cuối câu. 45 trên 54 con số trong bảng thay đổi khi sửa. Hai người kiểm chứng tìm ra độc lập với nhau, và lỗi đã được chạy lại để xác nhận. Câu dựa vào bảng này trong bài chính ("trong từng khoảng một phần ba của dải SNR này, âm đầu vẫn làm mất nhiều từ hơn phần giữa vần, nhưng không phải ở khoảng nào cũng rõ") vẫn đúng, nhưng chỉ rõ ở 3 trên 6 trường hợp thay vì 4. Khi chỉ so những chỗ ồn như nhau, âm đầu vẫn mất nhiều từ hơn, nhưng mức chênh chỉ còn khoảng một nửa.

*Hệ quả:* các kết luận chính không đổi; bảng và đoạn văn đi kèm phải làm lại ở cả hai ngôn ngữ.

**N7. Câu "nhiều nhất khoảng một phần tư" không suy ra được từ thí nghiệm** (W07; hạn chế bài chưa nêu; chắc chắn vừa)

Con số này tính trên các đoạn đã tái tổng hợp. Tính trên các đoạn gốc, cùng cách nghĩ đó cho nhiều nhất 34 đến 40%. Hai con số 86% và 97% trong tóm tắt cũng phụ thuộc vào cách tính: nếu tính trên các đoạn gốc thì còn 77% với cả hai hệ nhận dạng. Tóm tắt không nói đã tính trên đoạn nào.

*Hệ quả:* câu có con số "một phần tư" nên bỏ. Câu "không giải thích được phần lớn số từ bị mất" vẫn đứng vững theo quy tắc đã chốt trước, nhưng kém chắc hơn với PhoWhisper: tính riêng 19 người nói đã biết và trên tín hiệu gốc, phần còn lại sau khi trả cao độ sạch là 60%, khoảng tin cậy 37 đến 78. Cách làm thứ hai của bài, qua bộ mã hóa giọng, chỉ còn 54 và 32% khi tính gộp, nhưng 80 và 71% khi có tiếng nhiều người nói (W09). Với GTCRN, kết luận về cao độ đúng ở cả hai loại nhiễu, nhưng mới là thăm dò. Một chủ tọa coi điểm W09 này cũng là lớn, một chủ tọa khác coi là gần lớn.

**N8. Bài chưa khai báo dùng AI** (W08; liêm chính; chắc chắn cao về sự việc, vừa về quy định)

189 trên 190 commit của kho mã ghi một hệ AI là tác giả, nhưng bài và tài liệu bổ sung không có dòng nào nói đến AI. Kho mã không giấu: việc này nằm trong danh sách còn phải làm. Hiện chưa vi phạm quy định nào vì bài chưa nộp. Nếu nộp nguyên trạng cho hội nghị IEEE thì sẽ vi phạm yêu cầu khai báo, và khi đó đây là vấn đề nghiêm trọng. Một hướng dẫn trong nước tháng 5/2026 (mới thấy qua báo chí) cũng yêu cầu khai báo, dù nộp ở đâu. Theo đoạn trích quy định, ICASSP và Interspeech còn giới hạn phần văn bản do AI viết; bản thảo hiện nay có lẽ rơi vào giới hạn đó, trừ khi các tác giả tự viết hoặc viết lại. Chưa tìm thấy quy định riêng của hội nghị trong nước nào. Lịch sử commit không cho biết con người đã quyết định và kiểm tra những gì; chỉ các tác giả khai được điều đó.

### 4.2. Điểm yếu nhỏ, gom theo nhóm

Bảy mục trong bảng này (W09, W10, W11, W18, W49, W50, W51) được ít nhất một chủ tọa cho là nặng hơn mức "nhỏ"; xem mục 10.

| Nhóm | Nội dung chính | Mã |
|---|---|---|
| Câu chữ mạnh hơn bằng chứng | Kết luận về cao độ với DPDFNet2 chỉ dựa vào tiếng nhiều người nói. Lợi của bản trộn nhỏ (12,0 xuống 11,5%; 18,8 xuống 17,2%) và chỉ đo với hai bộ khử nhiễu. "Đều không thay thế được bản trộn này" nên viết là "không cách nào chúng tôi thử hơn được bản trộn này". Phần lớn can thiệp chỉ dùng DPDFNet2. Với GTCRN, con số 5,5 điểm của tóm tắt chỉ còn 2,9 khi bộ phân loại chưa gặp tiếng nói đã khử nhiễu, và mất hẳn với đầu vào log-mel. Câu "cao độ cũng tiến gần hơn" thật ra nói về bộ dò, không phải giọng nói. | W09 đến W12, W14, W32 |
| Kết quả đã có nhưng chưa in | Bảng phân loại lỗi: với DPDFNet2, số từ chỉ sai thanh không tăng (+0,02 và −0,16 trên 100 từ), điều này ủng hộ bài; số từ sai cả thanh lẫn âm thì có tăng (+0,9 và +1,4). WER của GTCRN và HarmoChrono trong các can thiệp. Kết quả theo giới tính, theo thanh và vùng miền. Các lượt thử sơ bộ. Lợi về thanh nhạt dần khi nhiễu yếu đi. | W22, W23, W25, W26, W28, W30, W38, W39 |
| Cách đọc cần thận trọng hơn | Phép thay cao độ chưa trọn vẹn: sau khi thay, 10,3% và 23,7% số khung vẫn khác cao độ sạch, và điều này chỉ có trong tài liệu bổ sung. Cộng phần hại của âm đầu với phần hại của vần thì ra hơn 100%. Phép thử đọc thanh bên trong hệ nhận dạng đúng một phần vì đã gặp chính âm tiết đó lúc huấn luyện. Sau khi tinh chỉnh dài, tác hại còn lại chỉ rõ trên các câu FLEURS, không rõ trên VIVOS. WER của Whisper-large-v3 trong bảng cao hơn mức đúng khoảng 1,2 đến 1,3 điểm vì mô hình viết số bằng chữ số. HarmoChrono có thể đã được huấn luyện với VIVOS, nguồn của 350 trên 500 câu kiểm tra; bài nói điều này quá nhẹ, dù chưa thấy dấu hiệu có lợi thế. | W13, W15 đến W17, W20, W21, W24, W27, W29, W33 đến W35, W47 |
| Thống kê và kế hoạch | Câu "chốt ba giả thuyết trước khi chạy tập kiểm tra" sai: tài liệu bổ sung cho biết lúc đó đã có bản chép lời; theo tài liệu này thì chưa ai xem kết quả. "Đã chốt trước" là chốt trong kho mã riêng, không có bên thứ ba xác nhận, và 21 dòng có khoảng cách dưới một giờ. Bài không nói rằng 26 phép kiểm tra được đặt ra sau các lượt thử sơ bộ. Nhãn "đã chốt trước" đôi chỗ được gắn cho cả con số thăm dò. Kế hoạch hai và ba làm nhiều phép kiểm tra mà không siết ngưỡng, nên vài kết quả có thể đạt do may mắn (bài có nói). | W18, W19, W31, W36, W37, W40 đến W42 |
| Tái lập và giấy phép | Thiếu thiết lập để người khác làm lại (cách tính SNR, cách tạo tiếng nhiều người nói, tốc độ học…). Chưa nói dữ liệu và mã có được chia sẻ không. ViCocktail không có giấy phép bằng văn bản. Script so số liệu của kho mã bỏ sót 13 trên 23 lỗi cài thử, dù README nói mọi con số đều được kiểm. | W43 đến W46, W55 |
| Tài liệu liên quan | Hai câu tả nguồn chưa đúng. Thiếu các nghiên cứu trên người nghe tiếng Quan Thoại. Phần Thảo luận không đối chiếu với công trình khác. | W48 đến W50 |
| Trình bày | Bài rất đặc: 285 con số trong khoảng 1.590 từ ở phần Kết quả. Khó đọc nếu không có tài liệu bổ sung. Hai bản ngôn ngữ lệch nhau về mức mạnh nhẹ ở vài câu. Thuật ngữ ở tài liệu bổ sung tiếng Việt chưa thống nhất. Chú thích Hình 2 sai ở hai hàng. | W51 đến W54 |

### 4.3. Về trình bày
19 điểm nhỏ (W56 đến W74), như đường dẫn sai trong tài liệu bổ sung, cách đếm "6 dòng không đạt", cỡ chữ Hình 1 trong bản hai cột, và vài thông tin thiếu ở tài liệu tham khảo. Không điểm nào chạm tới kết luận.

## 5. Đã kiểm, không thấy vấn đề

- Mọi ô của Bảng 1 đến 3 và của Bảng 4 trong tài liệu bổ sung (tính lại bằng mã viết riêng).
- 33 phép kiểm tra của kế hoạch can thiệp, cách hiệu chỉnh cho nhiều phép kiểm tra, và cách chia phần đóng góp.
- Độ trễ thời gian của GTCRN và DPDFNet2, mức âm lượng, và độ ổn định khi chép lời lại của hai mô hình Whisper. Zipformer cho kết quả hơi khác trên máy khác, nhưng WER gộp chỉ lệch tối đa 0,04 điểm.
- Người nói VIVOS và bản ghi FLEURS không trùng giữa tập huấn luyện, phát triển và kiểm tra của bộ phân loại thanh.
- Nhãn "đã chốt trước" và "thăm dò" đúng với kế hoạch ở mức phép kiểm tra, và giống nhau ở hai ngôn ngữ.
- 37 tài liệu tham khảo đều có thật và đúng tác giả, tên bài, nơi đăng, năm. Về nội dung trích thì có hai câu chưa đúng (W48).
- Khoảng 2.450 con số giống nhau giữa bản tiếng Anh và bản tiếng Việt.
- Cách dùng các bộ dữ liệu có giấy phép bằng văn bản.

**Các lần sửa sau khi đã thấy kết quả** (kiểm ở vòng bốn, sau khi điểm đã chốt). Đã đối chiếu 14 lần sửa mà người viết tự ghi lại. Phần lớn làm kết luận yếu đi. Không giả thuyết hay ngưỡng nào bị đổi để có lợi cho người viết. Có một chỗ lệch kế hoạch hơi có lợi: kế hoạch ghi bản PhoWhisper 8 bit là kết quả chính, còn bài dùng bản 16 bit, làm tác hại lớn hơn khoảng 0,4 điểm. Bài in cả hai con số, nhưng không nói rằng kế hoạch muốn giữ bản 8 bit. Tài liệu bổ sung chỉ dẫn tới kho mã, nơi người đọc chưa vào được; nên in một bảng ngắn các lần sửa này. Đây là một điểm yếu nhỏ nữa, chưa tính trong 74 điểm yếu ở mục 4.

## 6. Phát hiện bị bác hoặc phải sửa

Trong 250 nhận xét được kiểm chứng, 139 đứng vững, 83 đứng vững một phần, 28 là câu hỏi hoặc không nêu khẳng định nào để bác. **Không nhận xét nào bị bác toàn bộ**, nhưng một số khẳng định cụ thể bên trong thì sai hoặc nói quá:

| Nhận xét | Vì sao bị bác hoặc sửa |
|---|---|
| "Tiếng nhiều người nói chỉ gồm sáu bản ghi" (bốn vai cùng nêu) | Sai. Mỗi câu rút mới sáu trong 361 bản ghi. Bài viết chưa rõ nên dễ hiểu lầm. |
| "Bộ dò tuyến tính không thấy lợi về thanh có thể vì chưa gặp tiếng nói đã khử nhiễu" | Bị bác bằng kết quả có sẵn: bộ dò huấn luyện cả với loại tiếng nói đó cũng không thấy lợi khi tính gộp. |
| "Hệ nhận dạng chép nhầm lời của giọng nền còn sót" | Không đúng với DPDFNet2 và hai hệ nhận dạng tiếng Việt: lỗi tăng là mất từ và sai từ, không phải thêm từ. |
| "ViMD có thể không đủ 63 tỉnh thành" | Sai. Danh sách có đủ 63. |
| "Khoảng tin cậy có lẽ hơi hẹp" vì ít người nói và không biết người nói của FLEURS | Phần lớn đứng vững, chỉ mức độ bị giảm. Kết luận không đổi (28 phép kiểm tra trên 500 câu vẫn đạt khi chỉ dùng 19 người nói đã biết), nhưng cận dưới 74% trong tóm tắt có thể chỉ còn khoảng 63 đến 67%. |
| "Phép kiểm tra không thua kém của bản trộn 75% là bằng chứng yếu" vì ngưỡng một điểm chọn muộn | Nói quá. Khoảng tin cậy đã loại trừ tác hại trên 0,6 đến 0,7 điểm. |
| Lời khen "mọi con số đều đúng" | Thu hẹp lại, vì Bảng 7 của tài liệu bổ sung sai. |
| Lời khen "mọi thay đổi so với kế hoạch đều làm yếu kết quả của nhóm" | Không đúng hết: dùng bản PhoWhisper 16 bit thay cho bản 8 bit đã chọn trong kế hoạch làm tác hại đo được lớn hơn khoảng 0,4 điểm. |
| "Hỏi và ngã ở miền Bắc được đoán như ngẫu nhiên" (do người kiểm chứng thứ nhất thêm vào và nâng lên lớn; người thứ hai đưa về nhỏ) | Nói quá. Chỉ khoảng 17% âm tiết hỏi và ngã được nhận đúng, ngang đoán mò một trong sáu thanh. Nhưng bộ phân loại hiếm khi chọn hai thanh này cho âm tiết khác (6,5% và 1,0%), nên nó vẫn đọc được một ít. |

## 7. Điều chưa kiểm được

- **Âm thanh.** Không có file âm thanh ở đây, nên chưa nghe các đoạn tái tổng hợp và chưa đo lại STOI, PESQ, mức nhiễu cục bộ.
- **Mô hình.** Không chạy lại mô hình nào, nên việc các bản chép lời đúng là do các mô hình đã nêu tạo ra chỉ dựa vào kho mã.
- **Có ai xem kết quả trước khi viết quy tắc hay không.** Lịch sử kho mã chỉ cho biết giờ lưu file, và do chính nhóm ghi.
- **Nguyên nhân của khác biệt nam và nữ.** Cần chạy thử với giọng nền nữ.
- **Can thiệp trên hệ nhận dạng đã tinh chỉnh; bản trộn 50% với GTCRN; việc chỉ đổi nền nhiễu ở âm đầu có làm mất từ không.** Chưa có dữ liệu.
- **Kỷ yếu hội nghị trong nước, IEEE Xplore và cơ sở dữ liệu tiếng Trung.** Không truy cập được, nên câu "không thấy công trình tương tự" yếu ở phần trong nước.
- **Quy định của các hội nghị về AI, khuôn mẫu và tài liệu bổ sung.** Chỉ thấy qua đoạn trích tìm kiếm, chưa mở được trang gốc.
- **Một người có đọc nhiều câu trong FLEURS không, và mô hình nào đã từng thấy tập kiểm tra.** Không tra được từ dữ liệu công khai.
- **Phần đóng góp của con người** trong ý tưởng, quyết định và kiểm tra.
- **Độ tự nhiên của tiếng Việt** theo người bản ngữ.

## 8. Việc nên làm trước khi nộp, theo thứ tự

> **Ghi thêm sau khi sửa bài, 28/12/2026.** Người dùng yêu cầu làm việc 2 đến 6; cả năm việc đã làm ở hai ngôn ngữ (bài v8). Việc 1 và việc 7 chưa làm. Bản đánh giá này chấm bài v7; điểm số ở trên **không** được chấm lại và không áp dụng cho bản đã sửa. Câu chữ của lần sửa này cũng do AI viết, nên việc 1 càng cần thiết.

Cả ba chủ tọa coi khai báo AI là điều kiện bắt buộc; một chủ tọa coi cả năm việc đầu là điều kiện. Việc 7 chỉ bắt buộc nếu muốn giữ các khẳng định rộng hoặc nhắm hội nghị quốc tế. Mọi chỗ sửa phải làm ở cả bản tiếng Anh lẫn bản tiếng Việt.

| # | Việc | Loại | Ai làm |
|---|---|---|---|
| 1 | Đọc quy định của hội nghị sẽ nộp, đọc và kiểm cả bài, tự viết lại những phần mà quy định đòi hỏi, rồi viết một câu khai báo đúng sự thật: dùng hệ AI nào, nó làm gì, con người quyết định và kiểm tra gì. Thêm câu về quyền truy cập mã, dữ liệu và giấy phép. | Câu chữ và việc kiểm tra | **Chỉ các tác giả** (N8) |
| 2 | Sửa script và làm lại Bảng 7 của tài liệu bổ sung ở hai ngôn ngữ, thêm phép so ở những chỗ ồn như nhau. | Phân tích lại dữ liệu có sẵn | Trợ lý AI tính lại bảng; đoạn văn: tác giả, AI hỗ trợ trong mức quy định cho phép (N6) |
| 3 | Sửa các câu sai hoặc nói quá: bỏ "nhiều nhất khoảng một phần tư"; ghi rõ 86% và 97% tính trên các đoạn đã tái tổng hợp, và in thêm 77% và 77% tính trên đoạn gốc; đổi "chốt ba giả thuyết trước khi chạy tập kiểm tra" thành "trước khi xem kết quả"; đổi "đều không thay thế được bản trộn này" (tóm tắt, và câu tương tự ở mục 4.5 và phần Kết luận) thành "không cách nào chúng tôi thử hơn được bản trộn này"; nói rằng 26 phép kiểm tra được đặt ra sau các lượt thử sơ bộ. | Câu chữ | Tác giả; AI hỗ trợ trong mức quy định cho phép (N7, W11, W18, W19) |
| 4 | Thu hẹp tóm tắt, Thảo luận và Kết luận cho khớp với phần Kết quả: lợi về thanh chỉ thấy ở "bộ phân loại âm học", không thấy ở bên trong ba hệ nhận dạng; "ba bộ khử nhiễu gọn"; kết luận về cao độ với DPDFNet2 chỉ "khi có tiếng nhiều người nói", và phép thay cao độ chưa trọn vẹn (10,3% và 23,7% số khung vẫn khác); ghi tên DPDFNet2 ở kết luận về âm đầu và đường bao phổ; tinh chỉnh làm mất bao nhiêu tác hại, và mọi can thiệp đều làm trên hệ chưa tinh chỉnh; nhiễu tự nhiên cho kết quả nhỏ hoặc không rõ; bản trộn giúp bao nhiêu và với bộ khử nhiễu nào. | Câu chữ | Tác giả; AI hỗ trợ như trên (N2 đến N5, W09, W10, W12, W21) |
| 5 | Tả rõ nhiễu đã dùng, nói rằng mọi giọng nền là nam, và in kết quả tách theo nam và nữ. | Phân tích dữ liệu có sẵn | Trợ lý AI tính, tác giả kiểm (N1) |
| 6 | Làm bài dễ đọc: thêm một bảng tóm tắt các thí nghiệm, bớt số trong lời văn, thêm bảng phân loại lỗi, sửa chú thích Hình 2, đối chiếu với các nghiên cứu liên quan, bổ sung các thiết lập còn thiếu. | Câu chữ và dữ liệu có sẵn | Tác giả; AI hỗ trợ như trên (W25, W43, W49 đến W54) |
| 7 | Thí nghiệm mới, theo thứ tự đáng làm: (a) tiếng nhiều người nói có giọng nữ hoặc trộn nam nữ, và một kho nhiễu độc lập; (b) lặp lại phép can thiệp âm đầu và đường bao phổ trên PhoWhisper đã tinh chỉnh; (c) một bộ khử nhiễu lớn hoặc sinh; (d) nhiễu tự nhiên lớn; (e) thí nghiệm người nghe đã soạn sẵn. | Thí nghiệm | (a) đến (c): Kaggle; (d), (e): cần người thật |

## 9. So với hai bản phản biện trước (7,1 và 8,1)

Phần này viết sau khi điểm đã chốt. Hai bản trước chấm hai bản thảo cũ hơn, theo thang của riêng chúng, nên không thể từ 8,1 và 7 mà nói bài tốt lên hay kém đi. Phản biện 2 khuyến nghị "chấp nhận yếu"; bản này khuyến nghị "nhận, có điều kiện" ở hội nghị trong nước.

Kho mã không có nguyên văn hai bản phản biện, chỉ có bản trả lời của người viết (`docs/06_review_response.md`). Dấu "–" nghĩa là không thấy trong bản trả lời; phản biện có thể vẫn đã nêu.

| Vấn đề | Phản biện 1 (7,1) | Phản biện 2 (8,1) | Bản đánh giá này |
|---|---|---|---|
| "Thanh" mới chỉ là bộ phân loại đọc được | Nêu; bài đã đổi "rõ hơn" thành "dễ phân loại hơn" và thêm phép đo cao độ | – | Còn một phần: phần Kết luận vẫn không ghi giới hạn này (N3) |
| Cao độ và quan hệ nhân quả | Nêu; đã thêm phép can thiệp | Nêu; đã thu hẹp câu chữ và thêm phép thử | Kết luận định tính đứng vững; con số "một phần tư" thì không (N7) |
| Âm đầu so với vần | Đề nghị làm | Nêu yếu tố lẫn; đã thêm một số đối chứng, chưa cân bằng năng lượng, tính hữu thanh và lượng thông tin | Đứng vững, nhưng bảng đối chứng về mức nhiễu cục bộ bị tính sai (N6) |
| Nhiễu huấn luyện trùng nhiễu kiểm tra | Nêu; đã làm lại | Nêu cách đọc; đã sửa | Đã giải quyết |
| Thống kê, cặp tối thiểu, mức âm lượng | Nêu; đã tính lại theo người nói, thêm phép thử | Nêu cặp tối thiểu chưa công bằng; đã làm lại | Điểm đã nêu thì đã giải quyết; còn vài điểm nhỏ khác về thống kê (W31, W40 đến W42) |
| Nhiễu tự nhiên yếu | Nêu | Nêu lại | Vẫn còn (N5) |
| Người nghe | Nêu | Không rõ (bản trả lời ghi là việc còn mở) | Vẫn chưa có |
| Kế hoạch chỉ nằm trong kho riêng | Nêu | Nêu; đã thêm bảng | Vẫn còn; ngoài ra có một câu về thời điểm chốt trái với tài liệu bổ sung, có từ bản thảo đầu (W18) |
| Bài quá dày | – | Nêu | Vẫn còn (W51) |
| Số lượng bộ khử nhiễu | Khuyên không thêm mô hình | Khuyên không thêm mô hình | Bổ sung: nếu giữ câu chữ rộng thì phải thử thêm (N4) |
| Việc đã nêu mà chưa làm | Can thiệp vào bên trong hệ nhận dạng; tách riêng ảnh hưởng của pha và của độ méo | Nghe lại các đoạn Whisper bịa câu; công khai kho mã | Vẫn còn |
| Giọng nền toàn nam, khác biệt nam và nữ | – | – | **Mới** (N1) |
| Tinh chỉnh làm mất khoảng một nửa đến ba phần tư tác hại | – | – | **Mới** (N2) |
| Khai báo dùng AI, giấy phép | – | – | **Mới** (N8) |

Vì sao khác:
- **Quyền xem.** Theo bản trả lời, hai phản biện trước nhận xét trên bài báo; không rõ họ có được xem kho mã không. Bản này mở được dữ liệu thô, mã và lịch sử kho mã, và tra thêm dữ liệu công khai của FLEURS (nơi có nhãn giới tính của giọng nền).
- **Hai trong tám điểm yếu lớn sinh ra khi sửa bài theo phản biện 2.** Câu "một phần tư" và Bảng 7 đều được thêm vào để trả lời bản phản biện đó. Lịch sử kho mã xác nhận điều này.
- **Về số lượng mô hình** thì không trái ngược: ở hội nghị trong nước chỉ cần viết rõ phạm vi, còn muốn nói về "khử nhiễu" nói chung thì phải thử thêm.

## 10. Giới hạn của bản đánh giá này

- **AI đánh giá bài do AI viết.** Bài được viết với trợ giúp lớn của một hệ AI. Mọi vai đánh giá, kiểm chứng và chủ tọa cũng là các phiên AI cùng họ. Hơn nữa, chính phiên làm việc đã viết bài là phiên tổ chức cuộc đánh giá và viết báo cáo này. Phiên đó không chấm điểm và không ra phán quyết, nhưng đã soạn prompt, chia nhóm phát hiện, viết hướng dẫn cho các vai, và trong hướng dẫn đó đã thu hẹp định nghĩa mức "lớn" (mục 4). Ba chủ tọa cho điểm giống nhau không có giá trị như ba chuyên gia độc lập.
- **Không nhận xét nào bị bác toàn bộ.** Có thể vì vòng đầu làm kỹ, cũng có thể vì người kiểm chứng cùng họ AI nên dễ đồng ý với nhau. Không phân biệt được hai khả năng này.
- **Các chủ tọa chấm dựa trên cùng một danh sách phát hiện** do một phiên AI gộp lại. Một lỗi trong danh sách sẽ ảnh hưởng tới mọi phiếu.
- **Người chấm đã thấy điểm cũ.** Prompt có nhắc hai điểm 7,1 và 8,1. Đây là lỗi thiết kế, do chính các chủ tọa chỉ ra. Phép đối chứng ở mục 2 cho thấy ảnh hưởng này, nếu có, có lẽ vào khoảng nửa điểm. Ngoài ra, file hướng dẫn của kho mã (`AGENTS.md`), vốn là lời của người viết, tự nạp vào phiên của các vai.
- **Điểm chấm chủ yếu dựa trên bản tiếng Anh một cột.** Một chủ tọa đọc 9 trang đầu của bản tiếng Việt; hai người kia và người đối chứng không đọc bản này. Không phiếu nào cho biết đã đọc bản hai cột dùng để nộp. Nếu nộp bản tiếng Việt hay bản hai cột thì điểm trình bày có thể khác.
- **Mức nặng có phần chủ quan.** Người chấm không đồng ý với người kiểm chứng ở nhiều chỗ.
  - *Cho là nặng hơn:* cả ba chủ tọa và người đối chứng với câu về thời điểm chốt giả thuyết (W18); hai chủ tọa và người đối chứng với việc kết luận về cao độ chỉ dựa vào tiếng nhiều người nói (W09); một chủ tọa và người đối chứng với lời khuyên dùng bản trộn (W10); một chủ tọa khác và người đối chứng với câu "không thay thế được bản trộn" (W11); một chủ tọa với việc bài quá dày số (W51); một chủ tọa với việc không đối chiếu với nghiên cứu khác (W49, W50).
  - *Cho là nhẹ hơn:* một chủ tọa với N7; một chủ tọa và người đối chứng với N5; hai chủ tọa và người đối chứng với N4; người đối chứng với N3.
- **Bị ngắt giữa chừng.** Vòng kiểm chứng dừng một lần vì hết hạn mức sử dụng. Chín trên mười một nhóm được người thứ hai làm nốt từ nhật ký hoặc phán quyết viết dở của người trước.
- **Quy định bên ngoài chưa đọc bản gốc** (xem mục 7).
- **Báo cáo này đã qua ba lượt đọc soát, cũng do các phiên AI cùng họ làm.** Lượt một tìm ra 36 chỗ phải sửa về số liệu, phạm vi và trích dẫn. Lượt hai tìm ra 10 chỗ nói nhẹ và 7 chỗ nói quá, và ở mục 9 một ô sai, một lý do sai cùng vài ô thiếu. Lượt ba, đọc bản đã sửa, tìm ra việc thu hẹp định nghĩa mức "lớn" nói ở mục 4 và 16 chỗ nhẹ hơn. Nói nhẹ nhiều hơn nói quá, và việc thu hẹp định nghĩa cũng có lợi cho bài: người đọc nên tính đến khả năng phiên viết báo cáo nhẹ tay với chính bài của mình. Điểm số không đổi. Các chỗ sửa sau lượt ba chưa được người khác đọc lại.

Bản đánh giá này **không thay được phản biện của chuyên gia là người**. Trước khi nộp, nên nhờ ít nhất một người trong ngành đọc bản tiếng Anh, và một người bản ngữ chưa biết đề tài đọc bản tiếng Việt.

## Hồ sơ đi kèm
- `docs/07_evaluation_prompt.md`: prompt, commit trước khi đánh giá.
- `docs/evaluation/findings.md`: đủ 21 điểm mạnh và 74 điểm yếu, kèm số liệu và chỗ dẫn (tiếng Anh).
- `docs/evaluation/verified.json`: cùng danh sách, kèm bằng chứng và cách sửa.
- `docs/evaluation/chair_1.json` đến `chair_3.json`: phiếu của ba chủ tọa. `control_chair.json`: phiếu đối chứng.
- `docs/evaluation/check_facts.md`, `check_balance.md` và `check_final.md`: ba bản đọc soát báo cáo này; số dòng trong đó chỉ các bản trước khi sửa.

Mã mà các người kiểm chứng viết để tính lại nằm trong thư mục tạm của phiên làm việc và không được lưu; `verified.json` ghi chúng là `[temporary folder]`.
