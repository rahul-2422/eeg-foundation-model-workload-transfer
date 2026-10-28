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
