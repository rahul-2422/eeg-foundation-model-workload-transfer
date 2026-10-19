# Phase E reports: per-cell result tables and the pre-registered families (PHASE_E_prereg.md Section 7). Writes reports/phaseE/PHASE_E_results_<stage>.md
import glob, os, pickle, sys
import numpy as np
from scipy.stats import t as tdist, wilcoxon

sys.path.insert(0, os.path.dirname(__file__))
import pe_cells as CE

OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE")
FMS = ["labram", "cbramod", "biot", "reve"]


def load(prefix):
    d = {}
    for f in sorted(glob.glob(os.path.join(OUT, prefix + "*.pkl"))):
        d.update(pickle.load(open(f, "rb")))
    return d


def subj_auc(entry, nseeds_key, variant=None):
    """seed-averaged per-subject AUC arrays; entries is list of dicts (one per seed) with auc (+subjects)."""
    a = np.array([e["auc"] if variant is None else e[variant]["auc"] for e in nseeds_key])
    return np.nanmean(a, 0)


def fm_arm(E1, cell, model, init, variant="prim"):
    es = [E1[(cell, model, init, s)] for s in range(3) if (cell, model, init, s) in E1]
    return (np.nanmean([e[variant]["auc"] for e in es], 0), es[0][variant]["subjects"], len(es)) if es else (None, None, 0)


def named(R, cell, name):
    es = [R[(cell, name, s)] for s in range(3) if (cell, name, s) in R]
    return np.nanmean([e["auc"] for e in es], 0) if es else None


def mde(d, alpha=0.05, power=0.80):
    d = d[~np.isnan(d)]; n = len(d)
    return float((tdist.ppf(1 - alpha / 2, n - 1) + tdist.ppf(power, n - 1)) * d.std(ddof=1) / np.sqrt(n)) if n > 2 else float("nan")


def compare(a, b):
    d = a - b; ok = ~np.isnan(d); d = d[ok]
    p = wilcoxon(d).pvalue if np.any(d != 0) else 1.0
    return dict(diff=float(d.mean()), p=float(p), dz=float(d.mean() / d.std(ddof=1)) if d.std(ddof=1) > 0 else float("nan"), mde=mde(a - b), n=len(d))


def bh(ps):
    ps = np.asarray(ps); n = len(ps); o = np.argsort(ps); q = np.empty(n); prev = 1.0
    for rank, i in zip(range(n, 0, -1), o[::-1]):
        prev = min(prev, ps[i] * n / rank); q[i] = prev
    return q


def holm(ps):
    ps = np.asarray(ps); n = len(ps); o = np.argsort(ps); adj = np.empty(n); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (n - r) * ps[i]); adj[i] = min(run, 1.0)
    return adj


def family_table(name, comps):
    """comps: list of (label, a, b). Returns markdown with BH q (and Holm) over the family, MDE, and the indistinguishable label."""
    rows = []
    for lab, a, b in comps:
        if a is None or b is None: continue
        rows.append((lab, compare(a, b)))
    if not rows: return f"### {name}\n(no complete comparisons yet)\n"
    q = bh([r[1]["p"] for r in rows]); h = holm([r[1]["p"] for r in rows])
    s = [f"### {name} ({len(rows)} comparisons, BH-FDR and Holm within the family)", "| comparison | n | mean diff (A - B) | MDE | d_z | p | q (BH) | Holm | reading |", "|---|---|---|---|---|---|---|---|---|"]
    for (lab, c), qq, hh in zip(rows, q, h):
        read = "A > B" if (qq < 0.05 and c["diff"] > 0 and abs(c["diff"]) >= c["mde"]) else "A < B" if (qq < 0.05 and c["diff"] < 0 and abs(c["diff"]) >= c["mde"]) else "indistinguishable"
        s.append(f"| {lab} | {c['n']} | {c['diff']:+.3f} | {c['mde']:.3f} | {c['dz']:+.2f} | {c['p']:.2g} | {qq:.3g} | {hh:.3g} | {read} |")
    return "\n".join(s) + "\n"
