# Registered secondary metrics from STORED values only (implementation notes item 20 2): per-subject balanced accuracy (at the source-fitted decision rule: argmax of the class-balanced probe/network) and the AUC minus
# balanced-accuracy gap. Macro-F1 on the natural distribution and anything needing per-epoch predictions are NOT stored and are NOT computed here; recalibration is "unspecified, not run".
import collections, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pe_report as R

O = R.OUT; FMS = R.FMS; out = []; w = out.append
E1, CL, EN, P3, F5, F6 = R.load("e1_w"), R.load("classical_"), R.load("eegnet_"), R.load("p3_"), R.load("e3_f5_w"), R.load("e3_f6_w")
CELLS = ["C1", "C2", "C3", "C4", "D1", "D2", "S1", "S2", "S3", "S4"]
CONS = {"C1": "harmonized extreme, COG-BCI -> STEW (cross-dataset)", "C2": "harmonized extreme, STEW -> COG-BCI (cross-dataset)", "C3": "MATB graded 3-class", "C4": "ds003838 within-task load contrast",
        "D1": "COG-BCI harmonized extreme (within-dataset)", "D2": "STEW rest vs SIMKAP (within-dataset)", "S1": "construct-mismatched (secondary)", "S2": "construct-mismatched (secondary)", "S3": "construct-mismatched (secondary)", "S4": "construct-mismatched (secondary)"}
w("# Registered secondary metrics from stored values (implementation notes item 20 2)\n")
w("**What this file contains.** Mean per-subject ROC-AUC, mean per-subject balanced accuracy at the source-fitted decision rule (argmax of the class-balanced probe or network, so no threshold was tuned on target data), and their gap (AUC minus balanced accuracy), for every unit whose result file stores balanced accuracy: E1 frozen probes (primary setting), classical views and A1 methods, EEGNet (ERM, CORAL, DANN), and the E3 fine-tuned units (F5). All A0 unless a row says A1. Seed-averaged per subject first (E1, classical, EEGNet: 3 seeds; F5: 5 seeds).\n")
w("**What this file does not contain, and why (ask-before-recomputing list).** (1) **Macro-F1 on the natural class distribution: not computable for any unit**, because no per-epoch scores or predictions were stored; it needs the per-epoch predictions of every unit. (2) **Balanced accuracy for the E2 (P3 frozen label-efficiency) units and the F6 units**: only AUC arrays were stored there. (3) **Threshold-recalibration analysis for cross-dataset cells: unspecified, not run** (neither prereg Sec. 7 nor `PROTOCOL.md` defines a method; none invented). Recomputing (1) and (2) means rerunning the affected stages with predictions saved; nothing was recomputed.\n")
w("Balanced accuracy of the one-vs-rest macro score is the metric in `pe_e1.score` (sklearn `balanced_accuracy_score` on the argmax class). Chance for a 2-class cell is 0.5 and for C3 (3-class) 0.333, so the AUC minus bacc gap is not comparable across C3 and the binary cells.\n")


def seedavg(d, keyf, nseeds, f):
    es = [d[keyf(s)] for s in range(nseeds) if keyf(s) in d]
    return (np.nanmean([f(e)["auc"] for e in es], 0), np.nanmean([f(e)["bacc"] for e in es], 0)) if es else (None, None)


rows = collections.defaultdict(list)
for c in CELLS:
    for m in FMS:
        for init in ("pre", "rand"):
            a, b = seedavg(E1, lambda s: (c, m, init, s), 3, lambda e: e["prim"]); rows[c].append((f"{m} {'pretrained' if init == 'pre' else 'random-init'} frozen probe", "A0", a, b))
    for u in ("spectral", "riem", "csp"):
        a, b = seedavg(CL, lambda s: (c, u, s), 3, lambda e: e); rows[c].append((f"classical {u}", "A0", a, b))
    a, b = seedavg(EN, lambda s: (c, "erm", s), 3, lambda e: e); rows[c].append(("EEGNet ERM", "A0", a, b))
    if c in ("C1", "C2"):
        for u in ("ea_riem", "ea_csp", "recenter_riem") + tuple(f"ea_{m}" for m in FMS):
            a, b = seedavg(CL, lambda s: (c, u, s), 3, lambda e: e); rows[c].append((f"{u}", "A1", a, b))
        for u in ("coral", "dann"):
            a, b = seedavg(EN, lambda s: (c, u, s), 3, lambda e: e); rows[c].append((f"EEGNet {u.upper()}", "A1", a, b))
for c in ("C1", "C2", "C3"):
    nf = 29 if c == "C3" else 1
    for m in FMS:
        for init in ("pre", "rand"):
            for mode in ("lora", "full"):
                A_, B_ = [], []
                for s in range(5):
                    a, b = [], []
                    for f in range(nf): r = F5[(c, m, init, mode, s, f)]; a += list(r["auc"]); b += list(r["bacc"])
                    A_.append(a); B_.append(b)
                rows[c].append((f"{m} {'pretrained' if init == 'pre' else 'random-init'} {mode} fine-tuned (F5)", "A0", np.nanmean(A_, 0), np.nanmean(B_, 0)))
for c in CELLS:
    w(f"## {c}: {CONS[c]}\n")
    w("| unit | access | mean AUC | mean balanced accuracy | AUC - bacc gap | subjects |\n|---|---|---|---|---|---|")
    for name, acc, a, b in rows[c]:
        if a is None: continue
        w(f"| {name} | {acc} | {np.nanmean(a):.3f} | {np.nanmean(b):.3f} | {np.nanmean(a) - np.nanmean(b):+.3f} | {len(a)} |")
    w("")
open(os.path.join(O, "SECONDARY_METRICS.md"), "w").write("\n".join(out) + "\n"); print(len(out), "lines")
