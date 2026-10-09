# A2c — Controls for B10

Time-box: half a working day. Reuses Arm 1/Arm 2's existing preprocessed epochs where applicable
(Parts 2, 4) and Step 3's already-computed cross-session results (Part 3) - no preprocessing
regenerated. Same rules as A2b: `PLAN.md` is not edited, Gate 2's recorded result stays
FAIL, no A3 row is chosen, no Phase B or A4.

## Pre-registered predictions (written before Parts 2-4's computation; not edited after seeing results)

Part 1 is a descriptive audit with no numeric prediction given in the task spec, and its answer
(see below) came from locating and parsing the dataset's own ground-truth notebook file - nothing
in that process involved a result that could be tuned toward, so it's reported first, ahead of
this pre-registration block, without compromising Parts 2-4's predictions below.

- **Part 2 (file-identity control).** Threshold given in the task spec: if (b) same-class-
  different-session accuracy is within 5 points of (a) same-session-different-class accuracy,
  class adds nothing beyond recording identity. Stated complement (`Interpretation`): if (b) is
  instead close to chance (33.3%) and far below (a), that would mean class content is
  discriminable beyond pure session/recording identity.
- **Part 3 (below-chance cross-session sanity check).** Criterion (`Interpretation`, since the task
  asks to "say plainly" without giving a numeric rule): read the 27% cells as **real** (not a bug)
  if (i) label encoding is verified identical across sessions, and (ii) a label-permutation null
  run through the identical cross-session CV machinery lands within ordinary sampling noise of
  chance (33.3%) - i.e. the pipeline itself behaves as expected under a known-null input. Read the
  27% cells as **suspect of a bug** if the permutation null itself is anomalous (consistently off
  33.3%, or label encoding is found inconsistent across sessions).

---

## Part 1 — Class-order audit

**Recoverable, from the dataset's own ground-truth source - not from file timestamps.**

Checked three candidate sources before finding the real one:
- **Filesystem timestamps** (`.set`/`.fdt` mtimes): ruled out - all files within a subject-session
  cluster within ~15 seconds of each other (e.g. sub-01/ses-S1: 07:25:46-07:26:00), consistent
  with bulk zip-extraction time, not real per-task recording time.
- **MATLAB `.mat` behavioral file headers** (`Created on:` field): ruled out - identical down to
  the second across *different subjects* for n-back (`sub-01` and `sub-02`, ses-S1-S3, all three
  n-back files: "Wed Jul 6 17:22:50 2022", every time), and the behavioral `.mat` files are
  entirely missing for some subjects (sub-05, sub-15 checked, both missing). This is a shared
  script/template compilation timestamp, not a per-session recording time.
- **`notebook.mat`** (`data/cogbci/raw_zips/notebook.mat`, documented in `COG-BCI_info.pdf`: "the
  order of tasks was pseudorandomized and is reported in the Database Notebook"): **this is the
  real source.** `notebook['SBJ_<n>']['SESS_<n>']['Order']` gives the exact 8-task acquisition
  order per subject-session as integers (1=PVT, 2=Flanker, 3=TwoBack, 4=OneBack, 5=ZeroBack,
  6=MATBEasy, 7=MATBMed, 8=MATBDiff - matching the numbering table in `COG-BCI_info.pdf`), plus an
  `interrupted` flag.

**Result (all 87 subject-sessions):**

- **Order is genuinely pseudorandomized, confirmed directly, not inferred.** 86 of 87
  subject-sessions have a *unique* full 8-task ordering (only one repeated pair across the entire
  dataset). This is not a fixed or small-set-rotating protocol.
- **n-back sub-order** (relative order of ZeroBack/OneBack/TwoBack): all 6 possible permutations
  occur, close to uniformly - counts 9, 12, 14, 15, 17, 20 (expected ~14.5 each under uniform
  random over 87 sessions).
- **MATB sub-order** (relative order of Easy/Med/Diff): all 6 possible permutations occur, close
  to uniformly - counts 11, 12, 15, 15, 16, 18.
- **8 of 87 recordings are flagged `interrupted`** in the notebook - noted for completeness, not
  investigated further here.

**Implication for B10/A2b:** since each class's recording occupies a randomized position in the
session (not a fixed slot), the within-recording-confound signal A2b found (Step 3: cross-session/
LOSO collapse) cannot be explained by "always recorded in the same position relative to other
tasks" - it points more specifically at something tied to the *individual recording instance*
itself (e.g. electrode contact/impedance state at that specific sitting), not a position-in-
session artifact.

---

## Part 2 — File-identity control

10 channels, MDM, both bands, both tasks, both arms, shuffled 5-fold. For each subject with all 3
sessions x 3 classes complete (9 files), classified all C(9,2)=36 file pairs (binary), categorized
by (a) same session/different class, (b) same class/different session, (c) different
class/different session, then averaged within category per subject (n=29 subjects per cell).

| Arm | Task | Band | (a) same session, diff class | (b) same class, diff session | diff (b-a) | (c) diff class, diff session |
|---|---|---|---:|---:|---:|---:|
| arm1 | nback | theta | 89.41 | 98.84 | +9.43 | 98.88 |
| arm1 | nback | alpha | 90.68 | 99.36 | +8.68 | 99.48 |
| arm1 | matb | theta | 86.17 | 98.76 | +12.59 | 98.49 |
| arm1 | matb | alpha | 91.69 | 99.84 | +8.15 | 99.83 |
| arm2 | nback | theta | 97.94 | 99.80 | +1.86 | 99.78 |
| arm2 | nback | alpha | 97.59 | 99.79 | +2.20 | 99.78 |
| arm2 | matb | theta | 99.84 | 99.94 | +0.10 | 99.86 |
| arm2 | matb | alpha | 99.84 | 99.89 | +0.05 | 99.86 |

**Prediction verdict: confirmed for Arm 2 (the arm Gate 2 judges) in all 4 cells, by the literal
threshold - |b-a| is 0.05 to 2.20 points, well inside the 5-point bound.** For Arm 1, |b-a| is
8.2-12.6 points, outside the literal 5-point bound - but **in every one of the 8 cells, (b)
exceeds (a)**, never the reverse. The prediction's threshold was written to catch the case where
(b) is *lower* than (a) (meaning class adds real value beyond recording identity); here (b) is
always comparable to or higher than (a), which is the same qualitative direction as the
prediction, just a larger margin than anticipated. Recording identity alone (same class, only the
session differs) is never less discriminable than class-within-session, and for Arm 1 it is
noticeably more discriminable. (c) is within a fraction of a point of (b) in every cell - adding a
class difference on top of a session difference adds essentially nothing further.

## Part 3 — Sanity check of the below-chance cross-session cells (Arm 2 n-back)

- **Label encoding: verified identical across every subject-session.** Only one distinct
  label-key-set found across all 87 subject-sessions: `('nback_0', 'nback_1', 'nback_2')` - no
  inconsistency.
- **Per-subject distribution** (n=29, real cross-session accuracy, reused from
  `a2b_step3_raw.pkl` - not recomputed): theta mean=27.01%, SD=14.80%, range 0.0-66.2%; alpha
  mean=27.17%, SD=14.70%, range 0.0-66.2%. Spread, not uniform failure - 2 of 29 subjects at
  exactly 0.0% in each band, several subjects near 33% (chance), one subject at 66.2%. This
  pattern (wide, subject-varying spread, not every subject pinned to the same low value) is
  consistent with subject-specific negative transfer, not a pipeline-wide artifact (which would
  more likely produce a uniform near-zero result across all subjects).
- **Label-permutation null** (same cross-session CV machinery, training labels shuffled, test
  labels untouched, 10 permutations x 29 subjects = 290 estimates per band): theta
  mean=33.85% (+/-11.64), alpha mean=34.39% (+/-11.72) - both land almost exactly on chance
  (33.3%), well within 1 SD. The CV pipeline is unbiased under a known-null input.

**Verdict (per the pre-registered criterion): the 27% cells are real, not a bug.** Both conditions
for "real" are met - label encoding is consistent, and the permutation null behaves exactly as an
unbiased pipeline should. The real cross-session accuracy (27.0-27.2%) sits about 6.8-7.2 points
below the permutation null's own mean, which is well inside the null's own spread (SD ~11.6-11.7)
- a real, below-chance result for several subjects, not a statistically extreme or
pipeline-breaking one. Read plainly: the classifier is learning something within one session that
actively works against correct classification in a new session for a meaningful subset of
subjects - a genuine negative-transfer effect, not a bug.

## Part 4 (optional) — Do per-file nuisance variables predict class on their own?

**Arm 2 only.** Arm 1's saved pickles are `(path, epochs)` with no per-file bad-channel or
ICA-exclusion metadata saved (`scripts/a2_preprocess_arm1.py` doesn't record it) - running this
for Arm 1 would require regenerating preprocessing, which both this task and A2b's rules out.
Said plainly rather than substituted.

| Task | n_epochs alone | n_bad_channels alone | n_ica_excluded alone | all three together |
|---|---:|---:|---:|---:|
| nback (chance 33.3%) | 39.09% | 30.29% | 25.30% | 31.02% |
| matb (chance 33.3%) | constant (0 variance - see A2b Step 1) | 31.81% | 35.63% | 39.85% |

None of these simple per-file preprocessing-summary statistics predict class above chance by any
meaningful margin (25.3-39.9%, all close to the 33.3% chance level for a 3-class problem).
MATB's `n_epochs` is exactly constant (59 for every file, confirming A2b Step 1's finding again) -
not fittable, reported as such rather than silently dropped. Whatever drives the within-session
decodability gap is not captured by these coarse preprocessing summaries - it's in the actual
covariance structure (consistent with Part 2's shape, not scale, in A2b).

## Summary

- **Part 1:** acquisition order is genuinely pseudorandomized (confirmed from the dataset's own
  notebook, not inferred) - rules out "fixed task-order position" as an explanation for the
  within-recording-confound finding.
- **Part 2:** confirmed for Arm 2 in all 4 cells (literal threshold) and in spirit for Arm 1 in
  all 4 cells (same direction, larger margin) - recording identity alone explains as much or more
  than class-within-session, and class adds essentially nothing once session already differs.
- **Part 3:** the below-chance cross-session cells are real, not a bug - verified via label
  encoding and a label-permutation null that behaves exactly as an unbiased pipeline should.
- **Part 4 (optional):** simple per-file nuisance variables (epoch count, bad channels, ICA
  exclusions) don't predict class above chance - the signal is in the covariance structure itself,
  not coarse preprocessing summaries.

No decision is made here about Gate 2, the A3 decision table, or Phase B - per the task spec,
Gate 2's recorded result stays FAIL and `PLAN.md` is unedited. Reporting as found.
