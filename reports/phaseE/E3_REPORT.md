# Phase E E3 report: F5 (fine-tuned vs frozen) and F6 (LoRA label efficiency) (2026-10-28)

E3 ran under implementation-notes items 17 to 19. **No trigger fired.** F5 and F6 are complete (F5: 2,480 fold-groups = 8 blocks x 310; F6: 3,480 subject records = 40 (model, init, seed) triples x 87 subjects). Nothing beyond F5 and F6 was started. Tables are generated from the stored result files by `scripts/pe_e3_report.py` (`E3_tables.md`); this file is `e3_head.md` + `E3_tables.md` + `e3_tail.md`. The pre-E3 report (`PRE_E3_REPORT.md`) is unchanged except for the C1 comparator wording added at my instruction.

**Reading conventions as in the pre-E3 report.** "Indistinguishable" = a mean paired difference below that comparison's own MDE (from its real paired per-subject differences) or at or above it with BH q >= 0.05; "A > B" / "A < B" needs both. Every table carries its access level and construct. Frozen references are the E1 primary-setting probes (3 seeds); fine-tuned arms are 5 seeds. No Phase E statement rests on a Gate 3P flat-pooling number.

## 1. F5 against the prediction (A0; C1, C2, C3; 48 comparisons; T9, F5, T10)
**Prediction (frozen text):** full fine-tuning and LoRA exceed the frozen probe for LaBraM and CBraMod by more than the MDE, about equal for REVE, and the pretrained-minus-random-init gap shrinks under fine-tuning. **Support:** fine-tuned > frozen by more than the MDE for at least two FMs. **Against:** indistinguishable, or a pretraining benefit that vanishes under fine-tuning.
- **28 of 48 comparisons are "fine-tuned > frozen" and none is "<"** (pretrained arms 14 of 24, random-init arms 14 of 24).
- **CBraMod** gains the most: pretrained LoRA and full are above the frozen probe in all three cells (C1 +0.207 / +0.208, C2 +0.140 / +0.167, C3 +0.111 / +0.121; MDEs 0.03 to 0.07). The frozen CBraMod probe was below its random-init control; fine-tuned, **the pretrained arm is above random-init** (C1 +0.152 LoRA, +0.120 full; C2 +0.097, +0.123; C3 full +0.035; T10).
- **REVE (pretrained)** is above the frozen probe in C1 (+0.100 LoRA, +0.114 full) and C3 (+0.024, +0.018), indistinguishable in C2 (+0.011, +0.007). "About equal" therefore holds in C2 only.
- **LaBraM (pretrained):** above in C1 (+0.053 LoRA, +0.048 full) and for LoRA in C2 (+0.041); indistinguishable in the other three cases; C3 shows no gain (+0.010, +0.006). The prediction (above in all) is met in 3 of 6 cases.
- **BIOT (pretrained):** indistinguishable in 5 of 6 (full in C2 +0.069 above, MDE 0.066). BIOT remains below its random-init control in C1 (-0.137 LoRA, -0.088 full), as in the frozen setting.
- **Gap pretrained - random-init under fine-tuning (T10, descriptive):** it shrinks only for REVE in C2 (+0.193 to +0.150 / +0.120) and C3 (+0.118 to +0.097 / +0.087). It grows for CBraMod in all cells and for REVE in C1 (+0.130 to +0.195 / +0.176); it is unchanged for LaBraM in C3 and for BIOT. The predicted shrinkage is not the general pattern.
- **Reading: support condition met** (CBraMod above in 6 of 6, REVE above in 4 of 6, LaBraM in 3 of 6, so at least two FMs). The "against" condition (pretraining benefit vanishing) applies only to BIOT, where it was already absent in the frozen setting.

## 2. F6 against the prediction (A2 for k > 0; C2, C3, D1; LoRA only; 48 comparisons; T11, F6)
**Prediction:** LoRA with k labeled samples improves on k = 0 for every FM; the pretrained arm is ahead of random-init at small k and the gap narrows by k = 50; personal adapters beat exchanged ones by more than the MDE only at k = 50. **Support:** pretrained at k = 10 is at least as good as random-init at k = 50. **Against:** random-init at k = 50 exceeds pretrained at k = 10 by more than the MDE.
- **No arm improves on k = 0 by more than the MDE.** All 24 comparisons AUC(k = 50) - AUC(0) are indistinguishable (largest: C2 BIOT pretrained +0.117, MDE 0.121; C2 REVE pretrained +0.046, MDE 0.049). In C3 and for CBraMod in D1 the personal adapters are numerically **below** k = 0 (e.g. C3 CBraMod pretrained 0.680 at k = 0, 0.594 at k = 50; D1 CBraMod 0.808 to 0.752), though these drops are also below the MDE. The predicted "improves on k = 0 for every FM" is not observed.
- **Personal vs exchanged at k = 50:** personal is above exchanged in 4 of 12 cases (LaBraM and REVE in C2 and D1; e.g. C2 LaBraM +0.087, D1 REVE +0.070), indistinguishable in 8. **This gap is produced by the exchanged adapter falling below the population reference, not by the personal adapter rising above it** (C2 LaBraM pretrained: k = 0 0.728, personal k = 50 0.753, exchanged k = 50 0.666; D1 CBraMod: 0.808, 0.752, 0.653). A wrong subject's labels are harmful; one's own labels are about neutral.
- **Support condition (pretrained k = 10 at least as good as random-init k = 50): met in 11 of 12 cells-models** (7 "A > B": C2 LaBraM, CBraMod, REVE; C3 REVE; D1 LaBraM, CBraMod, REVE; 4 indistinguishable; REVE margins +0.145 C2, +0.101 C3, +0.154 D1). **Against condition met once:** C3 BIOT, random-init k = 50 above pretrained k = 10 by 0.033 (MDE 0.030). **This support comes from the pretrained base being better, not from label-driven adaptation**: pretrained k = 10 is statistically the same as pretrained k = 0, so the result says "a pretrained fine-tuned base needs no target labels to beat a random-init base that has 50", not "target labels make the model efficient". The target-only controls (fresh head on the k samples) are below the personal adapters for most arms (T11) but equal to them for BIOT (C2 0.722 vs 0.722) and REVE (C2 0.792 vs 0.790).
- Prediction on gap narrowing by k = 50: not supported (the pretrained-minus-random-init gap does not narrow with k, e.g. C2 REVE 0.150 at k = 10 and 0.178 at k = 50, T11). The k = 10 personal-vs-exchanged comparison is not a registered F6 comparison; per-k means are in T11.

## 3. Fine-tuned FMs against the task-specific comparators (T12; descriptive, outside the registered families; A0 vs A0)
- **C1 (COG-BCI -> STEW):** fine-tuned pretrained FMs reach 0.67 to 0.78. Against EEGNet ERM (0.686) only REVE full is above (+0.098, MDE 0.091); the others are indistinguishable. Against the spectral view (0.799), LaBraM, CBraMod and REVE are indistinguishable (they were clearly below it as frozen probes), BIOT is below. The gains over the validation-chosen Riemannian comparator (below chance, B14) are not informative.
- **C2 (STEW -> COG-BCI):** CBraMod full (0.752), REVE (0.744, 0.740) and LaBraM (0.708) are indistinguishable from EEGNet ERM (0.732) and above the spectral/validation-chosen view (0.641) for CBraMod and REVE; BIOT is below EEGNet (-0.129, -0.114).
- **C3 (MATB 3-class):** REVE (0.738, 0.732) is indistinguishable from EEGNet ERM (0.726) and from the validation-chosen Riemannian view (0.739), above the spectral view (+0.117); LaBraM and BIOT are below EEGNet and Riemannian; CBraMod full is indistinguishable from both.
- So, after fine-tuning (T12, descriptive, outside the registered families), every FM is indistinguishable from EEGNet ERM in at least one cell: in C1 all four (REVE through LoRA; REVE full is above), in C2 LaBraM, CBraMod and REVE, in C3 REVE and CBraMod full; BIOT is below in C2 and C3, LaBraM in C3, and CBraMod LoRA in C3. No fine-tuned FM exceeds EEGNet ERM by more than the MDE except REVE full in C1 (+0.098, MDE 0.091, not established). Fine-tuning uses no target labels (A0) but needs a source-domain training loop per cell (F5 used 94.5 GPU-h in total).

## 4. Compute against the projections (item 17 a and d; C1 in the tables)
- **F5 fits: 94.5 GPU-h against the 100 GPU-h trigger** (formula projection 97.1; the monitor's re-projections were 87.4 after the first complete block and 94.4 at the end; ratio of measured to expected per block 0.90 to 1.03). **No trigger fired; nothing was trimmed.**
- **F6: 21.7 GPU-h (19.6 for the D1 base fits and adapters, 2.1 for the adapter learning-rate selection run inside F5) against the 40 GPU-h budget**; the first projection was 17.6 GPU-h and the final 22.2. The k grid stayed at {0, 5, 10, 20, 50}; full fine-tuning was not added in F6 (item 17 d).
- E3 total 116.2 GPU-h; the B14 diagnostic used about 10 CPU minutes and no GPU time. Wall-clock: 2026-10-23 00:11 to 2026-10-28 03:15 (about 5.1 days), including two pauses at my request and a reboot (the paused worker was lost and the chain relaunched from the saved folds on 2026-10-26 17:30; no result was recomputed or lost).
- One F6 record spans a pause (D1 REVE random-init seed 2 sub-25, 5,785 s instead of about 70 s) and is excluded from the F6 time; two F5 groups were timed while two workers briefly shared the GPU (inflated seconds, valid results; excluded from the projection).

## 5. Retries and fallbacks (E3)
The logistic-regression retry rule (item 14) and the CSP fallback (item 15) do not apply to fine-tuning; none occurred. Non-finite losses: 0 of 9,920 tuning fits, 0 refits and 0 of 41,760 F6 adapter fits diverged. The learning-rate grid edges (1e-5 or 1e-3) were chosen in 909 of 2,480 groups (37%) (full fine-tuning mostly 1e-5 to 5e-5, LoRA mostly 2e-4 to 1e-3), so the grid is not wide enough to show an interior optimum for many groups; this is the registered grid and was not changed. The earlier frozen-probe stages are unchanged: 1 retry (E1, C4, CBraMod, pretrained, seed 2) and the CSP fallbacks listed in the pre-E3 report (classical D2 CSP seed 1: 1, seed 2: 2; control units C2, D2, S4 CSP: 2 each; rebalanced D2 CSP: 5).

## 6. B14 diagnostic (exploratory; `B14_diagnostic.md`)
22 of 34 STEW subjects have seed-averaged Riemannian AUC below 0.5 (sign test p = 0.12; spectral 1 of 34). Riemannian activation patterns fitted separately on COG-BCI and STEW (per-dataset re-centering, frozen C = 10) correlate at **+0.30** (spectral reference +0.88): the negative correlation that would have supported a direction reversal is not observed. Edge channels carry 0.60 of the diagonal loading in STEW and 0.43 in COG-BCI (even spread 0.43). The diagnostic does not identify the cause; B14 is marked answered with the cause open. Registered tables are unchanged. Limit: the two tangent spaces are in different whitened bases, so the Riemannian comparison is not like-for-like with the spectral one.

## 7. Statistical caveat (as in the pre-E3 report)
Per-subject scores from within-dataset leave-one-subject-out folds (C3, D1) are not independent (overlapping training sets), and in C1, C2 and F6-C2 all target subjects are scored by one fitted model per seed, so variance estimates, p, q, d_z and the MDEs are optimistic (Bengio and Grandvalet 2004 as cited by Varoquaux 2018, per my notes; Mubaroq et al. argue the opposite, per my notes; neither re-checked). Differences only slightly above their MDE (REVE full vs EEGNet in C1: +0.098 against 0.091) should not be treated as established.

## T9. F5: mean per-subject AUC, frozen probe vs fine-tuned (A0; no target data; 5 seeds fine-tuned, 3 seeds frozen)

Constructs: **C1** harmonized extreme, COG-BCI -> STEW (cross-dataset); **C2** harmonized extreme, STEW -> COG-BCI (cross-dataset); **C3** MATB graded 3-class (within-dataset). Fine-tuned = LoRA (rank 4, alpha 8) or full fine-tuning, 20 epochs, learning rate chosen on source-only validation subjects (implementation notes items 17 and 19).

| model | init | cell | frozen probe | LoRA | full | LoRA - frozen | full - frozen |
|---|---|---|---|---|---|---|---|
| labram | pre | C1 | 0.677 | 0.730 | 0.725 | +0.053 | +0.048 |
| labram | rand | C1 | 0.682 | 0.680 | 0.702 | -0.003 | +0.020 |
| cbramod | pre | C1 | 0.549 | 0.756 | 0.757 | +0.207 | +0.208 |
| cbramod | rand | C1 | 0.558 | 0.604 | 0.637 | +0.046 | +0.079 |
| biot | pre | C1 | 0.653 | 0.672 | 0.697 | +0.019 | +0.044 |
| biot | rand | C1 | 0.788 | 0.809 | 0.785 | +0.021 | -0.003 |
| reve | pre | C1 | 0.670 | 0.770 | 0.784 | +0.100 | +0.114 |
| reve | rand | C1 | 0.540 | 0.575 | 0.608 | +0.036 | +0.069 |
| labram | pre | C2 | 0.668 | 0.708 | 0.707 | +0.041 | +0.039 |
| labram | rand | C2 | 0.661 | 0.667 | 0.685 | +0.007 | +0.024 |
| cbramod | pre | C2 | 0.585 | 0.725 | 0.752 | +0.140 | +0.167 |
| cbramod | rand | C2 | 0.614 | 0.628 | 0.629 | +0.014 | +0.015 |
| biot | pre | C2 | 0.548 | 0.603 | 0.618 | +0.055 | +0.069 |
| biot | rand | C2 | 0.592 | 0.645 | 0.629 | +0.053 | +0.037 |
| reve | pre | C2 | 0.734 | 0.744 | 0.740 | +0.011 | +0.007 |
| reve | rand | C2 | 0.541 | 0.595 | 0.620 | +0.054 | +0.079 |
| labram | pre | C3 | 0.661 | 0.671 | 0.666 | +0.010 | +0.006 |
| labram | rand | C3 | 0.607 | 0.623 | 0.612 | +0.016 | +0.004 |
| cbramod | pre | C3 | 0.578 | 0.689 | 0.698 | +0.111 | +0.121 |
| cbramod | rand | C3 | 0.603 | 0.671 | 0.663 | +0.068 | +0.060 |
| biot | pre | C3 | 0.617 | 0.617 | 0.611 | -0.000 | -0.006 |
| biot | rand | C3 | 0.617 | 0.630 | 0.628 | +0.013 | +0.012 |
| reve | pre | C3 | 0.714 | 0.738 | 0.732 | +0.024 | +0.018 |
| reve | rand | C3 | 0.596 | 0.641 | 0.646 | +0.045 | +0.049 |

> Access level: **A0** (no target data; fine-tuned and frozen arms both see source/training subjects only). Constructs as in T9 (C1, C2 cross-dataset harmonized extreme; C3 MATB graded). Primary pooling and setting of Section 4 for the frozen arm.

### F5 (48 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C1: labram pre lora - frozen probe | 34 | +0.053 | 0.041 | +0.64 | 0.00043 | 0.000939 | 0.0116 | A > B |
| C1: labram pre full - frozen probe | 34 | +0.048 | 0.045 | +0.52 | 0.0086 | 0.0147 | 0.18 | A > B |
| C1: labram rand lora - frozen probe | 34 | -0.003 | 0.047 | -0.03 | 0.84 | 0.84 | 1 | indistinguishable |
| C1: labram rand full - frozen probe | 34 | +0.020 | 0.045 | +0.22 | 0.15 | 0.182 | 1 | indistinguishable |
| C1: cbramod pre lora - frozen probe | 34 | +0.207 | 0.074 | +1.39 | 6.2e-08 | 3.74e-07 | 2.56e-06 | A > B |
| C1: cbramod pre full - frozen probe | 34 | +0.208 | 0.068 | +1.51 | 6.4e-09 | 5.11e-08 | 2.88e-07 | A > B |
| C1: cbramod rand lora - frozen probe | 34 | +0.046 | 0.051 | +0.44 | 0.025 | 0.0362 | 0.398 | indistinguishable |
| C1: cbramod rand full - frozen probe | 34 | +0.079 | 0.041 | +0.96 | 1.7e-05 | 5.17e-05 | 0.000568 | A > B |
| C1: biot pre lora - frozen probe | 34 | +0.019 | 0.047 | +0.20 | 0.35 | 0.399 | 1 | indistinguishable |
| C1: biot pre full - frozen probe | 34 | +0.044 | 0.055 | +0.40 | 0.023 | 0.034 | 0.385 | indistinguishable |
| C1: biot rand lora - frozen probe | 34 | +0.021 | 0.028 | +0.37 | 0.031 | 0.0442 | 0.47 | indistinguishable |
| C1: biot rand full - frozen probe | 34 | -0.003 | 0.022 | -0.06 | 0.6 | 0.627 | 1 | indistinguishable |
| C1: reve pre lora - frozen probe | 34 | +0.100 | 0.044 | +1.12 | 2.8e-07 | 1.47e-06 | 1.11e-05 | A > B |
| C1: reve pre full - frozen probe | 34 | +0.114 | 0.059 | +0.96 | 4.6e-06 | 1.77e-05 | 0.000169 | A > B |
| C1: reve rand lora - frozen probe | 34 | +0.036 | 0.026 | +0.67 | 0.00054 | 0.00113 | 0.0141 | A > B |
| C1: reve rand full - frozen probe | 34 | +0.069 | 0.039 | +0.87 | 1.6e-05 | 4.96e-05 | 0.000527 | A > B |
| C2: labram pre lora - frozen probe | 29 | +0.041 | 0.029 | +0.76 | 0.0017 | 0.00331 | 0.0413 | A > B |
| C2: labram pre full - frozen probe | 29 | +0.039 | 0.040 | +0.53 | 0.013 | 0.0213 | 0.252 | indistinguishable |
| C2: labram rand lora - frozen probe | 29 | +0.007 | 0.016 | +0.23 | 0.27 | 0.33 | 1 | indistinguishable |
| C2: labram rand full - frozen probe | 29 | +0.024 | 0.036 | +0.37 | 0.035 | 0.048 | 0.49 | indistinguishable |
| C2: cbramod pre lora - frozen probe | 29 | +0.140 | 0.042 | +1.80 | 4.3e-06 | 1.77e-05 | 0.000164 | A > B |
| C2: cbramod pre full - frozen probe | 29 | +0.167 | 0.044 | +2.04 | 2.6e-06 | 1.23e-05 | 9.99e-05 | A > B |
| C2: cbramod rand lora - frozen probe | 29 | +0.014 | 0.015 | +0.50 | 0.018 | 0.0277 | 0.322 | indistinguishable |
| C2: cbramod rand full - frozen probe | 29 | +0.015 | 0.012 | +0.64 | 0.0021 | 0.00396 | 0.0494 | A > B |
| C2: biot pre lora - frozen probe | 29 | +0.055 | 0.059 | +0.50 | 0.011 | 0.0183 | 0.221 | indistinguishable |
| C2: biot pre full - frozen probe | 29 | +0.069 | 0.066 | +0.56 | 0.0076 | 0.0135 | 0.167 | A > B |
| C2: biot rand lora - frozen probe | 29 | +0.053 | 0.033 | +0.86 | 0.0001 | 0.000277 | 0.00322 | A > B |
| C2: biot rand full - frozen probe | 29 | +0.037 | 0.048 | +0.41 | 0.041 | 0.0547 | 0.533 | indistinguishable |
| C2: reve pre lora - frozen probe | 29 | +0.011 | 0.023 | +0.26 | 0.34 | 0.393 | 1 | indistinguishable |
| C2: reve pre full - frozen probe | 29 | +0.007 | 0.026 | +0.13 | 0.57 | 0.618 | 1 | indistinguishable |
| C2: reve rand lora - frozen probe | 29 | +0.054 | 0.021 | +1.37 | 6.5e-06 | 2.24e-05 | 0.000228 | A > B |
| C2: reve rand full - frozen probe | 29 | +0.079 | 0.028 | +1.50 | 4.8e-06 | 1.77e-05 | 0.000173 | A > B |
| C3: labram pre lora - frozen probe | 29 | +0.010 | 0.018 | +0.31 | 0.13 | 0.166 | 1 | indistinguishable |
| C3: labram pre full - frozen probe | 29 | +0.006 | 0.024 | +0.13 | 0.59 | 0.627 | 1 | indistinguishable |
| C3: labram rand lora - frozen probe | 29 | +0.016 | 0.011 | +0.77 | 0.00022 | 0.000549 | 0.00652 | A > B |
| C3: labram rand full - frozen probe | 29 | +0.004 | 0.012 | +0.20 | 0.096 | 0.125 | 1 | indistinguishable |
| C3: cbramod pre lora - frozen probe | 29 | +0.111 | 0.029 | +2.04 | 3.7e-09 | 5.11e-08 | 1.79e-07 | A > B |
| C3: cbramod pre full - frozen probe | 29 | +0.121 | 0.030 | +2.18 | 7.5e-09 | 5.11e-08 | 3.28e-07 | A > B |
| C3: cbramod rand lora - frozen probe | 29 | +0.068 | 0.015 | +2.45 | 7.5e-09 | 5.11e-08 | 3.28e-07 | A > B |
| C3: cbramod rand full - frozen probe | 29 | +0.060 | 0.015 | +2.23 | 3.7e-09 | 5.11e-08 | 1.79e-07 | A > B |
| C3: biot pre lora - frozen probe | 29 | -0.000 | 0.016 | -0.01 | 0.81 | 0.832 | 1 | indistinguishable |
| C3: biot pre full - frozen probe | 29 | -0.006 | 0.020 | -0.16 | 0.36 | 0.399 | 1 | indistinguishable |
| C3: biot rand lora - frozen probe | 29 | +0.013 | 0.010 | +0.74 | 0.00027 | 0.000646 | 0.00781 | A > B |
| C3: biot rand full - frozen probe | 29 | +0.012 | 0.007 | +0.86 | 0.0003 | 0.000684 | 0.00838 | A > B |
| C3: reve pre lora - frozen probe | 29 | +0.024 | 0.016 | +0.79 | 5.3e-05 | 0.000151 | 0.00171 | A > B |
| C3: reve pre full - frozen probe | 29 | +0.018 | 0.015 | +0.62 | 0.0023 | 0.00432 | 0.0538 | A > B |
| C3: reve rand lora - frozen probe | 29 | +0.045 | 0.012 | +1.98 | 7.5e-09 | 5.11e-08 | 3.28e-07 | A > B |
| C3: reve rand full - frozen probe | 29 | +0.049 | 0.012 | +2.25 | 3.7e-09 | 5.11e-08 | 1.79e-07 | A > B |

## T10. Pretrained minus random-init gap under fine-tuning (descriptive; A0; MDE from the real paired differences; 'indistinguishable' where |diff| < MDE; no p-values; outside the registered families)

| cell | model | frozen gap | gap MDE | LoRA gap | MDE | full gap | MDE |
|---|---|---|---|---|---|---|---|
| C1 | labram | -0.005 (ind.) | 0.068 | +0.051 (ind.) | 0.062 | +0.023 (ind.) | 0.062 |
| C1 | cbramod | -0.009 (ind.) | 0.040 | +0.152 | 0.075 | +0.120 | 0.051 |
| C1 | biot | -0.135 | 0.053 | -0.137 | 0.066 | -0.088 | 0.053 |
| C1 | reve | +0.130 | 0.090 | +0.195 | 0.082 | +0.176 | 0.090 |
| C2 | labram | +0.007 (ind.) | 0.027 | +0.041 | 0.033 | +0.022 (ind.) | 0.027 |
| C2 | cbramod | -0.029 (ind.) | 0.038 | +0.097 | 0.043 | +0.123 | 0.048 |
| C2 | biot | -0.044 | 0.028 | -0.042 (ind.) | 0.058 | -0.011 (ind.) | 0.038 |
| C2 | reve | +0.193 | 0.058 | +0.150 | 0.057 | +0.120 | 0.047 |
| C3 | labram | +0.053 | 0.023 | +0.048 | 0.025 | +0.055 | 0.025 |
| C3 | cbramod | -0.025 | 0.010 | +0.018 (ind.) | 0.026 | +0.035 | 0.019 |
| C3 | biot | +0.000 (ind.) | 0.020 | -0.013 (ind.) | 0.019 | -0.017 | 0.016 |
| C3 | reve | +0.118 | 0.027 | +0.097 | 0.032 | +0.087 | 0.025 |

## T11. F6: LoRA label efficiency, mean per-subject AUC over target subjects (query = session 3; 5 seeds; A2 for k > 0, k = 0 is the A0 population reference)

> Constructs: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded 3-class; D1 COG-BCI harmonized extreme (within-dataset). 'personal' = the held-out subject's own k per class; 'exchanged' = the next subject's support applied to this subject's base; 'target-only' = same initial encoder, zero LoRA update, fresh head, trained only on the k samples.

| cell | model | init | k=0 | personal k=5 | personal k=10 | personal k=20 | personal k=50 | exchanged k=10 | exchanged k=50 | target-only k=50 |
|---|---|---|---|---|---|---|---|---|---|---|
| C2 | labram | pre | 0.728 | 0.740 | 0.742 | 0.746 | 0.753 | 0.690 | 0.666 | 0.706 |
| C2 | labram | rand | 0.680 | 0.678 | 0.678 | 0.684 | 0.680 | 0.672 | 0.673 | 0.618 |
| C2 | cbramod | pre | 0.734 | 0.751 | 0.760 | 0.769 | 0.751 | 0.686 | 0.650 | 0.588 |
| C2 | cbramod | rand | 0.633 | 0.641 | 0.657 | 0.663 | 0.663 | 0.633 | 0.623 | 0.628 |
| C2 | biot | pre | 0.605 | 0.700 | 0.707 | 0.719 | 0.722 | 0.653 | 0.643 | 0.722 |
| C2 | biot | rand | 0.639 | 0.649 | 0.641 | 0.651 | 0.676 | 0.598 | 0.563 | 0.650 |
| C2 | reve | pre | 0.744 | 0.749 | 0.757 | 0.766 | 0.790 | 0.745 | 0.732 | 0.792 |
| C2 | reve | rand | 0.610 | 0.598 | 0.607 | 0.608 | 0.612 | 0.606 | 0.606 | 0.542 |
| C3 | labram | pre | 0.664 | 0.637 | 0.645 | 0.657 | 0.650 | 0.634 | 0.614 | 0.604 |
| C3 | labram | rand | 0.637 | 0.622 | 0.629 | 0.634 | 0.619 | 0.618 | 0.608 | 0.554 |
| C3 | cbramod | pre | 0.680 | 0.615 | 0.619 | 0.620 | 0.594 | 0.532 | 0.545 | 0.589 |
| C3 | cbramod | rand | 0.665 | 0.608 | 0.615 | 0.625 | 0.611 | 0.565 | 0.562 | 0.574 |
| C3 | biot | pre | 0.605 | 0.585 | 0.583 | 0.594 | 0.604 | 0.550 | 0.553 | 0.594 |
| C3 | biot | rand | 0.632 | 0.620 | 0.636 | 0.637 | 0.616 | 0.613 | 0.589 | 0.583 |
| C3 | reve | pre | 0.738 | 0.718 | 0.727 | 0.738 | 0.733 | 0.697 | 0.687 | 0.659 |
| C3 | reve | rand | 0.639 | 0.625 | 0.628 | 0.631 | 0.626 | 0.625 | 0.623 | 0.539 |
| D1 | labram | pre | 0.797 | 0.781 | 0.781 | 0.797 | 0.800 | 0.741 | 0.717 | 0.686 |
| D1 | labram | rand | 0.664 | 0.659 | 0.663 | 0.670 | 0.665 | 0.659 | 0.660 | 0.589 |
| D1 | cbramod | pre | 0.808 | 0.793 | 0.780 | 0.774 | 0.752 | 0.713 | 0.653 | 0.629 |
| D1 | cbramod | rand | 0.716 | 0.692 | 0.703 | 0.699 | 0.685 | 0.667 | 0.649 | 0.624 |
| D1 | biot | pre | 0.710 | 0.728 | 0.732 | 0.735 | 0.741 | 0.704 | 0.671 | 0.719 |
| D1 | biot | rand | 0.706 | 0.713 | 0.719 | 0.721 | 0.725 | 0.687 | 0.660 | 0.675 |
| D1 | reve | pre | 0.825 | 0.819 | 0.829 | 0.832 | 0.828 | 0.795 | 0.758 | 0.789 |
| D1 | reve | rand | 0.670 | 0.670 | 0.677 | 0.677 | 0.674 | 0.667 | 0.668 | 0.569 |

> Access level: **A2** (k labeled target samples; the k = 0 reference is A0). Constructs as in T11. LoRA only (item 17 d: full fine-tuning not added).

### F6 (48 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C2: labram pre AUC(k=50) - AUC(0) | 29 | +0.025 | 0.061 | +0.22 | 0.18 | 0.351 | 1 | indistinguishable |
| C2: labram rand AUC(k=50) - AUC(0) | 29 | -0.000 | 0.030 | -0.00 | 0.92 | 0.935 | 1 | indistinguishable |
| C2: cbramod pre AUC(k=50) - AUC(0) | 29 | +0.017 | 0.074 | +0.12 | 0.65 | 0.898 | 1 | indistinguishable |
| C2: cbramod rand AUC(k=50) - AUC(0) | 29 | +0.030 | 0.064 | +0.25 | 0.28 | 0.487 | 1 | indistinguishable |
| C2: biot pre AUC(k=50) - AUC(0) | 29 | +0.117 | 0.121 | +0.52 | 0.008 | 0.0296 | 0.288 | indistinguishable |
| C2: biot rand AUC(k=50) - AUC(0) | 29 | +0.037 | 0.086 | +0.23 | 0.49 | 0.742 | 1 | indistinguishable |
| C2: reve pre AUC(k=50) - AUC(0) | 29 | +0.046 | 0.049 | +0.50 | 0.0092 | 0.0316 | 0.323 | indistinguishable |
| C2: reve rand AUC(k=50) - AUC(0) | 29 | +0.002 | 0.027 | +0.05 | 0.73 | 0.935 | 1 | indistinguishable |
| C2: labram pretrained personal - exchanged at k=50 | 29 | +0.087 | 0.069 | +0.67 | 0.0013 | 0.00614 | 0.0499 | A > B |
| C2: cbramod pretrained personal - exchanged at k=50 | 29 | +0.101 | 0.109 | +0.50 | 0.026 | 0.0653 | 0.801 | indistinguishable |
| C2: biot pretrained personal - exchanged at k=50 | 29 | +0.079 | 0.095 | +0.44 | 0.02 | 0.0572 | 0.649 | indistinguishable |
| C2: reve pretrained personal - exchanged at k=50 | 29 | +0.058 | 0.046 | +0.67 | 0.00081 | 0.00431 | 0.0332 | A > B |
| C2: labram pretrained k=10 - random-init k=50 | 29 | +0.063 | 0.040 | +0.83 | 0.00027 | 0.00258 | 0.0118 | A > B |
| C2: cbramod pretrained k=10 - random-init k=50 | 29 | +0.097 | 0.071 | +0.73 | 0.00067 | 0.00431 | 0.0281 | A > B |
| C2: biot pretrained k=10 - random-init k=50 | 29 | +0.031 | 0.074 | +0.23 | 0.24 | 0.44 | 1 | indistinguishable |
| C2: reve pretrained k=10 - random-init k=50 | 29 | +0.145 | 0.058 | +1.35 | 2.6e-07 | 4.17e-06 | 1.2e-05 | A > B |
| C3: labram pre AUC(k=50) - AUC(0) | 29 | -0.014 | 0.067 | -0.12 | 0.92 | 0.935 | 1 | indistinguishable |
| C3: labram rand AUC(k=50) - AUC(0) | 29 | -0.018 | 0.042 | -0.23 | 0.88 | 0.935 | 1 | indistinguishable |
| C3: cbramod pre AUC(k=50) - AUC(0) | 29 | -0.086 | 0.093 | -0.50 | 0.011 | 0.0362 | 0.385 | indistinguishable |
| C3: cbramod rand AUC(k=50) - AUC(0) | 29 | -0.054 | 0.081 | -0.36 | 0.08 | 0.182 | 1 | indistinguishable |
| C3: biot pre AUC(k=50) - AUC(0) | 29 | -0.001 | 0.058 | -0.01 | 0.88 | 0.935 | 1 | indistinguishable |
| C3: biot rand AUC(k=50) - AUC(0) | 29 | -0.016 | 0.054 | -0.16 | 0.81 | 0.935 | 1 | indistinguishable |
| C3: reve pre AUC(k=50) - AUC(0) | 29 | -0.005 | 0.057 | -0.05 | 0.98 | 0.983 | 1 | indistinguishable |
| C3: reve rand AUC(k=50) - AUC(0) | 29 | -0.013 | 0.041 | -0.17 | 0.88 | 0.935 | 1 | indistinguishable |
| C3: labram pretrained personal - exchanged at k=50 | 29 | +0.036 | 0.085 | +0.23 | 0.039 | 0.0927 | 1 | indistinguishable |
| C3: cbramod pretrained personal - exchanged at k=50 | 29 | +0.049 | 0.125 | +0.21 | 0.28 | 0.487 | 1 | indistinguishable |
| C3: biot pretrained personal - exchanged at k=50 | 29 | +0.051 | 0.084 | +0.33 | 0.026 | 0.0653 | 0.801 | indistinguishable |
| C3: reve pretrained personal - exchanged at k=50 | 29 | +0.046 | 0.073 | +0.34 | 0.096 | 0.201 | 1 | indistinguishable |
| C3: labram pretrained k=10 - random-init k=50 | 29 | +0.026 | 0.043 | +0.33 | 0.088 | 0.191 | 1 | indistinguishable |
| C3: cbramod pretrained k=10 - random-init k=50 | 29 | +0.008 | 0.046 | +0.09 | 0.92 | 0.935 | 1 | indistinguishable |
| C3: biot pretrained k=10 - random-init k=50 | 29 | -0.033 | 0.030 | -0.59 | 0.0041 | 0.0164 | 0.152 | A < B |
| C3: reve pretrained k=10 - random-init k=50 | 29 | +0.101 | 0.048 | +1.14 | 2e-06 | 2.4e-05 | 8.99e-05 | A > B |
| D1: labram pre AUC(k=50) - AUC(0) | 29 | +0.003 | 0.048 | +0.03 | 0.85 | 0.935 | 1 | indistinguishable |
| D1: labram rand AUC(k=50) - AUC(0) | 29 | +0.001 | 0.027 | +0.02 | 0.8 | 0.935 | 1 | indistinguishable |
| D1: cbramod pre AUC(k=50) - AUC(0) | 29 | -0.055 | 0.108 | -0.28 | 0.42 | 0.646 | 1 | indistinguishable |
| D1: cbramod rand AUC(k=50) - AUC(0) | 29 | -0.030 | 0.070 | -0.23 | 0.38 | 0.609 | 1 | indistinguishable |
| D1: biot pre AUC(k=50) - AUC(0) | 29 | +0.031 | 0.076 | +0.22 | 0.37 | 0.609 | 1 | indistinguishable |
| D1: biot rand AUC(k=50) - AUC(0) | 29 | +0.019 | 0.058 | +0.17 | 0.56 | 0.797 | 1 | indistinguishable |
| D1: reve pre AUC(k=50) - AUC(0) | 29 | +0.002 | 0.046 | +0.03 | 0.69 | 0.914 | 1 | indistinguishable |
| D1: reve rand AUC(k=50) - AUC(0) | 29 | +0.004 | 0.026 | +0.09 | 0.55 | 0.797 | 1 | indistinguishable |
| D1: labram pretrained personal - exchanged at k=50 | 29 | +0.083 | 0.070 | +0.64 | 0.0023 | 0.0102 | 0.0889 | A > B |
| D1: cbramod pretrained personal - exchanged at k=50 | 29 | +0.100 | 0.154 | +0.35 | 0.16 | 0.311 | 1 | indistinguishable |
| D1: biot pretrained personal - exchanged at k=50 | 29 | +0.070 | 0.078 | +0.48 | 0.015 | 0.0443 | 0.487 | indistinguishable |
| D1: reve pretrained personal - exchanged at k=50 | 29 | +0.070 | 0.054 | +0.70 | 0.00055 | 0.00431 | 0.0237 | A > B |
| D1: labram pretrained k=10 - random-init k=50 | 29 | +0.116 | 0.045 | +1.38 | 2e-07 | 4.17e-06 | 9.63e-06 | A > B |
| D1: cbramod pretrained k=10 - random-init k=50 | 29 | +0.094 | 0.071 | +0.71 | 0.00081 | 0.00431 | 0.0332 | A > B |
| D1: biot pretrained k=10 - random-init k=50 | 29 | +0.007 | 0.043 | +0.09 | 0.75 | 0.935 | 1 | indistinguishable |
| D1: reve pretrained k=10 - random-init k=50 | 29 | +0.154 | 0.051 | +1.62 | 7.5e-09 | 3.58e-07 | 3.58e-07 | A > B |

## T12. Fine-tuned pretrained FMs against the A0 task-specific comparators (descriptive; A0 vs A0; MDE from the real paired differences; 'indistinguishable' where |diff| < MDE; no p-values; outside the registered families)

| cell | model | mode | AUC | vs EEGNet ERM (diff, reading) | vs spectral view (diff, reading) | vs validation-chosen classical (view, diff, reading) |
|---|---|---|---|---|---|---|
| C1 | labram | lora | 0.730 | +0.044 (ind., MDE 0.095) | -0.068 (ind., MDE 0.070) | riem: +0.312 (A>B, MDE 0.119) |
| C1 | labram | full | 0.725 | +0.039 (ind., MDE 0.093) | -0.074 (ind., MDE 0.081) | riem: +0.307 (A>B, MDE 0.119) |
| C1 | cbramod | lora | 0.756 | +0.070 (ind., MDE 0.097) | -0.043 (ind., MDE 0.084) | riem: +0.338 (A>B, MDE 0.129) |
| C1 | cbramod | full | 0.757 | +0.071 (ind., MDE 0.083) | -0.042 (ind., MDE 0.077) | riem: +0.339 (A>B, MDE 0.123) |
| C1 | biot | lora | 0.672 | -0.015 (ind., MDE 0.088) | -0.127 (A<B, MDE 0.055) | riem: +0.254 (A>B, MDE 0.142) |
| C1 | biot | full | 0.697 | +0.011 (ind., MDE 0.098) | -0.101 (A<B, MDE 0.059) | riem: +0.280 (A>B, MDE 0.145) |
| C1 | reve | lora | 0.770 | +0.084 (ind., MDE 0.090) | -0.028 (ind., MDE 0.077) | riem: +0.352 (A>B, MDE 0.133) |
| C1 | reve | full | 0.784 | +0.098 (A>B, MDE 0.091) | -0.014 (ind., MDE 0.078) | riem: +0.366 (A>B, MDE 0.136) |
| C2 | labram | lora | 0.708 | -0.024 (ind., MDE 0.036) | +0.067 (ind., MDE 0.079) | spectral: +0.067 (ind., MDE 0.079) |
| C2 | labram | full | 0.707 | -0.026 (ind., MDE 0.041) | +0.065 (ind., MDE 0.071) | spectral: +0.065 (ind., MDE 0.071) |
| C2 | cbramod | lora | 0.725 | -0.007 (ind., MDE 0.042) | +0.083 (A>B, MDE 0.075) | spectral: +0.083 (A>B, MDE 0.075) |
| C2 | cbramod | full | 0.752 | +0.019 (ind., MDE 0.040) | +0.110 (A>B, MDE 0.082) | spectral: +0.110 (A>B, MDE 0.082) |
| C2 | biot | lora | 0.603 | -0.129 (A<B, MDE 0.073) | -0.038 (ind., MDE 0.057) | spectral: -0.038 (ind., MDE 0.057) |
| C2 | biot | full | 0.618 | -0.114 (A<B, MDE 0.057) | -0.023 (ind., MDE 0.055) | spectral: -0.023 (ind., MDE 0.055) |
| C2 | reve | lora | 0.744 | +0.012 (ind., MDE 0.032) | +0.103 (A>B, MDE 0.073) | spectral: +0.103 (A>B, MDE 0.073) |
| C2 | reve | full | 0.740 | +0.008 (ind., MDE 0.037) | +0.099 (A>B, MDE 0.065) | spectral: +0.099 (A>B, MDE 0.065) |
| C3 | labram | lora | 0.671 | -0.055 (A<B, MDE 0.025) | +0.050 (A>B, MDE 0.029) | riem: -0.069 (A<B, MDE 0.031) |
| C3 | labram | full | 0.666 | -0.060 (A<B, MDE 0.025) | +0.046 (A>B, MDE 0.028) | riem: -0.073 (A<B, MDE 0.030) |
| C3 | cbramod | lora | 0.689 | -0.037 (A<B, MDE 0.027) | +0.068 (A>B, MDE 0.038) | riem: -0.050 (A<B, MDE 0.038) |
| C3 | cbramod | full | 0.698 | -0.028 (ind., MDE 0.030) | +0.078 (A>B, MDE 0.039) | riem: -0.041 (ind., MDE 0.042) |
| C3 | biot | lora | 0.617 | -0.110 (A<B, MDE 0.036) | -0.004 (ind., MDE 0.028) | riem: -0.123 (A<B, MDE 0.043) |
| C3 | biot | full | 0.611 | -0.115 (A<B, MDE 0.032) | -0.010 (ind., MDE 0.025) | riem: -0.128 (A<B, MDE 0.042) |
| C3 | reve | lora | 0.738 | +0.012 (ind., MDE 0.032) | +0.117 (A>B, MDE 0.038) | riem: -0.001 (ind., MDE 0.028) |
| C3 | reve | full | 0.732 | +0.006 (ind., MDE 0.030) | +0.112 (A>B, MDE 0.039) | riem: -0.007 (ind., MDE 0.033) |

## C1. Compute used (GPU-h) against the projections

- **F5 (E3 fits):** 94.5 GPU-h (single worker; sum of per-fit seconds = wall-clock GPU time), against the item 17 projection of 97.1 GPU-h (formula) and the 100 GPU-h trigger; the monitor's final projection was 94.4 GPU-h (ratio 0.973). **No trigger fired.** The two groups timed while two workers briefly shared the GPU are in this sum at their (inflated) measured seconds, so the figure is slightly conservative.
- **F6 prep inside F5 (adapter learning-rate selection):** 2.1 GPU-h. **F6 (base D1 fits and adapters):** 19.6 GPU-h (excluding 1 record(s) whose seconds span a pause: [('D1', 'reve', 'rand', 2, 'sub-25')]). F6 total 21.7 GPU-h against the 40 GPU-h budget and the monitor's projection of 22.2 GPU-h (the first projection, from CBraMod seed 0, was 17.6 GPU-h). The k grid stayed at {0, 5, 10, 20, 50}.
- **E3 total (F5 + F6 + prep):** 116.2 GPU-h. The B14 diagnostic ran on CPU (about 10 minutes, 2 threads) and cost no GPU time.

| block | F5 GPU-h | F6 GPU-h |
|---|---|---|
| labram:pre | 7.07 | 1.72 |
| labram:rand | 6.93 | 1.71 |
| cbramod:pre | 13.40 | 2.92 |
| cbramod:rand | 13.37 | 2.86 |
| biot:pre | 4.20 | 1.15 |
| biot:rand | 4.23 | 1.14 |
| reve:pre | 22.33 | 3.93 |
| reve:rand | 22.94 | 4.18 |

**Retries and fallbacks in E3:** the logistic-regression retry rule (item 14) and the CSP fallback (item 15) do not apply to fine-tuning; none occurred. Non-finite losses: 0 of 9920 tuning fits diverged, 0 refits diverged, 0 of 41760 F6 adapter fits diverged (no run stopped).
Chosen learning rates (F5 groups): full 1e-05: 331; full 5e-05: 586; full 0.0002: 143; full 0.001: 180; lora 1e-05: 34; lora 5e-05: 259; lora 0.0002: 583; lora 0.001: 364. The grid edges (1e-5 and 1e-3) were chosen in 909 of 2480 groups.

## Limitations specific to E3 (carried into the writeup)
- **Known recipe differences, listed per my item 17 g and not implemented:** REVE's own fine-tuning uses linear probe then fine-tune, Mixup, LoRA on Q/K/V/O, and model souping (arXiv 2510.21585; source I supplied, not re-checked). Also: 20 epochs, final-epoch weights, no early stopping (Lee et al. 2025, arXiv 2507.01196, per my notes), whereas CBraMod's published recipe uses 50 epochs (arXiv 2412.07236 Table 6, per my notes); 50 epochs would have exceeded the trigger.
- **Implementation choices not fixed by the frozen text (item 19):** a LayerNorm + linear head with the Section 4 primary pooling for every model; LoRA on every `nn.Linear` of the encoder; training epochs capped at 100 per subject; adapters (F6) trained with the same 20-epoch recipe, with a learning rate chosen on two source-validation pseudo-targets per fold (D1 reuses the value of the C3 fold of the same subject, and its base learning rate comes from the C3 tuning); F6 target-only = same initial encoder, zero LoRA update, fresh head; exchanged adapter = the next subject's support (P3 convention); the secondary split B (support = session 1, query = session 2) was not run for F6.
- **Grid coverage:** the registered learning-rate grid is coarse (4 values) and its edges were chosen in 37% of groups; a wider grid could change fine-tuned levels. Seeds: 5 fine-tuned vs 3 frozen; the frozen reference is not re-run with 5 seeds.
- Construct and access-level limits as in the pre-E3 report (STEW time-on-task confound, 14-channel montage without midline, BIOT channel-embedding mismatch, CBraMod 4.92M parameters (B13), single source dataset in the primary cross-dataset cells, ICLabel vs EOG-proxy cleaning). F6 is A2 for k > 0 and must not be ranked against A0 methods without the label.

## Not run
P4 pooled training and its full-data sensitivity run, the EOG-proxy arm, F6 full fine-tuning (item 17 d), F6 split B. Phase 5 (analysis and writeup) has not started.
