# A2c Part 3 (reports/phaseA/A2c_controls.md): sanity check of the below-chance cross-session
# cells (Arm 2 n-back, theta and alpha - see a2b_step3_raw.pkl). Verifies label encoding is
# identical across sessions, reports per-subject distribution (reusing A2b's already-computed
# results, not recomputed), and runs a label-permutation null through the identical cross-session
# CV machinery. Reuses Arm 2's existing epochs for the permutation null only.
import os
import pickle as pkl
import sys
import warnings

import mne
import numpy as np
from pyriemann.classification import MDM

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, TASKS
from a2b_harder_splits import band_cov_and_y, load_by_subject_then_session, mdm_acc

ARM2_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "a2_arm2_5s")
N_PERMUTATIONS_PER_SUBJECT = 10


def check_label_encoding(by_subject, labels):
    """Confirm epochs_by_label's keys are the identical literal strings across every
    subject/session (how a2_classify.py/a2b_harder_splits.py's `sorted(...)` ordering is made
    stable) - not just assumed, actually inspected."""
    all_key_sets = set()
    for subject, by_session in by_subject.items():
        for sess, epochs_by_label in by_session.items():
            all_key_sets.add(tuple(sorted(epochs_by_label.keys())))
    return all_key_sets  # should be exactly {tuple(sorted(labels))} if consistent


def cross_session_permutation_null(by_subject, band, labels, rng):
    """Same 3-fold cross-session rotation as a2b_harder_splits.cross_session_for_combo, but with
    TRAINING labels shuffled before fitting (test labels untouched) - this tests whether the CV
    machinery itself is unbiased, independent of any real signal."""
    results = []
    for subject, by_session in by_subject.items():
        sessions = sorted(by_session.keys())
        if len(sessions) != 3 or any(set(by_session[s]) != set(labels) for s in sessions):
            continue
        covs, ys = {}, {}
        for s in sessions:
            covs[s], ys[s] = band_cov_and_y(by_session[s], band, __import__("a2_classify").CHANNELS)
        for rep in range(N_PERMUTATIONS_PER_SUBJECT):
            fold_accs = []
            for test_s in sessions:
                train_s = [s for s in sessions if s != test_s]
                cov_tr = np.concatenate([covs[s] for s in train_s], axis=0)
                y_tr = np.concatenate([ys[s] for s in train_s], axis=0)
                y_tr_perm = rng.permutation(y_tr)
                acc = mdm_acc(cov_tr, y_tr_perm, covs[test_s], ys[test_s])
                if acc is not None:
                    fold_accs.append(acc)
            if fold_accs:
                results.append((subject, rep, float(np.mean(fold_accs))))
    return results


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    rng = np.random.default_rng(42)

    labels = TASKS["nback"]
    by_subject = load_by_subject_then_session(ARM2_DIR, labels)

    key_sets = check_label_encoding(by_subject, labels)
    print("Distinct label-key-sets found across all subject-sessions:", key_sets)

    all_rows = []
    for band_name, band in BANDS.items():
        print(f"Running permutation null for arm2 nback {band_name}...")
        results = cross_session_permutation_null(by_subject, band, labels, rng)
        for subject, rep, acc in results:
            all_rows.append(("arm2", "nback", band_name, subject, rep, acc))
        accs = [r[2] for r in results]
        print(f"  {band_name}: null mean={np.mean(accs)*100:.2f}% (+/-{np.std(accs)*100:.2f}), n={len(accs)}")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "a2c_part3_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump({"label_key_sets": key_sets, "permutation_rows": all_rows}, f)
    print(f"Wrote {len(all_rows)} permutation rows to {out_path}")
