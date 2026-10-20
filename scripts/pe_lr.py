# One place for every logistic-regression fit in Phase E: the SAME converged L-BFGS settings (tol 1e-8, max_iter 20000), per-fit iteration/convergence logging,
# BLAS thread-count logging, and the standing non-convergence rule (PHASE_E_implementation_notes.md item 14): retry the fit ONCE at a different BLAS thread count with
# identical solver settings and the identical starting point; accept the retry only if it converges at tol 1e-8 with no warning; if it also fails, stop and escalate.
import warnings
import numpy as np
from scipy.special import expit, softmax
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_info, threadpool_limits

TOL, MAX_ITER = 1e-8, 20000
FITLOG = []
RETRIES = []


class NonConvergence(RuntimeError):
    pass


def new_lr(C, warm_start=False):
    return LogisticRegression(C=C, max_iter=MAX_ITER, tol=TOL, class_weight="balanced", warm_start=warm_start)


def blas_threads():
    n = [i["num_threads"] for i in threadpool_info() if i["user_api"] == "blas"]
    return int(max(n)) if n else 1


def final_gradient(clf, X, y):
    """max |gradient| of the sklearn objective on sklearn's own (sample-weight-normalized) scale, at the fitted coef_/intercept_; compare with tol."""
    classes = clf.classes_; k = len(classes); yi = np.searchsorted(classes, y); cnt = np.bincount(yi, minlength=k)
    s = (len(yi) / (k * cnt))[yi]; C = clf.C; W, b = clf.coef_, clf.intercept_
    if k == 2:
        r = s * (expit(X @ W[0] + b[0]) - yi); gW = C * (X.T @ r) + W[0]; gb = C * r.sum(); return float(max(np.abs(gW).max(), abs(gb)) / (C * s.sum()))
    P = softmax(X @ W.T + b, axis=1); P[np.arange(len(yi)), yi] -= 1.0; R = s[:, None] * P
    gW = C * (R.T @ X) + W; gb = C * R.sum(0); return float(max(np.abs(gW).max(), np.abs(gb).max()) / (C * s.sum()))


def _attempt(clf, X, y):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        clf.fit(X, y)
    n_it = int(np.max(clf.n_iter_)); bad = [str(x.message) for x in w if issubclass(x.category, ConvergenceWarning)]
    return (not bad and n_it < clf.max_iter), n_it, bad


def fit_lr(clf, X, y, tag=""):
    init = (clf.coef_.copy(), clf.intercept_.copy()) if clf.warm_start and hasattr(clf, "coef_") else None
    t1 = blas_threads(); ok, n1, bad1 = _attempt(clf, X, y)
    if ok:
        FITLOG.append((tag, n1, True, t1)); return clf
    g1 = final_gradient(clf, X, y); t2 = 6 if t1 != 6 else 10
    if init is not None:
        clf.coef_, clf.intercept_ = init                        # identical starting point for the retry
    ws = clf.warm_start
    if init is None:
        clf.set_params(warm_start=False)                         # cold start again (the failed iterate must not be reused)
    with threadpool_limits(limits=t2, user_api="blas"):
        ok2, n2, bad2 = _attempt(clf, X, y)
    clf.set_params(warm_start=ws)
    g2 = final_gradient(clf, X, y)
    RETRIES.append(dict(tag=tag, attempt1=dict(blas_threads=t1, iterations=n1, final_gradient=g1, warning=(bad1[0].splitlines()[0] if bad1 else f"hit max_iter {clf.max_iter}")),
                        attempt2=dict(blas_threads=t2, iterations=n2, final_gradient=g2, converged=bool(ok2))))
    if not ok2:
        raise NonConvergence(f"logistic-regression fit did not converge ({tag}); retry at {t2} BLAS threads also failed. attempts: {RETRIES[-1]}")
    FITLOG.append((tag, n2, True, t2)); return clf


def log_external(tag, n_it, converged, msg=""):
    """for solvers outside sklearn (the P3 adapter)"""
    FITLOG.append((tag, int(n_it), bool(converged), blas_threads()))
    if not converged:
        raise NonConvergence(f"{tag}: {msg}")


def drain():
    """summary of the fits since the last call (stored with each result: iterations, BLAS threads, retries), then clear the logs"""
    its = [f[1] for f in FITLOG]; thr = sorted({f[3] for f in FITLOG})
    s = dict(n_fits=len(FITLOG), max_iter_seen=max(its) if its else 0, mean_iter=float(np.mean(its)) if its else 0.0, n_nonconverged=0, blas_threads=thr or [blas_threads()], n_retries=len(RETRIES), retries=list(RETRIES))
    FITLOG.clear(); RETRIES.clear()
    return s
