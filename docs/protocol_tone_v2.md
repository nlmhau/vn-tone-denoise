# Protocol for the improved tone classifier (written 2026-12-23, before any v2 result on the 500-sentence set exists)

Status of this analysis: **post hoc robustness check**. H1 was already confirmed with the classifier fixed in `protocol_500.md` (v1). This asks whether H1 survives a stronger classifier.

## What changes from v1
1. Syllable boundaries: forced alignment of the reference text on the clean audio with a Vietnamese wav2vec2 CTC model (v1: token timestamps of the zipformer recogniser, correctly recognised words only).
2. Training speech: v1 FLEURS training sentences plus VIVOS train (46 speakers; no speaker or sentence shared with the 500 test sentences).
3. Model: a small 1-D CNN over frame-level features in a +-0.4 s window around each syllable (v1: ExtraTrees on 53 summary features).
4. Scored syllables: every reference syllable that is a well-formed Vietnamese syllable (v1: only words the recogniser got right on clean audio).
Training noise recipe is unchanged: clean for every utterance; one third also get one random condition (environment or babble, 0 or 5 dB) as noisy, GTCRN and DPDFNet2. The 50/50 mix is not in training.

## Three input variants, all reported
- **A, prosodic:** F0 (semitones re utterance median), voicing, pitch strength, energy, harmonics-to-noise ratio.
- **B, spectral:** 40 log-mel bands, no pitch tracker. Tests whether the v1 effect is a pitch-tracker artefact.
- **C:** A and B together.

## Development and freezing
- Development set: 6 held-out VIVOS train speakers (3 female, 3 male) and the FLEURS dev/test sentences never used for v1 training. Architecture, epochs and class weighting are chosen on this set only.
- The 500-sentence set is scored **once**, after the three models are frozen. No change to the models afterwards.

## Reported on the 500 sentences
- Same H1 test as before: tone accuracy, GTCRN and DPDFNet2 minus noisy, pooled over the 4 noise conditions, paired bootstrap over sentences, 95% CI. For each of A, B, C.
- Secondary: per condition, per corpus, per-tone recall, 5-class accuracy with hoi and nga merged (the two are merged in Southern speech, which dominates VIVOS), clean accuracy, majority baseline.
- Ablation: v1 summary features and ExtraTrees on the new boundaries and the new training speech.
- Whatever the outcome, it is reported. If the variants disagree, that is the finding.

## Amendment (2026-12-23 20:58 UTC, before any v2 model exists and before the test set is scored)
- Training runs in two places: a 12-configuration grid on a Kaggle GPU (variants A, B, C; class weighting on/off; width 64/128) and, because the Kaggle API is rate limiting, a local CPU run of the three default configurations (no class weighting, width 64). Same code, same data, same seed.
- For each variant the model with the highest mean development accuracy over the four conditions (clean, noisy, GTCRN, DPDFNet2) among the configurations finished at freeze time is frozen.
- Freeze time: when the Kaggle grid finishes, or 21:45 UTC with whatever has finished, whichever comes first. The test set is scored once after that.

## Frozen models (2026-12-23 21:42 UTC, before the test set is scored)
The Kaggle grid finished at 21:40 UTC, before the freeze time. The local run had finished only variant A (mean 78.33), which is below the best Kaggle configuration for A. Frozen, by highest mean development accuracy per variant: **A_cw0_w128, B_cw0_w128, C_cw0_w128**.

Development set (6 held-out VIVOS speakers and 73 held-out FLEURS sentences; 68,820 scored syllable instances). Accuracy in %.

| Configuration | Mean of 4 | Clean | Noisy | GTCRN | DPDFNet2 | Macro recall, clean |
|---|---|---|---|---|---|---|
| A_cw0_w128 | 79.00 | 87.6 | 71.3 | 76.0 | 81.2 | 80.6 |
| A_cw1_w128 | 78.60 | 87.3 | 70.5 | 75.6 | 80.9 | 81.8 |
| A_cw0_w64 | 78.37 | 86.9 | 70.6 | 75.4 | 80.6 | 79.4 |
| A_cw1_w64 | 77.99 | 86.9 | 69.6 | 74.8 | 80.7 | 80.9 |
| B_cw0_w128 | 80.38 | 87.9 | 76.3 | 76.4 | 81.0 | 82.7 |
| B_cw1_w128 | 80.02 | 87.8 | 75.8 | 75.8 | 80.6 | 83.8 |
| B_cw0_w64 | 78.95 | 86.7 | 74.2 | 75.1 | 79.8 | 80.2 |
| B_cw1_w64 | 78.89 | 86.7 | 74.0 | 75.0 | 79.9 | 82.1 |
| C_cw0_w128 | 81.82 | 89.2 | 76.5 | 78.6 | 83.0 | 84.2 |
| C_cw1_w128 | 81.44 | 89.2 | 75.8 | 78.1 | 82.6 | 85.2 |
| C_cw1_w64 | 80.44 | 88.7 | 74.0 | 77.0 | 82.1 | 84.4 |
| C_cw0_w64 | 80.36 | 88.1 | 74.0 | 77.4 | 81.8 | 81.5 |

Note seen on the development set before scoring the test set: the gain from enhancement is smaller than with v1, and for the spectral variant B GTCRN gives no gain over noisy.

## Amendment 2 (2026-12-24 00:35 UTC): boundaries from the signal being scored. Written before running.
Why: in the scoring above, syllable boundaries come from an alignment of the reference text on the CLEAN recording and are reused for every version of the sentence. That isolates the effect of enhancement on the tone cues, but a system that only has the noisy recording cannot do this.

- Alignment: the same wav2vec2 CTC forced alignment with the reference text, now run separately on each of the 17 clips of each test sentence (and on the HarmoChrono clips, see `04_harmochrono.md`). Run on a Kaggle GPU; one clip at a time, no batching.
- Syllables: the same 7,883 syllables per clip set. If the alignment of a clip fails, all its syllables count as wrong.
- Models: the three frozen classifiers A, B, C. No retraining, no tuning. The ExtraTrees ablation is not repeated.
- Primary test: variant C, DPDFNet2 minus noisy, pooled over the four noise conditions, 95% bootstrap interval by sentence. The claim "enhancement helps a tone recogniser that only sees the noisy recording" is made only if the interval excludes zero.
- Also reported: GTCRN and the 50% mix; each noise condition; variants A and B; accuracy with clean boundaries next to accuracy with own boundaries; how far syllable centres move relative to the clean alignment (median and 90th percentile, per processing).
- Consistency check: the Kaggle alignment of the clean clips is compared with the local clean alignment.
- The text is still known. This is the setting of read speech and pronunciation assessment, not of open recognition.
- Note added 00:50 UTC, before any result: the alignment runs twice with the same code, on four local CPU processes and on a Kaggle GPU (`kaggle/align500_body.py`). The local run was too slow for the 10-minute rule, so the Kaggle output is used; if the local run also finishes, the two are compared.
