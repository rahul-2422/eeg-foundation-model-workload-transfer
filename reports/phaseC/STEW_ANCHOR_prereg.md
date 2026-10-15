# Phase C — STEW external anchor: pre-registration (written 2026-10-15, before any STEW file is opened)

Reproduce Mubaroq et al. 2026 (IASC 41) on STEW with their STEW-specific pipeline, on this
project's own implementation. Per my standing rule: **no tuning toward the targets.** A
miss is reported as found; escalate on any gate result.

## 1. Targets (verified against the paper's full text, 2026-10-15)

| Role | Quantity | Target |
|---|---|---|
| **Primary gate** (AUC-first policy, `PROTOCOL.md` Sec. 7) | Table 1, STEW workload binary, per-subject LOSO ROC-AUC: Spectral / Riemannian / CSP | **0.808 / 0.766 / 0.840** |
| **Secondary** | Table 4, STEW single-dataset PSD LOSO macro-F1 | **0.690** (SD not stated in paper) |

## 2. Tolerances (`Interpretation`, fixed now)

- **Primary:** each view's mean per-subject AUC within **0.045** of target (same tolerance as Gate 2P,
  which sits just under the working MDE of 0.0552, `PROTOCOL.md` Sec. 7). All three views gate
  (I listed CSP as primary here, unlike Gate 2P where it was advisory).
- **Secondary:** macro-F1 within **0.07** of 0.690 (the Phase C plan's stated tolerance).
- **Readings, decided now:** all three AUCs within tolerance -> PASS. Below tolerance on any view ->
  report per cell, inspect label construct / class balance / epoch sampling, **do not tune
  preprocessing or hyperparameters to close it.** Any cell above target + 0.045 -> suspect leakage
  first (re-check subject-disjointness, run the recording-level negative control below) before
  accepting. Mixed -> per cell, no averaging into an overall pass.
- Capped (100 stratified epochs/training subject, 3 subsamples) and full-data variants both
  reported; reading applies per variant. Held-out subject never capped (`PROTOCOL.md` Sec. 8).

## 3. Pipeline (Mubaroq Sec. 3.2, stated parts verbatim; unstated parts `Interpretation`)

Stated: notch + 0.5-45 Hz band-pass; extended-infomax ICA on a 1 Hz high-passed copy; frontal-
correlation EOG-proxy component rejection (no ICLabel); bad-channel detection by
median-absolute-deviation z-score on log peak-to-peak plus flat-channel detection; spherical-
spline interpolation **before** average referencing; 2 s epochs; recordings with <30% epoch
retention excluded (paper: 10 of 96 excluded; median retention 77%).

**NOT STATED in the paper (implementation choices, frozen now, none tuned on STEW results):**
1. Mains frequency: verify from the data's PSD; default 50 Hz if no clear 60 Hz line.
2. MAD rule: z = 0.6745*(x - median)/MAD of log10 peak-to-peak across the 14 channels per
   recording; bad if |z| > 3.5 (Iglewicz-Hoaglin convention) or flat (peak-to-peak < 1 uV).
3. EOG proxy channel: mean of AF3 and AF4 (the most frontal pair). Components rejected via MNE
   `find_bads_eog` defaults (z-score measure, threshold 3.0) against that proxy.
4. ICA: `extended-infomax`, n_components = data rank after average reference, fixed random seed.
5. Epoch rejection for retention: peak-to-peak > 200 uV after cleaning. Retention = kept / total
   2 s epochs per recording. Median retention (paper: 77%) is **reported as a fidelity check, not
   tuned toward.**
6. Epochs non-overlapping (overlap unstated).
7. Features/classifiers: the faithful-arm views from `scripts/stage1_classify_gate2p.py`
   (`faithful=True`: 70-d relative log band-power, train-fold standardization, balanced class
   weights): RBF-SVM (spectral), tangent-space LR (Riemannian), CSP(6)+LDA; macro-F1 from
   spectral features + logistic regression (C=1, lbfgs, max_iter 2000). LOSO over subjects.
8. Label: STEW low = rest, high = SIMKAP multitasking. Whether STEW's rest is eyes-open or
   eyes-closed is recorded from the data/readme (`DATASET_CARDS.md`) before computing; if
   eyes-closed, that is logged as a construct mismatch against the frozen COG-BCI "low" class
   (`PROTOCOL.md` Sec. 14) and escalated, not silently accepted.

## 4. Reported alongside the gate

- **Survivors:** recordings retained after the <30% rule, subjects with both classes surviving
  (the LOSO n), per-class retention. Paper reference: 86 of 96 recordings.
- Per-subject AUC distribution (median, IQR), AUC-vs-macro-F1 gap, class balance of the LOSO set.
- **Negative control (mandatory):** permute class labels at the recording level, same split;
  require near chance. Any control above chance -> escalate.
- Confound note (`PROTOCOL.md` Sec. 15): STEW cleaning (EOG-proxy) differs from COG-BCI's
  (ICLabel) by construction.

## 5. Escalation

Any gate result (pass or miss), any negative control above chance, any change needed to frozen
text, or rest condition found to be eyes-closed.
