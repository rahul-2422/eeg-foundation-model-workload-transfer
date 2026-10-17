# Gate 3P results: frozen-FM LOSO smoke tests on COG-BCI and STEW (2026-10-16)

Design and criteria: `GATE3P_prereg.md` (fixed before any probe result). Scripts: `scripts/gate3p_smoke.py`, `scripts/gate3p_report.py`; raw per-subject results
`reports/phaseD/gate3p_<task>_*.pkl`. CPU only (GPU driver mismatch). AUC is the per-held-out-subject ROC-AUC (macro one-vs-rest for T1), mean over subjects and over 3 seeds.
Native normalization is primary; per-epoch z-score is the shared sensitivity check. Crit. 1 = negative control (rep mean within 0.5 +/- 0.05), 2 = seed stability
(SD <= 0.02), 3 = pretrained beats random-init (mean difference > 0 and paired Wilcoxon p < 0.05), 4 = best pooling >= plain spectral reference minus working threshold.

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

## Results tables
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

### T4 (ds003838) partial, 2026-10-16: LaBraM, CBraMod, BIOT done; REVE still running (1 of 12 runs)
Reference level on the same split: plain faithful spectral view LOSO AUC 0.568 (3 seeds, SD 0.004). The within-task load contrast is weak for every method at 2 s and 14 channels: pretrained probes reach 0.52-0.56, none above the spectral reference. Negative controls (block-level permutation inside each subject) sit at 0.50 for every cell. Pretrained beats random-init only for LaBraM (both poolings) and CBraMod (mean pooling), by 0.01-0.03; BIOT shows no pretraining benefit, as on the other tasks.

## T4: ds003838 memory vs listening (within-dataset, within-task load contrast) (reference spectral AUC None, working threshold None)
| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| labram | mean | 0.548 (SD 0.003) | 0.520 | +0.028 (p=2.58e-09) | 0.500 (0.50, 0.50, 0.50) | 0.533 | 0.544 / 0.516 | ok | ok | ok | |
| labram | flat | 0.534 (SD 0.002) | 0.522 | +0.012 (p=5.68e-09) | 0.499 (0.50, 0.50, 0.50) | 0.523 | 0.531 / 0.518 | ok | ok | ok | |
| cbramod | mean | 0.533 (SD 0.002) | 0.523 | +0.010 (p=0.000329) | 0.500 (0.50, 0.50, 0.50) | 0.523 | 0.545 / 0.516 | ok | ok | ok | |
| cbramod | flat | 0.516 (SD 0.003) | 0.520 | -0.004 (p=0.00612) | 0.500 (0.50, 0.50, 0.50) | 0.512 | 0.530 / 0.513 | ok | ok | no | |
| biot | mean | 0.556 (SD 0.005) | 0.558 | -0.002 (p=0.613) | 0.498 (0.50, 0.50, 0.50) | 0.536 | 0.557 / 0.553 | ok | ok | no | |
| biot | flat | 0.534 (SD 0.004) | 0.536 | -0.003 (p=0.316) | 0.497 (0.49, 0.49, 0.50) | 0.524 | 0.538 / 0.536 | ok | ok | no | |
| reve | mean | (missing) |
| reve | flat | (missing) |
- labram: best-pooling pretrained AUC 0.548 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)
- cbramod: best-pooling pretrained AUC 0.533 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)
- biot: best-pooling pretrained AUC 0.556 (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)

