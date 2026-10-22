# Phase E negative controls (PHASE_E_prereg.md Section 6): balanced flips (binary cells; cross-dataset: balanced within each dataset separately), within-subject recording/block permutation
# (C3, C4 and any T1/T4 side), >= 20 repetitions, pretrained arm / primary setting / seed 0, hyperparameter fixed at the value chosen on the TRUE labels (no re-tuning on permuted labels).
# Criterion |mean of repetition means - 0.5| <= 0.03. Units: fm:<model>, cls:<method>, eegnet:<mode>.
import os, pickle, sys, time, warnings
import numpy as np
import torch
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_cells as CE, pe_common as PC, pe_classical as PCL, pe_nets as N, pe_lr
from pe_e1 import score, fit_probe, proba, OUT

REPS = int(os.environ.get("REPS", "20"))
REBAL = os.environ.get("REBAL") == "1"   # supplementary rebalanced control (AMENDMENT_rebalanced_control_2026-10-22.md): D1 and D2 only


def perm(t, rep, task_data):
    X, y, subj, rec = task_data
    rng = np.random.default_rng(7000 + rep)
    if t in ("T1", "T4"):
        return PC.within_subject_perm(y, subj, rec, rng), {"within-subject": (len(np.unique(subj)), len(np.unique(subj)))}
    return PC.balanced_flip_labels(y, subj, rng, return_counts=True)


def load_hp(kind, unit, cell):
    """hyperparameters chosen on the true labels, seed 0"""
    if kind == "fm":
        r = {}
        for fn in ("e1_wA.pkl", "e1_wB.pkl"):
            p = os.path.join(OUT, fn)
            if os.path.exists(p): r.update(pickle.load(open(p, "rb")))
        return r[(cell, unit, "pre", 0)]["prim"]["C"]
    if kind == "cls":
        r = {}
        for fn in os.listdir(OUT):
            if fn.startswith("classical_") and fn.endswith(".pkl"): r.update(pickle.load(open(os.path.join(OUT, fn), "rb")))
        return r[(cell, unit, 0)]["C"]
    r = {}
    for fn in os.listdir(OUT):
        if fn.startswith("eegnet_") and fn.endswith(".pkl"): r.update(pickle.load(open(os.path.join(OUT, fn), "rb")))
    return r[(cell, unit, 0)]["setting"]


def control(cell, kind, unit):
    hp = load_hp(kind, unit, cell); seed = 0; PCL.CSP_FALLBACKS.clear()
    if cell in CE.P1:
        t = CE.P1[cell]; td = CE.task(t); X, y, subj, rec = td; subs = list(np.unique(subj))
        pk = [perm(t, r, td) for r in range(REPS)]; yps = [a for a, _ in pk]; flips = [c for _, c in pk]; acc = np.zeros((REPS, len(subs)))
        fm = A.FM(unit, True, seed, "native") if kind == "fm" else None
        for f, h in enumerate(subs):
            tr, te = PC.cap_indices(y, subj, h, seed, f), np.where(subj == h)[0]; Xtr, Xte = np.asarray(X[tr]), np.asarray(X[te])
            if kind == "fm":
                fm.fit_norm(Xtr.astype(np.float64)); col = 1 if CE.PRIMARY_POOL[unit] == "flat" else 0; Etr, Ete = fm.embed(Xtr)[col], fm.embed(Xte)[col]
            for r in range(REPS):
                yp = yps[r]; keep = np.ones(len(tr), bool); ntr = len(tr)
                if REBAL:   # remove, at random, the minimum number of majority-flip-state TRAINING subjects so that flipped and unflipped training subjects are equal in number
                    flipped = {s_: bool((yp[subj == s_] != y[subj == s_]).any()) for s_ in set(subj[tr].tolist())}
                    fl = [s_ for s_, v_ in flipped.items() if v_]; un = [s_ for s_, v_ in flipped.items() if not v_]
                    big, k_rm = (fl, len(fl) - len(un)) if len(fl) > len(un) else (un, len(un) - len(fl))
                    if k_rm > 0:
                        rmv = np.random.default_rng([r, f, 4242]).choice(sorted(big), k_rm, replace=False); keep = ~np.isin(subj[tr], rmv)
                trk = tr[keep]
                if kind == "fm":
                    mdl = fit_probe(Etr[keep], yp[trk], hp[f]); acc[r, f] = score(yp[te], proba(mdl, Ete), mdl[1].classes_)[0]
                elif kind == "cls":
                    v = PCL.View(PCL.method_parts(unit)[0], hp[f]).fit(Xtr[keep], yp[trk]); acc[r, f] = score(yp[te], v.proba(Xte), v.classes)[0]
                else:
                    pp = N.fit(Xtr[keep], yp[trk], mode="erm", lr=hp[f], seed=f); acc[r, f] = score(yp[te], pp(Xte), np.unique(yp[trk]))[0]
        return dict(reps=np.nanmean(acc, 1), flips=flips, fitlog=pe_lr.drain(), csp_fallbacks=len(PCL.CSP_FALLBACKS))
    src, tgt = CE.P2[cell]; sd, td = CE.task(src), CE.task(tgt); Xs, ys, ss, rs = sd; Xt, yt, st, rt = td
    tr = PC.cap_indices(ys, ss, None, seed, 0); Xtr = np.asarray(Xs[tr]); str_ = ss[tr]; tsubs = list(np.unique(st)); acc = np.zeros((REPS, len(tsubs)))
    psk = [perm(src, r, sd) for r in range(REPS)]; ptk = [perm(tgt, r, td) for r in range(REPS)]; ysp = [a for a, _ in psk]; ytp = [a for a, _ in ptk]; flips = [(a[1], b[1]) for a, b in zip(psk, ptk)]
    kv, how = PCL.method_parts(unit) if kind == "cls" else (unit, None)
    fm_mode = kv in A.MODELS
    rows_t = {h: np.where(st == h)[0] for h in tsubs}
    if how == "ea": Xtr = PCL.aligned(Xtr, str_, src, how)
    Ctr = PCL.covs_recentered(Xtr, str_, src) if how == "recenter" else None
    if fm_mode:
        fm = A.FM(kv, True, seed, "native"); scale = float(np.sqrt(np.mean(np.asarray(Xs[tr]).astype(np.float64) ** 2))) if how == "ea" else 1.0
        fm.fit_norm((Xtr * scale).astype(np.float64)); col = 1 if CE.PRIMARY_POOL[kv] == "flat" else 0; Etr = fm.embed(Xtr * scale)[col]
    Xte = {}
    for h in tsubs:
        x = np.asarray(Xt[rows_t[h]])
        if how == "ea": x = PCL.aligned(x, st[rows_t[h]], tgt, how)
        Xte[h] = x
    if fm_mode: Ete = {h: fm.embed(Xte[h] * scale)[col] for h in tsubs}
    if kind == "eegnet" and unit != "erm":
        erm_lr = load_hp("eegnet", "erm", cell)[0]; Xunl = np.asarray(Xt[PC.cap_indices(yt, st, None, seed, 1)])
    for r in range(REPS):
        yp = ysp[r][tr]
        if fm_mode: mdl = fit_probe(Etr, yp, hp[0])
        elif kind == "cls": mdl = PCL.View(kv, hp[0]).fit(Xtr, yp, Ctr)
        elif unit == "erm": pp = N.fit(Xtr, yp, mode="erm", lr=hp[0], seed=r)
        else: pp = N.fit(Xtr, yp, mode=unit, Xtgt=Xunl, lam=hp[0], lr=erm_lr, seed=r)
        for i, h in enumerate(tsubs):
            yh = ytp[r][rows_t[h]]
            if fm_mode: acc[r, i] = score(yh, proba(mdl, Ete[h]), mdl[1].classes_)[0]
            elif kind == "cls": acc[r, i] = score(yh, mdl.proba(Xte[h], PCL.covs_recentered(Xte[h], st[rows_t[h]], tgt) if how == "recenter" else None), mdl.classes)[0]
            else: acc[r, i] = score(yh, pp(Xte[h]), np.unique(yp))[0]
    return dict(reps=np.nanmean(acc, 1), flips=flips, fitlog=pe_lr.drain(), csp_fallbacks=len(PCL.CSP_FALLBACKS))


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "6")))
    tag, units = sys.argv[1], sys.argv[2].split(","); cells = sys.argv[3].split(",") if len(sys.argv) > 3 else CE.ALL_CELLS
    path = os.path.join(OUT, f"{'rebalanced' if REBAL else 'controls'}_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for cell in cells:
        for u in units:
            kind, name = u.split(":"); key = (cell, kind, name)
            if key in done: continue
            t0 = time.time()
            try: done[key] = control(cell, kind, name)
            except KeyError as e:
                print(key, "skipped (no main result yet)", e); continue
            pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
            r = done[key]["reps"]; print(key, "done in %.0fs  mean %.3f  rep SD %.3f  |mean-0.5| %.3f %s" % (time.time() - t0, r.mean(), r.std(ddof=1), abs(r.mean() - 0.5), "CROSS" if abs(r.mean() - 0.5) > 0.03 else ""), flush=True)
