# Trạng thái

Cập nhật: 23/12/2026, 18:10 UTC.

## Đã xong
- Thí nghiệm thử 73 câu trên ba ASR, đo thanh điệu, trộn tín hiệu, hai vòng thích nghi. Xem `02_findings.md`.
- Chốt thiết kế thí nghiệm xác nhận 500 câu: `protocol_500.md`.
- 500 câu: trộn nhiễu, khử nhiễu, zipformer, đặc trưng thanh điệu.

## Đang chạy (trong phiên cloud đã tạo repo này)
| Phần | Nơi chạy | Kết quả sẽ nằm ở |
|---|---|---|
| PhoWhisper-small, 8.500 đoạn | Máy ảo cloud | `results/results_500.txt`, `results/results_500.jsonl`, `features/big500.pkl.xz` |
| Whisper-large-v3, 8.500 đoạn | Kaggle, notebook riêng tư `vn-tone-large` | `results/whisper_large_v3_500.jsonl` |

**Chưa ai xem kết quả nào của vòng 500 câu.** Đọc theo đúng tiêu chí trong protocol.

## Nếu các file trên chưa có sau khi `git pull`
Phiên cloud có thể đã dừng trước khi kịp đẩy lên. Khi đó:
1. **PhoWhisper:** `bash scripts/setup.sh audio`, `bash scripts/setup.sh phowhisper`, rồi `bash scripts/run_500.sh`. Mất khoảng 3 giờ trên 4 nhân CPU, chạy tiếp được nếu bị ngắt.
2. **Whisper-large-v3:** mở notebook `vn-tone-large` trong tài khoản Kaggle của người dùng, tải `large_0.jsonl` và `large_1.jsonl` rồi ghép thành `results/whisper_large_v3_500.jsonl` (phải đủ 8.500 dòng). Sau đó chạy `.venv/bin/python code/ana_large.py .`
