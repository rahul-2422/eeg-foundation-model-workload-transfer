# Supplementary rebalanced control (AMENDMENT_rebalanced_control_2026-10-22.md): per-unit table, correlation, and the decision rule fixed before running.
import pickle, numpy as np
from scipy.stats import pearsonr, spearmanr
O = "reports/phaseE/"; ld = lambda f: pickle.load(open(O + f, "rb"))
e = {**ld("e1_wA.pkl"), **ld("e1_wB.pkl")}; cl = ld("classical_wA.pkl"); en = ld("eegnet_wB.pkl")
fro = {**ld("controls_fm.pkl"), **ld("controls_cls.pkl"), **ld("controls_eegnet.pkl")}; reb = {**ld("rebalanced_fm.pkl"), **ld("rebalanced_oth.pkl")}
true = lambda cell, kind, u: float(np.nanmean(e[(cell, u, "pre", 0)]["prim"]["auc"] if kind == "fm" else (cl if kind == "cls" else en)[(cell, u, 0)]["auc"] if True else 0))
rows = []
for (cell, kind, u), r in sorted(reb.items()):
    f = fro[(cell, kind, u)]["reps"]; rb = r["reps"]
    rows.append((cell, f"{kind}:{u}", true(cell, kind, u), f.mean(), f.std(ddof=1), rb.mean(), rb.std(ddof=1), r["csp_fallbacks"], r["fitlog"]["n_nonconverged"] if isinstance(r["fitlog"], dict) else None))
L = ["| cell | unit | true-label AUC (seed 0) | frozen control mean | frozen rep SD | REBALANCED mean | rebalanced rep SD | \\|rebal - 0.5\\| | CSP fallbacks |", "|---|---|---|---|---|---|---|---|---|"]
for c, u, t, fm, fs, rm, rs, fb, nc in rows: L.append(f"| {c} | {u} | {t:.4f} | {fm:.4f} | {fs:.4f} | {rm:.4f} | {rs:.4f} | {abs(rm - .5):.4f} | {fb} |")
t = np.array([r[2] for r in rows]); dev = np.array([r[3] - .5 for r in rows]); n = len(rows)
rp, rs_ = pearsonr(t, dev)[0], spearmanr(t, dev)[0]; ra, rsa = pearsonr(t, np.abs(dev))[0], spearmanr(t, np.abs(dev))[0]
mx = max(abs(r[5] - .5) for r in rows); cross = [(r[0], r[1]) for r in rows if abs(r[5] - .5) > 0.03]
L += ["", f"Units: {n} (D1 and D2, 8 each). Correlation across units between true-label AUC and the FROZEN control's deviation from 0.5 (descriptive, no p-values):",
      f"- signed deviation (frozen mean - 0.5): Pearson r = {rp:+.3f}, Spearman rho = {rs_:+.3f}", f"- absolute deviation: Pearson r = {ra:+.3f}, Spearman rho = {rsa:+.3f}",
      f"", f"Decision rule (fixed before running): every rebalanced unit within 0.5 +/- 0.03? **{'YES' if not cross else 'NO'}** (largest |rebalanced mean - 0.5| = {mx:.4f}; crossing units: {cross or 'none'}).",
      f"Non-converged fits in rebalanced runs: {sum((r[8] or 0) for r in rows)}; CSP fallbacks: {sum(r[7] for r in rows)}."]
open(O + "REBALANCED_control_results.md", "w").write("# Rebalanced control results (added after the escalation; see AMENDMENT_rebalanced_control_2026-10-22.md)\n\n" + "\n".join(L) + "\n"); print("\n".join(L))
