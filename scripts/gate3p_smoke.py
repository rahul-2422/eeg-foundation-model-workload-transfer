# Gate 3P LOSO smoke test (reports/phaseD/GATE3P_prereg.md). Resumable: every finished (model, init, scheme, seed)
# result is written to reports/phaseD/gate3p_<task>.pkl, and finished keys are skipped on restart (safe to kill/pause).
import glob
import json
import os
import pickle
import sys
import time
import warnings

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A
from a2b_harder_splits import load_by_subject_then_session
from stage1_classify_gate2p import FAITHFUL_DIR

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "reports", "phaseD")
STEW_EP = os.path.join(ROOT, "data", "stew", "epochs_2s")
CAP = 100
NSEEDS = int(os.environ.get("NSEEDS", "3"))
NCTRL = 3


def load_task_raw(task):
    """Original slow loader (kept as the reference that scripts/epoch_store.py was verified against)."""
    X, y, subj, rec = [], [], [], []
    if task in ("T1", "T3"):
        labmap = ({"matb_easy": 0, "matb_med": 1, "matb_diff": 2} if task == "T1"
                  else {"rest_eo": 0, "matb_diff": 1, "nback_2": 1})
        by = load_by_subject_then_session(FAITHFUL_DIR, list(labmap))
        for s in sorted(by):
            bs = by[s]
            if len(bs) != 3 or any(set(bs[x]) != set(labmap) for x in bs):
                continue
            for si, ses in enumerate(sorted(bs)):
                for li, lab in enumerate(sorted(labmap)):
                    d = bs[ses][lab].get_data().astype(np.float32)
                    X.append(d); y += [labmap[lab]] * len(d); subj += [s] * len(d); rec += [si * 10 + li] * len(d)
    elif task == "T4":  # ds003838 memory(1) vs listening(0), pooled loads; rec = listening/memory block id
        for pth in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs", "sub-*.npz"))):
            d = np.load(pth); m = d["meta"]; sname = os.path.basename(pth)[:-4]
            X.append(d["X"].astype(np.float32)); y += list(m[:, 0]); subj += [sname] * len(m); rec += list(m[:, 3])
    else:  # T2 STEW
        meta = json.load(open(os.path.join(STEW_EP, "meta.json")))
        for s in sorted({k[:5] for k in meta}):
            lo, hi = s + "_lo", s + "_hi"
            if lo not in meta or hi not in meta or min(meta[lo]["retention"], meta[hi]["retention"]) < 0.30:
                continue
            for c, name in enumerate((lo, hi)):
                d = np.load(os.path.join(STEW_EP, name + ".npy")).astype(np.float32)
                X.append(d); y += [c] * len(d); subj += [s] * len(d); rec += [c] * len(d)
    return np.concatenate(X), np.array(y), np.array(subj), np.array(rec)


def load_task(task):
    """-> X (N,14,256) float32 volts MEMORY-MAPPED, y (N,), subj (N,), rec (N,): shared page cache across workers (scripts/epoch_store.py)."""
    import epoch_store
    return epoch_store.open_task(task)


def permuted_labels(task, y, subj, rec, rep):
    """Recording-level label permutation (reports/phaseD/GATE3P_prereg.md negative control)."""
    rng = np.random.default_rng(1000 + rep)
    yp = y.copy()
    for s in np.unique(subj):
        m = subj == s
        if task == "T1":
            for si in np.unique(rec[m] // 10):
                mm = m & (rec // 10 == si)
                perm = rng.permutation(3)
                yp[mm] = perm[y[mm]]
        elif task == "T4":  # one recording holds both classes: permute the block->class assignment within the subject
            blocks = np.unique(rec[m])
            bl = np.array([y[m & (rec == b)][0] for b in blocks])
            for b, l in zip(blocks, rng.permutation(bl)):
                yp[m & (rec == b)] = l
        elif rng.integers(0, 2):
            yp[m] = 1 - y[m]
    return yp


def cap_idx(y, subj, held, seed, fold):
    """Training indices: <= CAP stratified epochs per training subject."""
    rng = np.random.default_rng([seed, fold, 777])
    out = []
    for s in np.unique(subj):
        if s == held:
            continue
        idx = np.where(subj == s)[0]
        cls = np.unique(y[idx])
        per = CAP // len(cls)
        for c in cls:
            ic = idx[y[idx] == c]
            out.append(rng.choice(ic, min(per, len(ic)), replace=False))
    return np.concatenate(out)


def probe(Xtr, ytr, Xte, yte, ncls):
    clf = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced"))])
    clf.fit(Xtr, ytr)
    p = clf.predict_proba(Xte)
    pred = clf.classes_[p.argmax(1)]
    present = np.unique(yte)
    if len(present) < 2:
        return np.nan, np.nan
    if ncls == 2:
        auc = roc_auc_score(yte, p[:, list(clf.classes_).index(1)])
    else:
        cols = [list(clf.classes_).index(c) for c in present]
        auc = roc_auc_score(yte, p[:, cols], multi_class="ovr", average="macro", labels=present)
    return float(auc), float(balanced_accuracy_score(yte, pred))


def run(task, models):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "gate3p_%s_%s%s.pkl" % (task, "-".join(models), os.environ.get("TAG", "")))
    res = pickle.load(open(path, "rb")) if os.path.exists(path) else {}
    X, y, subj, rec = load_task(task)
    subs = list(np.unique(subj))
    ncls = len(np.unique(y))
    print(f"[{task}] epochs {len(X)}, subjects {len(subs)}, classes {ncls}", flush=True)
    ypermsets = [permuted_labels(task, y, subj, rec, r) for r in range(NCTRL)]
    caps = {(s, f): cap_idx(y, subj, h, s, f) for s in range(NSEEDS) for f, h in enumerate(subs)}
    test_idx = {h: np.where(subj == h)[0] for h in subs}

    def fold_eval(Mtr, Ftr, Mte, Fte, tr, te, labsets):
        out = {}
        for pool, (Etr, Ete) in (("mean", (Mtr, Mte)), ("flat", (Ftr, Fte))):
            for ln, yy in labsets.items():
                out[(pool, ln)] = probe(Etr, yy[tr], Ete, yy[te], ncls)
        return out

    if os.environ.get("KEYS"):  # explicit ordered key list "init:scheme:seed,..." (second worker on the same task)
        order = [(models[0],) + tuple(int(x) if x.isdigit() else x for x in k.split(":")) for k in os.environ["KEYS"].split(",")]
    else:
        order = [(m, i, sc, sd) for m in models for i in ("pre", "rand") for sc in ("native", "epochz") for sd in range(NSEEDS)]
    for key in order:
        model, init, scheme, seed = key
        if key in res:
            continue
        t0 = time.time()
        labsets = {"true": y}
        if init == "pre" and scheme == "native" and seed == 0:
            labsets.update({f"perm{r}": yp for r, yp in enumerate(ypermsets)})
        fm = A.FM(model, pretrained=(init == "pre"), seed=seed, scheme=scheme)
        fold_dep = (model == "reve" and scheme == "native")
        if not fold_dep:
            M, F = fm.embed(X)
        rows = {(p, ln): [] for p in ("mean", "flat") for ln in labsets}
        for f, h in enumerate(subs):
            tr, te = caps[(seed, f)], test_idx[h]
            if fold_dep:
                fm.fit_norm(X[tr].astype(np.float64))
                Mtr, Ftr = fm.embed(X[tr])
                Mte, Fte = fm.embed(X[te])
                r = fold_eval(Mtr, Ftr, Mte, Fte, tr, te, labsets)
            else:
                r = fold_eval(M[tr], F[tr], M[te], F[te], tr, te, labsets)
            for k2, v in r.items():
                rows[k2].append(v)
        res[key] = {"subjects": subs, "rows": {k2: np.array(v) for k2, v in rows.items()}}
        pickle.dump(res, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
        m = {k2: np.nanmean(v[:, 0]) for k2, v in res[key]["rows"].items() if k2[1] == "true"}
        print(f"[{task}] {key} done in {time.time()-t0:.0f}s  AUC mean {m[('mean','true')]:.3f} flat {m[('flat','true')]:.3f}", flush=True)
        del fm


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "20")))
    tasks = sys.argv[1].split(",")
    models = sys.argv[2].split(",") if len(sys.argv) > 2 else list(A.MODELS)
    for t in tasks:
        run(t, models)
