# Sensitivity analyses (implementation notes item 20): (A) "sensitivity: EOG-proxy on COG-BCI" for C1 and C2 at A0, (B) learning-rate grid extension for C1 and C2. Exploratory / sensitivity: cannot change a registered reading.
# Reads the primary results (reports/phaseE) and the sensitivity results (reports/phaseE/eog_proxy, reports/phaseE/lr_sens, reports/phaseE/e3_lrs_w.pkl). Writes reports/phaseE/SENSITIVITY_tables.md.
import glob, os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pe_report as R

O = R.OUT; FMS = R.FMS; out = []; w = out.append
EOG = os.path.join(O, "eog_proxy"); LRS_DIR = os.path.join(O, "lr_sens")
_log = os.path.join(EOG, "arm.log")     # fail safe: without these inputs the report would be rewritten with its sections missing
if not (os.path.exists(_log) and "COMPLETE" in open(_log).read() and os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "cogbci", "stage1b_eogproxy_2s"))):
    sys.exit("pe_sensitivity_report.py needs the EOG-proxy run log and data/cogbci/stage1b_eogproxy_2s (not published); reports/phaseE/SENSITIVITY_tables.md left unchanged")
def ld(d, prefix):
    r = {}
    for f in sorted(glob.glob(os.path.join(d, prefix + "*.pkl"))): r.update(pickle.load(open(f, "rb")))
    return r
E1, CL, EN = R.load("e1_w"), R.load("classical_"), R.load("eegnet_")
CTRL = R.load("controls_"); F5 = R.load("e3_f5_w")
CONS = {"C1": "harmonized extreme, COG-BCI -> STEW (cross-dataset)", "C2": "harmonized extreme, STEW -> COG-BCI (cross-dataset)"}


def fmA(E, c, m): a, s, n = R.fm_arm(E, c, m, "pre"); return a, list(s)
def clsA(C, c, u): es = [C[(c, u, s)] for s in range(3)]; return np.nanmean([e["auc"] for e in es], 0), list(es[0]["subjects"])
def netA(N, c): es = [N[(c, "erm", s)] for s in range(3)]; return np.nanmean([e["auc"] for e in es], 0), list(es[0]["subjects"])


# ================================================================ A. EOG-proxy
if os.path.exists(os.path.join(EOG, "arm.log")) and "COMPLETE" in open(os.path.join(EOG, "arm.log")).read():
    E1s, CLs, ENs, CTs = ld(EOG, "e1_w"), ld(EOG, "classical_"), ld(EOG, "eegnet_"), ld(EOG, "controls_")
    w("## S-A. Sensitivity: EOG-proxy cleaning on COG-BCI's own 14 channels (A0; C1 and C2; pretrained frozen probes in the primary setting, 3 classical views, EEGNet ERM; 3 seeds; same tuning)\n")
    w("Label: **sensitivity**, never merged into or substituted for the primary numbers (`PROTOCOL.md` Sec. 15, implementation notes item 20 1 d). The primary arm cleans COG-BCI with full-montage ICA + ICLabel and STEW with the EOG proxy; this arm cleans COG-BCI with the STEW method. C1: COG-BCI is the **source** (STEW target unchanged); C2: COG-BCI is the **target** (STEW source unchanged). Differences are sensitivity - primary, paired by target subject; 'indistinguishable' = |difference| < that comparison's MDE or q >= 0.05 within the 16-comparison sensitivity family.\n")
    # retention
    import pickle as pk
    rows = []
    for lab in ("rest_eo", "matb_diff", "nback_2"):
        fs = glob.glob(os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "stage1b_eogproxy_2s", lab, "*.pkl")); tot = kept = nex = ncomp = nb = 0
        for f in fs:
            t = pk.load(open(f, "rb")); m = t[3]; tot += m["n_total"]; kept += m["n_kept"]; nex += m["n_ica_excluded"]; ncomp += m["n_ica_comp"]; nb += len(m["bads"])
        rows.append((lab, len(fs), tot, kept, kept / tot, nex / len(fs), nb))
    w("**Epoch retention and cleaning counts of the re-cleaning (per condition; STEW rule for comparison: a recording needs >= 30% retention):**\n")
    w("| condition | recordings | epochs before rejection | kept | retention | mean ICA components removed per recording | bad channels interpolated (total) |\n|---|---|---|---|---|---|---|")
    for lab, n, tot, kept, ret, ex, nb in rows: w(f"| {lab} | {n} | {tot} | {kept} | {ret:.3f} | {ex:.2f} | {nb} |")
    w("")
    import epoch_store  # sensitivity store subject list vs primary
    units = [(f"{m} pretrained frozen probe", lambda E, N, C, c, m=m: fmA(E, c, m)) for m in FMS] + [(f"classical {u}", lambda E, N, C, c, u=u: clsA(C, c, u)) for u in ("spectral", "riem", "csp")] + [("EEGNet ERM", lambda E, N, C, c: netA(N, c))]
    comps, meta = [], []
    w("| cell | unit | primary AUC | sensitivity AUC | diff (sens - primary) | MDE | n subjects |\n|---|---|---|---|---|---|---|")
    tab = []
    for c in ("C1", "C2"):
        for name, f in units:
            ap, sp = f(E1, EN, CL, c); asn, ss = f(E1s, ENs, CLs, c)
            if sp != ss:
                common = [s for s in sp if s in ss]; ap = np.array([ap[sp.index(s)] for s in common]); asn = np.array([asn[ss.index(s)] for s in common])
            comps.append((f"{c}: {name}", asn, ap)); r = R.compare(asn, ap); tab.append(f"| {c} | {name} | {np.nanmean(ap):.3f} | {np.nanmean(asn):.3f} | {r['diff']:+.3f} | {r['mde']:.3f} | {r['n']} |")
    out += tab; w("")
    w(R.family_table("S-A (sensitivity family, 16 comparisons, BH-FDR and Holm within the family)", comps))
    # does any registered F1 reading change? FM vs EEGNet ERM and FM vs the validation-chosen classical view
    def best(C, c): v = {u: float(np.nanmean([np.nanmean(C[(c, u, s)]["val"]) for s in range(3)])) for u in ("spectral", "riem", "csp")}; return max(v, key=v.get)
    w("### Do the registered F1-type readings change? (FM vs EEGNet ERM and FM vs the validation-chosen classical view; reading = sign if |diff| >= MDE and q < 0.05 within the 16-comparison set of that arm)\n")
    w("| cell | comparison | primary: diff (MDE), reading | sensitivity: diff (MDE), reading | changed? |\n|---|---|---|---|---|")
    for c in ("C1", "C2"):
        P, S = [], []
        for arm, (E, N, C), acc in (("p", (E1, EN, CL), P), ("s", (E1s, ENs, CLs), S)):
            bc = best(C, c)
            for m in FMS:
                a = fmA(E, c, m)[0]; acc.append((f"{m} - EEGNet ERM", a, netA(N, c)[0])); acc.append((f"{m} - {bc} (validation-chosen)", a, clsA(C, c, bc)[0]))
        qp = R.bh([R.compare(a, b)["p"] for _, a, b in P]); qs = R.bh([R.compare(a, b)["p"] for _, a, b in S])
        for (lab, a, b), (lab2, a2, b2), q1, q2 in zip(P, S, qp, qs):
            r1, r2 = R.compare(a, b), R.compare(a2, b2)
            rd = lambda r, q: "A > B" if (q < 0.05 and r["diff"] >= r["mde"]) else "A < B" if (q < 0.05 and r["diff"] <= -r["mde"]) else "indistinguishable"
            x1, x2 = rd(r1, q1), rd(r2, q2); w(f"| {c} | {lab} (sens. comparator: {lab2.split(' - ')[1]}) | {r1['diff']:+.3f} ({r1['mde']:.3f}), {x1} | {r2['diff']:+.3f} ({r2['mde']:.3f}), {x2} | {'**yes**' if x1 != x2 else 'no'} |")
    w("")
    # ---- added family (item 21 4): each pretrained frozen FM vs the spectral view and vs CSP, primary vs sensitivity arm
    def cmps(E, C, tag):
        out_ = []
        for c in ("C1", "C2"):
            for m in FMS:
                a = fmA(E, c, m)[0]
                for v in ("spectral", "csp"): out_.append((f"{c}: {m} - {v}", a, clsA(C, c, v)[0]))
        return out_
    cp, cs = cmps(E1, CL, "p"), cmps(E1s, CLs, "s")
    rp, rs = [R.compare(a, b) for _, a, b in cp], [R.compare(a, b) for _, a, b in cs]; qp, qs = R.bh([r["p"] for r in rp]), R.bh([r["p"] for r in rs])
    rdg = lambda r, q: "A > B" if (q < 0.05 and r["diff"] >= r["mde"]) else "A < B" if (q < 0.05 and r["diff"] <= -r["mde"]) else "indistinguishable"
    w("### S-A2. Added family (item 21 4): each pretrained frozen FM vs the spectral view and vs CSP (A0; same cleaning of COG-BCI in both views being compared; 16 comparisons per arm, BH-FDR within each arm's family)\n")
    w("Primary arm = COG-BCI cleaned by full-montage ICA + ICLabel; sensitivity arm = COG-BCI cleaned by the EOG-proxy method (matched to STEW). Same format as the other family tables; the primary reading sits next to the sensitivity reading.\n")
    w("| comparison (A = FM, B = classical view) | n | primary: diff | primary MDE | primary q | primary reading | sensitivity: diff | sensitivity MDE | sensitivity d_z | p | q (BH) | Holm | sensitivity reading | reading changed? |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    hs = R.holm([r["p"] for r in rs]); chg = 0
    for (lab, _, _), r1, q1, r2, q2, h2 in zip(cp, rp, qp, rs, qs, hs):
        x1, x2 = rdg(r1, q1), rdg(r2, q2); chg += x1 != x2
        w(f"| {lab} | {r2['n']} | {r1['diff']:+.3f} | {r1['mde']:.3f} | {q1:.3g} | {x1} | {r2['diff']:+.3f} | {r2['mde']:.3f} | {r2['dz']:+.2f} | {r2['p']:.2g} | {q2:.3g} | {h2:.3g} | {x2} | {'**yes**' if x1 != x2 else 'no'} |")
    w(f"\nReadings that change between the primary and the sensitivity arm: {chg} of 16.\n")
    c1 = [(lab, rdg(r2, q2), r2) for (lab, _, _), r2, q2 in zip(cs, rs, qs) if lab.startswith("C1") and lab.endswith("spectral")]
    c1p = [(lab, rdg(r1, q1)) for (lab, _, _), r1, q1 in zip(cp, rp, qp) if lab.startswith("C1") and lab.endswith("spectral")]
    below = [lab.split(" - ")[0].split(": ")[1] for lab, x, r in c1 if x == "A < B"]
    holds = len(below) == 4
    rel = {lab.split(" - ")[0].split(": ")[1]: (x, r) for lab, x, r in c1}
    pri = {lab.split(" - ")[0].split(": ")[1]: x for lab, x in c1p}
    NM = {"labram": "LaBraM", "cbramod": "CBraMod", "biot": "BIOT", "reve": "REVE"}
    above = [m for m in FMS if rel[m][0] == "A < B"]; notab = [m for m in FMS if rel[m][0] != "A < B"]
    C1_LINE = ("**C1, matched cleaning (one line):** the spectral view " + ("is above every frozen FM in C1" if len(above) == 4 else "is NOT above every frozen FM in C1")
               + ": it is above " + (" and ".join(f"{NM[m]} ({-rel[m][1]['diff']:.3f}, MDE {rel[m][1]['mde']:.3f})" for m in above) if above else "none") + (" and indistinguishable from " + " and ".join(f"{NM[m]} ({-rel[m][1]['diff']:.3f}, MDE {rel[m][1]['mde']:.3f})" for m in notab) if notab else "")
               + "; with the primary (ICLabel) cleaning it was above all four (" + ", ".join(f"{NM[m]} {pri[m]}" for m in FMS) + "). A0, sensitivity arm, readings by |diff| >= MDE and q < 0.05 in the added 16-comparison family.")
    w(C1_LINE + "\n")
    # controls
    w("### Balanced-flip controls of the sensitivity arm (frozen design: 20 repetitions, criterion |mean - 0.5| <= 0.03; descriptive)\n")
    w("| cell | unit | mean of repetition means | repetition SD | \\|mean - 0.5\\| | crossing |\n|---|---|---|---|---|---|")
    ncross = 0
    for (c, k, u), r in sorted(CTs.items()):
        mu, sd = float(r["reps"].mean()), float(r["reps"].std(ddof=1)); cr = abs(mu - .5) > 0.03; ncross += cr
        w(f"| {c} | {k}:{u} | {mu:.4f} | {sd:.4f} | {abs(mu - .5):.4f} | {'**CROSS**' if cr else ''} |")
    w(f"\nCrossings: **{ncross} of {len(CTs)}** units (the primary family had 2 of 98; the expected number for a family of this size is well below 1, so any crossing is reported but is not an escalation trigger of the frozen design, which counts over the 98-cell family).\n")
else:
    w("## S-A. EOG-proxy sensitivity: not yet complete\n")

# ================================================================ B. LR grid
LRS = ld(O, "e3_lrs_w")
if LRS:
    w("## S-B. Learning-rate grid sensitivity (C1 and C2; fine-tuning arms get 3e-6 and 3e-3, EEGNet ERM 1e-4 and 3e-2; selection among 6 values by the registered source-only validation rule, ties to the lower value)\n")
    w(f"Groups completed: {len(LRS)} of 160 fine-tuning groups. Exploratory; cannot change a registered reading.\n")
    import collections
    ch = collections.Counter(); tot = collections.Counter(); edge = collections.Counter()
    for (c, m, i, md, s), r in LRS.items():
        tot[(m, md)] += 1; ch[(m, md)] += int(r["changed"]); edge[(m, md)] += int(r["best_lr"] in (3e-6, 3e-3))
    w("| model | mode | groups | best of 6 differs from the registered choice | a new value (3e-6 or 3e-3) wins |\n|---|---|---|---|---|")
    for k in sorted(tot): w(f"| {k[0]} | {k[1]} | {tot[k]} | {ch[k]} | {edge[k]} |")
    w(f"| **all** | | {sum(tot.values())} | {sum(ch.values())} | {sum(edge.values())} |\n")
    # effect on AUC
    comps = []
    for (c, m, i, md, s), r in sorted(LRS.items()): pass
    w("Mean per-subject AUC, registered grid vs 6-value grid (seed-averaged, pretrained and random-init):\n")
    w("| cell | model | init | mode | registered 4-value grid | 6-value grid | diff |\n|---|---|---|---|---|---|---|")
    NS = 5
    def get(src, c, m, i, md, sd):
        return src[(c, m, i, md, sd)]["auc"] if src is LRS else F5[(c, m, i, md, sd, 0)]["auc"]
    sens_auc = {}
    for c in ("C1", "C2"):
        for m in FMS:
            for i in ("pre", "rand"):
                for md in ("lora", "full"):
                    if not all((c, m, i, md, s) in LRS for s in range(NS)): continue
                    a6 = np.nanmean([get(LRS, c, m, i, md, s) for s in range(NS)], 0); a4 = np.nanmean([get(F5, c, m, i, md, s) for s in range(NS)], 0); sens_auc[(c, m, i, md)] = (a4, a6)
                    w(f"| {c} | {m} | {i} | {md} | {np.nanmean(a4):.3f} | {np.nanmean(a6):.3f} | {np.nanmean(a6) - np.nanmean(a4):+.3f} |")
    w("")
    # EEGNet
    EN6 = ld(LRS_DIR, "eegnet_")
    netg = collections.Counter(); nfit = 0
    for (c, md_, s), r in EN.items():
        if md_ != "erm": continue
        st = np.asarray(r["setting"]); g = np.unique(st) if c in ("C1", "C2", "S1", "S2", "S3", "S4") else st
        for v in (g if c not in ("C1", "C2", "S1", "S2", "S3", "S4") else [st[0]]): netg[float(v)] += 1; nfit += 1
    edge4 = netg[3e-4] + netg[1e-2]
    w(f"**EEGNet ERM, registered grid {{3e-4, 1e-3, 3e-3, 1e-2}}: chosen values over all {nfit} fits (cells x seeds x folds, one fit per cross-dataset cell and seed):** " + ", ".join(f"{k:g}: {v}" for k, v in sorted(netg.items())) + f". **Grid-edge rate {edge4}/{nfit} = {edge4 / nfit:.1%}** (FMs: 909 of 2,480 groups = 37%).\n")
    if EN6:
        w("EEGNet ERM, 6-value grid {1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2} (C1 and C2, 3 seeds): chosen values " + ", ".join(f"{c} seed {s}: {float(np.unique(r['setting'])[0]):g}" for (c, m, s), r in sorted(EN6.items())) + ". Mean AUC 4-value vs 6-value: " + "; ".join(f"{c} {np.nanmean([EN[(c, 'erm', s)]['auc'] for s in range(3)]):.3f} -> {np.nanmean([EN6[(c, 'erm', s)]['auc'] for s in range(3)]):.3f}" for c in ("C1", "C2")) + ".\n")
    # T12 recompute
    if EN6 and sens_auc:
        w("### T12 readings under the 6-value grids (fine-tuned pretrained FM vs EEGNet ERM and vs the spectral view; |difference| vs MDE only, as T12)\n")
        w("| cell | model | mode | T12 vs EEGNet (registered grid) | vs EEGNet (6-value grids, both sides) | T12 vs spectral (registered) | vs spectral (6-value FM grid) | any reading changed? |\n|---|---|---|---|---|---|---|---|")
        nchg = 0
        for c in ("C1", "C2"):
            net4 = netA(EN, c)[0]; net6 = np.nanmean([EN6[(c, "erm", s)]["auc"] for s in range(3)], 0); spec = clsA(CL, c, "spectral")[0]
            for m in FMS:
                for md in ("lora", "full"):
                    if (c, m, "pre", md) not in sens_auc: continue
                    a4, a6 = sens_auc[(c, m, "pre", md)]
                    def rd(a, b): r = R.compare(a, b); return ("ind." if abs(r["diff"]) < r["mde"] else ("A>B" if r["diff"] > 0 else "A<B")), r
                    x1, r1 = rd(a4, net4); x2, r2 = rd(a6, net6); x3, r3 = rd(a4, spec); x4, r4 = rd(a6, spec); chg = (x1 != x2) or (x3 != x4); nchg += chg
                    w(f"| {c} | {m} | {md} | {r1['diff']:+.3f} {x1} | {r2['diff']:+.3f} {x2} | {r3['diff']:+.3f} {x3} | {r4['diff']:+.3f} {x4} | {'**yes**' if chg else 'no'} |")
        w(f"\n**T12 readings that change under the 6-value grids: {nchg} of {2 * 4 * 2} (cell, model, mode) rows.**\n")
else:
    w("## S-B. Learning-rate grid sensitivity: not yet run\n")
open(os.path.join(O, "SENSITIVITY_tables.md"), "w").write("\n".join(out) + "\n"); print("\n".join(out)[:3000])
