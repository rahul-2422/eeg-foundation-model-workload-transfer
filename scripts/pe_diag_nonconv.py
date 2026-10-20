# Diagnosis only (no setting changed): locate the failing fit ('C4','cbramod','pre',2) under the same thread configuration as the pipeline, then characterize it.
import sys, time, warnings, numpy as np
warnings.filterwarnings("ignore")
sys.path.insert(0, "scripts")
import fm_adapter as A, pe_cells as CE, pe_common as PC, pe_lr, pe_e1 as E
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from scipy.special import expit, logsumexp
cell, model, seed = "C4", "cbramod", 2
X, y, subj, rec = CE.task(CE.P1[cell]); subs = list(np.unique(subj)); fm = A.FM(model, True, seed, "native")
for f, h in enumerate(subs):
    tr = PC.cap_indices(y, subj, h, seed, f); Xtr = np.asarray(X[tr]); fm.fit_norm(Xtr.astype(np.float64)); Etr = fm.embed(Xtr)[1]
    val = CE.val_split(set(subj[tr].tolist()), 10_000 + 100 * seed + f); isval = np.isin(subj[tr], list(val))
    sc = StandardScaler().fit(Etr[~isval]); A_ = sc.transform(Etr[~isval]); B_ = sc.transform(Etr[isval]); yy = y[tr][~isval]
    clf = pe_lr.new_lr(0.01, warm_start=True)
    try:
        pe_lr.fit_lr(clf, A_, yy, "tune C=0.01")
    except pe_lr.NonConvergence as e:
        print(f"FAILING FOLD f={f} held-out subject {h}; feature dim {A_.shape[1]}; inner-train samples {A_.shape[0]} (class counts {np.bincount(yy).tolist()}); validation samples {B_.shape[0]} from {len(val)} subjects; total capped training sample {len(tr)}; message: {str(e)[:70]}")
        w, b = clf.coef_[0], clf.intercept_[0]; n_it = int(clf.n_iter_[0])
        s = (len(yy) / (2 * np.bincount(yy)))[yy]; z = A_ @ w + b; ys = 2 * yy - 1
        g_w = (A_.T @ (s * (-ys * expit(-ys * z)))) * 0.01 + w; g_b = 0.01 * (s * (-ys * expit(-ys * z))).sum()
        scale = 0.01 * s.sum(); print(f"  iterations used {n_it}; final gradient (max abs, sample-weight-normalized scale as sklearn's gtol) = {max(np.abs(g_w).max(), abs(g_b)) / scale:.2e} (requested tol 1e-8)")
        print("  solver: sklearn LogisticRegression lbfgs (scipy L-BFGS-B), tol 1e-8, max_iter 20000, maxls 50 (sklearn default), class_weight balanced, warm_start for the C grid")
        for tol in (1e-7, 1e-6):
            c2 = LogisticRegression(C=0.01, max_iter=20000, tol=tol, class_weight="balanced"); 
            with warnings.catch_warnings(record=True) as ww:
                warnings.simplefilter("always"); c2.fit(A_, yy)
            print(f"  same fit with tol {tol:g}: n_iter {int(c2.n_iter_[0])}, convergence warnings {len(ww)}")
        # validation AUC of each C candidate using a tol-1e-7 fallback ONLY for the failing candidate (information only; nothing is used downstream)
        yv = y[tr][isval]; sv = subj[tr][isval]
        for C in CE.CGRID:
            c3 = LogisticRegression(C=C, max_iter=20000, tol=1e-8, class_weight="balanced")
            with warnings.catch_warnings(record=True) as ww:
                warnings.simplefilter("always"); c3.fit(A_, yy)
            tol_used = 1e-8
            if ww:
                c3 = LogisticRegression(C=C, max_iter=20000, tol=1e-7, class_weight="balanced"); c3.fit(A_, yy); tol_used = 1e-7
            P = c3.predict_proba(B_); a = np.nanmean([E.score(yv[sv == v], P[sv == v], c3.classes_)[0] for v in val])
            print(f"  C={C:<5g} mean per-subject validation AUC {a:.4f}  (tol used {tol_used:g}, n_iter {int(c3.n_iter_[0])})")
        break
else:
    print("no failure found with this thread configuration")
