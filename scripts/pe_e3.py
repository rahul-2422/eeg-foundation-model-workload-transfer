# Phase E, E3: fine-tuning (F5) and LoRA label efficiency (F6). Rules: PHASE_E_implementation_notes.md items 17 (my run rules) and 19 (implementation choices).
#   F5: cells C1, C2, C3; LoRA (rank 4, alpha 8) and full fine-tuning; pretrained and random-init; 5 seeds; learning rate from {1e-5, 5e-5, 2e-4, 1e-3} on the source-only validation
#       split, then refit on all training subjects; 20 epochs, final weights, AdamW (wd 0.05), cosine to 1e-6, clip 1.0, batch 64, bf16 autocast.
#   F6: cells C2, C3, D1; LoRA only; k per class in KS6 (default 5,10,20,50) plus k = 0; personal / exchanged / target-only adapters; query = session 3.
# Usage:  pe_e3.py f5 TAG model:init[,model:init...] [cells]      pe_e3.py f6 TAG model:init[,...] [cells]
# Resumable: each finished fold / subject is saved atomically in reports/phaseE/e3_<stage>_<TAG>.pkl.  LoRA base states are saved to data/e3_states/ (not in git).
import math, os, pickle, sys, time, warnings
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A, pe_cells as CE, pe_common as PC
from pe_e1 import score, OUT
from pe_ft_pilot import add_lora
from pe_p3 import support_idx

DEV = torch.device("cuda")
LRS = [float(v) for v in os.environ.get("E3_LRS", "1e-5,5e-5,2e-4,1e-3").split(",")]    # registered grid; overridable only for the smoke test
EPOCHS = int(os.environ.get("E3_EPOCHS", "20")); BATCH = 64; WD = 0.05; CLIP = 1.0; ETA_MIN = 1e-6
NSEEDS = int(os.environ.get("E3_NSEEDS", "5"))
KS6 = [int(v) for v in os.environ.get("KS6", "5,10,20,50").split(",")]
STATES = os.environ.get("E3_STATES", os.path.join(os.path.dirname(__file__), "..", "data", "e3_states"))
MAXFOLDS = int(os.environ.get("E3_MAXFOLDS", "999"))                                 # smoke tests only
F5_CELLS = {"C1": ("T3", "T2"), "C2": ("T2", "T3")}                                       # (source task, target task); C3 is within-dataset T1
F6_CELLS = {"C2": ("T2", "T3"), "C3": ("T1", "T1"), "D1": ("T3", "T3")}


STOPFILE = os.path.join(OUT, "E3_STOP"); KS6FILE = os.path.join(OUT, "e3_ks6.txt")        # STOPFILE: written on any escalation or projection above the trigger; every worker stops at its next save
def ks6_now():
    """k grid for F6: reduced to 0,10,50 by the registered budget rule (written by pe_e3_monitor.py), otherwise KS6"""
    return [int(v) for v in open(KS6FILE).read().split(",")] if os.path.exists(KS6FILE) else KS6


class Stop(Exception):
    """escalation: a condition the rules say must stop the run"""


class Bundle:
    """Encoder (+ LoRA) + head, with the initial state kept so every fit of the same (model, init, mode, seed) starts from the same weights."""
    def __init__(self, model, init, mode, seed, K):
        self.model, self.init, self.mode, self.seed, self.K = model, init, mode, seed, K
        self.fm = A.FM(model, init == "pre", seed, "native"); self.net = self.fm.model; self.pool = CE.PRIMARY_POOL[model]
        for p in self.net.parameters(): p.requires_grad_(mode == "full")
        torch.manual_seed(seed + 500)
        if mode == "lora": add_lora(self.net)
        self.net.to(DEV)
        with torch.no_grad():
            t = self.fm._tokens(torch.zeros(2, 14, A.N_TIMES_FM, device=DEV)); D = t.mean(1).shape[-1] if self.pool == "mean" else t.flatten(1).shape[-1]
        torch.manual_seed(seed + 1000); self.head = nn.Sequential(nn.LayerNorm(D), nn.Linear(D, K)).to(DEV)
        self.init_state = self.full_state()

    def logits(self, x):
        t = self.fm._tokens(x); z = t.mean(1) if self.pool == "mean" else t.flatten(1)
        return self.head(z.float())

    def full_state(self):
        return {"net": {k: v.detach().clone() for k, v in self.net.state_dict().items()}, "head": {k: v.detach().clone() for k, v in self.head.state_dict().items()}}

    def restore(self, st):
        self.net.load_state_dict(st["net"]); self.head.load_state_dict(st["head"])

    def trainable(self):
        return {"net": {n: p.detach().clone() for n, p in self.net.named_parameters() if p.requires_grad}, "head": {n: p.detach().clone() for n, p in self.head.named_parameters()}}

    def load_trainable(self, st):
        pn, ph = dict(self.net.named_parameters()), dict(self.head.named_parameters())
        with torch.no_grad():
            for n, v in st["net"].items(): pn[n].copy_(v)
            for n, v in st["head"].items(): ph[n].copy_(v)

    def set_base(self, tstate):
        self.restore(self.init_state); self.load_trainable(tstate)


def fit(B, X, y, lr, rng, epochs=None):
    """one fit by the item 17 b recipe. X: prepared tensor (n,14,400) on the GPU, y: LongTensor (class indices 0..K-1)."""
    epochs = epochs or EPOCHS
    params = [p for p in list(B.net.parameters()) + list(B.head.parameters()) if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=WD)
    n = len(y); spe = math.ceil(n / BATCH); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs * spe, eta_min=ETA_MIN)
    w = n / (B.K * torch.bincount(y, minlength=B.K).float().clamp(min=1))
    B.net.train(); B.head.train(); bad = torch.zeros((), dtype=torch.bool, device=DEV); steps = 0
    for ep in range(epochs):
        perm = torch.from_numpy(rng.permutation(n)).to(DEV)
        for i in range(spe):
            idx = perm[i * BATCH:(i + 1) * BATCH]
            if len(idx) < 2:
                sched.step(); continue
            with torch.autocast("cuda", dtype=torch.bfloat16): lg = B.logits(X[idx])
            loss = F.cross_entropy(lg.float(), y[idx], weight=w); bad |= ~torch.isfinite(loss)
            opt.zero_grad(set_to_none=True); loss.backward(); torch.nn.utils.clip_grad_norm_(params, CLIP); opt.step(); sched.step(); steps += 1
        if bool(bad): return dict(diverged=True, steps=steps)
    return dict(diverged=False, steps=steps)


@torch.no_grad()
def predict_prepared(B, Xp, bs=512):
    B.net.eval(); B.head.eval(); out = []
    for i in range(0, len(Xp), bs):
        with torch.autocast("cuda", dtype=torch.bfloat16): lg = B.logits(Xp[i:i + bs])
        out.append(torch.softmax(lg.float(), -1).cpu())
    return torch.cat(out).numpy()


def prep(B, Xvolts, bs=512):
    out = [torch.from_numpy(B.fm.prepare(np.asarray(Xvolts[i:i + bs], dtype=np.float64))) for i in range(0, len(Xvolts), bs)]
    return torch.cat(out).to(DEV)


def predict_volts(B, Xvolts):
    return predict_prepared(B, prep(B, Xvolts))


def val_auc(B, Xp, y_np, subj, val):
    aucs = []
    for s in sorted(val):
        m = np.where(subj == s)[0]
        if len(m) == 0: continue
        aucs.append(score(y_np[m], predict_prepared(B, Xp[torch.from_numpy(m).to(DEV)]), np.arange(B.K))[0])
    return float(np.nanmean(aucs))


def ytensor(y):
    return torch.from_numpy(np.asarray(y, dtype=np.int64)).to(DEV)


def cell_setup(cell, seed, fold):
    """-> dict(src=(X,y,subj,rec), tr (capped training rows), val, targets=[(h, rows)], tgt=(X,y,subj,rec), fold_tag)"""
    if cell == "C3":
        X, y, subj, rec = CE.task("T1"); subs = list(np.unique(subj)); h = subs[fold]
        tr = PC.cap_indices(y, subj, h, seed, fold); val = CE.val_split(set(subj[tr].tolist()), 10_000 + 100 * seed + fold)
        return dict(src=(X, y, subj, rec), tgt=(X, y, subj, rec), tr=tr, val=val, targets=[(h, np.where(subj == h)[0])], nfolds=len(subs))
    s_task, t_task = F5_CELLS[cell]; Xs, ys, ss, rs = CE.task(s_task); Xt, yt, st, rt = CE.task(t_task)
    tr = PC.cap_indices(ys, ss, None, seed, 0); val = CE.val_split(set(ss[tr].tolist()), 20_000 + seed)
    return dict(src=(Xs, ys, ss, rs), tgt=(Xt, yt, st, rt), tr=tr, val=val, targets=[(h, np.where(st == h)[0]) for h in np.unique(st)], nfolds=1)


def select_adapter_lr(B, tstate, S, seed, fold):
    """adapter learning rate: grid value with the best mean AUC on the first two source-validation subjects acting as pseudo-targets (20 random support epochs per class, rest as query), starting from the tuning-stage model"""
    X, y, subj, rec = S["src"]; rng = np.random.default_rng([seed, fold, 555]); res = {lr: [] for lr in LRS}
    for v in sorted(S["val"])[:2]:
        rows = np.where(subj == v)[0]; yv = y[rows]; sup = np.concatenate([rng.choice(np.where(yv == c)[0], min(20, int((yv == c).sum())), replace=False) for c in range(B.K)])
        qry = np.setdiff1d(np.arange(len(rows)), sup)
        if len(qry) > 400: qry = np.sort(rng.choice(qry, 400, replace=False))
        Xs, Xq = prep(B, np.asarray(X[rows[sup]])), prep(B, np.asarray(X[rows[qry]]))
        for j, lr in enumerate(LRS):
            B.set_base(tstate); r = fit(B, Xs, ytensor(yv[sup]), lr, np.random.default_rng([seed, fold, 556, j]))
            res[lr].append(-1.0 if r["diverged"] else score(yv[qry], predict_prepared(B, Xq), np.arange(B.K))[0])
    mean = {lr: float(np.nanmean(a)) for lr, a in res.items()}; best = max(LRS, key=lambda l: (mean[l], -LRS.index(l)))
    return best, mean


def f5_group(B, cell, seed, fold, prep_f6):
    t0 = time.time(); S = cell_setup(cell, seed, fold); X, y, subj, rec = S["src"]; tr = S["tr"]
    Xtr = np.asarray(X[tr]); ytr, str_ = y[tr], subj[tr]; B.fm.fit_norm(Xtr.astype(np.float64))
    Xp = prep(B, Xtr); isval = np.isin(str_, list(S["val"])); nv = np.where(~isval)[0]; nvt = torch.from_numpy(nv).to(DEV); yt_all = ytensor(ytr)
    tune, best, best_lr, bstate = {}, -np.inf, None, None
    for li, lr in enumerate(LRS):
        B.restore(B.init_state); r = fit(B, Xp[nvt], yt_all[nvt], lr, np.random.default_rng([seed, fold, li, 31]))
        va = -np.inf if r["diverged"] else val_auc(B, Xp, ytr, str_, S["val"]); tune[lr] = va
        if va > best + 1e-12:
            best, best_lr = va, lr
            if B.mode == "lora": bstate = B.trainable()
    t_tune = time.time() - t0
    if best_lr is None: raise Stop(f"every learning rate diverged: {(cell, B.model, B.init, B.mode, seed, fold)}")
    t1 = time.time(); ad_lr = ad_sel = None
    if prep_f6 and B.mode == "lora" and cell in ("C2", "C3"): ad_lr, ad_sel = select_adapter_lr(B, bstate, S, seed, fold)
    t_f6prep = time.time() - t1; t2 = time.time()
    B.restore(B.init_state); r = fit(B, Xp, yt_all, best_lr, np.random.default_rng([seed, fold, 99, 31]))
    if r["diverged"]: raise Stop(f"refit diverged at the chosen learning rate: {(cell, B.model, B.init, B.mode, seed, fold)}")
    t_refit = time.time() - t2; t3 = time.time()
    if B.mode == "lora" and cell in ("C2", "C3"):
        os.makedirs(STATES, exist_ok=True)
        torch.save(dict(state=B.trainable(), lr=best_lr, adapter_lr=ad_lr, adapter_sel=ad_sel, subject=S["targets"][0][0]), os.path.join(STATES, f"{cell}_{B.model}_{B.init}_s{seed}_f{fold}.pt"))
    Xt, yt, st, rt = S["tgt"]; auc, bacc, subs_ = [], [], []
    for h, rows in S["targets"]:
        a, b = score(yt[rows], predict_volts(B, np.asarray(Xt[rows])), np.arange(B.K)); auc.append(a); bacc.append(b); subs_.append(h)
    torch.cuda.synchronize()
    return dict(auc=np.array(auc), bacc=np.array(bacc), subjects=subs_, lr=best_lr, val=tune, adapter_lr=ad_lr, adapter_sel=ad_sel, n_train=len(tr),
                sec_tune=t_tune, sec_f6prep=t_f6prep, sec_refit=t_refit, sec_eval=time.time() - t3, sec_total=time.time() - t0)


def blocks_arg(s):
    return [tuple(b.split(":")) for b in s.split(",")]


def save(path, done):
    pickle.dump(done, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
    if os.path.exists(STOPFILE): raise Stop("E3_STOP present: " + open(STOPFILE).read()[:300])


def run_f5(tag, blocks, cells):
    path = os.path.join(OUT, f"e3_f5_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    prep_f6 = os.environ.get("F6PREP", "1") == "1"
    for model, init in blocks:
        tb = time.time()
        for seed in range(NSEEDS):
            for cell in cells:
                K = 3 if cell == "C3" else 2; nfolds = min(29, MAXFOLDS) if cell == "C3" else 1
                for mode in ("lora", "full"):
                    todo = [f for f in range(nfolds) if (cell, model, init, mode, seed, f) not in done]
                    if not todo: continue
                    B = Bundle(model, init, mode, seed, K)
                    for f in todo:
                        done[(cell, model, init, mode, seed, f)] = r = f5_group(B, cell, seed, f, prep_f6); save(path, done)
                        print(f"{(cell, model, init, mode, seed, f)} done in {r['sec_total']:.0f}s (tune {r['sec_tune']:.0f}, f6prep {r['sec_f6prep']:.0f}, refit {r['sec_refit']:.0f}, eval {r['sec_eval']:.0f})  lr {r['lr']:g}  val {r['val'][r['lr']]:.3f}  AUC {np.nanmean(r['auc']):.3f}", flush=True)
                    del B; torch.cuda.empty_cache()
        print(f"BLOCK {model}:{init} finished in {(time.time() - tb) / 3600:.2f} h", flush=True)


# ------------------------------------------------------------------------------------------------------------------ F6
def load_state(cell, model, init, seed, fold):
    return torch.load(os.path.join(STATES, f"{cell}_{model}_{init}_s{seed}_f{fold}.pt"), map_location=DEV, weights_only=False)   # our own files


def f6_prepare(B, cell, seed, fold):
    """normalisation of the base's training sample (REVE statistics), identical to the F5 fit; returns the target-task arrays"""
    if cell == "C2":
        Xs, ys, ss, _ = CE.task("T2"); tr = PC.cap_indices(ys, ss, None, seed, 0); B.fm.fit_norm(np.asarray(Xs[tr]).astype(np.float64))
    else:
        t = "T1" if cell == "C3" else "T3"; X, y, subj, rec = CE.task(t); h = list(np.unique(subj))[fold]
        tr = PC.cap_indices(y, subj, h, seed, fold); B.fm.fit_norm(np.asarray(X[tr]).astype(np.float64))


def d1_base(B, seed, fold, lr):
    X, y, subj, rec = CE.task("T3"); h = list(np.unique(subj))[fold]; tr = PC.cap_indices(y, subj, h, seed, fold)
    Xtr = np.asarray(X[tr]); B.fm.fit_norm(Xtr.astype(np.float64)); Xp = prep(B, Xtr)
    B.restore(B.init_state); r = fit(B, Xp, ytensor(y[tr]), lr, np.random.default_rng([seed, fold, 98, 31]))
    if r["diverged"]: raise Stop(f"D1 base diverged: {(B.model, B.init, seed, fold)}")
    return B.trainable()


def f6_subject(B, cell, base, ad_lr, tgt, i, ks):
    """tgt = (X, y, subj, rec, subjects, rows_by_subject); i = index of the held-out subject; partner = next subject (P3 convention)"""
    Xt, yt, st, rt, subs, rows_by = tgt; h = subs[i]; o = subs[(i + 1) % len(subs)]
    rows, ro = rows_by[h], rows_by[o]; yh, rech = yt[rows], rt[rows]; yo, reco = yt[ro], rt[ro]
    q = np.where(rech // 10 == 2)[0]; Xq = prep(B, np.asarray(Xt[rows[q]])); yq = yh[q]; K = B.K; cls = np.arange(K)
    B.set_base(base); out = dict(subject=h, k0=score(yq, predict_prepared(B, Xq), cls)[0], personal={}, exch={}, tonly={})
    for k in ks:
        si, so = support_idx(yh, rech, k, (0, 1)), support_idx(yo, reco, k, (0, 1))
        Xs, Xo = prep(B, np.asarray(Xt[rows[si]])), prep(B, np.asarray(Xt[ro[so]])); rng = lambda j: np.random.default_rng([B.seed, i, k, j, 77])
        B.set_base(base); r = fit(B, Xs, ytensor(yh[si]), ad_lr, rng(0)); out["personal"][k] = -1.0 if r["diverged"] else score(yq, predict_prepared(B, Xq), cls)[0]
        B.set_base(base); r = fit(B, Xo, ytensor(yo[so]), ad_lr, rng(1)); out["exch"][k] = -1.0 if r["diverged"] else score(yq, predict_prepared(B, Xq), cls)[0]
        B.restore(B.init_state); r = fit(B, Xs, ytensor(yh[si]), ad_lr, rng(2)); out["tonly"][k] = -1.0 if r["diverged"] else score(yq, predict_prepared(B, Xq), cls)[0]
    return out


def run_f6(tag, blocks, cells):
    path = os.path.join(OUT, f"e3_f6_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for model, init in blocks:
        tb = time.time()
        for seed in range(NSEEDS):
            for cell in cells:
                K = 3 if cell == "C3" else 2; s_task, t_task = F6_CELLS[cell]; Xt, yt, st, rt = CE.task(t_task); subs = list(np.unique(st))
                tgt = (Xt, yt, st, rt, subs, {h: np.where(st == h)[0] for h in subs}); B = None
                c2_ready = False
                for i, h in enumerate(subs):
                    if i >= MAXFOLDS: break
                    key = (cell, model, init, seed, str(h))
                    if key in done: continue
                    t0 = time.time()
                    if B is None: B = Bundle(model, init, "lora", seed, K)
                    fold = 0 if cell == "C2" else i
                    if cell == "D1":
                        c3 = load_state("C3", model, init, seed, list(np.unique(CE.task("T1")[2])).index(h)); lr, ad_lr = c3["lr"], c3["adapter_lr"]
                        if B.mode != "lora": raise Stop("D1 base needs LoRA")
                        base = d1_base(B, seed, i, lr)
                    else:
                        stt = load_state(cell, model, init, seed, fold); base, ad_lr = stt["state"], stt["adapter_lr"]
                        if cell != "C2" or not c2_ready: f6_prepare(B, cell, seed, fold); c2_ready = True
                    ks = ks6_now(); r = f6_subject(B, cell, base, ad_lr, tgt, i, ks); r["sec_total"] = time.time() - t0; r["adapter_lr"] = ad_lr; done[key] = r; save(path, done)
                    print(f"{key} done in {r['sec_total']:.0f}s  k0 {r['k0']:.3f}  personal k{ks[-1]} {r['personal'][ks[-1]]:.3f}  exch {r['exch'][ks[-1]]:.3f}  tonly {r['tonly'][ks[-1]]:.3f}", flush=True)
                if B is not None: del B; torch.cuda.empty_cache()
        print(f"F6 BLOCK {model}:{init} finished in {(time.time() - tb) / 3600:.2f} h", flush=True)


# ------------------------------------------------------------------------------------------------------------------ LR grid sensitivity (item 20 3)
NEW_LRS = [3e-6, 3e-3]                                                  # one value beyond each edge of the registered grid; exploratory, cannot change a registered reading


def run_lrsens(tag, blocks, cells=("C1", "C2")):
    """For C1 and C2: fit the two extra learning rates on the registered validation split, choose among the 6 values by the registered rule (ties to the lower value), refit and rescore only if a new value wins."""
    f5 = {}
    for fn in ("e3_f5_wA.pkl", "e3_f5_wB.pkl"):
        p_ = os.path.join(OUT, fn)
        if os.path.exists(p_): f5.update(pickle.load(open(p_, "rb")))
    path = os.path.join(OUT, f"e3_lrs_{tag}.pkl"); done = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    for model, init in blocks:
        for cell in cells:
            for mode in ("lora", "full"):
                for seed in range(NSEEDS):
                    key = (cell, model, init, mode, seed)
                    if key in done: continue
                    rec = f5[(cell, model, init, mode, seed, 0)]; t0 = time.time(); B = Bundle(model, init, mode, seed, 2); S = cell_setup(cell, seed, 0)
                    X, y, subj, _ = S["src"]; tr = S["tr"]; Xtr = np.asarray(X[tr]); ytr, str_ = y[tr], subj[tr]; B.fm.fit_norm(Xtr.astype(np.float64))
                    Xp = prep(B, Xtr); isval = np.isin(str_, list(S["val"])); nvt = torch.from_numpy(np.where(~isval)[0]).to(DEV); yt_all = ytensor(ytr); new = {}
                    for j, lr in enumerate(NEW_LRS):
                        B.restore(B.init_state); r = fit(B, Xp[nvt], yt_all[nvt], lr, np.random.default_rng([seed, 0, 4 + j, 31]))
                        new[lr] = -np.inf if r["diverged"] else val_auc(B, Xp, ytr, str_, S["val"])
                    allv = {**rec["val"], **new}; best, best_lr = -np.inf, None
                    for lr in sorted(allv):
                        if allv[lr] > best + 1e-12: best, best_lr = allv[lr], lr
                    out = dict(val_new=new, val_all=allv, best_lr=best_lr, registered_lr=rec["lr"], changed=best_lr != rec["lr"])
                    if out["changed"]:
                        B.restore(B.init_state); r = fit(B, Xp, yt_all, best_lr, np.random.default_rng([seed, 0, 99, 31]))
                        if r["diverged"]: raise Stop(f"lrsens refit diverged: {key}")
                        Xt, yt, st, rt = S["tgt"]; auc, bacc = [], []
                        for h, rows in S["targets"]:
                            a, b = score(yt[rows], predict_volts(B, np.asarray(Xt[rows])), np.arange(B.K)); auc.append(a); bacc.append(b)
                        out.update(auc=np.array(auc), bacc=np.array(bacc), subjects=[h for h, _ in S["targets"]])
                    else:
                        out.update(auc=rec["auc"], bacc=rec["bacc"], subjects=rec["subjects"])
                    out["sec"] = time.time() - t0; done[key] = out; save(path, done)
                    print(f"{key} done in {out['sec']:.0f}s  registered lr {rec['lr']:g} -> best of 6 {best_lr:g} ({'changed' if out['changed'] else 'unchanged'})  AUC {np.nanmean(out['auc']):.3f} (registered {np.nanmean(rec['auc']):.3f})", flush=True)
                    del B; torch.cuda.empty_cache()
        print(f"LRSENS BLOCK {model}:{init} finished", flush=True)


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "4")))
    stage, tag, blocks = sys.argv[1], sys.argv[2], blocks_arg(sys.argv[3])
    try:
        if stage == "f5": run_f5(tag, blocks, sys.argv[4].split(",") if len(sys.argv) > 4 else ["C1", "C2", "C3"])
        elif stage == "lrsens": run_lrsens(tag, blocks)
        elif stage == "f6": run_f6(tag, blocks, sys.argv[4].split(",") if len(sys.argv) > 4 else ["C2", "C3", "D1"])
        else: raise SystemExit("stage must be f5 or f6")
    except Stop as e:
        if not os.path.exists(STOPFILE): open(STOPFILE, "w").write(f"{time.strftime('%F %T')} {stage} {tag}: {e}\n")
        print("STOP (escalation):", e, flush=True); sys.exit(3)
