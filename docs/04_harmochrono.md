# Đánh giá HarmoChrono cho nghiên cứu này

Đọc ngày 23/12/2026. Nguồn: repo `github.com/vovanphuc/HarmoChrono` (commit `22514d9`), model card trên Hugging Face (`VoVanPhuc/HarmoChrono`, bản `e926237`), và bài giới thiệu của tác giả.
Số liệu trong các mục "tác giả tuyên bố" là của tác giả, chưa ai kiểm chứng độc lập, chưa có bài báo qua phản biện. Kết quả thử của ta ở mục "Kết quả thử" bên dưới.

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

## Kết quả thử (23/12/2026) [C: thăm dò]
48 câu của 6 người nói phát triển trong VIVOS train (không thuộc 500 câu kiểm tra), 898 từ, ASR zipformer, preset `base_16k` INT8. Nguồn: `results/logs/11_harmochrono_trial_dev48.txt`, mã `code/hc_try.py`.

WER (%):

| | Không xử lý | GTCRN | DPDFNet2 | HarmoChrono | Trộn 50% DPDFNet2 | Trộn 50% HarmoChrono |
|---|---|---|---|---|---|---|
| Nhiều người nói, 0 dB | 20,6 | 35,5 | 29,4 | 20,8 | 18,6 | 17,6 |
| Nhiều người nói, 5 dB | 7,3 | 11,1 | 10,9 | 7,8 | 6,3 | 6,2 |
| Môi trường, 0 dB | 8,8 | 13,9 | 9,7 | 11,7 | 8,1 | 8,1 |
| Môi trường, 5 dB | 6,0 | 7,1 | 6,1 | 6,7 | 5,6 | 5,6 |

Giọng sạch: 4,9 không xử lý, 5,0 qua HarmoChrono.
Gộp 4 điều kiện, so với không xử lý: GTCRN +6,2 (4,1 đến 8,5); DPDFNet2 +3,3 (1,6 đến 5,3); HarmoChrono +1,1 (−0,1 đến +2,2); trộn 50% HarmoChrono −1,3 (−2,0 đến −0,7).

Đọc kết quả:
- Khi nhiều người nói, HarmoChrono **không làm hại** ASR như hai mô hình kia, nhưng cũng **không giúp** (+0,2 ở 0 dB, khoảng tin cậy −4,3 đến +4,5).
- Với tạp âm môi trường ở 0 dB nó làm WER tăng (+2,9; 1,2 đến 5,1), dù ESC-50 có trong dữ liệu huấn luyện của nó.
- Trộn 50% với tín hiệu gốc vẫn là cách duy nhất giảm được WER.
- Tốc độ trên máy này: khoảng 1,0–1,2 lần thời gian thực với 2 luồng, trong lúc máy bận việc khác.
- Mẫu nhỏ, một ASR, chưa đo thanh điệu. Chưa đủ để đưa vào bài.

## Kế hoạch chạy trên 500 câu (ghi ngày 24/12/2026, trước khi chạy)
Người dùng đồng ý chạy ngày 24/12/2026. Đây là phần **mở rộng sau thí nghiệm xác nhận**: 500 câu này đã được dùng cho các hệ khác, nhưng chưa từng chạy qua HarmoChrono.

- **Mô hình:** `base_16k`, bản trọng số `e9262370079b3ab80a59e26f38d2263635498d32`, mã ở commit `22514d9b`. Chạy trên GPU Kaggle với biến thể mặc định của thư viện cho GPU (`block64_fp16`), mức triệt nhiễu mặc định. Bản thử 48 câu dùng `int8` trên CPU; sẽ so đầu ra của `fp32`, `block64_fp16` và `int8` trên 50 đoạn. Nếu GPU không chạy được mô hình này trên Kaggle thì dùng `int8` trên CPU và ghi rõ.
- **Dữ liệu:** 2.000 đoạn nhiễu của 500 câu (2 loại nhiễu × 2 mức SNR). Hai xử lý mới: `hc` và `mix50_hc` (0,5 × hc + 0,5 × tín hiệu nhiễu, cùng công thức với `mix50`).
- **ASR:** zipformer chạy tại máy, cùng cấu hình với kết quả chính. PhoWhisper-small và Whisper-large-v3 chạy trên GPU Kaggle bằng transformers fp16; vì PhoWhisper ở kết quả chính chạy bằng CTranslate2 int8, tín hiệu nhiễu được giải mã lại trong cùng cấu hình và mọi so sánh là trong cùng cấu hình.
- **Thanh điệu:** ba bộ phân loại v2 đã chốt, với ranh giới từ giọng sạch (như kết quả chính) và ranh giới từ chính tín hiệu (`protocol_tone_v2.md`, Amendment 2).
- **Cách gọi kết quả** (gộp 4 điều kiện, khoảng tin cậy 95% theo câu, so với không xử lý): "giúp" nếu cả khoảng nằm về phía tốt hơn, "hại" nếu cả khoảng nằm về phía xấu hơn, còn lại là "không rõ".
- **Dự đoán ghi trước, từ bản thử 48 câu:**
  - K1: HarmoChrono **không giúp** WER của zipformer (kết quả "không rõ" hoặc "hại").
  - K2: HarmoChrono làm WER tăng ít hơn DPDFNet2 khi nhiều người nói (hc trừ dpdfnet2 < 0, khoảng tin cậy không chứa 0).
  - K3: `mix50_hc` **giúp** WER của zipformer và PhoWhisper.
  - K4: HarmoChrono **giúp** độ đúng thanh điệu (biến thể C, ranh giới giọng sạch).
- Báo cáo riêng theo loại nhiễu: ESC-50 có trong dữ liệu huấn luyện của HarmoChrono, nên điều kiện tạp âm môi trường không phải phép thử công bằng; điều kiện nhiều người nói thì công bằng hơn.

## Kết quả trên 500 câu (24/12/2026)
Chạy trên GPU Kaggle: `base_16k`, biến thể `block64_fp16`, 2.000 đoạn nhiễu, không đoạn nào thiếu. Nguồn: `results/harmochrono/wer_500.txt`, `tone_500.txt`.

**Cả bốn dự đoán ghi trước đều đạt** (gộp 4 điều kiện trừ khi ghi khác, so với không xử lý, khoảng tin cậy 95% theo câu):

| Dự đoán | Kết quả | Đạt |
|---|---|---|
| K1: HarmoChrono không giúp WER zipformer | +2,0 (1,6 đến 2,4), tức **hại** | Có |
| K2: khi nhiều người nói, WER tăng ít hơn DPDFNet2 | hc trừ DPDFNet2 = −4,0 (−4,9 đến −3,2) | Có |
| K3: trộn 50% giúp zipformer và PhoWhisper | −0,5 (−0,7 đến −0,3) và −1,3 (−1,7 đến −0,9) | Có |
| K4: giúp độ đúng thanh điệu (biến thể C) | +10,2 (9,4 đến 11,0) | Có |

WER (%) và độ đúng thanh điệu (%), gộp 4 điều kiện nhiễu:

| Thước đo | Không xử lý | GTCRN | DPDFNet2 | HarmoChrono | Trộn 50% DPDFNet2 | Trộn 50% HarmoChrono |
|---|---|---|---|---|---|---|
| WER zipformer | 12,0 | +5,5 | +3,4 | +2,0 | −0,5 | −0,5 |
| WER PhoWhisper-small | 18,8 | | | +2,5 (2,0 đến 3,1) | | −1,3 |
| WER Whisper-large-v3 | 19,9 | | | +3,4 (1,6 đến 5,3) | | −1,4 (−2,8 đến −0,3) |
| Đúng thanh, C | 64,0 | +5,5 | +11,9 | +10,2 | +7,1 | +6,4 |
| Đúng thanh, A | 63,4 | +6,5 | +14,1 | +13,4 | +7,8 | +6,9 |
| Đúng thanh, B | 64,3 | +1,4 | +8,7 | +5,4 | +4,9 | +3,8 |

Ô trống: hai ASR Whisper ở lần chạy này dùng cấu hình khác kết quả chính (transformers fp16), nên không ghép chung hàng; số của GTCRN và DPDFNet2 ở `02_findings.md` mục 5.

- Nhiều người nói (điều kiện công bằng hơn cho HarmoChrono): zipformer +1,4 (0,9 đến 2,0), PhoWhisper +1,1 (0,2 đến 2,0), Whisper-large-v3 +2,2 (0,2 đến 3,9). Hại ít nhất trong ba mô hình khử nhiễu, nhưng vẫn hại.
- Tạp âm môi trường: zipformer +2,6 (2,0 đến 3,2), kém DPDFNet2 (+1,3), dù ESC-50 có trong dữ liệu huấn luyện của nó.
- Thanh điệu với ranh giới lấy từ chính tín hiệu: C +10,4 (9,6 đến 11,1), không đổi. HarmoChrono kém DPDFNet2 một chút về thanh (C −1,7; −2,3 đến −1,0).
- Whisper-large-v3, trộn 50%, WER chặn 100% mỗi câu: −0,6 (−1,2 đến −0,2).

Kiểm tra: Whisper-large-v3 giải mã lại 2.000 đoạn nhiễu trùng 100% lần chạy trước. PhoWhisper fp16 cho 18,8/5,0 (nhiễu/sạch) so với 19,0/5,2 của bản int8. Mô hình thanh điệu và zipformer trên Kaggle trùng mã băm với bản dùng cho kết quả chính. `scripts/verify_results.py` tính lại WER bằng mã độc lập.
Khác kế hoạch: so các biến thể mô hình trên 30 đoạn thay vì 50. `block64_fp16` gần như trùng `fp32` (SDR trung vị 73 dB); `int8` lệch nhiều hơn (39 dB); WER zipformer trên 30 đoạn đó: 14,3 / 14,1 / 14,1.

## Việc cần làm (danh sách ban đầu, phần chạy thử và 500 câu đã xong)
1. Thử trên người nói phát triển của VIVOS (không phải 500 câu): đo thời gian chạy và WER zipformer.
2. Nếu chạy được: ghi bổ sung vào `protocol_500.md`, rồi chạy `base_16k` trên 2.000 đoạn nhiễu của 500 câu, thêm cả bản trộn 50%.
3. Đo thanh điệu bằng bộ phân loại v2.

## Ngoài phạm vi
- **Voice Lock:** cần khoảng 10 giây giọng mẫu của người nói, là bài toán khác. Tác giả ghi kết quả kém hơn khi hai giọng Việt cùng giới giống nhau (3,4 dB so với 6,8 dB). Có thể là hướng mở rộng sau này, vì VIVOS có nhiều câu cho mỗi người nói.
- **Music Splitter:** không liên quan.
