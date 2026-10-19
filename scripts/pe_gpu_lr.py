# GPU logistic regression with the exact sklearn objective used in Gate 3P (StandardScaler -> LogisticRegression(C, lbfgs, class_weight="balanced")):
#   min_{W,b}  0.5 ||W||^2 + C * sum_i s_i * loss_i   (intercept unpenalized; s_i = n / (k * n_class)); binary = sigmoid loss, k>2 = softmax loss.
# float64 LBFGS (strong-Wolfe) in torch; validated against sklearn before use (reports/phaseE/GPU_LR_validation.md).
import numpy as np
import torch

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _prep(Xtr, ytr, Xte):
    Xtr = torch.as_tensor(np.asarray(Xtr), dtype=torch.float64, device=DEV)
    Xte = torch.as_tensor(np.asarray(Xte), dtype=torch.float64, device=DEV)
    mu = Xtr.mean(0, keepdim=True); sd = Xtr.std(0, unbiased=False, keepdim=True); sd = torch.where(sd == 0, torch.ones_like(sd), sd)
    return (Xtr - mu) / sd, (Xte - mu) / sd


def fit_predict(Xtr, ytr, Xte, Cs, max_iter=3000):
    """Fit for each C (ascending, warm-started); returns {C: probabilities (n_te, k)}. classes are np.unique(ytr)."""
    classes = np.unique(ytr); k = len(classes); yi = np.searchsorted(classes, ytr)
    A, B = _prep(Xtr, ytr, Xte)
    y = torch.as_tensor(yi, device=DEV)
    cnt = np.bincount(yi, minlength=k); s = torch.as_tensor(len(yi) / (k * cnt), dtype=torch.float64, device=DEV)[y]
    d = A.shape[1]; out = {}
    ncol = 1 if k == 2 else k
    W = torch.zeros(d, ncol, dtype=torch.float64, device=DEV, requires_grad=True)
    b = torch.zeros(ncol, dtype=torch.float64, device=DEV, requires_grad=True)
    ysign = (2 * y - 1).to(torch.float64)
    for C in sorted(Cs):
        # Converged solution of the (strictly convex) L2 objective: gradient tolerance 1e-8 on the sample-weight-normalized scale. sklearn's DEFAULT tolerance (1e-4) stops
        # after about 15 iterations when features outnumber samples (nearly separable data), so its AUC depends on where it stops; Phase E uses the converged optimum.
        gtol = 1e-8 * C * float(s.sum())
        opt = torch.optim.LBFGS([W, b], lr=1.0, max_iter=max_iter, history_size=30, tolerance_grad=gtol, tolerance_change=1e-14, line_search_fn="strong_wolfe")
        def closure():
            opt.zero_grad()
            z = A @ W + b
            if k == 2:
                loss = (s * torch.nn.functional.softplus(-ysign * z[:, 0])).sum()
            else:
                loss = (s * (torch.logsumexp(z, 1) - z.gather(1, y[:, None])[:, 0])).sum()
            obj = 0.5 * (W ** 2).sum() + C * loss
            obj.backward()
            return obj
        opt.step(closure)
        with torch.no_grad():
            z = B @ W + b
            p = torch.sigmoid(z[:, 0]); P = torch.stack([1 - p, p], 1) if k == 2 else torch.softmax(z, 1)
            out[C] = P.cpu().numpy()
    return out
