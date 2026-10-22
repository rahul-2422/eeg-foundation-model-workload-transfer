# ds003838 T4: EXPLORATORY 14-channel vs full-montage check (written 2026-10-18, before it is run)

**Exploratory: T4 results have already been seen. This is not pre-registered inference, is not used for ranking, and cannot change any gate reading.**
Question: does the weak T4 memory-vs-listening AUC (spectral reference 0.568 on 14 channels) rise when the same cleaned data are analysed on the full 63-channel
montage, as the midline-coverage hypothesis (no Fz/FCz-region electrode in the 14-channel set) would predict?
Design: spectral view only (70-d / 315-d relative log band-power, RBF-SVM, standardized, balanced), LOSO over the 65 subjects, 100 stratified epochs per training subject, 3 seeds,
held-out uncapped; same epochs (same selection rule) for both feature sets. Both feature sets are computed from the same cleaned 250 Hz data (14-channel subset vs all 63 channels), so
the comparison isolates montage, not sampling rate. Report mean per-subject AUC for each, the paired per-subject difference with a bootstrap 95% CI and a paired Wilcoxon p.
Extra output only: `scripts/ds003838_preprocess.py --spec` writes features to `data/ds003838/epochs_spec/`; the existing epoch files are not touched.

## Result (2026-10-18; `scripts/ds003838_montage_check.py`) - EXPLORATORY, not used for ranking
65 subjects, spectral view, LOSO, 3 seeds, same epochs, both feature sets from the same cleaned 250 Hz data:
- 14-channel set: mean per-subject AUC **0.568** (SD 0.051); this equals the 128 Hz reference of 0.568, so sampling rate is not a factor.
- Full 63-channel montage: **0.597** (SD 0.052).
- Paired difference (63 minus 14): **+0.029**, bootstrap 95% CI +0.022 to +0.037, paired Wilcoxon p = 1.3e-9, improved in 53 of 65 subjects. It exceeds the T4 working minimum detectable difference (0.014).
Reading: the direction agrees with the midline-coverage hypothesis, but the 63-channel set adds many electrodes besides the midline ones (Fz, FCz region), so this does **not** isolate midline coverage; it shows only that the full montage carries more T4 information for the spectral view than the 14-channel set. Even the full montage reaches 0.597, so the contrast stays weak. A midline-only subset (Fz, F1, F2, AFz plus 14 channels) would be the direct test; not run.

## Addendum (2026-10-22): midline-only subset, EXPLORATORY, not used for ranking
Direct test of the midline-coverage hypothesis that the 14 vs 63 channel contrast could not isolate. Spectral view, ds003838 T4 (65 subjects), same epochs: 14 channels 0.5681; 14 channels + Fz, F1, F2, AFz 0.5809 (cleaned 63-channel montage, same ICA front end). Difference +0.0128 (bootstrap 95% CI +0.0079 to +0.0178; 47 of 65 subjects improved; paired Wilcoxon p = 1.6e-05, descriptive only). The full 63-channel montage gave +0.029, so the four midline electrodes recover less than half of the full-montage gain. This is labeled exploratory: no preregistered hypothesis, one dataset, one view, and it is not used to rank models, methods or cells. Script: `scripts/ds003838_midline_check.py`, output `reports/phaseE/midline_check.log`.
