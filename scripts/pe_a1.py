# Phase E A1 methods (unlabeled target data): Euclidean alignment, Riemannian re-centering, CORAL loss, DANN gradient reversal.
# Alignment unit = one SUBJECT containing all classes (PROTOCOL.md Sec. 10). Labels are used only to CHECK that, never to align.
import numpy as np
import torch
from pyriemann.estimation import Covariances
from pyriemann.utils.mean import mean_covariance


def check_unit(y_unit, classes):
    """Section 10: the unit must contain every class being compared."""
    missing = set(classes) - set(np.unique(y_unit).tolist())
    if missing:
        raise ValueError(f"alignment unit lacks classes {sorted(missing)}: a unit must contain all classes (PROTOCOL.md Sec. 10)")


def _inv_sqrt(R):
    w, v = np.linalg.eigh(R)
    return (v * (1.0 / np.sqrt(np.maximum(w, 1e-12)))) @ v.T


def euclidean_alignment(X, y_unit, classes):
    """He and Wu 2020. X (n, ch, t) of ONE subject. Returns R^{-1/2} X with R the mean of X_i X_i^T over the subject's epochs."""
    check_unit(y_unit, classes)
    R = np.mean([x @ x.T / x.shape[1] for x in X], axis=0)
    W = _inv_sqrt(R)
    return np.einsum("ij,njt->nit", W, X)


def recenter_covariances(C, y_unit, classes):
    """Riemannian re-centering of ONE subject's covariances (n, ch, ch): whiten by the subject's Riemannian mean. Probe-only ablation."""
    check_unit(y_unit, classes)
    M = mean_covariance(C, metric="riemann")
    W = _inv_sqrt(M)
    return np.einsum("ij,njk,kl->nil", W, C, W.T)


def covariances(X, estimator="oas"):
    return Covariances(estimator=estimator).transform(X)


def coral_loss(fs, ft):
    """Sun and Saenko CORAL: squared Frobenius distance between source and target feature covariances / (4 d^2). Zero for identical covariances."""
    d = fs.shape[1]
    def cov(f):
        f = f - f.mean(0, keepdim=True)
        return f.T @ f / max(f.shape[0] - 1, 1)
    return ((cov(fs) - cov(ft)) ** 2).sum() / (4.0 * d * d)


class _GradReverse(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, lam):
        ctx.lam = lam
        return x.view_as(x)

    @staticmethod
    def backward(ctx, g):
        return -ctx.lam * g, None


def grad_reverse(x, lam):
    return _GradReverse.apply(x, lam)
