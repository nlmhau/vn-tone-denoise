# Protocol for the replication on a second corpus, by dialect region and on natural noise (fixed before running)

Written 2026-12-24 09:45 UTC. Known at this time: every result on the 500-sentence set. Nothing is known about how any model behaves on the recordings named here; of the second corpus only its documentation has been read (size, fields, licence).

Purpose. The main results rest on 500 read sentences with noise added by us. This protocol asks whether the registered results H1 to H3 of `protocol_500.md` hold (1) on a second corpus with another speaking style, (2) in each of the three dialect regions of Vietnamese, and (3) on recordings with natural background noise.

## Part R: ViMD with added noise
Data: the test split of ViMD (Dinh et al., EMNLP 2024; news programmes of the broadcasting stations of 63 provinces; 2,026 recordings, 1,344 speakers; labels for province, region, speaker and gender; licence CC BY-NC-ND 4.0, so no audio is redistributed).

A recording is eligible if it lasts 3 to 15 s, its transcript has at least 5 words and no digits or letters outside the Vietnamese alphabet, and every character is known to the alignment model.

Selection, fixed by the rule and not by any result: within each region (North, Central, South) the recordings are put in a random order (NumPy generator, seed 2026) and taken in that order if eligible, if their speaker has not been taken, if their province has fewer than 6 recordings so far, and if the recording SNR estimate (the estimator of `protocol_500.md`: 95th minus 8th percentile of the 20 ms frame energies) is at least T. T starts at 32 dB as in `protocol_500.md`; if a region cannot reach 100 recordings, T is lowered by 2 dB for all regions and the selection is repeated. 100 recordings per region, 300 in all. The final T is reported.

Noise, processing and scoring as in `protocol_500.md` and its later additions:
- Noise: the same eight ESC-50 classes and six-talker babble from FLEURS dev recordings, at 0 and 5 dB, drawn with a generator seeded by the name of the recording.
- Processing: clean, noisy, GTCRN, DPDFNet2 (the released files, checked by hash), 50% mix of DPDFNet2 and noisy. HarmoChrono is not part of H1 to H3 and is left out.
- Recognisers: Zipformer (int8) and PhoWhisper-small (half precision on a GPU, the decoder of all later tests in the paper; if the GPU quota is used up, the 8-bit decoder on a CPU, and this is stated). Whisper-large-v3 is run only if GPU hours remain after amendment 8 of `protocol_mechanism.md`, and would be reported as secondary.
- Tone: the frozen classifiers (C main, A as a check), syllable boundaries from forced alignment of the transcript on the clean recording, pitch range from the gender label.

Tests, pooled over the four noise conditions, paired bootstrap over recordings (one per speaker), 5,000 resamples, seed 0, 95% interval:
- **R-H1** tone accuracy: GTCRN and DPDFNet2 above noisy.
- **R-H2** WER: GTCRN and DPDFNet2 above noisy, for both recognisers.
- **R-H3** WER: 50% mix below noisy, for both recognisers.

A hypothesis counts as replicated if all of its intervals lie on the predicted side of zero, as partly replicated if some do, as not replicated if none does. The paper may say that the dissociation holds on a second corpus only if R-H1 and R-H2 are both replicated.

By region (registered, secondary): the same differences within each region. The paper may say that a result holds in all three regions only if all three intervals lie on the predicted side. There is no correction for the number of tests; this is stated.

Dialects and the tone measure. The classifiers were trained on VIVOS and FLEURS, whose speakers have no region label. Their accuracy against the written tone will be lower where a dialect realises the tones differently (in the South, hỏi and ngã merge). Two further measures are therefore reported for every comparison: accuracy with hỏi and ngã counted as one tone, and agreement with the decision of the same classifier on the clean recording, which does not depend on the written tone.

Expected beforehand: R-H1 and R-H2 replicated on the whole sample; R-H3 replicated for PhoWhisper, unclear for Zipformer; lower tone accuracy on clean speech than on the 500 sentences, lowest in the Central region; the same direction in every region, with some regional intervals including zero.

## Part N: recordings with natural noise, nothing added
Data, two sources:
- ViMD test recordings that are eligible as above and were not taken for part R: the 150 with the lowest SNR estimate, at most one per speaker.
- FLEURS-vi training-split recordings (the split of the FLEURS part of the 500 sentences) that are eligible, are not among the 500 sentences, and were not used to train the tone classifiers: the 150 with the lowest SNR estimate, at most one per sentence.

The range of the SNR estimates of both sets is reported. The estimate cannot tell noise from music or reverberation, so the sets are described as "recordings with a low estimated SNR".

Signals: unprocessed, GTCRN, DPDFNet2, 50% mix. There is no clean version, so syllable boundaries come from forced alignment on the unprocessed recording and are used for all four signals.

Tests, per source, paired bootstrap over recordings, 95% interval:
- **N1** tone accuracy (C): DPDFNet2 minus unprocessed.
- **N2** WER: DPDFNet2 minus unprocessed, Zipformer and PhoWhisper.
- **N3** WER: 50% mix minus unprocessed, Zipformer and PhoWhisper.
GTCRN is reported next to DPDFNet2.

Expected beforehand: the signs of H1 to H3, with much smaller effects than at 0 and 5 dB, and several intervals including zero. An interval that includes zero is reported as "not found at natural noise levels", not as proof that there is no effect.

## What is not done
No model is trained or tuned on these recordings. No choice of recordings, thresholds or measures is changed after results are seen; anything added later is labelled exploratory.

## Details of the implementation, fixed 09:59 UTC before the first run (no recording has been processed by any model)
- Corpus files: revision `3a5b30157034e7eadd5c75fae1a820c6f9383398` of `nguyendv02/ViMD_Dataset` on Hugging Face, the 14 files of the test split. The original transcript is stored unchanged with the list of chosen recordings; lower-casing and removal of punctuation happen in the analysis code.
- Eligibility of a transcript: at least 5 words after normalisation; no digit; none of the letters f, j, w, z; none of the symbols % $ & @ # + = < > * / \ ^ ~ | _ ° € £ (they are read aloud as words that the transcript does not contain); every remaining letter in the vocabulary of the alignment model. Recordings with a peak below 0.001 are not eligible.
- Order of selection: the 2,026 recordings are sorted by file name; one NumPy generator with seed 2026 draws a permutation for North, then Central, then South.
- Floor of the threshold: T is not lowered below 20 dB. If a region still has fewer than 100 recordings at T = 20, every region keeps what it has at T = 20 (at most 100) and the numbers are reported.
- Natural-noise sets: sorted by SNR estimate, lowest first, ties by file name. For FLEURS a recording also needs a gender label, and neither its file nor its text may be among the 150 FLEURS recordings of the 500 test sentences.
- Every signal is scaled so that the clean (or unprocessed) recording has a peak of 0.5, and stored with 16 bits; all recognisers and the classifiers read the stored version. Zipformer transcribes all clips in one notebook run, on one machine.
- Whisper-large-v3, if it is run, uses the decoder settings of the main run (half precision, greedy) and is reported as secondary.
- Analysis: WER and tone accuracy are computed as in `code/paper_asr.py` and `code/paper_tone.py`. A recording without a usable syllable after alignment counts for WER but not for tone accuracy; their number is reported.

## Corrections of the description and reading rules (2026-12-24 12:20 UTC)
Written after the first notebook of this protocol had ended (12:13 UTC; its output had been downloaded and not opened) and while the PhoWhisper notebook was running. Two readers have now read the full text of the ViMD paper (arXiv:2410.03458v1, 23 pages). No rule, threshold or measure of this protocol is changed; the points below correct its description of the corpus and fix how its sentences are read.

What the corpus is:
- The clips are interviews with local residents, cut by hand from videos of the provincial broadcasting stations; presenters were removed (Sec. 4.1 of the paper). "News programmes", the wording above, comes from the dataset card and is imprecise.
- The regions are groups of 25, 19 and 19 provinces; the paper gives no criterion. "Central" runs from Thanh Hóa to Bình Thuận and includes the Central Highlands, so it mixes dialects. The dialect of a speaker is inferred from the province of the station. The paper of this project writes "region labels of the corpus".
- "In the South, hỏi and ngã merge" is incomplete. The appendix of the ViMD paper gives six tones for the Northern dialect and five for the Central and the Southern dialect. For Nghệ An and Hà Tĩnh the sources found so far disagree on which tones merge. The measure "hỏi and ngã counted as one tone" may miss a merger there.
- VIVOS is described by third parties as Southern speech (Ho Chi Minh City), so the tone classifiers have probably learned partly from Southern speech.
- The clips of the corpus are 19.5 s long on average; the rule of 3 to 15 s keeps about 28% of them, the short turns.
- The transcripts are corrected output of a recogniser, one annotator per province, 20% checked twice. WER on ViMD therefore contains errors of the reference; differences between signals of the same recordings are safer to read than levels.
- The licence is stated on the dataset card only.
- The paper does not name its videos, and the training data of PhoWhisper cover speakers of all 63 provinces. An overlap between ViMD and the training data of the recognisers cannot be excluded.

How the tests are read:
1. "Replicated", "partly replicated" and "not replicated" are used for the whole sample only. R-H2 and R-H3 stay open until Zipformer and PhoWhisper are both there. For a region only the intervals are given.
2. "A result holds in all three regions" is said of one difference (for example WER of Zipformer, DPDFNet2 minus noisy) if its interval lies on the predicted side in each region. It is said of a hypothesis only if this is true for all of its differences.
3. The part R recordings are called "clean" only together with the final threshold T; the range of the estimated SNR is given for each region, together with the number of recordings, provinces and women.
4. N1 to N3 are reported by name. An interval that includes zero is written as "not found at natural noise levels".
5. The number of recordings without a usable syllable is given for each part and, in part R, for each region.
6. No correction for the number of tests is made anywhere, and this is stated.
7. Whisper-large-v3 is run together with PhoWhisper because GPU hours remained: all runs of amendment 8 were finished or under way and paid for when the notebook was started (12:13 UTC). It stays secondary.
