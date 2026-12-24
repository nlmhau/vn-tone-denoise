# Bài báo

| File | Nội dung |
|---|---|
| `main.pdf`, `main.tex` | Bản chính tiếng Anh, mẫu IEEE hai cột, ẩn danh |
| `main_vi.pdf`, `main_vi.tex` | Bản tiếng Việt, cùng nội dung |
| `sec_front.tex`, `sec_results.tex`, `sec_end.tex` | Các mục của bản tiếng Anh |
| `vi_front.tex`, `vi_results.tex`, `vi_end.tex` | Các mục của bản tiếng Việt |
| `refs.bib` | Tài liệu tham khảo; mức độ đã kiểm tra ở `docs/references.md` |
| `figs/`, `tables/` | Hình và bảng, **sinh tự động** từ `results/`, đừng sửa tay |

## Dựng lại từ đầu
```bash
.venv/bin/python code/paper_asr.py .        # thống kê văn bản nhận dạng (khoảng 40 giây)
.venv/bin/python code/paper_tone.py .       # thống kê thanh điệu
.venv/bin/python code/mech_ana.py . results/mechanism     # các phép kiểm tra M1, M2, M3
.venv/bin/python code/mech_extra.py . results/mechanism   # phân tích thăm dò
.venv/bin/python code/by_noise.py .         # tách theo loại nhiễu (thăm dò; sau paper_asr.py và mech_ana.py)
for l in en vi; do .venv/bin/python code/paper_figs.py . paper/figs $l; .venv/bin/python code/paper_tables.py . paper/tables $l; done
cd paper && latexmk -pdf main.tex main_vi.tex
```
Các phép thử sau cần kết quả thô tải từ Kaggle; thống kê đã lưu sẵn trong `results/mechanism/`, nên bình thường không phải chạy lại:

| Phép thử | Script Kaggle | Phân tích |
|---|---|---|
| M4, bộ dò trong bộ mã hóa | `kaggle/enc_body.py` | `code/enc_ana.py . <thư mục đã giải nén> results/mechanism` |
| M5, chèn nhiễu | `kaggle/fill_body.py` | `code/fill_ana.py . <thư mục đã giải nén> results/mechanism` |
| J1 đến J4, huấn luyện chung | `kaggle/joint_body.py` | `code/joint_ana.py . <thư mục lần 0>,<lần 1>,<lần 2> results/mechanism` (mỗi lần chạy một thư mục; đặt `VT_SEED` khi chạy trên Kaggle) |
| Bổ sung 4, bản trộn 25% và 75% | `kaggle/large75_body.py` | `code/large75_ana.py . <thư mục đã giải nén> results/mechanism` |
| Bổ sung 5 (M6), hai phần của bản trộn 75% | `kaggle/split_body.py` | `code/split_ana.py . <thư mục đã giải nén> results/mechanism <thư mục của bổ sung 4>` |
| Bổ sung 8 và 10, mô hình đọc cả hai tín hiệu và đối chứng `ftm`, 1.000 bước | `kaggle/joint_body.py` với `VT_ARMS` | `code/two_ana.py .` (file thô đã có trong `results/mechanism/two/`) |
| Bổ sung 9 và 10, huấn luyện 4.000 bước | `kaggle/joint_body.py` với `VT_ARMS`, `VT_UP=4000` | `code/long_ana.py .` (file thô trong `results/mechanism/long/`) |
| Lặp lại trên ViMD và trên bản ghi có nhiễu tự nhiên | `kaggle/rep_body.py` | `code/rep_ana.py .` (file thô trong `results/replication/`) |

Kiểm tra mọi con số trong lời văn của cả hai bản: `.venv/bin/python scripts/check_paper.py` (phải in "ALL OK"). Con số mới trong bài phải có một câu kiểm tra trong `scripts/paper_statements.py`, hoặc một dòng ghi nguồn trong `scripts/paper_setup.txt` nếu là thông số thiết lập.

## Tác giả phải tự điền trước khi nộp
- Tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Các hội nghị phản biện ẩn danh thì giữ nguyên dòng ẩn danh.
- Khai báo dùng AI trong lời cảm ơn: IEEE yêu cầu nêu hệ thống đã dùng và phần nào có dùng.
- Lời cảm ơn hoặc chú thích về dữ liệu: ViMD, VIVOS và ESC-50 đều có giấy phép phi thương mại (`NOTICE.md`).
