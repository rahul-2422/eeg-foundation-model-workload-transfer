# Validation of the GPU logistic regression against sklearn (tol 1e-8, i.e. converged) on real folds (pre-registered pilot, PHASE_E_prereg.md Section 11).
import sys, time, warnings, numpy as np, torch
warnings.filterwarnings("ignore")
sys.path.insert(0, "scripts")
import fm_adapter as A, gate3p_smoke as G, pe_gpu_lr as L
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
lines = []
def pr(s): print(s, flush=True); lines.append(s)
def auc(y, P, k):
    if k == 2: return roc_auc_score(y, P[:, 1])
    pres = np.unique(y); return roc_auc_score(y, P[:, pres], multi_class="ovr", average="macro", labels=pres)
def run(task, model, pool, nfold, C=1.0):
    X, y, subj, rec = G.load_task(task); subs = list(np.unique(subj)); k = len(np.unique(y))
    fm = A.FM(model, True, 0, "native"); ds = []; ts = tg = 0
    for f, h in list(enumerate(subs))[:: max(1, len(subs) // nfold)][:nfold]:
        tr, te = G.cap_idx(y, subj, h, 0, f), np.where(subj == h)[0]
        fm.fit_norm(np.asarray(X[tr], dtype=np.float64))
        (Mtr, Ftr), (Mte, Fte) = fm.embed(X[tr]), fm.embed(X[te]); E = (Ftr, Fte) if pool == "flat" else (Mtr, Mte)
        t = time.time(); clf = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(C=C, max_iter=20000, tol=1e-8, class_weight="balanced"))]).fit(E[0], y[tr]); a = auc(y[te], clf.predict_proba(E[1]), k); ts += time.time() - t
        torch.cuda.synchronize(); t = time.time(); P = L.fit_predict(E[0], y[tr], E[1], [C])[C]; torch.cuda.synchronize(); b = auc(y[te], P, k); tg += time.time() - t
        ds.append(abs(a - b))
    pr(f"| {task} | {model} | {pool} | {k} | {len(ds)} | {np.mean(ds):.5f} | {np.max(ds):.5f} | {ts:.0f} s | {tg:.0f} s |")
    return np.mean(ds)
pr("| task | model | pooling | classes | folds | mean abs AUC diff | max | sklearn time | GPU time |"); pr("|---|---|---|---|---|---|---|---|---|")
m = [run("T2", "labram", "flat", 6), run("T2", "reve", "flat", 6), run("T1", "labram", "mean", 6), run("T1", "biot", "flat", 6), run("T4", "cbramod", "mean", 6)]
pr(f"\nAcceptance (pre-registered): mean absolute AUC difference <= 0.002 in every cell: **{'PASS' if max(m) <= 0.002 else 'FAIL'}**")
open("reports/phaseE/GPU_LR_validation.md", "w").write("\n".join(lines))
