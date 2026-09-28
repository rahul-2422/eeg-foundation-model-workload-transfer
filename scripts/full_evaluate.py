# Full ablation grid for the Wang et al. (SCDA) reproduction: 3 n-back pairings x 3 MATB pairings
# (PROGRESS.md, Blocker B2's addendum - which 2 of 3 real levels per task Wang et al. meant) x a
# beta/delta grid (B3 - no stated values in the source paper), both cross-task directions. Reports
# every combination's accuracy against Wang et al.'s 96.61%/90.98% and highlights the closest
# match, transparently labeled as grid/ablation-resolved rather than author-confirmed, per both
# open questions' resulting actions.
#
# PCA is fit once per (pairing, direction, subject-split) and reused across the whole beta/delta
# sweep, since PCA doesn't depend on either - refitting it inside the grid loop (an earlier version
# of this script did) wasted ~25x the PCA cost for no reason.
import itertools
import json
import os
import pickle as pkl
import re

import numpy as np

from psd_features import extract_psd_features, fit_pca
from scda_model import fit_projection, predict

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_wang")
SUBJECT_RE = re.compile(r"sub-\d+")

NBACK_LEVELS = [0, 1, 2]
MATB_LEVELS = ["easy", "med", "diff"]
NBACK_PAIRS = list(itertools.combinations(NBACK_LEVELS, 2))
MATB_PAIRS = list(itertools.combinations(MATB_LEVELS, 2))
BETA_GRID = [0.001, 0.01, 0.1, 1, 10]
DELTA_GRID = [0.001, 0.01, 0.1, 1, 10]
K = 20

WANG_REFERENCE = {"within": (96.61, 4.35), "loso": (90.98, 9.36)}


def load_all_features():
    """{subject: {'nback': {0/1/2: feats}, 'matb': {'easy'/'med'/'diff': feats}}}, pooling each
    subject's 3 sessions together per task/level (each is stored as its own checkpoint file under
    full_wang/<label>/ - see full_preprocess_wang.py)."""
    labels = {
        ("nback", 0): "nback_0", ("nback", 1): "nback_1", ("nback", 2): "nback_2",
        ("matb", "easy"): "matb_easy", ("matb", "med"): "matb_med", ("matb", "diff"): "matb_diff",
    }
    raw = {}  # {subject: {task: {level: [feats_per_session, ...]}}}
    for (task, level), label in labels.items():
        label_dir = os.path.join(DATA_DIR, label)
        for fname in os.listdir(label_dir):
            with open(os.path.join(label_dir, fname), "rb") as f:
                path, epochs = pkl.load(f)
            subject = SUBJECT_RE.search(path).group()
            feats = extract_psd_features(epochs.get_data(), sfreq=epochs.info["sfreq"])
            raw.setdefault(subject, {}).setdefault(task, {}).setdefault(level, []).append(feats)

    return {
        subject: {
            task: {level: np.vstack(sessions) for level, sessions in levels.items()}
            for task, levels in tasks.items()
        }
        for subject, tasks in raw.items()
    }


def _two_class_view(data, task, lo_level, hi_level):
    return {
        s: {0: data[s][task][lo_level], 1: data[s][task][hi_level]}
        for s in data
        if task in data[s] and lo_level in data[s][task] and hi_level in data[s][task]
    }


def _sample_calibration(target_feats, n_per_class=10):
    cal_X, cal_y, rest_X, rest_y = [], [], [], []
    for cls, feats in target_feats.items():
        n_cal = min(n_per_class, len(feats))
        cal_X.append(feats[:n_cal])
        cal_y.append(np.full(n_cal, cls))
        rest_X.append(feats[n_cal:])
        rest_y.append(np.full(len(feats) - n_cal, cls))
    return (np.vstack(cal_X), np.concatenate(cal_y), np.vstack(rest_X), np.concatenate(rest_y))


def _prepare_split(X_s, y_s, X_cal, y_cal, X_test, y_test, k=K):
    """PCA-fit-once (on source+calibration only, per Wang et al.'s no-leakage protocol) and
    transform all three sets - the beta/delta-independent part of SCDA, cached for reuse."""
    pca = fit_pca(np.vstack([X_s, X_cal]), n_components=min(k, X_s.shape[1]))
    return pca.transform(X_s), y_s, pca.transform(X_cal), y_cal, pca.transform(X_test), y_test


def _eval_prepared(splits, beta, delta, k=K):
    """splits: list of (Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test) tuples, PCA already applied."""
    accs = []
    for Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test in splits:
        X_train = np.vstack([Xs_p, Xcal_p])
        P = fit_projection(X_train, y_s, y_cal, beta=beta, delta=delta, k=min(k, Xs_p.shape[1]))
        preds = predict(P, Xs_p, y_s, Xcal_p, y_cal, Xt_p, classes=np.unique(np.concatenate([y_s, y_cal])))
        accs.append((preds == y_test).mean())
    return np.array(accs)


def prepare_within_subject_splits(source_view, target_view):
    splits = []
    for subject in source_view:
        if subject not in target_view:
            continue
        X_s = np.vstack([source_view[subject][0], source_view[subject][1]])
        y_s = np.concatenate([np.zeros(len(source_view[subject][0])), np.ones(len(source_view[subject][1]))])
        X_cal, y_cal, X_test, y_test = _sample_calibration(target_view[subject])
        splits.append(_prepare_split(X_s, y_s, X_cal, y_cal, X_test, y_test))
    return splits


def prepare_loso_splits(source_view, target_view):
    subjects = [s for s in source_view if s in target_view]
    splits = []
    for held_out in subjects:
        others = [s for s in subjects if s != held_out]
        X_s = np.vstack([source_view[s][c] for s in others for c in (0, 1)])
        y_s = np.concatenate([np.full(len(source_view[s][c]), c) for s in others for c in (0, 1)])
        X_cal, y_cal, X_test, y_test = _sample_calibration(target_view[held_out])
        splits.append(_prepare_split(X_s, y_s, X_cal, y_cal, X_test, y_test))
    return splits


if __name__ == "__main__":
    print("Loading and extracting PSD features for all subjects/tasks...")
    data = load_all_features()
    print(f"Loaded {len(data)} subjects.")

    results = []
    for nb_lo, nb_hi in NBACK_PAIRS:
        for mb_lo, mb_hi in MATB_PAIRS:
            nback_view = _two_class_view(data, "nback", nb_lo, nb_hi)
            matb_view = _two_class_view(data, "matb", mb_lo, mb_hi)

            for src_view, tgt_view, direction in [
                (nback_view, matb_view, "N->M"), (matb_view, nback_view, "M->N"),
            ]:
                within_splits = prepare_within_subject_splits(src_view, tgt_view)
                loso_splits = prepare_loso_splits(src_view, tgt_view)

                for beta in BETA_GRID:
                    for delta in DELTA_GRID:
                        within = _eval_prepared(within_splits, beta, delta)
                        loso = _eval_prepared(loso_splits, beta, delta)
                        row = {
                            "nback_pair": f"{nb_lo}v{nb_hi}", "matb_pair": f"{mb_lo}-{mb_hi}",
                            "direction": direction, "beta": beta, "delta": delta,
                            "within_mean": within.mean(), "within_std": within.std(),
                            "loso_mean": loso.mean(), "loso_std": loso.std(),
                        }
                        results.append(row)
                        print(row)

    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_ablation_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    best_within = min(results, key=lambda r: abs(r["within_mean"] * 100 - WANG_REFERENCE["within"][0]))
    best_loso = min(results, key=lambda r: abs(r["loso_mean"] * 100 - WANG_REFERENCE["loso"][0]))
    print(f"\nClosest to Wang et al. within-subject ({WANG_REFERENCE['within'][0]}%): {best_within}")
    print(f"Closest to Wang et al. LOSO ({WANG_REFERENCE['loso'][0]}%): {best_loso}")
