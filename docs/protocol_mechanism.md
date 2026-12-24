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
