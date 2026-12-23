# Trạng thái

Cập nhật: 23/12/2026, 21:55 UTC.

## Đã xong
- Thí nghiệm thử 73 câu, trộn tín hiệu, hai vòng thích nghi.
- **Thí nghiệm xác nhận 500 câu: H1, H2, H3 đều đạt** (`02_findings.md` mục 5). Whisper-large-v3: H2 lặp lại, H3 không đạt theo WER thô.
- **Bộ phân loại thanh v2** (`02_findings.md` mục 6): giọng sạch 60% lên 81–84%; H1 vẫn đúng với cả ba biến thể, mức tăng nhỏ hơn.
- Thử HarmoChrono trên 48 câu phát triển (`04_harmochrono.md`).

Không còn việc nào đang chạy.

## Việc tiếp theo, theo thứ tự
1. **Quyết định loại bài:** phân tích thuần, hay thêm đề xuất "nhận dạng thanh điệu bền với nhiễu" (xem `00_brief.md`).
2. HarmoChrono trên 500 câu, nếu người dùng đồng ý: ghi bổ sung protocol trước, chạy trên GPU Kaggle.
3. Rà soát tài liệu, đề cương.
4. Kiểm chứng bằng người nghe; nhiễu thật Việt Nam; vùng miền.

## File chính
| File | Nội dung |
|---|---|
| `results/results_500.txt`, `results/results_500.jsonl` | WER và thanh điệu v1 trên 500 câu |
| `results/whisper_large_v3_500.jsonl`, `results/logs/10_*.txt` | Whisper-large-v3 |
| `results/tone_v2/` | Bộ phân loại v2: kết quả 500 câu, nhật ký tập phát triển, danh sách chia tập |
| `models/tone_v2/` | Ba mô hình v2 đã chốt (khoảng 1,4 MB mỗi mô hình). `code/tscore.py` đọc chúng từ `<thư mục làm việc>/t2/models/` |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu v1 |

Âm thanh đã trộn (1,5 GB) và đặc trưng khung của v2 (1,2 GB) không nằm trong repo. Tạo lại bằng `code/ctcalign.py` và `code/tfeat.py`; âm thanh có bản riêng tư trên Kaggle (`vn-tone-audio500`, `vn-tone-tonefeat`, tài khoản của người dùng).
