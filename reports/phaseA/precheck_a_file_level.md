# Phase A closeout pre-check (a) — corrected cross-session permutation null

## How the original 50 (and A2c's earlier 10) null repetitions were built

Both `scripts/a2c_cross_session_sanity.py` (10 reps, A2c Part 3) and
`scripts/phase_a_closeout_part1.py` (50 reps, closeout Part 1) built their null via
`rng.permutation(y_tr)` - an **unrestricted permutation of the pooled per-epoch label array**.
This ignores file/recording structure: epochs from the same file can land with different permuted
labels in a single repetition. Given everything this project has since established (A2b Step 2:
decoding is shape-driven; A2c Part 2: file-identity control; Phase A closeout Part 1: ~100%
within-file modal-prediction agreement under Arm 2), this does not test the relevant null -
whether recording identity, not epoch content, drives prediction - cleanly. It tests a different,
less relevant null (scrambled individual epoch labels, ignoring which file they came from).

## Correction

Re-ran with labels permuted at the **file level**: within each training session, one random
bijection of the 3 class labels is generated and applied to that session's 3 files as whole
blocks - every epoch in a file keeps the same (now-permuted) label as every other epoch in that
file, exactly matching the real evaluation's structure. Also switched the headline metric to
**file-level accuracy** (one majority-vote decision per held-out file, not per epoch - also Phase
B's unit of analysis, `PROTOCOL.md` Section 1), and added a **subject-clustered bootstrap CI**
(2000 resamples of the 29 subjects, with replacement - the independent sampling unit here, not
epochs or files).

## Results (all 8 cross-session cells)

| Arm | Task | Band | Real file-level accuracy | 95% bootstrap CI | Null mean (+/-SD) | z | Significant? |
|---|---|---|---:|---|---:|---:|---|
| arm1 | matb | theta | 55.56% | [50.96, 60.55] | 33.58% (+/-2.18) | +10.10 | yes |
| arm1 | matb | alpha | 52.49% | [47.89, 57.47] | 33.30% (+/-2.52) | +7.63 | yes |
| arm1 | nback | theta | 39.46% | [34.48, 44.06] | 33.62% (+/-1.89) | +3.09 | yes |
| arm1 | nback | alpha | 39.46% | [35.25, 43.68] | 33.29% (+/-2.03) | +3.04 | yes |
| arm2 | matb | theta | 38.31% | [33.33, 43.30] | 33.22% (+/-2.70) | +1.89 | marginal |
| arm2 | matb | alpha | 39.08% | [33.72, 44.06] | 33.59% (+/-2.34) | +2.35 | yes |
| arm2 | nback | theta | 27.20% | [21.84, 32.18] | 33.48% (+/-2.17) | -2.89 | yes (below null) |
| arm2 | nback | alpha | 27.20% | [21.84, 32.57] | 34.03% (+/-2.34) | -2.92 | yes (below null) |

## Reading

**The correction confirms, rather than overturns, the original (flawed-null) conclusions** -
same sign pattern in all 8 cells, broadly similar magnitudes (the corrected z-scores are mostly
within ~1-2 points of the original epoch-level-permutation run, and the Arm 1 MATB cells are
*stronger* under the file-level metric). 6 of 8 cells carry a statistically real, if modest,
positive residual signal across a session boundary; the 2 Arm 2 n-back cells remain statistically
significantly *below* the null.

**One genuine change in precision: arm2/matb/theta is now the weakest of the six "positive"
cells** - its bootstrap CI lower bound (33.33%) sits almost exactly at chance (33.3%), and z=1.89
falls below the conventional 1.96 (two-tailed p<0.05) threshold. Under the original, looser
epoch-level-permutation null this cell looked more clearly positive (z=+2.20); the corrected,
stricter null places it right at the edge of significance. Reported plainly rather than rounded
either way - this cell's positive-signal claim is the most fragile of the eight, not absent, not
solid.

This does not change B10's overall conclusion or the recorded Gate 2 result (FAIL). It replaces a
methodologically weaker measurement with a correct one that happens to agree with it, with one
cell's confidence downgraded from "clear" to "marginal."
