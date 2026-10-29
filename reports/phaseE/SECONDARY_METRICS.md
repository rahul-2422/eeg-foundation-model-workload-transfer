# Registered secondary metrics from stored values (implementation notes item 20 2)

**What this file contains.** Mean per-subject ROC-AUC, mean per-subject balanced accuracy at the source-fitted decision rule (argmax of the class-balanced probe or network, so no threshold was tuned on target data), and their gap (AUC minus balanced accuracy), for every unit whose result file stores balanced accuracy: E1 frozen probes (primary setting), classical views and A1 methods, EEGNet (ERM, CORAL, DANN), and the E3 fine-tuned units (F5). All A0 unless a row says A1. Seed-averaged per subject first (E1, classical, EEGNet: 3 seeds; F5: 5 seeds).

**What this file does not contain, and why (ask-before-recomputing list).** (1) **Macro-F1 on the natural class distribution: not computable for any unit**, because no per-epoch scores or predictions were stored; it needs the per-epoch predictions of every unit. (2) **Balanced accuracy for the E2 (P3 frozen label-efficiency) units and the F6 units**: only AUC arrays were stored there. (3) **Threshold-recalibration analysis for cross-dataset cells: unspecified, not run** (neither prereg Sec. 7 nor `PROTOCOL.md` defines a method; none invented). Recomputing (1) and (2) means rerunning the affected stages with predictions saved; nothing was recomputed.

Balanced accuracy of the one-vs-rest macro score is the metric in `pe_e1.score` (sklearn `balanced_accuracy_score` on the argmax class). Chance for a 2-class cell is 0.5 and for C3 (3-class) 0.333, so the AUC minus bacc gap is not comparable across C3 and the binary cells.

## C1: harmonized extreme, COG-BCI -> STEW (cross-dataset)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.677 | 0.596 | +0.081 | 34 |
| labram random-init frozen probe | A0 | 0.682 | 0.570 | +0.112 | 34 |
| cbramod pretrained frozen probe | A0 | 0.549 | 0.536 | +0.013 | 34 |
| cbramod random-init frozen probe | A0 | 0.558 | 0.533 | +0.025 | 34 |
| biot pretrained frozen probe | A0 | 0.653 | 0.535 | +0.118 | 34 |
| biot random-init frozen probe | A0 | 0.788 | 0.691 | +0.097 | 34 |
| reve pretrained frozen probe | A0 | 0.670 | 0.613 | +0.057 | 34 |
| reve random-init frozen probe | A0 | 0.540 | 0.524 | +0.016 | 34 |
| classical spectral | A0 | 0.799 | 0.698 | +0.101 | 34 |
| classical riem | A0 | 0.418 | 0.457 | -0.040 | 34 |
| classical csp | A0 | 0.648 | 0.582 | +0.066 | 34 |
| EEGNet ERM | A0 | 0.686 | 0.582 | +0.105 | 34 |
| ea_riem | A1 | 0.474 | 0.491 | -0.018 | 34 |
| ea_csp | A1 | 0.650 | 0.583 | +0.068 | 34 |
| recenter_riem | A1 | 0.417 | 0.442 | -0.025 | 34 |
| ea_labram | A1 | 0.671 | 0.607 | +0.064 | 34 |
| ea_cbramod | A1 | 0.543 | 0.529 | +0.014 | 34 |
| ea_biot | A1 | 0.613 | 0.532 | +0.080 | 34 |
| ea_reve | A1 | 0.645 | 0.607 | +0.038 | 34 |
| EEGNet CORAL | A1 | 0.711 | 0.644 | +0.067 | 34 |
| EEGNet DANN | A1 | 0.726 | 0.665 | +0.061 | 34 |
| labram pretrained lora fine-tuned (F5) | A0 | 0.730 | 0.665 | +0.065 | 34 |
| labram pretrained full fine-tuned (F5) | A0 | 0.725 | 0.651 | +0.073 | 34 |
| labram random-init lora fine-tuned (F5) | A0 | 0.680 | 0.596 | +0.084 | 34 |
| labram random-init full fine-tuned (F5) | A0 | 0.702 | 0.611 | +0.091 | 34 |
| cbramod pretrained lora fine-tuned (F5) | A0 | 0.756 | 0.627 | +0.129 | 34 |
| cbramod pretrained full fine-tuned (F5) | A0 | 0.757 | 0.657 | +0.100 | 34 |
| cbramod random-init lora fine-tuned (F5) | A0 | 0.604 | 0.559 | +0.045 | 34 |
| cbramod random-init full fine-tuned (F5) | A0 | 0.637 | 0.581 | +0.056 | 34 |
| biot pretrained lora fine-tuned (F5) | A0 | 0.672 | 0.541 | +0.130 | 34 |
| biot pretrained full fine-tuned (F5) | A0 | 0.697 | 0.554 | +0.143 | 34 |
| biot random-init lora fine-tuned (F5) | A0 | 0.809 | 0.625 | +0.184 | 34 |
| biot random-init full fine-tuned (F5) | A0 | 0.785 | 0.633 | +0.152 | 34 |
| reve pretrained lora fine-tuned (F5) | A0 | 0.770 | 0.667 | +0.103 | 34 |
| reve pretrained full fine-tuned (F5) | A0 | 0.784 | 0.675 | +0.109 | 34 |
| reve random-init lora fine-tuned (F5) | A0 | 0.575 | 0.547 | +0.029 | 34 |
| reve random-init full fine-tuned (F5) | A0 | 0.608 | 0.562 | +0.047 | 34 |

## C2: harmonized extreme, STEW -> COG-BCI (cross-dataset)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.668 | 0.565 | +0.103 | 29 |
| labram random-init frozen probe | A0 | 0.661 | 0.568 | +0.092 | 29 |
| cbramod pretrained frozen probe | A0 | 0.585 | 0.561 | +0.024 | 29 |
| cbramod random-init frozen probe | A0 | 0.614 | 0.545 | +0.069 | 29 |
| biot pretrained frozen probe | A0 | 0.548 | 0.506 | +0.042 | 29 |
| biot random-init frozen probe | A0 | 0.592 | 0.507 | +0.085 | 29 |
| reve pretrained frozen probe | A0 | 0.734 | 0.637 | +0.096 | 29 |
| reve random-init frozen probe | A0 | 0.541 | 0.529 | +0.012 | 29 |
| classical spectral | A0 | 0.641 | 0.568 | +0.073 | 29 |
| classical riem | A0 | 0.592 | 0.505 | +0.087 | 29 |
| classical csp | A0 | 0.548 | 0.500 | +0.048 | 29 |
| EEGNet ERM | A0 | 0.732 | 0.632 | +0.101 | 29 |
| ea_riem | A1 | 0.595 | 0.572 | +0.023 | 29 |
| ea_csp | A1 | 0.537 | 0.500 | +0.037 | 29 |
| recenter_riem | A1 | 0.605 | 0.599 | +0.006 | 29 |
| ea_labram | A1 | 0.650 | 0.588 | +0.062 | 29 |
| ea_cbramod | A1 | 0.551 | 0.537 | +0.014 | 29 |
| ea_biot | A1 | 0.526 | 0.500 | +0.026 | 29 |
| ea_reve | A1 | 0.683 | 0.625 | +0.059 | 29 |
| EEGNet CORAL | A1 | 0.717 | 0.632 | +0.084 | 29 |
| EEGNet DANN | A1 | 0.724 | 0.635 | +0.089 | 29 |
| labram pretrained lora fine-tuned (F5) | A0 | 0.708 | 0.637 | +0.072 | 29 |
| labram pretrained full fine-tuned (F5) | A0 | 0.707 | 0.631 | +0.076 | 29 |
| labram random-init lora fine-tuned (F5) | A0 | 0.667 | 0.569 | +0.099 | 29 |
| labram random-init full fine-tuned (F5) | A0 | 0.685 | 0.587 | +0.098 | 29 |
| cbramod pretrained lora fine-tuned (F5) | A0 | 0.725 | 0.602 | +0.123 | 29 |
| cbramod pretrained full fine-tuned (F5) | A0 | 0.752 | 0.582 | +0.169 | 29 |
| cbramod random-init lora fine-tuned (F5) | A0 | 0.628 | 0.544 | +0.083 | 29 |
| cbramod random-init full fine-tuned (F5) | A0 | 0.629 | 0.547 | +0.081 | 29 |
| biot pretrained lora fine-tuned (F5) | A0 | 0.603 | 0.503 | +0.100 | 29 |
| biot pretrained full fine-tuned (F5) | A0 | 0.618 | 0.523 | +0.095 | 29 |
| biot random-init lora fine-tuned (F5) | A0 | 0.645 | 0.544 | +0.101 | 29 |
| biot random-init full fine-tuned (F5) | A0 | 0.629 | 0.541 | +0.088 | 29 |
| reve pretrained lora fine-tuned (F5) | A0 | 0.744 | 0.648 | +0.097 | 29 |
| reve pretrained full fine-tuned (F5) | A0 | 0.740 | 0.659 | +0.081 | 29 |
| reve random-init lora fine-tuned (F5) | A0 | 0.595 | 0.542 | +0.053 | 29 |
| reve random-init full fine-tuned (F5) | A0 | 0.620 | 0.562 | +0.058 | 29 |

## C3: MATB graded 3-class

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.661 | 0.456 | +0.205 | 29 |
| labram random-init frozen probe | A0 | 0.607 | 0.408 | +0.200 | 29 |
| cbramod pretrained frozen probe | A0 | 0.578 | 0.400 | +0.178 | 29 |
| cbramod random-init frozen probe | A0 | 0.603 | 0.421 | +0.182 | 29 |
| biot pretrained frozen probe | A0 | 0.617 | 0.418 | +0.199 | 29 |
| biot random-init frozen probe | A0 | 0.617 | 0.418 | +0.199 | 29 |
| reve pretrained frozen probe | A0 | 0.714 | 0.512 | +0.202 | 29 |
| reve random-init frozen probe | A0 | 0.596 | 0.417 | +0.179 | 29 |
| classical spectral | A0 | 0.621 | 0.427 | +0.194 | 29 |
| classical riem | A0 | 0.739 | 0.529 | +0.211 | 29 |
| classical csp | A0 | 0.716 | 0.494 | +0.222 | 29 |
| EEGNet ERM | A0 | 0.726 | 0.508 | +0.219 | 29 |
| labram pretrained lora fine-tuned (F5) | A0 | 0.671 | 0.468 | +0.203 | 29 |
| labram pretrained full fine-tuned (F5) | A0 | 0.666 | 0.475 | +0.191 | 29 |
| labram random-init lora fine-tuned (F5) | A0 | 0.623 | 0.416 | +0.208 | 29 |
| labram random-init full fine-tuned (F5) | A0 | 0.612 | 0.411 | +0.201 | 29 |
| cbramod pretrained lora fine-tuned (F5) | A0 | 0.689 | 0.454 | +0.235 | 29 |
| cbramod pretrained full fine-tuned (F5) | A0 | 0.698 | 0.467 | +0.231 | 29 |
| cbramod random-init lora fine-tuned (F5) | A0 | 0.671 | 0.466 | +0.206 | 29 |
| cbramod random-init full fine-tuned (F5) | A0 | 0.663 | 0.458 | +0.205 | 29 |
| biot pretrained lora fine-tuned (F5) | A0 | 0.617 | 0.391 | +0.225 | 29 |
| biot pretrained full fine-tuned (F5) | A0 | 0.611 | 0.405 | +0.206 | 29 |
| biot random-init lora fine-tuned (F5) | A0 | 0.630 | 0.421 | +0.209 | 29 |
| biot random-init full fine-tuned (F5) | A0 | 0.628 | 0.417 | +0.211 | 29 |
| reve pretrained lora fine-tuned (F5) | A0 | 0.738 | 0.532 | +0.206 | 29 |
| reve pretrained full fine-tuned (F5) | A0 | 0.732 | 0.531 | +0.201 | 29 |
| reve random-init lora fine-tuned (F5) | A0 | 0.641 | 0.446 | +0.195 | 29 |
| reve random-init full fine-tuned (F5) | A0 | 0.646 | 0.456 | +0.190 | 29 |

## C4: ds003838 within-task load contrast

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.550 | 0.533 | +0.018 | 65 |
| labram random-init frozen probe | A0 | 0.521 | 0.514 | +0.007 | 65 |
| cbramod pretrained frozen probe | A0 | 0.520 | 0.515 | +0.006 | 65 |
| cbramod random-init frozen probe | A0 | 0.532 | 0.523 | +0.010 | 65 |
| biot pretrained frozen probe | A0 | 0.560 | 0.535 | +0.024 | 65 |
| biot random-init frozen probe | A0 | 0.556 | 0.534 | +0.022 | 65 |
| reve pretrained frozen probe | A0 | 0.574 | 0.550 | +0.024 | 65 |
| reve random-init frozen probe | A0 | 0.531 | 0.522 | +0.010 | 65 |
| classical spectral | A0 | 0.575 | 0.545 | +0.030 | 65 |
| classical riem | A0 | 0.590 | 0.552 | +0.038 | 65 |
| classical csp | A0 | 0.548 | 0.522 | +0.025 | 65 |
| EEGNet ERM | A0 | 0.602 | 0.566 | +0.036 | 65 |

## D1: COG-BCI harmonized extreme (within-dataset)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.722 | 0.652 | +0.070 | 29 |
| labram random-init frozen probe | A0 | 0.657 | 0.608 | +0.049 | 29 |
| cbramod pretrained frozen probe | A0 | 0.613 | 0.583 | +0.030 | 29 |
| cbramod random-init frozen probe | A0 | 0.632 | 0.592 | +0.040 | 29 |
| biot pretrained frozen probe | A0 | 0.725 | 0.641 | +0.084 | 29 |
| biot random-init frozen probe | A0 | 0.714 | 0.625 | +0.089 | 29 |
| reve pretrained frozen probe | A0 | 0.787 | 0.698 | +0.089 | 29 |
| reve random-init frozen probe | A0 | 0.613 | 0.576 | +0.037 | 29 |
| classical spectral | A0 | 0.725 | 0.648 | +0.077 | 29 |
| classical riem | A0 | 0.738 | 0.668 | +0.069 | 29 |
| classical csp | A0 | 0.684 | 0.629 | +0.055 | 29 |
| EEGNet ERM | A0 | 0.813 | 0.703 | +0.111 | 29 |

## D2: STEW rest vs SIMKAP (within-dataset)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.826 | 0.739 | +0.086 | 34 |
| labram random-init frozen probe | A0 | 0.748 | 0.674 | +0.074 | 34 |
| cbramod pretrained frozen probe | A0 | 0.689 | 0.634 | +0.055 | 34 |
| cbramod random-init frozen probe | A0 | 0.721 | 0.656 | +0.065 | 34 |
| biot pretrained frozen probe | A0 | 0.847 | 0.757 | +0.090 | 34 |
| biot random-init frozen probe | A0 | 0.868 | 0.778 | +0.090 | 34 |
| reve pretrained frozen probe | A0 | 0.875 | 0.778 | +0.097 | 34 |
| reve random-init frozen probe | A0 | 0.687 | 0.631 | +0.056 | 34 |
| classical spectral | A0 | 0.864 | 0.777 | +0.087 | 34 |
| classical riem | A0 | 0.812 | 0.734 | +0.078 | 34 |
| classical csp | A0 | 0.837 | 0.764 | +0.073 | 34 |
| EEGNet ERM | A0 | 0.882 | 0.785 | +0.097 | 34 |

## S1: construct-mismatched (secondary)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.634 | 0.590 | +0.043 | 29 |
| labram random-init frozen probe | A0 | 0.567 | 0.550 | +0.017 | 29 |
| cbramod pretrained frozen probe | A0 | 0.512 | 0.510 | +0.002 | 29 |
| cbramod random-init frozen probe | A0 | 0.524 | 0.519 | +0.004 | 29 |
| biot pretrained frozen probe | A0 | 0.642 | 0.599 | +0.044 | 29 |
| biot random-init frozen probe | A0 | 0.636 | 0.591 | +0.045 | 29 |
| reve pretrained frozen probe | A0 | 0.542 | 0.528 | +0.013 | 29 |
| reve random-init frozen probe | A0 | 0.511 | 0.511 | -0.000 | 29 |
| classical spectral | A0 | 0.638 | 0.588 | +0.050 | 29 |
| classical riem | A0 | 0.587 | 0.554 | +0.033 | 29 |
| classical csp | A0 | 0.604 | 0.567 | +0.037 | 29 |
| EEGNet ERM | A0 | 0.608 | 0.583 | +0.026 | 29 |

## S2: construct-mismatched (secondary)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.540 | 0.525 | +0.015 | 65 |
| labram random-init frozen probe | A0 | 0.526 | 0.517 | +0.009 | 65 |
| cbramod pretrained frozen probe | A0 | 0.514 | 0.510 | +0.004 | 65 |
| cbramod random-init frozen probe | A0 | 0.521 | 0.514 | +0.007 | 65 |
| biot pretrained frozen probe | A0 | 0.556 | 0.529 | +0.027 | 65 |
| biot random-init frozen probe | A0 | 0.559 | 0.532 | +0.027 | 65 |
| reve pretrained frozen probe | A0 | 0.543 | 0.526 | +0.017 | 65 |
| reve random-init frozen probe | A0 | 0.518 | 0.512 | +0.006 | 65 |
| classical spectral | A0 | 0.530 | 0.517 | +0.014 | 65 |
| classical riem | A0 | 0.548 | 0.526 | +0.022 | 65 |
| classical csp | A0 | 0.517 | 0.510 | +0.007 | 65 |
| EEGNet ERM | A0 | 0.556 | 0.529 | +0.027 | 65 |

## S3: construct-mismatched (secondary)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.643 | 0.570 | +0.072 | 34 |
| labram random-init frozen probe | A0 | 0.584 | 0.544 | +0.040 | 34 |
| cbramod pretrained frozen probe | A0 | 0.499 | 0.500 | -0.001 | 34 |
| cbramod random-init frozen probe | A0 | 0.492 | 0.497 | -0.005 | 34 |
| biot pretrained frozen probe | A0 | 0.531 | 0.509 | +0.021 | 34 |
| biot random-init frozen probe | A0 | 0.718 | 0.600 | +0.118 | 34 |
| reve pretrained frozen probe | A0 | 0.508 | 0.504 | +0.004 | 34 |
| reve random-init frozen probe | A0 | 0.494 | 0.494 | +0.000 | 34 |
| classical spectral | A0 | 0.552 | 0.538 | +0.014 | 34 |
| classical riem | A0 | 0.498 | 0.495 | +0.003 | 34 |
| classical csp | A0 | 0.474 | 0.483 | -0.009 | 34 |
| EEGNet ERM | A0 | 0.517 | 0.508 | +0.009 | 34 |

## S4: construct-mismatched (secondary)

| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |
|---|---|---|---|---|---|
| labram pretrained frozen probe | A0 | 0.525 | 0.507 | +0.017 | 65 |
| labram random-init frozen probe | A0 | 0.525 | 0.507 | +0.018 | 65 |
| cbramod pretrained frozen probe | A0 | 0.500 | 0.500 | +0.001 | 65 |
| cbramod random-init frozen probe | A0 | 0.498 | 0.499 | -0.001 | 65 |
| biot pretrained frozen probe | A0 | 0.512 | 0.500 | +0.012 | 65 |
| biot random-init frozen probe | A0 | 0.524 | 0.501 | +0.023 | 65 |
| reve pretrained frozen probe | A0 | 0.525 | 0.508 | +0.017 | 65 |
| reve random-init frozen probe | A0 | 0.489 | 0.496 | -0.007 | 65 |
| classical spectral | A0 | 0.517 | 0.505 | +0.012 | 65 |
| classical riem | A0 | 0.519 | 0.500 | +0.019 | 65 |
| classical csp | A0 | 0.498 | 0.500 | -0.002 | 65 |
| EEGNet ERM | A0 | 0.535 | 0.516 | +0.019 | 65 |

