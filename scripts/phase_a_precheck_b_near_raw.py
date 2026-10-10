# Phase A closeout pre-check (b): near-raw pipeline check on 5-10 subjects.
#
# Question: does the file-identity fingerprint (A2c Part 2) survive with essentially NO cleaning
# at all - no FASTER (bad-channel/bad-epoch rejection, ICA), no Hinss-matched ICA+ICLabel? If the
# same near-total same-class-different-session separability shows up even here, that's evidence
# the fingerprint isn't introduced or amplified by either cleaning pipeline - it's present in (or
# close to) the raw signal itself. Processes one file at a time (load, filter, epoch, extract
# array, discard raw) to keep memory light enough to run alongside other Phase A closeout work.
#
# Pipeline, exactly as specified: load -> select 10 channels -> band-pass filter -> 5s epochs.
# No Cz/ECG1 handling needed (none of the 10 channels is Cz), no notch filter (the narrow
# theta/alpha band-pass already excludes 50 Hz line noise as out-of-band), no FASTER, no ICA.
import itertools
import os
import pickle as pkl
import sys
import warnings

import mne
import numpy as np
from pyriemann.classification import MDM
from pyriemann.estimation import Covariances
from sklearn.model_selection import StratifiedKFold

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, CHANNELS, TASKS
from cogbci_preprocessing import get_task_filepaths

N_SUBJECTS = 10  # Interpretation, within the task's specified 5-10 range
SESSIONS = ["ses-S1", "ses-S2", "ses-S3"]
TASK_STEMS = {
    "nback_0": "zeroBACK", "nback_1": "oneBACK", "nback_2": "twoBACK",
    "matb_easy": "MATBeasy", "matb_med": "MATBmed", "matb_diff": "MATBdiff",
}


def near_raw_covariances(path, band, channels):
    raw = mne.io.read_raw_eeglab(path, preload=True, verbose=False)
    raw.pick(channels)
    raw.filter(l_freq=band[0], h_freq=band[1], method="fir", verbose=False)
    epochs = mne.make_fixed_length_epochs(raw, duration=5.0, preload=True, overlap=0.0, verbose=False)
    return Covariances(estimator="oas").transform(epochs.get_data())


def categorize(file_a, file_b):
    (sess_a, label_a), (sess_b, label_b) = file_a, file_b
    if sess_a == sess_b:
        return "a_same_session_diff_class"
    if label_a == label_b:
        return "b_same_class_diff_session"
    return "c_diff_class_diff_session"


def pairwise_acc(cov_x, cov_y):
    X = np.concatenate([cov_x, cov_y], axis=0)
    y = np.array([0] * len(cov_x) + [1] * len(cov_y))
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    accs = []
    for train_idx, test_idx in skf.split(np.zeros_like(y), y):
        if len(np.unique(y[train_idx])) < 2:
            continue
        clf = MDM(metric="riemann")
        clf.fit(X[train_idx], y[train_idx])
        accs.append(float(np.mean(clf.predict(X[test_idx]) == y[test_idx])))
    return float(np.mean(accs)) if accs else None


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")

    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    # first N_SUBJECTS subjects with a complete set across all 3 sessions x 6 conditions
    all_zero_back = get_task_filepaths(root, "zeroBACK")
    subjects = sorted({p.split("/raw/")[-1].split("/")[0] for p in all_zero_back})[:N_SUBJECTS]
    print(f"Using subjects: {subjects}")

    rows = []
    for task, labels in TASKS.items():
        for band_name, band in BANDS.items():
            print(f"Processing {task} {band_name}...")
            # file_covs[subject][(session, label)] = covariances
            file_covs = {s: {} for s in subjects}
            for label in labels:
                stem = TASK_STEMS[label]
                paths = get_task_filepaths(root, stem)
                for p in paths:
                    subject = p.split("/raw/")[-1].split("/")[0]
                    if subject not in file_covs:
                        continue
                    session = next(s for s in SESSIONS if f"/{s}/" in p)
                    file_covs[subject][(session, label)] = near_raw_covariances(p, band, CHANNELS)

            for subject in subjects:
                keys = list(file_covs[subject].keys())
                if len(keys) != 9:  # 3 sessions x 3 classes
                    print(f"  skipping {subject}: incomplete ({len(keys)}/9 files)")
                    continue
                for fa, fb in itertools.combinations(keys, 2):
                    category = categorize(fa, fb)
                    acc = pairwise_acc(file_covs[subject][fa], file_covs[subject][fb])
                    if acc is not None:
                        rows.append((task, band_name, category, subject, fa, fb, acc))
            print(f"  done: {task} {band_name}, {len(rows)} cumulative rows")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "precheck_b_near_raw_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(rows, f)
    print(f"Wrote {len(rows)} rows to {out_path}")
