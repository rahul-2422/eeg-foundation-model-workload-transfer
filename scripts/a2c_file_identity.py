# A2c Part 2 (reports/phaseA/A2c_controls.md): file-identity control. For each subject with all
# 3 sessions x 3 classes complete (9 files), classify ALL C(9,2)=36 file pairs (binary MDM,
# shuffled 5-fold CV), categorized into (a) same session/different class, (b) same class/
# different session, (c) different class/different session. Reuses Arm 1/Arm 2's existing epochs
# and a2b_harder_splits.py's subject-level loader - no preprocessing regenerated.
import itertools
import os
import pickle as pkl
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from pyriemann.classification import MDM
from pyriemann.estimation import Covariances
from sklearn.model_selection import StratifiedKFold

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, CHANNELS, TASKS
from a2b_harder_splits import load_by_subject_then_session

ARMS = {"arm1": "a2_arm1_5s", "arm2": "a2_arm2_5s"}
SESSIONS = ["ses-S1", "ses-S2", "ses-S3"]


def file_cov(epochs, band, channels):
    filtered = epochs.copy().pick(channels).filter(l_freq=band[0], h_freq=band[1], method="fir", verbose=False)
    return Covariances(estimator="oas").transform(filtered.get_data())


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


def categorize(file_a, file_b):
    (sess_a, label_a), (sess_b, label_b) = file_a, file_b
    if sess_a == sess_b:
        return "a_same_session_diff_class"
    if label_a == label_b:
        return "b_same_class_diff_session"
    return "c_diff_class_diff_session"


def run_one_combo(arm_name, arm_dir, task, labels, band_name, band, covs_for_subject):
    """covs_for_subject precomputed outside (band-independent filtering happens here per band -
    see run_one_combo_band_loop, which calls this per band after loading epochs once)."""
    rows = []
    for subject, file_covs in covs_for_subject.items():
        file_keys = list(file_covs.keys())
        for (fa, fb) in itertools.combinations(file_keys, 2):
            category = categorize(fa, fb)
            acc = pairwise_acc(file_covs[fa], file_covs[fb])
            if acc is not None:
                rows.append((arm_name, task, band_name, category, subject, fa, fb, acc))
    return rows


def run_one_combo_band_loop(arm_name, arm_dir, task, labels):
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(arm_dir, labels)
    usable = {
        s: by_session for s, by_session in by_subject.items()
        if len(by_session) == 3 and all(set(by_session[sess]) == set(labels) for sess in by_session)
    }

    all_rows = []
    for band_name, band in BANDS.items():
        covs_for_subject = {}
        for subject, by_session in usable.items():
            file_covs = {}
            for sess in SESSIONS:
                for label in labels:
                    file_covs[(sess, label)] = file_cov(by_session[sess][label], band, CHANNELS)
            covs_for_subject[subject] = file_covs
        rows = run_one_combo(arm_name, arm_dir, task, labels, band_name, band, covs_for_subject)
        all_rows.extend(rows)
    return all_rows


if __name__ == "__main__":
    combos = []
    for arm_name, arm_dir_rel in ARMS.items():
        arm_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir_rel)
        for task, labels in TASKS.items():
            combos.append((arm_name, arm_dir, task, labels))

    print(f"Running {len(combos)} combos, 2 at a time (memory-bound, same as A2b)...")
    all_rows = []
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_combo_band_loop, *combo): combo for combo in combos}
        for future in as_completed(futures):
            combo = futures[future]
            rows = future.result()
            all_rows.extend(rows)
            print(f"done: {combo[0]} {combo[2]} ({len(rows)} rows)")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "a2c_part2_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_rows, f)
    print(f"Wrote {len(all_rows)} rows to {out_path}")
