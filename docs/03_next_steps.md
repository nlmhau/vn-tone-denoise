# Các bước tiếp theo

Cập nhật cuối ngày 24/12/2026. Mọi thí nghiệm đã đăng ký đều xong. Dưới đây là việc còn lại, theo thứ tự nên làm.

## 1. Việc chỉ tác giả làm được, trước khi nộp
- Điền tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Giữ ẩn danh nếu hội nghị phản biện ẩn danh.
- **Khai báo dùng AI.** Phần lớn mã, phân tích và câu chữ được viết với trợ giúp của AI. IEEE yêu cầu ghi điều này trong lời cảm ơn; xem quy định của hội nghị rồi tự viết câu khai báo.
- Đọc bản gốc ba tài liệu còn được trích mà mới xem qua tóm tắt: Brunelle 2009, Kirby 2011, Shams và cộng sự 2024 (`references.md`, nhóm 2).
- Mở trang chính thức của hội nghị để xác nhận hạn nộp, số trang, mẫu bài. Các trang này chưa mở được từ môi trường làm việc.
- Đọc lại toàn bài và chịu trách nhiệm về nội dung.

## 2. Làm bài mạnh hơn (nếu còn thời gian trước hạn)
| Việc | Vì sao | Xong khi |
|---|---|---|
| Người nghe | Mọi kết luận về thanh hiện do máy đo. Phản biện sẽ hỏi điều này đầu tiên | 15 đến 20 người chọn thanh của âm tiết trong ba bản (nhiễu, đã khử nhiễu, trộn 75%), thiết kế viết trước |
| Nhiễu lớn thu thật ở Việt Nam | Nhiễu ở 0 và 5 dB đều là trộn nhân tạo; các bản ghi có nhiễu tự nhiên đã thử chỉ có nhiễu yếu | Xe máy, chợ, quán cà phê, mưa; mỗi loại 30 đến 60 phút, ghi thiết bị và địa điểm, tránh ghi rõ lời người lạ |
| Phương ngữ | Đã lặp lại theo ba vùng trên ViMD, nhưng vùng là nhãn nhóm tỉnh, chưa kiểm chứng phương ngữ từng người nói | Người nghe xác nhận phương ngữ của các đoạn đã dùng, hoặc bộ dữ liệu có nhãn phương ngữ |
| Huấn luyện chung với hệ nhận dạng và mô hình khử nhiễu khác | Mới thử PhoWhisper-small với DPDFNet2 (3 lượt mỗi cách); FLEURS không có nhãn người nói | Thêm một hệ nhận dạng không biết trước dữ liệu huấn luyện, hoặc huấn luyện cả mô hình khử nhiễu |

## 3. Đã làm, đừng làm lại
Thí nghiệm 500 câu, bộ phân loại thanh v2, HarmoChrono, đối chứng huấn luyện, bộ dò âm đoạn, bộ dò trong bộ mã hóa, chèn nhiễu, huấn luyện chung, hệ nhận dạng hai luồng, lặp lại trên ViMD theo vùng và trên bản ghi có nhiễu tự nhiên. Số liệu ở `02_findings.md`.
