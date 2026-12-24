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
for l in en vi; do .venv/bin/python code/paper_figs.py . paper/figs $l; .venv/bin/python code/paper_tables.py . paper/tables $l; done
cd paper && latexmk -pdf main.tex main_vi.tex
```
Kiểm tra mọi con số trong lời văn của cả hai bản: `.venv/bin/python scripts/check_paper.py` (phải in "ALL OK").

## Tác giả phải tự điền trước khi nộp
Tên, đơn vị, email, lời cảm ơn, nguồn tài trợ. Các hội nghị phản biện ẩn danh thì giữ nguyên dòng ẩn danh.
