# Trạng thái

Cập nhật: 24/12/2026, 15:25 UTC.

## Tóm tắt một dòng
Bài báo (tiếng Anh theo mẫu IEEE, 6 trang, và bản tiếng Việt cùng nội dung) đã có mọi kết quả đến phép lặp lại trên ViMD; hai lệnh kiểm tra đều in "ALL OK". **Còn chờ hai phép thử huấn luyện** (xem "Đang chạy"), rồi mới giao bản cuối.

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
| Huấn luyện chung (J1 đến J4) | Cổng trộn học qua hệ nhận dạng **không hơn** bản trộn 50% cố định (PhoWhisper +0,2 [0,0; +0,5], Zipformer 0,0); thêm mục tiêu thanh thì thanh tăng 1,6 điểm nhưng WER tăng 0,5 điểm: không đề xuất cổng nào. Tinh chỉnh PhoWhisper trên tiếng nói khử nhiễu làm tác hại của DPDFNet2 giảm từ +4,2 xuống +1,7 điểm, **không hết**. Huấn luyện cùng cổng trộn lợi 1,5 điểm so với chỉ tinh chỉnh trên nhiễu, nhưng bản trộn 50% cố định đã cho gần bằng (1,3). Trung bình 3 lượt huấn luyện | mục 15 |
| Hệ nhận dạng đọc cả hai tín hiệu, 1.000 bước (J5, J6) | **Không đạt J5:** hợp nhất sớm kém bản trộn 50% cố định 1,2 điểm WER, hợp nhất muộn ngang bằng (+0,2 [−0,2; +0,7]). J6 đạt: cả hai có dùng tín hiệu đã khử nhiễu. 3 lượt | mục 16 |
| Lặp lại H1 đến H3 trên lời phỏng vấn của 63 tỉnh thành (ViMD) | **Cả ba lặp lại được:** thanh +4,4 và +8,9 điểm; WER +4,3 đến +9,4 điểm; bản trộn 50% −0,8 và −1,9. Thanh tăng và WER tăng ở cả ba vùng; lợi ích của bản trộn không rõ với Zipformer ở miền Bắc | mục 17 |
| Bản ghi có nhiễu tự nhiên yếu, không trộn thêm nhiễu | Thay đổi nhỏ hơn nhiều: DPDFNet2 làm thanh tăng khoảng 2 điểm và WER của Zipformer tăng 0,4 đến 0,5 điểm; với PhoWhisper không thấy WER tăng | mục 17 |
| Tách theo loại nhiễu (thăm dò) | Với DPDFNet2, tiếng nhiều người nói làm hỏng âm đầu ngay trong tín hiệu; với tạp âm môi trường thì không, nhưng âm đầu vẫn giảm trong bộ mã hóa của Whisper | mục 18 |
| Hai lượt đọc độc lập bản thảo (tiếng Việt 17 điểm, tiếng Anh 12 điểm) | Đã kiểm chứng từng điểm và sửa cả hai bản: bỏ các câu nói quá, thêm hai kết quả đã chốt mà bản thảo chưa báo cáo, thêm các thông số còn thiếu | `paper/`, mục 18 |

Thiết kế ghi trước: `protocol_500.md`, `protocol_tone_v2.md`, `protocol_mechanism.md` (M1 đến M3, bổ sung 1 đến 10 và các quy tắc đọc kết quả), `protocol_replication.md`.

## Đang chạy (24/12/2026)
Thiết kế của cả hai phần đã commit trước khi có kết quả nào.

| Phần | Thiết kế | Ở đâu | Bước tiếp theo |
|---|---|---|---|
| Huấn luyện dài gấp 4 (4.000 bước) cho `ftn`, `fte`, `dual`, `late`, 3 lượt | `protocol_mechanism.md`, bổ sung 9 | sáu notebook `vn-tone-long{0,1,2}{a,b}` (a: `ftn;fte`, b: `dual;late`): `long1b`, `long2b` ở tài khoản 1; `long0a` (xong), `long0b`, `long1a` ở tài khoản 2; `long2a` ở tài khoản 3 | giải nén vào `results/mechanism/long/run<r>/`, chạy `code/long_ana.py .` |
| Đối chứng `ftm`: tinh chỉnh trên tiếng nói sạch và chính bản trộn 50%, 1.000 và 4.000 bước, 3 lượt (J7) | `protocol_mechanism.md`, bổ sung 10 | notebook `vn-tone-ftmx` ở tài khoản 3 (thêm lúc 15:21 UTC); hai lượt `ftm` 4.000 bước với hạt giống 1 và 2 nằm trong `long1b` và `long2b` | 1.000 bước vào `results/mechanism/two/run<r>/`, 4.000 bước vào `long/run<r>/`; chạy lại `code/two_ana.py .` và `code/long_ana.py .` |

Cách tiếp tục nếu phiên làm việc bị ngắt: các notebook vẫn chạy và giữ kết quả trên Kaggle (`joint_results.zip`). Tải về, giải nén bằng `python -I` vào một thư mục trống, rồi chạy các script phân tích ở cột cuối. **Không xem WER của từng lượt 4.000 bước trước khi đủ ba lượt.**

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
| `results/replication/` | Phép lặp lại: danh sách bản ghi, bản chép lời của ba hệ nhận dạng, quyết định về thanh, `rep_stats` (`.txt`, `.json`), `rep_extra.txt` (thăm dò) |
| `models/tone_v2/` | Ba mô hình v2 đã chốt (khoảng 1,4 MB mỗi mô hình). `code/tscore.py` đọc chúng từ `<thư mục làm việc>/t2/models/` |
| `features/big500.pkl.xz` | Đặc trưng thanh điệu v1 |

Âm thanh đã trộn (1,5 GB) và đặc trưng khung của v2 (1,2 GB) không nằm trong repo. Tạo lại bằng `code/ctcalign.py` và `code/tfeat.py`; âm thanh có bản riêng tư trên Kaggle (`vn-tone-audio500`, `vn-tone-tonefeat`, tài khoản của người dùng).
