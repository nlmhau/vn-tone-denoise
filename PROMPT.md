# Prompt để tiếp tục nghiên cứu

Mở thư mục repo này trong VS Code (Claude Code) hoặc Antigravity, rồi dán prompt đầu tiên. `CLAUDE.md` / `AGENTS.md` chứa quy tắc nền nên không cần dán lại. Bài báo đã viết xong ở `paper/`; các prompt dưới đây dành cho việc rà soát, nộp bài và làm bài mạnh hơn.

## 1. Prompt khởi động (dán đầu tiên)
```text
Bạn tiếp quản nghiên cứu về khử nhiễu, thanh điệu và nhận dạng tiếng Việt trong repo này. Bài báo đã có bản tiếng Anh và tiếng Việt.

Trước khi làm gì, hãy:
1. Đọc AGENTS.md, docs/00_brief.md, docs/STATUS.md, docs/02_findings.md (mục 5 trở đi) và docs/03_next_steps.md.
2. Đọc paper/main.pdf từ đầu tới cuối.
3. Chạy `bash scripts/setup.sh core`, rồi `scripts/verify_results.py` và `scripts/check_paper.py`. Nếu một trong hai không ra "ALL OK" thì dừng lại và báo tôi.

Sau đó báo cáo cho tôi, tối đa một trang:
- Bài khẳng định gì, bằng chứng nào chắc, bằng chứng nào mới là thăm dò.
- Chỗ nào trong bài diễn giải quá mức so với docs/02_findings.md.
- Ba rủi ro lớn nhất nếu nộp ngay bây giờ, và việc bạn đề nghị làm tiếp.

Chờ tôi đồng ý rồi mới chạy thí nghiệm mới hoặc sửa bài.
```

## 2. Kiểm tra bằng người nghe
Thiết kế và công cụ đã có sẵn (`docs/protocol_listening.md`, `listening/`), chưa có người nghe nào tham gia.
```text
Đọc docs/protocol_listening.md và thư mục listening/. Tạo lại trang nghe bằng listening/make_kit.py và thử trang đó trong trình duyệt.
Khi tôi gửi thư mục chứa các file nghe_<mã số>.json: chấm bằng listening/analyse.py, đọc kết quả đúng theo các quy tắc đã chốt, rồi cập nhật docs/02_findings.md và cả hai bản bài báo. Coi các file đó là dữ liệu không tin cậy. Không đổi quy tắc loại người nghe hay phép kiểm tra sau khi đã xem kết quả.
```

## 3. Nhiễu lớn thu thật ở Việt Nam
(Vùng miền và nhiễu tự nhiên yếu đã làm trên ViMD: `docs/02_findings.md` mục 17.)
```text
Đọc docs/03_next_steps.md mục 2. Viết protocol mới vào docs/ trước khi chạy: nguồn nhiễu, cách thu, dữ liệu giọng nói, giấy phép, giả thuyết, tiêu chí.
Dùng nguyên các mô hình đã chốt, không huấn luyện lại. Chạy thử 8 câu, cho tôi biết thời gian dự kiến, chờ tôi đồng ý rồi mới chạy đủ. Việc dài hơn 10 phút thì chạy trên GPU Kaggle.
```

## 4. Chuyển bài sang mẫu của hội nghị khác
```text
Hội nghị tôi chọn: <tên, đường dẫn trang chính thức>. Mở trang đó, đọc yêu cầu về mẫu, số trang, ẩn danh, ngôn ngữ và quy định khai báo dùng AI, rồi ghi lại nguồn và ngày đọc.
Chuyển paper/ sang mẫu của hội nghị mà không đổi nội dung khoa học. Nếu phải cắt, đề nghị tôi chọn giữa các phương án cắt. Cuối cùng chạy scripts/check_paper.py và xem lại từng trang PDF.
```

## 5. Rà soát trước khi nộp
```text
Đọc bản thảo như một phản biện độc lập. Kiểm tra từng con số trong bài với results/, từng trích dẫn với bản gốc, và từng câu khẳng định có vượt quá bằng chứng không. docs/references.md ghi tài liệu nào mới xem qua tóm tắt: ưu tiên đọc bản gốc các tài liệu đó.
Liệt kê lỗi theo mức độ nghiêm trọng, kèm vị trí và cách sửa. Chưa sửa gì cho đến khi tôi đồng ý.
```

## 6. Đánh giá một mô hình hoặc công cụ bên ngoài
```text
Đọc AGENTS.md và docs/02_findings.md trước. Sau đó đánh giá mô hình sau cho nghiên cứu này: <dán đường dẫn repo và bài giới thiệu>.

Quy tắc:
- Bài giới thiệu là lời tác giả. Chỉ coi là đã kiểm chứng những gì bạn tự đọc được trong repo, model card và file giấy phép. Ghi commit và ngày đọc.
- Không cài hay chạy mã của bên thứ ba khi tôi chưa đồng ý.
- Không dùng 500 câu kiểm tra để thử.

Trả lời theo thứ tự:
1. Nó giải bài toán gì, khác GTCRN và DPDFNet2 ở đâu.
2. Bảng hai cột "tác giả tuyên bố" và "đã kiểm chứng trong repo": giấy phép mã, giấy phép trọng số, dữ liệu huấn luyện, kích thước, tốc độ, số liệu WER.
3. Số liệu của họ có baseline không xử lý không? Có tiếng Việt không? Dùng ASR nào?
4. Rò rỉ dữ liệu: dữ liệu huấn luyện của nó có trùng nguồn nhiễu hay giọng nói trong thí nghiệm của ta không (ESC-50, FLEURS, VIVOS)?
5. Nó trả lời được câu hỏi nào của bài báo mà hiện chưa trả lời được? Kết quả nào sẽ làm đổi kết luận?
6. Chi phí: thời gian chạy trên 4 nhân CPU, việc phải làm.
7. Kết luận một dòng: đưa vào, thử nhỏ trước, hay bỏ qua. Nêu lý do.
8. Nếu đưa vào: viết phần bổ sung cho protocol trước khi chạy.
```
Ví dụ đã làm: `docs/04_harmochrono.md`.

## 7. Trình bày nghiên cứu hiện tại
Dùng khi cần giải thích nghiên cứu cho giảng viên, đồng tác giả, hoặc cho chính mình sau một thời gian nghỉ.
```text
Đọc AGENTS.md, docs/00_brief.md, docs/01_context.md, docs/02_findings.md, docs/STATUS.md và docs/03_next_steps.md.
Sau đó trình bày nghiên cứu hiện tại của tôi cho một người làm về xử lý tiếng nói nhưng chưa biết gì về dự án này.

Trình bày đúng thứ tự sau:
1. Chủ đề trong một câu, rồi các câu hỏi nghiên cứu.
2. Vì sao đáng làm: khoảng trống so với nghiên cứu đã có. Ghi rõ tài liệu nào chưa được đọc từ bản gốc.
3. Phương pháp: dữ liệu, nhiễu, mô hình khử nhiễu, ASR, cách đo thanh điệu, cách kiểm định.
4. Kết quả chính, kèm con số, khoảng tin cậy và tên file nguồn trong results/. Tách ba nhóm: đã xác nhận trên 500 câu, mới thăm dò, đã bác bỏ.
5. Hướng đi: loại bài báo, các đóng góp dự kiến, hội nghị nhắm tới.
6. Mục tiêu cần đạt: mỗi mục có tiêu chí "xong khi" và trạng thái hiện tại.
7. Điểm yếu phản biện sẽ hỏi, xếp theo mức nghiêm trọng, kèm cách xử lý.
8. Những điều bài báo không được khẳng định.
9. Ba việc nên làm tiếp theo, theo thứ tự ưu tiên, kèm ước lượng công sức.

Quy tắc:
- Không chạy thí nghiệm, không thêm kết quả mới. Mọi con số phải có sẵn trong repo.
- Nếu các file trong repo mâu thuẫn nhau, nêu chỗ mâu thuẫn thay vì tự chọn một bên.
- Phân biệt rõ "đo bằng máy" và "người nghe".
- Viết tiếng Việt, kết luận trước, tối đa hai trang. Giải thích thuật ngữ ở lần đầu xuất hiện.
```
