# STEW anchor classification (reports/phaseC/STEW_ANCHOR_prereg.md): faithful-arm views, LOSO, binary.
import json
import os
import pickle as pkl
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from stage1_classify_gate2p import (EPOCH_CAP, N_SUBSAMPLES, loso_binary_f1, loso_multiclass,
                                    view_csp, view_riemannian, view_spectral)

EP = os.path.join(os.path.dirname(__file__), "..", "data", "stew", "epochs_2s")
SFREQ = 128.0


def load(flip=None):
    meta = json.load(open(os.path.join(EP, "meta.json")))
    subs = sorted({k[:5] for k in meta})
    out = {}
    for s in subs:
        lo, hi = s + "_lo", s + "_hi"
        if lo not in meta or hi not in meta or min(meta[lo]["retention"], meta[hi]["retention"]) < 0.30:
            continue
        a, b = np.load(f"{EP}/{lo}.npy").astype(np.float64), np.load(f"{EP}/{hi}.npy").astype(np.float64)
        ya, yb = (0, 1) if not (flip and flip[s]) else (1, 0)
        out[s] = (np.concatenate([a, b]), np.array([ya] * len(a) + [yb] * len(b)))
    return out


def summarize(rows, name):
    a = np.array([r[3] for r in rows if not np.isnan(r[3])]) if len(rows[0]) == 4 else None
    return a


if __name__ == "__main__":
    sd = load()
    print("subjects (both classes survive):", len(sd), flush=True)
    res = {}
    for variant, cap in (("full", None), ("capped", EPOCH_CAP)):
        for name, fn in (("spectral", view_spectral), ("riemannian", view_riemannian), ("csp", view_csp)):
            rows = loso_multiclass(sd, fn, SFREQ, 2, cap, N_SUBSAMPLES, seed=1, faithful=True)
            res[(variant, name)] = rows
            aucs = np.array([r[3] for r in rows])
            print(variant, name, "n=%d AUC mean %.4f SD %.4f" % (len(aucs), aucs.mean(), aucs.std(ddof=1)), flush=True)
        rows = loso_binary_f1(sd, SFREQ, cap, N_SUBSAMPLES, seed=2, faithful=True)
        res[(variant, "psd_lr")] = rows
        f1 = np.array([r[2] for r in rows]); au = np.array([r[3] for r in rows]); fb = np.array([r[4] for r in rows])
        print(variant, "psd_lr: macro-F1 %.4f (SD %.4f) AUC %.4f balanced-subsample F1 %.4f" %
              (f1.mean(), f1.std(ddof=1), au.mean(), fb.mean()), flush=True)
    # negative control: recording-level label swap per subject, spectral+LR, full data, 10 reps
    ctrl = []
    for rep in range(10):
        rng = np.random.default_rng(100 + rep)
        flip = {s: bool(rng.integers(0, 2)) for s in sd}
        rows = loso_binary_f1(load(flip), SFREQ, None, 1, seed=rep, faithful=True)
        ctrl.append(float(np.mean([r[3] for r in rows])))
    print("negative control mean AUC per rep:", np.round(ctrl, 3), "mean %.4f SD %.4f" % (np.mean(ctrl), np.std(ctrl, ddof=1)))
    res["negative_control_auc"] = ctrl
    pkl.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "reports", "phaseC", "stew_anchor_raw.pkl"), "wb"))
