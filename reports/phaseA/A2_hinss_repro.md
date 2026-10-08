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

## Arm 2 (Hinss-matched: average reference, extended-infomax ICA + ICLabel) — complete, n=87 subject-sessions per cell

| Task | Band | Split | Mean accuracy | SD | Target | Gap |
|---|---|---|---:|---:|---:|---:|
| n-back | theta | shuffled | 96.19% | 8.16 | 64.97% | +31.22 |
| n-back | theta | blocked | 95.74% | 9.20 | 64.97% | +30.77 |
| n-back | alpha | shuffled | 95.59% | 9.16 | 64.97% | +30.62 |
| n-back | alpha | blocked | 95.33% | 9.62 | 64.97% | +30.36 |
| MATB | theta | shuffled | 99.69% | 1.60 | 69.40% | +30.29 |
| MATB | theta | blocked | 99.68% | 1.64 | 69.40% | +30.28 |
| MATB | alpha | shuffled | 99.65% | 1.56 | 69.40% | +30.25 |
| MATB | alpha | blocked | 99.64% | 1.60 | 69.40% | +30.24 |

**Gate 2 FAILS decisively, for both tasks.** Gate 2's tolerance is +/-5 percentage points; the
actual gap is 30.2 to 31.2 points, six times the tolerance, in every one of the 8 cells. This is
Arm 2 - the arm Gate 2 actually judges, using Hinss et al.'s own stated cleaning approach (average
reference, extended-infomax ICA, ICLabel component rejection at >90% confidence).

**MATB is at ceiling**: 99.6-99.7% accuracy with SD of only 1.6 points - far tighter than n-back's
8-10 point SD, and essentially every one of the 87 subject-sessions near-perfectly classified.
That's a different character of result than "a somewhat-too-easy classification problem" - it
looks like near-total separability regardless of subject, which fits a CV-design explanation
(the comparison is always within one short, already-highly-structured recording) better than a
front-end defect, which would be expected to produce more variable failure across subjects.

**The gap is remarkably uniform**: +30.2 to +31.2 points across two very different tasks (n-back,
MATB), both bands, and both split types - a 1-point range across 8 cells that differ in task
design, number of trials, and signal characteristics. A front-end defect (wrong channels, wrong
units, mislabeled events) would plausibly produce inconsistent, task-dependent errors; a single
systematic evaluation-design factor applying equally to every cell - exactly what a CV-granularity
mismatch (B10's leading hypothesis) would produce - fits this uniformity better.

**Arm 2 scores even higher than Arm 1 on every comparable cell** (e.g., MATB ~99.7% vs. Arm 1's
~86%; n-back ~96% vs. Arm 1's ~83%), which argues against a cleaning-quality explanation: the more
faithfully Hinss-matched cleaning arm doing *better*, not worse, than the less-matched one is the
opposite of what a "this project's cleaning introduces excess information" story would predict.
Shuffled-vs-blocked gap stays tiny throughout (0.01-0.46 points) - not epoch-shuffling leakage at
any point in this table.

Logged as **Blocker B10** (`PROGRESS.md`), now complete across both arms and both tasks - a
definitive Gate 2 result, not contextual evidence. Per `PLAN.md`'s own rules (PLAN.md
rule 4; the plan's kickoff instruction to log a failed acceptance check and stop), **not deciding
unilaterally which A3 row/action applies** - the closest literal match ("Arm 1 and Arm 2 both
fail" -> "broader front-end problem... do not start Phase B") sits awkwardly against Gate 1
(physiology) having passed cleanly and against the failure direction (uniformly far above target,
not at/below chance, in both arms and both tasks) not resembling the kind of defect that row
anticipates. Stopping for my input.
