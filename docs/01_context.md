# Ngữ cảnh và các quyết định

## Đề tài hình thành thế nào
1. Khởi đầu từ ví dụ MATLAB *Denoise Speech Using Deep Learning Networks*. Người dùng muốn làm nghiên cứu có giá trị thật, trên **dữ liệu tiếng Việt**, để đăng hội nghị trong nước.
2. Trong 5 hướng đề xuất, người dùng chọn: *khử nhiễu có làm hỏng thanh điệu tiếng Việt không?*
3. Thí nghiệm thử cho kết quả **ngược** với giả thuyết: khử nhiễu giúp nhận ra thanh tốt hơn, nhưng WER của ASR lại tăng. Người dùng đồng ý đổi sang nghiên cứu nghịch lý này.
4. Trộn 50% tín hiệu gốc với 50% tín hiệu đã khử nhiễu giảm được WER. Người dùng muốn thử trộn **thích nghi**, đã thử hai vòng và đều không thắng mức cố định 50%.
5. Hướng hiện tại: **bài phân tích thực nghiệm**. Kết quả chính đã được xác nhận trên 500 câu mới.

## Đã bác bỏ hoặc bỏ, đừng làm lại nếu không có lý do mới
| Ý tưởng | Kết cục |
|---|---|
| Khử nhiễu làm hỏng thanh điệu | Bác bỏ: độ đúng thanh tăng ở mọi điều kiện nhiễu đã thử |
| Đo lỗi thanh bằng ASR | Không đủ nhạy, thay bằng bộ phân loại âm học |
| Tỷ lệ trộn tối ưu thay đổi theo loại nhiễu | Bác bỏ: biết trước loại nhiễu và SNR chỉ giảm thêm 0,0–0,2 điểm WER |
| Chọn tỷ lệ trộn theo từng câu | Không thắng mức cố định 50% trên cả hai ASR |
| Thích nghi theo dải tần, hữu thanh/vô thanh, SNR cục bộ | Không đạt tiêu chí đã chốt |
| Chạy song song nhiều tài khoản Kaggle | Không làm: vi phạm quy định, và khối lượng này không cần |

Hướng thích nghi duy nhất chưa thử là huấn luyện mô hình dự đoán tỷ lệ trộn **chung với ASR**. Tốn GPU và dữ liệu, dự kiến lợi ích nhỏ, nên không dành cho bài đầu tiên.

## Thiết lập chung
- **Giọng nói:** FLEURS vi, VIVOS (test). **Nhiễu:** ESC-50 (mưa, gió, động cơ, máy giặt, máy hút bụi, tàu, còi xe, sấm) và babble 6 người từ FLEURS dev. SNR 0 và 5 dB.
- **Khử nhiễu:** GTCRN, DPDFNet2 (sherpa-onnx, dùng sẵn, không huấn luyện lại).
- **ASR:** zipformer tiếng Việt 2025-04-20 (int8), PhoWhisper-small, Whisper-small. Whisper-large-v3 thêm ở vòng 500 câu.
- **Thanh điệu:** ExtraTrees trên F0, hữu thanh, độ tuần hoàn, năng lượng của từng âm tiết; căn thời gian bằng ASR trên bản sạch. Không dùng ngữ cảnh từ.

## Hạn chế đã biết
- Bộ phân loại thanh chỉ đúng khoảng 58% trên giọng sạch, và gần như không nhận ra thanh **ngã** (dưới 10% khi có nhiễu).
- Nhiễu trộn nhân tạo, không phải thu thật tại Việt Nam. Chưa có người nghe kiểm chứng.
- Chưa phân tích theo vùng miền. Giọng miền Nam thường nhập hỏi và ngã.
- PhoWhisper đã huấn luyện trên phần train của VIVOS. Chỉ dùng phần test, nhưng vẫn phải nêu trong bài và báo riêng từng bộ dữ liệu.
- Chưa rõ zipformer đã huấn luyện trên dữ liệu nào.
