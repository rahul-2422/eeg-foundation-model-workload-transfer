# Phase E E1: frozen-FM linear probes (PHASE_E_prereg.md). P1 LOSO cells and P2 cross-dataset cells, pretrained and random-init arms.
# Probe = StandardScaler + L2 logistic regression (sklearn lbfgs, tol 1e-8: converged), balanced class weights, C tuned over {0.01,0.1,1,10} on a subject-disjoint
# validation split of the TRAINING subjects (source dataset only in cross-dataset cells), then refit on all training subjects. Sensitivity variants reuse that C.
# Resumable: every finished key (cell, model, init, seed) is saved.
import os, pickle, sys, time, warnings
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_cells as CE, pe_common as PC, pe_lr

OUT = os.environ.get("PE_OUT") or os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE")   # PE_OUT: sensitivity arms write elsewhere (item 20)
PRIM_ONLY = os.environ.get("E1_PRIM_ONLY") == "1"                                                          # sensitivity arm: primary setting only
NSEEDS = int(os.environ.get("NSEEDS", "3"))


def fit_probe(Etr, ytr, C, clf=None, tag="refit"):
    sc = StandardScaler().fit(Etr)
    clf = pe_lr.new_lr(C) if clf is None else clf
    pe_lr.fit_lr(clf, sc.transform(Etr), ytr, tag)
    return sc, clf


def proba(model, E):
    sc, clf = model
    return clf.predict_proba(sc.transform(E))


def score(y, P, classes):
    pres = np.unique(y)
    if len(pres) < 2:
        return float("nan"), float("nan")
    pred = classes[P.argmax(1)]
    auc = roc_auc_score(y, P[:, 1]) if len(classes) == 2 else roc_auc_score(y, P[:, [list(classes).index(c) for c in pres]], multi_class="ovr", average="macro", labels=pres)
    return float(auc), float(balanced_accuracy_score(y, pred))


def tune_C(Etr, ytr, subj_tr, val_subjects):
    """Fit on the non-validation training subjects for each C (ascending, warm-started), pick the C with the best mean per-subject validation AUC."""
    isval = np.isin(subj_tr, list(val_subjects)); classes = np.unique(ytr)
    sc = StandardScaler().fit(Etr[~isval]); A_, B_ = sc.transform(Etr[~isval]), sc.transform(Etr[isval])
    clf = pe_lr.new_lr(CE.CGRID[0], warm_start=True); best, bestC = -1, CE.CGRID[0]
    for C in CE.CGRID:
        clf.set_params(C=C); pe_lr.fit_lr(clf, A_, ytr[~isval], f"tune C={C}"); P = clf.predict_proba(B_)
        a = np.nanmean([score(ytr[isval][subj_tr[isval] == s], P[subj_tr[isval] == s], clf.classes_)[0] for s in val_subjects])
        if a > best + 1e-12:
            best, bestC = a, C
    return bestC


def embed_all(fm, X, with_attn=False):
    m, f = fm.embed(X)
    return {"mean": m, "flat": f, **({"attn": fm.embed_attn(X)} if with_attn else {})}


def variants_for(model, init):
    v = [("prim", "native", CE.PRIMARY_POOL[model]), ("alt", "native", "flat" if CE.PRIMARY_POOL[model] == "mean" else "mean"), ("ez", "epochz", CE.PRIMARY_POOL[model])]
    if model == "reve" and init == "pre":
        v.append(("attn", "native", "attn"))
    return v


def run_key(cell, model, init, seed):
    pretrained = init == "pre"
    nat = A.FM(model, pretrained, seed, "native"); ez = A.FM(model, pretrained, seed, "epochz")
    vs = variants_for(model, init)[:1] if PRIM_ONLY else variants_for(model, init); attn = model == "reve" and pretrained and not PRIM_ONLY
    res = {v[0]: {"auc": [], "bacc": [], "C": [], "subjects": []} for v in vs}
    if cell in CE.P1:
        X, y, subj, rec = CE.task(CE.P1[cell]); subs = list(np.unique(subj))
        for f, h in enumerate(subs):
            tr = PC.cap_indices(y, subj, h, seed, f); te = np.where(subj == h)[0]
            Xtr, Xte = np.asarray(X[tr]), np.asarray(X[te])
            nat.fit_norm(Xtr.astype(np.float64))
            En_tr, En_te = embed_all(nat, Xtr, attn), embed_all(nat, Xte, attn)
            Ez_tr, Ez_te = embed_all(ez, Xtr), embed_all(ez, Xte)
            val = CE.val_split(set(subj[tr].tolist()), 10_000 + 100 * seed + f)
            pool = CE.PRIMARY_POOL[model]
            C = tune_C(En_tr[pool], y[tr], subj[tr], val)
            for name, scheme, pl in vs:
                Etr, Ete = (En_tr, En_te) if scheme == "native" else (Ez_tr, Ez_te)
                mdl = fit_probe(Etr[pl], y[tr], C); auc, bacc = score(y[te], proba(mdl, Ete[pl]), mdl[1].classes_)
                res[name]["auc"].append(auc); res[name]["bacc"].append(bacc); res[name]["C"].append(C); res[name]["subjects"].append(h)
    else:
        src, tgt = CE.P2[cell]; Xs, ys, ss, rs = CE.task(src); Xt, yt, st, rt = CE.task(tgt)
        tr = PC.cap_indices(ys, ss, None, seed, 0); Xtr = np.asarray(Xs[tr])
        nat.fit_norm(Xtr.astype(np.float64))
        En_tr, Ez_tr = embed_all(nat, Xtr, attn), (embed_all(ez, Xtr) if not PRIM_ONLY else None)
        val = CE.val_split(set(ss[tr].tolist()), 20_000 + seed)                       # validation subjects: SOURCE dataset only
        pool = CE.PRIMARY_POOL[model]; C = tune_C(En_tr[pool], ys[tr], ss[tr], val)
        models = {name: fit_probe((En_tr if scheme == "native" else Ez_tr)[pl], ys[tr], C) for name, scheme, pl in vs}
        for h in np.unique(st):
            te = np.where(st == h)[0]; Xte = np.asarray(Xt[te])
            En_te, Ez_te = embed_all(nat, Xte, attn), (embed_all(ez, Xte) if not PRIM_ONLY else None)
            for name, scheme, pl in vs:
                Ete = (En_te if scheme == "native" else Ez_te)[pl]; mdl = models[name]
                auc, bacc = score(yt[te], proba(mdl, Ete), mdl[1].classes_)
                res[name]["auc"].append(auc); res[name]["bacc"].append(bacc); res[name]["C"].append(C); res[name]["subjects"].append(h)
    out = {k: {kk: np.array(vv) if kk != "subjects" else vv for kk, vv in v.items()} for k, v in res.items()}
    out["_fitlog"] = pe_lr.drain()
    return out


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "6")))
    tag, models = sys.argv[1], sys.argv[2].split(",")
    cells = sys.argv[3].split(",") if len(sys.argv) > 3 else CE.ALL_CELLS
    path = os.path.join(OUT, f"e1_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for cell in cells:
        for model in models:
            for init in os.environ.get("INITS", "pre,rand").split(","):
                for seed in range(NSEEDS):
                    key = (cell, model, init, seed)
                    if key in done:
                        continue
                    t0 = time.time(); done[key] = run_key(*key)
                    pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
                    r = done[key]["prim"]; fl = done[key]["_fitlog"]; print(f"{key} done in {time.time()-t0:.0f}s  primary AUC {np.nanmean(r['auc']):.3f}  C chosen {sorted(set(r['C'].tolist()))}  fits {fl['n_fits']} max iter {fl['max_iter_seen']} non-converged {fl['n_nonconverged']}", flush=True)
