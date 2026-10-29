# Phase 5 figures (PNG) from the stored results: F5 (frozen vs fine-tuned), F6 (AUC vs k with population reference, exchanged and target-only arms), T12 (fine-tuned FMs vs EEGNet ERM and the spectral view, with MDE bars).
# Palette: first three slots of the validated reference palette (blue, orange, aqua; `validate_palette.js --pairs all` passes; aqua is below 3:1 on the surface, so every series also has its own marker shape and a direct label).
# Usage: python scripts/phase5_figures.py     -> reports/phase5/figures/{F5_frozen_vs_finetuned,F6_auc_vs_k,T12_vs_comparators}.png
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
import pe_report as R

OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phase5", "figures"); os.makedirs(OUT, exist_ok=True)
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
B, O, A_ = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
FMS = R.FMS; E1, F5, F6, CL, EN = R.load("e1_w"), R.load("e3_f5_w"), R.load("e3_f6_w"), R.load("classical_"), R.load("eegnet_")
NAMES = {"labram": "LaBraM", "cbramod": "CBraMod", "biot": "BIOT", "reve": "REVE"}
CHANCE = {"C1": .5, "C2": .5, "C3": 1 / 3}; NF = {"C1": 1, "C2": 1, "C3": 29}
TITLE = {"C1": "C1  COG-BCI → STEW (extreme)", "C2": "C2  STEW → COG-BCI (extreme)", "C3": "C3  MATB 3-class (LOSO)", "D1": "D1  COG-BCI extreme (LOSO)"}


def frozen(c, m, init): return R.fm_arm(E1, c, m, init)[0]


def ft(c, m, init, mode):
    arr = []
    for s in range(5):
        a = []
        for f in range(NF[c]): a += list(F5[(c, m, init, mode, s, f)]["auc"])
        arr.append(a)
    return np.nanmean(arr, 0)


def foot(fig, text): fig.text(0.01, 0.005, text, fontsize=7.5, color=INK2, ha="left", va="bottom")


# ---------------------------------------------------------------- F5
rows = [(c, m, i, md) for c in ("C1", "C2", "C3") for m in FMS for i in ("pre", "rand") for md in ("lora", "full")]
cmp_ = [R.compare(ft(c, m, i, md), frozen(c, m, i)) for c, m, i, md in rows]; q = R.bh([x["p"] for x in cmp_]); sig = {r: (qq < 0.05 and x["diff"] >= x["mde"]) for r, x, qq in zip(rows, cmp_, q)}
fig, axes = plt.subplots(2, 3, figsize=(11.5, 6.2), sharey="row")
for ri, init in enumerate(("pre", "rand")):
    for ci, c in enumerate(("C1", "C2", "C3")):
        ax = axes[ri, ci]; ax.axhline(CHANCE[c], color=INK2, lw=0.8, ls=(0, (3, 3)))
        for mi, m in enumerate(FMS):
            xs = mi + np.array([-0.22, 0, 0.22]); vals = [np.nanmean(frozen(c, m, init)), np.nanmean(ft(c, m, init, "lora")), np.nanmean(ft(c, m, init, "full"))]
            ax.plot(xs, vals, color=INK2, lw=0.8, alpha=0.5, zorder=1)
            for x, v, col, mk, md in zip(xs, vals, (B, O, A_), ("o", "s", "D"), (None, "lora", "full")):
                filled = True if md is None else sig[(c, m, init, md)]
                ax.scatter([x], [v], s=34, marker=mk, facecolor=col if filled else SURF, edgecolor=col, linewidth=1.4, zorder=3)
        ax.set_xticks(range(4)); ax.set_xticklabels([NAMES[m] for m in FMS]); ax.set_xlim(-0.6, 3.6)
        if ri == 0: ax.set_title(TITLE[c], fontsize=9.5, color=INK, loc="left")
        if ci == 0: ax.set_ylabel(f"{'pretrained' if init == 'pre' else 'random-init'}\nmean per-subject AUC")
        if ri == 0 and ci == 0:
            for lab, col, mk, (dx, dy) in (("frozen probe", B, "o", (0, 0)), ("LoRA", O, "s", (0, 0)), ("full fine-tuning", A_, "D", (0, 0))): pass
fig.legend(handles=[plt.Line2D([], [], marker="o", color=B, lw=0, label="frozen probe (3 seeds)"), plt.Line2D([], [], marker="s", color=O, lw=0, label="LoRA (5 seeds)"), plt.Line2D([], [], marker="D", color=A_, lw=0, label="full fine-tuning (5 seeds)"),
                    plt.Line2D([], [], marker="o", mfc=SURF, mec=INK2, color=INK2, lw=0, label="hollow = not above frozen by more than the MDE at q < 0.05")], loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0.03, 1, 0.94)); foot(fig, "A0, no target data. Dashed line = chance. F5 family (48 comparisons, BH-FDR, MDE per comparison). LOSO scores are dependent: tests are optimistic.")
fig.savefig(os.path.join(OUT, "F5_frozen_vs_finetuned.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- F6
KS = [0, 5, 10, 20, 50]


def f6mean(c, m, init, kind, k):
    subs = sorted({key[4] for key in F6 if key[0] == c and key[1] == m and key[2] == init})
    return np.nanmean([np.mean([F6[(c, m, init, s, h)]["k0"] if kind == "k0" else F6[(c, m, init, s, h)][kind][k] for s in range(5)]) for h in subs])


fig, axes = plt.subplots(3, 4, figsize=(12, 7.6), sharex=True)
for ri, c in enumerate(("C2", "C3", "D1")):
    for mi, m in enumerate(FMS):
        ax = axes[ri, mi]; k0 = f6mean(c, m, "pre", "k0", 0); xs = np.arange(5)
        ax.axhline(k0, color=INK2, lw=1.0, ls=(0, (4, 3)), zorder=1)
        series = (("personal", B, "o"), ("exch", O, "s"), ("tonly", A_, "D"))
        for kind, col, mk in series:                      # only the personal adapter starts at the k = 0 reference (it IS the base at k = 0); exchanged and target-only exist for k > 0 only
            ys = ([k0] if kind == "personal" else [np.nan]) + [f6mean(c, m, "pre", kind, k) for k in KS[1:]]
            ax.plot(xs, ys, color=col, lw=1.8, marker=mk, ms=4.5, zorder=3)
        ax.plot(xs, [f6mean(c, m, "rand", "k0", 0)] + [f6mean(c, m, "rand", "personal", k) for k in KS[1:]], color=INK2, lw=1.0, marker="o", ms=3, mfc=SURF, alpha=0.8, zorder=2)
        ax.set_xticks(xs); ax.set_xticklabels([str(k) for k in KS])
        if ri == 0: ax.set_title(NAMES[m], fontsize=10, loc="left")
        if mi == 0: ax.set_ylabel(f"{c}\nmean per-subject AUC")
        if ri == 2: ax.set_xlabel("labeled target samples per class, k")
fig.legend(handles=[plt.Line2D([], [], color=B, marker="o", label="personal adapter (pretrained)"), plt.Line2D([], [], color=O, marker="s", label="exchanged adapter (another subject's support)"),
                    plt.Line2D([], [], color=A_, marker="D", label="target-only (fresh head on the k samples)"), plt.Line2D([], [], color=INK2, ls=(0, (4, 3)), label="population reference (k = 0)"),
                    plt.Line2D([], [], color=INK2, marker="o", mfc=SURF, lw=1, label="personal adapter (random-init)")], loc="upper center", ncol=3, frameon=False, fontsize=8.2, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0.04, 1, 0.92)); foot(fig, "A2 for k > 0 (k = 0 = A0 reference). LoRA, 5 seeds, query = session 3. No arm beats k = 0 by more than the MDE (F6). Each panel has its own y-scale.")
fig.savefig(os.path.join(OUT, "F6_auc_vs_k.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- T12
def cls_(c, u): return np.nanmean([CL[(c, u, s)]["auc"] for s in range(3)], 0)
def net_(c): return np.nanmean([EN[(c, "erm", s)]["auc"] for s in range(3)], 0)


fig, axes = plt.subplots(1, 3, figsize=(12.5, 5.4), sharey=True)
labels = [(m, md) for m in FMS for md in ("lora", "full")]
for ci, c in enumerate(("C1", "C2", "C3")):
    ax = axes[ci]; ax.axvline(0, color=INK2, lw=0.8)
    for ri, (m, md) in enumerate(labels):
        a = ft(c, m, "pre", md); y0 = len(labels) - 1 - ri
        for off, (comp, col, mk) in zip((0.16, -0.16), ((net_(c), B, "o"), (cls_(c, "spectral"), O, "s"))):
            r = R.compare(a, comp); inside = abs(r["diff"]) < r["mde"]
            ax.barh(y0 + off, 2 * r["mde"], left=-r["mde"], height=0.26, color=GRID, zorder=1, edgecolor="none")
            ax.scatter([r["diff"]], [y0 + off], s=34, marker=mk, facecolor=SURF if inside else col, edgecolor=col, linewidth=1.4, zorder=3)
            if c == "C1" and m == "reve" and md == "full" and col == B:
                ax.annotate("+0.098 vs MDE 0.091:\nnot established", (r["diff"], y0 + off), xytext=(r["diff"] + 0.06, y0 + 1.1), fontsize=7.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.set_yticks(range(len(labels))); ax.set_yticklabels([f"{NAMES[m]} {'LoRA' if md == 'lora' else 'full'}" for m, md in reversed(labels)]); ax.set_title(TITLE[c], fontsize=9.5, loc="left")
    ax.set_xlabel("AUC difference (fine-tuned FM − comparator)"); ax.set_xlim(-0.30, 0.30)
fig.legend(handles=[plt.Line2D([], [], color=B, marker="o", lw=0, label="vs EEGNet ERM"), plt.Line2D([], [], color=O, marker="s", lw=0, label="vs spectral view"),
                    plt.Line2D([], [], color=GRID, lw=8, label="± MDE of that comparison (grey bar)"), plt.Line2D([], [], marker="o", mfc=SURF, mec=INK2, color=INK2, lw=0, label="hollow = inside the MDE (indistinguishable)")],
           loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0.03, 1, 0.93)); foot(fig, "A0 vs A0, pretrained FMs after fine-tuning (5 seeds); comparators 3 seeds. Descriptive, outside the registered families: |difference| vs MDE only, no p-values. MDEs are optimistic (dependent LOSO scores).")
fig.savefig(os.path.join(OUT, "T12_vs_comparators.png"), dpi=160); plt.close(fig)
print("figures written to", os.path.abspath(OUT))
