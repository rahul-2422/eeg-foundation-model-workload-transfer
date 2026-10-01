# Full ablation grid for the Wang et al. (SCDA) reproduction: 3 n-back pairings x 3 MATB pairings
# (PROGRESS.md, Blocker B2) x a beta/delta grid (B3) x an SCDA output-dimension k grid (B6 - k=d=20,
# used throughout this project until now, is PROVEN degenerate: any complete generalized-
# eigenvector basis satisfies P@P.T = S^-1 regardless of beta/delta, so k<d is required for them to
# have any effect at all - see scda_model.py's self-check and PROGRESS.md, Blocker B6), both cross-task
# directions. Reports every combination's accuracy against Wang et al.'s 96.61%/90.98% and
# highlights the closest match, transparently labeled as grid/ablation-resolved rather than
# author-confirmed, per all three open questions' resulting actions.
#
# PCA is fixed at Wang et al.'s stated d=20 (not part of the k grid - k is the SEPARATE SCDA output
# dimension that gets sliced from the d=20-dimensional generalized eigenvector basis) and fit once
# per (pairing, direction, subject-split), reused across the whole beta/delta sweep. Similarly,
# fit_projection's generalized eigendecomposition is solved once per (split, beta, delta) and
# reused across the whole k sweep (slicing eigenvectors is free; re-solving eigh per k would not
# be) - per B6's resulting action point 2, k is swept jointly with beta/delta, not independently.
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
PCA_DIM = 20  # Wang et al.'s stated d - fixed, not swept
K_GRID = [1, 2, 3, 5, 7, 10, 13, 15, 18]  # B6's CDEM-anchored range + k=C-1=1 candidate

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


def _prepare_split(X_s, y_s, X_cal, y_cal, X_test, y_test):
    """PCA-fit-once (on source+calibration only, per Wang et al.'s no-leakage protocol) to the
    fixed d=20, and transform all three sets - the beta/delta/k-independent part of SCDA, cached
    for reuse."""
    pca = fit_pca(np.vstack([X_s, X_cal]), n_components=min(PCA_DIM, X_s.shape[1]))
    return pca.transform(X_s), y_s, pca.transform(X_cal), y_cal, pca.transform(X_test), y_test


def _eval_prepared(splits, beta, delta, k_grid=K_GRID):
    """splits: list of (Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test) tuples, PCA already applied.
    Returns {k: accuracy_array} - one generalized eigendecomposition per split, sliced for every k
    in k_grid rather than re-solved per k (see module docstring)."""
    accs_by_k = {k: [] for k in k_grid}
    for Xs_p, y_s, Xcal_p, y_cal, Xt_p, y_test in splits:
        X_train = np.vstack([Xs_p, Xcal_p])
        P_full = fit_projection(X_train, y_s, y_cal, beta=beta, delta=delta)
        classes = np.unique(np.concatenate([y_s, y_cal]))
        d = P_full.shape[1]
        for k in k_grid:
            k_eff = min(k, d)
            preds = predict(P_full[:, :k_eff], Xs_p, y_s, Xcal_p, y_cal, Xt_p, classes=classes)
            accs_by_k[k].append((preds == y_test).mean())
    return {k: np.array(v) for k, v in accs_by_k.items()}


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


OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_ablation_results.json")


def _save(results):
    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    # Checkpoints after every (pairing, direction) block (18 total) rather than once at the end -
    # a background run was killed mid-grid once already and lost ~2900 computed rows that were
    # only ever held in memory (same mistake full_preprocess_wang.py already fixed once this
    # session - applying the same lesson here). Resumable: skips (pairing, direction) combos
    # already present in an existing results file instead of redoing them.
    results = []
    done_combos = set()
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH) as f:
            results = json.load(f)
        done_combos = {(r["nback_pair"], r["matb_pair"], r["direction"]) for r in results}
        print(f"Resuming: {len(results)} rows already saved, {len(done_combos)} pairing/direction combos done.")

    print("Loading and extracting PSD features for all subjects/tasks...")
    data = load_all_features()
    print(f"Loaded {len(data)} subjects.")

    for nb_lo, nb_hi in NBACK_PAIRS:
        for mb_lo, mb_hi in MATB_PAIRS:
            nback_pair, matb_pair = f"{nb_lo}v{nb_hi}", f"{mb_lo}-{mb_hi}"
            nback_view = _two_class_view(data, "nback", nb_lo, nb_hi)
            matb_view = _two_class_view(data, "matb", mb_lo, mb_hi)

            for src_view, tgt_view, direction in [
                (nback_view, matb_view, "N->M"), (matb_view, nback_view, "M->N"),
            ]:
                if (nback_pair, matb_pair, direction) in done_combos:
                    print(f"Skipping (already done): {nback_pair}, {matb_pair}, {direction}")
                    continue

                within_splits = prepare_within_subject_splits(src_view, tgt_view)
                loso_splits = prepare_loso_splits(src_view, tgt_view)

                for beta in BETA_GRID:
                    for delta in DELTA_GRID:
                        within_by_k = _eval_prepared(within_splits, beta, delta)
                        loso_by_k = _eval_prepared(loso_splits, beta, delta)
                        for k in K_GRID:
                            within, loso = within_by_k[k], loso_by_k[k]
                            row = {
                                "nback_pair": nback_pair, "matb_pair": matb_pair,
                                "direction": direction, "beta": beta, "delta": delta, "k": k,
                                "within_mean": within.mean(), "within_std": within.std(),
                                "loso_mean": loso.mean(), "loso_std": loso.std(),
                            }
                            results.append(row)
                            print(row)

                _save(results)
                print(f"Checkpointed {len(results)} rows after {nback_pair}, {matb_pair}, {direction}.")

    best_within = min(results, key=lambda r: abs(r["within_mean"] * 100 - WANG_REFERENCE["within"][0]))
    best_loso = min(results, key=lambda r: abs(r["loso_mean"] * 100 - WANG_REFERENCE["loso"][0]))
    print(f"\nClosest to Wang et al. within-subject ({WANG_REFERENCE['within'][0]}%): {best_within}")
    print(f"Closest to Wang et al. LOSO ({WANG_REFERENCE['loso'][0]}%): {best_loso}")
