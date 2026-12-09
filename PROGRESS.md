# Progress log

Blockers are numbered B1 to B15. Keys in square brackets are entries in `references.bib`.

## 2026-09-23: setup and data

Phase 1. Python 3.11 environment with uv (torch, mne, braindecode); GPU verified. COG-BCI downloaded and checksum-verified
(29 subjects, 3 sessions). The MINDSCOPE preprocessing script was reused. STEW needs an IEEE DataPort login.

## 2026-09-24: preprocessing and two file-discovery bugs

Phase 1. MINDSCOPE event codes match the COG-BCI n-back files, so only file discovery changed. Two bugs fixed: spurious
empty label keys, and an inconsistent nesting depth in the released subject zips that hid 81 of 87 recordings per label.
MSDG-FT classifier built from its Algorithm 1.

## 2026-09-24: Blocker B1 encountered: MSDG-FT features and splits unspecified
Phase: 1.  Context: reproducing MSDG-FT.  What is ambiguous: how raw EEG becomes the 2080-dimensional input, and whether splits are subject-wise.  Why it blocks: a guess cannot be told apart from a real method difference.

## 2026-09-25: B1 answered after literature survey
Answer: the published full text confirms the omission and no code was found; the recipe is unrecoverable. STEW has 48 subjects (the paper's 45 is an error).  Resulting change: primary baseline changed to Wang et al. 2024 (`PLAN.md`).  Sources: [abinaya2026], [safari2024], [yedukondalu2025], [hasan2025], [lim2018].

## 2026-09-26: Blocker B2 encountered: stated n-back levels do not exist
Phase: 1.  Context: reproducing SCDA on COG-BCI.  What is ambiguous: the paper names 1-back and 3-back; COG-BCI has 0, 1 and 2-back, and MATB has three levels for two labels.  Why it blocks: the task pairing defines the labels.

## 2026-09-26: B2 answered after literature survey
Answer: the intended pairing cannot be recovered.  Resulting change: all pairings run and the closest match labeled as such; SCDA's classifier is a pair of prototype classifiers, not an SVM.  Sources: [wang2024scda], [hinss2023], [pereirasoares2024], [shin2018].

## 2026-09-26: Blocker B3 encountered: SCDA terms undefined
Phase: 1.  Context: implementing SCDA.  What is ambiguous: the Q_Y and Q_c matrices and the values of beta and delta.  Why it blocks: the objective cannot be built.

## 2026-09-26: B3 answered after literature survey
Answer: the cited work and its code give Q_Y and Q_c; beta and delta have no transferable values. A later check found Wang et al.'s Eq. 3 defines the repulsion center as the complement-class mean, which the code already used.  Resulting change: beta and delta grid-searched.  Sources: [du2021], [liang2019], [wang2024scda].

## 2026-09-28: bugs found before and during the full SCDA run

Phase 1. The within-class matrix had a squared normalization (fixed; pilot accuracies did not move). The matrix code was
rewritten in closed form and checked against the dense version. On 2026-09-29 the first full grid proved invalid: PSD
features were in volts, which made beta and delta inert. Fixed by converting to microvolts.

## 2026-09-29: Blocker B4 encountered: one term dominates the objective
Phase: 1.  Context: the grid was still flat after the units fix.  What is ambiguous: the equation weights M and L equally, but L is 4 to 6 orders of magnitude larger.  Why it blocks: beta and delta cannot act, and adding a weight would change the method.

## 2026-10-01: B4 answered after literature survey
Answer: the paper normalizes M by sample count and not L.  Resulting change: L normalized the same way; Q_Y and Q_c then needed the same normalization.  Sources: [wang2024scda], [long2014], [wang2020], [rahman2022], [cheng2015], [liang2019].

## 2026-10-01: Blocker B5 encountered: a PCA step was missed
Phase: 1.  Context: rereading the method.  What is ambiguous: whether and on what data PCA to 20 dimensions is fit.  Why it blocks: it changes the SCDA input.

## 2026-10-01: B5 answered after literature survey
Answer: PCA to 20 dimensions is stated; the fit scope is not.  Resulting change: PCA fit on source plus calibration data (already implemented).  Sources: [wang2024scda] Section II.B.

## 2026-10-01: Blocker B6 encountered: output dimension k unspecified
Phase: 1.  Context: accuracy identical across all beta and delta.  What is ambiguous: the paper gives no k; k was 20, equal to the input dimension.  Why it blocks: with k equal to d every valid basis gives the same distances (proved and checked numerically).

## 2026-10-01: B6 answered after literature survey
Answer: the reference code always uses k well below the PCA dimension.  Resulting change: joint grid over k, beta and delta.  Sources: [du2021] and its released code, [wang2024scda].

## 2026-10-01: Blocker B7 encountered: reproduction about 30 points short
Phase: 1.  Context: full joint grid of 4,050 configurations.  What is ambiguous: best accuracy was 66.1% within subject and 67.1% leave-one-subject-out, against 96.61% and 90.98%.  Why it blocks: the Phase 1 done-condition is not met.

## 2026-10-05: B7 answered after literature survey
Answer: the literature does not explain the gap; an ordered set of diagnostics was fixed instead.  Resulting change: diagnostics run on 2026-10-06; project replanned as Phases A to E.  Sources: [wang2024scda], [hinss2023], [zhou2022], [white2023], [li2021], [kessler2025], [delpup2025partitioning], [delpup2025preprocessing], [hou2026], [liang2019], [xu2024].

## 2026-10-06: diagnostics and the move to Phase A

Plain baselines (LDA, linear SVM, kNN, naive Bayes) were at chance (within 51.9%, LOSO 50.2%). A classifier using only
the 20 calibration samples matched the SCDA grid mean (55.1% against 55.4%), so the SCDA mathematics is not the
bottleneck. N-back stayed at 54 to 56% even within task; MATB reached 63 to 68%. A 5-subject preprocessing comparison
was inconclusive. Execution plan v2 replaced the reproduction gate with Phase A. A0 passed: 62 identical channels
across all 29 subjects (`reports/phaseA/channel_audit.md`, `reports/phaseA/A0_setup.md`).

## 2026-10-06: Blocker B8 encountered: physiology contrasts disagree with expectation
Phase: A (A1).  Context: theta and alpha workload contrasts.  What is ambiguous: n-back shows no effect in either band and MATB alpha rises instead of falling.  Why it blocks: it could be a front-end defect.

## 2026-10-06: B8 answered after literature survey
Answer: both reproduce the dataset authors' own technical validation; the expected direction came from a different contrast. The whole-scalp extent of the MATB alpha effect stays unexplained.  Resulting change: A1 and A3 criteria amended; Gate 1 passed (eyes-closed alpha control significant on 5 of 5 posterior channels).  Sources: [hinss2023], [mubaroq2026], [ke2021], [popov2018], [scharinger2017], [brouwer2012], [dai2017], [samiei2022], [chu2022], [pontiggia2024], [foxe2011], [whitham2007], [donoghue2020].

## 2026-10-06: Blocker B9 encountered: interpolation criterion unstated
Phase: A (A2).  Context: matching the dataset authors' cleaning.  What is ambiguous: the formula behind "channel interpolation at 2 SD".  Why it blocks: Arm 2 cannot be called a match; a marked placeholder was used.

## 2026-10-06: Blocker B10 encountered: accuracy far above the published result
Phase: A (A2).  Context: reproducing within-task Riemannian classification.  What is ambiguous: accuracy was above target with small shuffled-versus-blocked gaps; the cross-validation granularity is unclear.  Why it blocks: Gate 2 cannot be read.

## 2026-10-07: Gate 2 fails on n-back

The Hinss-matched arm is about 31 points above the published n-back result, far outside the 5-point tolerance.

## 2026-10-08: Gate 2 measurement complete

All 16 cells (2 cleaning arms x 2 tasks x 2 bands x 2 splits) were 8.8 to 31.2 points above target; the Hinss-matched arm
was at 96 to 99.7%. Gate 2 recorded as FAIL.

## 2026-10-09: recording-identity diagnostics and Phase A closeout

Trace-only features do not explain the accuracy. Cross-session and leave-one-subject-out accuracy collapses by 30 to 69
points in all 8 cells. The same class in different sessions is as separable as different classes in one session, task
order is pseudorandomized, and permutation checks behave as expected. Reports: `reports/phaseA/A2b_diagnostics.md`,
`reports/phaseA/A2c_controls.md`.

## 2026-10-10: Option 1, pre-checks and frozen protocol

I approved Option 1 with two pre-checks. The permutation null had shuffled epochs rather than files; redone at file level,
the findings held (one cell became marginal). With no cleaning at all, same-class-different-session accuracy is still
98.5 to 99.8%. Leave-one-subject-out baselines are low (36 to 43% for 3 classes) with negative controls at chance.
`PROTOCOL.md` frozen.

## 2026-10-12: Stage 1 (Gate 2P), cross-subject anchor

Phase B, pre-registered (`reports/phaseB/STAGE1_GATE2P_prereg.md`) against [mubaroq2026]. MIXED: MATB spectral and CSP
within tolerance; n-back, MATB Riemannian and the binary extreme macro-F1 below it. Nothing tuned.

## 2026-10-14: Stage 1b fidelity audit and Phase C start

Five reproduction gaps fixed. Positive control AUC 0.925. MATB Riemannian moved into tolerance, MATB spectral out; n-back
and the binary check stayed below. I accepted the MIXED outcome. Harmonized labels and metric policy frozen
(`PROTOCOL.md`); dataset cards started.

## 2026-10-14: Blocker B11 encountered: STEW and Neuro2021 cards unverified
Phase: C.  Context: dataset cards.  What is ambiguous: subjects, sessions, channels and recording structure.  Why it blocks: label and split design depend on them.

## 2026-10-15: B9 answered after literature survey
Answer: the dataset paper states a one-sided criterion on channel standard deviation on band-limited epochs; pooling and interpolation details stay unresolved.  Resulting change: no rerun, differences recorded; no current conclusion depends on it.  Sources: [hinss2023].

## 2026-10-15: B10 partially answered after literature survey
Answer: the authors used cross-validation within subject and session; why their number is lower is unknown.  Resulting change: Gate 2 superseded by Gate 2P; protocol made subject-disjoint.  Sources: [hinss2023], [white2023].

## 2026-10-15: B11 answered after literature survey
Answer: dataset pages and primary papers supplied the fields. STEW's high class carries a time-on-task confound; its reference and units stay unverified.  Resulting change: cards rebuilt from the files (`reports/phaseC/DATASET_CARDS.md`).  Sources: [lim2018], [lim2018dataset], [mubaroq2026], [chervitha2026], [roy2022], [hinss2023], [hinss2021v1], [hinss2021v2].

## 2026-10-15: Blocker B12 encountered: Neuro2021 may be part of COG-BCI
Phase: C.  Context: Neuro2021 metadata.  What is ambiguous: author team, ethics number and hardware match COG-BCI.  Why it blocks: a duplicate would leak between source and target.

## 2026-10-15: B12 resolved by decision rule and check
Answer: rule fixed beforehand (drop on any match). All 90 of 90 MATB recordings matched the same-numbered COG-BCI participant, session and level (scores 0.838 to 0.949, threshold 0.245).  Resulting change: Neuro2021 dropped.  Sources: [hinss2021v1], [hinss2021v2], [hinss2022], [hinss2023], `reports/phaseC/NEURO2021_DUPLICATE_CHECK.md`.

## 2026-10-15: Phase C results, ds003838 and Stage 3 start

STEW anchor recorded as PASS (`reports/phaseC/STEW_ANCHOR_prereg.md`); 34 subjects retained against the paper's 47.
Time-on-session control: a weak signal in rest, not shown to drive the classifier; time on task is carried as a
limitation. ds003838 added (65 subjects). Foundation model adapter built and checked against released code and weights.

## 2026-10-18: Gate 3P and Phase E pre-registration

Gate 3P recorded as PASS with documented exceptions (`reports/phaseD/GATE3P_results.md`). Pretrained beats random-init
for LaBraM and REVE everywhere, CBraMod with mean pooling only, BIOT in 1 of 8 cells. ds003838 is a floor-effect task.
GPU path added (float32 matches CPU). Phase E pre-registered (`reports/phaseE/PHASE_E_prereg.md`).

## 2026-10-18: Blocker B13 encountered: CBraMod parameter count
Phase: D.  Context: checking the released checkpoint.  What is ambiguous: it has 4.92M parameters against the paper's 4.0M; the weights are the official release and load cleanly.  Status: open, non-blocking; correction noted in `PROTOCOL.md` Section 17.

## 2026-10-22: Phase E stages up to fine-tuning

The run was resumed on 2026-10-20 before approval after a run-time trigger fired; this was logged as a process lapse and
the rule tightened (implementation notes item 16). 2 of 98 negative controls crossed; a rebalanced control with a rule
fixed beforehand attributed this to the control design. No foundation model exceeds EEGNet by more than the minimum
detectable effect; alignment does not help (`reports/phaseE/PRE_E3_REPORT.md`).

## 2026-10-22: Blocker B14 encountered: C1 Riemannian view below chance
Phase: E.  Context: the C1 Riemannian view scores 0.418 and was chosen by source validation.  What is ambiguous: bug, label mapping or domain shift.  Why it blocks: it is the registered comparator.

## 2026-10-22: B14 answered after literature survey
Answer: label mapping and scoring bias ruled out; the pattern fits a shift beyond translation, and near-tie source-validation selection is a known failure. An exploratory diagnostic (2026-10-23) did not identify the cause.  Resulting change: registered rule and tables kept; C1 reporting text.  Sources: [jamalabadi2016], [mellot2023], [zanini2018], [rodrigues2019], [bleuze2022], [haufe2014], [gulrajani2021], [teney2023].

## 2026-10-23: fine-tuning started

Fine-tuning and LoRA runs (E3) launched after the day-of GPU checks passed (implementation notes item 17 e): `test_gpu_matches_cpu` gave an fp32 maximum relative difference from the CPU embeddings of 2.7e-5 for LaBraM, 4.1e-6 for CBraMod, 2.7e-7 for BIOT and 4.3e-7 for REVE, and `scripts/pe_ft_test.py` passed for all four models in LoRA and full mode.

## 2026-10-28: fine-tuning complete

No cost trigger fired. 28 of 48 comparisons favor fine-tuned over frozen, none the reverse. No label-efficiency arm
improves on k = 0 by more than the minimum detectable effect. Only fine-tuned REVE in C1 exceeds EEGNet
(`reports/phaseE/E3_REPORT.md`).

## 2026-10-29: sensitivity analyses and Phase 5 inputs

EOG-proxy cleaning arm: model probes unchanged within the minimum detectable effect, classical views drop in C1. A wider
learning-rate grid changes mean AUC by at most 0.027. Results and deviations written to `reports/phase5/`.

## 2026-11-07: SCDA comparison dropped

See `PLAN.md`. Under matched cleaning the spectral view in C1 is no longer above every frozen foundation model.

## 2026-11-18: Blocker B15 encountered: three citation discrepancies
Phase: 5.  Context: source audit.  What is ambiguous: a wrong first author and year, an alignment citation pointing to another paper, two REFORMS module names.  Why it blocks: citations must match the primary records.

## 2026-11-26: B15 answered after literature survey
Answer: all three resolved against the primary records.  Resulting change: bibliography and text corrected.  Sources: [cheng2015], [he2020], [kapoor2024].

## 2026-11-29: write-up support

No new fits. Added citations, deviation entries, the P3 split B table and 95% paired confidence intervals
(`reports/phaseE/CI_tables.md`; 573 rows consistent with the source tables). 32 of 162 "indistinguishable" readings have
an interval excluding zero; readings follow the registered rule and are unchanged.
