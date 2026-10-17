# Reference level for T4 (GATE3P_prereg.md addendum): faithful spectral view, LOSO memory vs listening, same cap/seeds as the probes.
import glob, os, sys, warnings
import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from stage1_classify_gate2p import spectral_features, cap_epochs
ROOT = os.path.join(os.path.dirname(__file__), "..")
F, Y = {}, {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs", "sub-*.npz"))):
    z = np.load(p); F[os.path.basename(p)[:-4]] = spectral_features(z["X"].astype(np.float64), 128.0).astype(np.float32); Y[os.path.basename(p)[:-4]] = z["meta"][:, 0]
subs = list(F); res = []
for seed in range(3):
    aucs = []
    for f, h in enumerate(subs):
        r = np.random.default_rng([seed, f, 777]); tr = [cap_epochs(F[s], Y[s], 100, r) for s in subs if s != h]
        clf = Pipeline([("sc", StandardScaler()), ("svm", SVC(probability=True, C=1.0, gamma="scale", class_weight="balanced"))])
        clf.fit(np.concatenate([a for a, _ in tr]), np.concatenate([b for _, b in tr]))
        aucs.append(roc_auc_score(Y[h], clf.predict_proba(F[h])[:, 1]))
    res.append(np.mean(aucs)); print("seed", seed, "mean AUC %.4f" % res[-1], flush=True)
print("T4 spectral reference (3 seeds): %.4f (SD %.4f)" % (np.mean(res), np.std(res, ddof=1)))
