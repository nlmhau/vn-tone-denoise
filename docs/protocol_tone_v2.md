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
