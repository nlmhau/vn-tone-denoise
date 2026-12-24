# Trạng thái

Cập nhật: 24/12/2026, 02:30 UTC.

## Đã xong
- Thí nghiệm thử 73 câu, trộn tín hiệu, hai vòng thích nghi.
- **Thí nghiệm xác nhận 500 câu: H1, H2, H3 đều đạt** (`02_findings.md` mục 5). Whisper-large-v3: H2 lặp lại, H3 không đạt theo WER thô.
- **Bộ phân loại thanh v2** (`02_findings.md` mục 6): giọng sạch 60% lên 81–84%; H1 vẫn đúng với cả ba biến thể, mức tăng nhỏ hơn.
- **HarmoChrono trên 500 câu** (`04_harmochrono.md`, `02_findings.md` mục 8): cả bốn dự đoán ghi trước đều đạt; cùng nghịch lý với hai mô hình kia.
- **Ranh giới âm tiết lấy từ chính tín hiệu** (`02_findings.md` mục 7): kết quả không đổi; C + DPDFNet2 đưa độ đúng thanh trong nhiễu từ 63,5% lên 75,4%.

Không còn việc nào đang chạy.

## Việc tiếp theo, theo thứ tự
1. **Loại bài:** hai điều kiện cho phần đề xuất "nhận dạng thanh điệu bền với nhiễu" đã đạt (mục 6 và 7 của `02_findings.md`); người dùng chưa chốt.
2. Rà soát tài liệu, đề cương.
3. Kiểm chứng bằng người nghe; nhiễu thật Việt Nam; vùng miền.

## File chính
| File | Nội dung |
|---|---|
| `results/results_500.txt`, `results/results_500.jsonl` | WER và thanh điệu v1 trên 500 câu |
| `results/whisper_large_v3_500.jsonl`, `results/logs/10_*.txt` | Whisper-large-v3 |
| `results/tone_v2/` | Bộ phân loại v2: kết quả 500 câu (`tone_v2_500.*`), kết quả với ranh giới từ chính tín hiệu (`tone_v2_own.*`, căn chỉnh: `al_own.json.xz`), nhật ký tập phát triển, danh sách chia tập |
| `results/harmochrono/` | HarmoChrono trên 500 câu: bản chép lời của ba ASR, dự đoán thanh, bảng `wer_500.txt` và `tone_500.txt` |
| `models/tone_v2/` | Ba mô hình v2 đã chốt (khoảng 1,4 MB mỗi mô hình). `code/tscore.py` đọc chúng từ `<thư mục làm việc>/t2/models/` |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu v1 |

Âm thanh đã trộn (1,5 GB) và đặc trưng khung của v2 (1,2 GB) không nằm trong repo. Tạo lại bằng `code/ctcalign.py` và `code/tfeat.py`; âm thanh có bản riêng tư trên Kaggle (`vn-tone-audio500`, `vn-tone-tonefeat`, tài khoản của người dùng).
