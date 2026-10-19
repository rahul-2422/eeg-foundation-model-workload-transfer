# Phase E shared helpers: balanced-flip negative controls, capped sampling, per-subject AUC.
import numpy as np
from sklearn.metrics import roc_auc_score


def balanced_flip_labels(y, subj, rng, dataset=None, return_counts=False):
    """Binary labels: exactly floor(n/2) subjects (per dataset if `dataset` given: balanced within each dataset separately) have the two classes swapped
    for all their epochs. Returns the flipped label vector (applied to training AND test labels)."""
    y = np.asarray(y); subj = np.asarray(subj); yp = y.copy()
    groups = [None] if dataset is None else sorted(set(dataset)); counts = {}
    for g in groups:
        sel = np.ones(len(y), bool) if g is None else (np.asarray(dataset) == g)
        subs = np.unique(subj[sel]); flip = rng.permutation(subs)[: len(subs) // 2]
        m = sel & np.isin(subj, flip)
        yp[m] = 1 - y[m]; counts[g] = (int(len(flip)), int(len(subs)))
    return (yp, counts) if return_counts else yp


def within_subject_perm(y, subj, rec, rng):
    """C3 (3-class) / C4 (one recording holds both classes): permute the recording- or block-to-class assignment inside each subject, preserving class counts."""
    y = np.asarray(y); yp = y.copy()
    for s in np.unique(subj):
        m = subj == s
        recs = np.unique(rec[m]); lab = np.array([y[m & (rec == r)][0] for r in recs])
        for r, l in zip(recs, rng.permutation(lab)):
            yp[m & (rec == r)] = l
    return yp


def cap_indices(y, subj, held, seed, fold, cap=100, exclude=()):
    """<= cap stratified epochs per training subject (PROTOCOL.md Sec. 8); held-out and `exclude` subjects skipped."""
    rng = np.random.default_rng([seed, fold, 777]); out = []
    for s in np.unique(subj):
        if s == held or s in exclude:
            continue
        idx = np.where(subj == s)[0]; cls = np.unique(y[idx]); per = cap // len(cls)
        for c in cls:
            ic = idx[y[idx] == c]; out.append(rng.choice(ic, min(per, len(ic)), replace=False))
    return np.concatenate(out)


def subject_auc(y_true, p_pos):
    return float(roc_auc_score(y_true, p_pos)) if len(np.unique(y_true)) == 2 else float("nan")
