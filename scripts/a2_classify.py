# Phase A2 (execution plan v2 (`PLAN.md`) Section 4, A2): classification harness shared by both cleaning arms.
# Spec from the plan's table: 10-channel subset, FIR band-pass (theta/alpha, run separately),
# per-epoch covariance (pyriemann, oas primary / scm sensitivity), Riemannian MDM, 5-fold CV per
# subject+session, both shuffled-epoch and blocked folds.
import os
import pickle as pkl
import re

import mne
import numpy as np
from pyriemann.classification import MDM
from pyriemann.estimation import Covariances

SUBJECT_RE = re.compile(r"sub-\d+")
SESSION_RE = re.compile(r"ses-S\d+")

CHANNELS = ["F3", "Fz", "F4", "FCz", "C3", "C4", "CPz", "P3", "Pz", "P4"]
BANDS = {"theta": (4, 8), "alpha": (8, 12)}

TASKS = {
    "nback": ["nback_0", "nback_1", "nback_2"],
    "matb": ["matb_easy", "matb_med", "matb_diff"],
}


def load_by_subject_session(arm_dir, labels):
    """{(subject, session): {label: epochs}} for the given condition labels, within one arm's
    output directory (each pickle holds (path, epochs[, bad_channels, excluded]) for Arm 1/2)."""
    out = {}
    for label in labels:
        label_dir = os.path.join(arm_dir, label)
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                contents = pkl.load(f)
            path, epochs = contents[0], contents[1]
            subject = SUBJECT_RE.search(path).group()
            session = SESSION_RE.search(path).group()
            out.setdefault((subject, session), {})[label] = epochs
    return out


def band_filtered_covariances(epochs_by_label, band, channels, estimator="oas"):
    """Concatenate all classes' epochs for one subject+session, band-pass filter (FIR), subset to
    `channels`, compute per-epoch covariance. Returns (covariances, y) with y as integer class
    index (0, 1, 2 in the order of epochs_by_label's keys)."""
    all_cov = []
    all_y = []
    for class_idx, (label, epochs) in enumerate(sorted(epochs_by_label.items())):
        filtered = epochs.copy().pick(channels).filter(
            l_freq=band[0], h_freq=band[1], method="fir", verbose=False,
        )
        data = filtered.get_data()  # (n_epochs, n_channels, n_times)
        cov = Covariances(estimator=estimator).transform(data)
        all_cov.append(cov)
        all_y.extend([class_idx] * len(epochs))
    return np.concatenate(all_cov, axis=0), np.array(all_y)


def shuffled_kfold(y, n_splits=5, seed=42):
    from sklearn.model_selection import StratifiedKFold
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    yield from skf.split(np.zeros_like(y), y)


def blocked_kfold(y, n_splits=5):
    """Per-class contiguous (non-shuffled) blocks, combined across classes per fold index - keeps
    class balance per fold while preserving within-class temporal order in each fold (the point of
    the 'blocked' comparison: no epoch-level shuffling across a class's own recording)."""
    class_indices = {c: np.where(y == c)[0] for c in np.unique(y)}
    class_blocks = {c: np.array_split(idx, n_splits) for c, idx in class_indices.items()}
    for fold in range(n_splits):
        test_idx = np.concatenate([class_blocks[c][fold] for c in class_indices])
        train_idx = np.setdiff1d(np.arange(len(y)), test_idx)
        yield train_idx, test_idx


def run_cv(cov, y, split_fn):
    accs = []
    for train_idx, test_idx in split_fn(y):
        if len(np.unique(y[train_idx])) < 2:
            continue
        clf = MDM(metric="riemann")
        clf.fit(cov[train_idx], y[train_idx])
        pred = clf.predict(cov[test_idx])
        accs.append(float(np.mean(pred == y[test_idx])))
    return accs


def evaluate_arm(arm_dir, estimator="oas"):
    """Returns rows: (task, band, split_type, subject, session, mean_accuracy_over_5_folds)."""
    rows = []
    for task, labels in TASKS.items():
        by_subj_sess = load_by_subject_session(arm_dir, labels)
        for (subject, session), epochs_by_label in by_subj_sess.items():
            if set(epochs_by_label) != set(labels):
                continue  # incomplete - skip rather than guess
            for band_name, band in BANDS.items():
                cov, y = band_filtered_covariances(epochs_by_label, band, CHANNELS, estimator=estimator)
                for split_type, split_fn in [("shuffled", shuffled_kfold), ("blocked", blocked_kfold)]:
                    accs = run_cv(cov, y, split_fn)
                    if accs:
                        rows.append((task, band_name, split_type, subject, session, float(np.mean(accs))))
    return rows
