# SCDA (Semi-Supervised Cross-Task Domain Adaptation), Wang et al. 2024, IEEE JBHI 28(12):7032-7039,
# Section II.C, Algorithm/Eqs 1-10. Verified against the actual paper text (not
# training memory) - see PROGRESS.md, Blocker B3 for the Q_Y/Q_c derivation (cross-checked against
# Du et al. 2021's Eq. 6 and the CDEM reference implementation, github.com/yuntaodu/CDEM).
#
# beta/delta have no stated value in Wang et al. or its cited sources - caller must supply them
# (PROGRESS.md, Blocker B3's resulting action: grid-search, report closest match to 96.61%/90.98%).
import numpy as np
from scipy.linalg import eigh


def _class_indicator_products(labels, n_total, offset, class_list):
    """Sum_c e_c @ e_c.T where e_c[i] = 1/n_c for samples of class c at [offset:offset+len(labels)],
    0 elsewhere. Used for both the M (cross-domain) and Q_Y/Q_c (within-domain) building blocks -
    see docstrings below for the sign/scope differences between them."""
    out = np.zeros((n_total, n_total))
    for c in class_list:
        idx = np.where(labels == c)[0]
        if len(idx) == 0:
            continue
        e = np.zeros(n_total)
        e[offset + idx] = 1.0 / len(idx)
        out += np.outer(e, e)
    return out


def build_M(y_s, y_cal, classes):
    """Wang et al. Eq. 2: per-class MMD matrix over the combined [source; calibration] samples.
    M_ij = 1/n_s,c^2 (both source, class c) | 1/n_cal,c^2 (both cal, class c)
         | -1/(n_s,c*n_cal,c) (cross) | 0 otherwise. Equals sum_c e_c @ e_c.T with
    e_c[i] = 1/n_s,c for source samples of class c, -1/n_cal,c for cal samples of class c."""
    n_s, n_cal = len(y_s), len(y_cal)
    n = n_s + n_cal
    M = np.zeros((n, n))
    for c in classes:
        idx_s = np.where(y_s == c)[0]
        idx_cal = np.where(y_cal == c)[0]
        if len(idx_s) == 0 or len(idx_cal) == 0:
            continue
        e = np.zeros(n)
        e[idx_s] = 1.0 / len(idx_s)
        e[n_s + idx_cal] = -1.0 / len(idx_cal)
        M += np.outer(e, e)
    return M


def build_Qy_Qc(y_s, y_cal, classes):
    """Du et al. 2021 Eq. 6 (verbatim-confirmed, see PROGRESS.md, Blocker B3), block-diagonal over
    [source; calibration] with NO cross terms (unlike M and L): each domain's within-class scatter
    (Q_Y) and between-class repulsion (Q_c) are computed separately within that domain's own block."""
    n_s, n_cal = len(y_s), len(y_cal)
    n = n_s + n_cal
    Qy = np.zeros((n, n))
    Qc = np.zeros((n, n))
    Qy[:n_s, :n_s] = np.eye(n_s) - _class_indicator_products(y_s, n_s, 0, classes)
    Qy[n_s:, n_s:] = np.eye(n_cal) - _class_indicator_products(y_cal, n_cal, 0, classes)

    for c in classes:
        # Within-domain "class c vs rest" repulsion, one block per domain (Du et al. Eq. 6's
        # beta-weighted term), summed over classes.
        for labels, off, size in ((y_s, 0, n_s), (y_cal, n_s, n_cal)):
            idx_c = np.where(labels == c)[0]
            idx_rest = np.where(labels != c)[0]
            if len(idx_c) == 0 or len(idx_rest) == 0:
                continue
            e = np.zeros(n)
            e[off + idx_c] = 1.0 / len(idx_c)
            e[off + idx_rest] = -1.0 / len(idx_rest)
            Qc += len(idx_c) * np.outer(e, e)
    return Qy, Qc


def build_L(y_s, y_cal):
    """Wang et al. Eq. 5/6: graph Laplacian L = B - W over the FULL combined label set (has cross
    source/calibration terms, unlike Q_Y/Q_c, since W_ij=1 whenever labels match regardless of
    domain)."""
    y = np.concatenate([y_s, y_cal])
    W = (y[:, None] == y[None, :]).astype(float)
    B = np.diag(W.sum(axis=1))
    return B - W


def build_H(n):
    """Wang et al. Eq. 7's centering matrix: H = I - (1/n) * ones(n, n)."""
    return np.eye(n) - np.ones((n, n)) / n


def fit_projection(X, y_s, y_cal, beta, delta, k):
    """X: (n_s+n_cal, d) feature matrix, source rows first. Returns P: (d, k), the SCDA projection
    (Wang et al. Eq. 7, solved as the generalized eigenvalue problem of Eq. (24)-equivalent form,
    same pattern as the CDEM reference implementation: k eigenvectors for the k smallest
    eigenvalues of (A, S) where A = X.T @ Omega @ X + delta*I, S = X.T @ H @ X)."""
    classes = np.unique(np.concatenate([y_s, y_cal]))
    n_s = len(y_s)
    M = build_M(y_s, y_cal, classes)
    Qy, Qc = build_Qy_Qc(y_s, y_cal, classes)
    L = build_L(y_s, y_cal)
    H = build_H(n_s + len(y_cal))

    Omega = M + Qy - beta * Qc + L
    d = X.shape[1]
    A = X.T @ Omega @ X + delta * np.eye(d)
    A = (A + A.T) / 2
    S = X.T @ H @ X + 1e-4 * np.eye(d)

    eigvals, eigvecs = eigh(A, S)
    return eigvecs[:, :k]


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
    """Self-check: two synthetic domains sharing the same class centers (the task-relevant signal)
    plus a per-domain nuisance offset in an INDEPENDENT random direction (simulating e.g. hardware/
    session shift unrelated to workload). The nuisance must be a different direction than the class
    signal - an earlier version of this check confounded the two (added as the same scalar to every
    dimension for both), which silently made the domain shift adversarial to any MMD-alignment
    method and caused a false failure. SCDA should classify held-out target samples well above
    chance using only a handful of real calibration labels."""
    rng = np.random.default_rng(1)
    d, k, n_per_class = 20, 10, 60
    classes = np.array([0, 1])
    class_centers = rng.normal(size=(2, d))  # shared task signal, same across domains

    def make_domain(nuisance):
        Xs, ys = [], []
        for c in classes:
            Xs.append(rng.normal(loc=class_centers[c] + nuisance, scale=1.0, size=(n_per_class, d)))
            ys.append(np.full(n_per_class, c))
        return np.vstack(Xs), np.concatenate(ys)

    X_s, y_s = make_domain(np.zeros(d))
    X_t_all, y_t_all = make_domain(rng.normal(size=d) * 3.0)  # independent nuisance direction

    cal_idx = np.concatenate([np.where(y_t_all == c)[0][:5] for c in classes])  # 5/class calibration
    test_idx = np.setdiff1d(np.arange(len(y_t_all)), cal_idx)
    X_cal, y_cal = X_t_all[cal_idx], y_t_all[cal_idx]
    X_test, y_test = X_t_all[test_idx], y_t_all[test_idx]

    X_train = np.vstack([X_s, X_cal])
    P = fit_projection(X_train, y_s, y_cal, beta=0.1, delta=0.1, k=k)
    assert P.shape == (d, k)

    preds = predict(P, X_s, y_s, X_cal, y_cal, X_test, classes)
    acc = (preds == y_test).mean()
    assert acc > 0.75, f"SCDA accuracy too low on separable synthetic data: {acc:.2f}"
    print(f"scda_model self-check passed (SCDA acc={acc:.2f})")


if __name__ == "__main__":
    _demo()
