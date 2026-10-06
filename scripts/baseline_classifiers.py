# PROGRESS.md, Blocker B7, Resulting action 1 (highest priority - "run before touching SCDA again"):
# Wang et al.'s own plain baselines (Table II, COG-BCI within-subject cross-task) on the IDENTICAL
# features/splits this project's SCDA grid uses - LDA, linear SVM, kNN, Naive Bayes, trained on
# pooled source+calibration, predicting the target test set. Reported targets (Table II): LDA
# 74.45, SVM 74.04, kNN 72.91, NB 69.41. This project's own SCDA grid topped out at 66.1%, BELOW
# Wang et al.'s plain LDA - these simple linear classifiers should reach ~70-74% on 20-dim PCA'd
# band-power features if the data/labels/preprocessing/split match theirs.
#
# Interpretation rule (fixed in advance, per B7, so the result isn't read after the fact):
#   - baselines near 69-74%, SCDA stays near 55-66%  -> problem is in the SCDA implementation/
#     objective (B3/B4/B6 deserve a second look)
#   - baselines ALSO land near 55-66%                -> cause is upstream of SCDA (data, labels,
#     preprocessing, or split) - SCDA's math is not the suspect
#   - baselines land well above 74%                  -> suspect leakage in this project's own split
#
# Reports every pairing (no best-of selection), per B7's explicit instruction.
import itertools
import json

from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.svm import LinearSVC

from full_evaluate import (
    MATB_PAIRS, NBACK_PAIRS, OUT_PATH,
    _two_class_view, load_all_features, prepare_loso_splits, prepare_within_subject_splits,
)

WANG_TABLE_II = {"LDA": 74.45, "SVM": 74.04, "kNN": 72.91, "NaiveBayes": 69.41}

CLASSIFIERS = {
    "LDA": lambda: LinearDiscriminantAnalysis(),
    # LinearSVC (liblinear coordinate descent), not SVC(kernel="linear") (libsvm/SMO): the latter
    # scales ~O(n^2)-O(n^3) in sample count and hung for 16+ hours at 100% CPU on a single LOSO
    # fold (~25-30k pooled source samples, 29 folds) before being killed - a real bug, not a slow
    # dataset. LinearSVC solves the identical linear-SVM objective in ~O(n*d), same classifier
    # Wang et al.'s Table II baseline is (a linear SVM), just a tractable solver for this n.
    "SVM": lambda: LinearSVC(dual="auto", max_iter=5000),
    "kNN": lambda: KNeighborsClassifier(n_neighbors=5),
    "NaiveBayes": lambda: GaussianNB(),
}


def eval_baselines(splits):
    """splits: list of (Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test), PCA already applied (identical to
    full_evaluate.py's SCDA splits). Trains each classifier on pooled source+calibration, predicts
    the target test set - matching Wang et al.'s stated protocol for these baselines ("use the
    source task plus the same 20s/class of target calibration")."""
    import numpy as np
    accs_by_clf = {name: [] for name in CLASSIFIERS}
    for Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test in splits:
        X_train = np.vstack([Xs_p, Xcal_p])
        y_train = np.concatenate([y_s, y_cal])
        for name, make_clf in CLASSIFIERS.items():
            clf = make_clf()
            clf.fit(X_train, y_train)
            preds = clf.predict(Xt_p)
            accs_by_clf[name].append((preds == y_test).mean())
    return {name: np.array(v) for name, v in accs_by_clf.items()}


def eval_calibration_only(splits):
    """Fits ONLY on the 20 calibration samples (no source data at all) - isolates whether SCDA's
    above-chance edge over the pooled baselines (which dilute 20 calibration samples into
    thousands of source samples) comes specifically from using calibration-domain class centroids
    directly, the same mechanism SCDA's calibration prototype classifier uses. See
    PROGRESS.md, Blocker B7's 2026-10-06 addendum."""
    import numpy as np
    accs = []
    for Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test in splits:
        clf = NearestCentroid()
        clf.fit(Xcal_p, y_cal)
        preds = clf.predict(Xt_p)
        accs.append((preds == y_test).mean())
    return np.array(accs)


if __name__ == "__main__":
    import numpy as np

    print("Loading and extracting PSD features for all subjects/tasks...")
    data = load_all_features()
    print(f"Loaded {len(data)} subjects.")

    results = []
    for nb_lo, nb_hi in NBACK_PAIRS:
        for mb_lo, mb_hi in MATB_PAIRS:
            nback_pair, matb_pair = f"{nb_lo}v{nb_hi}", f"{mb_lo}-{mb_hi}"
            nback_view = _two_class_view(data, "nback", nb_lo, nb_hi)
            matb_view = _two_class_view(data, "matb", mb_lo, mb_hi)

            for src_view, tgt_view, direction in [
                (nback_view, matb_view, "N->M"), (matb_view, nback_view, "M->N"),
            ]:
                within_splits = prepare_within_subject_splits(src_view, tgt_view)
                loso_splits = prepare_loso_splits(src_view, tgt_view)
                within_by_clf = eval_baselines(within_splits)
                loso_by_clf = eval_baselines(loso_splits)

                for name in CLASSIFIERS:
                    within, loso = within_by_clf[name], loso_by_clf[name]
                    row = {
                        "nback_pair": nback_pair, "matb_pair": matb_pair, "direction": direction,
                        "classifier": name,
                        "within_mean": within.mean(), "within_std": within.std(),
                        "loso_mean": loso.mean(), "loso_std": loso.std(),
                        "wang_table_ii_target": WANG_TABLE_II[name],
                    }
                    results.append(row)
                    print(row)

                # B7 2026-10-06 addendum: calibration-only nearest-centroid, isolates whether
                # SCDA's edge over the pooled baselines above comes from its calibration-centroid
                # mechanism rather than anything upstream.
                within_cal = eval_calibration_only(within_splits)
                loso_cal = eval_calibration_only(loso_splits)
                cal_row = {
                    "nback_pair": nback_pair, "matb_pair": matb_pair, "direction": direction,
                    "classifier": "CalibrationOnlyNearestCentroid",
                    "within_mean": within_cal.mean(), "within_std": within_cal.std(),
                    "loso_mean": loso_cal.mean(), "loso_std": loso_cal.std(),
                    "wang_table_ii_target": None,
                }
                results.append(cal_row)
                print(cal_row)

    out_path = OUT_PATH.replace("full_ablation_results.json", "baseline_classifier_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    print("\n--- Summary by classifier (mean across all 18 pairing/direction combos) ---")
    for name in list(CLASSIFIERS) + ["CalibrationOnlyNearestCentroid"]:
        rows = [r for r in results if r["classifier"] == name]
        within_mean = np.mean([r["within_mean"] for r in rows])
        loso_mean = np.mean([r["loso_mean"] for r in rows])
        if name == "CalibrationOnlyNearestCentroid":
            print(f"{name}: within={within_mean:.3f} loso={loso_mean:.3f} (no Wang et al. target - "
                  f"this project's own diagnostic, see PROGRESS.md, Blocker B7's 2026-10-06 addendum)")
            continue
        print(f"{name}: within={within_mean:.3f} loso={loso_mean:.3f} "
              f"(Wang et al. Table II target: {WANG_TABLE_II[name]:.2f}%)")
