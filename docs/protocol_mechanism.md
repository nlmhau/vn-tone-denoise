# Protocol for the mechanism and dual-view experiments (written 2026-12-24, before any of these models exists)

Why: two objections would sink the main claim ("enhancement helps tone recognition but hurts ASR") if they were true.
1. **Training mismatch.** The frozen tone classifiers saw enhanced speech in training; the ASR systems did not. The two may differ only because of that.
2. **Different machines.** A tone classifier and an ASR system differ in everything (task, size, language model), so the comparison does not say which part of the speech signal is helped or harmed.

Data, features, windows, network (1-D CNN, width 128) and optimiser settings are copied from the frozen v2 classifiers (`protocol_tone_v2.md`). No setting is chosen here, no model is selected, every model trained is reported. The 500 test sentences are scored once.

## Models
- Targets: **tone** (6 classes), **onset** consonant, **vowel** (nucleus with glides), **coda** consonant. Labels come from the spelling of the reference syllable, tone mark removed.
- Training regimes: **natural** = clean + noisy clips only, no enhanced speech (the situation of the ASR systems); **multi** = clean + noisy + GTCRN + DPDFNet2 (the regime of the frozen classifiers).
- Inputs: B (40 log-mel bands, the kind of input an ASR system gets) and C (log-mel + prosodic features); for tone also A (prosodic only).
- New models: tone A, B, C natural; onset, vowel, coda B, C in both regimes (15 in total). Tone in the multi regime = the frozen models.
- 15 epochs, seed 0, last epoch used.

## Test clips
The 8,500 clips of the main run and the 4,000 HarmoChrono clips. HarmoChrono is in no training set.
Syllable boundaries: from clean speech (same window for every version of a sentence) for M1 and M2; from the clip itself for M3. The other choice is reported as a check.

## Questions and decision rules (pooled over the 4 noise conditions, paired bootstrap by sentence, 95% interval)
- **M1, training mismatch.** Tone, variant C, natural regime: accuracy with DPDFNet2 minus noisy. If the interval is above zero, enhancement helps a tone recogniser that never saw enhanced speech, and objection 1 does not explain the tone result. If not, the main claim must be limited to matched training.
- **M2, tone against segments.** Variant B, natural regime, DPDFNet2. Share of the noise loss recovered = (enhanced - noisy) / (clean - noisy), for each target. Tested: tone minus onset, tone minus vowel, tone minus coda. "Enhancement favours tone over segments" is claimed only if all three intervals are above zero. Also reported: the sign of the change for each target, in percentage points.
  - If segment accuracy falls with enhancement in the natural regime and recovers in the multi regime: the harm is mainly mismatch.
  - If it falls in both regimes: information about the segments is lost.
  - If it rises in the natural regime: the harm to ASR is not explained by the segments' acoustics, and the paper says so.
- **M3, dual view.** Frozen variant C, boundaries from the clip itself. Average, with equal weights, the class probabilities obtained from the noisy clip and from the DPDFNet2 clip of the same recording. Tested: dual view minus DPDFNet2 alone. The rule is fixed here; the development-set result is reported next to the test result. It is proposed as a method only if the interval is above zero.

## Secondary, exploratory
- S1. Mixing weight: DPDFNet2 weight 0, 25, 50, 75, 100% on the 500 sentences: tone accuracy (frozen C, clean boundaries), WER of the zipformer and of PhoWhisper-small. Expected from the 73-sentence pilot: WER lowest near 25-50%, tone accuracy rising with the weight.
- S2. PhoWhisper-small is decoded again in half precision for all clips, so that all its columns come from one decoder. The pre-registered run (int8) stays the primary result.
- S3. STOI and wide-band PESQ for the HarmoChrono clips.
- S4. Same words, two machines: reference syllables that an ASR system gets right on the noisy clip and wrong on the enhanced clip. Accuracy of the tone, onset, vowel and coda classifiers on exactly these syllables, noisy against enhanced.
- M1 and M2 for GTCRN, HarmoChrono and the 50% mixes; dual view with GTCRN and HarmoChrono.

## Amendment 1 (2026-12-24 03:45 UTC): reading tone and segments inside the recognisers
Written after M1, M2 and M3 were computed (M1 met, M2 met, M3 not met) and before any encoder state was extracted.

*Note of 2026-12-25:* this verdict on M2 draws sentences, as the rule above says. The paper draws speakers. Drawing speakers, tone minus vowel is +7.7 points [-1.3, 16.5] and no longer above zero; tone minus onset and tone minus coda stay above zero. The paper gives both intervals and does not claim that tone recovers more than every segment.

Why: an enhancer cannot add information about the speech, it can only make the information easier to use for a given listener. The tone classifier (64% in noise) is a much weaker listener than the recognisers. The two opposite directions could therefore reflect a weak against a strong listener instead of tone against words. Test: read tone, onset, vowel and coda from the recognisers' own encoder states.

- **Recognisers and layers:** PhoWhisper-small (encoder layers 0, 2, 4, 6, 8, 10, 12), Whisper-large-v3 (layers 0, 8, 16, 24, 32), Zipformer (final encoder output of the int8 model used in the study). Layer 0 is the output of the convolutional front end.
- **Probe:** multinomial logistic regression, one per target, on the encoder states averaged over three equal parts of the syllable and concatenated. Syllable boundaries come from clean speech, widened by 40 ms on each side. Features are standardised on the training folds. Settings are fixed here and not tuned: AdamW, 400 full-batch steps, learning rate 0.002 with linear decay to zero, weight decay 0.05.
- **Training:** clean and noisy clips only (natural regime). Five-fold cross-validation over the 500 sentences; a VIVOS speaker is never split over folds, FLEURS sentences are split by sentence (seed 0). Every syllable is scored by a probe that saw neither its sentence nor, for VIVOS, its speaker. The 500 sentences are used for training here, which is acceptable because no setting is chosen and everything is reported; the paper says so.
- Also at the final layer: probes trained with clean, noisy, GTCRN and DPDFNet2 clips (multi regime).
- **M4** (final layer, natural regime, DPDFNet2 minus noisy, pooled over the 4 noise conditions, paired bootstrap by sentence, 95% interval), per recogniser and target: "helps" if the interval is above zero, "harms" if it is below zero, otherwise "unclear".
  - Tone "helps" in all three recognisers: the tone gain is not limited to weak classifiers, and the main claim stands as it is.
  - Tone "harms" in all three: the main claim is limited. Enhancement makes tone easier to read from the acoustic signal for a classifier without noise robustness, while the recognisers' own representation of tone gets worse. The abstract must say so.
  - Anything else: reported per recogniser, and the main claim is limited to classifiers that work on acoustic features.
  - Segments: the same calls. If they are harmed here although M2 showed no fall on log-mel input, the loss arises inside the recogniser.
- Secondary: change for tone minus change for each segment at the final layer, in points; all layers as a curve; GTCRN, HarmoChrono and (PhoWhisper, Zipformer) the 50% mixes.
- Check of the Zipformer extraction: a greedy search written on top of the extracted encoder output must reproduce the transcripts of sherpa-onnx on a sample of clips.

### Details fixed before extraction (2026-12-24 03:50 UTC)
- Time of an encoder frame: Whisper models 20 ms × k. Zipformer 55 ms + 40 ms × k (from the strides and kernels of its front end). A part of a syllable without any frame takes the frame nearest to its centre.
- "Layer 0" of the Whisper models is taken before the position embedding is added. The last layer is the encoder output after its final normalisation, which is what the decoder reads. Both Whisper models run in half precision on 30 s windows, as in the transcription runs.
- Weights start at zero, so a probe has no random part. Classes are the labels that occur in the 500 sentences.
- Folds: the 19 VIVOS speakers and the 150 FLEURS sentences are shuffled (seed 0) and dealt out in turn over five folds.
- Robustness, reported whatever it shows: the final-layer natural-regime probes trained for 100 steps instead of 400 (a stronger regularisation).
- Whisper-large-v3 gets no 50% mixes, as registered above.

## Amendment 2 (2026-12-24 04:05 UTC): is the harm lost speech, or what the enhancer leaves behind?
Written before any clip of this test was transcribed on the full set (a dry run with two sentences only checked the code) and before the result of M4 was known.

Why: the 75% mix undoes the harm to ASR (secondary result S1). It gives back speech as well as noise, so it cannot tell two explanations apart. (a) The enhancer removes speech that the recogniser needs. (b) The enhancer leaves silence and artifacts where a weak sound was masked, and the recogniser takes them as evidence. Noise from another sentence holds nothing of the utterance, so it can only act through (b).

- **Clips**, for all 500 sentences and 4 conditions: `fill25` = e + 0.25 n', `fill50` = e + 0.5 n', where e is the DPDFNet2 output and n' the noise of the next sentence in the same condition (repeated or cut to length), scaled to the level of the noise in the original mixture. Speech level and noise level of `fill25` equal those of the 75% mix (0.75 e + 0.25 y), those of `fill50` equal those of the 50% mix. Control: `cfill25` = clean recording + 0.25 n'.
- **M5 (primary):** WER of `fill25` minus WER of DPDFNet2, pooled over the 4 conditions, paired bootstrap by sentence, 95% interval, for Zipformer and for PhoWhisper-small (half precision).
  - Both intervals below zero: noise that carries no information about the utterance undoes a part of the harm, so a part of the harm comes from what the enhancer leaves behind and not from missing speech.
  - No interval below zero: explanation (b) is not supported, and the benefit of mixing is attributed to the speech that it gives back.
  - One of the two: reported per recogniser, no general claim.
- Secondary: share of the benefit of the 75% mix that noise alone reaches, (WER(e) - WER(fill25)) / (WER(e) - WER(mix75)); `fill50` in the same way against the 50% mix; Whisper-large-v3; accuracy of the frozen tone classifiers on the new clips (boundaries from clean speech).
- Control: `cfill25` against the clean recording. If the added noise also lowered WER there, the test could not be read as above.
- Decoder check: the DPDFNet2 clips of the first 50 sentences are transcribed again and compared with the stored transcripts.

## Amendment 3 (2026-12-24 04:36 UTC): joint training of a mixing gate and the recogniser
Asked for by the user at 04:18 UTC. Written after M4 was computed, before M5 was known, and before any training (the code was tested with a tiny random model and with six updates of the gate on three training clips).

Why: two rounds of adaptive mixing without training failed to beat the fixed 50% mix. Learning the mix through the recogniser is the option that is left. The same run answers a question that M1 leaves open: the tone classifier was tested with and without enhanced speech in training, the recogniser only without.

- **Training clips:** 4,881 sentences (4,390 from the training part of VIVOS, 40 speakers; 491 from FLEURS), the sentences of the tone classifier without the FLEURS recordings that serve as babble in the test. No test sentence and no VIVOS test speaker. Each sentence is mixed once, at 0 or 5 dB, with environmental noise or babble. No noise recording of the test is used: other ESC-50 classes (recordings with sound throughout), and babble of six VIVOS talkers from recordings that are not training sentences. PhoWhisper was itself trained on the training part of VIVOS; this is said in the paper.
- **Gate:** three dilated convolutions of 96 channels and an output layer (177,008 weights). Input: log-mel spectra (80 bands) of the noisy and of the DPDFNet2 signal. Output: the share of the enhanced signal, between 0 and 1, for each 10 ms frame and mel band; the two complex spectra are mixed with it. Before training the gate is exactly the fixed 50% mix.
- **Arms:** 1,000 updates of 16 clips each, the same sentences in the same order, AdamW, learning rate 0.001 for the gate and 0.00001 for the recogniser, 100 updates of warm-up, linear decay to zero, weight decay 0.01, gradient norm at most 1, seed 0, last weights used. Nothing is tuned.
  1. `jgate`: only the gate is trained, with the recognition loss of the released PhoWhisper-small, whose weights stay fixed.
  2. `jtone`: as 1, plus the loss of the log-mel tone classifier trained without enhanced speech (variant B, natural regime, fixed weights), with weight 1.
  3. `ftn`: PhoWhisper tuned on half clean and half noisy clips, no enhancement.
  4. `fte`: PhoWhisper tuned on clean, noisy and DPDFNet2 clips, one third each.
  5. `jfull`: gate and PhoWhisper trained together on half clean clips and half gate output.
- **J1 (gate against the fixed mix):** WER of `jgate` minus WER of the 50% mix, released PhoWhisper-small (half precision) and Zipformer (never seen in training), pooled over the 4 noise conditions, paired bootstrap by sentence, 95% interval. Below zero in both: a learned mix is better in general. Below zero in PhoWhisper only: better only for the recogniser it was trained with. Otherwise the fixed mix stays the recommendation.
- **J2 (tone):** accuracy of the frozen tone classifiers on `jgate` and `jtone` minus the 50% mix. C is the primary variant; A (pitch) is the check, because `jtone` was trained against a log-mel classifier.
- **Rule for proposing a gate as a method:** against the 50% mix either WER is lower in PhoWhisper and in Zipformer, or WER is not higher in either and tone accuracy is higher for both C and A. "Lower" and "higher" mean that the interval excludes zero. The 75% mix is reported next to it.
- **J3 (does the harm vanish when the recogniser has seen enhanced speech?):** for `fte`, WER on DPDFNet2 output minus WER on noisy speech. Above zero: the harm is not only a matter of training. Including zero: it is. Below zero: enhancement helps a recogniser that was trained for it, and the abstract has to say so.
- **J4 (fully joint):** WER of `jfull` on its own gate output minus WER of `ftn` on noisy speech. Below zero: the enhancer brings something that training on noise does not. Including zero: it brings nothing. Above zero: it harms.
- Expected: J1 below zero for PhoWhisper, unclear for Zipformer; J3 above zero but much smaller than for the released model; J4 includes zero.
- Secondary: DPDFNet2 minus noisy for `ftn`; `fte` on the 50% mix; Whisper-large-v3 on `jgate` and `jtone`; released PhoWhisper on the signal of `jfull`; results per corpus; the mean share of the enhanced signal per mel band.
- Everything is reported whatever it shows. One seed per arm, so the variation between training runs is not measured.

## Amendment 4 (2026-12-24 05:10 UTC): completing S1 for Whisper-large-v3, and a machine check for the Zipformer
Written after M4 and M5 were known and before any result of joint training.

- The advice to keep at least a quarter of the noisy signal rests on two recognisers. Whisper-large-v3 (half precision) now also transcribes the 25% and the 75% mix. No hypothesis; exploratory; reported whatever it shows. If its WER on the 75% mix is higher than on the noisy signal (interval above zero), the advice is limited to the other two recognisers.
- The quantised Zipformer gives slightly different transcripts on different processors (22 of 200 clips differed in the M5 run, with 495 against 493 errors). The learned gates (J1) are transcribed on Kaggle, the stored 50% mix was transcribed elsewhere. The Zipformer therefore transcribes the clean, noisy, DPDFNet2 and mixed clips once more on a Kaggle machine. J1 is computed with the stored transcripts as registered; the comparison with the new ones is reported next to it. If the two disagree about the sign or about whether the interval excludes zero, J1 for the Zipformer is called unclear.

## Amendment 5 (2026-12-24 05:16 UTC): the two halves of the 75% mix
Written after M5 was known and before any result of amendments 3 and 4.

Why: M5 added the noise of *another* sentence. The noise that comes back with the mix is the *original* noise. It is loudest exactly where the enhancer had most to remove, so it may cover the damage better than any other noise. M5 does not rule this out, and the abstract says that mixing helps through the speech that it gives back.

- **Signals.** Noisy signal y = a x + r, with clean speech x (a: least squares) and noise r; e is the DPDFNet2 output. The 75% mix is 0.75 e + 0.25 a x + 0.25 r. New: `spk25` = 0.75 e + 0.25 a x (the mix without its noise; it needs the clean recording, so it is an analysis and not a method) and `noi25` = 0.75 e + 0.25 r (the mix without its speech). Same 2,000 clips, three recognisers.
- **M6:** WER of `noi25` minus WER of the DPDFNet2 output, pooled over the 4 noise conditions, Zipformer and PhoWhisper-small (half precision), paired bootstrap by sentence, 95% interval.
  - Not below zero in either: the original noise does not help on its own either, and the statement stays.
  - Below zero in both: the statement is wrong as it stands. The paper then says that the original noise by itself undoes a part of the harm, and gives the share.
  - Below zero in one: stated per recogniser, no general claim.
- Reported next to it: `spk25` minus DPDFNet2 (what the speech brings), the 75% mix minus `spk25` (what its noise costs), Whisper-large-v3, results per condition. For the Zipformer the comparison is repeated with the DPDFNet2 transcripts made on Kaggle (amendment 4).
- Expected: `spk25` far below DPDFNet2 and below the 75% mix; `noi25` above DPDFNet2.

## Amendment 6 (2026-12-24 05:41 UTC): more training sentences for amendment 3, before the run
Written before any arm of amendment 3 was trained. What was known: a rehearsal of the script on Kaggle (24 training clips, 6 updates, 3 development clips). Its transcripts of test clips were not looked at.

Why: in the rehearsal the released PhoWhisper-small had a loss of 0.001 per token on clean and 0.009 on noisy VIVOS clips. It was trained on these recordings and knows the sentences by heart. 90% of the training clips of amendment 3 come from there, so the recognition loss would hardly drive the learning. A gate that does not learn (J1) or a recogniser that does not adapt (J3, J4) could then be blamed on the training data.

- **Added:** 1,953 recordings (997 sentences, 5.6 hours) of the training part of FLEURS, which is not among the training sets that the authors of PhoWhisper name. Same filters as before: no digits in the text, at most 20 s, no sentence of the 500 test sentences (the 150 FLEURS sentences of the test come from this part; all recordings of these 150 sentences stay out). FLEURS has no speaker labels, so a speaker may occur in training and in the test.
- The added sentences have no syllable boundaries. The tone loss of `jtone` uses the clips that have them (the first 4,881 sentences).
- Noise, mixing and enhancement of the new clips as for the others. FLEURS sentences are now 36% of the clips and more than half of the words.
- Unchanged: arms, number of updates and all other settings, J1 to J4, the rule for proposing a gate, the expectations. The loss on the development clips is reported for VIVOS and FLEURS separately.

## Amendment 7 (2026-12-24 06:16 UTC): three training runs per arm
Written while the run of amendment 3 was under way on Kaggle and before any of its output was seen.

Why: with one training run per arm, the effect of an arm cannot be told from the luck of a run. J1, J3 and J4 are meant to support statements in the abstract.

- **Added:** all five arms are trained again with seeds 1 and 2. A seed sets the order of the training sentences (and with it which sentences are used clean, noisy or enhanced) and the first weights of the hidden layers of the gate. Everything else is unchanged. Whisper-large-v3 (secondary) is only run for seed 0.
- **J1 to J4 and the rule for proposing a gate** are answered with the mean of the three runs: the errors (J2: the correct tones) of each sentence are averaged over the runs, followed by the same bootstrap over sentences. "Below zero" and "above zero" now also need the same sign in each of the three runs; if the signs differ, the answer counts as "includes zero".
- The three single runs are reported next to the mean.
- If a run fails for technical reasons or the GPU quota is used up, the runs that exist are used and their number is stated.
- The bootstrap still covers the choice of sentences only. Three runs show whether a result is stable; they do not measure the spread between runs well.

## Amendment 8 (2026-12-24 09:37 UTC): a recogniser that reads both signals (two streams)
Written before any two-stream model was trained. Known at this time: the complete results of training runs 0 and 1 of amendment 3 (the learned gate is no better than the fixed mix; tuning on enhanced speech reduces the rise in WER without removing it; the tuned recogniser does best on the fixed 50% mix). Run 2 was still training.

Why: the gate of amendment 3 can only decide, per time frame and band, how much of each signal goes into one mixed signal. A recogniser that receives both signals may use them in any way. If it is not better than the fixed mix either, the recommendation "give the recogniser the mix" does not rest on how simple the gate was. If it is better, it is the method to propose.

Two arms with PhoWhisper-small, trained like the arms of amendment 3: same sentences, same noisy and DPDFNet2 versions, 1,000 updates of 16 clips, learning rate and schedule of `fte`, seeds 0, 1 and 2 under the rules of amendment 7. Half of the clips of a batch are clean (both streams receive the clean signal), half are pairs of a noisy signal and its DPDFNet2 output, as in `jfull`.
- **`dual`, early fusion:** the first convolution of the encoder reads the log-mel spectrograms of both signals (160 input channels instead of 80). Its weights start as half of the released weights for each stream, so at the start the model sees the mean of the two spectrograms.
- **`late`, late fusion:** each signal passes through the encoder (shared weights). A learned vector per stream, starting at zero (learning rate 1e-3), is added, and the decoder attends to the two sequences placed one after the other (3,000 positions). There are no other new weights. With the same signal in both streams this model is the single-stream model.

Nothing is tuned and no other variant is run; both arms are reported.

Test input: in the four noise conditions the pair (noisy, DPDFNet2); for clean speech the pair (clean, clean).

- **J5** (main question): WER of the two-stream recogniser minus WER of `fte` on the fixed 50% mix, which is the best input found for a tuned recogniser in amendment 3. Pooled over the four noise conditions, mean of the runs, bootstrap over sentences. Because two arms are tried, each interval is a 97.5% interval.
  - below zero, and negative in every run: a recogniser that reads both signals is better than the fixed mix. That arm is proposed as the method of the paper, and the abstract says so.
  - includes zero: reading both signals brings nothing beyond the fixed mix. The recommendation stays.
  - above zero: worse than the fixed mix.
- **J6** (is the second stream used, and does it pay?): for the same model, WER on (noisy, DPDFNet2) minus WER on (noisy, noisy); and WER on (noisy, DPDFNet2) minus WER of `ftn` on noisy speech, the question J4 asked of `jfull`. 95% intervals.
- Clean speech: WER on (clean, clean) minus WER of `ftn` on clean speech is reported; an interval above zero is named as a cost.
- The differences are also given for each noise condition (not registered as tests).
- Decoding: the library routine takes one encoder input, so `late` needs its own greedy decoder. Before training, this decoder is checked on the released model with one stream: on the 200 clips of the machine check it must give the same transcripts as the library routine, apart from at most 2 clips. If it does not, `late` is not trained and this is reported. `dual` is decoded with the library routine; if that routine refuses 160 input channels, the checked decoder is used instead and this is stated.

Expected beforehand: J5 includes zero for both arms; J6 below zero against (noisy, noisy) and against `ftn`.

Limits known beforehand: one recogniser, one enhancer, 1,000 updates. A null result does not rule out that longer training or a larger model would use two streams better.

## Amendment 9 (2026-12-24 10:52 UTC): the same question with four times the training
Written while training runs 0 and 1 of amendment 8 were still running on Kaggle; no output of any two-stream model had been downloaded or looked at. Known at this time: the results of amendment 3 (three runs).

Why: amendment 8 names its own limit, 1,000 updates. A reader can say that a recogniser needs longer to learn to use a second stream, and that the comparison with the fixed mix was decided by the short training. This amendment repeats the comparison with four times as many updates for every model in it.

Whether it runs depends on GPU hours that the project does not have on its Kaggle account this week (about 22 hours are needed). The project owner decides. The time of that decision, before or after the results of amendment 8 were known, is reported with the results. If it is not run, "1,000 updates" stays in the limits of the paper and nothing else changes.

- **Arms:** `ftn`, `fte`, `dual` and `late`, each trained from the released PhoWhisper-small with 4,000 updates of 16 clips (`VT_UP=4000`), seeds 0, 1 and 2. If `late` was not trained in amendment 8 because of the decoder rule, it is not trained here.
- **Unchanged:** the script, the 6,795 training clips and the way they are drawn (each clip is now seen about 9.4 times instead of 2.4), batch composition, learning rates, the form of the schedule (warm-up over the first tenth of the updates, then a straight line to zero), the test clips and test inputs, the bootstrap. All runs read the same files of training clips as amendment 3; if that is not possible on a second account and the clips have to be made again, this is reported.
- **J5 at 4,000 updates** (main question): as J5, with all four models at 4,000 updates: WER of the two-stream recogniser on (noisy, DPDFNet2) minus WER of `fte` on the fixed 50% mix, pooled over the four noise conditions, mean of the runs, a 97.5% interval for each arm, and the same three readings as in amendment 8.
- **J6 and clean speech at 4,000 updates:** as in amendment 8, against the models of this amendment.
- **What more training does** (reported, 95% intervals): for each model, WER at 4,000 updates minus WER at 1,000 updates on its own test input (`ftn` on noisy speech, `fte` on the 50% mix, `dual` and `late` on the pair), and the same on clean speech. An interval above zero is named as over-fitting to the training sentences.
- **What the paper may say:** a two-stream arm is called better than the fixed mix in the abstract only if its interval is below zero, with a negative difference in every run, at both amounts of training. If this holds at one amount only, both results are reported and the paper says that the outcome depends on the amount of training. If it holds at neither, the recommendation stays, now with "also after four times the training".
- Nothing is tuned, no other amount of training is tried, and all arms are reported.

Expected beforehand: J5 includes zero for both arms at 4,000 updates as well. `ftn` and `fte` change by less than one point of WER, because the released recogniser was already trained on most of these recordings; on the FLEURS sentences more training may fit the training sentences rather than help.

Limits known beforehand: the same recogniser, enhancer and training sentences. This is more passes over the same 12.9 hours of speech, not more data.

**Decision (2026-12-24 10:55 UTC):** the project owner decided to run this amendment. At that time no output of amendment 8 had been downloaded or looked at; its notebooks were still running. The GPU hours come from the Kaggle account of a second member of the project team. The training runs are split between the two accounts: same script, same GPU type, and the same files of training clips, test clips and models, copied unchanged into one notebook output that the second account reads (sizes and hashes are listed in `bundle_files.json`).

**A check added with the decision, before any run:** the script was extended for two streams after the `ftn` and `fte` runs of amendment 3. With the same seed, the loss on the development clips before training and the training loss of the first update of `ftn` and `fte` must agree with the runs of amendment 3 to three decimals (the schedules differ only in the size of the steps, so later losses differ). If they do not agree, the comparison of 4,000 with 1,000 updates for these two arms is reported with that reservation; the comparison between the four arms at 4,000 updates does not depend on it.

## Reading rules for amendments 8 and 9 (2026-12-24 12:20 UTC), fixed before any two-stream WER was computed
Independent reviews of the plan and of the analysis scripts found sentences in amendments 8 and 9 that can be read in more than one way. The readings are fixed here. Rules that can only remove a claim are marked "stricter".

What was known at this time: runs 0 and 1 of amendment 8 had ended and their raw files were stored in the repository (commits `6ceae10`, 11:26 UTC, and `78d6537`, 11:32 UTC). Seen from them: the decoder check, the seconds per update and the training loss that the notebook prints (at update 1,000: `dual` 0.094 and 0.099, `late` 0.067 and 0.070). No transcript had been opened; no WER, no development loss after training and no comparison with `fte` had been looked at. Run 2 was still training. `code/two_ana.py` and `code/long_ana.py` had only been run on stand-in data.

1. **Runs.** The rules of amendment 7 (mean of the runs, same sign in every run, runs that exist are used and their number is stated) also hold for amendment 9. Runs are paired by seed; a seed that is missing on one side is left out on both. A run of `late` that was not trained because of the decoder rule counts as a missing run and is reported as such. Stricter: "better" in the abstract needs all three seeds on both sides at both amounts of training. With two seeds a result is reported without that claim, with one seed the values are given without a call.
2. **One condition for the claim (stricter).** Amendment 8 says of an arm with J5 below zero: "That arm is proposed as the method of the paper, and the abstract says so." This is replaced by the condition of amendment 9: J5 below zero, and negative in every run, at both amounts of training. If the 4,000-update runs of an arm are not complete, the abstract does not call that arm better. If both arms pass, both are named and no choice is made between them, because it would be a choice on the test set.
3. **All nine combinations** of J5 at (1,000; 4,000) updates:
   - below, below: better than the fixed mix at both amounts.
   - below at one amount, includes zero at the other: better at one amount only, no claim in the abstract, wording as in rule 4.
   - below at one amount, above at the other: the same, and "worse at the other amount" stands in the same sentence.
   - includes zero at both: the recommendation stays, "also after four times the training".
   - above at one amount, includes zero at the other: the recommendation stays, and the arm is called worse than the fixed mix at that amount.
   - above, above: worse than the fixed mix at both amounts; the recommendation stays.
4. **"Depends on the amount of training" (stricter).** Amendment 9 says: "If this holds at one amount only, both results are reported and the paper says that the outcome depends on the amount of training." One interval without zero and one with zero do not show such a dependence. The paper therefore writes "found with X updates, not with Y updates", with both intervals. It uses the words "depends on the amount of training" only if the change of J5 from 1,000 to 4,000 updates has a 97.5% interval without zero and the same sign in every run. This change is reported in every case.
5. **Costs and over-fitting.** "An interval above zero is named as a cost" (amendment 8, clean speech) and "is named as over-fitting" (amendment 9) refer to the interval alone; the values of the runs are printed next to it. For benefits, both the interval and the same sign in every run are needed. If an arm is called better in the abstract and its interval on clean speech lies above zero at either amount, the abstract names the cost.
6. **A gain that comes from a weaker opponent.** J5 at 4,000 updates also falls below zero if `fte` gets worse with more training. The WER of the arm at 4,000 updates minus the WER of `fte` on the mix at 1,000 updates is therefore reported (97.5% interval). The paper writes "better after longer training" only if this difference is below zero as well, with the same sign in every run; otherwise it says that the recogniser on the fixed mix lost ground.
7. **What J5 below zero may be taken to show.** `fte` was tuned on clean, noisy and enhanced clips (5, 5 and 6 of 16; amendment 3 says "one third each") and never on the mix. The two-stream arms are tested on the kind of input they were tuned on and hear more clean speech (8 of 16). J5 below zero therefore means: better than giving the fixed mix to a recogniser tuned on clean, noisy and enhanced speech. "Because it reads both signals" also needs J6 against (noisy, noisy) below zero at the same amount of training, and amendment 10.
8. **Start check of amendment 9.** For every seed, each development loss before training and the training loss of the first update must differ by less than 0.0005 from the runs with 1,000 updates (`ftn`, `fte`: amendment 3; `dual`, `late`: amendment 8, added here). A failure puts the reservation on that arm, with seed and value.
9. **Intervals.** 97.5% for J5, its change (rule 4) and the difference of rule 6, because there are two arms. The claim in the abstract needs both amounts, so the two amounts need no further correction; a result at one amount only is not corrected for having two amounts, and this is said. J6, clean speech and "what more training does" are 95% intervals without correction.
10. **Reference.** It stays `fte` on the fixed 50% mix at the same amount of training, also if another model or input turns out to be lower. The expectation "less than one point" is judged on the pooled difference on the model's own input, and it is said whether the whole interval lies between -1 and +1. Values for VIVOS and FLEURS separately get intervals from the same bootstrap and are exploratory.
11. **Sources.** `two_stats.json` is the source for 1,000 updates, `long_stats.json` for 4,000 updates and all comparisons between the two amounts.

Technical notes, same time:
- The four notebooks of seeds 1 and 2 with 4,000 updates had not started. For them and for amendment 10 the script also stores the weights of the trained recognisers, prints the versions of the libraries and lets one arm go on if the other fails. On a small test set this changed no loss, no development loss and no transcript of any of the four arms (bit-identical).
- The loss scale of the half-precision training doubles after 2,000 updates without an overflow (library default). An overflow after that point skips one update of 4,000; it can be read from the log and would be reported.
- The list of files that the second account reads, with sizes and hashes, is `results/mechanism/long/bundle_files.json`. All 57 files have the same hashes as the files of the main account.

## Amendment 10 (2026-12-24 12:20 UTC): a control that is tuned on the mix itself
Written together with the reading rules above, with the same knowledge: no two-stream WER had been computed.

Why: rule 7. If J5 is below zero, the match between tuning and test could be the reason instead of the second signal. `jfull` (tuned together with its gate) is close to such a control at 1,000 updates; its difference from `fte` on the mix is known (+0.18 [-0.04, +0.41]). At 4,000 updates there is none.

- **Arm `ftm`:** like `fte`, but every batch has 8 clean clips and 8 clips of the fixed 50% mix of the noisy signal and its DPDFNet2 output, the composition of `jfull`, `dual` and `late`. Trained with 1,000 and with 4,000 updates, seeds 0, 1 and 2; same script, sentences, learning rate and schedule. Tested on clean and noisy speech, DPDFNet2 and the 50% mix.
- **J7:** WER of each two-stream arm on (noisy, DPDFNet2) minus WER of `ftm` on the 50% mix with the same amount of training; pooled, mean of the runs, 97.5% interval, rules 1 to 5.
- **Stricter condition for the abstract:** a two-stream arm is called better than the fixed mix only if J5 and J7 are both below zero, negative in every run, at both amounts of training. If J5 is below zero and J7 is not, the paper says that a recogniser tuned on the mix does as well with one signal.
- **Also reported (95% intervals):** `ftm` minus `fte`, both on the 50% mix, at both amounts: does it pay to tune on the mix itself? And `ftm` minus `ftn` on clean speech.
- J5 stays as registered. If GPU hours run out, rule 1 applies to `ftm` as well, and without J7 no two-stream arm is called better in the abstract.
- Nothing is tuned and all runs are reported.

Expected beforehand: J7 includes zero for both arms at both amounts; `ftm` minus `fte` is smaller than half a point and its interval includes zero.

## Addition to amendment 9 (2026-12-24 13:16 UTC): J3 with four times the training
Known at this time: all results of amendments 3 to 8 (among them J3 with 1,000 updates, +1.72 [+1.03, +2.42]) and of the replication. Not known: anything about the runs with 4,000 updates. Four of the six notebooks were running, none had ended, and no file of them had been downloaded.

Why: the paper says that tuning on enhanced speech reduces the harm of the enhanced signal but does not remove it. This rests on 1,000 updates. A reader can say that the recogniser needed longer.

- **J3 at 4,000 updates:** for `fte` with 4,000 updates, WER on DPDFNet2 output minus WER on noisy speech; pooled, mean of the runs, 95% interval. Above zero: four times the training does not remove the harm either. Including zero: the paper writes that the harm is found with 1,000 updates and not with 4,000. Below zero, and negative in every run: enhancement helps a recogniser that was trained long enough for it, and the abstract has to say so.
- **The mix against the enhanced signal at 4,000 updates:** `fte` on the 50% mix minus `fte` on DPDFNet2 output (95%). Below zero, and negative in every run: the advice to use the mix also holds after four times the training. Otherwise the advice is limited to 1,000 updates.
- The change of J3 from 1,000 to 4,000 updates is reported (95%). The same differences for `ftn` are printed as not registered.
- Nothing else changes, and nothing new is trained.

Expected beforehand: J3 stays above zero and close to its value with 1,000 updates; the mix stays better than the enhanced signal.
