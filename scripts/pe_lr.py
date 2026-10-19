# One place for every logistic-regression fit in Phase E: the SAME converged L-BFGS settings (tol 1e-8, max_iter 20000), per-fit iteration count and
# convergence logging, and a hard stop on any non-convergence (the pre-registered escalation: "escalate if any fit fails to converge").
import warnings
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

TOL, MAX_ITER = 1e-8, 20000
FITLOG = []


class NonConvergence(RuntimeError):
    pass


def new_lr(C, warm_start=False):
    return LogisticRegression(C=C, max_iter=MAX_ITER, tol=TOL, class_weight="balanced", warm_start=warm_start)


def fit_lr(clf, X, y, tag=""):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        clf.fit(X, y)
    n_it = int(np.max(clf.n_iter_)); bad = [str(x.message) for x in w if issubclass(x.category, ConvergenceWarning)]
    FITLOG.append((tag, n_it, not bad and n_it < clf.max_iter, "; ".join(bad)))
    if bad or n_it >= clf.max_iter:
        raise NonConvergence(f"logistic-regression fit did not converge ({tag}): n_iter={n_it}, warnings={bad}")
    return clf


def log_external(tag, n_it, converged, msg=""):
    """for solvers outside sklearn (the P3 adapter)"""
    FITLOG.append((tag, int(n_it), bool(converged), msg))
    if not converged:
        raise NonConvergence(f"{tag}: {msg}")


def drain():
    """summary of the fits since the last call (stored with each result), then clear the log"""
    n = len(FITLOG); its = [f[1] for f in FITLOG]
    s = dict(n_fits=n, max_iter_seen=max(its) if its else 0, mean_iter=float(np.mean(its)) if its else 0.0, n_nonconverged=sum(1 for f in FITLOG if not f[2]))
    FITLOG.clear()
    return s
