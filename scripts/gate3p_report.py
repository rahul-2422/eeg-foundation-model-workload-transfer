# Gate 3P criteria table from reports/phaseD/gate3p_<task>_*.pkl (criteria fixed in reports/phaseD/GATE3P_prereg.md).
import glob, os, pickle
import numpy as np
from scipy.stats import wilcoxon

P = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseD")
TASKS = {"T1": ("COG-BCI MATB 3-class", 0.642, 0.0552), "T2": ("STEW rest vs SIMKAP", 0.869, 0.0928), "T3": ("COG-BCI extreme binary", 0.723, 0.0552), "T4": ("ds003838 memory vs listening (within-dataset, within-task load contrast)", None, None)}
MODELS = ["labram", "cbramod", "biot", "reve"]
lines = []
def pr(s=""):
    print(s); lines.append(s)

def avg_seeds(res, model, init, scheme, pool, ls="true"):
    return np.mean([res[(model, init, scheme, s)]["rows"][(pool, ls)][:, 0] for s in range(3)], axis=0)  # per-subject, seed-averaged

for t, (title, ref, thr) in TASKS.items():
    res = {}
    for f in glob.glob(os.path.join(P, f"gate3p_{t}_*.pkl")):
        res.update(pickle.load(open(f, "rb")))
    pr(f"## {t}: {title} (reference spectral AUC {ref}, working threshold {thr})")
    pr("| Model | Pooling | Pretrained AUC (3 seeds mean, SD) | Random-init AUC | Pre - rand (Wilcoxon p) | Neg. control mean (reps) | Pretrained BAcc | Per-epoch-z AUC (pre / rand) | Crit.1 | Crit.2 | Crit.3 | Crit.4 |")
    pr("|---|---|---|---|---|---|---|---|---|---|---|---|")
    best = {}
    for m in MODELS:
        for pool in ("mean", "flat"):
            try:
                pre_seeds = [np.nanmean(res[(m, "pre", "native", s)]["rows"][(pool, "true")][:, 0]) for s in range(3)]
                pre = avg_seeds(res, m, "pre", "native", pool); rnd = avg_seeds(res, m, "rand", "native", pool)
                bacc = np.mean([np.nanmean(res[(m, "pre", "native", s)]["rows"][(pool, "true")][:, 1]) for s in range(3)])
                ctrl = [np.nanmean(res[(m, "pre", "native", 0)]["rows"][(pool, f"perm{r}")][:, 0]) for r in range(3)]
                ez_pre = np.mean([np.nanmean(res[(m, "pre", "epochz", s)]["rows"][(pool, "true")][:, 0]) for s in range(3)])
                ez_rnd = np.mean([np.nanmean(res[(m, "rand", "epochz", s)]["rows"][(pool, "true")][:, 0]) for s in range(3)])
            except KeyError:
                pr(f"| {m} | {pool} | (missing) |"); continue
            d = pre - rnd
            ok = ~np.isnan(d)
            p = wilcoxon(d[ok]).pvalue
            c1 = abs(np.mean(ctrl) - 0.5) <= 0.05
            c2 = np.std(pre_seeds, ddof=1) <= 0.02
            c3 = (d[ok].mean() > 0) and p < 0.05
            best[m] = max(best.get(m, -1), np.mean(pre_seeds))
            pr(f"| {m} | {pool} | {np.mean(pre_seeds):.3f} (SD {np.std(pre_seeds, ddof=1):.3f}) | {np.nanmean(rnd):.3f} | {d[ok].mean():+.3f} (p={p:.3g}) | {np.mean(ctrl):.3f} ({', '.join(f'{c:.2f}' for c in ctrl)}) | {bacc:.3f} | {ez_pre:.3f} / {ez_rnd:.3f} | {'ok' if c1 else 'FAIL'} | {'ok' if c2 else 'unstable'} | {'ok' if c3 else 'no'} | |")
    for m in MODELS:
        if m in best:
            if ref is None:
                pr(f"- {m}: best-pooling pretrained AUC {best[m]:.3f} (reference level, plain faithful spectral view on the same split: 0.568; no threshold pre-registered for T4)")
            else:
                pr(f"- {m}: best-pooling pretrained AUC {best[m]:.3f}; criterion 4 (>= {ref - thr:.3f}): {'met' if best[m] >= ref - thr else 'NOT met'}")
    pr()
open(os.path.join(P, "GATE3P_results_table.md"), "w").write("\n".join(lines))
