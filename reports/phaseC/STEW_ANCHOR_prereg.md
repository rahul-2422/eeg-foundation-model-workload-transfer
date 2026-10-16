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

---

## Results (computed 2026-10-15; pipeline, tolerances and views exactly as frozen above, nothing tuned)

Scripts: `scripts/stew_anchor_preprocess.py`, `scripts/stew_anchor_classify.py`; raw results
`reports/phaseC/stew_anchor_raw.pkl`. Per-subject AUC (mean of the 3 subsamples for the capped variant), LOSO.

### Survivors (data facts)
- 96 recordings, 48 subjects, one `lo` and one `hi` file each (19200 samples x 14 columns = 150 s at the inferred
  128 Hz, matching Lim et al.'s 2.5 min). **17 recordings fall under 30% epoch retention and are excluded; 79
  recordings survive** (paper: 86 of 96). **34 subjects keep both classes** and form the LOSO set (2012 lo / 1754 hi
  epochs). Per-class median retention: lo 0.80, hi 0.57; overall median 0.66 (paper: 0.77).
- Retention fidelity miss, not tuned toward: the paper does not state its per-epoch rejection rule, so the frozen
  choice (200 uV peak-to-peak) plus the frozen MAD rule (54 of 96 recordings flagged at least one bad channel)
  rejects more than theirs. Their implied LOSO N is about 47 (B11), mine is 34.
- Released files contain no channel with peak-to-peak above 9000 uV (0 of 96), unlike the paper's example of T7
  saturating. Not explained; logged, not chased.
- Rest condition is eyes-open (Lim et al. 2018, B11 answer). My own file probe agrees weakly (occipital alpha share
  larger in `lo` for only 27 of 48 subjects, i.e. no eyes-closed signature), but is not the evidence used.

### Primary gate: per-subject LOSO AUC vs Table 1 (tolerance +/-0.045)
| View | Target | Full (n=34) | vs target | Capped (n=34) | vs target | Reading |
|---|---|---|---|---|---|---|
| Spectral (RBF-SVM) | 0.808 | 0.8693 (SD 0.113) | +0.061 | 0.8726 (SD 0.108) | +0.065 | **above tolerance** |
| Riemannian | 0.766 | 0.7992 (SD 0.187) | +0.033 | 0.7971 (SD 0.189) | +0.031 | within |
| CSP | 0.840 | 0.8462 (SD 0.137) | +0.006 | 0.8383 (SD 0.138) | -0.002 | within |

### Secondary: PSD + logistic regression macro-F1 vs Table 4 (tolerance +/-0.07)
Full 0.7668 (SD 0.131), capped 0.7657 (SD 0.127), target 0.690: +0.077 / +0.076, **marginally above tolerance** in
both variants. AUC for this classifier 0.866; class-balanced-subsample macro-F1 0.772 (the STEW LOSO set is
near-balanced, so the natural-vs-balanced gap is about 0.005, unlike COG-BCI's extreme construct).

### Negative control (recording-level label swap per subject, PSD+LR, 10 reps)
Mean AUC 0.501 (SD 0.054 across reps; range 0.43 to 0.59). Near chance, **not above chance**.

### Pre-registered reading, applied as written
Mixed: Riemannian and CSP within tolerance, spectral above target + 0.045, macro-F1 above target + 0.07. The
"above tolerance" rule says suspect leakage first. Checked: LOSO folds are subject-disjoint by construction
(`loso_multiclass` trains on `subjects != held_out`; no inner CV is used), and the recording-level negative control
is at chance. No leakage found. The result is therefore reported as found: **this implementation reproduces or
exceeds Mubaroq's STEW numbers, it does not fall short.** A plausible contributor, **not tested here**, is the
design confound recorded in B11: STEW's class equals the recording, rest always comes first, and the high class is
the last 3 minutes of an 18-minute fixed-order task, so rest-vs-SIMKAP can be separated by time-on-task and
recording identity as well as workload. That would raise any pipeline's score, Mubaroq's included, and is a reason
not to read an above-target anchor as "better pipeline". No preprocessing or hyperparameter was changed.

### Escalation
Gate result reported (mixed, above rather than below target). No negative control above chance. No change to frozen
text needed. Retention/survivor-count deviation from the paper noted above.

---

## Addendum 2026-10-15 (my decision): recorded as PASS
Gate status: **PASS.** Riemannian (0.799 vs 0.766) and CSP (0.846 vs 0.840) are within the 0.045 tolerance. Spectral is above
target (AUC 0.869 vs 0.808; PSD+LR macro-F1 0.767 vs 0.690), which the pre-registered reading treats as "check leakage first":
subject-disjointness verified by construction and the recording-level negative control is at chance (mean AUC 0.501), so
nothing indicates leakage. Reported as found, not tuned. A stricter reading ("reproduces from below or at target") is not
claimed; the anchor shows this implementation does not underperform Mubaroq's.

**Retained subjects: 34 with both classes (79 of 96 recordings survive the under-30% retention rule) against Mubaroq et al.'s
47 (implied by their LOSO N, `PROGRESS.md`, Blocker B11; 86 of 96 recordings).** The shortfall of 13 subjects is a fidelity
difference in quality control, not a result.

**Possible benign causes of the spectral overshoot (listed, NOT tested, nothing tuned toward the target):**
1. *Quality control:* the paper's per-epoch rejection rule and MAD cutoff are unstated. Mine (200 uV; |z| > 3.5) drops more
   recordings, mostly the `hi` ones (median retention hi 0.57 vs lo 0.80), so the 34 retained subjects are a cleaner, possibly
   more separable subset; a different subject set also changes the LOSO average (per-subject SD 0.11, so +0.06 is about 3
   standard errors of the mean at n=34 but the subset is not a random sample).
2. *Cleaning implementation:* the EOG-proxy channel (mean of AF3, AF4), the component threshold (MNE z-score 3.0), the bad-channel
   interpolation (54 of 96 recordings had a channel interpolated), ICA rank and seed all differ from whatever the authors used and
   can change relative band power.
3. *Standardization and class weighting:* train-fold-only `StandardScaler` and balanced class weights (Mubaroq Table A1 states
   "standardized" without saying how the statistics were fitted) may help the RBF-SVM on 70 correlated features more than the
   authors' version did.

---

## Addendum 2026-10-15 (my decisions): exclusions, selection effect, n = 34 detection threshold
**Excluded recordings (epoch retention below 30%; kept / total 2 s epochs):** sub01_lo 0.0% (0/75), sub01_hi 21.3% (16/75), sub02_hi 14.7%
(11/75), sub04_lo 6.7% (5/75), sub06_lo 4.0% (3/75), sub14_lo 4.0% (3/75), sub22_lo 8.0% (6/75), sub23_hi 0.0% (0/75), sub27_lo 28.0%
(21/75), sub27_hi 14.7% (11/75), sub28_hi 10.7% (8/75), sub30_lo 0.0% (0/75), sub33_lo 17.3% (13/75), sub33_hi 29.3% (22/75), sub36_hi
25.3% (19/75), sub38_lo 0.0% (0/75), sub45_hi 9.3% (7/75). That is 17 recordings (8 `lo`, 9 `hi`).
**Excluded subjects (14 of 48 lose at least one recording, so they have no both-class pair):** sub01, sub02, sub04, sub06, sub14, sub22,
sub23, sub27, sub28, sub30, sub33, sub36, sub38, sub45; sub01, sub27 and sub33 lose both recordings. **34 subjects remain, against
Mubaroq et al.'s 47.**
**Possible selection effect:** keeping only subjects whose both recordings pass our stricter QC may favor cleaner, more separable subjects,
and a different subject set moves a LOSO mean. This is a candidate contributor to the above-target spectral result (0.869 vs 0.808); untested.
**Minimum detectable AUC difference at n = 34:** spectral 0.0558, Riemannian 0.0928, CSP 0.0676, PSD+LR 0.0540 -> working threshold
**0.0928** (`PROTOCOL.md` Section 18). Nothing re-tuned.
