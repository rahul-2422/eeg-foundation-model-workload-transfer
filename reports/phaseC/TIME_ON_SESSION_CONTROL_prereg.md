# Phase C — time-on-session control on COG-BCI: pre-registration (2026-10-15, before RS_End_EO is preprocessed or classified)

Purpose: STEW's rest-vs-SIMKAP label is confounded with time on task and cannot be tested inside STEW (`DATASET_CARDS.md`).
COG-BCI records the **same** eyes-open rest twice per session, at the start (`RS_Beg_EO`) and at the end (`RS_End_EO`),
so a classifier can be tested for whether it keys on elapsed session time rather than workload.

## Data and front end
`RS_End_EO` (87 files = 29 subjects x 3 sessions, 60 s) goes through exactly the faithful Gate 2P pipeline
(`scripts/stage1b_preprocess_faithful.py`: full-montage ICA + ICLabel, project to the 14 Emotiv channels, 128 Hz, 2 s epochs),
same code and parameters as the existing `rest_eo` (`RS_Beg_EO`), `matb_diff` and `nback_2` epochs in
`data/cogbci/stage1b_faithful_2s/`. No parameter changes. Subjects: the 29 with all required recordings.

## (a) Same condition, separated only by session position
LOSO over subjects, faithful spectral view (RBF-SVM, standardized 70-d relative log band-power, balanced weights;
`view_spectral`, `faithful=True`), two classes: `RS_Beg_EO` = 0 vs `RS_End_EO` = 1, all three sessions of a subject pooled,
no epoch cap. Per-held-out-subject ROC-AUC; headline = mean over the 29 subjects. Chance = 0.5.
**Material if mean AUC >= 0.70 (Interpretation, my suggestion, fixed now).**
Negative control: recording-level label swap (each subject's Beg/End labels swapped with probability 0.5, 10 reps, same split);
"above chance" if the control mean AUC exceeds 0.55.

## (b) Frozen extreme classifier applied to End-of-session rest
The Stage 1b extreme-check classifier (spectral features + logistic regression, `faithful=True`: standardized, balanced class
weights), trained on the **other** subjects' `RS_Beg_EO` (class 0) vs `MATB-difficult + 2-back` (class 1) epochs, full data,
no cap. For each held-out subject, apply it to (i) that subject's `RS_End_EO` epochs, (ii) their `RS_Beg_EO` epochs, (iii) their
task epochs (MATB-difficult + 2-back), and record the fraction predicted "high" for each. Aggregate as the mean over the 29
subjects (median also reported). Also report the End-minus-Beg difference (paired Wilcoxon across subjects).
**Material if the End_EO "high" fraction >= 0.5 x the task-epoch "high" fraction (Interpretation, fixed now).**
Interpretation note fixed now: because the classifier uses balanced class weights on an ~8%/92% training set, its false-positive
rate on rest may already be sizeable; the Beg_EO fraction is the reference for that, and it will be stated plainly if the literal
threshold is crossed mainly because the Beg_EO baseline is already high. The literal threshold still decides.

## Decision
Material if (a) or (b) holds -> escalate to me and **do not start Stage 3 (item 6)**. Not material -> proceed. Either way the
numbers are reported as found, nothing is tuned, and a subject-level table is stored in `reports/phaseC/time_on_session_raw.pkl`.
