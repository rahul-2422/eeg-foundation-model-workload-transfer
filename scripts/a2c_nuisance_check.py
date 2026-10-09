# A2c Part 4 (optional, reports/phaseA/A2c_controls.md): do per-file nuisance variables predict
# class on their own? Arm 2 only - Arm 1's saved pickles are (path, epochs) with no per-file
# bad-channel or ICA-exclusion metadata saved (see scripts/a2_preprocess_arm1.py), so this can't
# be run for Arm 1 without regenerating preprocessing, which the task rules out. Said plainly
# below rather than substituting a workaround.
import os
import pickle as pkl

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import StratifiedKFold

TASKS = {"nback": ["nback_0", "nback_1", "nback_2"], "matb": ["matb_easy", "matb_med", "matb_diff"]}
ARM2_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "a2_arm2_5s")


def load_nuisance_rows(labels):
    rows = []
    for class_idx, label in enumerate(sorted(labels)):
        label_dir = os.path.join(ARM2_DIR, label)
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                path, epochs, bad_channels, excluded = pkl.load(f)
            rows.append((class_idx, len(epochs), len(bad_channels), len(excluded)))
    return rows


def cv_acc(X, y):
    if np.allclose(X, X[0]):
        return None  # constant feature (e.g. MATB's n_epochs - see A2b Step 1: exactly 59 for
                      # every file) - uninformative by construction, not fittable, not a crash to hide
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    accs = []
    for train_idx, test_idx in skf.split(X, y):
        if np.allclose(X[train_idx], X[train_idx][0]):
            continue  # this fold's training data happens to be constant - skip, don't crash
        clf = LinearDiscriminantAnalysis()
        clf.fit(X[train_idx], y[train_idx])
        accs.append(float(np.mean(clf.predict(X[test_idx]) == y[test_idx])))
    return float(np.mean(accs)) if accs else None


if __name__ == "__main__":
    for task, labels in TASKS.items():
        rows = load_nuisance_rows(labels)
        y = np.array([r[0] for r in rows])
        n_epochs = np.array([[r[1]] for r in rows], dtype=float)
        n_bad_ch = np.array([[r[2]] for r in rows], dtype=float)
        n_excluded = np.array([[r[3]] for r in rows], dtype=float)
        all_three = np.array([[r[1], r[2], r[3]] for r in rows], dtype=float)

        print(f"\n{task} (n={len(rows)} files, chance={1/len(labels)*100:.1f}%)")
        for name, feat in [("n_epochs", n_epochs), ("n_bad_channels", n_bad_ch),
                            ("n_ica_excluded", n_excluded), ("all three", all_three)]:
            acc = cv_acc(feat, y)
            print(f"  {name} alone: {'constant - uninformative by construction' if acc is None else f'{acc*100:.2f}%'}")
