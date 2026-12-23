# Tóm tắt nghiên cứu (đọc file này đầu tiên)

Cập nhật: 23/12/2026.

## Chủ đề
**Khử nhiễu bằng học sâu ảnh hưởng thế nào tới tiếng Việt: thanh điệu so với nhận dạng tiếng nói (ASR).**

Câu hỏi nghiên cứu:
1. Sau khi khử nhiễu, thông tin thanh điệu được khôi phục hay bị làm hỏng?
2. ASR tiếng Việt tốt lên hay kém đi?
3. Nếu hai thứ đi ngược nhau thì lỗi nằm ở đâu trong âm tiết, và nên dùng khử nhiễu thế nào?

## Phát hiện trung tâm
**Một nghịch lý:** khử nhiễu giúp máy nhận ra thanh điệu tốt hơn, nhưng làm ASR kém đi.
Đã xác nhận trên 500 câu mới theo thiết kế chốt trước (`protocol_500.md`). Chênh so với tín hiệu nhiễu không xử lý, gộp 4 điều kiện nhiễu:

| | Không xử lý | GTCRN | DPDFNet2 | Trộn 50% |
|---|---|---|---|---|
| Độ đúng thanh (%) | 33,2 | +9,2 | +19,8 | +7,1 |
| WER zipformer | 12,0 | +5,5 | +3,4 | −0,5 |
| WER PhoWhisper-small | 19,0 | +9,2 | +3,9 | −1,7 |
| WER Whisper-large-v3 | | +12,0 | +5,3 | −0,7 (chưa rõ) |

Khoảng tin cậy và chi tiết: `02_findings.md` mục 5.

## Hướng đi
**Bài phân tích thực nghiệm** cho hội nghị trong nước. Không đề xuất mô hình khử nhiễu mới. Ba đóng góp dự kiến:
1. Phép đo thanh điệu bằng âm học, tách khỏi ngữ cảnh từ vựng của ASR.
2. Phát hiện nghịch lý trên, phân tích theo âm đầu, nguyên âm, âm cuối, thanh, trên ba ASR và hai bộ dữ liệu.
3. Khuyến nghị thực hành: trộn cố định 50% có thể giảm nhẹ WER; trộn thích nghi không giúp thêm.

## Mục tiêu cần đạt
| # | Mục tiêu | Xong khi | Trạng thái |
|---|---|---|---|
| 1 | Xác nhận kết quả chính trên dữ liệu mới | H1, H2, H3 kiểm định theo tiêu chí chốt trước | **Xong** |
| 2 | Phép đo thanh điệu đáng tin | Bộ phân loại tốt hơn rõ mức 60% trên giọng sạch; H1 kiểm tra lại bằng bộ mới | Đang làm (`protocol_tone_v2.md`) |
| 3 | Kiểm chứng bằng người nghe | 15–20 người nghe chọn thanh, so với phép đo bằng máy | Chưa làm |
| 4 | Độ vững | Thêm mô hình khử nhiễu thứ ba, nhiễu thật Việt Nam, phân tích vùng miền | Đang thử HarmoChrono (`04_harmochrono.md`); còn lại chưa làm |
| 5 | Rà soát tài liệu | Mọi trích dẫn đã đọc từ bản gốc | Chưa làm (`references.md`) |
| 6 | Viết và nộp bài | Mọi con số khớp `results/`; hạn nộp 2027 đã xác nhận trên trang hội nghị | Chưa làm |
| 7 | Công bố mã và danh sách câu | Repo chạy lại được từ bản sao sạch | Gói đã xong, chưa đẩy lên GitHub |

## Bài báo không được khẳng định
- "Người nghe nhận thanh tốt hơn": mới đo bằng máy, chưa có người nghe.
- Bất cứ điều gì về hỏi và ngã: bộ phân loại hiện tại gần như không nhận ra ngã.
- "Trộn 50% luôn tốt": mức giảm nhỏ và chưa rõ trên Whisper-large-v3.
- Kết quả cho nhiễu thật: mới thử nhiễu trộn nhân tạo ở 0 và 5 dB.

## Điểm yếu phản biện sẽ hỏi trước
1. Bộ phân loại thanh yếu, và mức tăng có thể do bộ dò F0 hoạt động kém trên tín hiệu nhiễu.
2. Chỉ có hai mô hình khử nhiễu, đều nhỏ.
3. Luận điểm "khử nhiễu hại ASR" không mới; điểm mới là phần thanh điệu và phân tích theo âm tiết tiếng Việt.
