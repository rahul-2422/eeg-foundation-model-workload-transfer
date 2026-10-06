# PROGRESS.md, Blocker B7, Resulting action 2: within-task sanity ceiling. Plain low-vs-high
# classification WITHIN a single task (n-back alone, or MATB alone - no cross-task transfer at
# all), once with a blocked (subject-level held-out) split and once with an interleaved
# (epoch-level random) split. Separates "cross-task transfer is hard" (diagnostic 1's question)
# from "the features/labels carry little signal even within-task" - and the blocked-vs-interleaved
# gap itself measures how much block-level temporal leakage this project's data is prone to
# (White et al. 2023, cited in B7: block-wise CV under-estimates by up to ~11 points, but
# epoch-level random splits on block-structured recordings like COG-BCI's can inflate accuracy
# well beyond that if leakage is severe).
#
# Reference points: Hinss et al. (COG-BCI's own authors) report 65-70% on a 3-class within-task
# problem (harder than this project's binary one); chance here is 50%.
import itertools
import json

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import train_test_split

from full_evaluate import MATB_PAIRS, NBACK_PAIRS, OUT_PATH, load_all_features
from psd_features import fit_pca

PCA_DIM = 20
N_REPEATS = 10
TEST_FRACTION = 0.2


def _gather(data, task, lo_level, hi_level):
    """{subject: (X_low, X_high)} for subjects having both levels of this task."""
    return {
        s: (data[s][task][lo_level], data[s][task][hi_level])
        for s in data
        if task in data[s] and lo_level in data[s][task] and hi_level in data[s][task]
    }


def blocked_split_eval(per_subject, rng):
    """Subject-level held-out split: whole subjects' epochs go to train XOR test, so no
    contiguous-recording epoch ever straddles the split - the leakage-resistant reference."""
    subjects = list(per_subject)
    rng.shuffle(subjects)
    n_test = max(1, int(len(subjects) * TEST_FRACTION))
    test_subjects, train_subjects = set(subjects[:n_test]), set(subjects[n_test:])

    def pool(subj_set):
        Xs, ys = [], []
        for s in subj_set:
            X_low, X_high = per_subject[s]
            Xs += [X_low, X_high]
            ys += [np.zeros(len(X_low)), np.ones(len(X_high))]
        return np.vstack(Xs), np.concatenate(ys)

    X_train, y_train = pool(train_subjects)
    X_test, y_test = pool(test_subjects)
    return X_train, y_train, X_test, y_test


def interleaved_split_eval(per_subject, rng):
    """Epoch-level random split, ignoring subject/recording boundaries - epochs from the same
    contiguous recording can land on both sides, the leakage-prone comparison condition."""
    Xs, ys = [], []
    for X_low, X_high in per_subject.values():
        Xs += [X_low, X_high]
        ys += [np.zeros(len(X_low)), np.ones(len(X_high))]
    X, y = np.vstack(Xs), np.concatenate(ys)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_FRACTION, stratify=y, random_state=rng.integers(0, 2**31)
    )
    return X_train, y_train, X_test, y_test


def run_repeats(per_subject, split_fn, n_repeats=N_REPEATS):
    rng = np.random.default_rng(0)
    accs = []
    for _ in range(n_repeats):
        X_train, y_train, X_test, y_test = split_fn(per_subject, rng)
        pca = fit_pca(X_train, n_components=min(PCA_DIM, X_train.shape[1]))
        X_train_p, X_test_p = pca.transform(X_train), pca.transform(X_test)
        clf = LinearDiscriminantAnalysis()
        clf.fit(X_train_p, y_train)
        preds = clf.predict(X_test_p)
        accs.append((preds == y_test).mean())
    return np.array(accs)


if __name__ == "__main__":
    print("Loading and extracting PSD features for all subjects/tasks...")
    data = load_all_features()
    print(f"Loaded {len(data)} subjects.")

    results = []
    for task, pairs in (("nback", NBACK_PAIRS), ("matb", MATB_PAIRS)):
        for lo, hi in pairs:
            pair_label = f"{lo}v{hi}" if task == "nback" else f"{lo}-{hi}"
            per_subject = _gather(data, task, lo, hi)

            blocked = run_repeats(per_subject, blocked_split_eval)
            interleaved = run_repeats(per_subject, interleaved_split_eval)
            row = {
                "task": task, "pair": pair_label,
                "blocked_mean": blocked.mean(), "blocked_std": blocked.std(),
                "interleaved_mean": interleaved.mean(), "interleaved_std": interleaved.std(),
                "leakage_gap": interleaved.mean() - blocked.mean(),
            }
            results.append(row)
            print(row)

    out_path = OUT_PATH.replace("full_ablation_results.json", "within_task_sanity_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    print("\n--- Summary ---")
    for row in results:
        print(f"{row['task']} {row['pair']}: blocked={row['blocked_mean']:.3f} "
              f"interleaved={row['interleaved_mean']:.3f} gap={row['leakage_gap']:.3f}")
