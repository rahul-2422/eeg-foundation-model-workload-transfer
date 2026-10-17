# ds003838: preprocessing, theta sanity check and time-only control, pre-registered 2026-10-15 (before any ds003838 EEG is preprocessed)

Labels and use are fixed by the Section 14 amendment (`PROTOCOL.md`). This file fixes everything computed before ds003838 may join Gate 3P.

## Data
Memory-task EEG for the 65 usable subjects only (no rest, ECG, pupil). Version served: v1.0.6; the changelog shows v1.0.3-1.0.6 only
added references, so EEG data equal v1.0.2. Per-file sizes and S3 ETags are in `data/ds003838/memory_set_manifest_s3.json`; sha256 of every
downloaded file is saved to `data/ds003838/CHECKSUMS.sha256`.

## Preprocessing (front-end rule, `PROTOCOL.md` Sec. 15: more than 20 channels, so full-montage ICA, then project to 14 channels)
Per subject, from the 63-channel, 1000 Hz continuous recording (read with h5py, MATLAB v7.3):
1. Notch 50 Hz, band-pass 0.5-45 Hz (analysis copy); 1 Hz high-pass (ICA copy); average reference on both.
2. Extended-infomax ICA on the **full montage**; ICLabel; reject eye / muscle / heart components with probability > 0.90 (as the faithful arm).
3. Apply to the analysis copy, **then** project to the 14 Emotiv channels and resample to 128 Hz.
**Computational deviations (Interpretation, logged):** (i) the recording is first resampled 1000 -> 250 Hz (anti-aliased; the 45 Hz low-pass makes this
lossless for our band) before ICA instead of resampling after cleaning, because ICA on 7400 s at 1000 Hz x 63 is impractical; (ii) the ICA is
fitted on 10 minutes of the ICA copy (10 evenly spaced 60 s chunks) and the unmixing is applied to the whole recording.
Epochs: 2 s at 128 Hz locked to each digit onset during encoding (n epochs for an n-digit sequence) plus the first 2 s of retention, taken as
[last-digit onset + 2.0 s, + 4.0 s) (retention start is not marked in the events; the 2 s stimulus-onset asynchrony is assumed). Same
definition for memory and listening. Instruction cue, baseline, recall and inter-trial interval are excluded. Epochs whose 14-channel
peak-to-peak exceeds 200 uV are dropped. Stored per epoch: class, load (5/9/13), sequence id, listening-block id and position in block,
digit position.

## Sanity check: frontal-midline theta (memory > listening)
Computed on the **cleaned 63-channel data before projection** (the 14-channel set has no midline channel). Frontal-midline cluster: Fz, F1, F2,
AFz (FCz is the reference and absent). Per epoch: Welch log power 4-8 Hz averaged over the cluster; per subject: mean over memory epochs
minus mean over listening epochs (same epoch definition, pooled loads). **Pass if the mean paired difference across subjects is > 0 and a
paired Wilcoxon signed-rank (one-sided, memory > listening) has p < 0.05.** Relative theta (theta / 1-45 Hz power) reported as sensitivity.
A failed check is escalated and ds003838 does not join Gate 3P.

## Time-only control (listening trials only; same epoch definition)
Listening sequences occur in contiguous blocks. Within each block of **at least 6** consecutive listening sequences, "first 3" vs "last 3"
sequences define the two groups (shorter blocks are dropped).
(i) LOSO ROC-AUC of the faithful spectral view (RBF-SVM, standardized relative log band-power, balanced) for first-3 (0) vs last-3 (1),
subject-disjoint, per held-out subject; headline = mean over subjects with a subject-bootstrap 95% CI (10,000 resamples). Negative control:
label swap at the block level, 10 reps.
(ii) The memory-vs-listening classifier (same view, trained on other subjects' pooled-load memory vs listening epochs) is applied to each
held-out subject's first-3 and last-3 listening epochs; report the "high" rate of each and **last-3 minus first-3**, with a paired Wilcoxon p
and a subject-bootstrap CI. The two listening groups are compared with each other, not with memory trials.
**Thresholds (Interpretation, fixed now):** the time confound counts as material if (i) mean AUC >= 0.70, or (ii) last-3 minus first-3 "high"
rate >= 0.05 with p < 0.05. Material -> escalate (reported as a limitation and as a reason not to read within-dataset memory-vs-listening
AUC at face value). Class prior 2:1 left as is; AUC primary, balanced accuracy secondary.

## Joining Stage 3
ds003838 is added to Gate 3P only after preprocessing completes and the theta sanity check passes. Respect the global 2-worker memory cap.

---

## Results (2026-10-16; `scripts/ds003838_preprocess.py`, `scripts/ds003838_checks.py`, raw `ds003838_checks_raw.pkl`; nothing tuned)
**Preprocessing:** 65 of 65 subjects completed (about 2 min each); 1.4 GB of epochs. The first run of the checks was stopped by the system for low memory (it held raw epochs
as float64); it was rerun in a low-memory form (70-d spectral features instead of raw epochs, same methods, same seeds). The repeated numbers are identical to the first run.
**Frontal-midline theta sanity check: PASS.** Mean memory-minus-listening log10 theta (Fz, F1, F2, AFz) +0.0490 (bootstrap 95% CI +0.036 to +0.063), higher in memory
in 61 of 65 subjects, one-sided paired Wilcoxon p = 5.2e-11. Relative theta (sensitivity): +0.124, 48 of 65 subjects, p = 3.7e-7.
**Time-only control (listening trials, first 3 vs last 3 sequences of blocks with at least 6 sequences): not material.**
(i) LOSO spectral AUC 0.571 (bootstrap 95% CI 0.551 to 0.592) against the 0.70 threshold; block-level label-swap negative control mean 0.500 (10 reps, range
0.493 to 0.511). (ii) The memory-vs-listening classifier calls 0.413 of first-3 and 0.420 of last-3 listening epochs "high": last minus first +0.007 (CI -0.013 to +0.028,
paired Wilcoxon p = 0.57) against the threshold of +0.05 with p < 0.05. A weak time-in-block signal exists in listening epochs (AUC 0.571) but does not move the
memory-vs-listening classifier. Carry as a limitation. ds003838 therefore joins Gate 3P as task T4.
