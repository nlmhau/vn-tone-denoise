# Thiết kế thí nghiệm bằng người nghe

Viết ngày 25/12/2026, trước khi có bất kỳ người nghe nào. **Chưa chạy.** Thí nghiệm này cần nhóm nghiên cứu mời người nghe; mọi thứ còn lại đã chuẩn bị sẵn trong `listening/`.

## Vì sao
Bài báo cho thấy thanh *dễ phân loại bằng máy hơn* sau khử nhiễu, và ghi rõ là chưa thử với người nghe. Bản phản biện ngày 25/12/2026 coi đây là chỗ thiếu lớn nhất. Câu hỏi: người Việt có nhận ra thanh đúng hơn sau khử nhiễu không, và có nhận ra âm đầu kém đi không?

## Người nghe
- Mục tiêu 24 người, tối thiểu 16 người hợp lệ. Dừng khi đủ 24 người hoặc vào ngày nhóm chọn trước khi bắt đầu. Không xem kết quả trước khi dừng.
- Người Việt bản ngữ, không biết mình nghe kém. Nên có người của cả ba miền. Nên dùng tai nghe.
- Mã số 1, 2, 3, ... theo thứ tự. Mã lẻ nghe danh sách B, mã chẵn nghe danh sách A, nên mời số người chẵn.
- Loại một người (quy tắc chốt trước) nếu: không phải người bản ngữ; biết mình nghe kém; đúng dưới 9 trên 12 câu kiểm tra dùng bản ghi sạch; hoặc chưa làm hết bài.
- Không thu tên. Chỉ lưu mã số, vùng miền, loại thiết bị nghe và các câu trả lời. Người nghe đồng ý trước khi bắt đầu và có thể dừng bất cứ lúc nào. Nhóm cần tự kiểm tra xem đơn vị mình có yêu cầu duyệt đạo đức không.

## Âm thanh
- 72 âm tiết hỏi thanh (12 mỗi thanh) và 72 âm tiết hỏi âm đầu (22 âm đầu), lấy từ 144 câu khác nhau của tập 500 câu; danh sách ở `listening/items.csv`. Thêm 12 câu kiểm tra và 4 câu làm quen, đều là bản ghi sạch.
- Chỉ lấy câu mà Zipformer và PhoWhisper chép đúng hoàn toàn khi sạch, và âm tiết mà bộ phân loại C xếp đúng thanh khi sạch. Hai điều kiện này chỉ dựa vào bản ghi sạch, nên không thiên vị bản nào.
- Hai bản của mỗi âm tiết: tín hiệu có nhiễu ở 0 dB, và đầu ra của DPDFNet2. Một nửa là tiếng nhiều người nói, một nửa là nhiễu môi trường. Mỗi người chỉ nghe một bản của mỗi âm tiết.
- Đoạn nghe gồm âm tiết và 0,1 giây ở mỗi bên. Mọi đoạn có cùng mức âm lượng (RMS −23 dBFS).
- Sáu lựa chọn. Câu hỏi thanh: cùng âm tiết với sáu dấu, trong đó ít nhất bốn dạng có trong văn bản huấn luyện. Câu hỏi âm đầu: âm tiết đúng và năm âm tiết có thật chỉ khác âm đầu; không đưa ra cùng lúc các âm đầu mà nhiều vùng phát âm giống nhau (s/x, ch/tr, d/gi/r/v, l/n).

## Ba phép kiểm tra (Holm, 5%)
Chênh lệch là tỷ lệ đúng với bản đã khử nhiễu trừ tỷ lệ đúng với bản có nhiễu, tính cho từng âm tiết rồi lấy trung bình. Hỏi và ngã tính là một thanh, vì nhiều người nói và người nghe không phân biệt hai thanh này. Sai số tính theo cả hai chiều, người nghe và âm tiết.
- **L1:** thanh, chênh lệch > 0.
- **L2:** âm đầu, chênh lệch < 0.
- **L3:** chênh lệch của thanh trừ chênh lệch của âm đầu > 0.

Mô phỏng (24 người, 72 âm tiết mỗi loại): một thay đổi khoảng 9 điểm được phát hiện trong 92% số lần, khoảng 7,5 điểm trong 76%; khi không có thay đổi thì báo nhầm 4%. Với 16 người, con số cho 9 điểm là 82%.

## Cách đọc kết quả
- **L1 đạt:** bài được viết rằng người nghe cũng nhận ra thanh đúng hơn sau khử nhiễu, ở 0 dB, với DPDFNet2.
- **L1 không đạt:** bài viết rằng không thấy người nghe có lợi, và giữ kết luận về thanh ở mức bộ phân loại. Nếu khoảng tin cậy nằm dưới 0, tóm tắt phải nêu rằng lợi ích của bộ phân loại không chuyển sang người nghe.
- **L2 đạt:** bài được viết rằng âm đầu cũng khó nghe hơn với con người. Không đạt thì tổn hại ở âm đầu chỉ được nói cho hệ nhận dạng.
- **L3** là phép kiểm tra trực tiếp cho luận điểm "thanh và âm đầu bị đối xử khác nhau".
- Tách theo loại nhiễu, tính sáu thanh riêng, theo vùng miền, tai nghe so với loa: thăm dò.

## Cách chạy
1. Tạo trang nghe (cần thư mục làm việc có âm thanh đã trộn):
```bash
.venv/bin/python listening/make_kit.py work work/listening
```
2. Gửi `listening_test.html` cho từng người kèm mã số. Trang chạy không cần mạng, mở bằng Chrome, Edge hoặc Firefox. **Không gửi `key.json`.**
3. Mỗi người làm xong sẽ tải về một file `nghe_<mã số>.json` và gửi lại. Gom các file vào một thư mục.
4. Chấm:
```bash
.venv/bin/python listening/analyse.py thu_muc_ket_qua work/listening/key.json results/listening
```

Âm thanh trong trang lấy từ VIVOS (CC BY-NC-SA 4.0), FLEURS (CC BY 4.0) và ESC-50 (CC BY-NC 3.0): chỉ dùng cho nghiên cứu, không đăng công khai, không đưa vào kho mã.
