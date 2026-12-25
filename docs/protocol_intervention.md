# Protocol for the interventions, pitch fidelity, unseen noise and natural noise (fixed before running)

Written 2026-12-25 03:28 UTC, after an independent review of the paper. The review made three main points: "clearer tones" had only been shown as higher accuracy of a classifier; the sentence that damage to tone is not the main reason for the higher word error rate (WER) went beyond the evidence, because nothing had been changed on purpose in the signal; and the classifiers had been trained with noise from the same recordings as the test noise. The tests below answer these points and four smaller ones.

What is known at this time: every result on the 500 sentences in `02_findings.md` (sections 1 to 19), the ViMD replication, and five pilots on development sentences (`results/intervention/pilot_dev.json`, Zipformer only, 32 to 198 sentences, none of the 500). The pilots shaped this design; their numbers are given next to each expectation. No signal described here has been made from any of the 500 sentences, except in rehearsals of the code with sentence 0.

One idea was dropped after the pilots and is not tested here: splitting the action of the enhancer into level, spectral envelope and harmonic fine structure, and applying only the harmonic part. On 40 easy sentences it looked harmless for the recogniser (WER 11.0 against 11.2 for noisy speech); on 198 sentences it was not (22.0 against 16.0, enhanced 23.2).

## Common rules
- Data, noise and conditions: the 500 sentences of `protocol_500.md`, environmental noise and babble at 0 and 5 dB, the stored clips of the main run. Main enhancer: DPDFNet2; GTCRN is reported next to it.
- Recognisers: Zipformer (int8, CPU), PhoWhisper-small (half precision), Whisper-large-v3 (half precision). Registered tests use the first two, as in H2 and H3; Whisper-large-v3 is reported next to them.
- All signals of one part are made and transcribed in the same notebook run, the untouched noisy and enhanced clips included, so that no difference comes from the machine.
- WER: errors divided by reference words, pooled over the sentences and the four noise conditions. A Vietnamese word here is one written syllable.
- Intervals: 95% percentile bootstrap, 5,000 resamples, seed 0. The unit drawn is the speaker for VIVOS (19) and the sentence for FLEURS (150; its recordings carry no speaker identity); all conditions and signals of a unit stay together. The bootstrap over sentences used so far is printed next to it.
- Multiple tests: two-sided bootstrap p-values (20,000 resamples) for every registered test of this file, Holm correction over all of them at 5%. A test is called met only if its interval lies on the predicted side of zero (or of the margin in part G) and it survives the correction. H1 to H3 of `protocol_500.md` are recomputed in the same way as a family of their own.
- Everything not marked as a registered test is an estimate and is described as such.

## Part A: which part of the syllable costs the words?
Boundaries of onset and rhyme come from the Montreal Forced Aligner (Vietnamese model 3.0.0) on the clean recordings: `results/intervention/regions_500.json`. The medial glide belongs to the rhyme; 96 of 7,977 words (foreign names, abbreviations) have no boundaries and count as "rest". Three regions partition each sentence: onsets (O), rhymes (R), rest (P: pauses and words without boundaries). Regions are exchanged with cross-fades of 10 ms.

Signals: the noisy clip with only some regions taken from the enhanced clip (all combinations of O, R, P); the same with M, the middle part of every rhyme that is as long as the onset of its syllable; the enhanced clip with M taken from the noisy clip; the enhanced clip with O, R or M taken from the clean recording, at the level the speech has in the mixture.

- **A1** (registered): noisy clip with enhanced onsets minus noisy clip, WER > 0, each recogniser.
- **A2** (registered): noisy clip with enhanced onsets minus noisy clip with M enhanced, WER > 0, each recogniser. Both signals have the same number of joins and the same amount of exchanged time.
- Estimates: how the rise in WER (enhanced minus noisy) divides over O, R and P (Shapley values over the eight combinations), next to their share of the time; share of the gap between enhanced and clean speech that is recovered by clean onsets, clean rhymes and clean M.

Expected from the pilot (32 sentences, 0 dB; noisy 25.6, enhanced 34.5): enhanced onsets 34.1, enhanced M 30.2, enhanced rhymes 31.6, rest 25.3. Onsets and rhymes each carry about half of the rise although onsets are about a third of the syllable; the effects do not add up. Clean onsets 20.1, clean rhymes 11.7, clean M 21.1.

Reading: if A1 and A2 are met for both recognisers, the paper may say that, for equal time, enhancing the onsets costs more words than enhancing the rhymes. If A2 is not met, it may not single out the onsets as the cause.

## Part B: is it the pitch?
Two ways of changing the voice without touching the rest:
1. Pitch alone (overlap-add resynthesis, Praat): the pitch contour of the signal itself (`pEE`, `pNN`, `pCC`), of the clean recording (`pEC`, `pNC`), or flat at the median of the clean recording (`pEF`, `pNF`, `pCF`). First letter: the signal (E enhanced, N noisy, C clean); second letter: the contour.
2. Source and envelope (WORLD vocoder): voice source (pitch, voicing, aperiodicity) and spectral envelope taken from the enhanced signal or from the clean recording (`wEE`, `wCE`, `wEC`, `wCC`; first letter the source, second the envelope).
In addition `pEEo` and `pECo`: `pEE` and `pEC` with clean onsets, so that pitch and onset can be restored together.

Check of the manipulation, before reading B2 and B3: the frozen classifier that sees only pitch, energy and voicing (variant A) must be more accurate on `pEC` than on `pEE`, and less accurate on `pEF` than on `pEE`. If not, B2 and B3 are not interpreted.

- **B1** (registered, sensitivity): `pEF` minus `pEE`, WER > 0, each recogniser. If a flat pitch did not matter to a recogniser, nothing could be learned from restoring the pitch.
- **B2** (registered): `pEC` minus `pNC`, WER > 0, each recogniser: enhancement still costs words when the noisy and the enhanced signal carry the same clean pitch contour. Estimate: the share of the rise that remains, (`pEC` - `pNC`) / (`pEE` - `pNN`).
- **B3** (registered): `wCE` minus `wEC`, WER > 0, each recogniser: the clean envelope brings back more words than the clean source.
- Estimates: share of the gap between enhanced and clean speech recovered by the clean pitch, the clean source and the clean envelope (Shapley values for the last two), and by clean onsets with and without the clean pitch. Note of 05:05 UTC, before any output of part B was looked at: the paper gives the share that the clean source or the clean envelope closes when it alone is replaced, because this follows from the WERs in the text and is the same measure as for pitch, onsets and rhymes; the Shapley values stay in `iv_stats.txt`.

Expected from the pilots (0 dB): `pEE` 35.8, `pEC` 34.2, `pEF` 59.9 (32 sentences); `pNN` 21.7, `pNC` 20.1, `pNF` 45.7 (40 other sentences); `wEE` 36.0, `wCE` 29.9, `wEC` 8.4, `wCC` 6.5. So all three are expected to be met, with a few percent of the gap recovered by the pitch, about a fifth by the source and nearly all by the envelope.

Reading: the paper may say that damage to pitch does not explain the rise in WER only if the check, B1 and B2 are met for both recognisers and the lower end of the interval of the remaining share is above one half. Known limits: overlap-add cannot repair voicing that the analysis misses; the vocoder itself costs words on noisy speech (pilot: 32.3 against 20.1), so source and envelope are exchanged only between the enhanced signal and the clean recording.

## Part C: is the pitch of the enhanced signal closer to the clean recording?
Trackers: CREPE (full model, 20 ms steps, no smoothing over time) and Praat (autocorrelation, 10 ms, the settings of the tone features). Reference frames: inside a syllable, voiced in the clean recording, and the two trackers agree on the clean recording within half a semitone. Every tracker is compared with its own track of the clean recording.
- **C1** (registered): share of reference frames within 50 cents of the clean pitch, CREPE, enhanced minus noisy > 0, for GTCRN and for DPDFNet2.
- **C2** (registered): the same with Praat (without its voicing decision).
- Estimates: voicing decision errors, gross pitch errors (more than 20%), correlation of the contour within a syllable, error of the harmonics-to-noise ratio; the same for HarmoChrono and the 50% mix; the difference between the two trackers.

Expected from eight development sentences (Praat): 81% noisy, 88% GTCRN, 96% DPDFNet2.

Reading: only if C1 and C2 are met for an enhancer may the paper say that its output carries pitch closer to the clean recording. No listening test is done, so nothing is said about what listeners hear.

## Part D: noise that the classifiers have not met
The classifiers of the main run saw noise from the same ESC-50 recordings (307 of 307) and the same FLEURS development recordings (361 of 361) as the test. Here they are trained again with noise that shares no recording, no noise class and no talker with the test: other ESC-50 classes, and babble from VIVOS recordings that are not training sentences (the noise made for amendment 3 of `protocol_mechanism.md`). A twin with the old noise uses the same sentences, the same recipe and the same seeds (0, 1, 2). Recordings of the FLEURS development split are left out of both.
Models: tone A, B, C trained on clean and noisy speech; tone C trained also on enhanced speech; onset, vowel, coda (variant B) trained on clean and noisy speech.
- **D1** (registered): tone C, clean and noisy training, unseen noise, mean of the three seeds: accuracy on enhanced minus noisy test clips > 0, for GTCRN and for DPDFNet2.
- **D2** (registered): the share of the loss through noise that DPDFNet2 recovers, tone (B) minus onset (B), > 0.
- Estimates: the gain with the old noise minus the gain with the new noise; every seed on its own; variants A and B; vowel and coda.

Expected: D1 and D2 met, with gains somewhat smaller than with the old noise. If D1 is not met for an enhancer, the claim that its output is easier to classify is withdrawn for unseen noise.

## Part E: what does the recogniser itself decide?
Linear probes show what can be read from the encoder, not what is used. Here PhoWhisper-small chooses between minimal pairs: given the correct words to the left, it scores the correct syllable against the same syllable with every other tone, and against the same rhyme and tone with every other onset. Only syllables that occur in the training transcripts of the tone classifiers compete. The score is the log-probability of the syllable followed by the first token of the next correct word (or the end of the text). A choice is correct if the correct syllable has the highest score. A silent input gives the accuracy that comes from the context alone.
- **E1** (registered): accuracy of the onset choice, DPDFNet2 minus noisy, < 0.
- **E2** (registered): change of the tone choice minus change of the onset choice, DPDFNet2 minus noisy, > 0.
- Estimates: change of the tone choice, next to the change of the tone classifier C on the same words; the same for GTCRN and the 50% mix; the mean margin between the correct syllable and its best competitor.

Expected: E1 and E2 met; a change of the tone choice near zero.

## Part F: how loud must the noise be?
The 500 sentences with the same noise at 10, 15 and 20 dB (the noise is recovered exactly from the two stored mixtures), unprocessed, GTCRN, DPDFNet2 and the 50% mix; Zipformer, PhoWhisper-small and the frozen tone classifier C.
- **F1** (registered): rise in WER through DPDFNet2 at 0 dB minus the rise at 20 dB > 0, each recogniser.
- Estimates: the effect on WER and on tone accuracy at each level; the value that the SNR estimator of `protocol_500.md` gives at each level, to place the natural recordings on the same scale.

Reading: this shows whether weak noise alone would explain the small effects on natural recordings. It cannot separate the level of natural noise from its kind.

## Part G: the 75% mix on the second corpus
On the 500 sentences the 75% mix does not differ from noisy speech, but for Whisper-large-v3 the interval is wide (-1.8 to +1.6). Test on the 300 ViMD recordings with added noise (four conditions), on which the 75% mix has never been run.
- **G1** (registered, non-inferiority): WER of the 75% mix minus noisy speech below +1.0 point, i.e. the upper end of the 95% interval below +1.0, for each of the three recognisers. For Whisper-large-v3 the WER of a sentence is capped at 100% (it sometimes repeats itself without end); the raw WER is printed too. The margin was chosen now, after the results on the 500 sentences were known and before any on ViMD.

Reading: "does no harm" is used only for recognisers that meet G1.

## Part V: natural recordings with real background sound
Data: the test split of ViCocktail (Nguyen et al., arXiv:2506.04635; 1,167 clips of 36 speakers from 20 YouTube videos, transcribed by hand; the authors describe background sound such as other talkers and environmental noise). Only its labels, clip lengths and an estimate of the noise level have been looked at. The data card names no licence: no audio and no transcript is stored in this repository, only error counts per clip.
All clips with at least 5 words are used, nothing is added. Signals: unprocessed, GTCRN, DPDFNet2, 50% mix. Unit of the bootstrap: the video (20).
- **V1** (registered): WER, DPDFNet2 minus unprocessed, > 0, Zipformer and PhoWhisper-small.
- Estimates: the 50% mix minus unprocessed; Whisper-large-v3; the third of the clips with the lowest SNR estimate; a bootstrap over clips.

Expected: a small rise, possibly not separable from zero with 20 videos.

## Part H: is it only the level? (added 03:47 UTC, before any result of parts A to G and V existed)
The review asks for control of energy between the mixes. Facts from the stored clips: the enhanced signals are aligned with the noisy ones (lag 0 samples in all but one clip), and nothing in the main run was normalised in level; the enhancers lower the speech itself (median gain -3.6 dB for GTCRN, -1.1 dB for DPDFNet2), so signals differ in loudness as well.
Signals, each scaled to the same root-mean-square level (-26 dB relative to full scale, no clipping because samples stay in floating point): noisy, GTCRN, DPDFNet2, 50% mix, 75% mix, and the two halves of the 75% mix from amendment 5 of `protocol_mechanism.md` (three quarters DPDFNet2 plus a quarter of only the speech, or only the noise, of the noisy clip). 500 sentences, four conditions, Zipformer and PhoWhisper-small (half precision).
Estimates, no registered test: every difference of the main run and of amendment 5, at equal level next to the original level.
Reading: a difference whose interval stays on the same side of zero at equal level is not explained by loudness. If one does not, the text says so.

## Addition for HarmoChrono (exploratory, written 05:00 UTC)
Written after parts G and H and the Zipformer half of part V had been read, and before any output of parts A, B, C, D, E or F was looked at. Parts A and B use DPDFNet2 (registered) and GTCRN (exploratory). To see whether their answer also holds for the third enhancer of the paper, the key contrasts are repeated with the output of HarmoChrono as the enhanced signal, for Zipformer and PhoWhisper-small on the same 500 sentences and four conditions: onsets against an equally long part of the rhymes (as A1 and A2), the rise in WER when both signals carry the clean pitch contour and the share of the rise that remains (as B2), and clean source against clean envelope (as B3). The signals are made by the same code.
No registered test is added. The text may say that a finding also holds for HarmoChrono only if the interval lies on the predicted side for both recognisers (for B2 also: lower end of the remaining share above one half); otherwise it says that it does not hold, or that it is not clear.
Note of 06:41 UTC, written after the HarmoChrono results had been read (the share of the rise that remains with the clean pitch is not clear for this enhancer: lower ends of the intervals 34% and 46%) and before any output of part B was read: for GTCRN the same share, (`pGC` - `pNC`) / (`pGG` - `pNN`), is computed too, and the paper extends the finding on pitch to GTCRN only if the lower end is above one half for both recognisers. This is exploratory.

## What is not done
No listening test: it needs native listeners. No new field recordings. No further recogniser or enhancer is added. Nothing is tuned on the 500 sentences, on ViMD or on ViCocktail.

## Details of parts E, F, G and V, fixed 03:35 UTC before their first run
Parts A to D were started at 03:28 UTC; no output of any of them has been looked at. The code of the parts below (`kaggle/extra_body.py`, `code/minpairs.py`) has been rehearsed with one sentence of the 500, two clips of ViCocktail and two recordings of ViMD.
- **E.** Words: the 7,977 reference words; scored are well-formed syllables with at least one rival. Rivals come from the 3,723 syllables of the 5,198 training transcripts: same onset, vowel and coda with another tone, or same vowel, coda and tone with another onset; `d` and `gi` sound alike and never compete. Both ways of placing the tone mark (hòa, hoà) are scored and added. The correct text is given as PhoWhisper writes it: lower case, no commas, a full stop at the end, which closes the last word. Seventeen signals per sentence (clean, and noisy, GTCRN, DPDFNet2, 50% mix in four conditions) and silence. The scores come from one decoder pass per sentence in which every rival sees only the correct words to its left; on a test sentence they equal the ordinary decoder to four decimals.
- **F.** The noise is recovered from the two stored mixtures of a sentence (0 and 5 dB, same noise): checked on one sentence, 10.0, 15.0 and 20.0 dB. The rise at 0 dB for F1 comes from the stored transcripts of the main run (Zipformer) and of the mechanism run (PhoWhisper-small, half precision); the new levels are transcribed on another machine, which matters little for differences between signals of the same level.
- **G.** 75% mix = three quarters DPDFNet2 plus one quarter noisy, from the stored clips of the replication run. Noisy speech is transcribed again in the same run, by all three recognisers.
- **V.** Revision `6a42aa56` of the data set. 1,160 of 1,167 clips have at least 5 words. Every clip is scaled to a peak of 0.5. There is no gender label: the pitch range of the tone features is that for men if the median pitch of the unprocessed clip (Praat, 75 to 500 Hz) is below 165 Hz, that for women otherwise, the same for all signals of a clip. Syllable boundaries come from forced alignment on the unprocessed clip, as in part N of `protocol_replication.md`; tone accuracy is an estimate, not a registered test. English words are written in Vietnamese spelling in the labels and count as errors for every signal alike.

## Notes on how the runs were carried out
- **Clips of parts F and V were made twice** (noted 05:22 UTC). Zipformer transcribed them on the machine that made them. For PhoWhisper-small and Whisper-large-v3 the same script made the clips again in a second set of notebooks, because the first output could not be passed on in time. Check: 4,032 clips of part F (168 sentences) and 2,320 clips of part V (580 recordings) were transcribed by Zipformer on both machines; all 6,352 pairs of transcripts are identical. The Zipformer numbers are those of the first run.

## Part S: is it the enhancer that damages the envelope, and which part of its action helps the tone? (committed 08:44 UTC, before these signals were made from the 500 sentences, except in two rehearsals of the code)
*Added at 08:54 UTC, while the notebooks were running and before any result was seen (the first version of this heading and of this note gave the times 08:50 and 09:05, read off no clock; the commit times are the right ones):* to test the code, the signals of one sentence of the test set (number 0) had been made and transcribed twice before this part was written. Their transcripts were used only to see that every step ran; the design was changed once between the two rehearsals (clean source with the signal's own envelope instead of an exchange of aperiodicity), because WORLD gives noisy and enhanced speech almost the same aperiodicity at 16 kHz, not because of any transcript.
Written after every result above was known and the paper had been revised with them. An independent read of the revised paper found a gap in the argument: B3 compares the enhanced signal with the clean recording. The clean envelope closes 95% of that gap, but the gap contains the damage done by the noise as well as the damage done by the enhancer. So B3 does not show where the enhancer's own damage lies, although the text said so.

What stood in the way in part B was that the vocoder costs words on noisy speech (32.3 against 20.1 in a pilot). Three more pilots on development sentences show the reason: WORLD analyses pitch and voicing of the noisy signal badly. With pitch and voicing of the clean recording it costs nothing (22.8 against 23.2, 40 sentences). This makes a direct test possible.

**Signals** (500 sentences, the stored clips, four conditions; DPDFNet2 unless said otherwise):
1. *Clean source, own envelope.* The voice source of the clean recording (pitch, voicing, aperiodicity; WORLD) with the spectral envelope of the noisy signal (`xN`), of the enhanced signal (`xE`), and of the clean recording (`xC`). The envelope is measured with the clean pitch track in every signal, so nothing but the envelope differs. Also `vN`, `vE`: only pitch and voicing from the clean recording, aperiodicity and envelope of the signal itself.
2. *The enhancer's gain in two parts.* Per frame and frequency bin, the log gain (enhanced over noisy magnitude) is split by its cepstrum at 1.9 ms: a broad part (level of the frame and smooth shape over frequency) and a fine part (harmonics and other narrow detail). Each part alone is applied to the noisy signal, with the phase of the noisy signal: `gEB`, `gEF`; both together as a check, `gEA`.
3. The clean source with the envelopes of `gEB` and `gEF` (`xEB`, `xEF`).
The same for GTCRN (`G`) and HarmoChrono (`H`), exploratory. Recognisers as in part B; Whisper-large-v3 hears the DPDFNet2 signals only. Tone accuracy: the frozen classifiers, on the signals of point 2. The work is split over two notebooks by blocks of ten sentences; all signals of a sentence are made and transcribed in the same notebook.

**Registered tests** (three, with their own Holm correction at 5%; the correction over all 29 tests of this file is printed next to it; the unit is the speaker, as above):
- **S1**: `xE` minus `xN`, WER > 0, Zipformer and PhoWhisper-small. With a completely clean voice source in both signals, the enhanced envelope costs more words than the noisy envelope.
- **S2**: tone accuracy (classifier C), `gEF` minus `gEB`, > 0. The fine part of the gain helps the tone more than the broad part.

**Estimates**: (a) the share of the rise in WER that the envelope alone reproduces, (`xE` - `xN`) / (`E` - `N`); (b) the change in WER when a signal gets the clean source, for `N`, `E`, `gEB`, `gEF`; (c) WER of the broad and of the fine part alone minus noisy; (d) the share of the gain in tone accuracy that each part alone gives, (`gEF` - `N`) / (`E` - `N`); (e) all of this by type of noise, and for the other two enhancers; (f) `vE` minus `vN`; (g) the cost of the vocoder on clean speech.

**Reading, fixed now:**
- The paper may say that enhancement damages the spectral envelope, and that this alone costs words, only if S1 is met for both recognisers. It may say that this accounts for *most* of the rise only if the lower end of the interval of share (a) is above one half for both. If S1 is not met for one of them, the paper says that the place of the enhancer's own damage remains open, and B3 is described as covering noise and enhancement together.
- The paper may say that the gain in tone accuracy comes from the fine part of the gain only if S2 is met and the lower end of the interval of share (d) is above one half for the fine part. If the fine part alone raises the WER of either recogniser (interval above zero), the same sentence has to say so.
- If an effect is found in one type of noise only, the text says which.

**Expected**, from the development sentences (0 dB, Zipformer; `pilot_dev.json`, p2 to p7): `N` 23.2, `E` 29.1; `xN` 22.8, `xE` 27.2 (40 sentences; all of the difference from babble, in environmental noise the enhanced envelope was slightly better); broad part alone 22.1, fine part alone 22.0, noisy 16.0, enhanced 23.2 (198 sentences), so each part alone costs about as much as both together; with the clean source `gEB` 29.3 becomes 29.0, `gEF` 27.7 becomes 25.5; tone accuracy C 71.2 noisy, 84.9 enhanced, 86.0 fine part alone, 74.7 broad part alone (40 sentences). S1 and S2 are expected to be met; that the fine part alone costs words too is expected as well. For PhoWhisper nothing is known.

**Known limits.** At 16 kHz WORLD describes aperiodicity by a single value per frame, so noise between the harmonics is hardly represented in the source, and a clean source also means clean harmonics. The recognisers read log-mel energies, which blur harmonics; that the envelope matters to them is no surprise, the question is how much of the enhancer's damage it carries. The split of the gain at 1.9 ms is a convention; it was fixed in the first pilot and has not been tuned.

**How it was carried out** (written after the results, 10:40 UTC). Two notebooks, blocks 0, 2, 4, ... and 1, 3, 5, ... of ten sentences; all 500 sentences, 47,000 clips each for Zipformer and PhoWhisper-small and 23,000 for Whisper-large-v3, none missing. All three registered tests are met. Applying the rules above: S1 is met for both recognisers, but only babble shows the effect, so the paper says "in babble"; the share of the rise is not shown to be most of it; the gain in tone accuracy comes from the fine part, which also raises WER, and the paper says so in the same sentence. Not foreseen: in environmental noise the clean source itself raises the WER of the noisy signal, which makes the comparison there less telling. `gEA` differs from the output of DPDFNet2 not only in phase: the gain is also kept above -50 dB (`results/intervention/gain_check.json`).

## Part T: answers to a second review (committed 11:40 UTC, before any signal of T1 or T2 was made from the 500 sentences, except in rehearsals of the code with sentence number 0, and before any analysis of T3 to T5 was computed)
A second independent review, of the paper with parts A to S, asks: how selective are the interventions, since resynthesis may change more than the one property it is meant to change; is the cost of a flat pitch contour the cost of losing the tones, since a flat contour also removes the melody of the sentence; does the onset result depend on where in the rhyme the equally long stretch lies, on errors of the forced alignment, on the kind of consonant and on the local signal-to-noise ratio; are the two tasks of part E equally hard; which invented closing lines of Whisper-large-v3 are new. It also notes that after enhancement the classifiers trained with old and with unseen noise are equally accurate (part D), and asks for a direct test.

What is known at this time: every result above, among them the accuracies of part D (tone C, natural training, noisy clips 62.2% with old and 58.7% with unseen noise; DPDFNet2 71.4% and 71.5%) and the summary of part E in `pairs_items.npz` (the correct syllable against its best rival). Not yet looked at: the scores of single rivals, word errors by kind of consonant or by local SNR, and which clips carry an invented line with and without enhancement. Nothing of T1 and T2 has been piloted, so most expectations are open.

### T1. Where the exchanged stretch lies (new signals)
As in part A: the noisy clip with one stretch per syllable taken from the DPDFNet2 clip, cross-fades of 10 ms; 500 sentences, four conditions, Zipformer and PhoWhisper-small only; everything is transcribed in the same run as `N`, `E`, `rEO` and `rEM`, which are made again.
- `rEOa`, `rEOb`, `rEOc`, `rEOd`: the onset stretch moved by -20, -10, +10 and +20 ms, its length unchanged (an aligner that sets both boundaries too early or too late).
- `rES`, `rEL`: the first and the last part of the rhyme, each as long as the onset of the syllable (`rEM` is the middle part; if the rhyme is shorter than the onset, all three are the whole rhyme). These stretches overlap when the rhyme is shorter than twice the onset.
- **T1** (registered): the mean WER of the four moved stretches minus the WER of `rEM` > 0, each recogniser.
- Estimates: each moved stretch minus `rEM` and minus `rEO`; `rEO` minus `rES`, minus `rEM`, minus `rEL`; the same by type of noise.

Reading, fixed now. The paper may say that the onset result holds when the boundaries are moved by up to 20 ms only if T1 is met for both recognisers and every one of the four moved stretches has a positive estimate against `rEM` for both; otherwise it says at which shift it does not hold. It may say that for equal durations the onset is the most costly stretch of the syllable only if `rEO` minus `rES`, minus `rEM` and minus `rEL` all have intervals above zero for both recognisers. If the interval of `rEO` minus `rES` reaches zero or lies below it for a recogniser, the paper says that the first part of the rhyme (the transition from the consonant into the vowel) costs as much as the onset, and the sentence "for equal durations, onsets cost more than rhymes" is narrowed to the stretches for which it holds.
Expected: T1 met. For `rES` and `rEL` nothing is known.

### T2. Which movement of the pitch do the recognisers need? (new signals)
B1 shows that a flat contour costs words; a flat contour removes the tones and the melody of the sentence together. Here the contour of the clean recording (Praat, voiced frames, log Hz) is split: its slow part is the mean over the voiced frames within half a second on either side (one second in all, about four to five syllables); the fast part is the rest. Overlap-add as in part B, on the DPDFNet2 clip and on the clean recording: `pES`, `pCS` carry the slow part only; `pED`, `pCD` the fast part around the median of the contour. In the same run: `pEC`, `pEF`, `pCC`, `pCF` again. The window of one second is fixed now and is not tuned.
Check of the manipulation: the frozen classifier A (pitch, energy and voicing only) must be less accurate on `pES` than on `pEC`, and more accurate on `pED` than on `pES`. If not, T2 is not interpreted.
- **T2** (registered): `pES` minus `pEC`, WER > 0, each recogniser: without the fast movement words are lost, although the melody of the sentence is kept.
- Estimates: the share of the cost of a flat contour that is already there without the fast movement, (`pES` - `pEC`) / (`pEF` - `pEC`); `pED` minus `pEC`, the cost of losing the slow part only; the same on the clean recording.

Reading, fixed now. The paper may say that the recognisers need the fast movement of the pitch, which carries the tones, only if the check and T2 are met for both recognisers; that most of the cost of a flat contour comes from it only if the lower end of the interval of the share is above one half for both. Otherwise it says that the cost of a flat contour cannot be assigned to the tones. Whatever the outcome: part B changes the pitch contour, not every cue to tone. Voice quality (the glottalised tones), duration and intensity are left as they are in each signal, and the paper has to say so.

T1 and T2 are four registered tests with their own Holm correction at 5%; the correction over all 33 tests of this file is printed next to it. Units and intervals as in the common rules.

### T3. How selective are the interventions? (measurements, no test)
Sample: every fifth of the 500 sentences (100 sentences, 400 noisy clips). The signals of parts A, B and S are made again from the stored clips by the same code (`ivlib.py`) on a local CPU. Measures between two signals of a clip, over the 10-ms frames inside syllables:
- *pitch*: among the frames that are voiced in the clean recording, the share in which the two signals differ by more than 50 cents or only one of them is voiced (Praat, autocorrelation, the pitch range of the speaker's gender as in the tone features);
- *voicing*: the share of frames with a different voicing decision;
- *envelope*: mel-cepstral distance in dB (25-ms windows, 40 mel bands up to 8 kHz, coefficients 1 to 12, so without the level);
- *level*: the absolute difference of the root-mean-square level in dB;
- *periodicity*: the absolute difference of the mean harmonics-to-noise ratio in dB (Praat, cross-correlation) over the frames voiced in the clean recording.
For every intervention, the pair of signals that should differ in one property is measured (`pEE` and `pEC`, `pNN` and `pNC`, `pEE` and `pEF`; `wEE` and `wEC`, `wEE` and `wCE`; `xN` and `xE`), and next to it a yardstick: the pair whose difference the experiment is about, processed in the same way (`pNN` and `pEE` for the pitch signals; `wEE` and `wCC` for the vocoder signals; `N` and `E` for part S). For part A the samples outside the exchanged stretches and their cross-fades are compared with the noisy clip directly.
Reading, fixed now: a change in a property that should stay is called small if its mean is below a quarter of the mean of its yardstick. The paper may say that an intervention changes one property only if every such change is small; otherwise it names what else changed. The intended change is reported in the same table (for example the pitch distance to the clean recording before and after). The full table goes into the supplement.

### T4. Minimal pairs with equal chance (the stored scores of every rival of part E; exploratory)
E1 and E2 compare a choice among up to five other tones with a choice among many more onsets, on partly different words. The scores of all rivals were stored by the run of part E. Now:
- *two-way choice*: for a word and a kind of rival, the share of its rivals that score lower than the correct syllable; the mean over words. Chance is 50% for both kinds, whatever the number of rivals;
- (a) all words of part E; (b) only words that have rivals of both kinds; (c) as (b), only rivals written with as many tokens as the correct syllable; (d) as (b), only rivals that occur at least as often as the correct syllable in the training transcripts.
Estimates: accuracy on noisy and on DPDFNet2 clips for tone and for onset, the change, and the change for tone minus the change for onset with its interval; the number of rivals and of tokens per kind.
Reading: the paper keeps the sentence that the choice of the onset suffers more than the choice of the tone only if this difference of changes has an interval above zero in (b), (c) and (d); otherwise it says in which comparison it does not.

### T5. Further exploratory analyses of stored results
- (a) *Part D.* Accuracy of the tone classifier trained with old noise minus that of its twin trained with unseen noise (C, natural training, mean of three seeds; multi-condition next to it), on noisy clips and on the clips of each enhancer, with intervals.
- (b) *Onsets by kind of consonant and by local SNR.* A reference word counts as lost by a signal if it is right in the transcript of `N` and wrong in that of the signal, as won back in the opposite case (alignment of `ana.py`); net loss per 100 words for `rEO` and `rEM`, Zipformer and PhoWhisper-small, (i) by class of the onset (stops p b t đ c k tr ch th q, fricatives ph v x s d gi r kh g gh h, nasals m n nh ng ngh, lateral l, no onset: the classes of `mech_extra.py`), (ii) by local SNR of the exchanged stretch: energy of the speech (the clean recording at its level in the mixture) over energy of the noise (mixture minus speech) inside the stretch; terciles over the onset and middle stretches of all words and conditions together; within each tercile, net loss with the onset stretch minus net loss with the middle stretch. If this difference stays above zero in every tercile for both recognisers, the lower SNR of the onsets does not explain A2; if it vanishes, the paper says that it does.
- (c) *Invented closing lines* (ViCocktail, Whisper-large-v3): clips with such a line only without enhancement, only with DPDFNet2, and with both; the number of videos they come from; whether the hand-made transcript of any such clip contains a line of this kind.
None of this is a registered test.
