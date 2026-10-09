# A2b Step 3 (reports/phaseA/A2b_diagnostics.md): splits that break recording identity -
# within-subject cross-session (train 2 sessions, test 1, rotate) and leave-one-subject-out.
# Reuses Arm 1/Arm 2 epochs, the original (non-ablated) covariance+MDM pipeline - no preprocessing
# regenerated, no tuning. Parallelized across the 8 (arm, task, band) combinations.
import os
import pickle as pkl
import re
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from pyriemann.classification import MDM
from pyriemann.estimation import Covariances

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, CHANNELS, TASKS

SUBJECT_RE = re.compile(r"sub-\d+")
SESSION_RE = re.compile(r"ses-S\d+")
ARMS = {"arm1": "a2_arm1_5s", "arm2": "a2_arm2_5s"}


def load_by_subject_then_session(arm_dir, labels):
    """{subject: {session: {label: covariances-ready epochs}}} - one level deeper than
    a2_classify.load_by_subject_session, needed since cross-session/LOSO must keep sessions
    addressable individually per subject."""
    out = {}
    for label in labels:
        label_dir = os.path.join(arm_dir, label)
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                contents = pkl.load(f)
            path, epochs = contents[0], contents[1]
            subject = SUBJECT_RE.search(path).group()
            session = SESSION_RE.search(path).group()
            out.setdefault(subject, {}).setdefault(session, {})[label] = epochs
    return out


def band_cov_and_y(epochs_by_label, band, channels):
    all_cov, all_y = [], []
    for class_idx, (label, epochs) in enumerate(sorted(epochs_by_label.items())):
        filtered = epochs.copy().pick(channels).filter(
            l_freq=band[0], h_freq=band[1], method="fir", verbose=False,
        )
        cov = Covariances(estimator="oas").transform(filtered.get_data())
        all_cov.append(cov)
        all_y.extend([class_idx] * len(epochs))
    return np.concatenate(all_cov, axis=0), np.array(all_y)


def mdm_acc(cov_tr, y_tr, cov_te, y_te):
    if len(np.unique(y_tr)) < 2:
        return None
    clf = MDM(metric="riemann")
    clf.fit(cov_tr, y_tr)
    return float(np.mean(clf.predict(cov_te) == y_te))


def cross_session_for_combo(by_subject, band, labels):
    """3-fold rotation per subject: train on 2 sessions pooled, test on the 3rd. Only subjects
    with all 3 sessions complete for all classes are usable."""
    results = []
    for subject, by_session in by_subject.items():
        sessions = sorted(by_session.keys())
        if len(sessions) != 3:
            continue
        if any(set(by_session[s]) != set(labels) for s in sessions):
            continue
        covs = {}
        ys = {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, CHANNELS)
        fold_accs = []
        for test_s in sessions:
            train_s = [s for s in sessions if s != test_s]
            cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
            y_tr = np.concatenate([ys[s] for s in train_s], axis=0)
            acc = mdm_acc(cov_tr, y_tr, covs[test_s], ys[test_s])
            if acc is not None:
                fold_accs.append(acc)
        if fold_accs:
            results.append((subject, float(np.mean(fold_accs))))
    return results


def loso_for_combo(by_subject, band, labels):
    """Leave-one-subject-out: train on all other subjects' pooled (all-session) epochs, test on
    the held-out subject's pooled epochs."""
    usable_subjects = [
        s for s, by_session in by_subject.items()
        if all(set(by_session[sess]) == set(labels) for sess in by_session) and len(by_session) == 3
    ]
    subject_covs = {}
    subject_ys = {}
    for s in usable_subjects:
        covs, ys = [], []
        for sess in sorted(by_subject[s].keys()):
            c, y = band_cov_and_y(by_subject[s][sess], band, CHANNELS)
            covs.append(c)
            ys.append(y)
        subject_covs[s] = np.concatenate(covs, axis=0)
        subject_ys[s] = np.concatenate(ys, axis=0)

    results = []
    for held_out in usable_subjects:
        train_subjects = [s for s in usable_subjects if s != held_out]
        cov_tr = np.concatenate([subject_covs[s] for s in train_subjects], axis=0)
        y_tr = np.concatenate([subject_ys[s] for s in train_subjects], axis=0)
        acc = mdm_acc(cov_tr, y_tr, subject_covs[held_out], subject_ys[held_out])
        if acc is not None:
            results.append((held_out, acc))
    return results


def run_one_combo(arm_name, arm_dir, task, labels):
    """One (arm, task): loads the epoch set ONCE and loops both bands internally - see
    a2b_feature_ablation.py's run_one_combo docstring for why (measured ~10GB peak RSS per load;
    memory-bound, not CPU-bound)."""
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(arm_dir, labels)

    rows = []
    for band_name, band in BANDS.items():
        cross_session = cross_session_for_combo(by_subject, band, labels)
        loso = loso_for_combo(by_subject, band, labels)
        for subject, acc in cross_session:
            rows.append((arm_name, task, band_name, "cross_session", subject, acc))
        for subject, acc in loso:
            rows.append((arm_name, task, band_name, "loso", subject, acc))
    return rows


if __name__ == "__main__":
    combos = []
    for arm_name, arm_dir_rel in ARMS.items():
        arm_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir_rel)
        for task, labels in TASKS.items():
            combos.append((arm_name, arm_dir, task, labels))

    # Memory-bound (not CPU-bound) - see a2b_feature_ablation.py's identical note. 2 concurrent
    # workers is the safe ceiling given ~10GB peak RSS per (arm, task) load and ~27GB available.
    print(f"Running {len(combos)} combos, 2 at a time (memory-bound)...")
    all_rows = []
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_combo, *combo): combo for combo in combos}
        for future in as_completed(futures):
            combo = futures[future]
            rows = future.result()
            all_rows.extend(rows)
            print(f"done: {combo[0]} {combo[2]} ({len(rows)} rows)")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "a2b_step3_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_rows, f)
    print(f"Wrote {len(all_rows)} rows to {out_path}")
