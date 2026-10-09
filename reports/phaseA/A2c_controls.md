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

*(Parts 2-4 follow below as each completes.)*
