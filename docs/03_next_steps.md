# Các bước tiếp theo

Cập nhật 28/12/2026, sau khi sửa bài theo việc 2 đến 6 của bản đánh giá (`08_evaluation.md` mục 8). Mọi thí nghiệm đã đăng ký đều xong. Dưới đây là việc còn lại, theo thứ tự nên làm.

## 1. Việc chỉ tác giả làm được, trước khi nộp
- Điền tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Giữ ẩn danh nếu hội nghị phản biện ẩn danh. Bản tiếng Anh hai cột (`main_ieee.pdf`) còn trống khoảng 8 dòng: đã thử với khối tên gọn (một dòng tên, một dòng đơn vị, một dòng email) và lời cảm ơn ba dòng, bài vẫn đúng 6 trang.
- **Khai báo dùng AI.** Phần lớn mã, phân tích và câu chữ được viết với trợ giúp của AI. IEEE yêu cầu ghi điều này trong lời cảm ơn; xem quy định của hội nghị rồi tự viết câu khai báo.
- Đọc bản gốc các tài liệu được trích mà mới xem qua tóm tắt hoặc trang mã nguồn: Brunelle 2009, Kirby 2011, Li và cộng sự 2011, Monir và cộng sự 2025, Shams và cộng sự 2024, McAuliffe và cộng sự 2026 (MFA), Morise và cộng sự 2016 (WORLD) (`references.md`).
- **Dấu thời gian kiểm chứng được cho các bản thiết kế:** kho mã đã ở GitHub từ ngày 25/12/2026, chế độ riêng tư, kèm đủ lịch sử commit. GitHub chỉ ghi nhận thời điểm đẩy lên, tức sau khi đã có kết quả; các mốc trước đó vẫn dựa vào lịch sử commit. Bài vẫn đúng khi viết rằng các bản thiết kế nằm trong kho riêng. Thí nghiệm mới (ví dụ người nghe): đẩy bản thiết kế lên trước khi chạy. Muốn người ngoài kiểm tra được thì tác giả phải mở công khai kho hoặc gửi kho; kiểm tra giấy phép dữ liệu (`NOTICE.md`) và quy định ẩn danh của hội nghị trước khi mở.
- Mở trang chính thức của hội nghị để xác nhận hạn nộp, số trang, mẫu bài. Các trang này chưa mở được từ môi trường làm việc. Danh sách hội nghị và hạn nộp: `05_paper_outline.md`. Gần nhất và hợp nhất là MAPR 2027 (dự kiến giữa tháng 5/2027).
- Đọc lại toàn bài, tự viết lại những phần mà quy định của hội nghị đòi hỏi (lần sửa ngày 28/12/2026 cũng do AI viết), và chịu trách nhiệm về nội dung.

## 2. Làm bài mạnh hơn (nếu còn thời gian trước hạn)
| Việc | Vì sao | Xong khi |
|---|---|---|
| Người nghe | Mọi kết luận về thanh hiện do máy đo. Phản biện coi đây là chỗ thiếu lớn nhất | 24 người (ít nhất 16) làm xong trang nghe đã chuẩn bị sẵn trong `listening/`; thiết kế và quy tắc đọc ở `protocol_listening.md` |
| Nhiễu lớn thu thật ở Việt Nam | Nhiễu ở 0 và 5 dB đều là trộn nhân tạo; các bản ghi có nhiễu tự nhiên đã thử (ViMD, FLEURS, video YouTube của ViCocktail) đều không ồn lắm | Xe máy, chợ, quán cà phê, mưa; mỗi loại 30 đến 60 phút, ghi thiết bị và địa điểm, tránh ghi rõ lời người lạ |
| Phương ngữ | Đã lặp lại theo ba vùng trên ViMD, nhưng vùng là nhãn nhóm tỉnh, chưa kiểm chứng phương ngữ từng người nói | Người nghe xác nhận phương ngữ của các đoạn đã dùng, hoặc bộ dữ liệu có nhãn phương ngữ |
| Huấn luyện chung với hệ nhận dạng và mô hình khử nhiễu khác | Mới thử PhoWhisper-small với DPDFNet2 (3 lượt mỗi cách); FLEURS không có nhãn người nói | Thêm một hệ nhận dạng không biết trước dữ liệu huấn luyện, hoặc huấn luyện cả mô hình khử nhiễu |

## 3. Đã làm, đừng làm lại
Thí nghiệm 500 câu, bộ phân loại thanh v2, HarmoChrono, đối chứng huấn luyện, bộ dò âm đoạn, bộ dò trong bộ mã hóa, chèn nhiễu, huấn luyện chung, hệ nhận dạng hai luồng, lặp lại trên ViMD theo vùng và trên bản ghi có nhiễu tự nhiên; đổi riêng cao độ, nguồn giọng, đường bao phổ, âm đầu, vần rồi chép lời lại; tách thiệt hại của chính mô hình khử nhiễu ở đường bao phổ, và hai phần của mức khuếch đại (phần S); so cao độ với bản ghi sạch; bộ phân loại huấn luyện với nhiễu chưa gặp; cặp tối thiểu với PhoWhisper; nhiễu 10 đến 20 dB; ViCocktail; bản trộn 75% trên ViMD; mọi tín hiệu ở cùng mức âm lượng; dịch ranh giới âm đầu 10 và 20 ms và đổi riêng phần đầu, giữa, cuối của vần; tách đường cao độ thành phần chậm và phần nhanh; đo tính chọn lọc của các phép can thiệp; cặp tối thiểu với xác suất đoán mò bằng nhau; SNR cục bộ của âm đầu và vần (phần T). Số liệu ở `02_findings.md`.
