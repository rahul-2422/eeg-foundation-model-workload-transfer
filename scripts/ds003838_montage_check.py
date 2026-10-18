# EXPLORATORY (reports/phaseC/DS003838_EXPLORATORY_montage.md): T4 spectral view, 14-channel vs full 63-channel montage, same epochs, LOSO.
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
F14, F63, Y = {}, {}, {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs_spec", "sub-*.npz"))):
    z = np.load(p); s = os.path.basename(p)[:-4]; F14[s], F63[s], Y[s] = z["F14"], z["F63"], z["meta"][:, 0]
subs = list(F14); print("subjects", len(subs), flush=True)
def loso(F, seed):
    out = []
    for f, h in enumerate(subs):
        r = np.random.default_rng([seed, f, 777]); tr = [cap_epochs(F[s], Y[s], 100, r) for s in subs if s != h]
        clf = Pipeline([("sc", StandardScaler()), ("svm", SVC(probability=True, C=1.0, gamma="scale", class_weight="balanced"))])
        clf.fit(np.concatenate([a for a, _ in tr]), np.concatenate([b for _, b in tr]))
        out.append(roc_auc_score(Y[h], clf.predict_proba(F[h])[:, 1]))
    return np.array(out)
res = {}
for name, F in (("14ch", F14), ("63ch", F63)):
    res[name] = np.mean([loso(F, sd) for sd in range(3)], axis=0)
    print(f"EXPLORATORY {name}: mean per-subject AUC {res[name].mean():.4f} (SD {res[name].std(ddof=1):.3f})", flush=True)
d = res["63ch"] - res["14ch"]; rng = np.random.default_rng(0)
ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(10000)], [2.5, 97.5])
print(f"EXPLORATORY 63ch minus 14ch: {d.mean():+.4f}  bootstrap 95% CI [{ci[0]:+.4f},{ci[1]:+.4f}]  paired Wilcoxon p={wilcoxon(d).pvalue:.3g}  subjects improved {(d>0).sum()}/{len(d)}")
