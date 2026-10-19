# Phase E E2: P3 label efficiency for frozen probes (family F4), COG-BCI targets C2 (STEW -> COG-BCI), C3 (MATB 3-class, other-subject base), D1 (COG-BCI extreme, other-subject base).
# Adapter = logistic regression fitted on the k labeled support samples per class with the L2 penalty centred on the base (source) probe weights:
#   min_{W,b} C_a * sum_i s_i loss_i + 0.5 ||W - W0||^2   (features standardized with the SOURCE scaler); C_a tuned on SOURCE validation subjects acting as pseudo-targets.
# Controls: population reference (k = 0), exchanged adapter (the adapter fitted on ANOTHER target subject's support applied to this subject), target-only (same objective centred on 0).
# Support = first k epochs per class in recording order, round-robin over the subject's recordings of that class in the support sessions; query = a later session (primary: support sessions 1-2, query session 3; secondary: support session 1, query session 2, k <= 20).
import os, pickle, sys, time, warnings
import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_cells as CE, pe_common as PC, pe_lr
from pe_e1 import score, fit_probe, tune_C, OUT, NSEEDS

KS = [5, 10, 20, 50]
CA = [0.01, 0.1, 1.0, 10.0]


def adapt(W0, b0, Es, ys_idx, Ca, k):
    """Es (m,d) standardized support features, ys_idx in 0..k-1. W0 (d,ncol), b0 (ncol,). Returns (W,b)."""
    X = torch.as_tensor(Es, dtype=torch.float64); y = torch.as_tensor(ys_idx)
    cnt = np.bincount(ys_idx, minlength=k); s = torch.as_tensor(len(ys_idx) / (k * np.maximum(cnt, 1)), dtype=torch.float64)[y]
    W0t = torch.as_tensor(W0, dtype=torch.float64); W = W0t.clone().requires_grad_(True); b = torch.as_tensor(b0, dtype=torch.float64).clone().requires_grad_(True)
    ysign = (2 * y - 1).to(torch.float64)
    MAXIT = 2000
    opt = torch.optim.LBFGS([W, b], lr=1.0, max_iter=MAXIT, history_size=20, tolerance_grad=1e-9, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); z = X @ W + b
        loss = (s * torch.nn.functional.softplus(-ysign * z[:, 0])).sum() if k == 2 else (s * (torch.logsumexp(z, 1) - z.gather(1, y[:, None])[:, 0])).sum()
        obj = Ca * loss + 0.5 * ((W - W0t) ** 2).sum(); obj.backward(); return obj
    opt.step(closure)
    n_it = opt.state[opt._params[0]]["n_iter"]; pe_lr.log_external("adapter", n_it, n_it < MAXIT, f"hit max_iter {MAXIT}")
    return W.detach().numpy(), b.detach().numpy()


def predict(Eq, sc, W, b, k):
    z = sc.transform(Eq) @ W + b
    if k == 2:
        p = 1 / (1 + np.exp(-z[:, 0])); return np.stack([1 - p, p], 1)
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)


def support_idx(y, rec, kper, sessions):
    """rec = session*10 + recording index. First kper epochs per class, round-robin over that class's recordings in `sessions`, each in time (store) order."""
    out = []
    for c in np.unique(y):
        srcs = [np.where((y == c) & (rec == r))[0] for r in sorted(set(rec[y == c].tolist())) if r // 10 in sessions]
        pos = [0] * len(srcs); take = []
        while len(take) < kper and any(p < len(s) for p, s in zip(pos, srcs)):
            for i, s in enumerate(srcs):
                if pos[i] < len(s) and len(take) < kper:
                    take.append(s[pos[i]]); pos[i] += 1
        out.append(np.array(take, dtype=int))
    return np.concatenate(out)


def run_key(cell, model, init, seed, e1):
    pretrained = init == "pre"; fm = A.FM(model, pretrained, seed, "native"); pool = CE.PRIMARY_POOL[model]; col = 0 if pool == "mean" else 1
    tgt_task = {"C2": "T3", "C3": "T1", "D1": "T3"}[cell]; Xt, yt, st, rt = CE.task(tgt_task); tsubs = list(np.unique(st)); k = len(np.unique(yt))
    e1key = (cell, model, init, seed); Cs = e1[e1key]["prim"]["C"]
    if cell == "C2":
        Xs, ys, ss, _ = CE.task("T2"); trs = PC.cap_indices(ys, ss, None, seed, 0)
    res = {sp: {kk: {"adapt": [], "exch": [], "tonly": []} for kk in [0] + KS} for sp in ("A", "B")}
    emb_cache, adapters = {}, {}
    for f, h in enumerate(tsubs):
        if cell == "C2":
            Xtr, ytr, str_ = np.asarray(Xs[trs]), ys[trs], ss[trs]; C = Cs[0]
        else:
            tr = PC.cap_indices(yt, st, h, seed, f); Xtr, ytr, str_ = np.asarray(Xt[tr]), yt[tr], st[tr]; C = Cs[f]
        fm.fit_norm(Xtr.astype(np.float64)); Etr = fm.embed(Xtr)[col]
        sc, clf = fit_probe(Etr, ytr, C); classes = clf.classes_
        W0 = (clf.coef_.T if k > 2 else clf.coef_.T); b0 = clf.intercept_.copy()
        # adapter regularization chosen on SOURCE validation subjects as pseudo-targets (base refit without them)
        val = sorted(CE.val_split(set(str_.tolist()), 30_000 + 100 * seed + f))
        isval = np.isin(str_, val); sc2, clf2 = fit_probe(Etr[~isval], ytr[~isval], C)
        rng = np.random.default_rng([seed, f, 99]); best, bestCa = -1, CA[0]
        for Ca in CA:
            aucs = []
            for v in val:
                rows = np.where(str_ == v)[0]; sup = np.concatenate([rng.choice(rows[ytr[rows] == c], min(20, (ytr[rows] == c).sum()), replace=False) for c in classes]); rest = np.setdiff1d(rows, sup)
                Wv, bv = adapt(clf2.coef_.T, clf2.intercept_, sc2.transform(Etr[sup]), np.searchsorted(classes, ytr[sup]), Ca, k)
                aucs.append(score(ytr[rest], predict(Etr[rest], sc2, Wv, bv, k), classes)[0])
            if np.nanmean(aucs) > best: best, bestCa = np.nanmean(aucs), Ca
        # target subject embeddings (all epochs once) and per-subject support/query
        for hh in (h, tsubs[(f + 1) % len(tsubs)]):
            if hh not in emb_cache:
                rows = np.where(st == hh)[0]; emb_cache[hh] = (rows, fm.embed(np.asarray(Xt[rows]))[col])
        rows, E = emb_cache[h]; yh, rech = yt[rows], rt[rows]; rows_o, E_o = emb_cache[tsubs[(f + 1) % len(tsubs)]]; yo, reco = yt[rows_o], rt[rows_o]
        for sp, sup_sess, q_sess, kk_list in (("A", (0, 1), 2, KS), ("B", (0,), 1, [5, 10, 20])):
            q = np.where(rech // 10 == q_sess)[0]; Pq = lambda W, b: predict(E[q], sc, W, b, k)
            res[sp][0]["adapt"].append(score(yh[q], Pq(W0, b0), classes)[0])
            for kk in kk_list:
                s_i = support_idx(yh, rech, kk, sup_sess); so = support_idx(yo, reco, kk, sup_sess)
                W, b = adapt(W0, b0, sc.transform(E[s_i]), np.searchsorted(classes, yh[s_i]), bestCa, k)
                Wo, bo = adapt(W0, b0, sc.transform(E_o[so]), np.searchsorted(classes, yo[so]), bestCa, k)       # another subject's adapter
                Wt, bt = adapt(np.zeros_like(W0), np.zeros_like(b0), sc.transform(E[s_i]), np.searchsorted(classes, yh[s_i]), bestCa, k)
                res[sp][kk]["adapt"].append(score(yh[q], Pq(W, b), classes)[0]); res[sp][kk]["exch"].append(score(yh[q], Pq(Wo, bo), classes)[0]); res[sp][kk]["tonly"].append(score(yh[q], Pq(Wt, bt), classes)[0])
        if f + 1 < len(tsubs): emb_cache.pop(h, None)
    out = {sp: {kk: {n: np.array(v) for n, v in d.items()} for kk, d in kd.items()} for sp, kd in res.items()}
    out["_fitlog"] = pe_lr.drain()
    return out


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "6")))
    tag, models = sys.argv[1], sys.argv[2].split(","); cells = sys.argv[3].split(",") if len(sys.argv) > 3 else ["C2", "C3", "D1"]
    e1 = {}
    for fn in ("e1_wA.pkl", "e1_wB.pkl"):
        p = os.path.join(OUT, fn)
        if os.path.exists(p): e1.update(pickle.load(open(p, "rb")))
    path = os.path.join(OUT, f"p3_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for cell in cells:
        for model in models:
            for init in ("pre", "rand"):
                for seed in range(NSEEDS):
                    key = (cell, model, init, seed)
                    if key in done or key not in e1: continue
                    t0 = time.time(); done[key] = run_key(*key, e1)
                    pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
                    r = done[key]["A"]; print(key, "done in %.0fs  k=0 %.3f  k=50 adapt %.3f exch %.3f target-only %.3f" % (time.time() - t0, np.nanmean(r[0]["adapt"]), np.nanmean(r[50]["adapt"]), np.nanmean(r[50]["exch"]), np.nanmean(r[50]["tonly"])), flush=True)
