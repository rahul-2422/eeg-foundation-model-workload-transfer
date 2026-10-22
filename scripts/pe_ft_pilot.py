# GPU fine-tuning cost pilot for E3 / F6 (one fold per model; PHASE_E_prereg.md Sections 10-11). Measures time per step, peak VRAM, and a sanity AUC on
# VALIDATION subjects drawn from the TRAINING subjects only. The held-out subject of the fold is never loaded, scored or used. Data used: the fold-0 training sample of C3
# (28 COG-BCI MATB subjects, <= 100 epochs each) -- source-domain data only; no target-domain data of the held-out subject is used.
import os, sys, time, warnings
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_cells as CE, pe_common as PC
from pe_e1 import score

DEV = torch.device("cuda")


class _LoRAParam(nn.Module):
    """weight -> weight + (alpha/r) * B @ A, applied through torch parametrization: every access to `layer.weight` (module forward OR a direct F.linear(x, layer.weight)
    as braindecode's LaBraM does for qkv) sees the adapted weight, so the LoRA update is never silently skipped."""
    def __init__(self, in_f, out_f, r=4, alpha=8):
        super().__init__()
        self.A = nn.Parameter(torch.randn(r, in_f) * 0.01); self.B = nn.Parameter(torch.zeros(out_f, r)); self.s = alpha / r

    def forward(self, W):
        return W + self.s * (self.B @ self.A)


def add_lora(module, r=4, alpha=8):
    n = 0
    for name, child in list(module.named_children()):
        if name.startswith("final"):   # released classifier heads are replaced by our own head: no adapters there
            continue
        if isinstance(child, nn.Linear):
            child.weight.requires_grad_(False)
            if child.bias is not None: child.bias.requires_grad_(False)
            nn.utils.parametrize.register_parametrization(child, "weight", _LoRAParam(child.in_features, child.out_features, r, alpha).to(child.weight.device)); n += 1
        else:
            n += add_lora(child, r, alpha)
    return n


def tokens_grad(fm, x):
    return fm._tokens(x)                       # same network call as FM.tokens, but WITH gradients


def pilot(model, mode, steps=40, batch=64):
    fm = A.FM(model, True, 0, "native"); X, y, subj, rec = CE.task("T1"); subs = list(np.unique(subj)); h = subs[0]
    tr = PC.cap_indices(y, subj, h, 0, 0); Xtr = np.asarray(X[tr]); ytr, str_ = y[tr], subj[tr]                  # held-out subject h is excluded from tr and never touched
    val = CE.val_split(set(str_.tolist()), 10_000); isval = np.isin(str_, list(val))
    fm.fit_norm(Xtr[~isval].astype(np.float64))
    P = torch.from_numpy(fm.prepare(Xtr.astype(np.float64))).to(DEV); Y = torch.from_numpy(ytr).to(DEV)
    net = fm.model
    for p in net.parameters(): p.requires_grad_(mode == "full")
    nl = add_lora(net) if mode == "lora" else 0
    if mode == "lora": assert sum(p.numel() for n_, p in net.named_parameters() if p.requires_grad and (n_.endswith(".A") or n_.endswith(".B"))) > 0
    net.to(DEV)
    D = tokens_grad(fm, P[:2]).shape[-1]; head = nn.Linear(D, 3).to(DEV)
    params = [p for p in net.parameters() if p.requires_grad] + list(head.parameters())
    opt = torch.optim.AdamW(params, lr=2e-4); net.train(); torch.cuda.reset_peak_memory_stats()
    idx_tr = np.where(~isval)[0]; rng = np.random.default_rng(0); t_steps = []
    for s in range(steps):
        b = torch.from_numpy(rng.choice(idx_tr, batch, replace=False)).to(DEV)
        torch.cuda.synchronize(); t0 = time.time()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = F.cross_entropy(head(tokens_grad(fm, P[b]).mean(1).float()), Y[b])
        opt.zero_grad(); loss.backward(); opt.step(); torch.cuda.synchronize()
        if s >= 10: t_steps.append(time.time() - t0)
    net.eval(); aucs = []
    with torch.no_grad():
        for v in val:
            m = np.where((str_ == v))[0]
            with torch.autocast("cuda", dtype=torch.bfloat16):
                pr = torch.softmax(head(tokens_grad(fm, P[torch.from_numpy(m).to(DEV)]).mean(1).float()), -1).cpu().numpy()
            aucs.append(score(ytr[m], pr, np.array([0, 1, 2]))[0])
    ms = 1000 * float(np.mean(t_steps)); trainable = sum(p.numel() for p in params)
    return dict(model=model, mode=mode, lora_layers=nl, trainable=trainable, ms_per_step=ms, vram_gb=torch.cuda.max_memory_allocated() / 1e9,
                fit_seconds_20ep=ms / 1000 * 20 * int(np.ceil((~isval).sum() / batch)), val_auc_after_40_steps=float(np.nanmean(aucs)))


if __name__ == "__main__":
    rows = []
    for m in A.MODELS:
        for mode in ("lora", "full"):
            r = pilot(m, mode); rows.append(r); print(r, flush=True); torch.cuda.empty_cache()
    with open("reports/phaseE/E3_pilot.md", "w") as f:
        f.write("| model | mode | trainable params | ms/step (batch 64, bf16) | peak VRAM (GB) | est. seconds for a 20-epoch fit | val AUC after 40 steps (validation subjects only) |\n|---|---|---|---|---|---|---|\n")
        for r in rows: f.write(f"| {r['model']} | {r['mode']} | {r['trainable']:,} | {r['ms_per_step']:.1f} | {r['vram_gb']:.1f} | {r['fit_seconds_20ep']:.0f} | {r['val_auc_after_40_steps']:.3f} |\n")
