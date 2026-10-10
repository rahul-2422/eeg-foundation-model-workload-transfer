# Phase B day 1, pre-protocol computations (PROTOCOL.md Sections 5 and 7):
#
# 1. Negative control at recording level, run now on the plain baseline, LOSO split - expected
#    near chance.
# 2. Per-subject LOSO AUC (macro one-vs-rest, 3 classes) for the plain baseline, to compute the
#    minimum detectable AUC difference for n=29 subjects.
#
# "Plain baseline" = the MDM classifier used throughout Phase A (10 channels, per-band
# covariance), Arm 2 (Hinss-matched cleaning - the arm Gate 2 judges and the more complete
# cleaning), both tasks, both bands, real LOSO split (P1, the primary protocol per PROTOCOL.md).
# Reuses Arm 2's existing epochs - no preprocessing regenerated.
import os
import pickle as pkl
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import mne
import numpy as np
from pyriemann.classification import MDM
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(__file__))
from a2_classify import BANDS, CHANNELS, TASKS
from a2b_harder_splits import band_cov_and_y, load_by_subject_then_session

ARM2_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "a2_arm2_5s")
N_NEG_CONTROL_REPS = 10  # a handful of file-level-permuted reps, enough to confirm near-chance
                          # without the cost of a full null distribution (this is a control, not
                          # a p-value-generating null here - that's what Phase A closeout already did)


def loso_auc_and_acc(by_subject, band, labels):
    """Real LOSO: train on 28 subjects' pooled (all-session) epochs, test on the held-out
    subject's pooled epochs. Returns per-subject (accuracy, macro-OvR AUC)."""
    usable = [
        s for s, by_session in by_subject.items()
        if len(by_session) == 3 and all(set(by_session[sess]) == set(labels) for sess in by_session)
    ]
    subject_covs, subject_ys = {}, {}
    for s in usable:
        covs, ys = [], []
        for sess in sorted(by_subject[s].keys()):
            c, y = band_cov_and_y(by_subject[s][sess], band, CHANNELS)
            covs.append(c)
            ys.append(y)
        subject_covs[s] = np.concatenate(covs, axis=0)
        subject_ys[s] = np.concatenate(ys, axis=0)

    results = {}
    n_classes = len(labels)
    for held_out in usable:
        train_subjects = [s for s in usable if s != held_out]
        cov_tr = np.concatenate([subject_covs[s] for s in train_subjects], axis=0)
        y_tr = np.concatenate([subject_ys[s] for s in train_subjects], axis=0)
        if len(np.unique(y_tr)) < 2:
            continue
        clf = MDM(metric="riemann")
        clf.fit(cov_tr, y_tr)
        y_te = subject_ys[held_out]
        pred = clf.predict(subject_covs[held_out])
        acc = float(np.mean(pred == y_te))
        proba = clf.predict_proba(subject_covs[held_out])
        y_te_present = np.unique(y_te)
        if len(y_te_present) < 2:
            auc = float("nan")  # AUC undefined with only one class in the held-out subject
        else:
            # roc_auc_score needs probability columns matching the classes actually present
            col_idx = [list(range(n_classes)).index(c) for c in y_te_present]
            auc = float(roc_auc_score(y_te, proba[:, col_idx], multi_class="ovr", average="macro",
                                       labels=y_te_present))
        results[held_out] = (acc, auc)
    return results


def recording_level_negative_control(by_subject, band, labels, n_reps, rng):
    """LOSO with labels permuted at the file level (training side) - same mechanism as the
    corrected pre-check (a) null, run here as the mandatory negative control, not a null
    distribution. Expected: near chance accuracy."""
    usable = {
        s: by_session for s, by_session in by_subject.items()
        if len(by_session) == 3 and all(set(by_session[sess]) == set(labels) for sess in by_session)
    }
    subject_covs, subject_ys = {}, {}
    for s, by_session in usable.items():
        covs, ys = [], []
        for sess in sorted(by_session.keys()):
            c, y = band_cov_and_y(by_session[sess], band, CHANNELS)
            covs.append(c)
            ys.append(y)
        subject_covs[s] = np.concatenate(covs, axis=0)
        subject_ys[s] = np.concatenate(ys, axis=0)

    n_classes = len(labels)
    rep_accs = []
    for rep in range(n_reps):
        subject_accs = []
        for held_out in usable:
            train_subjects = [s for s in usable if s != held_out]
            cov_tr_parts, y_tr_parts = [], []
            for s in train_subjects:
                # file-level permutation: COG-BCI has 3 sessions x len(labels) files per subject;
                # permute the label-to-file assignment per (subject, session) block
                for sess in sorted(usable[s].keys()):
                    c, y_true = band_cov_and_y(usable[s][sess], band, CHANNELS)
                    perm_map = rng.permutation(n_classes)
                    cov_tr_parts.append(c)
                    y_tr_parts.append(perm_map[y_true])
            cov_tr = np.concatenate(cov_tr_parts, axis=0)
            y_tr = np.concatenate(y_tr_parts, axis=0)
            if len(np.unique(y_tr)) < 2:
                continue
            clf = MDM(metric="riemann")
            clf.fit(cov_tr, y_tr)
            pred = clf.predict(subject_covs[held_out])
            subject_accs.append(float(np.mean(pred == subject_ys[held_out])))
        if subject_accs:
            rep_accs.append(float(np.mean(subject_accs)))
    return rep_accs


def run_one_task(task, labels):
    warnings.filterwarnings("ignore")
    mne.set_log_level("ERROR")
    by_subject = load_by_subject_then_session(ARM2_DIR, labels)
    rng = np.random.default_rng(hash(("negctrl", task)) % (2**32))

    out = {}
    for band_name, band in BANDS.items():
        loso_results = loso_auc_and_acc(by_subject, band, labels)
        neg_ctrl_accs = recording_level_negative_control(by_subject, band, labels, N_NEG_CONTROL_REPS, rng)
        out[band_name] = {"loso": loso_results, "neg_control_rep_accs": neg_ctrl_accs}
    return task, out


if __name__ == "__main__":
    print("Running 2 tasks, 2 at a time (same memory-bound ceiling as the rest of Phase A/B work)...")
    all_results = {}
    with ProcessPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_one_task, task, labels): task for task, labels in TASKS.items()}
        for future in as_completed(futures):
            task = futures[future]
            task_name, out = future.result()
            all_results[task_name] = out
            for band_name, r in out.items():
                accs = [a for a, _ in r["loso"].values()]
                aucs = [a for _, a in r["loso"].values() if not np.isnan(a)]
                neg = r["neg_control_rep_accs"]
                print(f"done: {task_name} {band_name}: LOSO acc={np.mean(accs)*100:.2f}%(+/-{np.std(accs)*100:.2f}) "
                      f"AUC={np.mean(aucs):.4f}(+/-{np.std(aucs):.4f}) n={len(aucs)} | "
                      f"neg_control acc={np.mean(neg)*100:.2f}%(+/-{np.std(neg)*100:.2f})")

    out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseA", "phase_b_baseline_loso_raw.pkl")
    with open(out_path, "wb") as f:
        pkl.dump(all_results, f)
    print(f"Wrote results to {out_path}")
