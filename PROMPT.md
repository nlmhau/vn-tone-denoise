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
