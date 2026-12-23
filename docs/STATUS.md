# Trạng thái

Cập nhật: 23/12/2026, 19:40 UTC.

## Đã xong
- Thí nghiệm thử 73 câu, trộn tín hiệu, hai vòng thích nghi.
- **Thí nghiệm xác nhận 500 câu (8.500 đoạn), thiết kế chốt trước: H1, H2, H3 đều đạt.** Chi tiết: `02_findings.md` mục 5.
- Kiểm tra độ vững bằng Whisper-large-v3: H2 lặp lại, H3 không đạt theo WER thô.

Không còn việc nào đang chạy.

## Việc tiếp theo, theo thứ tự
1. Đề cương và rà soát tài liệu (giai đoạn 1 trong `03_next_steps.md`).
2. **Bộ phân loại thanh tốt hơn và kiểm chứng bằng người nghe.** Đây là điểm phản biện sẽ hỏi đầu tiên: bộ hiện tại đúng khoảng 60% trên giọng sạch và gần như không nhận ra thanh ngã.
3. Nhiễu thật Việt Nam và phân tích theo vùng miền.

## File chính của vòng 500 câu
| File | Nội dung |
|---|---|
| `results/results_500.txt` | Bảng và kiểm định |
| `results/results_500.jsonl` | Từng đoạn: câu nhận dạng, số lỗi, STOI, PESQ |
| `results/whisper_large_v3_500.jsonl`, `results/logs/10_*.txt` | Whisper-large-v3 |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu, để phân tích lại không cần âm thanh |

Âm thanh đã trộn (1,5 GB) không nằm trong repo. Có bản riêng tư trên Kaggle (`vn-tone-audio500`, tài khoản của người dùng), hoặc tạo lại bằng `scripts/run_500.sh`.
