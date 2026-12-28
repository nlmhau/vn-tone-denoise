# Bài báo

| File | Nội dung |
|---|---|
| `main.pdf`, `main.tex` | Bản tiếng Anh, một cột (13 trang), ẩn danh |
| `main_vi.pdf`, `main_vi.tex` | Bản tiếng Việt, một cột (14 trang), cùng nội dung |
| `main_ieee.pdf`, `main_vi_ieee.pdf` (và `.tex`) | Mẫu IEEE hai cột (6 và 7 trang), để nộp nơi yêu cầu mẫu này. Cùng lời văn, lược ba bảng (tổng quan, loại lỗi, nam và nữ), một đoạn và vài câu |
| `layout.tex` | Cách trình bày một cột và hai cột; không chứa nội dung. `\inlong{A}{B}` in A ở bản một cột và B ở bản hai cột; `\psec{...}` in số mục trong bảng tổng quan |
| `supplement.pdf`, `supplement.tex` | Tài liệu bổ sung tiếng Anh (17 trang): bảng tổng quan các thí nghiệm, các bản kế hoạch và mốc thời gian, mọi phép kiểm tra đã chốt trước kể cả phép không đạt, WER của mọi tín hiệu tái tổng hợp, tính chọn lọc của các phép can thiệp, các phép đối chứng thêm, và những câu, bảng, hình mà bài không còn chỗ in; loại lỗi, kết quả theo nam và nữ, các thiết lập |
| `supplement_vi.pdf`, `supplement_vi.tex` | Tài liệu bổ sung tiếng Việt (18 trang), cùng nội dung |
| `supp/` | Bảng và đoạn văn của tài liệu bổ sung, **sinh tự động** bằng `code/paper_supp.py`, đừng sửa tay |
| `sec_front.tex`, `sec_results.tex`, `sec_end.tex` | Các mục của bản tiếng Anh |
| `vi_front.tex`, `vi_results.tex`, `vi_end.tex` | Các mục của bản tiếng Việt |
| `refs.bib` | Tài liệu tham khảo; mức độ đã kiểm tra ở `docs/references.md` |
| `figs/`, `tables/` | Hình và bảng, **sinh tự động** từ `results/`, đừng sửa tay. Thêm chữ `extra` vào cuối hai lệnh sinh hình và bảng để có lại các hình, bảng của những bản trước (ví dụ một từ, tỷ lệ trộn, từng thanh, bộ dò và bộ dò theo độ sâu của bộ mã hóa, huấn luyện chung). Năm trong số đó nay in trong tài liệu bổ sung |

## Dựng lại từ đầu
```bash
.venv/bin/python code/paper_asr.py .        # thống kê văn bản nhận dạng (khoảng 40 giây)
.venv/bin/python code/paper_tone.py .       # thống kê thanh điệu
.venv/bin/python code/mech_ana.py . results/mechanism     # các phép kiểm tra M1, M2, M3
.venv/bin/python code/mech_extra.py . results/mechanism   # phân tích thăm dò
.venv/bin/python code/by_noise.py .         # tách theo loại nhiễu (thăm dò; sau paper_asr.py và mech_ana.py)
.venv/bin/python code/iv_ana.py .           # bản thiết kế can thiệp: 26 phép kiểm tra, 3 phép của phần S, 4 phép của phần T và các ước lượng (khoảng 80 giây)
.venv/bin/python code/onset_extra.py .      # âm đầu so với phần giữa vần theo loại phụ âm và theo SNR cục bộ (thăm dò)
.venv/bin/python code/eval_extra.py .       # giới tính của giọng nền, kết quả theo nam và nữ (thăm dò, khoảng 10 giây)
.venv/bin/python code/review_extra.py .     # các câu hỏi thêm của phản biện (thăm dò, khoảng 25 giây)
for l in en vi; do .venv/bin/python code/paper_figs.py . paper/figs $l; .venv/bin/python code/paper_tables.py . paper/tables $l; done
bash scripts/build_supplement.sh             # phần sinh tự động của tài liệu bổ sung, ghi vào paper/supp/ (hai ngôn ngữ)
cd paper && latexmk -pdf main.tex main_vi.tex main_ieee.tex main_vi_ieee.tex supplement.tex supplement_vi.tex
```
Dựng lại thì các file `.tex` sinh ra giống hệt bản đang lưu; các hình PDF chỉ khác ngày tạo ghi trong file, nội dung không đổi (đã thử trên một bản sao mới của kho mã ngày 25/12/2026: bốn file PDF dựng lại có nội dung chữ trùng với bản đang lưu).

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
| Bản thiết kế can thiệp, phần A đến H, V và S (`docs/protocol_intervention.md`) | `kaggle/interv_body.py`, `unseen_body.py`, `extra_body.py` | `kaggle/iv_unpack.py`, rồi `code/iv_counts.py . <tập>`, rồi `code/iv_ana.py .` (số lỗi theo từng câu đã có trong `results/intervention/`, nên chỉ cần lệnh cuối) |

## Khi điền tên tác giả
Phần này nói về bản hai cột `main_ieee.pdf`; bản một cột không bị giới hạn trang. Bản tiếng Anh ẩn danh còn trống khoảng 8 dòng ở trang 6. Đã thử: với khối tên gọn dưới đây và lời cảm ơn ba dòng, bài vẫn đúng 6 trang (thử lại ngày 28/12/2026). Ba khối tên đặt cạnh nhau, mỗi khối năm dòng, thì có thể tràn sang trang 7.
```latex
\author{\IEEEauthorblockN{Tên một, Tên hai, Tên ba}
\IEEEauthorblockA{\textit{Khoa, Trường}, Thành phố, Việt Nam \\ email1, email2, email3}}
```
Lời cảm ơn đặt trong `\section*{Acknowledgment}`, ngay trước `\bibliographystyle`. IEEE yêu cầu ghi ở đây tên hệ thống AI đã dùng, những mục có dùng, và mức độ dùng. Nếu vẫn cần thêm chỗ, đưa thêm một câu vào `\inlong{câu}{}` ở cả `sec_*.tex` và `vi_*.tex`: câu đó vẫn in ở bản một cột và chỉ mất ở bản hai cột. Trong tài liệu bổ sung, dòng tác giả ẩn danh nằm ở đầu `supplement.tex` và `supplement_vi.tex`.

**Đơn vị của khoảng tin cậy.** Từ ngày 25/12/2026, mọi khoảng tin cậy lấy mẫu lại theo người nói (19 người nói VIVOS; FLEURS không ghi người nói nên lấy theo câu), qua `code/resample.py`. Đặt biến môi trường `VT_UNIT=sentence` để có lại cách tính cũ, lấy mẫu theo câu. `code/unit_compare.py <kết quả tính theo câu> .` so hai cách trên 6.489 khoảng tin cậy và ghi `results/paper/unit_compare.txt`.

Kiểm tra mọi con số trong lời văn của cả hai bản: `.venv/bin/python scripts/check_paper.py` (phải in "ALL OK"). Con số mới trong bài phải có một câu kiểm tra trong `scripts/paper_statements.py` hoặc `scripts/paper_statements_iv.py` (phần can thiệp), hoặc một dòng ghi nguồn trong `scripts/paper_setup.txt` nếu là thông số thiết lập. Một câu kiểm tra được chấp nhận khi nó nằm nguyên văn trong bài hoặc trong tài liệu bổ sung, và phải cùng một nơi ở cả hai ngôn ngữ; vì vậy khi chuyển một câu từ bài sang tài liệu bổ sung thì chuyển ở cả hai bản. Các bảng và đoạn văn còn lại của tài liệu bổ sung do `code/paper_supp.py` viết thẳng từ file kết quả.

## Tác giả phải tự điền trước khi nộp
- Tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Các hội nghị phản biện ẩn danh thì giữ nguyên dòng ẩn danh.
- Khai báo dùng AI trong lời cảm ơn: IEEE yêu cầu nêu hệ thống đã dùng và phần nào có dùng.
- Lời cảm ơn hoặc chú thích về dữ liệu: ViMD, VIVOS và ESC-50 đều có giấy phép phi thương mại (`NOTICE.md`).
