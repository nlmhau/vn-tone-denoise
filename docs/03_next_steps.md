# Các bước tiếp theo

## Giai đoạn 0. Đọc kết quả 500 câu
Kết luận H1, H2, H3 theo `protocol_500.md`. Cập nhật `02_findings.md`: nâng hoặc hạ mức chắc chắn, nói rõ điểm nào không lặp lại.
**Xong khi:** mỗi giả thuyết có một câu kết luận, con số và khoảng tin cậy.

## Giai đoạn 1. Đề cương và rà soát tài liệu
Ba đóng góp dự kiến:
1. Phép đo thanh điệu bằng âm học, tách khỏi ngữ cảnh của ASR.
2. Phát hiện: khử nhiễu giúp thanh nhưng hại ASR, phân tích theo âm đầu, nguyên âm, âm cuối, thanh, trên nhiều ASR.
3. Khuyến nghị: trộn cố định 50%; và kết quả "thích nghi không giúp thêm".

**Xong khi:** mỗi luận điểm trỏ tới một file trong `results/`, và mọi trích dẫn đã được đọc từ bản gốc.

## Giai đoạn 2. Bộ phân loại thanh tốt hơn (điểm yếu lớn nhất hiện nay)
- Huấn luyện trên nhiều dữ liệu hơn: FLEURS train, VIVOS train. **Loại 150 câu FLEURS có trong `results/list_500.csv`**, và không dùng người nói của tập test.
- Thử mạng nhỏ (CNN hoặc BiLSTM) trên F0 + phổ. Thêm đặc trưng giọng kẹt/nghẹt cho ngã và nặng (jitter, HNR, H1–H2).
- Cân nhắc căn thời gian bằng forced alignment thay cho thời điểm token của ASR.

**Xong khi:** recall trung bình 6 thanh trên giọng sạch cao hơn rõ bản cũ (khoảng 58% độ đúng), hỏi và ngã được báo riêng, và kết luận H1 được kiểm tra lại bằng bản mới.

## Giai đoạn 3. Độ vững
- **Nhiễu thật Việt Nam:** thu xe máy, chợ, quán cà phê, mưa; mỗi loại 30–60 phút, ghi thiết bị và địa điểm. Tránh ghi rõ lời người lạ.
- **Vùng miền:** ViMD (63 tỉnh thành). Giấy phép CC BY-NC-ND: không công bố bản đã trộn nhiễu.
- **Người nghe:** 15–20 người nghe âm tiết hoặc cụm từ và chọn thanh, có xin đồng ý. Dùng để kiểm chứng phép đo bằng máy.
- **Mô hình lớn hơn** nếu có GPU: PhoWhisper-medium/large.

**Xong khi:** có protocol viết trước, và kết quả báo cả trường hợp không lặp lại.

## Giai đoạn 4. Viết và nộp
Kiểm tra hạn nộp năm 2027 trên trang chính thức của từng hội nghị (FAIR, RIVF, KSE, NICS, ATC, VLSP). Thông tin này **chưa được xác nhận**.
**Xong khi:** từng con số trong bài khớp `results/`, mã và danh sách câu công bố được, giấy phép dữ liệu được ghi rõ.
