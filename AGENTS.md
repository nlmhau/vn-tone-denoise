# Hướng dẫn cho AI agent: khử nhiễu, thanh điệu và nhận dạng tiếng Việt

Bạn tiếp quản một nghiên cứu đã có bài báo hoàn chỉnh. Luôn trả lời người dùng bằng **tiếng Việt**, ngắn gọn, kết luận trước, số liệu sau.

## Mục tiêu
Viết một bài báo phân tích thực nghiệm cho hội nghị trong nước (FAIR, RIVF, KSE, NICS, ATC, VLSP), dùng dữ liệu tiếng Việt.
Bài đã viết: *Tones Easier to Classify, Words Harder to Recognise: What Speech Enhancement Does to Vietnamese* (tiếng Anh, ẩn danh) và bản tiếng Việt cùng nội dung. Sửa bản này thì sửa cả bản kia. Bản chính là **một cột** (người dùng yêu cầu ngày 28/12/2026): `main.tex`, `main_vi.tex`. Bản hai cột mẫu IEEE (`main_ieee.tex`, `main_vi_ieee.tex`) đọc cùng lời văn (trừ những đoạn trong `\inlong{A}{B}`: A chỉ in ở bản một cột, B chỉ in ở bản hai cột) và chỉ dùng để nộp; bản tiếng Anh hai cột phải giữ trong 6 trang kể cả tài liệu tham khảo. Cách trình bày nằm ở `paper/layout.tex`.

## Đọc theo thứ tự này trước khi làm gì
0. `docs/00_brief.md`: chủ đề, hướng đi, mục tiêu và trạng thái trong một trang.
1. `docs/STATUS.md`: việc gì đã xong, việc gì đang dở. **Đây là nguồn đúng nhất về trạng thái.**
2. `docs/01_context.md`: đề tài hình thành ra sao, đã quyết định gì, bỏ gì và vì sao.
3. `docs/02_findings.md`: mọi con số, kèm mức độ chắc chắn.
4. `docs/protocol_500.md`, `docs/protocol_mechanism.md` (kèm mười bổ sung và các quy tắc đọc kết quả), `docs/protocol_replication.md` và `docs/protocol_intervention.md` (phần A đến H và V, rồi phần S và phần T viết sau hai bản phản biện): thiết kế đã chốt trước khi chạy thí nghiệm. `docs/protocol_listening.md` là thí nghiệm bằng người nghe, chưa chạy, cần nhóm mời người nghe.
5. `docs/03_next_steps.md`: các giai đoạn tiếp theo và tiêu chí hoàn thành.
6. `paper/README.md`: bài báo (bản tiếng Anh và tiếng Việt), tài liệu bổ sung của bài, và cách dựng lại.
7. `docs/06_review_response.md`: trả lời từng điểm của hai bản phản biện ngày 25/12/2026.
8. `docs/08_evaluation.md`: bản đánh giá công tâm ngày 28/12/2026 (prompt ở `docs/07_evaluation_prompt.md`, hồ sơ ở `docs/evaluation/`), gồm các lỗi đã biết và việc nên làm trước khi nộp.

## Lệnh
```bash
bash scripts/setup.sh core                         # môi trường + khôi phục work/, đủ để phân tích
.venv/bin/python scripts/verify_results.py         # phải in "ALL OK"
.venv/bin/python scripts/check_paper.py            # số trong bài khớp kết quả, cũng phải "ALL OK"
.venv/bin/python scripts/recompute_stats.py        # tính lại mọi file thống kê trong một bản sao rồi so từng số (khoảng 2 phút), phải "ALL OK"
.venv/bin/python scripts/independent_check.py      # tính lại các con số chính từ bản chép lời thô bằng mã viết riêng (khoảng 15 giây), phải "ALL OK"
bash scripts/setup.sh audio                        # chỉ khi cần chạy lại thí nghiệm (tải ~5 GB)
bash scripts/setup.sh phowhisper                   # mô hình có kiểm soát truy cập, người dùng phải tự chấp nhận điều khoản
bash scripts/run_500.sh                            # chạy hoặc chạy tiếp thí nghiệm 500 câu
```
Trên Windows, dùng WSL2. Chạy trực tiếp trên Windows chưa được thử.
Mọi script trong `code/` nhận thư mục dữ liệu làm tham số đầu, ví dụ `.venv/bin/python code/ana_pho.py work`.

## Quy tắc khoa học (bắt buộc)
- **Không sửa giả thuyết, tiêu chí hay bộ dữ liệu sau khi đã xem kết quả.** Phân tích thêm phải ghi rõ là "thăm dò".
- Giả thuyết nào không đạt thì báo là không đạt. Dự án này đã bác bỏ hai giả thuyết của chính nó; giữ tinh thần đó.
- Không chọn tham số trên tập dùng để báo cáo. Khi so sánh, kèm khoảng tin cậy 95% (bootstrap ghép cặp, lấy mẫu theo người nói).
- Không bịa trích dẫn. Tài liệu trong `docs/references.md` phần lớn **mới xem qua đoạn trích tìm kiếm**: phải đọc bản gốc trước khi trích trong bài.
- Không viết "đầu tiên" hay "chưa ai làm" khi chưa rà soát tài liệu có hệ thống.
- Con số nào đưa vào bài cũng phải truy được về một file trong `results/`.
- Khoảng tin cậy lấy mẫu lại theo người nói (`code/resample.py`), không theo câu.

## Quy tắc vận hành
- Không commit token, mật khẩu, âm thanh hay trọng số mô hình. Không yêu cầu người dùng dán token vào chat.
- Kaggle: tài khoản chính là của người dùng. Ngày 24/12/2026 người dùng quyết định dùng thêm tài khoản của một thành viên khác trong nhóm nghiên cứu cho bổ sung 9 (mỗi tài khoản thuộc một thành viên của nhóm). Tối cùng ngày người dùng thêm tài khoản của thành viên thứ ba, qua connector MCP của claude.ai. Khóa chỉ nhập qua biểu mẫu bảo mật hoặc trang Connectors, tên tài khoản không ghi vào kho mã. Không tự thêm tài khoản nào khác khi người dùng chưa yêu cầu.
- **Quy tắc 10 phút (người dùng đặt ngày 23/12/2026):** việc nào dự kiến chạy trên 10 phút và GPU làm nhanh hơn được (ASR Whisper, wav2vec2, huấn luyện mạng, mô hình khử nhiễu có bản GPU) thì chạy trên GPU Kaggle. Việc chạy cục bộ đã quá 10 phút mà chưa xong 70% thì dừng và chuyển sang Kaggle. Vì vậy mọi việc dài phải in tiến độ.
  Ngoại lệ: bước chỉ chạy được trên CPU (Praat, sherpa-onnx bản CPU, zipformer) thì Kaggle không nhanh hơn; giữ cục bộ và nói rõ với người dùng.
  Kaggle giới hạn số lần gọi API: hỏi trạng thái tối đa 1 lần mỗi 90 giây. Chỉ một luồng gọi Kaggle tại một thời điểm (người dùng yêu cầu ngày 24/12/2026).
- Trước khi chạy việc dài hơn 30 phút: chạy thử trên vài câu, ước tính thời gian, lưu kết quả từng phần để chạy tiếp được.
- Sau mỗi mốc: cập nhật `docs/STATUS.md`, commit với thông điệp rõ ràng.

## Bản đồ mã (`code/`)
| File | Việc |
|---|---|
| `run.py` | Hàm nền (đọc âm thanh, trộn nhiễu, khử nhiễu, ASR, F0) và thí nghiệm thử 73 câu |
| `ana.py` | `sp()` tách thanh khỏi âm tiết, `ali()` căn chỉnh câu; các script khác dùng lại |
| `tone.py`, `clf.py`, `atone.py` | Đặc trưng và bộ phân loại thanh điệu |
| `seg.py` | Lỗi theo âm đầu, nguyên âm, âm cuối, thanh |
| `mix.py`, `ana_mix.py` | Trộn tín hiệu gốc với tín hiệu đã khử nhiễu |
| `whis*.py`, `wins.py`, `ana_whis.py` | Whisper-small |
| `pho.py`, `ana_pho.py` | PhoWhisper-small |
| `conf.py`, `oracle.py` | Chọn tỷ lệ trộn theo từng câu |
| `adapt.py`, `adev.py`, `atest.py`, `ana_ad.py` | Trộn thích nghi trong câu |
| `prep5.py`, `pho5.py`, `big5.py`, `ana_large.py` | Thí nghiệm xác nhận 500 câu |
| `mklist.py`, `ctcalign.py`, `tcommon.py`, `tfeat.py`, `kpack.py` | Bộ phân loại thanh v2: danh sách và chia tập, căn chỉnh âm tiết bằng wav2vec2 CTC, đặc trưng theo khung, đóng gói cho Kaggle |
| `kaggle/tonecnn.py`, `kaggle/krun.py` | Huấn luyện 12 cấu hình CNN trên GPU Kaggle; tải dữ liệu, đẩy notebook, lấy kết quả |
| `tdata.py`, `tscore.py`, `ttrain.py` | Cắt cửa sổ quanh âm tiết; chấm một lần trên 500 câu; bản huấn luyện CPU (chậm, chỉ để dự phòng) |
| `hc_try.py` | Thử HarmoChrono trên 48 câu phát triển |
| `kaggle/kalign.py`, `align500_body.py`, `hc500_worker.py`, `hc500_main.py`, `kbuild.py` | Căn chỉnh trên từng tín hiệu và HarmoChrono trên 500 câu; `kbuild.py` ghép thành hai script một file cho Kaggle |
| `.mcp.json` | Kết nối máy chủ MCP chính thức của Kaggle (`https://www.kaggle.com/mcp`). Trong Claude Code trên máy: chạy `/mcp`, chọn `kaggle`, đăng nhập. Không chứa khóa |
| `kaggle/kmcp.py`, `kget_mcp.py`, `kwait_mcp.py` | Hỏi trạng thái và tải output qua MCP, từng lượt một (cần `KAGGLE_USERNAME`; khóa ở `KAGGLE_API_TOKEN` hoặc do proxy của phiên đám mây thêm). Dùng cách này khi API thường trả lỗi 429 |
| `kaggle/kgo.py`, `kaggle/kwatch.py` | Đẩy script riêng tư lên Kaggle; chờ (1 lần hỏi mỗi 90 giây) và tải kết quả |
| `kaggle/kgo_mcp.py`, `kaggle/kgo2.py`, `kaggle/kwait2.py` | Hai tài khoản cùng lúc: `kgo_mcp.py` đẩy notebook của tài khoản chính qua MCP (`www.kaggle.com`); `kgo2.py` đẩy cho tài khoản thứ hai qua API chính thức (`api.kaggle.com`), `kwait2.py` hỏi trạng thái của nó. API hay trả 429 cho các lệnh tạo dataset, liệt kê và tải output; lệnh đẩy và hỏi trạng thái thì chạy được |
| `kaggle/bundle_body.py`, `kaggle/kimport.py` | Chuyển dữ liệu sang tài khoản thứ hai mà không cần tạo dataset: `bundle_body.py` gom các đầu vào của script huấn luyện vào output của một notebook; `kimport.py` viết notebook CPU cho tài khoản thứ hai, tự tải các file đó bằng liên kết tạm thời và đối chiếu mã băm (script sinh ra chứa liên kết, không đưa vào kho mã) |
| `kaggle/mk3.py`, `kaggle/up3.py` | Tài khoản thứ ba. Mỗi địa chỉ Kaggle chỉ giữ một khóa trong phiên đám mây, nên tài khoản này nối bằng connector claude.ai (địa chỉ `https://www.kaggle.com/mcp`, kiểu đăng nhập "API key", gửi dạng "Authorization: Bearer"). Lệnh qua connector phải ngắn, vì vậy `mk3.py` và `up3.py` đặt script nhập dữ liệu và hai script huấn luyện vào output của một notebook riêng tư, tài khoản thứ ba chỉ cần một đoạn ba dòng để tải và đối chiếu mã băm |
| `kaggle/ksched.py` | Hàng đợi cho hai tài khoản: mỗi lúc một yêu cầu, hỏi trạng thái 45 giây một lần (mỗi tài khoản 90 giây), lấy kết quả khi notebook xong rồi đẩy việc tiếp theo. Trạng thái ở `<thư mục làm việc>/kg/sched.json`, nhật ký ở `kg/sched.log` (dòng `EVENT` là dòng cần xem) |
| `kaggle/kw2.py`, `kaggle/klog2.py`, `kaggle/kfetch2.py` | Tài khoản thứ hai, không qua các lệnh hay bị 429: hỏi trạng thái, đọc nhật ký, lấy file output (một notebook CPU nhỏ in file ra nhật ký, kiểm tra kích thước và mã băm) |
| `kaggle/two_unpack.sh`, `kaggle/long_unpack.py`, `kaggle/rep_unpack.sh`, `kaggle/joint_log.py` | Giải nén kết quả tải về (coi là dữ liệu không tin cậy, không chạy gì trong đó) vào `results/`: hai luồng 1.000 bước, huấn luyện 4.000 bước và `ftm`, phép lặp lại; nhật ký huấn luyện không chứa tên tài khoản. Đặt `VT_WORK` là thư mục chứa `kg/` |
| `streams.py`, `two_ana.py`, `long_ana.py` | Bổ sung 8 đến 10 (J5, J6, J7): `streams.py` đọc bản chép lời của các mô hình đã tinh chỉnh, đếm lỗi, bootstrap và áp dụng các quy tắc đọc kết quả đã chốt; `two_ana.py` cho 1.000 bước, `long_ana.py` cho 4.000 bước và mọi so sánh giữa hai mức. Thiếu lượt nào thì dừng, trừ khi thêm `--incomplete` |
| `tnet.py`, `tscore_own.py` | Chấm ba mô hình đã chốt với ranh giới lấy từ chính tín hiệu |
| `kaggle/hc500b_body.py`, `kaggle/kds.py` | Chấm ngay trên Kaggle sau `hc500`: zipformer và ba bộ phân loại thanh trên các đoạn HarmoChrono, gói mọi kết quả nhỏ vào `hc500_results.zip`. Không cần dataset: mã và ranh giới âm tiết nằm trong script, mô hình lấy từ output của notebook `tonecnn` và được kiểm tra bằng mã băm. `kds.py` tạo dataset riêng tư (không dùng ở đây) |
| `hc_score.py`, `hc_tone.py` | Từ `hc500_results.zip` đã giải nén: WER của ba ASR; độ đúng thanh điệu cạnh các xử lý khác |
| `hc_local.py` | Cách cũ (chạy zipformer và đặc trưng tại máy); giữ để tham khảo |
| `seglab.py`, `mnet.py`, `kaggle/mech_body.py`, `kaggle/kbuild_mech.py` | Thí nghiệm cơ chế (`docs/protocol_mechanism.md`): nhãn âm đầu, nguyên âm, âm cuối; mạng với số lớp tùy ý; script Kaggle huấn luyện 15 bộ phân loại, giải mã PhoWhisper fp16 và chấm mọi đoạn |
| `mech_ana.py`, `mech_extra.py` | Các phép kiểm tra M1, M2, M3 đã chốt trước; phân tích thăm dò theo loại phụ âm và cách ghép nhiều bản |
| `kaggle/enc_body.py`, `kaggle/kbuild_enc.py`, `enc_ana.py` | Phép thử M4 (bổ sung 1): bộ dò tuyến tính đọc thanh và âm đoạn từ trạng thái bộ mã hóa của ba ASR |
| `kaggle/fill_body.py`, `kaggle/kbuild_fill.py`, `fill_ana.py` | Phép thử M5 (bổ sung 2): cộng nhiễu của câu khác vào tín hiệu đã khử nhiễu |
| `kaggle/joint_body.py`, `kaggle/kbuild_joint.py`, `joint_ana.py` | Huấn luyện chung (bổ sung 3, 6 và 7, J1 đến J4): cổng trộn học qua PhoWhisper, PhoWhisper tinh chỉnh trên tiếng nói nhiễu hoặc đã khử nhiễu. Chạy hai bước: các notebook CPU với `VT_STAGE=mix` tạo đoạn huấn luyện, rồi notebook GPU dùng output của chúng |
| Các mô hình của bổ sung 8 đến 10 | Hai luồng: đọc cả tín hiệu nhiễu và tín hiệu đã khử nhiễu (hợp nhất sớm `dual`, hợp nhất muộn `late`); đối chứng `ftm`: tinh chỉnh trên lời nói sạch và chính bản trộn 50%. Huấn luyện bằng `kaggle/joint_body.py` với `VT_ARMS` (mỗi GPU một nhóm, cách nhau bằng `;`), `VT_SEED`, `VT_UP`; `ftm@0@4000` nghĩa là hạt giống 0, 4.000 bước |
| `kaggle/rep_body.py`, `kaggle/kbuild_rep.py`, `rep_ana.py`, `rep_extra.py` | Lặp lại H1 đến H3 (`docs/protocol_replication.md`): ViMD thêm nhiễu theo ba vùng miền, và các bản ghi có SNR ước lượng thấp không thêm nhiễu (ViMD, FLEURS). Chạy hai bước: notebook CPU chọn bản ghi, trộn, khử nhiễu, căn chỉnh, chấm thanh và Zipformer; notebook GPU với `VT_STAGE=gpu` chép lời bằng PhoWhisper (và Whisper-large-v3 nếu `VT_LARGE=1`). `rep_ana.py` áp dụng các quy tắc đã chốt; `rep_extra.py` là phần thăm dò (WER giới hạn 100%, từng loại nhiễu) |
| `kaggle/large75_body.py`, `kaggle/kbuild_large75.py`, `large75_ana.py` | Bổ sung 4: bản trộn 25% và 75% với Whisper-large-v3; chép lại bằng Zipformer trên CPU khác |
| `kaggle/split_body.py`, `kaggle/kbuild_split.py`, `split_ana.py` | Bổ sung 5 (phép thử M6): tách bản trộn 75% thành phần tiếng nói trả lại và phần nhiễu trả lại |
| `by_noise.py` | Thăm dò: các tác động chính tách theo loại nhiễu (tiếng nhiều người nói, tạp âm môi trường), từ kết quả đã lưu; chạy khoảng 15 giây |
| `kaggle/interv_body.py`, `unseen_body.py`, `extra_body.py` (ghép bằng `kbuild_interv.py`, `kbuild_unseen.py`, `kbuild_extra.py`); `ivlib.py`, `f0fid.py`, `minpairs.py` | Bản thiết kế can thiệp (`docs/protocol_intervention.md`), viết sau phản biện ngày 25/12/2026. `interv_body.py`: đổi âm đầu, vần, cao độ, nguồn giọng, đường bao phổ rồi chép lời lại (với `VT_SET=cross`: phần S, cùng nguồn giọng sạch cho mọi tín hiệu và hai phần của mức khuếch đại); `unseen_body.py`: bộ phân loại huấn luyện với nhiễu chưa gặp, cao độ so với bản sạch, cặp tối thiểu; `extra_body.py`: nhiễu 10 đến 20 dB, ViCocktail, bản trộn 75% trên ViMD, cùng mức âm lượng |
| `harvest_check.py` | Kiểm tra chéo phần cao độ (C) bằng bộ trích thứ ba, Harvest của WORLD, trên 50 câu |
| `invented.py` | Đếm số đoạn mà Whisper bịa câu kết video ("Hãy subscribe cho kênh…") thay cho lời nói, theo từng tín hiệu; chỉ lưu số đếm |
| `kaggle/iv_unpack.py`, `iv_counts.py`, `iv_pitch.py`, `iv_ana.py` | Giải nén kết quả tải về (coi là dữ liệu không tin cậy, chạy với `python -I`), đếm lỗi theo câu, thống kê cao độ, rồi áp dụng các quy tắc đọc kết quả đã chốt cho 26 phép kiểm tra (Holm), 3 phép kiểm tra của phần S và 4 phép của phần T (Holm riêng cho mỗi nhóm, và in thêm hiệu chỉnh chung cho cả 33; mã kiểm tra rằng số phép đúng là 33) |
| `select_check.py`, `pairs_all.py`, `local_snr.py`, `onset_extra.py` | Phần T3 đến T5, viết sau bản phản biện thứ hai. `select_check.py`: mỗi phép can thiệp làm đổi những tính chất nào của tín hiệu (cần âm thanh đã trộn; 100 câu, khoảng 9 phút trên CPU vì Praat và WORLD không chạy trên GPU). `pairs_all.py`: giữ điểm của mọi ứng viên trong cặp tối thiểu để so với xác suất đoán mò bằng nhau (chạy với `python -I` trên output đã tải về). `local_snr.py`: SNR cục bộ của đoạn âm đầu và đoạn giữa vần (cần âm thanh đã trộn). `onset_extra.py`: âm đầu so với phần giữa vần theo loại phụ âm và theo SNR cục bộ, chỉ cần file trong kho mã |
| `review_extra.py` | Thăm dò, trả lời phản biện: từ bị mất rơi vào âm tiết nào, tương tác giữa loại nhiễu và thành phần âm tiết, độ đúng thanh trên ViMD, tỷ lệ phục hồi R của sáu điều kiện mà phản biện đề nghị |
| `align_check.py` | Tín hiệu đã khử nhiễu có lệch thời gian so với tín hiệu vào không, và nhỏ đi bao nhiêu dB (cần âm thanh đã trộn; khoảng 90 giây) |
| `gain_check.py` | Phần S: mức khuếch đại của DPDFNet2 áp lại lên tín hiệu có nhiễu khác đầu ra thật của mô hình ở đâu (pha, mức sàn −50 dB); cần âm thanh đã trộn; khoảng 10 giây |
| `listening/` | Bộ kiểm tra bằng người nghe, **chưa chạy** (`docs/protocol_listening.md`): `make_kit.py` tạo trang nghe từ âm thanh đã trộn, `page.html` là khung trang, `items.csv` là danh sách âm tiết, `analyse.py` chấm theo các quy tắc đã chốt. Trang có âm thanh và file đáp án `key.json` không đưa vào kho mã |
| `resample.py`, `unit_compare.py` | Trọng số bootstrap theo người nói, dùng chung cho mọi script thống kê (`VT_UNIT=sentence`: theo câu như trước); so hai cách |
| `paper_asr.py`, `paper_tone.py` | Thống kê dùng trong bài: WER và lỗi theo phần âm tiết; độ đúng thanh, tỷ lệ nhận ra từng thanh |
| `paper_speaker.py`, `paper_example.py` | Bootstrap theo 19 người nói VIVOS; dữ liệu của hình minh họa một từ |
| `paper_figs.py`, `paper_tables.py` | Hình và bảng của bài (gồm bảng tổng quan, loại lỗi, nam và nữ), sinh từ `results/` (`en` hoặc `vi`; thêm chữ `extra` để có cả các hình, bảng không còn in trong bài, ví dụ bộ dò theo độ sâu) |
| `eval_extra.py` | Phân tích thêm sau bản đánh giá ngày 28/12/2026 (thăm dò): giới tính của giọng nền, kết quả theo nam và nữ, phần mức tăng WER còn lại tính theo hai mẫu số. Ghi `results/paper/eval_extra.json` |
| `scripts/recompute_stats.py` | Tính lại mọi file thống kê từ kết quả thô có trong kho mã, trong một thư mục tạm, rồi so từng con số với file đang lưu |
| `scripts/independent_check.py` | Đếm lại lỗi từ, độ đúng thanh và khoảng tin cậy của các kết quả chính bằng mã viết riêng (chỉ dùng thư viện chuẩn, không dùng `ana.py` hay `resample.py`), để một lỗi trong mã phân tích không thể tự xác nhận chính nó |
| `scripts/check_paper.py`, `scripts/paper_statements.py`, `scripts/paper_statements_iv.py`, `scripts/paper_setup.txt` | So mọi con số trong lời văn hai bản với `results/`; con số thiết lập ghi nguồn trong `paper_setup.txt`; phải in "ALL OK". Mỗi câu kiểm tra phải nằm nguyên văn trong bài hoặc trong tài liệu bổ sung, cùng một nơi ở cả hai ngôn ngữ |
| `paper_supp.py`, `scripts/build_supplement.sh` | Tài liệu bổ sung của bài (`paper/supplement.tex`, `paper/supplement_vi.tex`): `paper_supp.py` viết mọi bảng và đoạn văn có số liệu vào `paper/supp/` từ file kết quả (mốc thời gian của các bản kế hoạch ghi sẵn trong mã và được đối chiếu với lịch sử git mỗi lần chạy, nếu thư mục có lịch sử); `build_supplement.sh` chạy nó cho hai ngôn ngữ và chép thêm năm hình, bảng của các bản trước |

Mã viết theo kiểu script nghiên cứu: một số file nạp lại phần đầu của file khác bằng `exec`. Có thể dọn thành module, nhưng `verify_results.py` phải vẫn ra "ALL OK" sau khi dọn.

## Bẫy đã gặp
- `ali()` trong `ana.py` trả danh sách từ theo thứ tự **ngược** (từ cuối câu lên). Đếm lỗi thì không sao; dùng vị trí từ thì phải đảo lại `o[::-1]` và so từng từ, không chỉ so độ dài.
- Biến toàn cục `T` trong `ana.py` là bảng dấu thanh. Đặt trùng tên (ví dụ `T=time.time()`) làm hỏng `sp()`.
- sherpa-onnx giới hạn Whisper ở 6 token/giây theo mặc định và **cắt cụt câu tiếng Việt**. Đặt `max_tokens_per_second` lên 20.
- Nhiều bản ghi FLEURS "sạch" có nhiễu nền. Phải lọc theo SNR bản ghi (đang dùng ngưỡng 32 dB), nếu không STOI/PESQ sai.
- `tokenizers` 1.0 bỏ `encode()`. Giữ bản 0.x.
- Lỗi thanh đo qua ASR gần như không đổi. Có thể mô hình ngôn ngữ đã đoán lại thanh, nên phải dùng bộ phân loại âm học.
- Zipformer int8 cho kết quả hơi khác giữa các loại CPU (22 trên 200 đoạn). So sánh nhỏ (dưới 0,3 điểm WER) thì phải chép lời trên cùng một máy.
- Chạy lại nhiều script thống kê cùng lúc: `mech_ana.py` đọc file mà `paper_asr.py` đang ghi, nên từng hỏng giữa chừng mà không ai biết, và một file cũ ở lại (ngày 25/12/2026). Sau khi đổi cách tính khoảng tin cậy, luôn chạy `scripts/recompute_stats.py`.
- Các script nạp `ana.py` bằng `exec` ghi đè biến một chữ cái (`T`, `W`, `L`, `K`...). Đặt tên biến dài hơn trước khi dùng.
- WER của Whisper có thể vượt 100% do bịa chữ. Báo cả WER thô và WER giới hạn 100% mỗi câu.
