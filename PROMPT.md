# Prompt để tiếp tục nghiên cứu

Mở thư mục repo này trong VS Code (Claude Code) hoặc Antigravity, rồi dán prompt đầu tiên. `CLAUDE.md` / `AGENTS.md` chứa quy tắc nền nên không cần dán lại.

## 1. Prompt khởi động (dán đầu tiên)
```text
Bạn tiếp quản nghiên cứu về khử nhiễu, thanh điệu và nhận dạng tiếng Việt trong repo này.

Trước khi làm gì, hãy:
1. git pull, rồi đọc AGENTS.md, docs/STATUS.md, docs/01_context.md, docs/02_findings.md, docs/protocol_500.md, docs/03_next_steps.md.
2. Chạy `bash scripts/setup.sh core` và `scripts/verify_results.py`. Nếu không ra "ALL OK" thì dừng lại và báo tôi.
3. Đọc results/results_500.txt và đối chiếu với docs/02_findings.md mục 5.

Sau đó báo cáo cho tôi, tối đa một trang:
- Nghiên cứu đang ở đâu, kết luận nào đã chắc, kết luận nào mới là gợi ý.
- H1, H2, H3 trên 500 câu: bạn có đồng ý với kết luận đã ghi không, dựa trên tiêu chí trong protocol_500.md? Nêu chỗ nào diễn giải quá mức.
- Ba rủi ro lớn nhất nếu nộp bài ngay bây giờ.
- Việc bạn đề nghị làm tiếp và vì sao.

Chờ tôi đồng ý rồi mới chạy thí nghiệm mới hoặc sửa mã.
```

## 2. Viết đề cương và bản thảo
```text
Viết đề cương bài báo 6–8 trang vào paper/outline.md theo giai đoạn 1 trong docs/03_next_steps.md.
Mỗi luận điểm ghi rõ bằng chứng nằm ở file nào trong results/ và mức độ chắc chắn. Đánh dấu [CẦN THÊM] ở chỗ thiếu bằng chứng.
Với tài liệu tham khảo: mở và đọc bản gốc từng bài trong docs/references.md, sửa lại mô tả nếu sai, và tìm thêm bài liên quan. Không trích bài bạn chưa đọc.
Đóng vai phản biện khó tính: liệt kê 5 câu hỏi khó nhất sẽ bị hỏi và cách trả lời.
```

## 3. Cải thiện bộ phân loại thanh điệu
```text
Làm giai đoạn 2 trong docs/03_next_steps.md. Chia train/dev/test theo người nói hoặc theo câu, không để câu trong results/list_500.csv lọt vào tập huấn luyện.
Chốt mô hình trên tập dev, ghi vào docs/ trước, rồi mới chấm test một lần.
Báo cáo recall từng thanh, đặc biệt hỏi và ngã, so với bản cũ.
```

## 4. Mở rộng thí nghiệm
```text
Làm giai đoạn 3 trong docs/03_next_steps.md. Viết protocol mới vào docs/ trước khi chạy: dữ liệu, nhiễu, mô hình, giả thuyết, tiêu chí.
Chạy thử 8 câu, cho tôi biết thời gian dự kiến, chờ tôi đồng ý rồi mới chạy đủ.
```

## 5. Rà soát trước khi nộp
```text
Đọc bản thảo như một phản biện độc lập. Kiểm tra từng con số trong bài với results/, từng trích dẫn với bản gốc, và từng câu khẳng định có vượt quá bằng chứng không.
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
