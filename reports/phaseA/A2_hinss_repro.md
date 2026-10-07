# A2 — Reproduction of Hinss et al. 2023's within-task classification result

Spec: 10-channel subset (F3, Fz, F4, FCz, C3, C4, CPz, P3, Pz, P4), FIR band-pass (theta 4-8 Hz /
alpha 8-12 Hz, run separately), per-epoch covariance (`pyriemann`, `oas`), Riemannian MDM, 5-fold
CV per subject+session, both shuffled-epoch (`StratifiedKFold`) and blocked (per-class contiguous
blocks) splits. Targets (Hinss et al. 2023, accuracy, mean over subjects/sessions): n-back 64.97
+/- 12.99%, MATB 69.40 +/- 12.50%.

## Arm 1 (this project's FASTER pipeline, 5s epochs, 250 Hz) — complete, n=87 subject-sessions per cell

| Task | Band | Split | Mean accuracy | SD | Target | Gap |
|---|---|---|---:|---:|---:|---:|
| n-back | theta | shuffled | 82.88% | 13.28 | 64.97% | +17.91 |
| n-back | theta | blocked | 82.03% | 13.61 | 64.97% | +17.06 |
| n-back | alpha | shuffled | 84.34% | 11.36 | 64.97% | +19.37 |
| n-back | alpha | blocked | 83.15% | 11.97 | 64.97% | +18.18 |
| MATB | theta | shuffled | 78.51% | 13.31 | 69.40% | +9.11 |
| MATB | theta | blocked | 78.23% | 13.22 | 69.40% | +8.83 |
| MATB | alpha | shuffled | 86.08% | 10.75 | 69.40% | +16.68 |
| MATB | alpha | blocked | 85.57% | 10.99 | 69.40% | +16.17 |

**Every cell sits above target** - by 8.8 to 19.4 points, well outside what the targets' own
between-subject SD (12.5-13.0 points) would explain at this sample size (n=87). **The
shuffled-vs-blocked gap is small everywhere** (0.2 to 1.3 points) - not the 8-12+ point signature
White et al. 2023 describe for epoch-level-shuffling leakage. So this isn't the kind of leakage
this project's split design was built to catch.

This is Arm 1 - this project's own FASTER cleaning, not Hinss et al.'s own pipeline (that's Arm
2, still preprocessing - see `PROGRESS.md`). Gate 2 is specifically about Arm 2's number, not
Arm 1's. But Arm 1 scoring this far *above* the original authors' own reported number, using
their stated classifier design (10-channel covariance + Riemannian MDM), on every task/band/split
combination, is itself informative: if a cleaning-arm difference were the main driver of any gap,
the less-matched arm would be the less likely one to *outperform* the original by this much.
Logged as **Blocker B10** (`PROGRESS.md`) - the leading candidate explanation is that "5-fold CV per
subject and session" doesn't mean what this project implemented (5-fold CV within one continuous
recording, evaluated separately per subject+session and averaged); Hinss et al.'s actual
evaluation may be a harder generalization test (e.g., across sessions or subjects) that a
within-recording blocked split doesn't capture, since even "blocked" folds here are still
chronologically close within one short (~5-7 minute) continuous recording.

## Arm 2 (Hinss-matched: average reference, extended-infomax ICA + ICLabel) — preprocessing in progress

Not yet available - background job still running (`data/cogbci/a2_arm2_preprocess.log`). Will be
added here once complete, along with the Gate 2 determination.
