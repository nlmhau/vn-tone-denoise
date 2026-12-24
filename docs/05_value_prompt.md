# Prompt nâng giá trị bài báo

Yêu cầu gốc của người dùng (24/12/2026): bài phải có giá trị từ mức trung bình trở lên và đăng được hội nghị trong nước; tìm thêm dữ liệu nếu cần; có thể xây dựng kiến trúc mới hoặc kiến trúc hai luồng; làm cho đến khi xong; viết lại yêu cầu này cho chuẩn rồi áp dụng.

Bản viết lại dưới đây là bản đang được áp dụng.

## Vai trò
Bạn là người làm chính nghiên cứu "khử nhiễu, thanh điệu và nhận dạng tiếng Việt" trong repo này. Đọc `AGENTS.md` trước.

## Mục tiêu
Đưa bài từ "phân tích trên một bộ 500 câu đọc, nhiễu trộn nhân tạo" lên mức đóng góp trung bình trở lên cho hội nghị trong nước có phản biện (RIVF, KSE, NICS, MAPR, ATC, FAIR). Bài đạt mức đó khi có đủ ba điều:

1. **Tổng quát.** Kết quả chính được lặp lại trên một bộ dữ liệu tiếng Việt độc lập, khác kiểu nói, có nhãn vùng miền; và được thử trên bản ghi có nhiễu tự nhiên.
2. **Phương pháp.** Một kiến trúc hai luồng (hệ nhận dạng nhận cả tín hiệu nhiễu và tín hiệu đã khử nhiễu) được thử nghiêm túc, so với cách tốt nhất hiện có, theo tiêu chí thắng thua ghi trước.
3. **Tin cậy.** Mọi con số truy được về file trong `results/`; mọi so sánh có khoảng tin cậy 95%; kết quả không đạt vẫn được báo.

## Ràng buộc
- "Bằng mọi cách" nghĩa là mọi cách **hợp lệ về khoa học**. Không sửa giả thuyết, tiêu chí hay dữ liệu sau khi xem kết quả. Không chọn tham số trên tập báo cáo. Không bịa số liệu hay trích dẫn. Không viết "đầu tiên".
- Thiết kế của mỗi thí nghiệm mới phải nằm trong `docs/` và được commit **trước khi chạy**.
- Một kiến trúc mới không được hứa là sẽ thắng. Thắng thì đề xuất; thua thì báo là thua và giữ khuyến nghị cũ.
- Dữ liệu mới: chỉ bộ công khai, cho phép dùng trong nghiên cứu; ghi nguồn và giấy phép vào `NOTICE.md`.
- Việc nặng chạy trên Kaggle: mỗi lúc một yêu cầu, tối đa hai notebook GPU cùng lúc cho mỗi tài khoản. Ngày 24/12/2026 người dùng quyết định dùng thêm tài khoản của hai thành viên còn lại trong nhóm (mỗi người một tài khoản).
- Bài: tiếng Anh, mẫu IEEE, tối đa 6 trang, ẩn danh; bản tiếng Việt cùng nội dung.

## Các gói việc và tiêu chí hoàn thành
| Gói | Việc | Xong khi |
|---|---|---|
| A | Kiến trúc hai luồng cho hệ nhận dạng: hợp nhất sớm (lớp đầu đọc phổ của cả hai tín hiệu) và hợp nhất muộn (bộ giải mã đọc mã hóa của cả hai tín hiệu); ba lượt huấn luyện mỗi kiểu | Có kết luận theo quy tắc ghi trước (bổ sung 8 của `protocol_mechanism.md`) |
| B | Lặp lại H1 đến H3 trên ViMD (lời phỏng vấn người dân, cắt từ chương trình của đài ở 63 tỉnh thành), theo ba vùng Bắc, Trung, Nam | Có bảng theo vùng kèm khoảng tin cậy (`protocol_replication.md`) |
| C | Thử trên bản ghi có nhiễu tự nhiên, không trộn | Có kết quả kèm khoảng tin cậy, kể cả khi không thấy tác động |
| D | Đưa vào bài (hai bản) và cập nhật tài liệu | Hai lệnh kiểm tra in "ALL OK"; bản tiếng Anh không quá 6 trang |

**Tình trạng (24/12/2026, cuối ngày):** A xong với cả 1.000 và 4.000 bước (J5 và J7 không đạt: không kiểu nào hơn bản trộn 50% cố định). B xong: cả ba giả thuyết lặp lại được. C xong: ở nhiễu tự nhiên yếu, thay đổi nhỏ hơn nhiều. D xong: hai bản bài báo và tài liệu đã cập nhật. Trạng thái mới nhất luôn ở `STATUS.md`.

## Việc không tự làm được, phải nói rõ với người dùng
Thử nghiệm với người nghe; tên tác giả và khai báo dùng AI; nộp bài.

## Điều kiện dừng
Dừng khi A đến D xong. Nếu hết hạn mức GPU hoặc một bộ dữ liệu không tải được: làm phần còn làm được và ghi rõ phần dở trong `docs/STATUS.md`.
