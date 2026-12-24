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
