# Nguồn dữ liệu và giấy phép
Repo **không** chứa âm thanh hay trọng số mô hình của bên thứ ba. Ngoại lệ: `models/tone_v2/` là ba bộ phân loại thanh do dự án tự huấn luyện trên FLEURS và VIVOS (VIVOS là CC BY-NC-SA, nên coi các mô hình này là phi thương mại). Các file trong `results/` có chứa **câu văn bản** lấy từ các bộ dữ liệu dưới đây.

| Nguồn | Giấy phép | Ghi chú |
|---|---|---|
| FLEURS (vi) | CC BY 4.0 | Ghi nguồn. `results/paper/babble_pool.csv` liệt kê tên file và giới tính người đọc của 361 bản ghi phần phát triển, lấy từ bảng mô tả của bộ dữ liệu |
| VIVOS | CC BY-NC-SA 4.0 | Phi thương mại; có câu trong `list_500.csv` và kết quả 500 câu |
| ESC-50 | CC BY-NC | Chỉ dùng để trộn nhiễu |
| PhoWhisper | BSD-3, cần chấp nhận điều khoản trên Hugging Face | Không phân phối lại |
| ViMD (`nguyendv02/ViMD_Dataset`, bản `3a5b3015`, phần test) | CC BY-NC-ND 4.0 (chỉ ghi trên trang dữ liệu ở Hugging Face) | Dùng cho phép lặp lại. Repo không chứa âm thanh, kể cả bản đã trộn nhiễu; văn bản gốc của các bản ghi được chọn giữ nguyên trong `results/replication/rep_list.csv`. Giấy phép cấm phát hành bản phái sinh và cấm dùng thương mại: kiểm tra lại trước khi công khai repo |
| `nguyenvulebinh/wav2vec2-base-vietnamese-250h` | CC BY-NC-SA 4.0 (theo file giấy phép trong repo mô hình) | Chỉ dùng để căn chỉnh ranh giới âm tiết; không phân phối lại |
| HarmoChrono `base_16k` | Mã Apache-2.0, trọng số CC BY-NC-SA 4.0 | Mã ở commit `22514d9`, trọng số bản `e926237`; không phân phối lại |
| ViCocktail, phần test (`nguyenvulebinh/ViCocktail` trên Hugging Face, bản `6a42aa56`) | **Trang dữ liệu không ghi giấy phép** | Chỉ dùng để chấm điểm. Repo không chứa âm thanh, nhãn hay bản chép lời nào của bộ này; `results/intervention/` chỉ có số lỗi theo từng đoạn. Hỏi tác giả bộ dữ liệu trước khi dùng vào việc khác |
| Montreal Forced Aligner 3.4.5, mô hình âm học và từ điển `vietnamese_mfa` bản 3.0.0 | Xem trang mô hình của MFA | Chỉ dùng để tách âm đầu và vần trên bản ghi sạch; không phân phối lại mô hình. Repo chỉ lưu các mốc thời gian (`results/intervention/regions_500.json`) |
| pyworld 0.3.5 (WORLD), praat-parselmouth 0.4.7, torchcrepe (CREPE) | Giấy phép của từng gói trên PyPI | Cài khi chạy trên Kaggle; không sao chép mã vào repo |

Hãy kiểm tra lại giấy phép tại trang gốc trước khi để repo ở chế độ công khai. Mã trong repo chưa gắn giấy phép.
