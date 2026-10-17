# ds003838 pre-registered checks (reports/phaseC/DS003838_PREREG.md): frontal-midline theta sanity check and time-only control.
import glob, os, pickle, sys, warnings
import numpy as np
from scipy.stats import wilcoxon
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from stage1_classify_gate2p import spectral_features, cap_epochs

ROOT = os.path.join(os.path.dirname(__file__), "..")
sf = 128.0
D = {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs", "*.npz"))):  # low-memory: keep 70-d spectral features, not raw epochs
    z = np.load(p)
    D[os.path.basename(p)[:-4]] = dict(F=spectral_features(z["X"].astype(np.float64), sf).astype(np.float32), meta=z["meta"],
                                        theta_abs=z["theta_abs"], theta_rel=z["theta_rel"])
subs = list(D)
rng = np.random.default_rng(0)
def boot(v, n=10000):
    v = np.asarray(v); b = np.array([rng.choice(v, len(v)).mean() for _ in range(n)]); return np.percentile(b, [2.5, 97.5])
out = {}

# ---- theta sanity check ----
for name in ("theta_abs", "theta_rel"):
    diff = np.array([D[s][name][D[s]["meta"][:, 0] == 1].mean() - D[s][name][D[s]["meta"][:, 0] == 0].mean() for s in subs])
    w = wilcoxon(diff, alternative="greater")
    ci = boot(diff)
    print(f"THETA {name}: n={len(diff)} mean(memory-listening) {diff.mean():+.4f}  CI [{ci[0]:+.4f},{ci[1]:+.4f}]  subjects>0 {int((diff>0).sum())}/{len(diff)}  one-sided Wilcoxon p={w.pvalue:.3g}")
    out[name] = (diff, w.pvalue)

# ---- time-only control ----
def groups(s):
    """listening epochs from blocks with >= 6 sequences: first 3 sequences = 0, last 3 = 1; returns X, y, block"""
    m = D[s]["meta"]; X = D[s]["F"]
    keep, lab, blk = [], [], []
    for b in np.unique(m[m[:, 0] == 0][:, 3]):
        seqs = np.unique(m[m[:, 3] == b][:, 2])
        if len(seqs) < 6:
            continue
        first, last = seqs[:3], seqs[-3:]
        for i in np.where((m[:, 3] == b))[0]:
            if m[i, 2] in first: keep.append(i); lab.append(0); blk.append(b)
            elif m[i, 2] in last: keep.append(i); lab.append(1); blk.append(b)
    return X[keep], np.array(lab), np.array(blk)
G = {s: groups(s) for s in subs}
def svm():
    return Pipeline([("sc", StandardScaler()), ("svm", SVC(kernel="rbf", probability=True, C=1.0, gamma="scale", class_weight="balanced"))])
def run_i(flip=None, seed=0):
    r = np.random.default_rng(seed); aucs = []
    for h in subs:
        Xtr, ytr = [], []
        for s in subs:
            if s == h: continue
            X, y, blk = G[s]
            if flip is not None:
                y = y.copy()
                for b in np.unique(blk):
                    if r.integers(0, 2): y[blk == b] = 1 - y[blk == b]
            Xc, yc = cap_epochs(X, y, 100, r); Xtr.append(Xc); ytr.append(yc)
        Xte, yte, bte = G[h]
        if flip is not None:
            yte = yte.copy()
            for b in np.unique(bte):
                if r.integers(0, 2): yte[bte == b] = 1 - yte[bte == b]
        clf = svm().fit(np.concatenate(Xtr), np.concatenate(ytr))
        aucs.append(roc_auc_score(yte, clf.predict_proba(Xte)[:, 1]))
    return np.array(aucs)
a = run_i()
ci = boot(a)
pickle.dump(dict(time_auc=a), open(os.path.join(ROOT, "reports", "phaseC", "ds003838_checks_raw.pkl"), "wb"))
print(f"TIME-ONLY (i): n={len(a)} mean AUC {a.mean():.4f}  CI [{ci[0]:.4f},{ci[1]:.4f}]  threshold 0.70", flush=True)
ctrl = [run_i(flip=True, seed=100 + k).mean() for k in range(10)]
print("TIME-ONLY (i) negative control (block-level swap) mean AUC per rep", np.round(ctrl, 3), "mean %.4f" % np.mean(ctrl), flush=True)
out["time_auc"] = a; out["time_ctrl"] = ctrl

# (ii) memory-vs-listening classifier applied to first-3 / last-3 listening groups
hi_first, hi_last = [], []
M = {s: (D[s]["F"], D[s]["meta"][:, 0]) for s in subs}
for h in subs:
    r = np.random.default_rng(5)
    Xtr, ytr = [], []
    for s in subs:
        if s == h: continue
        Xc, yc = cap_epochs(M[s][0], M[s][1], 100, r); Xtr.append(Xc); ytr.append(yc)
    clf = svm().fit(np.concatenate(Xtr), np.concatenate(ytr))
    X, y, _ = G[h]
    p = clf.predict(X)
    hi_first.append(p[y == 0].mean()); hi_last.append(p[y == 1].mean())
d = np.array(hi_last) - np.array(hi_first)
w = wilcoxon(d); ci = boot(d)
print(f"TIME-ONLY (ii): 'high' rate first-3 {np.mean(hi_first):.3f}, last-3 {np.mean(hi_last):.3f}, last-first {d.mean():+.4f}  CI [{ci[0]:+.4f},{ci[1]:+.4f}]  paired Wilcoxon p={w.pvalue:.3g}  threshold >= +0.05 with p<0.05")
out["rates"] = (hi_first, hi_last)
pickle.dump(out, open(os.path.join(ROOT, "reports", "phaseC", "ds003838_checks_raw.pkl"), "wb"))
