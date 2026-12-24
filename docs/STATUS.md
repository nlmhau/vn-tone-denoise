# Trạng thái

Cập nhật: 24/12/2026, <!-- TIME --> UTC.

## Tóm tắt một dòng
Thí nghiệm, phân tích và bài báo (tiếng Anh theo mẫu IEEE, 6 trang, và bản tiếng Việt cùng nội dung) <!-- STATE -->. Việc còn lại là của tác giả: xem `03_next_steps.md`.

## Đã xong
| Việc | Kết quả ngắn | Chi tiết |
|---|---|---|
| Thí nghiệm thử 73 câu, trộn tín hiệu, hai vòng trộn thích nghi | Trộn 50% giúp nhẹ; trộn thích nghi không thắng mức cố định | `02_findings.md` mục 1 đến 4 |
| Thí nghiệm xác nhận 500 câu | H1, H2, H3 đều đạt | mục 5 |
| Bộ phân loại thanh v2 | H1 vẫn đúng với cả ba biến thể | mục 6, 7 |
| HarmoChrono trên 500 câu | Bốn dự đoán ghi trước đều đạt | mục 8, `04_harmochrono.md` |
| Thống kê thêm cho bài | Bộ ASR mất từ chứ không mất riêng thanh | mục 9 |
| M1: có phải do huấn luyện khớp điều kiện? | Đạt: không phải (+9,3 điểm khi chưa từng thấy tiếng nói khử nhiễu) | mục 10 |
| M2: thanh so với âm đầu, nguyên âm, âm cuối | Đạt: thanh phục hồi nhiều nhất | mục 10 |
| M3: hai góc nhìn | **Không đạt**, không đề xuất | mục 10 |
| M4: bộ dò trong bộ mã hóa của ASR | Khử nhiễu không làm thanh rõ hơn bên trong ASR; âm đầu mất nhiều nhất | mục 11 |
| M5: chèn nhiễu của câu khác | **Không đạt**: trộn có ích là nhờ tiếng nói được trả lại | mục 12 |
| Bổ sung 4: bản trộn 25% và 75% với Whisper-large-v3 | Bản trộn 75% không làm WER cao hơn tín hiệu nhiễu ở cả ba hệ nhận dạng (tính trung bình) | mục 13 |
| M6: hai phần của bản trộn 75% | Riêng nhiễu gốc không có ích (WER +4,0 đến +5,9 điểm so với DPDFNet2); riêng tiếng nói làm WER giảm 9,0 đến 15,1 điểm. Trộn có ích nhờ tiếng nói được trả lại | mục 14 |
| Huấn luyện chung (J1 đến J4) | <!-- JOINT --> | mục 15 |

Thiết kế ghi trước: `protocol_500.md`, `protocol_tone_v2.md`, `protocol_mechanism.md` (M1 đến M3, bổ sung 1 đến 7).

## Kiểm tra
```bash
.venv/bin/python scripts/verify_results.py   # tính lại các con số chính từ file thô
.venv/bin/python scripts/check_paper.py      # mọi con số trong lời văn của hai bản bài báo
```
Cả hai phải in "ALL OK".

## File kết quả
| File | Nội dung |
|---|---|
| `results/results_500.txt`, `results/results_500.jsonl` | WER và thanh điệu v1 trên 500 câu |
| `results/whisper_large_v3_500.jsonl`, `results/logs/10_*.txt` | Whisper-large-v3 |
| `results/tone_v2/` | Bộ phân loại v2: kết quả 500 câu (`tone_v2_500.*`), kết quả với ranh giới từ chính tín hiệu (`tone_v2_own.*`, căn chỉnh: `al_own.json.xz`), nhật ký tập phát triển, danh sách chia tập |
| `results/harmochrono/` | HarmoChrono trên 500 câu: bản chép lời của ba ASR, dự đoán thanh |
| `results/paper/` | Thống kê dùng trong bài (sinh bằng `code/paper_*.py`) |
| `results/mechanism/` | M1 đến M6 và huấn luyện chung: `mech_stats`, `mech_extra`, `enc_stats`, `fill_stats`, `split_stats`, `joint_stats`, `large75_stats` (`.txt` để đọc, `.json` để dùng), kèm file thô |
| `models/tone_v2/` | Ba mô hình v2 đã chốt (khoảng 1,4 MB mỗi mô hình). `code/tscore.py` đọc chúng từ `<thư mục làm việc>/t2/models/` |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu v1 |

Âm thanh đã trộn (1,5 GB) và đặc trưng khung của v2 (1,2 GB) không nằm trong repo. Tạo lại bằng `code/ctcalign.py` và `code/tfeat.py`; âm thanh có bản riêng tư trên Kaggle (`vn-tone-audio500`, `vn-tone-tonefeat`, tài khoản của người dùng).
