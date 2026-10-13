# Stage 1 (Gate 2P, reports/phaseB/STAGE1_GATE2P_prereg.md): LOSO evaluation against Mubaroq et
# al. 2026 (IASC 41) Table 1, three views (spectral/SVM, Riemannian/logistic regression, CSP/LDA)
# plus the binary "extreme" check (rest vs. pooled MATB-difficult + n-back-2-back, spectral/LR).
# Every unstated hyperparameter is a sklearn/MNE default - see the prereg doc for the full list.
import os
import pickle as pkl
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from mne.decoding import CSP
from pyriemann.estimation import Covariances
from pyriemann.tangentspace import TangentSpace
from scipy.signal import welch
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.svm import SVC

sys.path.insert(0, os.path.dirname(__file__))
from a2b_harder_splits import load_by_subject_then_session

GATE2P_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "stage1_gate2p_2s")

TASKS = {
    "nback": ["nback_0", "nback_1", "nback_2"],
    "matb": ["matb_easy", "matb_med", "matb_diff"],
}
EXTREME_LABEL_TO_CLASS = {"rest_eo": 0, "matb_diff": 1, "nback_2": 1}

SPECTRAL_BANDS = {
    "delta": (0.5, 4), "theta": (4, 8), "alpha": (8, 13), "beta": (13, 30), "gamma": (30, 45),
}
CSP_N_COMPONENTS = 6
EPOCH_CAP = 100
N_SUBSAMPLES = 3


def spectral_features(data, sfreq):
    """data: (n_epochs, n_channels, n_times). Returns (n_epochs, n_channels*5) relative log
    band-power - each band's Welch power divided by the total power summed over all 5 bands for
    that channel-epoch, then natural log (+1e-12 floor). Band-major flattening (all channels for
    band 0, then band 1, ...) - ordering is arbitrary but must stay consistent train/test, which
    it does since this function is always called the same way."""
    n_epochs, n_channels, _ = data.shape
    nperseg = int(round(1.0 * sfreq))
    noverlap = nperseg // 2
    band_powers = np.empty((n_epochs, len(SPECTRAL_BANDS), n_channels))
    for i in range(n_epochs):
        freqs, psd = welch(data[i], fs=sfreq, window="hann", nperseg=nperseg, noverlap=noverlap, axis=-1)
        for b, (lo, hi) in enumerate(SPECTRAL_BANDS.values()):
            mask = (freqs >= lo) & (freqs <= hi)
            band_powers[i, b] = psd[:, mask].mean(axis=-1)
    total = band_powers.sum(axis=1, keepdims=True)
    relative = band_powers / total
    return np.log(relative + 1e-12).reshape(n_epochs, -1)


def cap_epochs(data, y, cap, rng):
    """Stratified subsample to `cap` total epochs, balanced across classes present. Used only for
    TRAINING subjects (PROTOCOL.md Section 8's existing 100-epoch-cap rule) - held-out test
    subjects are never capped."""
    classes = np.unique(y)
    per_class = cap // len(classes)
    idx_keep = []
    for c in classes:
        idx_c = np.where(y == c)[0]
        n = min(per_class, len(idx_c))
        idx_keep.append(rng.choice(idx_c, size=n, replace=False))
    idx_keep = np.concatenate(idx_keep)
    rng.shuffle(idx_keep)
    return data[idx_keep], y[idx_keep]


def score_multiclass(y_te, pred, scores, n_classes):
    """scores: (n_te, n_classes) decision-function or probability values, any monotonic transform
    of the true class score gives the identical AUC (ROC-AUC only depends on rank ordering)."""
    acc = float(np.mean(pred == y_te))
    y_te_present = np.unique(y_te)
    if len(y_te_present) < 2:
        auc = float("nan")
    else:
        col_idx = [list(range(n_classes)).index(c) for c in y_te_present]
        auc = float(roc_auc_score(y_te, scores[:, col_idx], multi_class="ovr", average="macro",
                                   labels=y_te_present))
    return acc, auc


def view_spectral(data_tr, y_tr, data_te, y_te, sfreq, n_classes):
    """RBF-SVM. probability=True for predict_proba (needed: sklearn's multiclass roc_auc_score
    requires genuine per-row probabilities, not raw decision_function scores - verified this
    session). Benchmarked on structured synthetic data at realistic scale (50k samples, 70
    features): ~4s/fit - the slow case found earlier was unseparable pure-noise data, not
    realistic for EEG."""
    X_tr = spectral_features(data_tr, sfreq)
    X_te = spectral_features(data_te, sfreq)
    clf = SVC(kernel="rbf", probability=True, C=1.0, gamma="scale")
    clf.fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    proba = clf.predict_proba(X_te)
    return score_multiclass(y_te, pred, proba, n_classes)


def view_riemannian(data_tr, y_tr, data_te, y_te, sfreq, n_classes):
    cov_tr = Covariances(estimator="oas").transform(data_tr)
    cov_te = Covariances(estimator="oas").transform(data_te)
    ts = TangentSpace()
    X_tr = ts.fit_transform(cov_tr)
    X_te = ts.transform(cov_te)
    clf = LogisticRegression(max_iter=2000)
    clf.fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    proba = clf.predict_proba(X_te)
    return score_multiclass(y_te, pred, proba, n_classes)


def view_csp(data_tr, y_tr, data_te, y_te, sfreq, n_classes):
    csp = CSP(n_components=min(CSP_N_COMPONENTS, data_tr.shape[1] - 1), log=True)
    X_tr = csp.fit_transform(data_tr, y_tr)
    X_te = csp.transform(data_te)
    clf = LinearDiscriminantAnalysis()
    clf.fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    proba = clf.predict_proba(X_te)
    return score_multiclass(y_te, pred, proba, n_classes)


def view_spectral_lr_binary(data_tr, y_tr, data_te, y_te, sfreq):
    """Extreme binary check: spectral features + logistic regression (not SVM - matches Mubaroq's
    stated 'PSD plus logistic regression' for this specific check). class_weight='balanced' for
    the ~1:11 rest-vs-high-workload imbalance (measured from raw recording durations before
    running anything, not chosen after seeing a result)."""
    X_tr = spectral_features(data_tr, sfreq)
    X_te = spectral_features(data_te, sfreq)
    clf = LogisticRegression(max_iter=2000, class_weight="balanced")
    clf.fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    f1 = float(f1_score(y_te, pred, average="macro"))
    return f1


def get_subject_data(by_subject, label_to_class):
    """subject -> (data (n_epochs, n_channels, n_times), y). Only subjects with all required
    labels present in all 3 sessions are usable."""
    labels = set(label_to_class)
    out = {}
    sfreq = None
    for s, by_session in by_subject.items():
        if len(by_session) != 3 or any(set(by_session[sess]) != labels for sess in by_session):
            continue
        all_data, all_y = [], []
        for sess in sorted(by_session.keys()):
            for label in sorted(labels):
                ep = by_session[sess][label]
                sfreq = ep.info["sfreq"]
                all_data.append(ep.get_data())
                all_y.extend([label_to_class[label]] * len(ep))
        out[s] = (np.concatenate(all_data, axis=0), np.array(all_y))
    return out, sfreq


def loso_multiclass(subject_data, view_fn, sfreq, n_classes, cap, n_subsamples, seed):
    """LOSO per subject. Without a cap, 1 rep (there's nothing to subsample). With a cap, run
    n_subsamples independent stratified subsamples of the pooled training subjects and average."""
    subjects = list(subject_data.keys())
    rng = np.random.default_rng(seed)
    rows = []  # (subject, rep, acc, auc)
    for held_out in subjects:
        data_te, y_te = subject_data[held_out]
        train_subjects = [s for s in subjects if s != held_out]
        n_reps = n_subsamples if cap else 1
        for rep in range(n_reps):
            parts_d, parts_y = [], []
            for s in train_subjects:
                d, y = subject_data[s]
                if cap:
                    d, y = cap_epochs(d, y, cap, rng)
                parts_d.append(d)
                parts_y.append(y)
            data_tr = np.concatenate(parts_d, axis=0)
            y_tr = np.concatenate(parts_y, axis=0)
            if len(np.unique(y_tr)) < n_classes:
                continue
            acc, auc = view_fn(data_tr, y_tr, data_te, y_te, sfreq, n_classes)
            rows.append((held_out, rep, acc, auc))
    return rows


def loso_binary_f1(subject_data, sfreq, cap, n_subsamples, seed):
    subjects = list(subject_data.keys())
    rng = np.random.default_rng(seed)
    rows = []  # (subject, rep, f1)
    for held_out in subjects:
        data_te, y_te = subject_data[held_out]
        if len(np.unique(y_te)) < 2:
            continue
        train_subjects = [s for s in subjects if s != held_out]
        n_reps = n_subsamples if cap else 1
        for rep in range(n_reps):
            parts_d, parts_y = [], []
            for s in train_subjects:
                d, y = subject_data[s]
                if cap:
                    d, y = cap_epochs(d, y, cap, rng)
                parts_d.append(d)
                parts_y.append(y)
            data_tr = np.concatenate(parts_d, axis=0)
            y_tr = np.concatenate(parts_y, axis=0)
            if len(np.unique(y_tr)) < 2:
                continue
            f1 = view_spectral_lr_binary(data_tr, y_tr, data_te, y_te, sfreq)
            rows.append((held_out, rep, f1))
    return rows


def _demo():
    """Self-check on synthetic data with known class-separating structure: each of the 3 views
    should score clearly above chance (1/3 for 3-class AUC), and the extreme binary check above
    0.5 F1 for a trivially separable rest-vs-high case. Not a reproduction of real EEG - just a
    check that the pipeline's shapes and score direction are right before trusting it on real
    data."""
    mne.set_log_level("ERROR")
    rng = np.random.default_rng(0)
    sfreq = 128.0
    n_times = int(2 * sfreq)
    n_channels = 14
    t = np.arange(n_times) / sfreq

    # Each class activates a disjoint subset of channels at a distinct frequency - gives genuinely
    # different per-class SPATIAL covariance structure (not just frequency content), so the
    # Riemannian/CSP views (which key on spatial covariance, not raw frequency) have something
    # real to separate on, matching why those views exist at all.
    class_channel_groups = [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9), (10, 11, 12, 13)]
    class_freqs = (6.0, 10.0, 20.0)

    def make_subject(n_per_class, noise=0.3):
        data, y = [], []
        for class_idx, (chans, f) in enumerate(zip(class_channel_groups, class_freqs)):
            sig = np.sin(2 * np.pi * f * t)
            for _ in range(n_per_class):
                ep = noise * rng.normal(size=(n_channels, n_times))
                ep[list(chans)] += sig
                data.append(ep)
                y.append(class_idx)
        return np.array(data), np.array(y)

    subject_data = {f"sub-{i:02d}": make_subject(15) for i in range(6)}

    for view_name, view_fn in [("spectral", view_spectral), ("riemannian", view_riemannian),
                                ("csp", view_csp)]:
        rows = loso_multiclass(subject_data, view_fn, sfreq, n_classes=3, cap=None,
                                n_subsamples=1, seed=0)
        aucs = [auc for _, _, _, auc in rows if not np.isnan(auc)]
        mean_auc = np.mean(aucs)
        assert mean_auc > 0.8, f"{view_name}: expected near-perfect separation, got AUC={mean_auc:.3f}"

    # capping: check stratification and total count
    data, y = make_subject(60)
    data_c, y_c = cap_epochs(data, y, cap=30, rng=np.random.default_rng(1))
    assert len(y_c) == 30
    assert set(np.bincount(y_c)) == {10}, f"expected balanced 10/10/10 split, got {np.bincount(y_c)}"

    # extreme binary: rest (flat/no signal) vs. high (strong signal) - trivially separable
    def make_extreme_subject():
        rest = noise_only = 0.3 * rng.normal(size=(20, n_channels, n_times))
        high_sig = np.sin(2 * np.pi * 20.0 * t)
        high = np.tile(high_sig, (20, n_channels, 1)) + 0.3 * rng.normal(size=(20, n_channels, n_times))
        return np.concatenate([rest, high]), np.array([0] * 20 + [1] * 20)

    extreme_subjects = {f"sub-{i:02d}": make_extreme_subject() for i in range(6)}
    rows = loso_binary_f1(extreme_subjects, sfreq, cap=None, n_subsamples=1, seed=0)
    mean_f1 = np.mean([f1 for _, _, f1 in rows])
    assert mean_f1 > 0.8, f"extreme binary: expected near-perfect separation, got F1={mean_f1:.3f}"

    print("stage1_classify_gate2p self-check passed")


def run_task(task, labels):
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(GATE2P_DIR, labels)
    label_to_class = {label: i for i, label in enumerate(sorted(labels))}
    subject_data, sfreq = get_subject_data(by_subject, label_to_class)
    n_classes = len(labels)

    out = {}
    for variant, cap in [("full", None), ("capped", EPOCH_CAP)]:
        for view_name, view_fn in [
            ("spectral", view_spectral), ("riemannian", view_riemannian), ("csp", view_csp),
        ]:
            rows = loso_multiclass(subject_data, view_fn, sfreq, n_classes, cap, N_SUBSAMPLES,
                                    seed=hash((task, variant, view_name)) % (2**32))
            out[(variant, view_name)] = rows
    return task, out


def run_extreme():
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(GATE2P_DIR, list(EXTREME_LABEL_TO_CLASS))
    subject_data, sfreq = get_subject_data(by_subject, EXTREME_LABEL_TO_CLASS)

    out = {}
    for variant, cap in [("full", None), ("capped", EPOCH_CAP)]:
        rows = loso_binary_f1(subject_data, sfreq, cap, N_SUBSAMPLES,
                               seed=hash(("extreme", variant)) % (2**32))
        out[variant] = rows
    return "extreme", out


if __name__ == "__main__":
    if "--demo" in sys.argv:
        _demo()
        sys.exit(0)

    jobs = [(task, labels) for task, labels in TASKS.items()]
    print(f"Running {len(jobs)} task combos + 1 extreme-binary job, 2 at a time (memory-bound ceiling)...",
          flush=True)
    all_results = {}
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_task, task, labels): task for task, labels in jobs}
        futures[executor.submit(run_extreme)] = "extreme"
        for future in as_completed(futures):
            name = futures[future]
            result_name, out = future.result()
            all_results[result_name] = out
            print(f"done: {result_name}", flush=True)

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseB", "stage1_gate2p_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_results, f)
    print(f"Wrote results to {out_path}", flush=True)
