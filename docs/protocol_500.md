# Protocol for the 500-sentence confirmation run (fixed before running)
Data: 350 VIVOS test sentences (19 speakers, balanced) + 150 FLEURS vi train-split sentences (recording SNR >= 32 dB, one per sentence). None used in the pilot.
Noise: ESC-50 environmental; 6-talker babble from FLEURS dev speakers. SNR 0 and 5 dB.
Processing: clean, noisy, GTCRN, DPDFNet2, 50/50 mix of DPDFNet2 and noisy.
Recognisers: Vietnamese zipformer (2025-04-20, int8), PhoWhisper-small (greedy, int8).
Tone: acoustic classifier trained in the pilot on FLEURS dev/test (multi-condition), unchanged; syllables aligned on clean audio.
Primary tests (pooled over the 4 noise conditions, paired bootstrap over sentences, 95% CI):
 H1 tone accuracy: GTCRN and DPDFNet2 above noisy.
 H2 WER: GTCRN and DPDFNet2 above noisy, for both recognisers.
 H3 WER: 50/50 mix below noisy, for both recognisers.
Secondary: per condition, per corpus, speaker-level bootstrap on VIVOS, errors by onset/vowel/coda/tone, per-tone recall.

Amendment (2026-12-23 17:53 UTC, before any result of this run was viewed): Whisper-large-v3 (float16, greedy, Kaggle T4 x2) is added as a third recogniser on the same 8,500 clips. H2 and H3 are reported for it as a robustness check, separate from the primary tests.
