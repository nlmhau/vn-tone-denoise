# Khử nhiễu, thanh điệu và nhận dạng tiếng Việt

Khử nhiễu bằng học sâu làm **thanh điệu** tiếng Việt dễ phân loại hơn, nhưng lại làm **nhận dạng từ (ASR)** kém đi, trên cùng một tín hiệu. Repo này chứa bài báo, mã, kết quả và toàn bộ ngữ cảnh của nghiên cứu, để người hoặc AI agent khác kiểm tra và làm tiếp được.

- **Bài báo:** [bản tiếng Việt](paper/main_vi.pdf) và [bản tiếng Anh](paper/main.pdf), một cột, ẩn danh; cùng nội dung ở mẫu IEEE hai cột để nộp hội nghị: [tiếng Anh, 6 trang](paper/main_ieee.pdf), [tiếng Việt](paper/main_vi_ieee.pdf); tài liệu bổ sung [tiếng Anh](paper/supplement.pdf) và [tiếng Việt](paper/supplement_vi.pdf).
- **Đọc trước:** [tóm tắt một trang](docs/00_brief.md), rồi [trạng thái](docs/STATUS.md).

## Bắt đầu
```bash
bash scripts/setup.sh core
.venv/bin/python scripts/verify_results.py   # tính lại các con số chính, phải in "ALL OK"
.venv/bin/python scripts/check_paper.py      # mọi con số trong bài khớp kết quả, phải in "ALL OK"
.venv/bin/python scripts/recompute_stats.py  # tính lại mọi file thống kê từ kết quả thô rồi so (khoảng 2 phút), phải in "ALL OK"
.venv/bin/python scripts/independent_check.py  # tính lại các con số chính bằng mã viết riêng, không dùng chung với phần phân tích (khoảng 15 giây), phải in "ALL OK"
```
Cần Linux, macOS hoặc WSL2, Python 3.13 (hoặc `uv`).

**Dùng với Claude Code hoặc Antigravity:** mở thư mục này rồi dán prompt đầu tiên trong [PROMPT.md](PROMPT.md).

## Nội dung
| Đường dẫn | Nội dung |
|---|---|
| [paper/](paper/README.md) | Bài báo, hình, bảng và cách dựng lại |
| [AGENTS.md](AGENTS.md) | Quy tắc, lệnh, bản đồ mã, bẫy đã gặp (`CLAUDE.md` trỏ tới file này) |
| [docs/01_context.md](docs/01_context.md) | Quá trình và các quyết định |
| [docs/02_findings.md](docs/02_findings.md) | Kết quả và mức độ chắc chắn |
| [docs/protocol_500.md](docs/protocol_500.md), [docs/protocol_mechanism.md](docs/protocol_mechanism.md), [docs/protocol_replication.md](docs/protocol_replication.md), [docs/protocol_intervention.md](docs/protocol_intervention.md) | Thiết kế chốt trước khi có kết quả: 500 câu, cơ chế và huấn luyện, lặp lại trên ViMD, can thiệp vào từng tính chất của tín hiệu |
| [docs/protocol_listening.md](docs/protocol_listening.md), [listening/](listening/) | Thí nghiệm bằng người nghe: đã thiết kế và làm sẵn công cụ, chưa chạy |
| [docs/06_review_response.md](docs/06_review_response.md) | Trả lời từng điểm của hai bản phản biện ngày 25/12/2026 |
| [docs/07_evaluation_prompt.md](docs/07_evaluation_prompt.md) | Prompt đánh giá công tâm bài báo, lưu trước khi đánh giá |
| [docs/08_evaluation.md](docs/08_evaluation.md) | Kết quả đánh giá ngày 28/12/2026; hồ sơ kèm theo ở `docs/evaluation/` |
| [docs/references.md](docs/references.md) | Tài liệu tham khảo: cái nào đã đọc bản gốc, cái nào mới đọc tóm tắt |
| [docs/03_next_steps.md](docs/03_next_steps.md) | Việc tiếp theo |
| `results/`, `features/` | Bản nhận dạng thô, thống kê, đặc trưng thanh điệu |
| `code/`, `scripts/`, `kaggle/` | Mã nguồn |

Giấy phép dữ liệu: [NOTICE.md](NOTICE.md).
