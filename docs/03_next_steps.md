# Các bước tiếp theo

Cập nhật 24/12/2026. Phần thí nghiệm và viết bài đã xong (xem `STATUS.md`). Dưới đây là việc còn lại, theo thứ tự nên làm.

## 1. Việc chỉ tác giả làm được, trước khi nộp
- Điền tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Giữ ẩn danh nếu hội nghị phản biện ẩn danh.
- **Khai báo dùng AI.** Phần lớn mã, phân tích và câu chữ được viết với trợ giúp của AI. IEEE yêu cầu ghi điều này trong lời cảm ơn; xem quy định của hội nghị rồi tự viết câu khai báo.
- Đọc bản gốc năm tài liệu mới xem qua tóm tắt (`references.md`, nhóm 2).
- Mở trang chính thức của hội nghị để xác nhận hạn nộp, số trang, mẫu bài. Các trang này chưa mở được từ môi trường làm việc.
- Đọc lại toàn bài và chịu trách nhiệm về nội dung.

## 2. Làm bài mạnh hơn (nếu còn thời gian trước hạn)
| Việc | Vì sao | Xong khi |
|---|---|---|
| Người nghe | Mọi kết luận về thanh hiện do máy đo. Phản biện sẽ hỏi điều này đầu tiên | 15 đến 20 người chọn thanh của âm tiết trong ba bản (nhiễu, đã khử nhiễu, trộn 75%), thiết kế viết trước |
| Nhiễu thật Việt Nam | Hiện chỉ có nhiễu trộn nhân tạo ở 0 và 5 dB | Xe máy, chợ, quán cà phê, mưa; mỗi loại 30 đến 60 phút, ghi thiết bị và địa điểm, tránh ghi rõ lời người lạ |
| Vùng miền | Giọng Nam nhập hỏi và ngã; bài mới chỉ thử gộp hai thanh | Tách kết quả theo vùng, ví dụ với ViMD (63 tỉnh thành, giấy phép CC BY-NC-ND: không công bố bản đã trộn nhiễu) |
| Huấn luyện chung với hệ nhận dạng và mô hình khử nhiễu khác | Mới thử PhoWhisper-small với DPDFNet2 (3 lượt mỗi cách); FLEURS không có nhãn người nói | Thêm một hệ nhận dạng không biết trước dữ liệu huấn luyện, hoặc huấn luyện cả mô hình khử nhiễu |

## 3. Đã làm, đừng làm lại
Thí nghiệm 500 câu, bộ phân loại thanh v2, HarmoChrono, đối chứng huấn luyện, bộ dò âm đoạn, bộ dò trong bộ mã hóa, chèn nhiễu, huấn luyện chung. Số liệu ở `02_findings.md`.
