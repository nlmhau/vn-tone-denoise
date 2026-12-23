# Đánh giá HarmoChrono cho nghiên cứu này

Đọc ngày 23/12/2026. Nguồn: repo `github.com/vovanphuc/HarmoChrono` (commit `22514d9`), model card trên Hugging Face (`VoVanPhuc/HarmoChrono`, bản `e926237`), và bài giới thiệu của tác giả.
**Chưa chạy thử.** Mọi số liệu dưới đây là của tác giả, chưa ai kiểm chứng độc lập, chưa có bài báo qua phản biện.

## Kết luận
**Nên đưa vào như mô hình khử nhiễu thứ ba, sau khi thử nhỏ.** Không thay đổi hướng bài báo. Voice Lock và Music Splitter nằm ngoài phạm vi.

## Nó là gì
| | Tác giả tuyên bố | Đã thấy trong repo |
|---|---|---|
| Voice Clean | Giữ giọng chính, giảm tạp âm và tiếng người ở xa, 16 và 48 kHz | Có preset `base_16k`, `pro_16k` (16 kHz), `base`, `pro`, `se_*_48k` |
| Kích thước | Đủ nhỏ để chạy thời gian thực trên CPU | 11,5 triệu tham số (`base_16k`), 21,4 triệu (`pro_16k`). GTCRN: 0,048 triệu |
| Tốc độ | 5,36 ms cho mỗi 10 ms âm thanh | Đo trên Core Ultra 9 285K, 4 luồng, INT8, bản 48 kHz. Chưa đo trên máy của ta |
| Cách chạy | Không cần PyTorch | Gói Python `harmochrono` dùng ONNX Runtime, tải trọng số từ Hugging Face |
| Giấy phép mã | Mã nguồn mở | Apache-2.0 |
| Giấy phép trọng số | | **CC BY-NC-SA 4.0**: chỉ dùng nghiên cứu, phi thương mại |
| Dữ liệu huấn luyện | | DNS5, LibriSpeech, RIRS_NOISES, MUSAN, DEMAND, EARS, **ESC-50** |

## Số liệu của tác giả liên quan tới ta
WER trên LibriSpeech (tiếng Anh), sau khi xử lý:

| | Nhiều người nói, +2 dB | Nhiễu, 0 dB | Sạch |
|---|---|---|---|
| GTCRN | 66,7 | 18,4 | |
| DeepFilterNet3 | 64,6 | 15,9 | |
| HarmoChrono Base | 44,9 | 9,7 | 3,6 |
| HarmoChrono Pro | 47,8 | 9,7 | 4,3 |

Ba chỗ thiếu:
1. **Không có WER của tín hiệu không xử lý.** Bảng cho biết mô hình nào ít hại hơn, không cho biết có tốt hơn "không làm gì" hay không. Đó đúng là câu hỏi của bài báo này.
2. **Không có WER tiếng Việt.** Tiếng Việt chỉ xuất hiện ở Voice Lock, đo bằng SI-SDR.
3. ASR là Whisper, không ghi rõ cỡ mô hình trong các file đã đọc.

## Vì sao có ích
- Trả lời phản biện "bạn chỉ thử mô hình rất nhỏ". HarmoChrono lớn hơn GTCRN khoảng 240 lần và được huấn luyện cho đúng trường hợp nhiều người nói, nơi GTCRN và DPDFNet2 hại ASR nặng nhất (+8 đến +20 điểm WER ở 0 dB).
- Kết quả nào cũng đáng báo cáo. Nếu WER vẫn tăng: nghịch lý đúng cả với mô hình mạnh. Nếu WER giảm: kết luận phải đổi thành "tác hại tùy loại mô hình", và đó là phát hiện quan trọng hơn.
- Mô hình do người Việt phát triển, chưa có đánh giá độc lập trên tiếng Việt. Hợp với hội nghị trong nước.

## Rủi ro và cách xử lý
| Rủi ro | Cách xử lý |
|---|---|
| **ESC-50 nằm trong dữ liệu huấn luyện của nó, và là nguồn tạp âm môi trường của ta.** So sánh ở điều kiện môi trường sẽ thiên vị cho nó | Chỉ coi điều kiện nhiều người nói là so sánh công bằng. Muốn so ở tạp âm môi trường thì dùng nguồn nhiễu khác (nhiễu thật Việt Nam, đã có trong kế hoạch) |
| Model card liệt kê FLEURS và cảm ơn VIVOS, không nói rõ dùng để huấn luyện hay chỉ để đánh giá | Hỏi tác giả. Nếu không rõ, ghi là hạn chế |
| Thêm mô hình sau khi đã thấy kết quả | Ghi bổ sung vào protocol trước khi chạy, báo cáo là phân tích bổ sung |
| Dự án đổi nhanh (repo và trọng số đều cập nhật trong ngày đọc) | Ghim commit và bản trọng số |
| Chưa có bài báo qua phản biện | Trích dẫn repo, tự báo cáo số đo của mình |
| Trọng số phi thương mại | Đủ cho bài báo. Ghi giấy phép trong `NOTICE.md` |

## Việc cần làm nếu đồng ý
1. Thử trên người nói phát triển của VIVOS (không phải 500 câu): đo thời gian chạy và WER zipformer. Mã đã viết sẵn: `code/hc_try.py`.
2. Nếu chạy được: ghi bổ sung vào `protocol_500.md`, rồi chạy `base_16k` trên 2.000 đoạn nhiễu của 500 câu, thêm cả bản trộn 50%.
3. Đo thanh điệu bằng bộ phân loại v2.

## Ngoài phạm vi
- **Voice Lock:** cần khoảng 10 giây giọng mẫu của người nói, là bài toán khác. Tác giả ghi kết quả kém hơn khi hai giọng Việt cùng giới giống nhau (3,4 dB so với 6,8 dB). Có thể là hướng mở rộng sau này, vì VIVOS có nhiều câu cho mỗi người nói.
- **Music Splitter:** không liên quan.
