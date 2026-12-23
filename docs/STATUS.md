# Trạng thái

Cập nhật: 23/12/2026, 19:15 UTC.

## Đã xong
- Thí nghiệm thử 73 câu trên ba ASR, đo thanh điệu, trộn tín hiệu, hai vòng thích nghi. Xem `02_findings.md`.
- Chốt thiết kế thí nghiệm xác nhận 500 câu: `protocol_500.md`.
- 500 câu: trộn nhiễu, khử nhiễu, zipformer, đặc trưng thanh điệu.

## Đang chạy (trong phiên cloud đã tạo repo này)
| Phần | Nơi chạy | Kết quả sẽ nằm ở |
|---|---|---|
| PhoWhisper-small, 8.500 đoạn | Máy ảo cloud | `results/results_500.txt`, `results/results_500.jsonl`, `features/big500.pkl.xz` |

**Kết quả của zipformer, PhoWhisper và thanh điệu ở vòng 500 câu chưa được xem.** Đọc theo đúng tiêu chí trong protocol.

## Whisper-large-v3 trên 500 câu: xong (kiểm tra độ vững, không phải tiêu chí chính)
Đủ 8.500 đoạn. Nguồn: `results/logs/10_whisper_large_v3_500.txt`. WER gộp 4 điều kiện nhiễu, so với tín hiệu gốc:
- **H2 lặp lại:** GTCRN +12,0 (9,9 đến 14,1), DPDFNet2 +5,3 (3,5 đến 7,1).
- **H3 không đạt theo WER thô:** trộn 50% −0,7 (−2,1 đến +0,7). Với WER giới hạn 100% mỗi câu: −0,8 (−1,3 đến −0,4). Chỉ số giới hạn không phải tiêu chí đã chốt, nên ghi là thăm dò.

## Nếu các file trên chưa có sau khi `git pull`
Phiên cloud có thể đã dừng trước khi kịp đẩy lên. Khi đó:
1. **PhoWhisper:** `bash scripts/setup.sh audio`, `bash scripts/setup.sh phowhisper`, rồi `bash scripts/run_500.sh`. Mất khoảng 3 giờ trên 4 nhân CPU, chạy tiếp được nếu bị ngắt.
