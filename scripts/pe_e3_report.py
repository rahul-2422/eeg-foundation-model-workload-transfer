# E3 results: families F5 and F6 (PHASE_E_prereg.md Section 7), same format as the pre-E3 report (BH-FDR and Holm within the family, MDE from the real paired differences).
# Writes reports/phaseE/E3_tables.md (tables + cost accounting).
import collections, glob, os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pe_report as R

O = R.OUT; FMS = R.FMS; out = []; w = out.append
E1 = R.load("e1_w"); F5 = R.load("e3_f5_w"); F6 = R.load("e3_f6_w"); NS = 5
CONSTRUCT = {"C1": "harmonized extreme, COG-BCI -> STEW (cross-dataset)", "C2": "harmonized extreme, STEW -> COG-BCI (cross-dataset)", "C3": "MATB graded 3-class (within-dataset)", "D1": "COG-BCI harmonized extreme (within-dataset)"}
NF = {"C1": 1, "C2": 1, "C3": 29}


def frozen(cell, m, init):
    a, s, n = R.fm_arm(E1, cell, m, init); return a, list(s)


def ft(cell, m, init, mode):
    arrs, subs = [], None
    for seed in range(NS):
        a, s = [], []
        for f in range(NF[cell]):
            r = F5[(cell, m, init, mode, seed, f)]; a += list(r["auc"]); s += list(r["subjects"])
        arrs.append(a); subs = s if subs is None else subs; assert s == subs
    return np.nanmean(arrs, 0), subs


def f6(cell, m, init, kind, k):
    """seed-averaged per-subject AUC; kind in k0 / personal / exch / tonly"""
    subs = sorted({key[4] for key in F6 if key[0] == cell and key[1] == m and key[2] == init}); v = []
    for h in subs:
        v.append(np.mean([F6[(cell, m, init, s, h)]["k0"] if kind == "k0" else F6[(cell, m, init, s, h)][kind][k] for s in range(NS)]))
    return np.array(v), subs


# ---------------------------------------------------------------- F5
w("## T9. F5: mean per-subject AUC, frozen probe vs fine-tuned (A0; no target data; 5 seeds fine-tuned, 3 seeds frozen)\n")
w("Constructs: " + "; ".join(f"**{c}** {CONSTRUCT[c]}" for c in ("C1", "C2", "C3")) + ". Fine-tuned = LoRA (rank 4, alpha 8) or full fine-tuning, 20 epochs, learning rate chosen on source-only validation subjects (implementation notes items 17 and 19).\n")
w("| model | init | cell | frozen probe | LoRA | full | LoRA - frozen | full - frozen |\n|---|---|---|---|---|---|---|---|")
for c in ("C1", "C2", "C3"):
    for m in FMS:
        for init in ("pre", "rand"):
            fz, sf = frozen(c, m, init); lo, sl = ft(c, m, init, "lora"); fu, su = ft(c, m, init, "full"); assert sf == sl == su, (c, m, init)
            w(f"| {m} | {init} | {c} | {np.nanmean(fz):.3f} | {np.nanmean(lo):.3f} | {np.nanmean(fu):.3f} | {np.nanmean(lo) - np.nanmean(fz):+.3f} | {np.nanmean(fu) - np.nanmean(fz):+.3f} |")
w("")
comps = []
for c in ("C1", "C2", "C3"):
    for m in FMS:
        for init in ("pre", "rand"):
            for mode in ("lora", "full"): comps.append((f"{c}: {m} {init} {mode} - frozen probe", ft(c, m, init, mode)[0], frozen(c, m, init)[0]))
w("> Access level: **A0** (no target data; fine-tuned and frozen arms both see source/training subjects only). Constructs as in T9 (C1, C2 cross-dataset harmonized extreme; C3 MATB graded). Primary pooling and setting of Section 4 for the frozen arm.\n")
w(R.family_table("F5", comps))

w("## T10. Pretrained minus random-init gap under fine-tuning (descriptive; A0; MDE from the real paired differences; 'indistinguishable' where |diff| < MDE; no p-values; outside the registered families)\n")
w("| cell | model | frozen gap | gap MDE | LoRA gap | MDE | full gap | MDE |\n|---|---|---|---|---|---|---|---|")
for c in ("C1", "C2", "C3"):
    for m in FMS:
        cells_ = []
        for a, b in ((frozen(c, m, "pre")[0], frozen(c, m, "rand")[0]), (ft(c, m, "pre", "lora")[0], ft(c, m, "rand", "lora")[0]), (ft(c, m, "pre", "full")[0], ft(c, m, "rand", "full")[0])):
            r = R.compare(a, b); cells_ += [f"{r['diff']:+.3f}" + ("" if abs(r["diff"]) >= r["mde"] else " (ind.)"), f"{r['mde']:.3f}"]
        w(f"| {c} | {m} | " + " | ".join(cells_) + " |")
w("")

# ---------------------------------------------------------------- F6
KS = [5, 10, 20, 50]
w("## T11. F6: LoRA label efficiency, mean per-subject AUC over target subjects (query = session 3; 5 seeds; A2 for k > 0, k = 0 is the A0 population reference)\n")
w("> Constructs: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded 3-class; D1 COG-BCI harmonized extreme (within-dataset). 'personal' = the held-out subject's own k per class; 'exchanged' = the next subject's support applied to this subject's base; 'target-only' = same initial encoder, zero LoRA update, fresh head, trained only on the k samples.\n")
w("| cell | model | init | k=0 | " + " | ".join(f"personal k={k}" for k in KS) + " | exchanged k=10 | exchanged k=50 | target-only k=50 |\n|---|---|---|---|" + "---|" * (len(KS) + 3))
for c in ("C2", "C3", "D1"):
    for m in FMS:
        for init in ("pre", "rand"):
            row = [f"{np.nanmean(f6(c, m, init, 'k0', 0)[0]):.3f}"] + [f"{np.nanmean(f6(c, m, init, 'personal', k)[0]):.3f}" for k in KS]
            row += [f"{np.nanmean(f6(c, m, init, 'exch', 10)[0]):.3f}", f"{np.nanmean(f6(c, m, init, 'exch', 50)[0]):.3f}", f"{np.nanmean(f6(c, m, init, 'tonly', 50)[0]):.3f}"]
            w(f"| {c} | {m} | {init} | " + " | ".join(row) + " |")
w("")
comps = []
for c in ("C2", "C3", "D1"):
    for m in FMS:
        for init in ("pre", "rand"): comps.append((f"{c}: {m} {init} AUC(k=50) - AUC(0)", f6(c, m, init, "personal", 50)[0], f6(c, m, init, "k0", 0)[0]))
    for m in FMS: comps.append((f"{c}: {m} pretrained personal - exchanged at k=50", f6(c, m, "pre", "personal", 50)[0], f6(c, m, "pre", "exch", 50)[0]))
    for m in FMS: comps.append((f"{c}: {m} pretrained k=10 - random-init k=50", f6(c, m, "pre", "personal", 10)[0], f6(c, m, "rand", "personal", 50)[0]))
w("> Access level: **A2** (k labeled target samples; the k = 0 reference is A0). Constructs as in T11. LoRA only (item 17 d: full fine-tuning not added).\n")
w(R.family_table("F6", comps))


# ---------------------------------------------------------------- T12 descriptive: fine-tuned vs task-specific comparators (A0 vs A0)
CL = R.load("classical_"); EN = R.load("eegnet_")
def cls_(c, u): return np.nanmean([CL[(c, u, s)]["auc"] for s in range(3)], 0)
def net_(c): return np.nanmean([EN[(c, "erm", s)]["auc"] for s in range(3)], 0)
w("## T12. Fine-tuned pretrained FMs against the A0 task-specific comparators (descriptive; A0 vs A0; MDE from the real paired differences; 'indistinguishable' where |diff| < MDE; no p-values; outside the registered families)\n")
w("| cell | model | mode | AUC | vs EEGNet ERM (diff, reading) | vs spectral view (diff, reading) | vs validation-chosen classical (view, diff, reading) |\n|---|---|---|---|---|---|---|")
def rd(a, b):
    r = R.compare(a, b); return f"{r['diff']:+.3f} ({'ind.' if abs(r['diff']) < r['mde'] else ('A>B' if r['diff'] > 0 else 'A<B')}, MDE {r['mde']:.3f})"
for c in ("C1", "C2", "C3"):
    vals = {u: float(np.nanmean([np.nanmean(CL[(c, u, s)]["val"]) for s in range(3)])) for u in ("spectral", "riem", "csp")}; bc = max(vals, key=vals.get)
    for m in FMS:
        for mode in ("lora", "full"):
            a = ft(c, m, "pre", mode)[0]
            w(f"| {c} | {m} | {mode} | {np.nanmean(a):.3f} | {rd(a, net_(c))} | {rd(a, cls_(c, 'spectral'))} | {bc}: {rd(a, cls_(c, bc))} |")
w("")

# ---------------------------------------------------------------- cost
w("## C1. Compute used (GPU-h) against the projections\n")
sec = collections.defaultdict(float)
for (cell, m, init, mode, seed, f), r in F5.items():
    sec["f5_fit"] += r["sec_tune"] + r["sec_refit"] + r["sec_eval"]; sec["f6prep"] += r["sec_f6prep"]; sec[f"f5_{m}_{init}"] += r["sec_tune"] + r["sec_refit"] + r["sec_eval"]
excl = [k for k, r in F6.items() if r["sec_total"] > 1500]
for k, r in F6.items():
    if k in excl: continue
    sec["f6"] += r["sec_total"]; sec[f"f6_{k[1]}_{k[2]}"] += r["sec_total"]
w(f"- **F5 (E3 fits):** {sec['f5_fit'] / 3600:.1f} GPU-h (single worker; sum of per-fit seconds = wall-clock GPU time), against the item 17 projection of 97.1 GPU-h (formula) and the 100 GPU-h trigger; the monitor's final projection was 94.4 GPU-h (ratio 0.973). **No trigger fired.** The two groups timed while two workers briefly shared the GPU are in this sum at their (inflated) measured seconds, so the figure is slightly conservative.")
w(f"- **F6 prep inside F5 (adapter learning-rate selection):** {sec['f6prep'] / 3600:.1f} GPU-h. **F6 (base D1 fits and adapters):** {sec['f6'] / 3600:.1f} GPU-h (excluding {len(excl)} record(s) whose seconds span a pause: {excl}). F6 total {(sec['f6'] + sec['f6prep']) / 3600:.1f} GPU-h against the 40 GPU-h budget and the monitor's projection of 22.2 GPU-h (the first projection, from CBraMod seed 0, was 17.6 GPU-h). The k grid stayed at {{0, 5, 10, 20, 50}}.")
w(f"- **E3 total (F5 + F6 + prep):** {(sec['f5_fit'] + sec['f6'] + sec['f6prep']) / 3600:.1f} GPU-h. The B14 diagnostic ran on CPU (about 10 minutes, 2 threads) and cost no GPU time.")
w("\n| block | F5 GPU-h | F6 GPU-h |\n|---|---|---|")
for m in FMS:
    for init in ("pre", "rand"): w(f"| {m}:{init} | {sec[f'f5_{m}_{init}'] / 3600:.2f} | {sec[f'f6_{m}_{init}'] / 3600:.2f} |")
cnt = collections.Counter((k[3], r["lr"]) for k, r in F5.items()); div = sum(1 for r in F5.values() for v in r["val"].values() if v == -np.inf)
d6 = sum(1 for r in F6.values() for t in ("personal", "exch", "tonly") for v in r[t].values() if v == -1.0)
w(f"\n**Retries and fallbacks in E3:** the logistic-regression retry rule (item 14) and the CSP fallback (item 15) do not apply to fine-tuning; none occurred. Non-finite losses: {div} of {len(F5) * 4} tuning fits diverged, 0 refits diverged, {d6} of {len(F6) * 12} F6 adapter fits diverged (no run stopped).")
w("Chosen learning rates (F5 groups): " + "; ".join(f"{mode} {lr:g}: {n}" for (mode, lr), n in sorted(cnt.items())) + ". The grid edges (1e-5 and 1e-3) were chosen in " + f"{sum(n for (mo, lr), n in cnt.items() if lr in (1e-5, 1e-3))} of {sum(cnt.values())} groups.")
open(os.path.join(O, "E3_tables.md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
