# Phase A closeout pre-check (a): corrected cross-session permutation null.
#
# What was wrong: both scripts/a2c_cross_session_sanity.py (10 reps) and
# scripts/phase_a_closeout_part1.py (50 reps) built their null via `rng.permutation(y_tr)` - an
# UNRESTRICTED permutation of the pooled per-EPOCH label array. This ignores file/recording
# structure entirely: epochs from the same file can land with different permuted labels, which
# does not test the relevant null (recording identity, not epoch content, drives prediction) given
# everything this project has since established (A2b Step 2: shape not scale; A2c Part 2:
# file-identity control; Phase A closeout Part 1: ~100% within-file modal-prediction agreement).
#
# Fix: permute labels at the FILE level. Within each training session, generate one random
# permutation of the 3 class labels and apply it to that session's 3 files as whole blocks - every
# epoch in a file keeps the same (now-permuted) label as every other epoch in that file. This
# preserves the real structure (all epochs of one file share one label) while randomizing which
# file plays which class for training.
#
# Also: switches the headline metric to FILE-level accuracy (one majority-vote decision per
# held-out file, not per epoch - this is also Phase B rule 1's unit of analysis), and adds a
# subject-clustered bootstrap CI (resample subjects with replacement, not epochs or files, since
# subjects are the independent sampling unit here).
#
# Reuses Arm 1/Arm 2's existing epochs - no preprocessing regenerated.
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
N_PERM = 50  # same budget as the original (superseded) run, for a fair restatement
N_BOOTSTRAP = 2000


def file_level_decision(pred, y_true_file):
    """One majority-vote decision for a held-out file's epochs vs. its true label."""
    vals, counts = np.unique(pred, return_counts=True)
    modal_label = vals[np.argmax(counts)]
    return int(modal_label == y_true_file)


def real_file_level_accuracy(by_subject, band, labels):
    """Per-subject file-level accuracy (fraction of that subject's held-out test files correctly
    majority-voted), real (non-permuted) training labels."""
    per_subject_acc = {}
    for subject, by_session in by_subject.items():
        sessions = sorted(by_session.keys())
        if len(sessions) != 3 or any(set(by_session[s]) != set(labels) for s in sessions):
            continue
        covs, ys = {}, {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, CHANNELS)
        file_decisions = []
        for test_s in sessions:
            train_s = [s for s in sessions if s != test_s]
            cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
            y_tr = np.concatenate([ys[s] for s in train_s], axis=0)
            if len(np.unique(y_tr)) < 2:
                continue
            clf = MDM(metric="riemann")
            clf.fit(cov_tr, y_tr)
            pred = clf.predict(covs[test_s])
            for class_idx in range(len(labels)):
                mask = ys[test_s] == class_idx
                if mask.sum() == 0:
                    continue
                file_decisions.append(file_level_decision(pred[mask], class_idx))
        if file_decisions:
            per_subject_acc[subject] = float(np.mean(file_decisions))
    return per_subject_acc


def file_level_permuted_null(by_subject, band, labels, n_perm, rng):
    """N_PERM repetitions, each permuting labels at the FILE level (per training session, a
    random bijection of the 3 class labels applied to that session's 3 files as whole blocks),
    then computing each subject's file-level accuracy and the 29-subject mean - one null mean per
    repetition, matching the real metric's construction exactly."""
    usable = {
        s: by_session for s, by_session in by_subject.items()
        if len(by_session) == 3 and all(set(by_session[sess]) == set(labels) for sess in by_session)
    }
    covs_ys = {}
    for subject, by_session in usable.items():
        sessions = sorted(by_session.keys())
        covs, ys = {}, {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, CHANNELS)
        covs_ys[subject] = (sessions, covs, ys)

    n_classes = len(labels)
    rep_means = []
    for rep in range(n_perm):
        subject_accs = []
        for subject, (sessions, covs, ys) in covs_ys.items():
            file_decisions = []
            for test_s in sessions:
                train_s = [s for s in sessions if s != test_s]
                # file-level permutation: one random label bijection per training session,
                # applied to that session's whole epoch-blocks (not per epoch)
                y_tr_parts = []
                for s in train_s:
                    perm_map = rng.permutation(n_classes)
                    y_tr_parts.append(perm_map[ys[s]])
                y_tr = np.concatenate(y_tr_parts, axis=0)
                cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
                if len(np.unique(y_tr)) < 2:
                    continue
                clf = MDM(metric="riemann")
                clf.fit(cov_tr, y_tr)
                pred = clf.predict(covs[test_s])
                for class_idx in range(n_classes):
                    mask = ys[test_s] == class_idx
                    if mask.sum() == 0:
                        continue
                    file_decisions.append(file_level_decision(pred[mask], class_idx))
            if file_decisions:
                subject_accs.append(float(np.mean(file_decisions)))
        rep_means.append(float(np.mean(subject_accs)))
    return rep_means


def subject_clustered_bootstrap_ci(per_subject_acc_dict, n_bootstrap, rng):
    """Resample SUBJECTS with replacement (the independent sampling unit) - not epochs, not
    files. Returns (mean, lo95, hi95)."""
    values = np.array(list(per_subject_acc_dict.values()))
    n = len(values)
    boot_means = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        sample = rng.choice(values, size=n, replace=True)
        boot_means[i] = sample.mean()
    return float(values.mean()), float(np.percentile(boot_means, 2.5)), float(np.percentile(boot_means, 97.5))


def run_one_combo(arm_name, arm_dir, task, labels):
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(arm_dir, labels)
    rng = np.random.default_rng(hash((arm_name, task, "filelevel")) % (2**32))

    results = {}
    for band_name, band in BANDS.items():
        per_subject_acc = real_file_level_accuracy(by_subject, band, labels)
        real_mean, ci_lo, ci_hi = subject_clustered_bootstrap_ci(per_subject_acc, N_BOOTSTRAP, rng)
        null_rep_means = file_level_permuted_null(by_subject, band, labels, N_PERM, rng)
        null_mean = float(np.mean(null_rep_means))
        null_sd = float(np.std(null_rep_means))
        z = (real_mean - null_mean) / null_sd if null_sd > 0 else float("nan")
        percentile = float(np.mean(np.array(null_rep_means) <= real_mean) * 100)
        results[band_name] = {
            "per_subject_acc": per_subject_acc,
            "real_mean": real_mean,
            "bootstrap_ci_95": (ci_lo, ci_hi),
            "null_rep_means": null_rep_means,
            "null_mean": null_mean,
            "null_sd": null_sd,
            "z": z,
            "percentile": percentile,
        }
    return arm_name, task, results


if __name__ == "__main__":
    combos = []
    for arm_name, arm_dir_rel in ARMS.items():
        arm_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir_rel)
        for task, labels in TASKS.items():
            combos.append((arm_name, arm_dir, task, labels))

    print(f"Running {len(combos)} combos, 2 at a time (memory-bound, file-level null, N_PERM={N_PERM})...")
    all_results = {}
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_combo, *combo): combo for combo in combos}
        for future in as_completed(futures):
            combo = futures[future]
            arm_name, task, results = future.result()
            all_results[(arm_name, task)] = results
            for band_name, r in results.items():
                print(f"done: {arm_name} {task} {band_name}: real={r['real_mean']*100:.2f}% "
                      f"[{r['bootstrap_ci_95'][0]*100:.2f}, {r['bootstrap_ci_95'][1]*100:.2f}] "
                      f"null={r['null_mean']*100:.2f}%(+/-{r['null_sd']*100:.2f}) z={r['z']:.2f}")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "precheck_a_file_level_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_results, f)
    print(f"Wrote results to {out_path}")
