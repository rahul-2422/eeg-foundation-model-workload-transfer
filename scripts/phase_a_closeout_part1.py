# Phase A closeout, Part 1: per-file assignment check + file-level permutation comparison.
# Reuses Arm 1/Arm 2's existing epochs - no preprocessing regenerated. Covers all 8
# (arm, task, band) cross-session cells, not just the previously-flagged Arm2/n-back ones, for
# completeness at Phase A closeout.
#
# (a) Per-file modal-prediction fraction: in the cross-session test fold, each test "file" is one
#     held-out session's one class (a separate recording). For each such file, what fraction of
#     its epochs get the SAME predicted label (whether or not that's the correct one)? A high
#     fraction means the classifier treats the file as a near-uniform block - consistent with a
#     recording-level fingerprint - rather than epoch-content-driven.
# (b) File-level permutation comparison: instead of comparing the real 29-subject mean against
#     the pooled per-permutation-run SD (what A2c Part 3 did), build the actual sampling
#     distribution of the mean under the null - N_PERM independent full repetitions of the
#     29-subject cross-session experiment with permuted training labels, each giving ONE
#     29-subject-mean data point, then see where the real mean falls in that distribution.
import os
import pickle as pkl
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from pyriemann.classification import MDM

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, CHANNELS, TASKS
from a2b_harder_splits import band_cov_and_y, load_by_subject_then_session

ARMS = {"arm1": "a2_arm1_5s", "arm2": "a2_arm2_5s"}
N_PERM = 50  # Interpretation - calibrated directly (see PROGRESS.md) to finish in ~30 min total
             # with 2-way parallelism across the 4 (arm, task) combos; gives n=50 draws for the
             # null-of-the-mean distribution, enough to place the real mean's percentile.


def real_cross_session_with_predictions(by_subject, band, labels):
    """One non-permuted pass per subject, capturing per-epoch (file_id, true, pred) - the
    per-file modal-fraction needs this; a2b's original cross_session_for_combo only kept
    fold-level mean accuracy, not per-epoch predictions."""
    per_subject_acc = []
    per_file_rows = []  # (subject, held_out_session, label, n_epochs, modal_fraction)
    for subject, by_session in by_subject.items():
        sessions = sorted(by_session.keys())
        if len(sessions) != 3 or any(set(by_session[s]) != set(labels) for s in sessions):
            continue
        covs, ys = {}, {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, CHANNELS)
        fold_accs = []
        for test_s in sessions:
            train_s = [s for s in sessions if s != test_s]
            cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
            y_tr = np.concatenate([ys[s] for s in train_s], axis=0)
            if len(np.unique(y_tr)) < 2:
                continue
            clf = MDM(metric="riemann")
            clf.fit(cov_tr, y_tr)
            pred = clf.predict(covs[test_s])
            fold_accs.append(float(np.mean(pred == ys[test_s])))
            # break test predictions down by file (class) within this held-out session
            for class_idx, label in enumerate(sorted(labels)):
                mask = ys[test_s] == class_idx
                if mask.sum() == 0:
                    continue
                file_preds = pred[mask]
                vals, counts = np.unique(file_preds, return_counts=True)
                modal_fraction = float(counts.max() / len(file_preds))
                per_file_rows.append((subject, test_s, label, int(len(file_preds)), modal_fraction))
        if fold_accs:
            per_subject_acc.append((subject, float(np.mean(fold_accs))))
    return per_subject_acc, per_file_rows


def permutation_means(by_subject, band, labels, n_perm, rng):
    """N_PERM independent full repetitions of the 29-subject cross-session experiment with
    permuted training labels - returns a list of N_PERM 29-subject-mean values (the actual
    sampling distribution of the mean under the null), not pooled individual-subject points."""
    usable = {
        s: by_session for s, by_session in by_subject.items()
        if len(by_session) == 3 and all(set(by_session[sess]) == set(labels) for sess in by_session)
    }
    # precompute covariances once, reused across all permutation reps
    covs_ys = {}
    for subject, by_session in usable.items():
        sessions = sorted(by_session.keys())
        covs, ys = {}, {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, CHANNELS)
        covs_ys[subject] = (sessions, covs, ys)

    rep_means = []
    for rep in range(n_perm):
        subject_accs = []
        for subject, (sessions, covs, ys) in covs_ys.items():
            fold_accs = []
            for test_s in sessions:
                train_s = [s for s in sessions if s != test_s]
                cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
                y_tr = np.concatenate([ys[s] for s in train_s], axis=0)
                y_tr_perm = rng.permutation(y_tr)
                if len(np.unique(y_tr_perm)) < 2:
                    continue
                clf = MDM(metric="riemann")
                clf.fit(cov_tr, y_tr_perm)
                pred = clf.predict(covs[test_s])
                fold_accs.append(float(np.mean(pred == ys[test_s])))
            if fold_accs:
                subject_accs.append(float(np.mean(fold_accs)))
        rep_means.append(float(np.mean(subject_accs)))
    return rep_means


def run_one_combo(arm_name, arm_dir, task, labels):
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(arm_dir, labels)
    rng = np.random.default_rng(hash((arm_name, task)) % (2**32))

    results = {}
    for band_name, band in BANDS.items():
        per_subject_acc, per_file_rows = real_cross_session_with_predictions(by_subject, band, labels)
        rep_means = permutation_means(by_subject, band, labels, N_PERM, rng)
        results[band_name] = {
            "per_subject_acc": per_subject_acc,
            "per_file_rows": per_file_rows,
            "permutation_rep_means": rep_means,
        }
    return arm_name, task, results


if __name__ == "__main__":
    combos = []
    for arm_name, arm_dir_rel in ARMS.items():
        arm_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir_rel)
        for task, labels in TASKS.items():
            combos.append((arm_name, arm_dir, task, labels))

    print(f"Running {len(combos)} combos, 2 at a time (memory-bound, N_PERM={N_PERM})...")
    all_results = {}
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_combo, *combo): combo for combo in combos}
        for future in as_completed(futures):
            combo = futures[future]
            arm_name, task, results = future.result()
            all_results[(arm_name, task)] = results
            print(f"done: {arm_name} {task}")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "phase_a_closeout_part1_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_results, f)
    print(f"Wrote results to {out_path}")
