## S-A. Sensitivity: EOG-proxy cleaning on COG-BCI's own 14 channels (A0; C1 and C2; pretrained frozen probes in the primary setting, 3 classical views, EEGNet ERM; 3 seeds; same tuning)

Label: **sensitivity**, never merged into or substituted for the primary numbers (`PROTOCOL.md` Sec. 15, implementation notes item 20 1 d). The primary arm cleans COG-BCI with full-montage ICA + ICLabel and STEW with the EOG proxy; this arm cleans COG-BCI with the STEW method. C1: COG-BCI is the **source** (STEW target unchanged); C2: COG-BCI is the **target** (STEW source unchanged). Differences are sensitivity - primary, paired by target subject; 'indistinguishable' = |difference| < that comparison's MDE or q >= 0.05 within the 16-comparison sensitivity family.

**Epoch retention and cleaning counts of the re-cleaning (per condition; STEW rule for comparison: a recording needs >= 30% retention):**

| condition | recordings | epochs before rejection | kept | retention | mean ICA components removed per recording | bad channels interpolated (total) |
|---|---|---|---|---|---|---|
| rest_eo | 87 | 2551 | 2493 | 0.977 | 0.61 | 36 |
| matb_diff | 87 | 12963 | 12397 | 0.956 | 0.33 | 39 |
| nback_2 | 87 | 14696 | 14311 | 0.974 | 0.71 | 68 |

| cell | unit | primary AUC | sensitivity AUC | diff (sens - primary) | MDE | n subjects |
|---|---|---|---|---|---|---|
| C1 | labram pretrained frozen probe | 0.677 | 0.695 | +0.018 | 0.041 | 34 |
| C1 | cbramod pretrained frozen probe | 0.549 | 0.560 | +0.011 | 0.033 | 34 |
| C1 | biot pretrained frozen probe | 0.653 | 0.651 | -0.002 | 0.052 | 34 |
| C1 | reve pretrained frozen probe | 0.670 | 0.618 | -0.052 | 0.093 | 34 |
| C1 | classical spectral | 0.799 | 0.727 | -0.072 | 0.061 | 34 |
| C1 | classical riem | 0.418 | 0.490 | +0.072 | 0.100 | 34 |
| C1 | classical csp | 0.648 | 0.524 | -0.124 | 0.096 | 34 |
| C1 | EEGNet ERM | 0.686 | 0.665 | -0.021 | 0.096 | 34 |
| C2 | labram pretrained frozen probe | 0.668 | 0.693 | +0.025 | 0.044 | 29 |
| C2 | cbramod pretrained frozen probe | 0.585 | 0.601 | +0.016 | 0.032 | 29 |
| C2 | biot pretrained frozen probe | 0.548 | 0.547 | -0.001 | 0.065 | 29 |
| C2 | reve pretrained frozen probe | 0.734 | 0.711 | -0.023 | 0.033 | 29 |
| C2 | classical spectral | 0.641 | 0.619 | -0.022 | 0.047 | 29 |
| C2 | classical riem | 0.592 | 0.597 | +0.005 | 0.083 | 29 |
| C2 | classical csp | 0.548 | 0.615 | +0.067 | 0.079 | 29 |
| C2 | EEGNet ERM | 0.732 | 0.724 | -0.008 | 0.032 | 29 |

### S-A (sensitivity family, 16 comparisons, BH-FDR and Holm within the family) (16 comparisons, BH-FDR and Holm within the family)
| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |
|---|---|---|---|---|---|---|---|---|
| C1: labram pretrained frozen probe | 34 | +0.018 | 0.041 | +0.22 | 0.29 | 0.469 | 1 | indistinguishable |
| C1: cbramod pretrained frozen probe | 34 | +0.011 | 0.033 | +0.16 | 0.38 | 0.551 | 1 | indistinguishable |
| C1: biot pretrained frozen probe | 34 | -0.002 | 0.052 | -0.02 | 0.54 | 0.668 | 1 | indistinguishable |
| C1: reve pretrained frozen probe | 34 | -0.052 | 0.093 | -0.28 | 0.27 | 0.469 | 1 | indistinguishable |
| C1: classical spectral | 34 | -0.072 | 0.061 | -0.58 | 0.00015 | 0.0024 | 0.0024 | A < B |
| C1: classical riem | 34 | +0.072 | 0.100 | +0.36 | 0.12 | 0.311 | 1 | indistinguishable |
| C1: classical csp | 34 | -0.124 | 0.096 | -0.64 | 0.00073 | 0.00582 | 0.0109 | A < B |
| C1: EEGNet ERM | 34 | -0.021 | 0.096 | -0.11 | 0.8 | 0.82 | 1 | indistinguishable |
| C2: labram pretrained frozen probe | 29 | +0.025 | 0.044 | +0.31 | 0.15 | 0.313 | 1 | indistinguishable |
| C2: cbramod pretrained frozen probe | 29 | +0.016 | 0.032 | +0.27 | 0.16 | 0.313 | 1 | indistinguishable |
| C2: biot pretrained frozen probe | 29 | -0.001 | 0.065 | -0.01 | 0.6 | 0.681 | 1 | indistinguishable |
| C2: reve pretrained frozen probe | 29 | -0.023 | 0.033 | -0.37 | 0.078 | 0.25 | 0.936 | indistinguishable |
| C2: classical spectral | 29 | -0.022 | 0.047 | -0.26 | 0.027 | 0.107 | 0.347 | indistinguishable |
| C2: classical riem | 29 | +0.005 | 0.083 | +0.03 | 0.82 | 0.82 | 1 | indistinguishable |
| C2: classical csp | 29 | +0.067 | 0.079 | +0.46 | 0.02 | 0.107 | 0.281 | indistinguishable |
| C2: EEGNet ERM | 29 | -0.008 | 0.032 | -0.14 | 0.52 | 0.668 | 1 | indistinguishable |

### Do the registered F1-type readings change? (FM vs EEGNet ERM and FM vs the validation-chosen classical view; reading = sign if |diff| >= MDE and q < 0.05 within the 16-comparison set of that arm)

| cell | comparison | primary: diff (MDE), reading | sensitivity: diff (MDE), reading | changed? |
|---|---|---|---|---|
| C1 | labram - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.009 (0.082), indistinguishable | +0.030 (0.080), indistinguishable | no |
| C1 | labram - riem (validation-chosen) (sens. comparator: riem (validation-chosen)) | +0.259 (0.127), A > B | +0.205 (0.124), A > B | no |
| C1 | cbramod - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.137 (0.078), A < B | -0.105 (0.084), A < B | no |
| C1 | cbramod - riem (validation-chosen) (sens. comparator: riem (validation-chosen)) | +0.131 (0.135), indistinguishable | +0.070 (0.127), indistinguishable | no |
| C1 | biot - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.033 (0.079), indistinguishable | -0.014 (0.090), indistinguishable | no |
| C1 | biot - riem (validation-chosen) (sens. comparator: riem (validation-chosen)) | +0.235 (0.146), A > B | +0.161 (0.129), A > B | no |
| C1 | reve - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.016 (0.090), indistinguishable | -0.047 (0.104), indistinguishable | no |
| C1 | reve - riem (validation-chosen) (sens. comparator: riem (validation-chosen)) | +0.252 (0.119), A > B | +0.128 (0.114), A > B | no |
| C2 | labram - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.065 (0.043), A < B | -0.031 (0.036), indistinguishable | **yes** |
| C2 | labram - spectral (validation-chosen) (sens. comparator: spectral (validation-chosen)) | +0.026 (0.082), indistinguishable | +0.073 (0.068), A > B | **yes** |
| C2 | cbramod - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.147 (0.042), A < B | -0.123 (0.036), A < B | no |
| C2 | cbramod - spectral (validation-chosen) (sens. comparator: spectral (validation-chosen)) | -0.056 (0.067), indistinguishable | -0.018 (0.049), indistinguishable | no |
| C2 | biot - EEGNet ERM (sens. comparator: EEGNet ERM) | -0.184 (0.098), A < B | -0.177 (0.096), A < B | no |
| C2 | biot - spectral (validation-chosen) (sens. comparator: spectral (validation-chosen)) | -0.093 (0.064), A < B | -0.072 (0.069), A < B | no |
| C2 | reve - EEGNet ERM (sens. comparator: EEGNet ERM) | +0.001 (0.038), indistinguishable | -0.013 (0.043), indistinguishable | no |
| C2 | reve - spectral (validation-chosen) (sens. comparator: spectral (validation-chosen)) | +0.092 (0.076), A > B | +0.092 (0.051), A > B | no |

### S-A2. Added family (item 21 4): each pretrained frozen FM vs the spectral view and vs CSP (A0; same cleaning of COG-BCI in both views being compared; 16 comparisons per arm, BH-FDR within each arm's family)

Primary arm = COG-BCI cleaned by full-montage ICA + ICLabel; sensitivity arm = COG-BCI cleaned by the EOG-proxy method (matched to STEW). Same format as the other family tables; the primary reading sits next to the sensitivity reading.

| comparison (A = FM, B = classical view) | n | primary: diff | primary MDE | primary q | primary reading | sensitivity: diff | sensitivity MDE | sensitivity d_z | p | q (BH) | Holm | sensitivity reading | reading changed? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1: labram - spectral | 34 | -0.122 | 0.075 | 0.000115 | A < B | -0.032 | 0.092 | -0.17 | 0.48 | 0.478 | 1 | indistinguishable | **yes** |
| C1: labram - csp | 34 | +0.029 | 0.108 | 0.525 | indistinguishable | +0.171 | 0.134 | +0.63 | 0.00097 | 0.00388 | 0.0126 | A > B | **yes** |
| C1: cbramod - spectral | 34 | -0.250 | 0.073 | 1.3e-07 | A < B | -0.167 | 0.072 | -1.15 | 1.3e-06 | 2.11e-05 | 2.11e-05 | A < B | no |
| C1: cbramod - csp | 34 | -0.099 | 0.086 | 0.00501 | A < B | +0.036 | 0.104 | +0.17 | 0.38 | 0.433 | 1 | indistinguishable | **yes** |
| C1: biot - spectral | 34 | -0.146 | 0.069 | 1.37e-05 | A < B | -0.076 | 0.070 | -0.54 | 0.003 | 0.008 | 0.033 | A < B | no |
| C1: biot - csp | 34 | +0.005 | 0.107 | 0.905 | indistinguishable | +0.127 | 0.116 | +0.54 | 0.0058 | 0.0116 | 0.0522 | A > B | **yes** |
| C1: reve - spectral | 34 | -0.129 | 0.096 | 0.000776 | A < B | -0.109 | 0.110 | -0.49 | 0.0096 | 0.0153 | 0.067 | indistinguishable | **yes** |
| C1: reve - csp | 34 | +0.022 | 0.123 | 0.713 | indistinguishable | +0.094 | 0.177 | +0.26 | 0.14 | 0.184 | 0.692 | indistinguishable | no |
| C2: labram - spectral | 29 | +0.026 | 0.082 | 0.392 | indistinguishable | +0.073 | 0.068 | +0.58 | 0.0067 | 0.0118 | 0.0532 | A > B | **yes** |
| C2: labram - csp | 29 | +0.119 | 0.062 | 0.000193 | A > B | +0.077 | 0.056 | +0.75 | 0.0012 | 0.00392 | 0.0147 | A > B | no |
| C2: cbramod - spectral | 29 | -0.056 | 0.067 | 0.0476 | indistinguishable | -0.018 | 0.049 | -0.20 | 0.37 | 0.433 | 1 | indistinguishable | no |
| C2: cbramod - csp | 29 | +0.037 | 0.073 | 0.311 | indistinguishable | -0.015 | 0.049 | -0.16 | 0.47 | 0.478 | 1 | indistinguishable | no |
| C2: biot - spectral | 29 | -0.093 | 0.064 | 0.00093 | A < B | -0.072 | 0.069 | -0.56 | 0.0042 | 0.00953 | 0.0417 | A < B | no |
| C2: biot - csp | 29 | +0.000 | 0.135 | 0.905 | indistinguishable | -0.068 | 0.087 | -0.42 | 0.028 | 0.041 | 0.169 | indistinguishable | no |
| C2: reve - spectral | 29 | +0.092 | 0.076 | 0.00412 | A > B | +0.092 | 0.051 | +0.96 | 0.00015 | 0.00118 | 0.00221 | A > B | no |
| C2: reve - csp | 29 | +0.185 | 0.092 | 6.36e-05 | A > B | +0.095 | 0.062 | +0.83 | 0.00027 | 0.00143 | 0.00376 | A > B | no |

Readings that change between the primary and the sensitivity arm: 6 of 16.

**C1, matched cleaning (one line):** the spectral view is NOT above every frozen FM in C1: it is above CBraMod (0.167, MDE 0.072) and BIOT (0.076, MDE 0.070) and indistinguishable from LaBraM (0.032, MDE 0.092) and REVE (0.109, MDE 0.110); with the primary (ICLabel) cleaning it was above all four (LaBraM A < B, CBraMod A < B, BIOT A < B, REVE A < B). A0, sensitivity arm, readings by |diff| >= MDE and q < 0.05 in the added 16-comparison family.

### Balanced-flip controls of the sensitivity arm (frozen design: 20 repetitions, criterion |mean - 0.5| <= 0.03; descriptive)

| cell | unit | mean of repetition means | repetition SD | \|mean - 0.5\| | crossing |
|---|---|---|---|---|---|
| C1 | cls:csp | 0.5055 | 0.0376 | 0.0055 |  |
| C1 | cls:riem | 0.4840 | 0.0502 | 0.0160 |  |
| C1 | cls:spectral | 0.4925 | 0.0276 | 0.0075 |  |
| C1 | eegnet:erm | 0.5025 | 0.0192 | 0.0025 |  |
| C1 | fm:biot | 0.5011 | 0.0290 | 0.0011 |  |
| C1 | fm:cbramod | 0.5004 | 0.0141 | 0.0004 |  |
| C1 | fm:labram | 0.4960 | 0.0222 | 0.0040 |  |
| C1 | fm:reve | 0.4800 | 0.0296 | 0.0200 |  |
| C2 | cls:csp | 0.5076 | 0.0278 | 0.0076 |  |
| C2 | cls:riem | 0.4971 | 0.0248 | 0.0029 |  |
| C2 | cls:spectral | 0.4979 | 0.0285 | 0.0021 |  |
| C2 | eegnet:erm | 0.4951 | 0.0197 | 0.0049 |  |
| C2 | fm:biot | 0.4967 | 0.0292 | 0.0033 |  |
| C2 | fm:cbramod | 0.4993 | 0.0100 | 0.0007 |  |
| C2 | fm:labram | 0.4932 | 0.0239 | 0.0068 |  |
| C2 | fm:reve | 0.4985 | 0.0257 | 0.0015 |  |

Crossings: **0 of 16** units (the primary family had 2 of 98; the expected number for a family of this size is well below 1, so any crossing is reported but is not an escalation trigger of the frozen design, which counts over the 98-cell family).

## S-B. Learning-rate grid sensitivity (C1 and C2; fine-tuning arms get 3e-6 and 3e-3, EEGNet ERM 1e-4 and 3e-2; selection among 6 values by the registered source-only validation rule, ties to the lower value)

Groups completed: 160 of 160 fine-tuning groups. Exploratory; cannot change a registered reading.

| model | mode | groups | best of 6 differs from the registered choice | a new value (3e-6 or 3e-3) wins |
|---|---|---|---|---|
| biot | full | 20 | 6 | 6 |
| biot | lora | 20 | 10 | 10 |
| cbramod | full | 20 | 3 | 3 |
| cbramod | lora | 20 | 10 | 10 |
| labram | full | 20 | 6 | 6 |
| labram | lora | 20 | 7 | 7 |
| reve | full | 20 | 1 | 1 |
| reve | lora | 20 | 0 | 0 |
| **all** | | 160 | 43 | 43 |

Mean per-subject AUC, registered grid vs 6-value grid (seed-averaged, pretrained and random-init):

| cell | model | init | mode | registered 4-value grid | 6-value grid | diff |
|---|---|---|---|---|---|---|
| C1 | labram | pre | lora | 0.730 | 0.727 | -0.003 |
| C1 | labram | pre | full | 0.725 | 0.725 | +0.000 |
| C1 | labram | rand | lora | 0.680 | 0.674 | -0.005 |
| C1 | labram | rand | full | 0.702 | 0.694 | -0.008 |
| C1 | cbramod | pre | lora | 0.756 | 0.754 | -0.002 |
| C1 | cbramod | pre | full | 0.757 | 0.757 | +0.000 |
| C1 | cbramod | rand | lora | 0.604 | 0.631 | +0.027 |
| C1 | cbramod | rand | full | 0.637 | 0.629 | -0.008 |
| C1 | biot | pre | lora | 0.672 | 0.677 | +0.005 |
| C1 | biot | pre | full | 0.697 | 0.697 | +0.000 |
| C1 | biot | rand | lora | 0.809 | 0.802 | -0.007 |
| C1 | biot | rand | full | 0.785 | 0.785 | -0.000 |
| C1 | reve | pre | lora | 0.770 | 0.770 | +0.000 |
| C1 | reve | pre | full | 0.784 | 0.784 | +0.000 |
| C1 | reve | rand | lora | 0.575 | 0.575 | +0.000 |
| C1 | reve | rand | full | 0.608 | 0.608 | +0.000 |
| C2 | labram | pre | lora | 0.708 | 0.708 | -0.000 |
| C2 | labram | pre | full | 0.707 | 0.707 | +0.000 |
| C2 | labram | rand | lora | 0.667 | 0.661 | -0.006 |
| C2 | labram | rand | full | 0.685 | 0.659 | -0.026 |
| C2 | cbramod | pre | lora | 0.725 | 0.725 | +0.000 |
| C2 | cbramod | pre | full | 0.752 | 0.752 | +0.000 |
| C2 | cbramod | rand | lora | 0.628 | 0.651 | +0.024 |
| C2 | cbramod | rand | full | 0.629 | 0.638 | +0.010 |
| C2 | biot | pre | lora | 0.603 | 0.591 | -0.012 |
| C2 | biot | pre | full | 0.618 | 0.617 | -0.000 |
| C2 | biot | rand | lora | 0.645 | 0.638 | -0.007 |
| C2 | biot | rand | full | 0.629 | 0.618 | -0.011 |
| C2 | reve | pre | lora | 0.744 | 0.744 | +0.000 |
| C2 | reve | pre | full | 0.740 | 0.740 | +0.000 |
| C2 | reve | rand | lora | 0.595 | 0.595 | +0.000 |
| C2 | reve | rand | full | 0.620 | 0.616 | -0.004 |

**EEGNet ERM, registered grid {3e-4, 1e-3, 3e-3, 1e-2}: chosen values over all 489 fits (cells x seeds x folds, one fit per cross-dataset cell and seed):** 0.0003: 32, 0.001: 124, 0.003: 150, 0.01: 183. **Grid-edge rate 215/489 = 44.0%** (FMs: 909 of 2,480 groups = 37%).

EEGNet ERM, 6-value grid {1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2} (C1 and C2, 3 seeds): chosen values C1 seed 0: 0.01, C1 seed 1: 0.001, C1 seed 2: 0.01, C2 seed 0: 0.0003, C2 seed 1: 0.001, C2 seed 2: 0.003. Mean AUC 4-value vs 6-value: C1 0.686 -> 0.686; C2 0.732 -> 0.732.

### T12 readings under the 6-value grids (fine-tuned pretrained FM vs EEGNet ERM and vs the spectral view; |difference| vs MDE only, as T12)

| cell | model | mode | T12 vs EEGNet (registered grid) | vs EEGNet (6-value grids, both sides) | T12 vs spectral (registered) | vs spectral (6-value FM grid) | any reading changed? |
|---|---|---|---|---|---|---|---|
| C1 | labram | lora | +0.044 ind. | +0.041 ind. | -0.068 ind. | -0.072 A<B | **yes** |
| C1 | labram | full | +0.039 ind. | +0.039 ind. | -0.074 ind. | -0.074 ind. | no |
| C1 | cbramod | lora | +0.070 ind. | +0.068 ind. | -0.043 ind. | -0.045 ind. | no |
| C1 | cbramod | full | +0.071 ind. | +0.071 ind. | -0.042 ind. | -0.042 ind. | no |
| C1 | biot | lora | -0.015 ind. | -0.010 ind. | -0.127 A<B | -0.122 A<B | no |
| C1 | biot | full | +0.011 ind. | +0.011 ind. | -0.101 A<B | -0.101 A<B | no |
| C1 | reve | lora | +0.084 ind. | +0.084 ind. | -0.028 ind. | -0.028 ind. | no |
| C1 | reve | full | +0.098 A>B | +0.098 A>B | -0.014 ind. | -0.014 ind. | no |
| C2 | labram | lora | -0.024 ind. | -0.024 ind. | +0.067 ind. | +0.067 ind. | no |
| C2 | labram | full | -0.026 ind. | -0.026 ind. | +0.065 ind. | +0.065 ind. | no |
| C2 | cbramod | lora | -0.007 ind. | -0.007 ind. | +0.083 A>B | +0.083 A>B | no |
| C2 | cbramod | full | +0.019 ind. | +0.019 ind. | +0.110 A>B | +0.110 A>B | no |
| C2 | biot | lora | -0.129 A<B | -0.141 A<B | -0.038 ind. | -0.050 ind. | no |
| C2 | biot | full | -0.114 A<B | -0.115 A<B | -0.023 ind. | -0.024 ind. | no |
| C2 | reve | lora | +0.012 ind. | +0.012 ind. | +0.103 A>B | +0.103 A>B | no |
| C2 | reve | full | +0.008 ind. | +0.008 ind. | +0.099 A>B | +0.099 A>B | no |

**T12 readings that change under the 6-value grids: 1 of 16 (cell, model, mode) rows.**

