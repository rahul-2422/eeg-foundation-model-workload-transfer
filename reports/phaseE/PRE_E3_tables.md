## T0. Mean per-subject AUC by cell and method (seed-averaged; A0 access level; one construct per column, see header)

Access level A0 (no target data) for every column except the A1 rows in T3. Construct per cell: **C1** harmonized extreme, COG-BCI -> STEW (cross-dataset); **C2** harmonized extreme, STEW -> COG-BCI (cross-dataset); **C3** MATB graded 3-class (within-dataset); **C4** within-task load contrast, memory vs listening (within-dataset); **D1** COG-BCI harmonized extreme (within-dataset); **D2** STEW rest vs SIMKAP (within-dataset).

| method | C1 | C2 | C3 | C4 | D1 | D2 |
|---|---|---|---|---|---|---|
| labram (pretrained, primary setting) | 0.677 | 0.668 | 0.661 | 0.550 | 0.722 | 0.826 |
| labram (random-init, primary setting) | 0.682 | 0.661 | 0.607 | 0.521 | 0.657 | 0.748 |
| cbramod (pretrained, primary setting) | 0.549 | 0.585 | 0.578 | 0.520 | 0.613 | 0.689 |
| cbramod (random-init, primary setting) | 0.558 | 0.614 | 0.603 | 0.532 | 0.632 | 0.721 |
| biot (pretrained, primary setting) | 0.653 | 0.548 | 0.617 | 0.560 | 0.725 | 0.847 |
| biot (random-init, primary setting) | 0.788 | 0.592 | 0.617 | 0.556 | 0.714 | 0.868 |
| reve (pretrained, primary setting) | 0.670 | 0.734 | 0.714 | 0.574 | 0.787 | 0.875 |
| reve (random-init, primary setting) | 0.540 | 0.541 | 0.596 | 0.531 | 0.613 | 0.687 |
| classical: spectral | 0.799 | 0.641 | 0.621 | 0.575 | 0.725 | 0.864 |
| classical: riem | 0.418 | 0.592 | 0.739 | 0.590 | 0.738 | 0.812 |
| classical: csp | 0.648 | 0.548 | 0.716 | 0.548 | 0.684 | 0.837† |
| EEGNet ERM | 0.686 | 0.732 | 0.726 | 0.602 | 0.813 | 0.882 |
| view chosen by validation AUC (classical) | riem | spectral | riem | riem | spectral | spectral |

† = at least one CSP numerical-fallback fit among the seeds (D2: 1 in seed 1, 2 in seed 2; item 15).

Validation AUCs behind the classical-view choice (mean over folds and seeds; training/source subjects only): C1: spectral 0.724, riem 0.726, csp 0.644; C2: spectral 0.887, riem 0.846, csp 0.857; C3: spectral 0.633, riem 0.728, csp 0.708; C4: spectral 0.576, riem 0.586, csp 0.541; D1: spectral 0.737, riem 0.732, csp 0.679; D2: spectral 0.874, riem 0.802, csp 0.817.

> Access level: **A0**. Construct: **harmonized extreme, cross-dataset**. Pretrained arm, primary setting, seed-averaged per-subject AUC.

### F1 (36 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C1: labram pretrained - random-init | 34 | -0.005 | 0.068 | -0.04 | 0.69 | 0.726 | 1 | indistinguishable |
| C1: cbramod pretrained - random-init | 34 | -0.009 | 0.040 | -0.11 | 0.52 | 0.618 | 1 | indistinguishable |
| C1: biot pretrained - random-init | 34 | -0.135 | 0.053 | -1.26 | 1.7e-07 | 6.22e-06 | 6.22e-06 | A < B |
| C1: reve pretrained - random-init | 34 | +0.130 | 0.090 | +0.71 | 0.00046 | 0.000958 | 0.00976 | A > B |
| C1: labram - riem (validation-chosen classical) | 34 | +0.259 | 0.127 | +1.01 | 3.6e-06 | 2.16e-05 | 0.000116 | A > B |
| C1: cbramod - riem (validation-chosen classical) | 34 | +0.131 | 0.135 | +0.48 | 0.012 | 0.0194 | 0.178 | indistinguishable |
| C1: biot - riem (validation-chosen classical) | 34 | +0.235 | 0.146 | +0.80 | 6.2e-05 | 0.000171 | 0.00148 | A > B |
| C1: reve - riem (validation-chosen classical) | 34 | +0.252 | 0.119 | +1.05 | 1.3e-06 | 2.16e-05 | 4.61e-05 | A > B |
| C1: labram - EEGNet ERM | 34 | -0.009 | 0.082 | -0.06 | 0.65 | 0.707 | 1 | indistinguishable |
| C1: cbramod - EEGNet ERM | 34 | -0.137 | 0.078 | -0.88 | 2.1e-05 | 9.53e-05 | 0.000614 | A < B |
| C1: biot - EEGNet ERM | 34 | -0.033 | 0.079 | -0.21 | 0.13 | 0.189 | 1 | indistinguishable |
| C1: reve - EEGNet ERM | 34 | -0.016 | 0.090 | -0.09 | 0.57 | 0.636 | 1 | indistinguishable |
| C1: labram - cbramod | 34 | +0.128 | 0.074 | +0.86 | 4.7e-05 | 0.00014 | 0.00119 | A > B |
| C1: labram - biot | 34 | +0.024 | 0.076 | +0.16 | 0.28 | 0.37 | 1 | indistinguishable |
| C1: labram - reve | 34 | +0.007 | 0.079 | +0.04 | 0.79 | 0.81 | 1 | indistinguishable |
| C1: cbramod - biot | 34 | -0.104 | 0.056 | -0.91 | 1.9e-05 | 9.53e-05 | 0.000573 | A < B |
| C1: cbramod - reve | 34 | -0.121 | 0.086 | -0.69 | 0.00043 | 0.000958 | 0.00947 | A < B |
| C1: biot - reve | 34 | -0.017 | 0.089 | -0.09 | 0.53 | 0.618 | 1 | indistinguishable |
| C2: labram pretrained - random-init | 29 | +0.007 | 0.027 | +0.14 | 0.3 | 0.378 | 1 | indistinguishable |
| C2: cbramod pretrained - random-init | 29 | -0.029 | 0.038 | -0.41 | 0.082 | 0.123 | 1 | indistinguishable |
| C2: biot pretrained - random-init | 29 | -0.044 | 0.028 | -0.84 | 0.00048 | 0.000958 | 0.00976 | A < B |
| C2: reve pretrained - random-init | 29 | +0.193 | 0.058 | +1.80 | 2.8e-06 | 2.16e-05 | 9.68e-05 | A > B |
| C2: labram - spectral (validation-chosen classical) | 29 | +0.026 | 0.082 | +0.17 | 0.29 | 0.378 | 1 | indistinguishable |
| C2: cbramod - spectral (validation-chosen classical) | 29 | -0.056 | 0.067 | -0.45 | 0.03 | 0.0466 | 0.417 | indistinguishable |
| C2: biot - spectral (validation-chosen classical) | 29 | -0.093 | 0.064 | -0.79 | 0.00041 | 0.000958 | 0.00936 | A < B |
| C2: reve - spectral (validation-chosen classical) | 29 | +0.092 | 0.076 | +0.65 | 0.0021 | 0.0039 | 0.0371 | A > B |
| C2: labram - EEGNet ERM | 29 | -0.065 | 0.043 | -0.81 | 0.00048 | 0.000958 | 0.00976 | A < B |
| C2: cbramod - EEGNet ERM | 29 | -0.147 | 0.042 | -1.87 | 3.5e-06 | 2.16e-05 | 0.000116 | A < B |
| C2: biot - EEGNet ERM | 29 | -0.184 | 0.098 | -1.01 | 4.2e-05 | 0.00014 | 0.00113 | A < B |
| C2: reve - EEGNet ERM | 29 | +0.001 | 0.038 | +0.02 | 0.92 | 0.922 | 1 | indistinguishable |
| C2: labram - cbramod | 29 | +0.083 | 0.038 | +1.16 | 4.6e-05 | 0.00014 | 0.00119 | A > B |
| C2: labram - biot | 29 | +0.119 | 0.102 | +0.63 | 0.0029 | 0.0053 | 0.0501 | A > B |
| C2: labram - reve | 29 | -0.066 | 0.059 | -0.60 | 0.0081 | 0.0138 | 0.129 | A < B |
| C2: cbramod - biot | 29 | +0.036 | 0.082 | +0.24 | 0.18 | 0.244 | 1 | indistinguishable |
| C2: cbramod - reve | 29 | -0.149 | 0.046 | -1.73 | 3.5e-06 | 2.16e-05 | 0.000116 | A < B |
| C2: biot - reve | 29 | -0.185 | 0.079 | -1.26 | 2.9e-05 | 0.000114 | 0.000801 | A < B |

> Access level: **A0**. Construct: **MATB graded 3-class, within-dataset**. Pretrained arm, primary setting, seed-averaged per-subject AUC.

### F2a (18 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C3: labram pretrained - random-init | 29 | +0.053 | 0.023 | +1.24 | 2.4e-06 | 4.29e-06 | 2.15e-05 | A > B |
| C3: cbramod pretrained - random-init | 29 | -0.025 | 0.010 | -1.37 | 4.1e-07 | 8.2e-07 | 4.1e-06 | A < B |
| C3: biot pretrained - random-init | 29 | +0.000 | 0.020 | +0.01 | 0.73 | 0.733 | 0.733 | indistinguishable |
| C3: reve pretrained - random-init | 29 | +0.118 | 0.027 | +2.35 | 3.7e-09 | 1.68e-08 | 6.71e-08 | A > B |
| C3: labram - riem (validation-chosen classical) | 29 | -0.079 | 0.041 | -1.04 | 1.4e-05 | 2.07e-05 | 9.67e-05 | A < B |
| C3: cbramod - riem (validation-chosen classical) | 29 | -0.162 | 0.034 | -2.56 | 3.7e-09 | 1.68e-08 | 6.71e-08 | A < B |
| C3: biot - riem (validation-chosen classical) | 29 | -0.122 | 0.040 | -1.66 | 9.3e-08 | 2.1e-07 | 1.02e-06 | A < B |
| C3: reve - riem (validation-chosen classical) | 29 | -0.025 | 0.031 | -0.44 | 0.029 | 0.0327 | 0.0872 | indistinguishable |
| C3: labram - EEGNet ERM | 29 | -0.066 | 0.030 | -1.17 | 3.4e-06 | 5.51e-06 | 2.69e-05 | A < B |
| C3: cbramod - EEGNet ERM | 29 | -0.149 | 0.025 | -3.27 | 3.7e-09 | 1.68e-08 | 6.71e-08 | A < B |
| C3: biot - EEGNet ERM | 29 | -0.109 | 0.033 | -1.79 | 7.5e-09 | 2.24e-08 | 1.04e-07 | A < B |
| C3: reve - EEGNet ERM | 29 | -0.012 | 0.028 | -0.23 | 0.18 | 0.194 | 0.366 | indistinguishable |
| C3: labram - cbramod | 29 | +0.083 | 0.023 | +1.93 | 7.5e-09 | 2.24e-08 | 1.04e-07 | A > B |
| C3: labram - biot | 29 | +0.044 | 0.029 | +0.82 | 0.00016 | 0.0002 | 0.000779 | A > B |
| C3: labram - reve | 29 | -0.054 | 0.034 | -0.86 | 0.00012 | 0.000172 | 0.000744 | A < B |
| C3: cbramod - biot | 29 | -0.039 | 0.025 | -0.84 | 0.00033 | 0.000399 | 0.00133 | A < B |
| C3: cbramod - reve | 29 | -0.137 | 0.027 | -2.74 | 3.7e-09 | 1.68e-08 | 6.71e-08 | A < B |
| C3: biot - reve | 29 | -0.097 | 0.034 | -1.56 | 5.2e-08 | 1.34e-07 | 6.26e-07 | A < B |

> Access level: **A0**. Construct: **within-task load contrast (memory vs listening), within-dataset**. Pretrained arm, primary setting, seed-averaged per-subject AUC.

### F2b (18 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C4: labram pretrained - random-init | 65 | +0.029 | 0.011 | +0.98 | 6.1e-09 | 1.49e-08 | 7.37e-08 | A > B |
| C4: cbramod pretrained - random-init | 65 | -0.012 | 0.006 | -0.73 | 8.2e-07 | 1.14e-06 | 4.92e-06 | A < B |
| C4: biot pretrained - random-init | 65 | +0.004 | 0.012 | +0.11 | 0.33 | 0.325 | 0.325 | indistinguishable |
| C4: reve pretrained - random-init | 65 | +0.043 | 0.009 | +1.66 | 4.6e-12 | 2.76e-11 | 7.37e-11 | A > B |
| C4: labram - riem (validation-chosen classical) | 65 | -0.040 | 0.015 | -0.96 | 6.6e-09 | 1.49e-08 | 7.37e-08 | A < B |
| C4: cbramod - riem (validation-chosen classical) | 65 | -0.070 | 0.018 | -1.40 | 7.7e-11 | 2.79e-10 | 1.08e-09 | A < B |
| C4: biot - riem (validation-chosen classical) | 65 | -0.031 | 0.020 | -0.55 | 0.00012 | 0.000154 | 0.000601 | A < B |
| C4: reve - riem (validation-chosen classical) | 65 | -0.017 | 0.014 | -0.42 | 0.0013 | 0.00158 | 0.00527 | A < B |
| C4: labram - EEGNet ERM | 65 | -0.052 | 0.013 | -1.40 | 4.8e-11 | 2.15e-10 | 7.18e-10 | A < B |
| C4: cbramod - EEGNet ERM | 65 | -0.082 | 0.015 | -1.88 | 3.8e-12 | 2.76e-11 | 6.51e-11 | A < B |
| C4: biot - EEGNet ERM | 65 | -0.042 | 0.019 | -0.79 | 1.4e-07 | 2.31e-07 | 1.13e-06 | A < B |
| C4: reve - EEGNet ERM | 65 | -0.028 | 0.011 | -0.87 | 3.3e-08 | 6.58e-08 | 3.29e-07 | A < B |
| C4: labram - cbramod | 65 | +0.030 | 0.012 | +0.88 | 5.9e-08 | 1.07e-07 | 5.34e-07 | A > B |
| C4: labram - biot | 65 | -0.009 | 0.012 | -0.26 | 0.029 | 0.031 | 0.0586 | indistinguishable |
| C4: labram - reve | 65 | -0.023 | 0.011 | -0.76 | 3.2e-07 | 4.74e-07 | 2.21e-06 | A < B |
| C4: cbramod - biot | 65 | -0.039 | 0.014 | -0.98 | 5e-10 | 1.51e-09 | 6.55e-09 | A < B |
| C4: cbramod - reve | 65 | -0.053 | 0.009 | -2.07 | 2.4e-12 | 2.76e-11 | 4.33e-11 | A < B |
| C4: biot - reve | 65 | -0.014 | 0.015 | -0.33 | 0.0077 | 0.00871 | 0.0232 | indistinguishable |

> Access level: **A0**. Construct: **harmonized extreme, within-dataset**. Pretrained arm, primary setting, seed-averaged per-subject AUC.

### F2c (36 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| D1: labram pretrained - random-init | 29 | +0.065 | 0.023 | +1.50 | 2.6e-08 | 1.04e-07 | 7.3e-07 | A > B |
| D1: cbramod pretrained - random-init | 29 | -0.019 | 0.022 | -0.46 | 0.022 | 0.0337 | 0.302 | indistinguishable |
| D1: biot pretrained - random-init | 29 | +0.011 | 0.037 | +0.16 | 0.14 | 0.17 | 1 | indistinguishable |
| D1: reve pretrained - random-init | 29 | +0.174 | 0.045 | +2.08 | 5.2e-08 | 1.71e-07 | 1.36e-06 | A > B |
| D1: labram - spectral (validation-chosen classical) | 29 | -0.003 | 0.052 | -0.03 | 1 | 1 | 1 | indistinguishable |
| D1: cbramod - spectral (validation-chosen classical) | 29 | -0.112 | 0.038 | -1.61 | 1.9e-08 | 8.38e-08 | 5.4e-07 | A < B |
| D1: biot - spectral (validation-chosen classical) | 29 | +0.000 | 0.040 | +0.00 | 0.98 | 1 | 1 | indistinguishable |
| D1: reve - spectral (validation-chosen classical) | 29 | +0.062 | 0.049 | +0.68 | 0.00041 | 0.000816 | 0.00816 | A > B |
| D1: labram - EEGNet ERM | 29 | -0.092 | 0.040 | -1.23 | 1.1e-06 | 2.94e-06 | 2.63e-05 | A < B |
| D1: cbramod - EEGNet ERM | 29 | -0.200 | 0.033 | -3.23 | 3.7e-09 | 2.68e-08 | 1.23e-07 | A < B |
| D1: biot - EEGNet ERM | 29 | -0.088 | 0.048 | -0.99 | 7.6e-06 | 1.82e-05 | 0.000167 | A < B |
| D1: reve - EEGNet ERM | 29 | -0.027 | 0.040 | -0.36 | 0.1 | 0.13 | 0.908 | indistinguishable |
| D1: labram - cbramod | 29 | +0.109 | 0.032 | +1.86 | 3.7e-09 | 2.68e-08 | 1.23e-07 | A > B |
| D1: labram - biot | 29 | -0.003 | 0.058 | -0.03 | 0.81 | 0.863 | 1 | indistinguishable |
| D1: labram - reve | 29 | -0.065 | 0.050 | -0.70 | 0.00041 | 0.000816 | 0.00816 | A < B |
| D1: cbramod - biot | 29 | -0.112 | 0.049 | -1.25 | 5.1e-07 | 1.41e-06 | 1.22e-05 | A < B |
| D1: cbramod - reve | 29 | -0.174 | 0.039 | -2.41 | 1.1e-08 | 5.75e-08 | 3.35e-07 | A < B |
| D1: biot - reve | 29 | -0.062 | 0.060 | -0.55 | 0.0075 | 0.0134 | 0.127 | A < B |
| D2: labram pretrained - random-init | 34 | +0.077 | 0.046 | +0.82 | 3.5e-05 | 7.85e-05 | 0.000733 | A > B |
| D2: cbramod pretrained - random-init | 34 | -0.032 | 0.041 | -0.38 | 0.043 | 0.059 | 0.469 | indistinguishable |
| D2: biot pretrained - random-init | 34 | -0.021 | 0.037 | -0.28 | 0.036 | 0.0516 | 0.466 | indistinguishable |
| D2: reve pretrained - random-init | 34 | +0.187 | 0.071 | +1.31 | 1.1e-07 | 3.16e-07 | 2.63e-06 | A > B |
| D2: labram - spectral (validation-chosen classical) | 34 | -0.038 | 0.043 | -0.45 | 0.015 | 0.0238 | 0.218 | indistinguishable |
| D2: cbramod - spectral (validation-chosen classical) | 34 | -0.175 | 0.039 | -2.24 | 2.3e-10 | 4.19e-09 | 8.38e-09 | A < B |
| D2: biot - spectral (validation-chosen classical) | 34 | -0.017 | 0.043 | -0.20 | 0.14 | 0.172 | 1 | indistinguishable |
| D2: reve - spectral (validation-chosen classical) | 34 | +0.011 | 0.062 | +0.09 | 0.4 | 0.447 | 1 | indistinguishable |
| D2: labram - EEGNet ERM | 34 | -0.056 | 0.064 | -0.43 | 0.011 | 0.0196 | 0.183 | indistinguishable |
| D2: cbramod - EEGNet ERM | 34 | -0.192 | 0.060 | -1.59 | 2.2e-09 | 2.65e-08 | 7.52e-08 | A < B |
| D2: biot - EEGNet ERM | 34 | -0.035 | 0.071 | -0.24 | 0.036 | 0.0516 | 0.466 | indistinguishable |
| D2: reve - EEGNet ERM | 34 | -0.007 | 0.047 | -0.07 | 0.7 | 0.761 | 1 | indistinguishable |
| D2: labram - cbramod | 34 | +0.136 | 0.043 | +1.58 | 6.4e-09 | 3.84e-08 | 1.98e-07 | A > B |
| D2: labram - biot | 34 | -0.021 | 0.044 | -0.24 | 0.18 | 0.208 | 1 | indistinguishable |
| D2: labram - reve | 34 | -0.049 | 0.066 | -0.37 | 0.0065 | 0.0123 | 0.117 | indistinguishable |
| D2: cbramod - biot | 34 | -0.158 | 0.044 | -1.78 | 2.3e-10 | 4.19e-09 | 8.38e-09 | A < B |
| D2: cbramod - reve | 34 | -0.186 | 0.064 | -1.44 | 4.3e-08 | 1.55e-07 | 1.17e-06 | A < B |
| D2: biot - reve | 34 | -0.028 | 0.073 | -0.19 | 0.084 | 0.112 | 0.842 | indistinguishable |

> Access level: **A1** (unlabeled target data; EA, re-centering, CORAL, DANN) versus the A0 version of the same method. Construct: **harmonized extreme, cross-dataset**. Rows containing a CSP view with fallback fits are listed in T5.

### F3 (18 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C1: EA + Riemannian - Riemannian | 34 | +0.056 | 0.093 | +0.30 | 0.057 | 0.128 | 0.627 | indistinguishable |
| C1: EA + CSP - CSP | 34 | +0.002 | 0.122 | +0.01 | 1 | 1 | 1 | indistinguishable |
| C1: re-centering + Riemannian - Riemannian | 34 | -0.001 | 0.053 | -0.01 | 0.3 | 0.417 | 1 | indistinguishable |
| C1: EA + labram probe - labram probe (no alignment) | 34 | -0.006 | 0.077 | -0.04 | 0.99 | 1 | 1 | indistinguishable |
| C1: EA + cbramod probe - cbramod probe (no alignment) | 34 | -0.006 | 0.037 | -0.08 | 0.97 | 1 | 1 | indistinguishable |
| C1: EA + biot probe - biot probe (no alignment) | 34 | -0.040 | 0.070 | -0.29 | 0.2 | 0.354 | 1 | indistinguishable |
| C1: EA + reve probe - reve probe (no alignment) | 34 | -0.025 | 0.079 | -0.16 | 0.38 | 0.487 | 1 | indistinguishable |
| C1: CORAL-EEGNet - EEGNet ERM | 34 | +0.024 | 0.030 | +0.40 | 0.012 | 0.0449 | 0.175 | indistinguishable |
| C1: DANN-EEGNet - EEGNet ERM | 34 | +0.040 | 0.032 | +0.62 | 0.0015 | 0.0132 | 0.025 | A > B |
| C2: EA + Riemannian - Riemannian | 29 | +0.003 | 0.024 | +0.06 | 0.96 | 1 | 1 | indistinguishable |
| C2: EA + CSP - CSP | 29 | -0.011 | 0.019 | -0.32 | 0.18 | 0.354 | 1 | indistinguishable |
| C2: re-centering + Riemannian - Riemannian | 29 | +0.012 | 0.020 | +0.33 | 0.041 | 0.105 | 0.492 | indistinguishable |
| C2: EA + labram probe - labram probe (no alignment) | 29 | -0.018 | 0.064 | -0.15 | 0.29 | 0.417 | 1 | indistinguishable |
| C2: EA + cbramod probe - cbramod probe (no alignment) | 29 | -0.034 | 0.029 | -0.64 | 0.0036 | 0.0218 | 0.0581 | A < B |
| C2: EA + biot probe - biot probe (no alignment) | 29 | -0.022 | 0.031 | -0.38 | 0.031 | 0.0943 | 0.409 | indistinguishable |
| C2: EA + reve probe - reve probe (no alignment) | 29 | -0.050 | 0.037 | -0.74 | 0.00077 | 0.0132 | 0.0139 | A < B |
| C2: CORAL-EEGNet - EEGNet ERM | 29 | -0.016 | 0.014 | -0.59 | 0.0076 | 0.0341 | 0.114 | A < B |
| C2: DANN-EEGNet - EEGNet ERM | 29 | -0.008 | 0.016 | -0.28 | 0.22 | 0.363 | 1 | indistinguishable |

## T4. Frozen label efficiency (P3), mean AUC over target subjects, primary split (support = sessions 1-2 prefix, query = session 3). Access level A2 for k > 0; k = 0 is the A0 population reference.

> Construct: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded; D1 COG-BCI harmonized extreme. 'personal' = the held-out subject's own support; 'exchanged' = another subject's support; 'target-only' = random-init model trained on the k samples only.

| cell | model | init | personal k=0 | personal k=5 | personal k=10 | personal k=20 | personal k=50 | exchanged k=20 | exchanged k=50 | target-only k=50 |
|---|---|---|---|---|---|---|---|---|---|---|
| C2 | labram | pre | 0.691 | 0.697 | 0.694 | 0.693 | 0.710 | 0.637 | 0.608 | 0.697 |
| C2 | labram | rand | 0.685 | 0.674 | 0.675 | 0.684 | 0.664 | 0.662 | 0.640 | 0.639 |
| C2 | cbramod | pre | 0.589 | 0.577 | 0.577 | 0.579 | 0.590 | 0.583 | 0.577 | 0.553 |
| C2 | cbramod | rand | 0.622 | 0.642 | 0.645 | 0.640 | 0.632 | 0.623 | 0.607 | 0.620 |
| C2 | biot | pre | 0.541 | 0.678 | 0.690 | 0.712 | 0.722 | 0.626 | 0.623 | 0.724 |
| C2 | biot | rand | 0.585 | 0.614 | 0.649 | 0.671 | 0.686 | 0.594 | 0.585 | 0.704 |
| C2 | reve | pre | 0.743 | 0.769 | 0.776 | 0.788 | 0.817 | 0.744 | 0.736 | 0.808 |
| C2 | reve | rand | 0.559 | 0.566 | 0.563 | 0.564 | 0.573 | 0.570 | 0.566 | 0.561 |
| C3 | labram | pre | 0.660 | 0.617 | 0.616 | 0.615 | 0.617 | 0.603 | 0.582 | 0.600 |
| C3 | labram | rand | 0.623 | 0.594 | 0.595 | 0.592 | 0.584 | 0.591 | 0.582 | 0.572 |
| C3 | cbramod | pre | 0.572 | 0.569 | 0.569 | 0.566 | 0.566 | 0.561 | 0.563 | 0.530 |
| C3 | cbramod | rand | 0.588 | 0.588 | 0.585 | 0.591 | 0.589 | 0.575 | 0.571 | 0.573 |
| C3 | biot | pre | 0.603 | 0.549 | 0.545 | 0.570 | 0.585 | 0.548 | 0.543 | 0.579 |
| C3 | biot | rand | 0.615 | 0.566 | 0.585 | 0.594 | 0.605 | 0.549 | 0.557 | 0.601 |
| C3 | reve | pre | 0.711 | 0.728 | 0.731 | 0.739 | 0.737 | 0.708 | 0.706 | 0.665 |
| C3 | reve | rand | 0.587 | 0.580 | 0.575 | 0.575 | 0.576 | 0.573 | 0.572 | 0.557 |
| D1 | labram | pre | 0.729 | 0.724 | 0.727 | 0.723 | 0.734 | 0.670 | 0.644 | 0.700 |
| D1 | labram | rand | 0.673 | 0.675 | 0.679 | 0.686 | 0.679 | 0.660 | 0.648 | 0.651 |
| D1 | cbramod | pre | 0.612 | 0.605 | 0.605 | 0.606 | 0.613 | 0.606 | 0.606 | 0.552 |
| D1 | cbramod | rand | 0.636 | 0.660 | 0.664 | 0.660 | 0.650 | 0.639 | 0.628 | 0.621 |
| D1 | biot | pre | 0.718 | 0.726 | 0.728 | 0.737 | 0.735 | 0.665 | 0.644 | 0.727 |
| D1 | biot | rand | 0.706 | 0.692 | 0.708 | 0.713 | 0.720 | 0.657 | 0.622 | 0.706 |
| D1 | reve | pre | 0.797 | 0.818 | 0.824 | 0.831 | 0.852 | 0.798 | 0.785 | 0.801 |
| D1 | reve | rand | 0.604 | 0.614 | 0.614 | 0.616 | 0.619 | 0.616 | 0.615 | 0.591 |

> Access level: **A2** (k labeled target samples). Constructs as in T4. Differences are against the k = 0 reference of the same arm.

### F4 (72 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C2: labram pre AUC(k=20) - AUC(0) | 29 | +0.001 | 0.046 | +0.02 | 0.39 | 0.615 | 1 | indistinguishable |
| C2: labram pre AUC(k=50) - AUC(0) | 29 | +0.019 | 0.059 | +0.17 | 0.52 | 0.677 | 1 | indistinguishable |
| C2: labram rand AUC(k=20) - AUC(0) | 29 | -0.001 | 0.022 | -0.02 | 0.78 | 0.853 | 1 | indistinguishable |
| C2: labram rand AUC(k=50) - AUC(0) | 29 | -0.021 | 0.036 | -0.31 | 0.13 | 0.313 | 1 | indistinguishable |
| C2: cbramod pre AUC(k=20) - AUC(0) | 29 | -0.010 | 0.028 | -0.20 | 0.43 | 0.644 | 1 | indistinguishable |
| C2: cbramod pre AUC(k=50) - AUC(0) | 29 | +0.001 | 0.032 | +0.02 | 0.95 | 0.949 | 1 | indistinguishable |
| C2: cbramod rand AUC(k=20) - AUC(0) | 29 | +0.018 | 0.039 | +0.26 | 0.19 | 0.415 | 1 | indistinguishable |
| C2: cbramod rand AUC(k=50) - AUC(0) | 29 | +0.010 | 0.049 | +0.11 | 0.65 | 0.748 | 1 | indistinguishable |
| C2: biot pre AUC(k=20) - AUC(0) | 29 | +0.171 | 0.106 | +0.87 | 4.1e-05 | 0.000846 | 0.00289 | A > B |
| C2: biot pre AUC(k=50) - AUC(0) | 29 | +0.181 | 0.121 | +0.80 | 0.00022 | 0.00195 | 0.0141 | A > B |
| C2: biot rand AUC(k=20) - AUC(0) | 29 | +0.086 | 0.108 | +0.43 | 0.053 | 0.169 | 1 | indistinguishable |
| C2: biot rand AUC(k=50) - AUC(0) | 29 | +0.101 | 0.131 | +0.42 | 0.056 | 0.169 | 1 | indistinguishable |
| C2: reve pre AUC(k=20) - AUC(0) | 29 | +0.045 | 0.044 | +0.56 | 0.0045 | 0.0189 | 0.25 | A > B |
| C2: reve pre AUC(k=50) - AUC(0) | 29 | +0.074 | 0.050 | +0.80 | 0.00025 | 0.00198 | 0.0158 | A > B |
| C2: reve rand AUC(k=20) - AUC(0) | 29 | +0.005 | 0.039 | +0.07 | 0.85 | 0.885 | 1 | indistinguishable |
| C2: reve rand AUC(k=50) - AUC(0) | 29 | +0.014 | 0.039 | +0.19 | 0.31 | 0.562 | 1 | indistinguishable |
| C2: labram pretrained personal - exchanged at k=20 | 29 | +0.056 | 0.043 | +0.70 | 0.0015 | 0.01 | 0.0947 | A > B |
| C2: labram pretrained personal - exchanged at k=50 | 29 | +0.103 | 0.069 | +0.80 | 0.00014 | 0.00167 | 0.00932 | A > B |
| C2: cbramod pretrained personal - exchanged at k=20 | 29 | -0.004 | 0.031 | -0.07 | 0.83 | 0.885 | 1 | indistinguishable |
| C2: cbramod pretrained personal - exchanged at k=50 | 29 | +0.013 | 0.033 | +0.21 | 0.29 | 0.557 | 1 | indistinguishable |
| C2: biot pretrained personal - exchanged at k=20 | 29 | +0.086 | 0.077 | +0.60 | 0.003 | 0.0135 | 0.174 | A > B |
| C2: biot pretrained personal - exchanged at k=50 | 29 | +0.099 | 0.092 | +0.58 | 0.0018 | 0.0109 | 0.111 | A > B |
| C2: reve pretrained personal - exchanged at k=20 | 29 | +0.043 | 0.037 | +0.63 | 0.0014 | 0.01 | 0.0881 | A > B |
| C2: reve pretrained personal - exchanged at k=50 | 29 | +0.081 | 0.050 | +0.88 | 4.7e-05 | 0.000846 | 0.00324 | A > B |
| C3: labram pre AUC(k=20) - AUC(0) | 29 | -0.045 | 0.062 | -0.39 | 0.096 | 0.248 | 1 | indistinguishable |
| C3: labram pre AUC(k=50) - AUC(0) | 29 | -0.043 | 0.079 | -0.29 | 0.45 | 0.655 | 1 | indistinguishable |
| C3: labram rand AUC(k=20) - AUC(0) | 29 | -0.031 | 0.041 | -0.40 | 0.059 | 0.17 | 1 | indistinguishable |
| C3: labram rand AUC(k=50) - AUC(0) | 29 | -0.039 | 0.062 | -0.34 | 0.27 | 0.549 | 1 | indistinguishable |
| C3: cbramod pre AUC(k=20) - AUC(0) | 29 | -0.005 | 0.010 | -0.31 | 0.29 | 0.557 | 1 | indistinguishable |
| C3: cbramod pre AUC(k=50) - AUC(0) | 29 | -0.006 | 0.017 | -0.19 | 0.54 | 0.677 | 1 | indistinguishable |
| C3: cbramod rand AUC(k=20) - AUC(0) | 29 | +0.003 | 0.034 | +0.05 | 0.58 | 0.707 | 1 | indistinguishable |
| C3: cbramod rand AUC(k=50) - AUC(0) | 29 | +0.001 | 0.049 | +0.01 | 0.51 | 0.677 | 1 | indistinguishable |
| C3: biot pre AUC(k=20) - AUC(0) | 29 | -0.034 | 0.052 | -0.35 | 0.08 | 0.213 | 1 | indistinguishable |
| C3: biot pre AUC(k=50) - AUC(0) | 29 | -0.019 | 0.062 | -0.16 | 0.34 | 0.562 | 1 | indistinguishable |
| C3: biot rand AUC(k=20) - AUC(0) | 29 | -0.021 | 0.052 | -0.21 | 0.37 | 0.591 | 1 | indistinguishable |
| C3: biot rand AUC(k=50) - AUC(0) | 29 | -0.010 | 0.053 | -0.10 | 0.7 | 0.789 | 1 | indistinguishable |
| C3: reve pre AUC(k=20) - AUC(0) | 29 | +0.027 | 0.031 | +0.48 | 0.024 | 0.0876 | 1 | indistinguishable |
| C3: reve pre AUC(k=50) - AUC(0) | 29 | +0.026 | 0.047 | +0.30 | 0.066 | 0.181 | 1 | indistinguishable |
| C3: reve rand AUC(k=20) - AUC(0) | 29 | -0.012 | 0.027 | -0.24 | 0.24 | 0.49 | 1 | indistinguishable |
| C3: reve rand AUC(k=50) - AUC(0) | 29 | -0.011 | 0.039 | -0.15 | 0.62 | 0.736 | 1 | indistinguishable |
| C3: labram pretrained personal - exchanged at k=20 | 29 | +0.012 | 0.081 | +0.08 | 0.16 | 0.389 | 1 | indistinguishable |
| C3: labram pretrained personal - exchanged at k=50 | 29 | +0.035 | 0.101 | +0.19 | 0.056 | 0.169 | 1 | indistinguishable |
| C3: cbramod pretrained personal - exchanged at k=20 | 29 | +0.005 | 0.015 | +0.19 | 0.34 | 0.562 | 1 | indistinguishable |
| C3: cbramod pretrained personal - exchanged at k=50 | 29 | +0.003 | 0.021 | +0.07 | 0.54 | 0.677 | 1 | indistinguishable |
| C3: biot pretrained personal - exchanged at k=20 | 29 | +0.022 | 0.064 | +0.18 | 0.36 | 0.586 | 1 | indistinguishable |
| C3: biot pretrained personal - exchanged at k=50 | 29 | +0.042 | 0.086 | +0.26 | 0.18 | 0.408 | 1 | indistinguishable |
| C3: reve pretrained personal - exchanged at k=20 | 29 | +0.031 | 0.029 | +0.57 | 0.0069 | 0.0278 | 0.382 | A > B |
| C3: reve pretrained personal - exchanged at k=50 | 29 | +0.032 | 0.056 | +0.31 | 0.048 | 0.165 | 1 | indistinguishable |
| D1: labram pre AUC(k=20) - AUC(0) | 29 | -0.006 | 0.039 | -0.09 | 0.45 | 0.655 | 1 | indistinguishable |
| D1: labram pre AUC(k=50) - AUC(0) | 29 | +0.004 | 0.042 | +0.06 | 0.48 | 0.677 | 1 | indistinguishable |
| D1: labram rand AUC(k=20) - AUC(0) | 29 | +0.012 | 0.034 | +0.19 | 0.33 | 0.562 | 1 | indistinguishable |
| D1: labram rand AUC(k=50) - AUC(0) | 29 | +0.006 | 0.041 | +0.07 | 0.9 | 0.911 | 1 | indistinguishable |
| D1: cbramod pre AUC(k=20) - AUC(0) | 29 | -0.006 | 0.021 | -0.16 | 0.49 | 0.677 | 1 | indistinguishable |
| D1: cbramod pre AUC(k=50) - AUC(0) | 29 | +0.001 | 0.022 | +0.03 | 0.85 | 0.885 | 1 | indistinguishable |
| D1: cbramod rand AUC(k=20) - AUC(0) | 29 | +0.024 | 0.043 | +0.29 | 0.18 | 0.411 | 1 | indistinguishable |
| D1: cbramod rand AUC(k=50) - AUC(0) | 29 | +0.014 | 0.053 | +0.14 | 0.42 | 0.639 | 1 | indistinguishable |
| D1: biot pre AUC(k=20) - AUC(0) | 29 | +0.019 | 0.074 | +0.14 | 0.52 | 0.677 | 1 | indistinguishable |
| D1: biot pre AUC(k=50) - AUC(0) | 29 | +0.017 | 0.080 | +0.11 | 0.58 | 0.707 | 1 | indistinguishable |
| D1: biot rand AUC(k=20) - AUC(0) | 29 | +0.007 | 0.070 | +0.06 | 0.78 | 0.853 | 1 | indistinguishable |
| D1: biot rand AUC(k=50) - AUC(0) | 29 | +0.014 | 0.072 | +0.10 | 0.65 | 0.748 | 1 | indistinguishable |
| D1: reve pre AUC(k=20) - AUC(0) | 29 | +0.034 | 0.031 | +0.59 | 0.002 | 0.011 | 0.119 | A > B |
| D1: reve pre AUC(k=50) - AUC(0) | 29 | +0.055 | 0.040 | +0.74 | 0.00017 | 0.00179 | 0.0115 | A > B |
| D1: reve rand AUC(k=20) - AUC(0) | 29 | +0.011 | 0.028 | +0.22 | 0.34 | 0.562 | 1 | indistinguishable |
| D1: reve rand AUC(k=50) - AUC(0) | 29 | +0.015 | 0.031 | +0.25 | 0.21 | 0.452 | 1 | indistinguishable |
| D1: labram pretrained personal - exchanged at k=20 | 29 | +0.053 | 0.040 | +0.71 | 0.003 | 0.0135 | 0.174 | A > B |
| D1: labram pretrained personal - exchanged at k=50 | 29 | +0.090 | 0.061 | +0.80 | 6.8e-05 | 0.000985 | 0.00465 | A > B |
| D1: cbramod pretrained personal - exchanged at k=20 | 29 | -0.000 | 0.021 | -0.00 | 0.9 | 0.911 | 1 | indistinguishable |
| D1: cbramod pretrained personal - exchanged at k=50 | 29 | +0.007 | 0.024 | +0.17 | 0.62 | 0.736 | 1 | indistinguishable |
| D1: biot pretrained personal - exchanged at k=20 | 29 | +0.071 | 0.081 | +0.48 | 0.015 | 0.0559 | 0.797 | indistinguishable |
| D1: biot pretrained personal - exchanged at k=50 | 29 | +0.091 | 0.082 | +0.59 | 0.0022 | 0.0111 | 0.127 | A > B |
| D1: reve pretrained personal - exchanged at k=20 | 29 | +0.033 | 0.024 | +0.75 | 3.6e-05 | 0.000846 | 0.00258 | A > B |
| D1: reve pretrained personal - exchanged at k=50 | 29 | +0.067 | 0.039 | +0.94 | 2.8e-05 | 0.000846 | 0.002 | A > B |

## T6. Sensitivity variants (descriptive; pretrained arm, A0; mean AUC; the setting chosen for the primary configuration is reused)

| cell | model | primary | alternative pooling | per-epoch z-score | REVE attention pooling |
|---|---|---|---|---|---|
| C1 | labram | 0.677 | 0.589 | 0.732 | - |
| C1 | cbramod | 0.549 | 0.675 | 0.598 | - |
| C1 | biot | 0.653 | 0.584 | 0.649 | - |
| C1 | reve | 0.670 | 0.753 | 0.661 | 0.743 |
| C2 | labram | 0.668 | 0.661 | 0.675 | - |
| C2 | cbramod | 0.585 | 0.626 | 0.626 | - |
| C2 | biot | 0.548 | 0.556 | 0.559 | - |
| C2 | reve | 0.734 | 0.717 | 0.688 | 0.704 |
| C3 | labram | 0.661 | 0.655 | 0.595 | - |
| C3 | cbramod | 0.578 | 0.621 | 0.579 | - |
| C3 | biot | 0.617 | 0.580 | 0.615 | - |
| C3 | reve | 0.714 | 0.714 | 0.689 | 0.706 |
| C4 | labram | 0.550 | 0.545 | 0.547 | - |
| C4 | cbramod | 0.520 | 0.525 | 0.539 | - |
| C4 | biot | 0.560 | 0.541 | 0.564 | - |
| C4 | reve | 0.574 | 0.608 | 0.571 | 0.602 |
| D1 | labram | 0.722 | 0.721 | 0.697 | - |
| D1 | cbramod | 0.613 | 0.667 | 0.637 | - |
| D1 | biot | 0.725 | 0.683 | 0.730 | - |
| D1 | reve | 0.787 | 0.798 | 0.764 | 0.791 |
| D2 | labram | 0.826 | 0.835 | 0.835 | - |
| D2 | cbramod | 0.689 | 0.783 | 0.799 | - |
| D2 | biot | 0.847 | 0.813 | 0.857 | - |
| D2 | reve | 0.875 | 0.893 | 0.882 | 0.876 |

## T7. Secondary cross-dataset cells S1-S4 (CONSTRUCT-MISMATCHED: memory-vs-listening mapped to low/high; descriptive; never pooled with C1-C4; A0)

| cell | labram | cbramod | biot | reve | spectral | riem | csp | EEGNet ERM |
|---|---|---|---|---|---|---|---|---|
| S1 | 0.634 | 0.512 | 0.642 | 0.542 | 0.638 | 0.587 | 0.604 | 0.608 |
| S2 | 0.540 | 0.514 | 0.556 | 0.543 | 0.530 | 0.548 | 0.517 | 0.556 |
| S3 | 0.643 | 0.499 | 0.531 | 0.508 | 0.552 | 0.498 | 0.474 | 0.517 |
| S4 | 0.525 | 0.500 | 0.512 | 0.525 | 0.517 | 0.519 | 0.498 | 0.535 |

## T8. Comparators named in the predictions that are not the validation-chosen classical view (descriptive; A0; MDE from the real paired differences of that comparison; 'indistinguishable' where |difference| < MDE; no p-values, outside the registered families)

| cell | comparison | n | mean diff (A - B) | MDE | reading |
|---|---|---|---|---|---|
| C1 | labram - spectral | 34 | -0.122 | 0.075 | A < B |
| C1 | cbramod - spectral | 34 | -0.250 | 0.073 | A < B |
| C1 | biot - spectral | 34 | -0.146 | 0.069 | A < B |
| C1 | reve - spectral | 34 | -0.129 | 0.096 | A < B |
| C3 | reve - csp | 29 | -0.001 | 0.038 | indistinguishable |
| C3 | reve - spectral | 29 | +0.094 | 0.032 | A > B |
| C3 | labram - spectral | 29 | +0.040 | 0.029 | A > B |
| C4 | reve - spectral | 65 | -0.001 | 0.019 | indistinguishable |
| C4 | reve - csp | 65 | +0.026 | 0.017 | A > B |
| D1 | reve - riem | 29 | +0.049 | 0.056 | indistinguishable |
| D2 | reve - riem | 34 | +0.063 | 0.047 | A > B |
