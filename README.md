# Khử nhiễu, thanh điệu và nhận dạng tiếng Việt

Khử nhiễu bằng học sâu giúp nhận ra **thanh điệu** tiếng Việt tốt hơn, nhưng lại làm **nhận dạng từ (ASR)** kém đi. Repo này chứa mã, kết quả và toàn bộ ngữ cảnh của nghiên cứu, để người hoặc AI agent khác làm tiếp được.

> Trạng thái: kết quả chính đã xác nhận trên 500 câu mới, và đã kiểm tra lại bằng bộ phân loại thanh điệu mới (giọng sạch 81–84%). Bắt đầu từ [docs/00_brief.md](docs/00_brief.md); trạng thái: [docs/STATUS.md](docs/STATUS.md).

## Bắt đầu
```bash
bash scripts/setup.sh core
.venv/bin/python scripts/verify_results.py   # phải in "ALL OK"
```
Cần Linux, macOS hoặc WSL2, Python 3.13 (hoặc `uv`).

**Dùng với Claude Code hoặc Antigravity:** mở thư mục này rồi dán prompt đầu tiên trong [PROMPT.md](PROMPT.md).

## Nội dung
| Đường dẫn | Nội dung |
|---|---|
| [AGENTS.md](AGENTS.md) | Quy tắc, lệnh, bản đồ mã, bẫy đã gặp (`CLAUDE.md` trỏ tới file này) |
| [docs/01_context.md](docs/01_context.md) | Quá trình và các quyết định |
| [docs/02_findings.md](docs/02_findings.md) | Kết quả và mức độ chắc chắn |
| [docs/protocol_500.md](docs/protocol_500.md) | Thiết kế chốt trước của thí nghiệm 500 câu |
| [docs/03_next_steps.md](docs/03_next_steps.md) | Việc tiếp theo |
| `results/`, `features/` | Bản nhận dạng thô, nhật ký phân tích, đặc trưng thanh điệu |
| `code/`, `scripts/`, `kaggle/` | Mã nguồn |

Giấy phép dữ liệu: [NOTICE.md](NOTICE.md).
