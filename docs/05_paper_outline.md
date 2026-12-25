# Đề cương bài báo

Cập nhật 25/12/2026. Loại bài: **phân tích thực nghiệm**. Đề cương dưới đây viết cho bản đầu; bản v7 (sau bản phản biện thứ hai) chuyển nhiều chi tiết sang tài liệu bổ sung và thêm phần T; bản v6 đổi tên và cấu trúc theo bản phản biện ngày 25/12 (`06_review_response.md`): thêm mục "điều gì làm mất từ" (đổi riêng từng tính chất của tín hiệu), các phép đối chứng cho mức tăng về thanh, và mục "nên dùng tín hiệu nào". Trưa ngày 25/12, sau một lượt đọc độc lập, bài bỏ hình bộ dò theo độ sâu của bộ mã hóa để còn chỗ cho phần S (đường bao phổ tách riêng khỏi nguồn giọng).

## Nơi gửi và định dạng
| Hội nghị | Hạn (tham khảo, phải kiểm tra lại trên trang chính thức) | Định dạng |
|---|---|---|
| FJCAI 2027, VKU, Đà Nẵng, 8 và 9/4/2027 ([trang chính thức](https://fjcai.org.vn/)) | 15/12/2026 (đã gia hạn một lần), **đã qua**; chỉ còn cách hỏi ban tổ chức | IEEE, 6 đến 8 trang, bài phải viết bằng tiếng Anh: bản tiếng Anh dùng được ngay |
| **MAPR 2027** ([trang chính thức](https://mapr.uit.edu.vn/)) | chưa công bố; năm 2026 là 15/5, hội nghị 13 và 14/8 | IEEE, tối đa 6 trang gồm tài liệu tham khảo, ẩn danh, tiếng Anh |
| VNICT 2027 | khoảng 15/8/2027 | |
| FAIR 2027 | chưa công bố; năm 2026 là 15/8 ([EasyChair](https://easychair.org/cfp/FAIR2026)), hội nghị 8 và 9/10 | tiếng Việt hoặc tiếng Anh |
| RIVF, SoICT, REV-ECIT 2027 | khoảng 15/9, 20/9, 15/10/2027 | IEEE hoặc Springer, tiếng Anh |

Nguồn: trang theo dõi hạn nộp của bên thứ ba và kết quả tìm kiếm; hạn năm 2027 phần lớn suy ra từ năm trước. Xem lại ngày 25/12/2026 qua trích đoạn của công cụ tìm kiếm; chưa mở được trang chính thức của từng hội nghị. Cẩn thận với các hội nghị "quốc tế" chỉ có trên trang danh sách sự kiện, nhận bài sát ngày và không rõ đơn vị tổ chức.
**Quyết định:** bản chính tiếng Anh, mẫu IEEE hai cột, tối đa 6 trang gồm tài liệu tham khảo, ẩn danh (hợp với đa số nơi gửi, gần nhất là MAPR). Kèm bản tiếng Việt đầy đủ để tác giả đọc và dùng cho nơi nhận tiếng Việt. Tên tác giả, đơn vị, lời cảm ơn: người dùng tự điền.

## Tên
*Tones Easier to Classify, Words Harder to Recognise: What Speech Enhancement Does to Vietnamese*
Thanh dễ phân loại hơn, từ khó nhận dạng hơn: tác động của khử nhiễu lên tiếng nói tiếng Việt

Rút gọn trưa ngày 25/12/2026 để tên còn hai dòng thay vì ba; tóm tắt vẫn nói rõ đây là khử nhiễu bằng mạng nơ-ron.

Tên cũ (đến bản v5): *Clearer Tones, Worse Transcripts: What Neural Speech Enhancement Does to Vietnamese Speech*. Đổi vì "rõ hơn" dễ bị hiểu là rõ hơn với người nghe, điều chưa được đo.

## Khẳng định và bằng chứng
| # | Khẳng định | Bằng chứng | Loại |
|---|---|---|---|
| 1 | Khử nhiễu làm máy nhận thanh điệu đúng hơn, với cả ba mô hình khử nhiễu | `results/paper/tone_stats.json`, `results/tone_v2/`, `results/harmochrono/tone_500.txt` | H1 chốt trước với bộ phân loại v1; v2 và HarmoChrono có thiết kế ghi trước |
| 2 | Cũng các tín hiệu đó làm WER tăng, với cả ba ASR | `results/paper/asr_stats.json`, `results_500.txt`, `harmochrono/wer_500.txt` | H2 chốt trước (hai ASR), Whisper-large-v3 bổ sung trước khi xem kết quả |
| 3 | Trong văn bản ASR, mọi phần của âm tiết đều sai nhiều hơn, kể cả thanh | `results/paper/asr_stats.json` | thăm dò, đã khai báo |
| 4 | Nghịch lý không phải do bộ nhận dạng thanh đã học tiếng nói khử nhiễu | thí nghiệm M1, `protocol_mechanism.md` | tiêu chí ghi trước |
| 5 | Khử nhiễu khôi phục thanh so với âm đầu, nguyên âm, âm cuối | thí nghiệm M2 | tiêu chí ghi trước |
| 6 | Kết hợp hai "góc nhìn" (tín hiệu nhiễu và tín hiệu đã khử) cho bộ nhận dạng thanh | thí nghiệm M3 | tiêu chí ghi trước |
| 7 | Trộn 50% cho ASR: giảm nhẹ WER | H3, `results_500.txt`, `harmochrono/wer_500.txt` | H3 chốt trước; **không phải ý tưởng mới**, là "observation adding" của Iwamoto và cộng sự |

## Cấu trúc (6 trang)
1. Introduction: vấn đề, khoảng trống, ba câu hỏi, đóng góp.
2. Related work: khử nhiễu hại ASR; thanh điệu trong nhiễu; tiếng Việt. Bài gần nhất: PESEM-VS (chỉ đo F0 và chất lượng, 20 câu, không ASR).
3. Method: dữ liệu và nhiễu; khử nhiễu; ASR; bộ nhận dạng thanh; các bộ dò âm đầu, nguyên âm, âm cuối; thống kê và chốt trước.
4. Results: hướng ngược nhau (hình 1, bảng 1); có phải do lệch dữ liệu huấn luyện không (bảng 2); ASR mất gì; dùng thế nào (trộn, hai góc nhìn; bảng 3 hoặc hình 2).
5. Discussion và giới hạn.
6. Conclusion.

## Phải nêu trong phần giới hạn
Nhiễu trộn nhân tạo; văn bản phải biết trước để cắt âm tiết; chưa có người nghe; giọng miền Nam nhập hỏi và ngã, chưa phân tích theo vùng; ESC-50 có trong dữ liệu huấn luyện của HarmoChrono và trong phần tăng cường dữ liệu của PhoWhisper; VIVOS train có trong dữ liệu huấn luyện của PhoWhisper; bộ phân loại v1 yếu hơn và mức tăng của v1 lớn hơn.
