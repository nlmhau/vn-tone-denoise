# Ngữ cảnh và các quyết định

## Đề tài hình thành thế nào
1. Khởi đầu từ ví dụ MATLAB *Denoise Speech Using Deep Learning Networks*. Người dùng muốn làm nghiên cứu có giá trị thật, trên **dữ liệu tiếng Việt**, để đăng hội nghị trong nước.
2. Trong 5 hướng đề xuất, người dùng chọn: *khử nhiễu có làm hỏng thanh điệu tiếng Việt không?*
3. Thí nghiệm thử cho kết quả **ngược** với giả thuyết: khử nhiễu giúp nhận ra thanh tốt hơn, nhưng WER của ASR lại tăng. Người dùng đồng ý đổi sang nghiên cứu nghịch lý này.
4. Trộn 50% tín hiệu gốc với 50% tín hiệu đã khử nhiễu giảm được WER. Người dùng muốn thử trộn **thích nghi**, đã thử hai vòng và đều không thắng mức cố định 50%.
5. Kết quả chính được xác nhận trên 500 câu mới, rồi với bộ phân loại thanh tốt hơn và mô hình khử nhiễu thứ ba.
6. Ngày 24/12/2026 người dùng chốt **bài phân tích có phần phương pháp** và giao làm từ đầu tới cuối. Từ đó có thêm các đối chứng M1 đến M6 và phép thử huấn luyện chung (do người dùng đề nghị).

7. Ngày 25/12/2026 người dùng gửi một bản phản biện độc lập (7,1/10). Hai điểm nặng nhất là đúng: "thanh rõ hơn" chỉ là độ đúng của bộ phân loại, và câu nhân quả ở kết luận đi xa hơn bằng chứng. Vì vậy có thêm bản thiết kế can thiệp (`protocol_intervention.md`), khoảng tin cậy theo người nói, và bài đổi tên thành "Tones Easier to Classify, Words Harder to Recognise". Trả lời từng điểm ở `06_review_response.md`. Cùng ngày, một lượt đọc độc lập chỉ ra rằng con số "đường bao phổ sạch lấp 95% khoảng cách" gồm cả phần do chính nhiễu gây ra; vì vậy có thêm phần S của bản thiết kế, tách riêng thiệt hại của mô hình khử nhiễu.
8. Cũng ngày 25/12/2026 người dùng gửi bản phản biện thứ hai, trên bản v6 (8,1/10). Các điểm đúng: câu "mỗi lần thay đúng một tính chất" nói quá, cao độ chưa phải toàn bộ thanh điệu, tỷ lệ 86% và 97% không tính lại được từ bảng trong bài, so sánh âm đầu với vần còn lẫn yếu tố khác, và cần một phụ lục liệt kê mọi phép kiểm tra. Vì vậy có thêm phần T của bản thiết kế (dịch ranh giới âm đầu, phần chậm và phần nhanh của cao độ, đo tính chọn lọc) và tài liệu bổ sung của bài; nhiều chi tiết chuyển từ bài sang tài liệu đó (bản v7).

## Đã bác bỏ hoặc bỏ, đừng làm lại nếu không có lý do mới
| Ý tưởng | Kết cục |
|---|---|
| Khử nhiễu làm hỏng thanh điệu | Bác bỏ: độ đúng thanh tăng ở gần như mọi điều kiện (trừ GTCRN khi nhiều người nói ở 0 dB) |
| Đo lỗi thanh bằng ASR | Không đủ nhạy, thay bằng bộ phân loại âm học |
| Tỷ lệ trộn tối ưu thay đổi theo loại nhiễu | Bác bỏ: biết trước loại nhiễu và SNR chỉ giảm thêm 0,0–0,2 điểm WER |
| Chọn tỷ lệ trộn theo từng câu | Không thắng mức cố định 50% trên cả hai ASR |
| Thích nghi theo dải tần, hữu thanh/vô thanh, SNR cục bộ | Không đạt tiêu chí đã chốt |
| "Hai góc nhìn" cho thanh (M3) | Không đạt tiêu chí đã chốt |
| Hệ nhận dạng nghe thanh rõ hơn sau khử nhiễu (M4) | Không: bên trong ASR, thanh không tăng |
| Trộn có ích vì nhiễu che méo (M5, M6) | Không: thêm nhiễu, của câu khác hay của chính câu đó, làm WER tăng |
| Huấn luyện chung bộ trộn với ASR | Đã thử (3 lượt mỗi cách): cổng trộn học được không hơn mức cố định 50%; quy tắc đề xuất phương pháp không đạt. Tinh chỉnh ASR trên tiếng nói khử nhiễu chỉ giảm tác hại, không xóa được |
| Hệ nhận dạng đọc cả hai tín hiệu, hợp nhất sớm hoặc muộn (J5) | Không hơn bản trộn 50% cố định, 3 lượt mỗi mức: với 1.000 bước, hợp nhất sớm kém 1,2 điểm WER, hợp nhất muộn ngang bằng; với 4.000 bước, không kiểu nào khác biệt rõ (sớm +0,5 [−0,2; +1,1], muộn −0,3 [−0,8; +0,2]), một phần vì chính mốc so sánh `fte` kém đi 0,4 điểm trên bản trộn (quá khớp) |
| Chỉ giữ phần tác động của mô hình khử nhiễu lên cấu trúc hài (ý tưởng ngày 25/12) | Không: trên 40 câu dễ thì có vẻ tốt, trên 198 câu phát triển thì WER 22,0% so với 16,0% của tín hiệu có nhiễu. Phần S xác nhận trên 500 câu: riêng phần này làm WER tăng 2,2 điểm với Zipformer và 4,1 điểm với PhoWhisper |
| "Nhiễu huấn luyện trùng nhiễu kiểm tra có lợi như nhau cho cả hai bản" (câu trong bài v5) | Sai: nhiễu trùng nhau có lợi cho tín hiệu có nhiễu nhiều hơn, nên bài cũ đánh giá thấp lợi ích về thanh |
| Chạy song song nhiều tài khoản Kaggle | Ban đầu không làm. Ngày 24/12/2026 người dùng quyết định dùng thêm tài khoản của một thành viên trong nhóm cho bổ sung 9 (huấn luyện dài gấp 4), và tối cùng ngày thêm tài khoản của thành viên thứ ba cho hai lượt cuối (`long2a`, `ftmx`) |

## Thiết lập chung
- **Giọng nói:** FLEURS vi (bản ghi có SNR từ 32 dB), VIVOS (test). Phép lặp lại: ViMD, 300 đoạn phỏng vấn người dân ở 63 tỉnh thành (SNR ước lượng từ 20 dB), và 300 bản ghi có nhiễu tự nhiên yếu (ViMD, FLEURS). **Nhiễu:** ESC-50 (mưa, gió, động cơ, máy giặt, máy hút bụi, tàu, còi xe, sấm) và babble 6 người từ FLEURS. SNR 0 và 5 dB.
- **Khử nhiễu:** GTCRN, DPDFNet2, HarmoChrono (dùng sẵn, không huấn luyện lại).
- **ASR:** zipformer tiếng Việt 2025-04-20 (int8), PhoWhisper-small (int8 cho phép kiểm tra chính, bán chính xác cho phần sau), Whisper-large-v3.
- **Thanh điệu:** mạng CNN nhỏ (v2) trên cao độ và năng lượng (A), phổ mel (B) hoặc cả hai (C, chính); ranh giới âm tiết lấy bằng căn chỉnh CTC. Không dùng ngữ cảnh từ. Bộ v1 (ExtraTrees) chỉ còn dùng cho H1 đã đăng ký.

## Hạn chế đã biết
- Mọi phép đo thanh đều do máy. Chưa có người nghe kiểm chứng.
- Thanh **ngã** khó nhất: tỷ lệ nhận ra 52% trên giọng sạch, 27% trong nhiễu. Gộp hỏi và ngã thì kết luận không đổi.
- Nhiễu lớn (0 và 5 dB) đều là trộn nhân tạo; nhiễu tự nhiên trong các bản ghi đã thử (kể cả video YouTube của ViCocktail) thì không mạnh.
- Các phép đổi từng tính chất của tín hiệu dùng bản ghi sạch, nên chỉ là công cụ phân tích, không phải cách xử lý dùng được ngoài thực tế. Tái tổng hợp tự nó cũng làm mất từ; mọi so sánh dùng mốc cũng đã tái tổng hợp.
- Vùng miền: đã lặp lại theo ba vùng trên ViMD, nhưng vùng là nhãn nhóm tỉnh của bộ dữ liệu. Giọng miền Nam thường nhập hỏi và ngã; gộp hai thanh thì kết luận không đổi ở cả ba vùng.
- PhoWhisper đã huấn luyện trên phần train của VIVOS và với nhiễu từ cùng bộ ESC; HarmoChrono cũng đã dùng ESC-50. Bài có nêu, kèm kết quả riêng với tiếng nhiều người nói (không trùng).
- Zipformer (dự án VietASR) huấn luyện trên khoảng 70.000 giờ; chưa xác định được dữ liệu đó có trùng VIVOS hay FLEURS không.
- Zipformer int8 cho bản chép lời hơi khác nhau giữa các loại CPU (22 trên 200 đoạn), tổng lỗi gần như không đổi.
