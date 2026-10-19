# EXPLORATORY (run only when workers are idle): ds003838, spectral view, LOSO: the 14 channels plus Fz, F1, F2, AFz vs the 14 channels alone.
# Not used for ranking; cannot change any reading. Features come from the cleaned 250 Hz data (epochs_spec F63, band-major flatten: (n, 5 bands, 63 channels)).
import glob, os, sys, warnings
import numpy as np
from scipy.stats import wilcoxon
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from stage1_classify_gate2p import cap_epochs
ROOT = os.path.join(os.path.dirname(__file__), "..")
OURS14 = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]; MID = ["Fz", "F1", "F2", "AFz"]
F14, F18, Y = {}, {}, {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs_spec", "sub-*.npz"))):
    z = np.load(p); s = os.path.basename(p)[:-4]; names = list(z["ch63"]); F63 = z["F63"].reshape(len(z["F63"]), 5, 63)
    pick = lambda chs: F63[:, :, [names.index(c) for c in chs]].reshape(len(F63), -1)
    F14[s], F18[s], Y[s] = pick(OURS14), pick(OURS14 + MID), z["meta"][:, 0]
    assert np.allclose(F14[s], z["F14"], atol=1e-5), "14-channel subset must equal the stored 14-channel features"
subs = list(F14)
def loso(F, seed):
    out = []
    for f, h in enumerate(subs):
        r = np.random.default_rng([seed, f, 777]); tr = [cap_epochs(F[s], Y[s], 100, r) for s in subs if s != h]
        clf = Pipeline([("sc", StandardScaler()), ("svm", SVC(probability=True, C=1.0, gamma="scale", class_weight="balanced"))])
        clf.fit(np.concatenate([a for a, _ in tr]), np.concatenate([b for _, b in tr])); out.append(roc_auc_score(Y[h], clf.predict_proba(F[h])[:, 1]))
    return np.array(out)
res = {n: np.mean([loso(F, sd) for sd in range(3)], axis=0) for n, F in (("14ch", F14), ("14ch+Fz,F1,F2,AFz", F18))}
for n, v in res.items(): print(f"EXPLORATORY {n}: mean per-subject AUC {v.mean():.4f} (SD {v.std(ddof=1):.3f})")
d = res["14ch+Fz,F1,F2,AFz"] - res["14ch"]; rng = np.random.default_rng(0); ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(10000)], [2.5, 97.5])
print(f"EXPLORATORY difference: {d.mean():+.4f}  bootstrap 95% CI [{ci[0]:+.4f},{ci[1]:+.4f}]  paired Wilcoxon p={wilcoxon(d).pvalue:.3g}  subjects improved {(d>0).sum()}/{len(d)}")
