# Pre-E3 report tables (everything computed from the stored result pickles; reuses pe_report helpers). Writes reports/phaseE/PRE_E3_tables.md.
import os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pe_report as R

FMS, OUTF = R.FMS, os.path.join(R.OUT, "PRE_E3_tables.md")
E1, CL, EN, P3 = R.load("e1_w"), R.load("classical_"), R.load("eegnet_"), R.load("p3_")
CTRL = {**R.load("controls_")}
CONSTRUCT = {"C1": "harmonized extreme, COG-BCI -> STEW (cross-dataset)", "C2": "harmonized extreme, STEW -> COG-BCI (cross-dataset)", "C3": "MATB graded 3-class (within-dataset)",
             "C4": "within-task load contrast, memory vs listening (within-dataset)", "D1": "COG-BCI harmonized extreme (within-dataset)", "D2": "STEW rest vs SIMKAP (within-dataset)"}
out = []; w = out.append


def subj(cell):
    return list(E1[(cell, "labram", "pre", 0)]["prim"]["subjects"])


def fm(cell, m, init="pre", variant="prim"):
    a, s, n = R.fm_arm(E1, cell, m, init, variant); assert s is None or list(s) == subj(cell); return a


def cls(cell, name):
    es = [CL[(cell, name, s)] for s in range(3)]; assert all(list(e["subjects"]) == subj(cell) for e in es); return np.nanmean([e["auc"] for e in es], 0)


def net(cell, name):
    es = [EN[(cell, name, s)] for s in range(3)]; assert all(list(e["subjects"]) == subj(cell) for e in es); return np.nanmean([e["auc"] for e in es], 0)


def best_cls(cell):
    v = {u: float(np.nanmean([np.nanmean(CL[(cell, u, s)]["val"]) for s in range(3)])) for u in ("spectral", "riem", "csp")}
    return max(v, key=v.get), v


def mean(a): return float(np.nanmean(a))


# ---- descriptive A0 table
w("## T0. Mean per-subject AUC by cell and method (seed-averaged; A0 access level; one construct per column, see header)\n")
w("Access level A0 (no target data) for every column except the A1 rows in T3. Construct per cell: " + "; ".join(f"**{c}** {v}" for c, v in CONSTRUCT.items()) + ".\n")
cells = ["C1", "C2", "C3", "C4", "D1", "D2"]
w("| method | " + " | ".join(cells) + " |\n|---|" + "---|" * len(cells))
for m in FMS:
    for init in ("pre", "rand"): w(f"| {m} ({'pretrained' if init == 'pre' else 'random-init'}, primary setting) | " + " | ".join(f"{mean(fm(c, m, init)):.3f}" for c in cells) + " |")
for u in ("spectral", "riem", "csp"): w(f"| classical: {u} | " + " | ".join(f"{mean(cls(c, u)):.3f}" + ("\u2020" if any(CL[(c, u, s)].get("_csp_fallbacks") for s in range(3)) else "") for c in cells) + " |")
w("| EEGNet ERM | " + " | ".join(f"{mean(net(c, 'erm')):.3f}" for c in cells) + " |")
w("| view chosen by validation AUC (classical) | " + " | ".join(best_cls(c)[0] for c in cells) + " |\n")
w("\u2020 = at least one CSP numerical-fallback fit among the seeds (D2: 1 in seed 1, 2 in seed 2; item 15).\n")
w("Validation AUCs behind the classical-view choice (mean over folds and seeds; training/source subjects only): " + "; ".join(f"{c}: " + ", ".join(f"{u} {x:.3f}" for u, x in best_cls(c)[1].items()) for c in cells) + ".\n")


def fam(name, cell_list, access, construct):
    comps = []
    for c in cell_list:
        bc = best_cls(c)[0]
        for m in FMS: comps.append((f"{c}: {m} pretrained - random-init", fm(c, m), fm(c, m, "rand")))
        for m in FMS: comps.append((f"{c}: {m} - {bc} (validation-chosen classical)", fm(c, m), cls(c, bc)))
        for m in FMS: comps.append((f"{c}: {m} - EEGNet ERM", fm(c, m), net(c, "erm")))
        for i, a in enumerate(FMS):
            for b in FMS[i + 1:]: comps.append((f"{c}: {a} - {b}", fm(c, a), fm(c, b)))
    w(f"> Access level: **{access}**. Construct: **{construct}**. Pretrained arm, primary setting, seed-averaged per-subject AUC.\n")
    w(R.family_table(name, comps))


fam("F1", ["C1", "C2"], "A0", "harmonized extreme, cross-dataset")
fam("F2a", ["C3"], "A0", "MATB graded 3-class, within-dataset")
fam("F2b", ["C4"], "A0", "within-task load contrast (memory vs listening), within-dataset")
fam("F2c", ["D1", "D2"], "A0", "harmonized extreme, within-dataset")

# ---- F3 (A1)
comps = []
for c in ("C1", "C2"):
    comps += [(f"{c}: EA + Riemannian - Riemannian", cls(c, "ea_riem"), cls(c, "riem")), (f"{c}: EA + CSP - CSP", cls(c, "ea_csp"), cls(c, "csp")),
              (f"{c}: re-centering + Riemannian - Riemannian", cls(c, "recenter_riem"), cls(c, "riem"))]
    comps += [(f"{c}: EA + {m} probe - {m} probe (no alignment)", cls(c, f"ea_{m}"), fm(c, m)) for m in FMS]
    comps += [(f"{c}: CORAL-EEGNet - EEGNet ERM", net(c, "coral"), net(c, "erm")), (f"{c}: DANN-EEGNet - EEGNet ERM", net(c, "dann"), net(c, "erm"))]
w("> Access level: **A1** (unlabeled target data; EA, re-centering, CORAL, DANN) versus the A0 version of the same method. Construct: **harmonized extreme, cross-dataset**. Rows containing a CSP view with fallback fits are listed in T5.\n")
w(R.family_table("F3", comps))

# ---- F4 (A2, frozen label efficiency; primary split A)
KS = [0, 5, 10, 20, 50]
def p3(cell, m, init, key, k, split="A"):
    es = [P3[(cell, m, init, s)][split][k][key] for s in range(3)]; return np.nanmean(es, 0)
w("## T4. Frozen label efficiency (P3), mean AUC over target subjects, primary split (support = sessions 1-2 prefix, query = session 3). Access level A2 for k > 0; k = 0 is the A0 population reference.\n")
w("> Construct: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded; D1 COG-BCI harmonized extreme. 'personal' = the held-out subject's own support; 'exchanged' = another subject's support; 'target-only' = random-init model trained on the k samples only.\n")
w("| cell | model | init | " + " | ".join(f"personal k={k}" for k in KS) + " | exchanged k=20 | exchanged k=50 | target-only k=50 |\n|---|---|---|" + "---|" * (len(KS) + 3))
for c in ("C2", "C3", "D1"):
    for m in FMS:
        for init in ("pre", "rand"):
            w(f"| {c} | {m} | {init} | " + " | ".join(f"{mean(p3(c, m, init, 'adapt', k)):.3f}" for k in KS) + f" | {mean(p3(c, m, init, 'exch', 20)):.3f} | {mean(p3(c, m, init, 'exch', 50)):.3f} | {mean(p3(c, m, init, 'tonly', 50)):.3f} |")
w("")
comps = []
for c in ("C2", "C3", "D1"):
    for m in FMS:
        for init in ("pre", "rand"):
            for k in (20, 50): comps.append((f"{c}: {m} {init} AUC(k={k}) - AUC(0)", p3(c, m, init, "adapt", k), p3(c, m, init, "adapt", 0)))
    for m in FMS:
        for k in (20, 50): comps.append((f"{c}: {m} pretrained personal - exchanged at k={k}", p3(c, m, "pre", "adapt", k), p3(c, m, "pre", "exch", k)))
w("> Access level: **A2** (k labeled target samples). Constructs as in T4. Differences are against the k = 0 reference of the same arm.\n")
w(R.family_table("F4", comps))

# ---- sensitivity variants (descriptive)
w("## T6. Sensitivity variants (descriptive; pretrained arm, A0; mean AUC; the setting chosen for the primary configuration is reused)\n")
w("| cell | model | primary | alternative pooling | per-epoch z-score | REVE attention pooling |\n|---|---|---|---|---|---|")
for c in cells:
    for m in FMS:
        es = [E1[(c, m, "pre", s)] for s in range(3)]
        g = lambda v: f"{np.nanmean([np.nanmean(e[v]['auc']) for e in es]):.3f}" if v in es[0] else "-"
        w(f"| {c} | {m} | {g('prim')} | {g('alt')} | {g('ez')} | {g('attn')} |")
w("")

# ---- secondary S cells (descriptive)
w("## T7. Secondary cross-dataset cells S1-S4 (CONSTRUCT-MISMATCHED: memory-vs-listening mapped to low/high; descriptive; never pooled with C1-C4; A0)\n")
w("| cell | " + " | ".join(FMS) + " | spectral | riem | csp | EEGNet ERM |\n|---|" + "---|" * 8)
for c in ("S1", "S2", "S3", "S4"):
    w(f"| {c} | " + " | ".join(f"{mean(fm(c, m)):.3f}" for m in FMS) + " | " + " | ".join(f"{mean(cls(c, u)):.3f}" for u in ("spectral", "riem", "csp")) + f" | {mean(net(c, 'erm')):.3f} |")
w("")

# ---- named comparators that the predictions mention but that are not the validation-chosen view (descriptive; MDE from the real paired differences; no p-values or q)
w("## T8. Comparators named in the predictions that are not the validation-chosen classical view (descriptive; A0; MDE from the real paired differences of that comparison; 'indistinguishable' where |difference| < MDE; no p-values, outside the registered families)\n")
w("| cell | comparison | n | mean diff (A - B) | MDE | reading |\n|---|---|---|---|---|---|")
named = []
for m in FMS: named.append(("C1", f"{m} - spectral", fm("C1", m), cls("C1", "spectral")))
named += [("C3", "reve - csp", fm("C3", "reve"), cls("C3", "csp")), ("C3", "reve - spectral", fm("C3", "reve"), cls("C3", "spectral")), ("C3", "labram - spectral", fm("C3", "labram"), cls("C3", "spectral")),
          ("C4", "reve - spectral", fm("C4", "reve"), cls("C4", "spectral")), ("C4", "reve - csp", fm("C4", "reve"), cls("C4", "csp")),
          ("D1", "reve - riem", fm("D1", "reve"), cls("D1", "riem")), ("D2", "reve - riem", fm("D2", "reve"), cls("D2", "riem"))]
for c, lab, a, b in named:
    r = R.compare(a, b); read = "indistinguishable" if abs(r["diff"]) < r["mde"] else ("A > B" if r["diff"] > 0 else "A < B")
    w(f"| {c} | {lab} | {r['n']} | {r['diff']:+.3f} | {r['mde']:.3f} | {read} |")
w("")
open(OUTF, "w").write("\n".join(out)); print("\n".join(out))
