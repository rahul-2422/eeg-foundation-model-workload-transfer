# Phase A closeout, Part 1 — per-file assignment check and file-level permutation comparison

Reuses Arm 1/Arm 2's existing epochs - no preprocessing regenerated. Covers all 8
(arm x task x band) cross-session cells, not just the previously-flagged Arm 2/n-back ones.
N_PERM=50 repetitions per cell (`Interpretation`, calibrated directly against measured per-operation
timing - see `PROGRESS.md` - to finish in a reasonable time with 2-way memory-bound parallelism).

## Per-file modal-prediction fraction

For each held-out cross-session test file (one session's one class - a separate recording), the
fraction of its epochs assigned the same (modal) predicted label, whether or not that label is
correct.

| Arm | Task | Band | n files | Mean modal fraction | Median | Min | % files >=90% |
|---|---|---|---:|---:|---:|---:|---:|
| arm1 | matb | theta | 261 | 77.46% | 79.66% | 34.48% | 34.9% |
| arm1 | matb | alpha | 261 | 80.25% | 84.48% | 34.48% | 40.6% |
| arm1 | nback | theta | 261 | 79.16% | 81.97% | 37.50% | 37.5% |
| arm1 | nback | alpha | 261 | 78.38% | 83.33% | 41.27% | 37.5% |
| arm2 | matb | theta | 261 | 99.71% | 100.00% | 64.41% | 99.2% |
| arm2 | matb | alpha | 261 | 99.81% | 100.00% | 74.58% | 99.2% |
| arm2 | nback | theta | 261 | 99.76% | 100.00% | 54.69% | 99.6% |
| arm2 | nback | alpha | 261 | 99.79% | 100.00% | 62.12% | 99.6% |

**For Arm 2, almost every held-out file (99%+) gets nearly all of its epochs (median 100%)
assigned the identical predicted label** - even though this is a cross-session test (the model has
never seen that specific recording). The classifier is not making epoch-by-epoch content
judgments; it is assigning each unseen file to a single prototype almost as a block, correct or
not. This is a direct, file-level demonstration of the recording-fingerprint mechanism A2b/A2c
inferred indirectly (shape-driven decoding, session-identity as discriminable as class). Arm 1
shows the same pattern, weaker (median 80-84%, ~35-41% of files at >=90%) - consistent with Arm 1's
greater per-epoch heterogeneity (FASTER's bad-epoch rejection leaves a less uniform epoch set per
file than Arm 2's unrejected fixed count - see A2b Step 1).

## File-level permutation comparison (distribution of means, not pooled individual-subject SD)

A2c Part 3 compared the real cross-session mean against the **pooled SD of individual
(subject x repetition) permutation points** (~11.6-11.7 points) - a looser comparison. This
computes the actual **sampling distribution of the 29-subject mean itself** under the null: 50
independent full repetitions of the experiment, each giving one 29-subject-mean data point, so the
spread reflects averaging over 29 subjects (shrinks by roughly sqrt(29), consistent with the
~1.5-2.4 point SDs below vs. the earlier ~11.6-11.7).

| Arm | Task | Band | Real mean | Null-of-means mean (+/-SD) | Real percentile | z |
|---|---|---|---:|---:|---:|---:|
| arm1 | matb | theta | 48.20% | 33.21% (+/-1.60) | 100.0% | +9.37 |
| arm1 | matb | alpha | 48.39% | 33.42% (+/-1.52) | 100.0% | +9.86 |
| arm1 | nback | theta | 39.13% | 33.59% (+/-1.57) | 100.0% | +3.53 |
| arm1 | nback | alpha | 39.51% | 33.61% (+/-0.93) | 100.0% | +6.37 |
| arm2 | matb | theta | 38.18% | 33.22% (+/-2.25) | 96.0% | +2.20 |
| arm2 | matb | alpha | 39.04% | 33.37% (+/-2.40) | 100.0% | +2.36 |
| arm2 | nback | theta | 27.01% | 33.24% (+/-1.68) | 0.0% | -3.70 |
| arm2 | nback | alpha | 27.17% | 33.13% (+/-2.03) | 0.0% | -2.94 |

**This sharpens, not contradicts, A2c Part 3's "real, not a bug" verdict - with more precision
than the pooled-SD comparison could offer:**

- **6 of 8 cells show a small but statistically genuine *positive* residual signal** (z=+2.20 to
  +9.86, real mean at the 96th-100th percentile of the null). In absolute terms these accuracies
  (38-48%) are still far below within-session accuracy and far from Hinss et al.'s target - but
  they are not pure noise either: something does survive a session boundary, just not nearly
  enough to explain within-session accuracy or to reach the published target.
- **The 2 Arm 2 n-back cells are not merely "low" - they are statistically significantly *below*
  what the null produces** (z=-3.70, -2.94, real mean at the 0th percentile of 50 null
  repetitions). A2c's individual-level comparison correctly ruled out a pipeline bug but
  characterized 27% as "within 1 SD of the null, not extreme" - that comparison used the wrong
  denominator (individual-subject-level noise, not the mean's own sampling distribution). Under
  the correct comparison, this is a **real, reliable negative-transfer effect**, not an
  unremarkable low draw: whatever the model learns in-session for n-back Arm 2 specifically
  reproducibly works *against* correct classification in a new session.

Both results reuse the real per-subject accuracies already in `a2b_step3_raw.pkl` (for the
modal-fraction file-breakdown's companion accuracy figures) and extend the permutation design
first used in `a2c_cross_session_sanity.py`, run here across the full 8-cell matrix.
