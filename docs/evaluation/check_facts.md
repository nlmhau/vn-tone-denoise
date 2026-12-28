# Fact check of docs/08_evaluation.md (sections 1 to 8 and 10)

Compared with `docs/evaluation/findings.md`, `verified.json`, the four ballots, the stage-1 file `s1/all.json`, the 11 stage-2 reports, the paper PDFs and `results/`. Section 9 was not checked (it needs `docs/06`, which this role may not open). Line numbers are those of the report as read on 28 Dec 2026.
Result: 36 problems: 10 heavy, 15 medium, 11 light. No score, median, range or count is wrong. One further error lies in `findings.md` itself (section B).

Weights: **heavy** = a reader would believe something the evidence does not say, or a fact that bears on the verdict is left out; **medium** = scope, quotation or attribution wrong; **light** = precision.

## A. Problems

### Heavy

**H1. Line 82 (N5), range for natural noise lacks its scope and is false as written.**
- Report: "Trên ba bộ ghi âm có nhiễu tự nhiên, WER chỉ đổi từ −0,1 đến +0,8 điểm"
- Wrong: the range holds for DPDFNet2 and the two Vietnamese recognisers only (W05). In the paper's Table 3 GTCRN raises the WER of PhoWhisper by 1.7 (ViMD) and 1.6 points (ViCocktail), and with DPDFNet2 the WER of Whisper-large-v3 rises by 5.3 points on ViCocktail (Sec. 4.6, capped).
- Correct: "Trên ba bộ ghi âm có nhiễu tự nhiên, DPDFNet2 chỉ làm WER của hai hệ nhận dạng tiếng Việt đổi từ −0,1 đến +0,8 điểm, và bản trộn 50% giúp rõ ở một trên sáu trường hợp. Với GTCRN mức tăng lên tới 1,7 điểm (PhoWhisper). Với Whisper-large-v3 trên ViCocktail, WER tăng 5,3 điểm, phần lớn vì mô hình bịa câu."

**H2. Line 78 (N4), the size trend is true only when both noises are pooled.**
- Report: "Trong chính số liệu của bài, mô hình càng lớn thì tác hại càng nhỏ, và bài không bàn đến xu hướng này."
- Wrong: W04 says "the *pooled* rise in WER falls with model size". In environmental noise the order turns round: DPDFNet2 (2.5 M) has a lower WER than HarmoChrono (11.5 M) in all six cells of Table 1 (13.0/15.0, 18.3/21.9, 20.7/26.7 at 0 dB; 8.1/8.7, 10.7/11.8, 12.9/14.5 at 5 dB). The control chair objects for this reason: the trend "should not be presented as evidence that larger enhancers do less harm". The report mentions neither.
- Correct: "Tính gộp hai loại nhiễu, mô hình càng lớn thì tác hại càng nhỏ, và bài không bàn đến điều này. Nhưng xu hướng này chưa chắc: riêng trong nhiễu môi trường, DPDFNet2 (2,5 triệu tham số) cho WER thấp hơn HarmoChrono (11,5 triệu) ở cả sáu ô, và người chấm đối chứng cho rằng không nên dùng nó làm bằng chứng."

**H3. Line 90 (N7), "vẫn đứng vững" without the evidence that weakens it.**
- Report: "câu 'thay đổi của đường cao độ không giải thích phần lớn mức mất' vẫn đứng vững"
- Left out: (a) chair 3's recount for the 19 known speakers against the untouched signals: 60% remain for PhoWhisper, 37 to 78, so the lower end is below one half and "'most' is less firm for PhoWhisper". I recomputed it: 60%, 38 to 78 (Zipformer 74%, 60 to 87). The limit is then about 62%, not "khoảng một nửa". (b) W09: the second route (vocoder) leaves only 54 and 32% pooled (80 and 71% in babble). Chair 2 and the control chair give this weight; it stands nowhere in the report.
- Correct: "*Hệ quả:* câu có con số 'một phần tư' nên bỏ. Câu 'không giải thích được phần lớn số từ bị mất' vẫn đứng vững theo quy tắc đã chốt trước, nhưng với PhoWhisper thì kém chắc hơn: tính riêng 19 người nói đã biết và trên tín hiệu gốc, phần còn lại là 60% (37 đến 78). Cách làm thứ hai của bài, qua bộ mã hóa giọng, chỉ còn 54 và 32% khi tính gộp, và 80 và 71% khi có tiếng nhiều người nói."

**H4. Lines 93, 154, 156, 157, 159: N8 is weaker than the finding, and the to-do list contradicts it.**
- Report: "Một số hội nghị (…) còn giới hạn phần văn bản do AI viết." and, for the rewriting jobs 3, 4 and 6, "Trợ lý AI".
- Left out: W08 goes on: by the repository's own description "the present text would probably fall under these limits unless the authors wrote or rewrite it"; and a Vietnamese guideline of May 2026 (press reports) asks for disclosure "whatever the venue", so also at non-IEEE domestic venues. All chairs ask the authors to check the text, chairs 1 to 3 also to rewrite it where the rule demands it. Giving the new wording to an AI assistant enlarges exactly the problem N8 describes.
- Correct (93, add): "Theo mô tả của chính kho mã, bản thảo hiện nay có lẽ rơi vào giới hạn đó, trừ khi các tác giả tự viết hoặc viết lại. Một hướng dẫn trong nước tháng 5/2026 (mới thấy qua báo chí) cũng yêu cầu khai báo, dù nộp ở đâu."
- Correct (154, add): "và tự viết lại phần văn bản nào mà quy định không cho AI viết". Lines 156, 157, 159: "Các tác giả; trợ lý AI chỉ hỗ trợ trong mức quy định cho phép".

**H5. Line 39, the control result is told more favourably than the ballots allow.**
- Report: "Điểm chung giống hệt; từng tiêu chí bằng hoặc thấp hơn tối đa 0,5 điểm. Vậy không thấy dấu hiệu điểm chung bị kéo theo"
- Left out: five of seven criteria are 0.5 lower, two equal, none higher. Before reading the findings the control chair gave 6.5 overall, the three chairs who had seen 7.1 and 8.1 gave 7, 7 and 7 (`provisional_scores` in all four ballots).
- Correct: "Điểm chung cuối cùng giống nhau (7). Nhưng ở năm trên bảy tiêu chí người đối chứng chấm thấp hơn 0,5 điểm, hai tiêu chí bằng nhau, không tiêu chí nào cao hơn. Điểm tạm trước khi đọc danh sách phát hiện cũng thấp hơn: 6,5 so với 7 của cả ba chủ tọa. Vậy điểm có thể đã bị kéo lên nhẹ, khoảng nửa điểm; một phiếu thì chưa đủ để kết luận."

**H6. Line 41, the falls per criterion compare different people and different tasks.**
- Report: "Trước khi kiểm chứng, năm vai phản biện … khi chỉ đọc bài. Sau khi kiểm chứng, điểm giảm ở phần liêm chính (8 xuống 6)…"
- Wrong: the 8 is not from the five reviewers who read only the paper. It is the median of seven scores, five of them by auditors with access to repository or sources, each for a part only (B1 9, B2 8, B4 9, B5 8.5, B6 8; B4 and B5 judged references). The reviewers who read only the paper and scored integrity gave 7 and 7.5. Soundness also contains an auditor (B3, 8). And the later scores are from other persons, so nothing "fell".
- Correct: "Điểm chung của năm vai phản biện chỉ đọc bài là từ 6,5 đến 7,5 (trung vị 7,5). So với trung vị vòng đầu, điểm của chủ tọa thấp hơn ở liêm chính (6 so với 8), bằng chứng (6,5 so với 7,5), và phương pháp, ý nghĩa, trình bày (mỗi mục 0,5); tính mới và tái lập không đổi. Hai vòng do những người khác nhau chấm. Riêng con số 8 của liêm chính chủ yếu do các vai kiểm toán cho, mỗi vai chỉ xét phần của mình; hai vai chỉ đọc bài cho 7 và 7,5."

**H7. Line 131, a remark nobody made, "refuted" although its real source stands in its core.**
- Report: "'Khoảng tin cậy chỉ là bằng chứng yếu' vì có ít người nói | Nói quá. …"
- Wrong: no stage-1 finding says this. "Weak evidence" is B2-16, about the one-point margin of the non-inferiority test of the 75% mix. The few speakers are A3-15, which says the intervals are "probably somewhat too narrow" and that "no headline conclusion depends on this". Its verifier kept that core: the intervals are "probably slightly too narrow, and the paper does not discuss it"; the lower end of 74% becomes about 67 or 63% with 10 or 5 hidden FLEURS readers (W17).
- Correct (two rows): "'Khoảng tin cậy có lẽ hơi hẹp' vì ít người nói và không biết người nói của FLEURS | Phần lớn đứng vững; chỉ mức độ bị giảm. Các kết luận không đổi (cả 28 phép kiểm tra vẫn đạt khi chỉ dùng 19 người nói đã biết), nhưng đầu dưới 74% có thể chỉ còn khoảng 63 đến 67%." and "'Phép kiểm tra không thua kém của bản trộn 75% là bằng chứng yếu' vì mức một điểm chọn muộn | Nói quá. Khoảng tin cậy đã loại trừ tác hại trên 0,6 đến 0,7 điểm."

**H8. Line 134, wrong origin and wrong explanation.**
- Report: "'Hỏi và ngã ở miền Bắc được đoán như ngẫu nhiên' (điểm yếu lớn, hạ xuống nhỏ) | Sai. Độ đúng thấp (khoảng 17%) nhưng vẫn hơn mức ngẫu nhiên 10 đến 16 điểm."
- Wrong: this is not one of the 250 remarks. The evaluator's remark (A2-08) was minor and stands; the *first verifier* added "at chance" and raised it to major, the second verifier put it back. And 17% is not above chance in the ordinary sense: one in six is 16.7%. What is exceeded, by 10.1 and 15.5 points, is the rate at which the classifier gives these tones to *other* syllables (6.5 and 1.0%).
- Correct: "Nhận định do người kiểm chứng thứ nhất thêm vào: 'hỏi và ngã ở miền Bắc được đoán như ngẫu nhiên' (nâng lên lớn, người thứ hai đưa về nhỏ) | Nói quá. Chỉ khoảng 17% âm tiết hỏi và ngã được nhận đúng, ngang với đoán mò một trong sáu thanh. Nhưng bộ phân loại hiếm khi chọn hai thanh này: nó chỉ gán chúng cho 6,5% và 1,0% các âm tiết khác, nên vẫn đọc được một ít."

**H9. Lines 156 and 157, demands made by all or most chairs are missing from the list of conditions.**
- Report calls jobs 1 to 5 "điều kiện để nộp".
- Missing: (a) name what 86 and 97% are shares of, and add 77 and 77% for the untouched signals (all four ballots); (b) say in the main text that pilots came before the 26 tests (chairs 1, 2, 3; chair 3 also: times of first results, dropped trials); (c) name DPDFNet2 for envelope and onsets, W12 (chairs 1, 3, control); (d) say that all interventions used recognisers that were not tuned (chairs 1, 3, control).
- Correct (156, add): "nói rõ 86 và 97% là tỷ lệ tính trên tín hiệu đã tái tổng hợp, và ghi thêm 77 và 77% khi tính trên tín hiệu gốc; nói rằng 26 phép kiểm tra được đặt ra sau các lượt thử sơ bộ". (157, add): "ghi tên DPDFNet2 ở kết luận về âm đầu và đường bao phổ; nói rằng mọi can thiệp đều làm trên hệ nhận dạng chưa tinh chỉnh". Keys: add W12, W19.

**H10. Line 191, the disagreement shared by all four chairs is not mentioned.**
- Report lists N7, W09 and N4 only.
- Missing: all three chairs and the control chair weigh W18 (the false sentence on when the hypotheses were fixed) above "minor"; chair 3 calls its correction mandatory. Also W10/W11 (chairs 1, 3, control: more than minor), W51 (chair 1), W49/W50 (chair 2), and the control chair's objection to the size trend (H2). These make the paper look worse than the "nhỏ" of the report. In the other direction, chair 1 and the control chair also give W05 less weight than "major", the control chair W03 too, and chair 1 says that W06 costs little.
- Correct (add): "Cả ba chủ tọa và người đối chứng đều coi W18 (câu sai về thời điểm chốt giả thuyết) nặng hơn mức 'nhỏ'. Hai chủ tọa và người đối chứng cũng coi trọng hơn các điểm về bản trộn (W10, W11); một chủ tọa coi độ dày đặc của bài (W51), một chủ tọa khác coi việc không đối chiếu với nghiên cứu trước (W49, W50) là nặng hơn. Ngược lại, chủ tọa 1 và người đối chứng coi N5 nhẹ hơn mức 'lớn', và người đối chứng cũng coi N3 nhẹ hơn."

### Medium

**M1. Line 66 (N1), scope missing.** "Bản trộn 50% giúp nam rõ ở ba trên bốn trường hợp, giúp nữ rõ ở không trường hợp nào." True only for babble, the mix with DPDFNet2, two recognisers × two test sets; pooled over both noises women do gain clearly on the main test (−0.29 and −0.84, V4-N1). Also left out from W01: the split is absent with HarmoChrono, not clear for Whisper-large-v3, and mostly at 0 dB.
- Correct: "Khác biệt này chủ yếu ở mức 0 dB, không thấy với HarmoChrono và không rõ với Whisper-large-v3. Khi có tiếng nhiều người nói, bản trộn 50% với DPDFNet2 giúp nam rõ ở ba trên bốn trường hợp (hai hệ nhận dạng, hai bộ dữ liệu), giúp nữ rõ ở không trường hợp nào."

**M2. Lines 99 and 156, quotation not in the paper.** "Không cách nào thay được bản trộn". The paper writes "tinh chỉnh trên tiếng nói đã khử nhiễu, học tỷ lệ trộn hay đọc cả hai tín hiệu đều không thay thế được bản trộn này" (abstract), "Huấn luyện không thay thế được bản trộn" (Sec. 4.5) and "đều không thay thế được nó" (Sec. 6). An editor searching for the quoted words finds nothing.
- Correct: "đổi 'đều không thay thế được bản trộn này' (tóm tắt, và câu tương tự ở mục 4.5 và 6) thành 'không cách nào chúng tôi thử hơn được bản trộn này'".

**M3. Line 85, quotation not in the paper.** The Vietnamese paper says: "trong từng khoảng một phần ba của dải SNR này, âm đầu vẫn làm mất nhiều từ hơn phần giữa vần, nhưng không phải ở khoảng nào cũng rõ". Use these words.

**M4. Lines 90 and 99, two more loose quotations.** "thay đổi của đường cao độ không giải thích phần lớn mức mất" → paper: "thay đổi ở đường cao độ không giải thích được phần lớn số từ bị mất". "Cao độ gần với bản sạch hơn" → paper: "cao độ cũng tiến gần hơn tới cao độ của bản ghi sạch". Quote exactly or drop the quotation marks.

**M5. Lines 14 and 156, "ba câu nói quá".** Only two are overstatements. The third ("chốt ba giả thuyết trước khi chạy tập kiểm tra") is a wrong statement of fact, contradicted by the supplement (W18; chair 3: "inaccurate"). Line 28 of the report calls it "một câu sai".
- Correct: "bỏ hoặc sửa hai câu nói quá và một câu sai về thời điểm chốt giả thuyết".

**M6. Line 37, conditions for a change of the recommendation.** For chair 2 and the control chair "nhận mạnh" needs no new experiment (scoped wording, results by sex and noise, a readable text). Chairs 1 and 3 ask for more than one test (also tuned recogniser, or loud natural noise). Downwards, uncorrected Table 7 (chair 2, control) and keeping the two overstatements (chair 3) are missing.
- Correct: "Lên: theo một chủ tọa và người đối chứng, chỉ cần thu hẹp câu chữ, in kết quả theo nam nữ và làm bài dễ đọc; hai chủ tọa kia đòi thêm nhiễu có giọng nữ hoặc trộn và lặp lại can thiệp trên hệ đã tinh chỉnh. Xuống: nộp khi Bảng 7 và các câu nói quá chưa sửa, hoặc kết quả chính biến mất khi đổi giọng nền."

**M7. Line 48 (S02), limit missing.** The noise added to ViMD is from the same pool, and HarmoChrono was not repeated. It is a repetition over speakers and speaking style, not over noise.
- Correct (add): "Nhiễu thêm vào vẫn lấy từ cùng một kho, nên đây là lặp lại với người nói khác, chưa phải với loại nhiễu khác."

**M8. Line 51 (S06), scope missing.** 1.2 and 2.1 are for DPDFNet2 (Zipformer, PhoWhisper); smaller in environmental noise; not tested for GTCRN; HarmoChrono only exploratory. The boundary was moved "10 hoặc 20 ms".
- Correct: "Với DPDFNet2, khử nhiễu riêng âm đầu tốn hơn một đoạn dài bằng nó ở giữa vần 1,2 điểm WER (Zipformer) và 2,1 điểm (PhoWhisper), và kết quả vẫn vậy khi dời đoạn âm đầu 10 hoặc 20 ms. Trong nhiễu môi trường chênh lệch nhỏ hơn; với GTCRN chưa thử."

**M9. Line 52 (S07), wrong mix.** The split was made on the 75% mix, not on the 50% mix the paper recommends (S07 limits, W34), and the speech-only signal needs the clean recording.
- Correct (add): "Phép thử này làm trên bản trộn 75%; bản trộn 50% mà bài khuyên dùng thì chưa được tách ra như vậy."

**M10. Line 100, W14 is in the wrong group and its content is missing.** The group is "Kết quả đã có nhưng chưa in", but W14 is printed ("said: yes", Sec. 4.2, Table 2); the fault is in the abstract. The matter (without enhanced speech in training the GTCRN gain is +2.9, with log-mel input −0.8, none clear in babble) is nowhere in the report.
- Correct: move W14 to line 99 and add: "Với GTCRN, lợi về thanh tùy vào bộ phân loại: con số 5,5 điểm của tóm tắt chỉ còn 2,9 khi bộ phân loại chưa gặp tiếng nói đã khử nhiễu, và mất hẳn với đầu vào log-mel."

**M11. Line 103, two weighty entries are only keys.** W47 (the licence file of HarmoChrono lists VIVOS, source of 350 of the 500 test sentences, as training data; the paper says only that the card mentions it) is not about reproducibility or licences and is not described. W55 (the script that compares paper and results missed 13 of 23 planted errors, while the README claims every number is checked) is not described either.
- Correct (add): "HarmoChrono có thể đã được huấn luyện với VIVOS, nguồn của 350 trên 500 câu kiểm tra; bài nói điều này quá nhẹ (chưa thấy dấu hiệu có lợi thế). Script so số liệu của kho mã bỏ sót 13 trên 23 lỗi cài thử, dù README nói mọi con số đều được kiểm."

**M12. Line 101, W21 is only a key.** The paper says both signals carry "cùng một đường cao độ sạch"; after the exchange 10.3% (enhanced) and 23.7% (noisy) of the frames still differ. Two chairs name it as a reason for the soundness score.
- Correct (add): "Phép thay cao độ chưa trọn vẹn: sau khi thay, 10,3% và 23,7% số khung vẫn khác cao độ sạch, và điều này chỉ có trong tài liệu bổ sung."

**M13. Line 117, "37 tài liệu tham khảo" under "không thấy vấn đề" is too wide.** Only existence and bibliographic data were found right. Two sentences do not match their source (W48), page numbers and versions have gaps (W68), five works were read only as abstracts or project pages (W70).
- Correct: "37 tài liệu tham khảo đều có thật và đúng tác giả, tên bài, nơi đăng, năm (nội dung trích thì có hai câu chưa đúng, xem W48)."

**M14. Line 114, "độ ổn định khi chép lời lại" is too wide.** True for the two Whisper models (S17). Zipformer gives other transcripts on another machine in 6% (noisy) and 12% (DPDFNet2) of the clips (W35); pooled WER moves by at most 0.04.
- Correct: "độ ổn định khi chép lời lại của hai mô hình Whisper (Zipformer cho kết quả hơi khác trên máy khác, nhưng WER gộp chỉ lệch tối đa 0,04 điểm)".

**M15. Section 7 (lines 138 to 146), an open point is missing that carries strength 9.** "Whether nobody had looked at results before a rule was written", and the server-side run times, could not be checked. The report praises "Kế hoạch có trước kết quả" without this. Also missing: whether the 50% mix helps with GTCRN; whether changing only the background at the onsets costs words (the control for the onset result).
- Correct (add): "**Có ai xem kết quả trước khi viết quy tắc hay không.** Lịch sử kho mã chỉ cho biết giờ lưu file, và do chính nhóm ghi. **Bản trộn 50% với GTCRN**, và **việc chỉ đổi nền nhiễu ở âm đầu có làm mất từ không**: chưa có dữ liệu."

### Light

**L1. Lines 69 and 71 (N2).** "phần lớn tác hại biến mất" for tuned recognisers in general. W02: "about half to three quarters", one recogniser, one enhancer; intervals 44 to 77 and 57 to 92; 49 and 54% when each signal is read by its own tuned model. Correct: "Với PhoWhisper đã tinh chỉnh, khoảng một nửa đến ba phần tư tác hại của DPDFNet2 biến mất…". After "1,7 rồi 1,1" add "(sau 1.000 và 4.000 bước)".

**L2. Line 62, definition of "lớn".** "phải thu hẹp một khẳng định" also fits W09 to W12, which are minor. The definition in `findings.md`: endangers a main conclusion, needs new analysis or experiments before a *headline* claim can stand as written, overturns a secondary conclusion, or makes a published table wrong. Correct: "'Lớn' nghĩa là đe dọa một kết luận chính, làm đổ một kết luận phụ, cần thêm phân tích hay thí nghiệm thì khẳng định chính mới đứng được như đã viết, hoặc làm một bảng đã in bị sai."

**L3. Lines 23, 24, 26, 28, names of criteria.** The protocol has "Tái lập và minh bạch" and "Liêm chính học thuật"; the report moves "minh bạch" from one to the other. Use the protocol's names (also "Độ vững của phương pháp", "Bằng chứng so với kết luận").

**L4. Line 45.** "cố bác mà không bác được": 25 of the 75 stage-1 strengths stood only in part and were reworded. Correct: "…cố bác; phần nào nói quá đã được sửa lại". Also say that the list is a choice: S08, S09, S10, S16, S17 and S21 are not in it.

**L5. Line 49 (S04).** The key is cited, its content is not given: a flat contour lowers the classifier from 83.4 to 38.1%, so it does read pitch, and recall rises for all six tones. Add one sentence or drop the key.

**L6. Line 100 (W25).** "+0,02 và −0,16" needs its unit: "trên 100 từ, với DPDFNet2 (Zipformer, PhoWhisper)". The words wrong in tone *and* segment do rise (+0.9 and +1.4) and may begin with a tone error; one clause would keep the balance.

**L7. Line 99 (W37) and line 101 (W36).** W37 (the tag "đã chốt trước" also covers exploratory numbers; the rule behind "phần lớn" is not printed) is keyed under wording, W36 (H1 tabulated for a classifier the plan did not name) under reading; both belong to "Thống kê và kế hoạch" (line 102), and neither is described.

**L8. Line 102 (W18).** Besides the 21 rows under one hour, two rows had part of their transcripts before the rule. Line 55 gives 101 of 103 without saying what the other two are. Add: "ở hai dòng còn lại, một phần bản chép lời đã có trước quy tắc".

**L9. Line 150.** "Việc 1 đến 5 là điều kiện để nộp" follows chair 3 only ("Conditional on required changes 1 to 5"). For chairs 1 and 2 readability, settings and access are on the required list too. Correct: "Theo chủ tọa thứ ba, …; hai chủ tọa kia cũng đặt việc 6 vào danh sách phải làm."

**L10. Line 192.** "Bốn nhóm và phần cuối của vài nhóm khác". The files show nine of eleven topics finished by a second verifier (V6 to V10 from the log of the first; V1, V3, V4, V5 from its partial verdicts); only V2 and V11 were complete before the stop. Correct: "Chín trên mười một nhóm được người thứ hai làm nốt: năm nhóm từ nhật ký, bốn nhóm từ phán quyết đã viết dở của người trước."

**L11. Lines 108 and 144, wording.** The supplement says "có 6 dòng không đạt", not "6 phép không đạt". "Người đọc thuộc bản FLEURS" is not understandable. Correct: "Một người có đọc nhiều câu trong FLEURS hay không, và mô hình nào đã từng thấy tập kiểm tra."

## B. Error in the source list, not in the report

`docs/evaluation/findings.md`, S07: "speech alone lowers it (to 9.0, 14.3, 15.1%), as the paper says", and W37: "(9.0, 14.3 and 15.1%)". The paper says WER falls *by* 9.0, 14.3 and 15.1 *points*, and `results/mechanism/split_stats.txt` agrees (−8.99, −14.29, −15.06; the levels are 6.4, 8.7 and 10.2%). `verified.json` does not have the error. The report quotes no number here, but it sends readers to `findings.md` (lines 45 and 198): correct it to "by 9.0, 14.3 and 15.1 points" in both entries.

## C. Checked and right

- Table of scores: all medians, ranges, control scores, recommendations and confidences; "tối đa 0,5 điểm"; the reasons match the ballots.
- Stage 1: overall 6.5 to 7.5, median 7.5, five reviewers; medians 8, 7.5, 7.5, 6.5, 6.5 (integrity, evidence, soundness, significance, presentation). Stage 2: 139 / 83 / 28 of 250, none refuted (two more items were syntheses for the chairs and were left out on purpose).
- Counts 8 / 47 / 19 and 21 / 74. All 47 keys W09 to W55 occur exactly once in table 4.2 (6 + 9 + 13 + 6 + 6 + 3 + 4); W56 to W74 are covered by 4.3. Every S and W key exists; none is wrong except the grouping named in M10, M11 and L7.
- Class and confidence of N1 to N8 match W01 to W08.
- Numbers: 12/12 and 35/36 (also from Table 1), 300 and 63, 21.0 and 24.9, 1.2 and 2.1, 571,200, 33 tests, 101 of 103, 37; 361 and 320, 6.7/9.7/3.9/3.2; 4.2/1.7/1.1 and 59/73%; 0.05/2.5/11.5 M; 1 of 6; 45 of 54, 3 of 6 instead of 4; 34 to 40%; 189 of 190 (git log); 12.0/11.5, 18.8/17.2; 1.2 to 1.3; 21 rows; 285 in 1,590; 2,450.
- Quotations found in the paper: "nhiều nhất khoảng một phần tư", "chốt ba giả thuyết trước khi chạy tập kiểm tra", "nhiễu mạnh".
- Section 6, rows 1 (four roles: A1, A3, A4, A5), 2, 3, 4, 6 and 7 (0.4 points).
- Section 10: N7 minor (chair 1), W09 major (chair 2) and nearly major (chair 3), N4 only wording at domestic level (chairs 1 and 2); scores of 7.1 and 8.1 seen (chairs 1 and 3 say so); AGENTS.md loaded (chairs 1 and 3, A1). The prompt was committed before the evaluation (f200ea6), and the paper is unchanged since.

## D. Not checked
- Section 9, and the split of balance between praise and criticism (other checker).
- Policies of venues and the literature: only against the stage-2 reports, not at the source.
- H3: my recount used the stored counts (`counts_source.csv.gz`, 4,000 resamples of the 19 VIVOS speakers), one script, not cross-checked further.
