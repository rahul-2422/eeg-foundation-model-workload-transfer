# Phase E EEGNet (braindecode EEGNet, F1=8, D=2, F2=16, kernel 32, dropout 0.25) in three modes: ERM (A0), CORAL (A1), DANN (A1).
# Implementation choices (documented in reports/phaseE/PHASE_E_implementation_notes.md): Adam, batch 64, max 30 epochs, class-balanced cross-entropy,
# inputs z-scored per channel with SOURCE-training statistics (also for target data: no target statistics at A0).
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from braindecode.models import EEGNet

import pe_a1

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
EPOCHS, BATCH = 30, 64


class Net(nn.Module):
    def __init__(self, n_out):
        super().__init__()
        m = EEGNet(n_chans=14, n_outputs=n_out, n_times=256, sfreq=128, F1=8, D=2, kernel_length=32, drop_prob=0.25)
        names = [n for n, _ in m.named_children()]
        self.feat = nn.Sequential(*[getattr(m, n) for n in names[: names.index("drop_2") + 1]])
        self.head = m.final_layer
        self.dom = nn.Sequential(nn.Linear(128, 32), nn.ReLU(), nn.Linear(32, 1))

    def features(self, x):
        return self.feat(x).flatten(1)

    def forward(self, x):
        return self.head(self.feat(x)).squeeze(-1)

    def both(self, x):
        f = self.feat(x)
        return f.flatten(1), self.head(f).squeeze(-1)


def n_params(n_out=2):
    return sum(p.numel() for n, p in Net(n_out).named_parameters() if not n.startswith("dom"))


def fit(Xtr, ytr, mode="erm", Xtgt=None, lam=0.0, lr=1e-3, seed=0, epochs=EPOCHS):
    """Xtr (n,14,256) volts float32, ytr ints. mode: erm | coral | dann. Returns predict_proba(X) -> (n, n_classes)."""
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    classes = np.unique(ytr); n_out = len(classes)
    mu = Xtr.mean(axis=(0, 2), keepdims=True); sd = Xtr.std(axis=(0, 2), keepdims=True) + 1e-12
    norm = lambda X: torch.from_numpy(((np.asarray(X) - mu) / sd).astype(np.float32))
    xs, ys = norm(Xtr).to(DEV), torch.from_numpy(np.searchsorted(classes, ytr)).to(DEV)
    xt = norm(Xtgt).to(DEV) if Xtgt is not None else None
    w = torch.tensor(len(ytr) / (n_out * np.bincount(np.searchsorted(classes, ytr), minlength=n_out)), dtype=torch.float32, device=DEV)
    net = Net(n_out).to(DEV); opt = torch.optim.Adam([p for n, p in net.named_parameters() if not n.startswith("dom") or mode == "dann"], lr=lr)
    steps_total = epochs * int(np.ceil(len(xs) / BATCH)); step = 0
    for ep in range(epochs):
        net.train(); perm = torch.from_numpy(rng.permutation(len(xs))).to(DEV)
        for i in range(0, len(xs), BATCH):
            idx = perm[i:i + BATCH]; xb, yb = xs[idx], ys[idx]
            fb, logits = net.both(xb)
            loss = F.cross_entropy(logits, yb, weight=w)
            if mode in ("coral", "dann") and xt is not None:
                tb = xt[torch.from_numpy(rng.integers(0, len(xt), len(xb))).to(DEV)]
                ft = net.features(tb)
                if mode == "coral":
                    loss = loss + lam * pe_a1.coral_loss(fb, ft)
                else:
                    p = step / max(steps_total, 1); lam_t = lam * (2.0 / (1.0 + np.exp(-10.0 * p)) - 1.0)
                    d_in = pe_a1.grad_reverse(torch.cat([fb, ft]), lam_t)
                    d_lab = torch.cat([torch.zeros(len(fb)), torch.ones(len(ft))]).to(DEV)
                    loss = loss + F.binary_cross_entropy_with_logits(net.dom(d_in).squeeze(1), d_lab)
            opt.zero_grad(); loss.backward(); opt.step(); step += 1
    net.eval()

    @torch.no_grad()
    def predict_proba(X):
        out = []
        xx = norm(X)
        for i in range(0, len(xx), 1024):
            out.append(torch.softmax(net(xx[i:i + 1024].to(DEV)), -1).cpu().numpy())
        return np.concatenate(out)
    return predict_proba
