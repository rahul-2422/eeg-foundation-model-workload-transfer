# A2b Step 2 (reports/phaseA/A2b_diagnostics.md): feature ablation. Reuses Arm 1/Arm 2 epochs
# and a2_classify.py's loading/filtering/split primitives - no preprocessing regenerated, no
# tuning. Parallelized across the 8 (arm, task, band) combinations via ProcessPoolExecutor - each
# combo is independent (own covariance computation, own CV), and there's plenty of free CPU.
import os
import pickle as pkl
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from pyriemann.classification import MDM
from pyriemann.estimation import Covariances
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import (
    BANDS, CHANNELS, TASKS, blocked_kfold, load_by_subject_session, shuffled_kfold,
)

ARMS = {"arm1": "a2_arm1_5s", "arm2": "a2_arm2_5s"}


def band_filtered_epochs_by_class(epochs_by_label, band, channels):
    """Like a2_classify.band_filtered_covariances but keeps per-epoch raw (filtered, channel-
    subset) data instead of collapsing straight to covariances, so both ablations below can reuse
    one filtering pass."""
    all_data = []
    all_y = []
    for class_idx, (label, epochs) in enumerate(sorted(epochs_by_label.items())):
        filtered = epochs.copy().pick(channels).filter(
            l_freq=band[0], h_freq=band[1], method="fir", verbose=False,
        )
        all_data.append(filtered.get_data())
        all_y.extend([class_idx] * len(epochs))
    return np.concatenate(all_data, axis=0), np.array(all_y)


def run_cv_generic(X, y, split_fn, fit_predict):
    accs = []
    for train_idx, test_idx in split_fn(y):
        if len(np.unique(y[train_idx])) < 2:
            continue
        accs.append(fit_predict(X[train_idx], y[train_idx], X[test_idx], y[test_idx]))
    return accs


def _trace_lda_fit_predict(Xtr, ytr, Xte, yte):
    cov_tr = Covariances(estimator="oas").transform(Xtr)
    cov_te = Covariances(estimator="oas").transform(Xte)
    feat_tr = np.log(np.trace(cov_tr, axis1=1, axis2=2)).reshape(-1, 1)
    feat_te = np.log(np.trace(cov_te, axis1=1, axis2=2)).reshape(-1, 1)
    clf = LinearDiscriminantAnalysis()
    clf.fit(feat_tr, ytr)
    return float(np.mean(clf.predict(feat_te) == yte))


def _trace_normalized_mdm_fit_predict(Xtr, ytr, Xte, yte):
    cov_tr = Covariances(estimator="oas").transform(Xtr)
    cov_te = Covariances(estimator="oas").transform(Xte)
    cov_tr = cov_tr / np.trace(cov_tr, axis1=1, axis2=2)[:, None, None]
    cov_te = cov_te / np.trace(cov_te, axis1=1, axis2=2)[:, None, None]
    clf = MDM(metric="riemann")
    clf.fit(cov_tr, ytr)
    return float(np.mean(clf.predict(cov_te) == yte))


def run_one_combo(arm_name, arm_dir, task, labels):
    """One (arm, task): loads the epoch set ONCE (~10GB peak RSS - measured directly, see
    PROGRESS.md) and loops both bands internally, rather than reloading per band. Kept as its own
    process (not threaded) since filtering/covariance work releases the GIL poorly in a tight
    numpy/MNE loop - real parallelism needs separate processes; memory, not CPU, is the binding
    constraint here, so only 2 of these run concurrently (see max_workers below)."""
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subj_sess = load_by_subject_session(arm_dir, labels)
    rows = []
    for band_name, band in BANDS.items():
        for (subject, session), epochs_by_label in by_subj_sess.items():
            if set(epochs_by_label) != set(labels):
                continue
            X, y = band_filtered_epochs_by_class(epochs_by_label, band, CHANNELS)
            for split_type, split_fn in [("shuffled", shuffled_kfold), ("blocked", blocked_kfold)]:
                trace_lda_accs = run_cv_generic(X, y, split_fn, _trace_lda_fit_predict)
                trace_mdm_accs = run_cv_generic(X, y, split_fn, _trace_normalized_mdm_fit_predict)
                if trace_lda_accs:
                    rows.append((arm_name, task, band_name, split_type, "trace_lda", subject, session,
                                 float(np.mean(trace_lda_accs))))
                if trace_mdm_accs:
                    rows.append((arm_name, task, band_name, split_type, "trace_normalized_mdm", subject,
                                 session, float(np.mean(trace_mdm_accs))))
    return rows


if __name__ == "__main__":
    combos = []
    for arm_name, arm_dir_rel in ARMS.items():
        arm_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", arm_dir_rel)
        for task, labels in TASKS.items():
            combos.append((arm_name, arm_dir, task, labels))

    # Memory-bound, not CPU-bound: loading one (arm, task)'s epochs peaks at ~10GB RSS (measured
    # directly against this machine's ~27GB available) - 2 concurrent workers is the safe ceiling,
    # not a CPU-core choice. The earlier 8-way split (one worker per band too) OOM-killed a worker
    # (BrokenProcessPool) because band didn't reduce memory, only added redundant reloads.
    print(f"Running {len(combos)} combos, 2 at a time (memory-bound)...")
    all_rows = []
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_combo, *combo): combo for combo in combos}
        for future in as_completed(futures):
            combo = futures[future]
            rows = future.result()
            all_rows.extend(rows)
            print(f"done: {combo[0]} {combo[2]} ({len(rows)} rows)")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "a2b_step2_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_rows, f)
    print(f"Wrote {len(all_rows)} rows to {out_path}")
