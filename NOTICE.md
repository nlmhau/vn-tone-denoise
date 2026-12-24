# Nguồn dữ liệu và giấy phép
Repo **không** chứa âm thanh hay trọng số mô hình của bên thứ ba. Ngoại lệ: `models/tone_v2/` là ba bộ phân loại thanh do dự án tự huấn luyện trên FLEURS và VIVOS (VIVOS là CC BY-NC-SA, nên coi các mô hình này là phi thương mại). Các file trong `results/` có chứa **câu văn bản** lấy từ các bộ dữ liệu dưới đây.

| Nguồn | Giấy phép | Ghi chú |
|---|---|---|
| FLEURS (vi) | CC BY 4.0 | Ghi nguồn |
| VIVOS | CC BY-NC-SA 4.0 | Phi thương mại; có câu trong `list_500.csv` và kết quả 500 câu |
| ESC-50 | CC BY-NC | Chỉ dùng để trộn nhiễu |
| PhoWhisper | BSD-3, cần chấp nhận điều khoản trên Hugging Face | Không phân phối lại |
| ViMD (`nguyendv02/ViMD_Dataset`, bản `3a5b3015`, phần test) | CC BY-NC-ND 4.0 (chỉ ghi trên trang dữ liệu ở Hugging Face) | Dùng cho phép lặp lại. Repo không chứa âm thanh, kể cả bản đã trộn nhiễu; văn bản gốc của các bản ghi được chọn giữ nguyên trong `results/replication/rep_list.csv`. Giấy phép cấm phát hành bản phái sinh và cấm dùng thương mại: kiểm tra lại trước khi công khai repo |
| `nguyenvulebinh/wav2vec2-base-vietnamese-250h` | CC BY-NC-SA 4.0 (theo file giấy phép trong repo mô hình) | Chỉ dùng để căn chỉnh ranh giới âm tiết; không phân phối lại |
| HarmoChrono `base_16k` | Mã Apache-2.0, trọng số CC BY-NC-SA 4.0 | Chỉ dùng thử; không phân phối lại |

Hãy kiểm tra lại giấy phép tại trang gốc trước khi để repo ở chế độ công khai. Mã trong repo chưa gắn giấy phép.
