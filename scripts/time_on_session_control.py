# Time-on-session control (reports/phaseC/TIME_ON_SESSION_CONTROL_prereg.md). Thresholds fixed there.
import os
import pickle as pkl
import sys

import numpy as np
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(__file__))
from a2b_harder_splits import load_by_subject_then_session
from stage1_classify_gate2p import FAITHFUL_DIR, get_subject_data, loso_multiclass, spectral_features, view_spectral

OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseC", "time_on_session_raw.pkl")
LABELS4 = ["rest_eo", "rest_end_eo", "matb_diff", "nback_2"]


def per_subject_auc(rows):
    d = {}
    for s, _, _, auc in rows:
        d.setdefault(s, []).append(auc)
    return {s: float(np.mean(v)) for s, v in d.items()}


if __name__ == "__main__":
    # (a) Beg vs End eyes-open rest
    by = load_by_subject_then_session(FAITHFUL_DIR, ["rest_eo", "rest_end_eo"])
    sd, sfreq = get_subject_data(by, {"rest_eo": 0, "rest_end_eo": 1})
    rows = loso_multiclass(sd, view_spectral, sfreq, 2, None, 1, seed=0, faithful=True)
    auc = per_subject_auc(rows)
    a = np.array(list(auc.values()))
    print("(a) n=%d mean AUC %.4f SD %.4f median %.4f  (threshold 0.70)" % (len(a), a.mean(), a.std(ddof=1), np.median(a)), flush=True)
    ctrl = []
    for rep in range(10):
        rng = np.random.default_rng(200 + rep)
        sdc = {}
        for s, (d, y) in sd.items():
            sdc[s] = (d, 1 - y) if rng.integers(0, 2) else (d, y)
        r = per_subject_auc(loso_multiclass(sdc, view_spectral, sfreq, 2, None, 1, seed=rep, faithful=True))
        ctrl.append(float(np.mean(list(r.values()))))
    print("(a) negative control mean AUC per rep", np.round(ctrl, 3), "mean %.4f" % np.mean(ctrl), flush=True)

    # (b) frozen extreme classifier on End-of-session rest
    by = load_by_subject_then_session(FAITHFUL_DIR, LABELS4)
    subj = {}
    for s, bs in by.items():
        if len(bs) != 3 or any(set(bs[x]) != set(LABELS4) for x in bs):
            continue
        subj[s] = {lab: np.concatenate([bs[x][lab].get_data() for x in sorted(bs)]) for lab in LABELS4}
    feats = {s: {lab: spectral_features(v, sfreq) for lab, v in d.items()} for s, d in subj.items()}
    res = {}
    for s in feats:
        Xtr = []
        for t, d in feats.items():
            if t == s:
                continue
            Xtr += [d["rest_eo"], d["matb_diff"], d["nback_2"]]
        Xtr = np.concatenate(Xtr)
        ytr = np.concatenate([np.r_[np.zeros(len(d["rest_eo"])), np.ones(len(d["matb_diff"])), np.ones(len(d["nback_2"]))]
                              for t, d in feats.items() if t != s])
        clf = Pipeline([("scale", StandardScaler()), ("lr", LogisticRegression(max_iter=2000, class_weight="balanced"))])
        clf.fit(Xtr, ytr)
        f = feats[s]
        res[s] = dict(end=float(clf.predict(f["rest_end_eo"]).mean()), beg=float(clf.predict(f["rest_eo"]).mean()),
                      task=float(clf.predict(np.concatenate([f["matb_diff"], f["nback_2"]])).mean()))
        print(s, {k: round(v, 3) for k, v in res[s].items()}, flush=True)
    E = np.array([r["end"] for r in res.values()]); B = np.array([r["beg"] for r in res.values()]); T = np.array([r["task"] for r in res.values()])
    print("(b) mean fraction predicted high: End_EO %.3f | Beg_EO %.3f | task %.3f | End/task = %.3f (threshold 0.5)" %
          (E.mean(), B.mean(), T.mean(), E.mean() / T.mean()))
    print("    median: End %.3f Beg %.3f task %.3f | End-Beg paired Wilcoxon p=%.4g (mean diff %.3f)" %
          (np.median(E), np.median(B), np.median(T), wilcoxon(E, B).pvalue, (E - B).mean()))
    pkl.dump(dict(a_auc=auc, a_ctrl=ctrl, b=res), open(OUT, "wb"))
