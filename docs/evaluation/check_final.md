# Final check of docs/08_evaluation.md (md5 2b9833807f543c790016fef2ac0cb74b)

L = line of the report as it stands now. "Prompt" = `docs/07_evaluation_prompt.md`. Nothing in the repository was changed.

Result: the scores are right. Of the 36 + 17 listed points (and the parts C to F) nearly all are carried out; the rest are named in section 2, and none of them turns a conclusion round. One new problem is serious (P1), five are medium (P2 to P6), the others are light.

---

## 1. Problems to repair

### Serious

**P1. L68 (also L3, L99, L205): the definition of "lớn" is not the one fixed in the prompt, and the report does not say so.**
- L3 says that the method follows the prompt, which was stored before the evaluation. Prompt, section 2, point 4: *nghiêm trọng* = "làm đổi một kết luận chính, hoặc là vấn đề liêm chính"; *lớn* = "làm đổi một kết luận phụ, hoặc cần thêm thí nghiệm hay phân tích".
- L68 is narrower: analysis or experiments count only if a *main* claim needs them. That wording was introduced in the merging instructions, which the session that wrote the paper wrote, and stands in `findings.md`.
- The deviation favours the paper. By the letter of the prompt N8 (integrity) is "nghiêm trọng", as would be W45 and W46, which are filed as integrity too. The 13 minor findings whose repair is "analysis of existing data" (W13, W15, W17, W20, W24, W25, W26, W35, W38, W39, W41, W42, W55) could be "lớn".
- In fairness: the verifiers of stage 2 had the prompt's definition and called none of these 13 major; `findings.md` gives the reason why W08 is not critical; the chairs scored with the list in hand and were told that they may weigh severity differently. No score is affected.
- Add after the definition in L68:
> Định nghĩa này hẹp hơn định nghĩa trong prompt; nó được đặt ra khi gộp danh sách phát hiện, trước khi các chủ tọa chấm điểm. Prompt xếp vấn đề liêm chính vào mức "nghiêm trọng", và xếp mọi điểm "cần thêm thí nghiệm hay phân tích" vào mức "lớn". Theo đúng câu chữ đó thì N8 (cùng W45, W46) là nghiêm trọng, và 13 điểm nhỏ cần phân tích lại dữ liệu có sẵn (W13, W15, W17, W20, W24 đến W26, W35, W38, W39, W41, W42, W55) có thể là lớn. Người kiểm chứng ở vòng hai, dùng định nghĩa của prompt, không xếp điểm nào trong 13 điểm này là lớn. N8 được giữ ở mức "lớn" vì bài chưa nộp và kho mã không giấu việc dùng AI.
- L205, "đã soạn prompt, chia nhóm phát hiện và viết hướng dẫn cho các vai" →
> đã soạn prompt, chia nhóm phát hiện, viết hướng dẫn cho các vai, và trong hướng dẫn đó đã thu hẹp định nghĩa mức "lớn" (mục 4)

### Medium

**P2. L170 (job 4), also L82: a change that all four ballots ask for is missing.** All four want abstract and Conclusion to say that the recognisers' encoders show no gain for tone. The job says only "bộ phân loại âm học". Chair 3 and the control also want the incomplete pitch exchange (10,3 and 23,7%) in the main text.
> …cho khớp với phần Kết quả: lợi về thanh chỉ thấy ở "bộ phân loại âm học", không thấy ở bên trong ba hệ nhận dạng; "ba bộ khử nhiễu gọn"; kết luận về cao độ với DPDFNet2 chỉ "khi có tiếng nhiều người nói", và phép thay cao độ chưa trọn vẹn (10,3% và 23,7% số khung vẫn khác); …

Keys: add W21.

**P3. L169 (job 3): only one of three places is named.** The sentence about the mix stands also in Sec. 4.5 ("Huấn luyện không thay thế được bản trộn") and in the Conclusion ("đều không thay thế được nó"). Someone who follows the job repairs the abstract only. This is the part of M2 that was lost.
> đổi "đều không thay thế được bản trộn này" (tóm tắt, và câu tương tự ở mục 4.5 và phần Kết luận) thành "không cách nào chúng tôi thử hơn được bản trộn này"

Add to L163: > Mọi chỗ sửa phải làm ở cả bản tiếng Anh lẫn bản tiếng Việt.

**P4. L73 (N1): a fact of W01 that a reader needs is missing.** Before enhancement the noisy speech is harder to recognise for men. Without it the paragraph reads as if women were recognised worse.
> Tuy vậy, tiếng nói có nhiễu của nam vốn đã khó nhận dạng hơn của nữ; điều nói ở đây là mức tăng, không phải mức WER.

**P5. L9, L48, L130, L146: "chủ tọa", "vòng đầu", "vai", "giai đoạn 4", "người kiểm chứng thứ nhất" are never explained.** The report never describes its own procedure. Add after L3:
> **Cách đánh giá.** *Vòng một:* 12 vai làm việc độc lập, gồm sáu phản biện chỉ đọc bài và sáu kiểm toán được mở kho mã. *Vòng hai:* những người kiểm chứng khác cố bác từng nhận xét. *Vòng ba:* ba chủ tọa chấm điểm, mỗi người theo một góc nhìn: hội nghị trong nước, hội nghị quốc tế, liêm chính nghiên cứu. *Vòng bốn:* soát lại báo cáo. Tất cả các vai này đều là phiên AI.

L130: "giai đoạn 4" → "vòng bốn".

**P6. L215: the proof-reading is told inexactly.** (a) "Người thứ nhất", "Người thứ hai" are AI sessions; the bullet at L205 names evaluators, verifiers and chairs, not these two. (b) "hai ô sai ở mục 9": the second list marks one cell (number of enhancers) and one of the three reasons (access) as wrong, other cells as incomplete.
> **Báo cáo này đã qua hai lượt đọc soát, cũng do hai phiên AI cùng họ làm.** Lượt thứ nhất tìm ra 36 chỗ phải sửa về số liệu, phạm vi và trích dẫn. Lượt thứ hai tìm ra 17 chỗ nói nhẹ hoặc nói quá, và ở mục 9 một ô sai, một lý do sai cùng vài ô thiếu.

### Light

- **P7. L130 against L145: 0,4 to 0,5 points or 0,4?** Unrounded: DPDFNet2 3,85 → 4,23 (+0,38), GTCRN 9,24 → 9,67 (+0,44). L130 → > làm tác hại đo được lớn hơn khoảng 0,4 điểm
- **P8. L187 "Đã giải quyết"** clashes with L111 (W31, W40 to W42 still open). → > Điểm đã nêu thì đã giải quyết; còn vài điểm nhỏ khác về thống kê (W31, W40 đến W42)
- **P9. L189, reviewer 2, "–"**: by L179 a dash means "not found in the reply", but the reply to review 2 lists the listening test as still open. → > Không rõ (bản trả lời ghi là việc còn mở)
- **P10. L46**: the control chair explains the provisional 6,5 on the ballot. Add: > Theo lời người này, điểm tăng từ 6,5 lên 7 vì danh sách phát hiện cho biết số liệu đã được tính lại độc lập, điều không thấy được từ file PDF. This supports the second explanation; "Một phiếu không đủ để phân biệt" stays right.
- **P11. L211**: W10 and W11 were raised by different chairs (1 and 3). → > một chủ tọa và người đối chứng với lời khuyên dùng bản trộn (W10); một chủ tọa khác và người đối chứng với câu "không thay thế được bản trộn" (W11)
- **P12. L96**: "nhiều nhất 34 đến 40%" stands in quotation marks but is the evaluators' own calculation. Drop the marks: > cùng cách nghĩ đó cho nhiều nhất 34 đến 40%
- **P13. L88**: the Vietnamese paper calls the paragraph "Giới hạn" (in section 5), not "Hạn chế". → > hạn chế bài đã nêu ở đoạn "Giới hạn"
- **P14. L15 (b), L97**: what holds for GTCRN is said nowhere (W09, in the paper's favour). Add to L97: > Với GTCRN, kết luận này đúng ở cả hai loại nhiễu, nhưng mới là thăm dò.
- **P15. L168 (job 2)**: gives the rewritten paragraph to the AI assistant without the limit named in jobs 3, 4 and 6. → > Trợ lý AI tính lại bảng; đoạn văn: tác giả, AI hỗ trợ trong mức quy định cho phép (N6)
- **P16. L111**: "chỉ chưa ai xem kết quả" is the authors' statement and cannot be checked (L62, L152). → > theo tài liệu này thì chưa ai xem kết quả
- **P17. Layout, L72 to L100**: on GitHub a single line break is a space, so heading, text and "Hệ quả" of N1 to N8 run into one paragraph. Put an empty line after each heading and before each "*Hệ quả:*".

### Language: what a student will not follow

| Line | Now | Better |
|---|---|---|
| L5 | SNR, STOI, PESQ, log-mel, đường bao phổ, "điểm" are not explained | Add: > *SNR*: tiếng nói to hơn nhiễu bao nhiêu, tính bằng dB; 0 dB là to ngang nhau. *STOI, PESQ*: hai điểm số chất lượng âm thanh do máy tính. *Đường bao phổ*: hình dạng âm sắc, giúp phân biệt các âm. *Log-mel*: ảnh phổ âm thanh, không có cao độ tách riêng. Khi nói về WER hay độ đúng, "điểm" là điểm phần trăm. |
| L73 | "ViMD lặp lại hình ảnh này" | Bộ ViMD cũng cho kết quả như vậy |
| L110 | "Tác hại còn lại sau khi huấn luyện dài dựa vào FLEURS" | Sau khi tinh chỉnh dài, tác hại còn lại chỉ rõ trên các câu FLEURS, không rõ trên VIVOS |
| L110 | "Cột Whisper-large-v3 cao hơn thật khoảng…" | WER của Whisper-large-v3 trong bảng cao hơn mức đúng khoảng… |
| L111 | "đôi chỗ trùm lên cả con số thăm dò" | đôi chỗ được gắn cho cả con số thăm dò |
| L127 | sentence without a predicate | Khoảng 2.450 con số giống nhau giữa bản tiếng Anh và bản tiếng Việt |
| L130 | "một điểm nhỏ nữa, chưa tính trong 74 điểm" | một điểm yếu nhỏ nữa, chưa tính trong 74 điểm yếu |
| L183 | "Kết luận vẫn viết trống" | phần Kết luận vẫn không ghi giới hạn này |

---

## 2. The two lists: what is not fully carried out

**check_facts.md (36 points).** Carried out: 32. Partly: 4.

| Point | Missing | Does it mislead? |
|---|---|---|
| H10 | Chair 1's remark that W06 costs little | No |
| M2 | The same sentence in Sec. 4.5 and the Conclusion (P3) | Yes, whoever does the job misses two places |
| L7 | W36 is not described; the unprinted rule behind "phần lớn" (W37) is not mentioned | Hardly: the keys lead to `findings.md` |
| L9 | That chairs 1 and 2 also list job 6 as a change to make | No: L163 says that only job 7 is optional |

Shortened without harm: H2 (the control chair's objection), H9 (chair 3's wish for times of first results and dropped trials), M9 (the speech-only signal needs the clean recording), L1 (intervals), L5 (recall of the six tones).

**check_balance.md, A and B (17 points).** All carried out. A3 is complete as asked; P10 adds a fact.

**Parts C to F.** C, D, F: carried out, apart from the words in the table above; F took over the rounded 0,4 to 0,5 (P7). E: partly.
- "Chỗ thiếu lớn nhất" for listeners and "không rõ" for review 2 left out (P9).
- The proof for L200 (the version read by reviewer 2 had neither sentence nor supplement) is shortened to "Lịch sử kho mã xác nhận điều này". True, not misleading.

**Error in the source list** (check_facts, section B): the wrong "to 9.0, 14.3, 15.1%" is corrected in `findings.md` (S07, W37).

---

## 3. Quotations

Searched in the text of both Vietnamese PDFs. Every phrase the report presents as the paper's own is there word for word: "nhiều nhất khoảng một phần tư", "chốt ba giả thuyết trước khi chạy tập kiểm tra", "đều không thay thế được bản trộn này", "không thay thế được bản trộn", "không giải thích được phần lớn số từ bị mất", "cao độ cũng tiến gần hơn", "nhiễu mạnh", the sentence on local SNR, and "6 dòng không đạt" (supplement). Not from the paper although quoted: P12. Wrong name of a section: P13.

## 4. Scores against the ballots (script)

| Criterion | C1, C2, C3 | Median | Range | Control | Report |
|---|---|---|---|---|---|
| Tính mới | 7, 7, 7 | 7 | 7 to 7 | 6,5 | right |
| Phương pháp | 7, 7, 7,5 | 7 | 7 to 7,5 | 7 | right |
| Bằng chứng | 6,5, 6, 6,5 | 6,5 | 6 to 6,5 | 6 | right |
| Ý nghĩa | 6,5, 6, 6 | 6 | 6 to 6,5 | 6 | right |
| Tái lập | 7, 6,5, 7 | 7 | 6,5 to 7 | 6,5 | right |
| Trình bày | 6, 6, 6 | 6 | 6 to 6 | 5,5 | right |
| Liêm chính | 6, 6, 6 | 6 | 6 to 6 | 5,5 | right |
| Điểm chung | 7, 7, 7 | 7 | 7 to 7 | 7 | right |

Also right: recommendations (accept, weak_reject on all four), confidence 4 on all four, control lower on five criteria and equal on two, provisional 6,5 against 7, 7, 7; first-round medians 8, 7,5, 7,5, 6,5, 6,5, 7, 7 and overall 7, 7,5, 7,5, 6,5, 7,5 with three times "sát ngưỡng".

## 5. Structure

All six tables have the same number of columns in every row; bold marks, code marks and quotation marks are closed. The 47 keys of table 4.2 add up (6 + 8 + 13 + 8 + 5 + 3 + 4).

## 6. Not checked

No result was recomputed from raw transcripts (only the pooled PhoWhisper values in P7, from the stored statistics). The counts 50/25 and 139/83/28, and who named each remark in section 6 of the report, are taken from the earlier checkers. No policy text or outside source was opened.
