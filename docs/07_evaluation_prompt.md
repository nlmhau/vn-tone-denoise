# Prompt đánh giá công tâm bài nghiên cứu

Yêu cầu gốc của người dùng (28/12/2026): viết prompt để đánh giá công tâm bài nghiên cứu này, rồi áp dụng prompt đó và làm cho đến khi xong; phải trình bày công tâm nhất.

Bản dưới đây là bản được áp dụng. Nó được commit vào kho mã **trước khi bắt đầu đánh giá**, để tiêu chí và thang điểm không sửa được sau khi đã thấy kết quả. Kết quả nằm ở `docs/08_evaluation.md`.

## 1. Mục tiêu
Đánh giá bài báo *Thanh dễ phân loại hơn, từ khó nhận dạng hơn: tác động của khử nhiễu lên tiếng nói tiếng Việt* (bản ngày 28/12/2026) và trả lời bốn câu hỏi:

1. Các kết luận của bài có đứng vững trên bằng chứng của chính nó không?
2. Bài có gì mới, và có giá trị đến đâu so với những gì đã được công bố?
3. Bài đạt mức nào so với (a) hội nghị trong nước có phản biện (FAIR, RIVF, KSE, NICS, ATC, MAPR, VLSP) và (b) hội nghị quốc tế hàng đầu về tiếng nói (Interspeech, ICASSP)? Mức (b) chỉ nêu để tham chiếu.
4. Cần sửa gì trước khi nộp, xếp theo mức quan trọng?

## 2. Nguyên tắc công tâm (bắt buộc với mọi vai)
1. **Người đánh giá không phải người viết.** Mỗi vai làm việc độc lập và không xem nhận xét của vai khác. Các vai phản biện (nhóm A) chỉ đọc bài và tài liệu bổ sung, như một phản biện hội nghị: không mở `docs/`, `results/`, `code/`, `scripts/`, `kaggle/` hay lịch sử git. Không vai nào đọc `docs/06_review_response.md` và `docs/00_brief.md`, để không bị lời giải thích của người viết dẫn dắt. Các vai kiểm toán (nhóm B) coi mọi ghi chú khác trong `docs/` là lời của người viết cần kiểm, không phải bằng chứng.
2. **Bằng chứng trước, kết luận sau.** Mỗi nhận xét, khen hay chê, phải kèm chỗ dẫn kiểm tra được (mục, bảng, hình, trang của bài; file và dòng trong kho mã; hoặc địa chỉ nguồn bên ngoài) và mức chắc chắn (cao, vừa, thấp). Nhận xét không có chỗ dẫn thì không được tính.
3. **Đối xứng.** Lời khen bị kiểm chứng nghiêm như lời chê. Không tìm lỗi cho đủ số, không khen cho đủ lễ. Điều đã kiểm mà không thấy vấn đề thì ghi "đã kiểm, không thấy vấn đề".
4. **Phân loại rõ.** Mỗi điểm yếu thuộc một trong năm loại: (a) lỗi làm hỏng một kết luận; (b) hạn chế mà bài chưa nêu; (c) hạn chế mà bài đã tự nêu (vẫn làm giảm giá trị, nhưng không phải che giấu); (d) trình bày; (e) liêm chính học thuật. Mức nặng: *nghiêm trọng* (làm đổi một kết luận chính, hoặc là vấn đề liêm chính), *lớn* (làm đổi một kết luận phụ, hoặc cần thêm thí nghiệm hay phân tích), *nhỏ*, *trình bày*.
5. **Chấm theo mô tả mức điểm, không theo cảm tình.** Dùng thang ở mục 4; điểm nào cũng kèm một câu lý do. Không cộng điểm vì bài "có cố gắng" hay vì dài. Không trừ điểm chỉ vì bài được viết với trợ giúp của AI; việc khai báo dùng AI được xét riêng ở tiêu chí liêm chính.
6. **Không đoán quá khả năng.** Không đưa "xác suất được nhận" như một con số chính xác. Chỉ đưa mức khuyến nghị, và nói rõ điều gì có thể làm nó đổi.
7. **Mọi phát hiện đều qua phản bác.** Ở giai đoạn 2, một người kiểm chứng độc lập cố bác từng phát hiện, cả điểm mạnh lẫn điểm yếu, bằng bài, tài liệu bổ sung, kho mã và nguồn bên ngoài. Chỉ phát hiện đứng vững mới vào phần chính của báo cáo. Phát hiện bị bác vẫn được liệt kê, kèm lý do.
8. **Chỉ đọc và tính lại.** Không sửa bài, không sửa kho mã, không chạy thí nghiệm mới, không gọi Kaggle. File tạm chỉ ghi vào thư mục tạm được giao.
9. **Riêng tư.** Khi tra cứu bên ngoài, không đưa tên bài, tên kho mã, tên người hay câu văn của bài vào truy vấn. Chỉ dùng tên và mã số của tài liệu được trích, hoặc từ khóa chung về chủ đề.
10. **Công khai giới hạn của chính bản đánh giá.** Bài này được viết với trợ giúp lớn của một hệ AI, và bản đánh giá cũng do các phiên AI cùng họ thực hiện. Tách vai, giấu thông tin và phản bác làm giảm thiên lệch nhưng không loại hết. Bản đánh giá không thay được phản biện của chuyên gia là người. Báo cáo cuối phải ghi rõ điều này.

## 3. Tài liệu được đánh giá
| Tài liệu | Ai được đọc |
|---|---|
| `paper/main.pdf` (tiếng Anh, 11 trang), `paper/main_vi.pdf` (tiếng Việt, 12 trang), `paper/supplement.pdf`, `paper/supplement_vi.pdf`, mã nguồn LaTeX của chúng, `paper/tables/`, `paper/figs/`, `paper/supp/`, `paper/refs.bib` | Mọi vai |
| `docs/protocol_*.md` (các bản kế hoạch), `results/`, `code/`, `scripts/`, `kaggle/`, lịch sử git, `NOTICE.md` | Chỉ nhóm B |
| Tài liệu được trích và các công trình liên quan (tra cứu bên ngoài) | Chỉ các vai B4, B5, B6 |
| `docs/06_review_response.md`, `docs/00_brief.md` | Không vai nào ở giai đoạn 1 đến 3 |

## 4. Tiêu chí và thang điểm
Bảy tiêu chí, mỗi tiêu chí chấm từ 1 đến 10:

| Tiêu chí | Câu hỏi |
|---|---|
| Tính mới | Bài cho biết điều gì mà tài liệu đã công bố chưa cho biết? |
| Độ vững của phương pháp | Thiết kế, đối chứng và thống kê có đúng và đủ không? |
| Bằng chứng so với kết luận | Từng kết luận có được số liệu đỡ không? Có câu nào nói rộng hơn bằng chứng không? |
| Ý nghĩa | Kết quả có ích đến đâu cho khoa học và cho người làm hệ thống? Có vượt ra ngoài bộ dữ liệu và các mô hình đã thử không? |
| Tái lập và minh bạch | Người khác có làm lại và kiểm lại được không? Kế hoạch chốt trước có đáng tin không? Kết quả không đạt có được báo không? |
| Trình bày | Bài có rõ, đúng, dễ theo dõi không? Hình và bảng thế nào? Hai bản ngôn ngữ có khớp nhau không? |
| Liêm chính học thuật | Trích dẫn có thật và có đúng nội dung không? Giấy phép dữ liệu? Khai báo dùng AI? Có chọn lọc kết quả không? |

Mốc điểm, dùng chung cho từng tiêu chí và cho điểm tổng:

| Điểm | Nghĩa |
|---|---|
| 1–2 | Sai nghiêm trọng hoặc không có giá trị |
| 3–4 | Dưới mức hội nghị trong nước có phản biện |
| 5 | Sát ngưỡng hội nghị trong nước |
| 6 | Đạt mức hội nghị trong nước, không nổi bật |
| 7 | Tốt ở hội nghị trong nước |
| 8 | Thuộc nhóm đầu ở hội nghị trong nước; sát ngưỡng hội nghị quốc tế hàng đầu |
| 9 | Đạt mức hội nghị quốc tế hàng đầu |
| 10 | Nổi bật ở hội nghị quốc tế hàng đầu |

Khuyến nghị gồm hai dòng, một cho hội nghị trong nước và một dòng tham chiếu cho hội nghị quốc tế hàng đầu, theo sáu mức: từ chối, từ chối nhẹ, sát ngưỡng, nhận nhẹ, nhận, nhận mạnh. Kèm mức tự tin của người chấm (1 đến 5).

## 5. Các vai ở giai đoạn 1
**Nhóm A: sáu phản biện chỉ đọc bài và tài liệu bổ sung.**

| Vai | Góc nhìn | Việc phải làm |
|---|---|---|
| A1 | Chuyên gia xử lý tiếng nói (khử nhiễu, nhận dạng) | Thiết kế thí nghiệm, lựa chọn mô hình và dữ liệu, cách đo, mức tổng quát của kết quả, ý nghĩa thực tế |
| A2 | Chuyên gia ngữ âm học và thanh điệu tiếng Việt | Bộ phân loại thanh có đo đúng "thanh điệu" không; cấu trúc âm tiết, phương ngữ, chất giọng; các phép thay cao độ, nguồn giọng, đường bao phổ có nghĩa ngữ âm gì |
| A3 | Chuyên gia thống kê và thiết kế thí nghiệm | Đơn vị lấy mẫu, khoảng tin cậy, hiệu chỉnh nhiều phép thử, tỷ lệ đóng góp, phép kiểm tra không thua kém, ranh giới giữa "đã chốt trước" và "thăm dò", ngôn ngữ nhân quả |
| A4 | Người phản đối | Tìm những lý do mạnh nhất để từ chối: giải thích thay thế, yếu tố gây nhiễu, câu nói quá, điều bài không cho thấy |
| A5 | Người ủng hộ | Tìm những lý do mạnh nhất để nhận: đóng góp thật, chỗ làm tốt hơn thông lệ. Yêu cầu về bằng chứng giống hệt A4 |
| A6 | Người đọc bản tiếng Việt | Câu chữ, thuật ngữ, độ dễ hiểu với người đọc trong nước; hình và bảng; độ khớp với bản tiếng Anh về số liệu và kết luận |

A4 và A5 vẫn chấm điểm theo đánh giá thật của mình, không chấm theo vai.

**Nhóm B: sáu kiểm toán, được đọc kho mã.**

| Vai | Việc phải làm |
|---|---|
| B1. Số liệu và tái lập | Chạy bốn lệnh kiểm tra của kho mã, lần lượt từng lệnh (chỉ vai này chạy) và ghi kết quả. Sau đó **tự viết mã riêng**, không dùng các script kiểm tra có sẵn, để tính lại ít nhất 20 con số của bài từ kết quả thô, trong đó có các con số chính của phần tóm tắt. So các bảng trong bài với file kết quả |
| B2. Kế hoạch chốt trước và báo cáo chọn lọc | Dùng lịch sử git để xem: kế hoạch có trước kết quả không; kế hoạch có bị sửa sau khi có kết quả không, và sửa gì; nhãn "đã chốt trước" và "thăm dò" trong bài có đúng với bản kế hoạch không; kết quả không đạt có được báo không; có phân tích nào đã chạy mà bài và tài liệu bổ sung không nhắc tới không; tập kiểm tra có bị dùng để chọn tham số không |
| B3. Mã và phương pháp | Mã có làm đúng điều bài mô tả không: trộn nhiễu, căn chỉnh, bộ phân loại thanh và việc tách tập huấn luyện với tập kiểm tra, cách tính WER, bootstrap, hiệu chỉnh Holm, các phép can thiệp. Tìm lỗi có thể làm đổi kết luận |
| B4, B5. Trích dẫn (mỗi vai một nửa danh mục) | Với từng tài liệu: có thật không; tác giả, tên bài, nơi đăng, năm có đúng không; bài có dùng nó đúng với nội dung của nó không. Ghi rõ mức kiểm: đã mở nguồn, chỉ thấy qua đoạn trích tìm kiếm, không tìm thấy, hay không truy cập được |
| B6. Tính mới và tài liệu liên quan | Tìm các công trình đã công bố về khử nhiễu, thanh điệu và nhận dạng ở ngôn ngữ có thanh điệu; công trình nào bài nên trích mà chưa trích; đã có công trình nào cho thấy kết quả chính của bài chưa; câu "theo hiểu biết của chúng tôi" trong bài có công bằng không |

## 6. Quy trình
1. **Giai đoạn 1: đánh giá độc lập.** Mười hai vai làm việc song song, không biết kết quả của nhau.
2. **Giai đoạn 2: kiểm chứng đối nghịch.** Gộp các phát hiện trùng nhau và chia theo chủ đề. Mỗi nhóm chủ đề giao cho một người kiểm chứng độc lập, có nhiệm vụ cố bác từng phát hiện. Phán quyết cho mỗi phát hiện: *đứng vững*, *đứng vững một phần* (kèm câu đã sửa cho đúng), *bị bác*, hoặc *không kiểm được*. Thêm một người rà soát trả lời câu hỏi "bản đánh giá còn chưa kiểm điều gì"; điều tìm ra được kiểm tiếp nếu làm được.
3. **Giai đoạn 3: chấm điểm.** Ba chủ tọa độc lập đọc bài cùng danh sách phát hiện đã kiểm chứng rồi chấm bảy tiêu chí và điểm tổng: một người theo chuẩn hội nghị trong nước, một người theo chuẩn hội nghị quốc tế về tiếng nói, một người chuyên về liêm chính nghiên cứu. Điểm báo cáo là trung vị, kèm điểm thấp nhất và cao nhất. Bất đồng được ghi lại, không san bằng.
4. **Giai đoạn 4: viết và soát báo cáo.** Viết báo cáo cuối. Hai người đọc soát độc lập đối chiếu từng câu của báo cáo với danh sách phát hiện đã kiểm chứng (không nói quá, không nói thiếu, số đúng) và xét sự cân bằng giữa khen và chê.

## 7. Đầu ra
**Mỗi vai ở giai đoạn 1** nộp: tóm tắt bài bằng lời của mình (để lộ chỗ hiểu sai nếu có); danh sách phát hiện, mỗi phát hiện gồm loại, mức nặng, nội dung, chỗ dẫn, mức chắc chắn và đề xuất sửa; danh sách "đã kiểm, không thấy vấn đề"; điểm cho các tiêu chí (vai kiểm toán chỉ chấm tiêu chí thuộc phần mình); khuyến nghị; mức tự tin; và những phần của vai mà mình chưa làm được.

Kết quả trung gian viết bằng tiếng Anh cho chính xác thuật ngữ, trích nguyên văn theo ngôn ngữ gốc. Phần hậu cần (đường dẫn, thư mục tạm, khuôn dạng dữ liệu) được giao kèm khi chạy và không đổi tiêu chí nào ở đây.

**Báo cáo cuối** (`docs/08_evaluation.md`), bằng tiếng Việt, lời lẽ thường:
1. Kết luận trong vài câu.
2. Bảng điểm: trung vị và khoảng, kèm lý do.
3. Điểm mạnh đã kiểm chứng.
4. Điểm yếu đã kiểm chứng, xếp theo mức nặng, ghi rõ loại.
5. Những điều đã kiểm mà không thấy vấn đề.
6. Phát hiện bị bác, kèm lý do.
7. Điều chưa kiểm được.
8. Việc nên làm trước khi nộp, theo thứ tự.
9. So với hai bản phản biện trước (7,1 và 8,1 trên 10): điểm nào trùng, điểm nào khác, vì sao.
10. Giới hạn của bản đánh giá này.

## 8. Điều kiện dừng
Dừng khi cả bốn giai đoạn đã xong và báo cáo cuối đã qua lượt đọc soát. Nếu một vai không hoàn thành (hết thời gian, không truy cập được nguồn), báo cáo ghi rõ phần đó chưa làm. Việc sửa bài theo kết quả đánh giá không thuộc prompt này: đó là quyết định của tác giả.
