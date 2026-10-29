# Phase E: EEGNet in three modes. ERM (A0, all cells; lr tuned over {3e-4,1e-3,3e-3,1e-2} on source/training validation subjects), CORAL and DANN (A1, cells C1 and C2;
# lambda tuned over {0.1,0.3,1,3} with the ERM learning rate; unlabeled data = epochs of the TARGET dataset (all target subjects pooled, no labels), scoring per target subject).
import os, pickle, sys, time, warnings
import numpy as np
import torch
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import pe_cells as CE, pe_common as PC, pe_nets as N
from pe_e1 import score, OUT, NSEEDS

LRS = [float(v) for v in os.environ.get("ERM_LRS", "3e-4,1e-3,3e-3,1e-2").split(",")]   # registered grid; ERM_LRS only for the item 20 grid-sensitivity run
LAMS = [0.1, 0.3, 1.0, 3.0]


def val_auc(pp, X, y, s, val, classes):
    P = pp(X)
    return float(np.nanmean([score(y[s == v], P[s == v], classes)[0] for v in val]))


def tune_and_fit(Xtr, ytr, str_, val, mode, Xtgt, seed, lr_fixed=None):
    """Return (predict_proba, chosen setting). Tuning on the validation subjects' own capped samples (source-only in cross-dataset cells)."""
    isval = np.isin(str_, list(val)); classes = np.unique(ytr); grid = LRS if mode == "erm" else LAMS; best, bs = -1, grid[0]
    for g in grid:
        kw = dict(lr=g) if mode == "erm" else dict(lr=lr_fixed, lam=g)
        pp = N.fit(Xtr[~isval], ytr[~isval], mode=mode, Xtgt=Xtgt, seed=seed, **kw)
        a = val_auc(pp, Xtr[isval], ytr[isval], str_[isval], val, classes)
        if a > best + 1e-12: best, bs = a, g
    kw = dict(lr=bs) if mode == "erm" else dict(lr=lr_fixed, lam=bs)
    return N.fit(Xtr, ytr, mode=mode, Xtgt=Xtgt, seed=seed, **kw), bs


def run_key(cell, mode, seed):
    out = {"auc": [], "bacc": [], "setting": [], "subjects": []}
    if cell in CE.P1:
        X, y, subj, rec = CE.task(CE.P1[cell]); subs = list(np.unique(subj))
        for f, h in enumerate(subs):
            tr, te = PC.cap_indices(y, subj, h, seed, f), np.where(subj == h)[0]
            val = CE.val_split(set(subj[tr].tolist()), 10_000 + 100 * seed + f)
            pp, g = tune_and_fit(np.asarray(X[tr]), y[tr], subj[tr], val, "erm", None, seed)
            a, b = score(y[te], pp(np.asarray(X[te])), np.unique(y[tr])); out["auc"].append(a); out["bacc"].append(b); out["setting"].append(g); out["subjects"].append(h)
    else:
        src, tgt = CE.P2[cell]; Xs, ys, ss, _ = CE.task(src); Xt, yt, st, _ = CE.task(tgt)
        tr = PC.cap_indices(ys, ss, None, seed, 0); val = CE.val_split(set(ss[tr].tolist()), 20_000 + seed)
        Xtr, ytr, str_ = np.asarray(Xs[tr]), ys[tr], ss[tr]
        if mode == "erm":
            pp, g = tune_and_fit(Xtr, ytr, str_, val, "erm", None, seed)
        else:
            _, lr = tune_and_fit(Xtr, ytr, str_, val, "erm", None, seed)                     # ERM learning rate for this cell and seed
            tidx = PC.cap_indices(yt, st, None, seed, 1); pp, g = tune_and_fit(Xtr, ytr, str_, val, mode, np.asarray(Xt[tidx]), seed, lr_fixed=lr)
        classes = np.unique(ytr)
        for h in np.unique(st):
            te = np.where(st == h)[0]; a, b = score(yt[te], pp(np.asarray(Xt[te])), classes)
            out["auc"].append(a); out["bacc"].append(b); out["setting"].append(g); out["subjects"].append(h)
    return {k: (np.array(v) if k != "subjects" else v) for k, v in out.items()}


if __name__ == "__main__":
    tag, modes = sys.argv[1], sys.argv[2].split(","); cells = sys.argv[3].split(",") if len(sys.argv) > 3 else CE.ALL_CELLS
    path = os.path.join(OUT, f"eegnet_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for cell in cells:
        for mode in modes:
            if mode != "erm" and cell not in ("C1", "C2"): continue
            for seed in range(NSEEDS):
                key = (cell, mode, seed)
                if key in done: continue
                t0 = time.time(); done[key] = run_key(*key)
                pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
                print(key, "done in %.0fs  AUC %.3f" % (time.time() - t0, np.nanmean(done[key]["auc"])), flush=True)
