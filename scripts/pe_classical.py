# Phase E: classical views (A0) and A1 variants. Methods (cell, method, seed):
#   A0: spectral (RBF-SVM), riem (tangent space + LR), csp (CSP6 + LDA)
#   A1: ea_spectral? no -- A1 = ea_riem, ea_csp, recenter_riem (probe-only ablation), and ea_<fm> (Euclidean alignment before a frozen FM probe, pretrained arm)
# Same fold/validation/tuning machinery as pe_e1 (C over {0.01,0.1,1,10} for SVM and LR; CSP/EA/re-centering untuned). Resumable.
import os, pickle, sys, time, warnings
import numpy as np
import torch
from mne.decoding import CSP
from pyriemann.estimation import Covariances
from pyriemann.tangentspace import TangentSpace
from pyriemann.utils.mean import mean_covariance
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_a1, pe_cells as CE, pe_common as PC, pe_lr
from pe_e1 import score, OUT, NSEEDS
from stage1_classify_gate2p import spectral_features

CACHE = os.path.join(os.path.dirname(__file__), "..", "data", "pe_cache"); os.makedirs(CACHE, exist_ok=True)
_unit = {}
CSP_FALLBACKS = []


def unit_transforms(t):
    """Per-subject EA matrix W (ch x ch) and re-centering matrix M^{-1/2}, from ALL of the subject's epochs (unlabeled use); units must contain all classes (checked)."""
    if t in _unit:
        return _unit[t]
    fn = os.path.join(CACHE, f"unit_{t}.pkl")
    if os.path.exists(fn):
        _unit[t] = pickle.load(open(fn, "rb")); return _unit[t]
    X, y, subj, rec = CE.task(t); classes = np.unique(y); out = {}
    for s in np.unique(subj):
        idx = np.where(subj == s)[0]; Xs = np.asarray(X[idx]).astype(np.float64); pe_a1.check_unit(y[idx], classes)
        R = np.mean(np.einsum("nit,njt->nij", Xs, Xs) / Xs.shape[2], axis=0)
        Cs = Covariances(estimator="oas").transform(Xs); M = mean_covariance(Cs, metric="riem")
        out[s] = (pe_a1._inv_sqrt(R), pe_a1._inv_sqrt(M))
    pickle.dump(out, open(fn, "wb")); _unit[t] = out
    return out


class View:
    """Fits on training epochs; features -> classifier. kind: spectral | riem | csp. align: None | 'ea' | 'recenter'."""
    def __init__(self, kind, C=1.0):
        self.kind, self.C = kind, C

    def fit(self, Xtr, ytr, Ctr_unit=None):
        k = self.kind; self.classes = np.unique(ytr)
        if k == "spectral":
            F = spectral_features(Xtr, 128.0); self.sc = StandardScaler().fit(F); self.clf = SVC(kernel="rbf", probability=True, C=self.C, gamma="scale", class_weight="balanced", random_state=0).fit(self.sc.transform(F), ytr)
        elif k == "riem":
            Cv = Ctr_unit if Ctr_unit is not None else Covariances(estimator="oas").transform(Xtr)
            self.ts = TangentSpace().fit(Cv); F = self.ts.transform(Cv); self.sc = StandardScaler().fit(F)
            self.clf = pe_lr.fit_lr(pe_lr.new_lr(self.C), self.sc.transform(F), ytr, "riem")
        else:
            try:
                self.csp = CSP(n_components=6, log=True).fit(Xtr, ytr)
            except np.linalg.LinAlgError:                      # class covariance numerically singular (rank-deficient after average reference): tiny diagonal loading, counted and logged
                CSP_FALLBACKS.append(1); self.csp = CSP(n_components=6, log=True, reg=1e-6).fit(Xtr, ytr)
            self.clf = LinearDiscriminantAnalysis().fit(self.csp.transform(Xtr), ytr)
        return self

    def proba(self, Xte, Cte=None):
        k = self.kind
        if k == "spectral": return self.clf.predict_proba(self.sc.transform(spectral_features(Xte, 128.0)))
        if k == "riem":
            Cv = Cte if Cte is not None else Covariances(estimator="oas").transform(Xte)
            return self.clf.predict_proba(self.sc.transform(self.ts.transform(Cv)))
        return self.clf.predict_proba(self.csp.transform(Xte))


def tune(kind, Xtr, ytr, subj_tr, val, Ctr=None):
    """-> (chosen C, best mean per-subject validation AUC). The validation AUC is also the view-selection criterion for 'the best classical view' in F1/F2 (source/training validation subjects only)."""
    isval = np.isin(subj_tr, list(val)); best, bestC = -1, CE.CGRID[0]
    for C in ([1.0] if kind == "csp" else CE.CGRID):
        v = View(kind, C).fit(Xtr[~isval], ytr[~isval], None if Ctr is None else Ctr[~isval]); P = v.proba(Xtr[isval], None if Ctr is None else Ctr[isval])
        a = np.nanmean([score(ytr[isval][subj_tr[isval] == s], P[subj_tr[isval] == s], v.classes)[0] for s in val])
        if a > best + 1e-12: best, bestC = a, C
    return bestC, best


def aligned(Xrows, subj_rows, t, how):
    """Apply per-subject Euclidean alignment (rows are float32 volts; output float64)."""
    W = unit_transforms(t); out = np.empty(Xrows.shape, dtype=np.float64)
    for s in np.unique(subj_rows):
        m = subj_rows == s; out[m] = np.einsum("ij,njt->nit", W[s][0], Xrows[m].astype(np.float64))
    return out


def covs_recentered(Xrows, subj_rows, t):
    W = unit_transforms(t); Cv = Covariances(estimator="oas").transform(Xrows.astype(np.float64)); out = np.empty_like(Cv)
    for s in np.unique(subj_rows):
        m = subj_rows == s; Wm = W[s][1]; out[m] = np.einsum("ij,njk,kl->nil", Wm, Cv[m], Wm.T)
    return out


def method_parts(method):
    """-> (view kind or FM name, alignment)"""
    if method in ("spectral", "riem", "csp"): return method, None
    if method == "ea_riem": return "riem", "ea"
    if method == "ea_csp": return "csp", "ea"
    if method == "recenter_riem": return "riem", "recenter"
    if method.startswith("ea_"): return method[3:], "ea"   # ea_<fm>
    raise ValueError(method)


def run_key(cell, method, seed):
    kind, how = method_parts(method); fm_mode = kind in A.MODELS
    if fm_mode:
        nat = A.FM(kind, True, seed, "native"); pool = CE.PRIMARY_POOL[kind]
    folds = []
    if cell in CE.P1:
        t = CE.P1[cell]; X, y, subj, rec = CE.task(t); subs = list(np.unique(subj))
        for f, h in enumerate(subs): folds.append((t, t, PC.cap_indices(y, subj, h, seed, f), np.where(subj == h)[0], [h], 10_000 + 100 * seed + f))
    else:
        src, tgt = CE.P2[cell]; Xs, ys, ss, rs = CE.task(src); folds.append((src, tgt, PC.cap_indices(ys, ss, None, seed, 0), None, None, 20_000 + seed))
    out = {"auc": [], "bacc": [], "C": [], "subjects": [], "val": []}
    for (ts_, tt_, tr, te, hs, vseed) in folds:
        Xs, ys, ss, _ = CE.task(ts_); Xtr = np.asarray(Xs[tr]); ytr, str_ = ys[tr], ss[tr]
        val = CE.val_split(set(str_.tolist()), vseed)
        if how == "ea": Xtr = aligned(Xtr, str_, ts_, how)
        Ctr = covs_recentered(Xtr, str_, ts_) if how == "recenter" else None
        if fm_mode:
            scale = float(np.sqrt(np.mean(np.asarray(Xs[tr]).astype(np.float64) ** 2)))          # EA output is unit-scale: restore the source amplitude scale
            Xtr_in = Xtr * scale; nat.fit_norm(Xtr_in); Etr = nat.embed(Xtr_in)[1 if pool == "flat" else 0]
            from pe_e1 import tune_C, fit_probe, proba
            C = tune_C(Etr, ytr, str_, val); mdl = fit_probe(Etr, ytr, C); classes = mdl[1].classes_
        else:
            C, vbest = tune(kind, Xtr, ytr, str_, val, Ctr); mdl = View(kind, C).fit(Xtr, ytr, Ctr); classes = mdl.classes; out["val"].append(vbest)
        targets = [(h, np.where(CE.task(tt_)[2] == h)[0]) for h in (hs if hs is not None else np.unique(CE.task(tt_)[2]))] if te is None else [(hs[0], te)]
        Xt_all, yt_all, st_all, _ = CE.task(tt_)
        for h, rows in targets:
            Xte = np.asarray(Xt_all[rows]); sh = st_all[rows]
            if how == "ea": Xte = aligned(Xte, sh, tt_, how)
            if fm_mode:
                Ete = nat.embed(Xte * scale)[1 if pool == "flat" else 0]; P = proba(mdl, Ete)
            else:
                P = mdl.proba(Xte, covs_recentered(Xte, sh, tt_) if how == "recenter" else None)
            a, b = score(yt_all[rows], P, classes); out["auc"].append(a); out["bacc"].append(b); out["C"].append(C); out["subjects"].append(h)
    res = {k: (np.array(v) if k != "subjects" else v) for k, v in out.items()}
    res["_fitlog"] = pe_lr.drain(); res["_csp_fallbacks"] = len(CSP_FALLBACKS); CSP_FALLBACKS.clear()
    return res


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "6")))
    tag, methods = sys.argv[1], sys.argv[2].split(","); cells = sys.argv[3].split(",") if len(sys.argv) > 3 else CE.ALL_CELLS
    path = os.path.join(OUT, f"classical_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for cell in cells:
        for method in methods:
            if method_parts(method)[1] is not None and cell not in ("C1", "C2"):
                continue                                     # A1 methods only in the primary cross-dataset cells
            for seed in range(NSEEDS):
                key = (cell, method, seed)
                if key in done: continue
                t0 = time.time(); done[key] = run_key(*key)
                pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
                print(key, "done in %.0fs  AUC %.3f" % (time.time() - t0, np.nanmean(done[key]["auc"])), flush=True)
