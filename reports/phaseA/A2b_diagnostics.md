# A2b — Diagnostics for B10 (why A2's accuracy sits ~30 points above Hinss et al.'s target)

Time-box: 1 working day. Reuses Arm 1 and Arm 2's existing preprocessed epochs - no preprocessing
is regenerated here. This is a diagnostic pass, not a Gate 2/A3/Phase B decision: per the task
spec, Gate 2's recorded result stays FAIL, no A3 row is chosen, and `PLAN.md` is not
edited.

## Pre-registered predictions (written before any computation below; not edited after seeing results)

Thresholds below are `Interpretation` (the task author's), not derived from any source paper.

- **P1 (global amplitude drives decoding):** log-trace-only accuracy is within 5 points of the
  full MDM accuracy already measured in `A2_hinss_repro.md`, **and** MDM on trace-normalized
  covariances drops by more than 10 points relative to that same full-MDM baseline.
- **P2 (within-recording confound drives decoding):** cross-session accuracy and LOSO accuracy
  each fall more than 10 points below the blocked within-session number already measured in
  `A2_hinss_repro.md`.

Both, either, or neither prediction may be supported by the results below - this file reports
which, without drawing a conclusion about Gate 2, A3, or Phase B.

---

## Step 1 — Epoch audit

Full detail: `reports/phaseA/A2b_step1_epoch_audit.md`. Key findings:

- **Each class is a separate continuous recording file**, for both tasks (n-back:
  zeroBACK/oneBACK/twoBACK.set; MATB: MATBeasy/med/diff.set). Any classifier result unavoidably
  conflates class-of-interest with recording-of-origin - there is no within-file split available.
- **MATB's annotated task region spans essentially the entire file** (start/end margins 0.0-0.2%
  across the 5-file sample checked per label) - tighter even than n-back's (0.5-4.6%, consistent
  with B8's earlier n-back-only check). Fixed-length epoching is not pulling in meaningful
  non-task dead time for either task.
- **Arm 2 has zero epoch-timing gaps** (0/522 rows) and **exactly 59 epochs for every single one
  of the 261 MATB subject-session-label rows** (min=max=59, zero variance) - Arm 2 has no
  bad-epoch rejection step by design, so this reflects the raw files' own near-identical MATB
  block durations (~299.1-299.6s each), not a processing artifact. Arm 1 has epoch-timing gaps in
  403/522 rows (FASTER's bad-epoch rejection creates irregular spacing) and correspondingly more
  epoch-count variance.
- Both arms fall slightly short of Hinss et al.'s own 60-epochs-per-class figure for MATB (59 vs.
  60, a 1-epoch difference, present in every MATB row for both arms) - a minor discrepancy, not
  investigated further here.

## Step 2 — Feature ablation

10 channels, both bands, both tasks, both arms, shuffled and blocked 5-fold. `trace_lda`: a
single feature (log of the per-epoch covariance's trace) classified with LDA. `trace_normalized_mdm`:
full MDM on covariances each divided by their own trace (removes overall power, keeps only shape).
Compared against the full-MDM numbers already measured in `A2_hinss_repro.md` (not recomputed).

| Arm | Task | Band | Split | Full MDM | trace_lda | diff | trace_norm_mdm | diff |
|---|---|---|---|---:|---:|---:|---:|---:|
| arm1 | nback | theta | shuffled | 82.88 | 56.47 | -26.41 | 79.12 | -3.76 |
| arm1 | nback | theta | blocked | 82.03 | 56.05 | -25.98 | 78.70 | -3.33 |
| arm1 | nback | alpha | shuffled | 84.34 | 49.36 | -34.98 | 82.67 | -1.67 |
| arm1 | nback | alpha | blocked | 83.15 | 48.86 | -34.29 | 81.34 | -1.81 |
| arm1 | matb | theta | shuffled | 78.51 | 55.75 | -22.76 | 71.94 | -6.57 |
| arm1 | matb | theta | blocked | 78.23 | 55.65 | -22.58 | 71.43 | -6.80 |
| arm1 | matb | alpha | shuffled | 86.08 | 56.11 | -29.97 | 79.41 | -6.67 |
| arm1 | matb | alpha | blocked | 85.57 | 56.00 | -29.57 | 79.24 | -6.33 |
| arm2 | nback | theta | shuffled | 96.19 | 84.25 | -11.94 | 97.08 | +0.89 |
| arm2 | nback | theta | blocked | 95.74 | 84.08 | -11.66 | 96.95 | +1.21 |
| arm2 | nback | alpha | shuffled | 95.59 | 84.51 | -11.08 | 96.35 | +0.76 |
| arm2 | nback | alpha | blocked | 95.33 | 84.41 | -10.92 | 96.30 | +0.97 |
| arm2 | matb | theta | shuffled | 99.69 | 88.03 | -11.66 | 99.82 | +0.13 |
| arm2 | matb | theta | blocked | 99.68 | 87.96 | -11.72 | 99.81 | +0.13 |
| arm2 | matb | alpha | shuffled | 99.65 | 88.18 | -11.47 | 99.76 | +0.11 |
| arm2 | matb | alpha | blocked | 99.64 | 88.08 | -11.56 | 99.75 | +0.11 |

(n=87 subject-sessions per cell for every row above.)

**P1 verdict: not supported, in any of the 16 cells.** The first half of P1 (trace-only within 5
points of full MDM) fails everywhere - trace-only is 10.9 to 35.0 points *below* full MDM, i.e.
the single-scalar power feature is informative (always far above the 33.3% chance level) but
leaves most of full MDM's accuracy unexplained. The second half (trace-normalized MDM drops more
than 10 points) also fails everywhere - Arm 1 drops only 1.7-6.8 points, and **Arm 2 does not
drop at all** (trace-normalized MDM is +0.1 to +1.2 points *higher* than full MDM on every Arm 2
cell). Global power/amplitude is not what's driving decoding, especially for Arm 2 - removing it
entirely costs nothing. Whatever MDM is keying on is almost entirely in the covariance's **shape**
(spatial/correlation structure), not its scale.

## Step 3 — Splits that break recording identity

10 channels, full (non-ablated) MDM, both bands, both tasks, both arms. Cross-session: 3-fold
rotation per subject (train on 2 sessions pooled, test on the 3rd), n=29 subjects. LOSO: train on
28 subjects' pooled (all-session) epochs, test on the held-out subject, n=29 folds. Chance = 33.3%.
Compared against the blocked within-session baseline already measured in `A2_hinss_repro.md`.

| Arm | Task | Band | Blocked baseline | Cross-session | Drop | LOSO | Drop |
|---|---|---|---:|---:|---:|---:|---:|
| arm1 | nback | theta | 82.03 | 39.13 | 42.90 | 36.70 | 45.33 |
| arm1 | nback | alpha | 83.15 | 39.51 | 43.64 | 36.51 | 46.64 |
| arm1 | matb | theta | 78.23 | 48.20 | 30.03 | 44.43 | 33.80 |
| arm1 | matb | alpha | 85.57 | 48.39 | 37.18 | 44.07 | 41.50 |
| arm2 | nback | theta | 95.74 | **27.01** | 68.73 | 36.16 | 59.58 |
| arm2 | nback | alpha | 95.33 | **27.17** | 68.16 | 36.16 | 59.17 |
| arm2 | matb | theta | 99.68 | 38.18 | 61.50 | 42.53 | 57.15 |
| arm2 | matb | alpha | 99.64 | 39.04 | 60.60 | 42.53 | 57.11 |

(n=29 held-out units per cell for every row above - subjects for cross-session, subjects for LOSO.)

**P2 verdict: strongly supported, in all 8 of 8 cells, by a wide margin.** The threshold was
">10 points" below the blocked baseline; the actual drops are 30.0 to 68.7 points - three to seven
times the threshold, in every cell, both tasks, both bands, both arms. **Two Arm 2 n-back
cross-session cells (bold above) land at or below chance** (27.0-27.2% vs. 33.3%), meaning
whatever the classifier learned within one session actively fails to transfer to a new session of
the same subject, not merely "doesn't help." Cross-session and LOSO never exceed 48.4%,
regardless of which of the 16 within-session cells in `A2_hinss_repro.md` started 30+ points
above target - the within-session number's magnitude has no visible relationship to how well it
generalizes.

## Summary

- **P1 (global amplitude): not supported.** Scale/power carries some real signal on its own
  (trace-only is always well above chance) but explains only a fraction of within-session
  accuracy, and removing scale entirely costs Arm 2 nothing at all.
- **P2 (within-recording confound): strongly supported, uniformly, by 3-7x the threshold.**
  Whatever lets MDM separate classes within one continuous recording - and Step 2 says it's
  shape, not scale - does not generalize across sessions or subjects. Combined with Step 1's
  structural finding (each class is its own recording file), this is consistent with the
  classifier learning something tied to the individual recording instance (hardware/reference/
  impedance idiosyncrasies, or a genuine but highly recording-specific physiological state) rather
  than a reusable, subject-general load signature.
- No decision is made here about what this means for Gate 2, the A3 decision table, or Phase B -
  per the task spec, Gate 2's recorded result stays FAIL and `PLAN.md` is unedited.
  Reporting these results as found, for my review.
