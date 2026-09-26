# Pilot evaluation: runs the Wang et al. SCDA protocol (within-subject cross-task, and
# LOSO cross-subject+cross-task) on the 5-subject pilot preprocessed by pilot_preprocess.py.
# Purpose is pipeline validation, NOT a real result: task pairings (0-vs-2-back,
# MATBeasy-vs-MATBdiff) are unconfirmed placeholders (PROGRESS.md, Blocker B2's addendum), and
# beta/delta use scda_model's arbitrary defaults, not the grid-searched values B3 calls for.
# All sessions are pooled per subject per task - Wang et al. don't specify session handling for
# CogBCI (their in-house dataset has no multi-session structure to compare against).
import os
import pickle as pkl
import re

import numpy as np

from psd_features import extract_psd_features, fit_pca
from scda_model import fit_projection, predict

PILOT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "pilot_5subj")
SUBJECT_RE = re.compile(r"sub-\d+")


def load_pilot_features():
    """Returns {subject: {task: {class: (n_epochs, feat_dim) PSD feature array}}}."""
    files = {
        ("nback", 0): "nback_low_epochs_2s.pkl",
        ("nback", 1): "nback_high_epochs_2s.pkl",
        ("matb", 0): "matb_low_epochs_2s.pkl",
        ("matb", 1): "matb_high_epochs_2s.pkl",
    }
    data = {}
    for (task, cls), fname in files.items():
        with open(os.path.join(PILOT_DIR, fname), "rb") as f:
            for path, epochs in pkl.load(f):
                subject = SUBJECT_RE.search(path).group()
                arr = epochs.get_data()
                feats = extract_psd_features(arr, sfreq=epochs.info["sfreq"])
                data.setdefault(subject, {}).setdefault(task, {}).setdefault(cls, []).append(feats)

    for subject in data:
        for task in data[subject]:
            for cls in data[subject][task]:
                data[subject][task][cls] = np.vstack(data[subject][task][cls])
    return data


def _sample_calibration(target_feats, n_per_class=10):
    """40s of calibration = 20 x 2s epochs = 10 per class, per Wang et al."""
    cal_X, cal_y, rest_X, rest_y = [], [], [], []
    for cls, feats in target_feats.items():
        n_cal = min(n_per_class, len(feats))
        cal_X.append(feats[:n_cal])
        cal_y.append(np.full(n_cal, cls))
        rest_X.append(feats[n_cal:])
        rest_y.append(np.full(len(feats) - n_cal, cls))
    return (np.vstack(cal_X), np.concatenate(cal_y), np.vstack(rest_X), np.concatenate(rest_y))


def _run_scda(X_s, y_s, X_cal, y_cal, X_test, y_test, k=20, beta=1.0, delta=0.1):
    pca = fit_pca(np.vstack([X_s, X_cal]), n_components=min(k, X_s.shape[1]))
    Xs_p, Xcal_p, Xt_p = pca.transform(X_s), pca.transform(X_cal), pca.transform(X_test)

    X_train = np.vstack([Xs_p, Xcal_p])
    P = fit_projection(X_train, y_s, y_cal, beta=beta, delta=delta, k=min(k, Xs_p.shape[1]))
    preds = predict(P, Xs_p, y_s, Xcal_p, y_cal, Xt_p, classes=np.unique(np.concatenate([y_s, y_cal])))
    return (preds == y_test).mean()


def within_subject_cross_task(data, source_task, target_task):
    accs = []
    for subject, tasks in data.items():
        if source_task not in tasks or target_task not in tasks:
            continue
        X_s = np.vstack([tasks[source_task][0], tasks[source_task][1]])
        y_s = np.concatenate([np.zeros(len(tasks[source_task][0])), np.ones(len(tasks[source_task][1]))])
        X_cal, y_cal, X_test, y_test = _sample_calibration(tasks[target_task])
        accs.append(_run_scda(X_s, y_s, X_cal, y_cal, X_test, y_test))
    return np.array(accs)


def loso_cross_subject_cross_task(data, source_task, target_task):
    subjects = [s for s in data if source_task in data[s] and target_task in data[s]]
    accs = []
    for held_out in subjects:
        others = [s for s in subjects if s != held_out]
        X_s = np.vstack([data[s][source_task][c] for s in others for c in (0, 1)])
        y_s = np.concatenate([np.full(len(data[s][source_task][c]), c) for s in others for c in (0, 1)])
        X_cal, y_cal, X_test, y_test = _sample_calibration(data[held_out][target_task])
        accs.append(_run_scda(X_s, y_s, X_cal, y_cal, X_test, y_test))
    return np.array(accs)


if __name__ == "__main__":
    data = load_pilot_features()
    print(f"Loaded {len(data)} pilot subjects: {sorted(data.keys())}")

    for src, tgt, label in [("nback", "matb", "N->M"), ("matb", "nback", "M->N")]:
        within = within_subject_cross_task(data, src, tgt)
        loso = loso_cross_subject_cross_task(data, src, tgt)
        print(f"{label}: within-subject-cross-task acc = {within.mean():.3f} +/- {within.std():.3f} "
              f"(n={len(within)}); LOSO cross-subject+cross-task acc = {loso.mean():.3f} "
              f"+/- {loso.std():.3f} (n={len(loso)})")
    print("Reference (Wang et al., full 29-subject COG-BCI): "
          "within-subject-cross-task 96.61%+/-4.35%, LOSO cross-subject+cross-task 90.98%+/-9.36%")
