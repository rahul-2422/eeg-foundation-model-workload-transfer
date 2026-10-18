# ds003838 T4: EXPLORATORY 14-channel vs full-montage check (written 2026-10-18, before it is run)

**Exploratory: T4 results have already been seen. This is not pre-registered inference, is not used for ranking, and cannot change any gate reading.**
Question: does the weak T4 memory-vs-listening AUC (spectral reference 0.568 on 14 channels) rise when the same cleaned data are analysed on the full 63-channel
montage, as the midline-coverage hypothesis (no Fz/FCz-region electrode in the 14-channel set) would predict?
Design: spectral view only (70-d / 315-d relative log band-power, RBF-SVM, standardized, balanced), LOSO over the 65 subjects, 100 stratified epochs per training subject, 3 seeds,
held-out uncapped; same epochs (same selection rule) for both feature sets. Both feature sets are computed from the same cleaned 250 Hz data (14-channel subset vs all 63 channels), so
the comparison isolates montage, not sampling rate. Report mean per-subject AUC for each, the paired per-subject difference with a bootstrap 95% CI and a paired Wilcoxon p.
Extra output only: `scripts/ds003838_preprocess.py --spec` writes features to `data/ds003838/epochs_spec/`; the existing epoch files are not touched.
