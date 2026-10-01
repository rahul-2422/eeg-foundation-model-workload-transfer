# SCDA (Semi-Supervised Cross-Task Domain Adaptation), Wang et al. 2024, IEEE JBHI 28(12):7032-7039,
# Section II.C, Algorithm/Eqs 1-10. Verified against the actual paper text (not
# training memory) - see PROGRESS.md, Blocker B3 for the Q_Y/Q_c derivation (cross-checked against
# Du et al. 2021's Eq. 6 and the CDEM reference implementation, github.com/yuntaodu/CDEM).
#
# beta/delta have no stated value in Wang et al. or its cited sources - caller must supply them
# (PROGRESS.md, Blocker B3's resulting action: grid-search, report closest match to 96.61%/90.98%).
#
# M/Q_Y/Q_c/L are only ever used as X.T @ (.) @ X (a d x d result, d=20 post-PCA) - never on their
# own. Naively materializing them as n x n matrices (n = n_source + n_calibration) is fine for a
# handful of subjects but becomes infeasible for the full LOSO ablation grid: pooling ~28 source
# subjects' epochs gives n in the tens of thousands, and an n x n float64 matrix at n=28,000 is
# ~6GB - completely impractical when several such matrices are built repeatedly across a grid
# search. Each matrix has closed-form class-mean/scatter structure (standard LDA-style identities)
# that gives the exact same X.T @ (.) @ X result in O(n*d + n*d^2) instead of O(n^2) - see
# _contracted_* below. Verified numerically identical to the naive O(n^2) construction (kept as
# _dense_* for that check) in _demo() before relying on it for anything real.
import numpy as np
from scipy.linalg import eigh


def _class_means(X, y, classes):
    return {c: X[y == c].mean(axis=0) for c in classes if np.any(y == c)}


def _contracted_M(X_s, y_s, X_cal, y_cal, classes):
    """X.T @ M @ X in closed form: M = sum_c e_c e_c.T with e_c[i] = 1/n_s,c (source, class c) or
    -1/n_cal,c (calibration, class c); X.T @ e_c = mu_s,c - mu_cal,c."""
    mu_s = _class_means(X_s, y_s, classes)
    mu_cal = _class_means(X_cal, y_cal, classes)
    d = X_s.shape[1]
    out = np.zeros((d, d))
    for c in classes:
        if c not in mu_s or c not in mu_cal:
            continue
        v = mu_s[c] - mu_cal[c]
        out += np.outer(v, v)
    return out


def _within_class_scatter(X, y, classes, normalize):
    """sum_c sum_{i in c} (x_i - mu_c)(x_i - mu_c).T - the standard LDA within-class scatter
    matrix, computed directly on centered per-class data (numerically preferable to the
    S_c - n_c*mu_c@mu_c.T identity, same result). If normalize, each class's contribution is
    divided by n_c (see _contracted_Qy's docstring for why)."""
    d = X.shape[1]
    out = np.zeros((d, d))
    for c in classes:
        Xc = X[y == c]
        n_c = len(Xc)
        if n_c == 0:
            continue
        centered = Xc - Xc.mean(axis=0)
        term = centered.T @ centered
        out += term / n_c if normalize else term
    return out


def _contracted_Qy(X_s, y_s, X_cal, y_cal, classes):
    """X.T @ Q_Y @ X: block-diagonal within-class scatter, source and calibration blocks summed
    independently (no cross terms - see build docstring history in PROGRESS.md, Blocker B3).

    Normalized by n_c per class/domain, same reasoning as _contracted_L: Du et al.'s own Eq. 6
    (which Wang et al. borrow for Q_Y/Q_c, per B3) is a raw, unnormalized sum over samples - O(n_c)
    - unlike Wang's own M, which is explicitly built to stay O(1) (PROGRESS.md, Blocker B4). Measured
    directly: after fixing L alone, Q_Y became the new dominant term (~1.5e5 vs. M's ~30-60 at
    n~1000), confirming B4's own resulting action anticipated exactly this ("if Q_Y/Q_c, also
    unnormalized, still need their own correction"). Applying the same per-class 1/n_c
    normalization extends that already-adopted principle consistently rather than introducing a
    new one."""
    return (
        _within_class_scatter(X_s, y_s, classes, normalize=True)
        + _within_class_scatter(X_cal, y_cal, classes, normalize=True)
    )


def _contracted_Qc(X_s, y_s, X_cal, y_cal, classes):
    """X.T @ Q_c @ X: within each domain, (mu_c - mu_rest) @ (mu_c - mu_rest).T per class, summed
    over classes and domains (block-diagonal, same no-cross-term scope as Q_Y).

    Du et al.'s Eq. 6 sums an identical per-sample term n_c times (once per sample in class c),
    equivalent to the n_c* prefactor this function had before - itself already O(1) per term
    (difference of means) but scaled up to O(n_c) by that summation, same asymmetry as Q_Y/L.
    Dropping the prefactor (equivalently, dividing by n_c) applies the same normalization."""
    d = X_s.shape[1]
    out = np.zeros((d, d))
    for X, y in ((X_s, y_s), (X_cal, y_cal)):
        for c in classes:
            idx_c, idx_rest = y == c, y != c
            if idx_c.sum() == 0 or idx_rest.sum() == 0:
                continue
            v = X[idx_c].mean(axis=0) - X[idx_rest].mean(axis=0)
            out += np.outer(v, v)
    return out


def _contracted_L(X_s, y_s, X_cal, y_cal, classes):
    """X.T @ L @ X where L = B - W, W_ij = 1/n_c^2 for same-class pairs i,j (regardless of domain -
    this one DOES have cross terms, unlike Q_Y/Q_c), 0 otherwise.

    Wang et al.'s own Eq. (6) literally states W_ij=1 (unnormalized), which makes L scale with
    n_c^2 (raw same-class PAIR count) while their own Eq. (2) explicitly normalizes M by 1/n_c^2
    so it stays an O(1), sample-count-independent quantity (a bounded squared mean-difference).
    That asymmetry is the confirmed, primary-source-verified root cause of L structurally
    dominating the objective at any realistic sample count, making beta/delta provably unable to
    influence the fit (PROGRESS.md, Blocker B4). Renormalizing W by 1/n_c^2 - applying Wang's own
    stated convention for M consistently to L, which their literal Eq. (6) omits to do - is the
    project's adopted, documented deviation (B4's resulting action), preferred over an arbitrary
    grid-searched eta coefficient since it's derived from the paper's own normalization logic
    rather than an unexplained free parameter.

    Closed form: with W_ij=1/n_c^2, X.T@D@X = sum_c (1/n_c)*S_c and X.T@W@X = sum_c mu_c@mu_c.T,
    so X.T@L@X = sum_c (1/n_c)*(S_c - n_c*mu_c@mu_c.T) = sum_c (1/n_c)*Sw_c - the per-class
    within-class scatter now normalized by n_c instead of multiplied by it, matching the
    averaged/intensive (not raw-summed) scale of M."""
    X = np.vstack([X_s, X_cal])
    y = np.concatenate([y_s, y_cal])
    d = X.shape[1]
    out = np.zeros((d, d))
    for c in classes:
        Xc = X[y == c]
        n_c = len(Xc)
        if n_c == 0:
            continue
        centered = Xc - Xc.mean(axis=0)
        out += (centered.T @ centered) / n_c
    return out


def _contracted_H(X_s, X_cal):
    """X.T @ H @ X where H = I - (1/n)*ones(n,n): equals the (uncentered) total scatter around the
    grand mean, i.e. the standard centered Gram matrix - X.T @ H @ X = sum_i (x_i-mu)(x_i-mu).T."""
    X = np.vstack([X_s, X_cal])
    centered = X - X.mean(axis=0)
    return centered.T @ centered


# --- Dense (O(n^2)) reference versions, kept only for the numerical-equivalence self-check. ---

def _dense_M(y_s, y_cal, classes):
    n_s, n_cal = len(y_s), len(y_cal)
    n = n_s + n_cal
    M = np.zeros((n, n))
    for c in classes:
        idx_s, idx_cal = np.where(y_s == c)[0], np.where(y_cal == c)[0]
        if len(idx_s) == 0 or len(idx_cal) == 0:
            continue
        e = np.zeros(n)
        e[idx_s] = 1.0 / len(idx_s)
        e[n_s + idx_cal] = -1.0 / len(idx_cal)
        M += np.outer(e, e)
    return M


def _dense_Qy_Qc(y_s, y_cal, classes):
    """Both normalized by 1/n_c per class (see _contracted_Qy/_contracted_Qc's docstrings)."""
    n_s, n_cal = len(y_s), len(y_cal)
    n = n_s + n_cal
    Qy = np.zeros((n, n))
    Qc = np.zeros((n, n))

    for labels, off in ((y_s, 0), (y_cal, n_s)):
        for c in classes:
            idx_c, idx_rest = np.where(labels == c)[0], np.where(labels != c)[0]
            n_c = len(idx_c)
            if n_c == 0:
                continue

            # Qy: (1/n_c) * (I_c - E_c), E_c[i,j] = 1/n_c for i,j both in class c.
            indicator = np.zeros(n)
            indicator[off + idx_c] = 1.0
            E_c = np.outer(indicator, indicator) / n_c
            I_c = np.zeros((n, n))
            I_c[np.ix_(off + idx_c, off + idx_c)] = np.eye(n_c)
            Qy += (I_c - E_c) / n_c

            if len(idx_rest) == 0:
                continue
            # Qc: outer(e, e), no n_c prefactor (dropped - see _contracted_Qc's docstring).
            e = np.zeros(n)
            e[off + idx_c] = 1.0 / n_c
            e[off + idx_rest] = -1.0 / len(idx_rest)
            Qc += np.outer(e, e)
    return Qy, Qc


def _dense_L(y_s, y_cal, classes):
    """W_ij = 1/n_c^2 for same-class pairs (renormalized - see _contracted_L's docstring), 0
    otherwise. 0/0 can't occur: classes is always derived from the labels actually present."""
    y = np.concatenate([y_s, y_cal])
    n = len(y)
    W = np.zeros((n, n))
    for c in classes:
        idx = np.where(y == c)[0]
        if len(idx) == 0:
            continue
        W[np.ix_(idx, idx)] = 1.0 / (len(idx) ** 2)
    return np.diag(W.sum(axis=1)) - W


def _dense_H(n):
    return np.eye(n) - np.ones((n, n)) / n


def fit_projection(X, y_s, y_cal, beta, delta):
    """X: (n_s+n_cal, d) feature matrix, source rows first. Returns the FULL (d, d) generalized
    eigenvector basis (Wang et al. Eq. 7's generalized eigenvalue problem (A, S), A = X.T @ Omega
    @ X + delta*I, S = X.T @ H @ X), sorted ascending by eigenvalue (scipy.linalg.eigh's default).

    Does NOT take k (the SCDA output dimensionality - see PROGRESS.md, Blocker B6, unspecified by
    Wang et al. and now part of the grid search): the generalized eigendecomposition itself costs
    the same regardless of how many eigenvectors get used afterward, so computing the full basis
    once and letting the caller slice `P_full[:, :k]` for each candidate k avoids redundantly
    re-solving the same eigenproblem once per k value in a k-sweep (same wasted-refit pattern
    caught and fixed earlier for PCA in full_evaluate.py - see PROGRESS.md). k=d (using the full
    basis) is proven degenerate for beta/delta sensitivity (B6); only k<d is meaningful."""
    n_s = len(y_s)
    X_s, X_cal = X[:n_s], X[n_s:]
    classes = np.unique(np.concatenate([y_s, y_cal]))

    Omega_contracted = (
        _contracted_M(X_s, y_s, X_cal, y_cal, classes)
        + _contracted_Qy(X_s, y_s, X_cal, y_cal, classes)
        - beta * _contracted_Qc(X_s, y_s, X_cal, y_cal, classes)
        + _contracted_L(X_s, y_s, X_cal, y_cal, classes)
    )
    d = X.shape[1]
    A = Omega_contracted + delta * np.eye(d)
    A = (A + A.T) / 2
    S = _contracted_H(X_s, X_cal) + 1e-4 * np.eye(d)

    eigvals, eigvecs = eigh(A, S)
    return eigvecs


def _softmax_neg_dist(Z_query, centroids):
    """Eq. 8/9: p(y|x) = softmax_y(-||P^T x - mu_y||), unsquared Euclidean distance."""
    dists = np.linalg.norm(Z_query[:, None, :] - centroids[None, :, :], axis=2)
    logits = -dists
    logits -= logits.max(axis=1, keepdims=True)
    probs = np.exp(logits)
    return probs / probs.sum(axis=1, keepdims=True)


def predict(P, X_s, y_s, X_cal, y_cal, X_query, classes):
    """Eq. 8-10: two prototype classifiers (source-domain and calibration-domain class centroids
    in the projected space), combined with equal (0.5/0.5) weight, then argmax."""
    Z_s, Z_cal, Z_q = X_s @ P, X_cal @ P, X_query @ P
    centroids_s = np.array([Z_s[y_s == c].mean(axis=0) for c in classes])
    centroids_cal = np.array([Z_cal[y_cal == c].mean(axis=0) for c in classes])

    p_s = _softmax_neg_dist(Z_q, centroids_s)
    p_cal = _softmax_neg_dist(Z_q, centroids_cal)
    p = 0.5 * p_s + 0.5 * p_cal
    return classes[np.argmax(p, axis=1)]


def _demo():
    """Self-check, two parts:
    1. Numerical equivalence: on a small case, the fast O(n*d) contracted matrices must give the
       EXACT same X.T@(.)@X result as the naive O(n^2) dense construction - proves the closed-form
       rewrite didn't silently change the math, only its cost.
    2. End-to-end accuracy: two synthetic domains sharing class centers (task signal) plus an
       INDEPENDENT random nuisance direction per domain (simulating e.g. hardware/session shift
       unrelated to workload - confounding this with the class signal caused a false failure in an
       earlier version of this check). SCDA should classify held-out target samples well above
       chance using only a handful of real calibration labels, at a scale representative of the
       full LOSO ablation (thousands of source samples, not just a couple hundred)."""
    rng = np.random.default_rng(1)
    d = 20
    classes = np.array([0, 1])

    # --- Part 1: numerical equivalence, small scale (n^2 construction must stay tractable here) ---
    n_s_small, n_cal_small = 40, 10
    X_s_small = rng.normal(size=(n_s_small, d))
    y_s_small = rng.integers(0, 2, n_s_small)
    X_cal_small = rng.normal(size=(n_cal_small, d))
    y_cal_small = rng.integers(0, 2, n_cal_small)

    M_dense = _dense_M(y_s_small, y_cal_small, classes)
    Qy_dense, Qc_dense = _dense_Qy_Qc(y_s_small, y_cal_small, classes)
    L_dense = _dense_L(y_s_small, y_cal_small, classes)
    H_dense = _dense_H(n_s_small + n_cal_small)
    X_small = np.vstack([X_s_small, X_cal_small])

    checks = [
        ("M", X_small.T @ M_dense @ X_small, _contracted_M(X_s_small, y_s_small, X_cal_small, y_cal_small, classes)),
        ("Qy", X_small.T @ Qy_dense @ X_small, _contracted_Qy(X_s_small, y_s_small, X_cal_small, y_cal_small, classes)),
        ("Qc", X_small.T @ Qc_dense @ X_small, _contracted_Qc(X_s_small, y_s_small, X_cal_small, y_cal_small, classes)),
        ("L", X_small.T @ L_dense @ X_small, _contracted_L(X_s_small, y_s_small, X_cal_small, y_cal_small, classes)),
        ("H", X_small.T @ H_dense @ X_small, _contracted_H(X_s_small, X_cal_small)),
    ]
    for name, dense_result, fast_result in checks:
        assert np.allclose(dense_result, fast_result, atol=1e-8), f"{name}: contracted != dense"

    # --- Part 2: end-to-end accuracy at LOSO-representative scale ---
    class_centers = rng.normal(size=(2, d))  # shared task signal, same across domains
    n_per_class = 1000  # representative of a full ~28-subject LOSO source pool

    def make_domain(nuisance, n):
        Xs, ys = [], []
        for c in classes:
            Xs.append(rng.normal(loc=class_centers[c] + nuisance, scale=1.0, size=(n, d)))
            ys.append(np.full(n, c))
        return np.vstack(Xs), np.concatenate(ys)

    X_s, y_s = make_domain(np.zeros(d), n_per_class)
    X_t_all, y_t_all = make_domain(rng.normal(size=d) * 3.0, 200)  # independent nuisance direction

    cal_idx = np.concatenate([np.where(y_t_all == c)[0][:5] for c in classes])  # 5/class calibration
    test_idx = np.setdiff1d(np.arange(len(y_t_all)), cal_idx)
    X_cal, y_cal = X_t_all[cal_idx], y_t_all[cal_idx]
    X_test, y_test = X_t_all[test_idx], y_t_all[test_idx]

    X_train = np.vstack([X_s, X_cal])
    import time
    t0 = time.time()
    P_full = fit_projection(X_train, y_s, y_cal, beta=0.1, delta=0.1)
    elapsed = time.time() - t0
    assert P_full.shape == (d, d), f"expected full (d,d) basis, got {P_full.shape}"
    assert elapsed < 5.0, f"fit_projection too slow at LOSO scale (n={len(X_train)}): {elapsed:.2f}s"

    # k=10: a true dimensionality reduction (k<d) should classify well above chance.
    preds = predict(P_full[:, :10], X_s, y_s, X_cal, y_cal, X_test, classes)
    acc = (preds == y_test).mean()
    assert acc > 0.75, f"SCDA accuracy too low on separable synthetic data: {acc:.2f}"

    # k=d (PROGRESS.md, Blocker B6): proven degenerate - P@P.T must equal S^-1 exactly regardless of
    # beta/delta, since any complete basis satisfying the algorithm's own P^T S P = I constraint
    # satisfies this identity. Verify both the identity itself and that it actually erases
    # beta/delta sensitivity, so this proof-by-construction can't silently bitrot if the math
    # underneath ever changes.
    S = _contracted_H(X_s, X_cal) + 1e-4 * np.eye(d)
    S_inv = np.linalg.inv(S)
    assert np.allclose(P_full @ P_full.T, S_inv, atol=1e-6), "k=d basis should satisfy P@P.T == S^-1"
    P_full_other_beta = fit_projection(X_train, y_s, y_cal, beta=10, delta=10)
    assert np.allclose(P_full_other_beta @ P_full_other_beta.T, S_inv, atol=1e-6), (
        "P@P.T == S^-1 should hold regardless of beta/delta at k=d"
    )
    print(f"scda_model self-check passed (contracted==dense verified, "
          f"n={len(X_train)} fit in {elapsed:.2f}s, acc={acc:.2f})")


if __name__ == "__main__":
    _demo()
