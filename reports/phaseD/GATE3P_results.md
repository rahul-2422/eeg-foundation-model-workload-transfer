# Gate 3P results: frozen-FM LOSO smoke tests on COG-BCI and STEW (2026-10-16)

Design and criteria: `GATE3P_prereg.md` (fixed before any probe result). Scripts: `scripts/gate3p_smoke.py`, `scripts/gate3p_report.py`; raw per-subject results
`reports/phaseD/gate3p_<task>_*.pkl`. CPU only (GPU driver mismatch). AUC is the per-held-out-subject ROC-AUC (macro one-vs-rest for T1), mean over subjects and over 3 seeds.
Native normalization is primary; per-epoch z-score is the shared sensitivity check. Crit. 1 = negative control (rep mean within 0.5 +/- 0.05), 2 = seed stability
(SD <= 0.02), 3 = pretrained beats random-init (mean difference > 0 and paired Wilcoxon p < 0.05), 4 = best pooling >= plain spectral reference minus working threshold.

## Verdict (dated entry, 2026-10-18; my decision): Gate 3P = PASS with documented exceptions
The readings below are mine; measured facts from this repository are marked "measured".

**Criterion 1, REVE on STEW with mean pooling (negative control 0.553): FAIL as written; does not block.** Reading:
- 0.553 sits at the 95.4th percentile of REVE's own 100-repetition null, inside its two-sided 95% range (97.5th percentile of the triplet null 0.562). (measured)
- About one crossing of a fixed band is expected by chance across the 24 T1 to T3 cells. (Check, measured on the four STEW mean-pooling nulls: the chance of a 3-repetition mean outside
  0.45-0.55 is 0.056 + 0.020 + 0.005 + 0.017 = 0.098 one-sided, so about 0.2 crossings over those four cells, i.e. about 5% per cell, or about 1.2 over 24 cells at that rate; the nulls for T1 and T3 were not computed.)
- The excursion traces to one unbalanced repetition (13 of 34 subjects flipped), and the flat-pooling cell on the same embeddings passes (0.540). (measured: the 0.643 repetition is the 13-of-34 one. Flip imbalance by itself
  predicts about 0.58 for that repetition from REVE's true per-subject AUCs, so imbalance accounts for most but not all of its excess over 0.5; across the 100 repetitions the correlation of repetition mean with imbalance is +0.41.)
- No leakage is indicated: folds are subject-disjoint by construction, and the mean of REVE's 100 repetitions is 0.503.
The control design and the gate rule were not changed.

**Criterion 3.** Pre-registered wording (`GATE3P_prereg.md`, Gate 3P criteria, item 3): "Pretrained beats random-init control for each model under at least one pooling: mean (pretrained - random) AUC > 0 with
paired Wilcoxon p < 0.05 across subjects (seed-averaged). Otherwise the failure is explained, not hidden."
**Finding: BIOT's pretrained weights give no benefit over random initialization in 7 of its 8 task-by-pooling cells** (T1-T4, mean and token-flatten); the exception is T3 with flat pooling (+0.027, p = 0.0017).
So BIOT fails criterion 3 on T1, T2 and T4. This is consistent with its channel-embedding mismatch; it is not proven by this data (no matched-channel BIOT run exists).
CBraMod with token-flatten pooling is at or below random init on every task but passes with mean pooling.

**CBraMod parameters.** Not a gate failure. Checkpoint verified as the authors' official release and bit-identical in braindecode's copy; 4.92M as released, the paper reports 4.0M; details in `PROTOCOL.md` Section 17 correction
and `PROGRESS.md`, Blocker B13. No missing or unexpected keys, so no escalation on that point.

**Seeds: 3 seeds accepted as a deviation from Gate 3's 5.** Pretrained-probe seed SD is 0.010 or less in every cell (criterion 2), below every working minimum detectable difference (T1 0.0552, T2 0.0928, T3 0.0552, T4 0.0161).
(measured: including random-init cells, the largest seed SD per task is T1 0.0096, T2 0.0345, T3 0.0169, T4 0.0066, each still below that task's working threshold.)

**Infrastructure.** Epochs are now stored as float32 and memory-mapped (`scripts/epoch_store.py`, `data/epoch_store/`; verified identical to the original loader), so two workers share the page cache and fit in memory.
After the reboot CUDA works (RTX 4060 Laptop, torch 2.14 / CUDA 13.0). A REVE forward pass on the GPU matches the CPU embeddings: max relative difference 4.9e-7 in fp32 (stated tolerance 1e-3, test `test_gpu_matches_cpu`);
the other three models differ by at most 1.5e-5. Gate 3P itself was run on CPU, before the GPU was available, and was not recomputed.

**Documented exceptions to PASS:** criterion 1 (REVE/STEW/mean) as above; criterion 3 (BIOT, and CBraMod flat); 3 seeds; CBraMod 4.92M vs 4.0M (B13); CPU-only runs.

## Dated note (2026-10-18): solver tolerance and the flat-pooling AUCs
The flat (token-flatten) pooling AUCs in this document came from sklearn's default, early-stopped L-BFGS solver (about 15 iterations when features outnumber samples). Measured on STEW REVE-flat folds, the converged solution changes fold AUCs (for example 0.632 vs 0.693, 0.762 vs 0.823; `reports/phaseE/PHASE_E_implementation_notes.md`, item 1). **The Gate 3P verdict is unchanged.** No Phase E claim may rest on a direct comparison with these flat-pooling numbers.

## Summary reading (applied as pre-registered; no tuning)
- **Escalation, criterion 1: REVE on STEW with mean pooling, negative-control mean 0.553 (reps 0.51, 0.64, 0.51), above the 0.55 limit.** The excursion is one repetition
  (0.643). In that repetition 13 of 34 subjects had their labels flipped instead of about 17, and a classifier that learned the real signal then scores about
  0.58 on that split by construction (predicted from REVE's own per-subject true AUCs); the observed 0.64 is 0.06 above that prediction, so imbalance explains most but
  **not all** of it. The other STEW cell of REVE (flat pooling, 0.540, reps 0.53, 0.63, 0.46) shows the same repetition-1 excursion but stays inside 0.5 +/- 0.05; every other model/task/pooling cell is
  inside it too (LaBraM flat on STEW 0.532, whose single rep 0.58 is also an imbalance repetition). The independent-coin-flip control has a sampling SD of about 0.04 per repetition on tasks with strong signal (STEW), so criterion 1 as written is noisy there.
  A balanced-flip control (exactly half the subjects flipped) would be the lower-variance design; **not adopted without your decision** because it changes the
  pre-registered control.
- **Criterion 2 (seed stability):** met everywhere (SD <= 0.010).
- **Criterion 3 (pretrained > random init under at least one pooling):** met by LaBraM and REVE on all three tasks, by CBraMod on all three with mean pooling only
  (its token-flatten pooling is at or below random init), and by **BIOT only on T3 with flat pooling.** BIOT's pretrained probe is no better than its random-init control
  on MATB and STEW (STEW mean pooling 0.851 vs random 0.856), consistent with the channel-embedding mismatch (its 14 channels use 14 pretrained entries that correspond to
  no electrode of ours). Random-init encoders are not at chance: 0.57-0.61 on MATB and 0.67-0.86 on STEW (BIOT highest), so a large share of the probe AUC comes from spectral
  content any encoder passes through.
- **Criterion 4 (reference level):** met by all four models on all three tasks, but the thresholds are wide (0.055 / 0.093). Against stronger classical views the picture is
  narrower: on MATB the best FM (REVE flat 0.704) is below the faithful Riemannian (0.730) and CSP (0.713) views; on STEW the best FM (REVE mean 0.868) equals the spectral
  anchor (0.869) and is above Riemannian (0.799) and CSP (0.846).
- **Pooling:** REVE token-flatten > mean on MATB (0.704 vs 0.685) and extreme (0.776 vs 0.768), reversed on STEW; the other models mostly prefer mean pooling.
- **Normalization sensitivity:** REVE's native scheme (train-fold channel z-score) beats per-epoch z-score on MATB (0.685 vs 0.654, mean pooling) and extreme (0.768 vs 0.755) and is tied on STEW (0.868 vs 0.871). For the other models the effect is mixed: per-epoch z-score lowers LaBraM on MATB (0.649 -> 0.586) and extreme (0.715 -> 0.687) and lifts LaBraM, CBraMod and BIOT slightly on STEW (up to +0.02).
- **Pretraining dependence:** REVE gains over its random-init control are the largest (+0.09 to +0.19 AUC); LaBraM +0.05 to +0.11; CBraMod up to +0.07; BIOT about 0.

## Results tables (T1-T3)
## T1: COG-BCI MATB 3-class (reference spectral AUC 0.642, working threshold 0.0552)
| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| labram | mean | 0.649 (SD 0.005) | 0.595 | +0.054 (p=1.23e-07) | 0.491 (0.49, 0.49, 0.50) | 0.449 | 0.586 / 0.534 | ok | ok | ok | |
| labram | flat | 0.644 (SD 0.006) | 0.597 | +0.046 (p=1.86e-08) | 0.497 (0.50, 0.49, 0.50) | 0.454 | 0.583 / 0.533 | ok | ok | ok | |
| cbramod | mean | 0.620 (SD 0.003) | 0.608 | +0.012 (p=0.0138) | 0.498 (0.49, 0.50, 0.50) | 0.424 | 0.595 / 0.543 | ok | ok | ok | |
| cbramod | flat | 0.571 (SD 0.001) | 0.588 | -0.017 (p=8.84e-06) | 0.500 (0.50, 0.50, 0.50) | 0.395 | 0.572 / 0.525 | ok | ok | no | |
| biot | mean | 0.596 (SD 0.000) | 0.613 | -0.017 (p=0.00645) | 0.504 (0.50, 0.51, 0.50) | 0.405 | 0.596 / 0.603 | ok | ok | no | |
| biot | flat | 0.571 (SD 0.003) | 0.567 | +0.004 (p=0.205) | 0.506 (0.51, 0.51, 0.50) | 0.394 | 0.577 / 0.565 | ok | ok | no | |
| reve | mean | 0.685 (SD 0.003) | 0.595 | +0.089 (p=3.73e-09) | 0.495 (0.49, 0.51, 0.49) | 0.482 | 0.654 / 0.538 | ok | ok | ok | |
| reve | flat | 0.704 (SD 0.005) | 0.587 | +0.118 (p=3.73e-09) | 0.503 (0.50, 0.50, 0.50) | 0.505 | 0.682 / 0.532 | ok | ok | ok | |
- labram: best-pooling pretrained AUC 0.649; criterion 4 (>= 0.587): met
- cbramod: best-pooling pretrained AUC 0.620; criterion 4 (>= 0.587): met
- biot: best-pooling pretrained AUC 0.596; criterion 4 (>= 0.587): met
- reve: best-pooling pretrained AUC 0.704; criterion 4 (>= 0.587): met

## T2: STEW rest vs SIMKAP (reference spectral AUC 0.869, working threshold 0.0928)
| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| labram | mean | 0.816 (SD 0.003) | 0.748 | +0.068 (p=0.000178) | 0.523 (0.54, 0.53, 0.50) | 0.734 | 0.833 / 0.681 | ok | ok | ok | |
| labram | flat | 0.824 (SD 0.004) | 0.716 | +0.108 (p=3.74e-07) | 0.532 (0.52, 0.58, 0.49) | 0.747 | 0.820 / 0.658 | ok | ok | ok | |
| cbramod | mean | 0.788 (SD 0.001) | 0.721 | +0.067 (p=0.000106) | 0.504 (0.50, 0.52, 0.49) | 0.718 | 0.811 / 0.681 | ok | ok | ok | |
| cbramod | flat | 0.669 (SD 0.002) | 0.691 | -0.022 (p=0.101) | 0.495 (0.49, 0.49, 0.50) | 0.619 | 0.776 / 0.619 | ok | ok | no | |
| biot | mean | 0.851 (SD 0.002) | 0.856 | -0.005 (p=0.352) | 0.504 (0.55, 0.53, 0.44) | 0.761 | 0.858 / 0.839 | ok | ok | no | |
| biot | flat | 0.810 (SD 0.004) | 0.832 | -0.022 (p=0.0426) | 0.514 (0.52, 0.55, 0.47) | 0.736 | 0.841 / 0.823 | ok | ok | no | |
| reve | mean | 0.868 (SD 0.002) | 0.751 | +0.117 (p=1.32e-06) | 0.553 (0.51, 0.64, 0.51) | 0.776 | 0.871 / 0.676 | FAIL | ok | ok | |
| reve | flat | 0.855 (SD 0.004) | 0.666 | +0.189 (p=2.02e-07) | 0.540 (0.53, 0.63, 0.46) | 0.763 | 0.863 / 0.621 | ok | ok | ok | |
- labram: best-pooling pretrained AUC 0.824; criterion 4 (>= 0.776): met
- cbramod: best-pooling pretrained AUC 0.788; criterion 4 (>= 0.776): met
- biot: best-pooling pretrained AUC 0.851; criterion 4 (>= 0.776): met
- reve: best-pooling pretrained AUC 0.868; criterion 4 (>= 0.776): met

## T3: COG-BCI extreme binary (reference spectral AUC 0.723, working threshold 0.0552)
| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| labram | mean | 0.715 (SD 0.001) | 0.649 | +0.066 (p=3.73e-09) | 0.465 (0.45, 0.49, 0.45) | 0.647 | 0.687 / 0.579 | ok | ok | ok | |
| labram | flat | 0.708 (SD 0.005) | 0.625 | +0.083 (p=7.45e-09) | 0.511 (0.49, 0.52, 0.52) | 0.644 | 0.657 / 0.562 | ok | ok | ok | |
| cbramod | mean | 0.673 (SD 0.003) | 0.641 | +0.032 (p=0.00645) | 0.486 (0.47, 0.51, 0.47) | 0.619 | 0.678 / 0.586 | ok | ok | ok | |
| cbramod | flat | 0.605 (SD 0.002) | 0.608 | -0.003 (p=0.468) | 0.493 (0.48, 0.50, 0.50) | 0.578 | 0.623 / 0.559 | ok | ok | no | |
| biot | mean | 0.704 (SD 0.003) | 0.712 | -0.008 (p=0.782) | 0.498 (0.48, 0.51, 0.51) | 0.636 | 0.710 / 0.707 | ok | ok | no | |
| biot | flat | 0.667 (SD 0.003) | 0.640 | +0.027 (p=0.00167) | 0.497 (0.46, 0.50, 0.52) | 0.617 | 0.668 / 0.643 | ok | ok | ok | |
| reve | mean | 0.768 (SD 0.010) | 0.630 | +0.139 (p=3.28e-07) | 0.496 (0.48, 0.50, 0.51) | 0.684 | 0.755 / 0.574 | ok | ok | ok | |
| reve | flat | 0.776 (SD 0.009) | 0.603 | +0.173 (p=7.08e-08) | 0.498 (0.47, 0.49, 0.53) | 0.692 | 0.754 / 0.553 | ok | ok | ok | |
- labram: best-pooling pretrained AUC 0.715; criterion 4 (>= 0.668): met
- cbramod: best-pooling pretrained AUC 0.673; criterion 4 (>= 0.668): met
- biot: best-pooling pretrained AUC 0.704; criterion 4 (>= 0.668): met
- reve: best-pooling pretrained AUC 0.776; criterion 4 (>= 0.668): met

## Criterion-1 diagnostic: REVE on STEW, mean pooling (negative control 0.553)  [no verdict recorded; control design and gate rule unchanged]
**How the labels were shuffled.** `permuted_labels("T2", ...)` in `scripts/gate3p_smoke.py`: for each of the 34 STEW subjects (sorted order) one fair coin
flip (`np.random.default_rng(1000 + rep).integers(0, 2)`); if 1, that subject's two recordings swap labels (rest <-> SIMKAP) for **all** of its epochs. The same permuted labels
are used for training (the 33 other subjects) and for scoring the held-out subject. The cap draws (seed 0), the pretrained REVE embeddings, the train-fold z-score statistics and the
probe (standardize + logistic regression, C = 1, balanced) are identical to the true-label run.
**What the 0.553 is based on.** **3 repetitions** (reps 0, 1, 2; pretrained, native scheme, seed 0). Subject-mean AUC per repetition: 0.510 (16 of 34 subjects flipped), 0.643 (13 flipped),
0.507 (16 flipped); their mean is 0.553.
**Diagnostic run** (`scripts/gate3p_crit1_diagnostic.py`, `scripts/gate3p_crit1_report.py`, raw `crit1_diagnostic_raw.pkl`): the same shuffle with **100 repetitions** for each of the four models, mean
pooling only (flat pooling was not run), embeddings cached so only the probe was retrained. Repetitions 0-2 reproduce the original control exactly for REVE, CBraMod and BIOT (per-subject AUC difference
0) and to within 0.003 for LaBraM.

### reve (STEW, pretrained native, mean pooling)
- original control: reps [0.51, 0.643, 0.507], 3-rep mean 0.553; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.503, SD 0.051, 2.5/50/97.5 percentiles 0.409/0.506/0.608, min 0.396, max 0.647; fraction of reps >= 0.55: 0.14
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.503 SD 0.030; random triplets (20,000 draws) SD 0.029; 97.5th percentile 0.562
- where the observed 3-rep mean 0.553 falls: percentile 95.4 of the random-triplet null (P[null >= observed] = 0.046); fraction of triplets with mean > 0.55: 0.056
- rep mean vs flip imbalance |flipped-17|: correlation +0.41 (flipped counts range 11-23 of 34)

### labram (STEW, pretrained native, mean pooling)
- original control: reps [0.539, 0.525, 0.505], 3-rep mean 0.523; reproduction: max |per-subject AUC difference| vs original run = 2.9e-03
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.041, 2.5/50/97.5 percentiles 0.423/0.504/0.579, min 0.414, max 0.594; fraction of reps >= 0.55: 0.15
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.502 SD 0.022; random triplets (20,000 draws) SD 0.024; 97.5th percentile 0.548
- where the observed 3-rep mean 0.523 falls: percentile 81.0 of the random-triplet null (P[null >= observed] = 0.190); fraction of triplets with mean > 0.55: 0.020
- rep mean vs flip imbalance |flipped-17|: correlation +0.47 (flipped counts range 11-23 of 34)

### cbramod (STEW, pretrained native, mean pooling)
- original control: reps [0.497, 0.522, 0.491], 3-rep mean 0.504; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.033, 2.5/50/97.5 percentiles 0.439/0.498/0.579, min 0.413, max 0.584; fraction of reps >= 0.55: 0.06
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.500 SD 0.018; random triplets (20,000 draws) SD 0.019; 97.5th percentile 0.539
- where the observed 3-rep mean 0.504 falls: percentile 55.5 of the random-triplet null (P[null >= observed] = 0.445); fraction of triplets with mean > 0.55: 0.005
- rep mean vs flip imbalance |flipped-17|: correlation +0.67 (flipped counts range 11-23 of 34)

### biot (STEW, pretrained native, mean pooling)
- original control: reps [0.545, 0.526, 0.442], 3-rep mean 0.504; reproduction: max |per-subject AUC difference| vs original run = 0.0e+00
- single-rep subject-mean AUC under the shuffle (n=100): mean 0.501, SD 0.041, 2.5/50/97.5 percentiles 0.426/0.501/0.577, min 0.371, max 0.590; fraction of reps >= 0.55: 0.12
- 3-rep mean null: non-overlapping triplets (n=33) mean 0.501 SD 0.024; random triplets (20,000 draws) SD 0.023; 97.5th percentile 0.546
- where the observed 3-rep mean 0.504 falls: percentile 54.7 of the random-triplet null (P[null >= observed] = 0.453); fraction of triplets with mean > 0.55: 0.017
- rep mean vs flip imbalance |flipped-17|: correlation +0.49 (flipped counts range 11-23 of 34)

### REVE per-subject AUCs under the shuffle (34 held-out subjects, the three original repetitions)
- rep 0 (flipped 16/34): subject-mean 0.510, SD across subjects 0.194, min 0.095, max 0.869
  AUCs: 0.60, 0.62, 0.75, 0.55, 0.32, 0.40, 0.85, 0.30, 0.34, 0.32, 0.36, 0.61, 0.23, 0.53, 0.52, 0.54, 0.49, 0.82, 0.23, 0.53, 0.53, 0.87, 0.80, 0.09, 0.52, 0.73, 0.52, 0.57, 0.36, 0.28, 0.44, 0.40, 0.58, 0.74
- rep 1 (flipped 13/34): subject-mean 0.643, SD across subjects 0.207, min 0.163, max 0.969
  AUCs: 0.69, 0.29, 0.52, 0.67, 0.67, 0.84, 0.39, 0.54, 0.57, 0.89, 0.83, 0.91, 0.75, 0.31, 0.58, 0.88, 0.78, 0.60, 0.58, 0.76, 0.37, 0.36, 0.46, 0.80, 0.80, 0.40, 0.59, 0.97, 0.88, 0.16, 0.86, 0.73, 0.68, 0.77
- rep 2 (flipped 16/34): subject-mean 0.507, SD across subjects 0.215, min 0.159, max 0.902
  AUCs: 0.90, 0.58, 0.21, 0.46, 0.61, 0.82, 0.21, 0.18, 0.22, 0.62, 0.66, 0.45, 0.63, 0.67, 0.30, 0.52, 0.58, 0.56, 0.77, 0.38, 0.26, 0.18, 0.44, 0.16, 0.53, 0.88, 0.44, 0.31, 0.84, 0.39, 0.56, 0.69, 0.51, 0.71

The same table in compact form (observed 3-rep mean from the original control; null = 100 repetitions of the same shuffle):

| Model | Observed 3-rep mean | Single-rep null: mean, SD, 2.5-97.5% | Random-triplet null SD | Percentile of observed in triplet null | Fraction of single reps >= 0.55 |
|---|---|---|---|---|---|
| REVE | 0.553 | 0.503, 0.051, 0.409-0.608 | 0.029 | 95.4 (P[null >= obs] = 0.046) | 0.14 |
| LaBraM | 0.523 | 0.501, 0.041, 0.423-0.579 | 0.024 | 81.0 (0.190) | 0.15 |
| CBraMod | 0.504 | 0.501, 0.033, 0.439-0.579 | 0.019 | 55.5 (0.445) | 0.06 |
| BIOT | 0.504 | 0.501, 0.041, 0.426-0.577 | 0.023 | 54.7 (0.453) | 0.12 |


## T4: ds003838 memory vs listening (within-dataset LOSO, 65 subjects; "within-task load contrast", `PROTOCOL.md` Sec. 14 amendment)
Design per the `GATE3P_prereg.md` addendum (negative control: block-to-class permutation inside each subject). Reference level, plain faithful spectral view on the same split: LOSO AUC **0.568** (3 seeds, SD 0.004).
All 48 runs complete (4 models x pretrained/random-init x native/per-epoch-z x 3 seeds).

| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| labram | mean | 0.548 (SD 0.003) | 0.520 | +0.028 (p=2.58e-09) | 0.500 (0.50, 0.50, 0.50) | 0.533 | 0.544 / 0.516 | ok | ok | ok | |
| labram | flat | 0.534 (SD 0.002) | 0.522 | +0.012 (p=5.68e-09) | 0.499 (0.50, 0.50, 0.50) | 0.523 | 0.531 / 0.518 | ok | ok | ok | |
| cbramod | mean | 0.533 (SD 0.002) | 0.523 | +0.010 (p=0.000329) | 0.500 (0.50, 0.50, 0.50) | 0.523 | 0.545 / 0.516 | ok | ok | ok | |
| cbramod | flat | 0.516 (SD 0.003) | 0.520 | -0.004 (p=0.00612) | 0.500 (0.50, 0.50, 0.50) | 0.512 | 0.530 / 0.513 | ok | ok | no | |
| biot | mean | 0.556 (SD 0.005) | 0.558 | -0.002 (p=0.613) | 0.498 (0.50, 0.50, 0.50) | 0.536 | 0.557 / 0.553 | ok | ok | no | |
| biot | flat | 0.534 (SD 0.004) | 0.536 | -0.003 (p=0.316) | 0.497 (0.49, 0.49, 0.50) | 0.524 | 0.538 / 0.536 | ok | ok | no | |
| reve | mean | 0.594 (SD 0.001) | 0.546 | +0.048 (p=4.01e-11) | 0.500 (0.50, 0.51, 0.50) | 0.563 | 0.592 / 0.539 | ok | ok | ok | |
| reve | flat | 0.566 (SD 0.002) | 0.527 | +0.039 (p=5.29e-12) | 0.500 (0.50, 0.50, 0.50) | 0.544 | 0.563 / 0.521 | ok | ok | ok | |
- labram: best-pooling pretrained AUC 0.548 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)
- cbramod: best-pooling pretrained AUC 0.533 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)
- biot: best-pooling pretrained AUC 0.556 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)
- reve: best-pooling pretrained AUC 0.594 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)


**Floor-effect reading (`PROTOCOL.md` Sec. 11).** T4 is treated as a floor-effect task: every method is reported, and methods are not ranked unless a difference exceeds the minimum detectable difference.
MDE at n = 65 (paired approximation, alpha 0.05 two-sided, power 0.80, t-sum 2.845, between-subject SD of the seed-averaged per-subject AUC standing in for the paired-difference SD, same caveat as Sec. 7):
LaBraM mean 0.0129 / flat 0.0060, CBraMod 0.0078 / 0.0042, BIOT 0.0144 / 0.0083, REVE 0.0161 / 0.0108; **working threshold 0.0161** (most conservative cell).
Best-pooling pretrained AUC: REVE 0.594, BIOT 0.556, LaBraM 0.548, CBraMod 0.533 (spectral reference 0.568).
Differences that exceed 0.0161: REVE above LaBraM (+0.046), BIOT (+0.038) and CBraMod (+0.061); BIOT above CBraMod (+0.023); REVE above the spectral reference (+0.026); LaBraM (-0.020) and CBraMod (-0.035) below it.
Differences that do not: LaBraM vs BIOT (0.008), LaBraM vs CBraMod (0.015); BIOT vs the spectral reference (-0.012). All methods sit between 0.52 and 0.59, well below the STEW (up to 0.87) and COG-BCI extreme (up to 0.78) rest-versus-task results.
Negative controls (block-level permutation) are at 0.50 in every T4 cell; T4 seed SD <= 0.005; pretrained beats random-init for LaBraM (both poolings), CBraMod (mean only) and REVE (both), not for BIOT.

**Hypothesis, not a finding (untested):** the frontal-midline theta effect (Fz, FCz) has no electrode in the 14-channel set, which may contribute to the weak T4 AUCs. An exploratory check (labeled as such, because T4 results had been seen; `reports/phaseC/DS003838_EXPLORATORY_montage.md`) then compared the spectral view on the 14-channel set (AUC 0.568) with the full 63-channel montage (0.597) on the same epochs: +0.029, bootstrap 95% CI +0.022 to +0.037, 53 of 65 subjects improved. The direction agrees with the hypothesis, but the 63-channel set adds many electrodes besides the midline ones, so it does not isolate midline coverage; not used for ranking.

**Which channels the theta sanity check used.** It used the **full montage**: the cleaned 63-channel, 250 Hz data **before** projection to 14 channels, averaged over **Fz, F1, F2 and AFz** (FCz is the recording reference and is absent from the file). Result: memory > listening in 61 of 65 subjects (p = 5e-11).
The 14-channel set (AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4) contains no midline electrode and none of those four.

**BIOT.** BIOT shows no pretraining benefit in 7 of its 8 task-by-pooling cells (T1-T4, mean and flat); the exception is T3 with flat pooling (+0.027, p = 0.0017). This is consistent with its channel-embedding mismatch (the 14 channels use 14 pretrained
entries that correspond to no electrode of ours); it does not prove it, since no matched-channel BIOT run exists.

## Run notes and escalations
- **Escalation 1 (open):** criterion 1, REVE on STEW with mean pooling (0.553 against the 0.55 limit); diagnostic above, no verdict recorded.
- **Escalation 2 (open):** CBraMod's released checkpoint has 4.92M parameters, not the paper's 4.0M (`FM_SPEC_CHECK.md`).
- No other criterion failed. Open readings, not failures: CBraMod flat pooling and BIOT (both poolings) do not beat random init on some tasks (explained above and in the summary).
- Seeds: 3, not Gate 3's 5. CPU only (GPU driver mismatch). Two REVE workers were reaped or killed by low-memory conditions during T4 (the second worker's unexplained early exit is probably this);
  the affected runs were repeated from scratch one at a time, and no partial result was used. Scripts gained `KEYS` and `TAG` options so runs can be split across files.
