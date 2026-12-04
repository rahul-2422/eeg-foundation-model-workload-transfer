# Paper figures, plotting only. Every input is read with `git show results-v1.2:<path>`; nothing is fitted or tested here, nothing under reports/ or data/ is written.
# Writes results/figures/<name>.{pdf,png} and results/figures/data/<name>.csv (exactly the values plotted).
# Usage: .venv/bin/python scripts/results_figures.py [function names...]      Check: .venv/bin/python scripts/results_figures_check.py
import csv, io, os, pickle, re, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "figures"); DATA = os.path.join(OUT, "data"); TABLES = os.path.join(ROOT, "results", "tables"); TAG = "results-v1.2"
PE = "reports/phaseE/"
DOUBLE = 17.5 / 2.54                                    # all figures are double-column width (17.5 cm)
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3df", "#d8d7d2"
# validated 8-slot categorical palette (dataviz skill, light mode); marker shape is the secondary encoding
METHODS = {"labram": ("LaBraM", "#2a78d6", "o"), "cbramod": ("CBraMod", "#eb6834", "s"), "biot": ("BIOT", "#1baf7a", "^"), "reve": ("REVE", "#eda100", "D"),
           "eegnet": ("EEGNet", "#e87ba4", "v"), "spectral": ("spectral", "#008300", "P"), "riem": ("Riemannian", "#4a3aa7", "X"), "csp": ("CSP", "#e34948", "p")}
FMS = ["labram", "cbramod", "biot", "reve"]
CELL = {"C1": "C1: COG-BCI to STEW", "C2": "C2: STEW to COG-BCI", "C3": "C3: COG-BCI MATB, 3-class", "C4": "C4: ds003838, memory vs listening", "D1": "D1: within COG-BCI", "D2": "D2: within STEW"}
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "DejaVu Sans"], "font.size": 7.5, "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "pdf.fonttype": 42, "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.5, "text.color": INK, "axes.labelcolor": INK})


def blob(path):
    return open(os.path.join(ROOT, path), "rb").read()


def text(path):
    return blob(path).decode()


def table(path, heading):
    """rows (dicts) of the first markdown table after the first line starting with `heading`"""
    lines = text(path).splitlines(); i = next(i for i, l in enumerate(lines) if l.startswith(heading)); rows = []
    for l in lines[i + 1:]:
        if l.startswith("#"): break
        if l.startswith("|"):
            if not l.startswith("|---"): rows.append([c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]])
        elif rows: break
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def pkls(*names):
    d = {}
    for n in names: d.update(pickle.loads(blob(PE + n)))
    return d


def save(fig, name, rows):
    sub, base = os.path.split(name); dd = os.path.join(OUT, sub, "data"); os.makedirs(dd, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".pdf"), metadata={"CreationDate": None}); fig.savefig(os.path.join(OUT, name + ".png"), dpi=300); plt.close(fig)
    with open(os.path.join(dd, base + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(name, len(rows), "rows")


def panel(ax, letter, dx=0.0, dy=4):
    ax.annotate(f"({letter})", (0, 1), xycoords="axes fraction", xytext=(dx, dy), textcoords="offset points", fontsize=9, fontweight="bold", va="bottom", ha="left", annotation_clip=False)


def mh(key, filled=True, **kw):
    name, col, mk = METHODS[key]
    return Line2D([], [], marker=mk, color=col, mfc=col if filled else "white", lw=0, ms=5, label=kw.get("label", name))


# ---------------------------------------------------------------- diagrams (design facts and project history only)
class Canvas:
    """axes in cm with the origin at the top left"""
    def __init__(self, h_cm):
        self.fig = plt.figure(figsize=(DOUBLE, h_cm / 2.54)); ax = self.ax = self.fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 17.5); ax.set_ylim(h_cm, 0); ax.axis("off")

    def box(self, x, y, w, h, lines, edge=INK2, fill="white", lw=0.8, size=7):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=fill, ec=edge, lw=lw))
        step = size * 0.0430; y0 = y + h / 2 - step * (len(lines) - 1) / 2
        for i, l in enumerate(lines):
            bold = l.startswith("*")
            self.ax.text(x + w / 2, y0 + i * step, l.lstrip("*"), ha="center", va="center", fontsize=size, fontweight="bold" if bold else "normal")

    def arrow(self, x0, y0, x1, y1):
        self.ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.8, shrinkA=0, shrinkB=0, mutation_scale=8))

    def text(self, x, y, s, **kw):
        self.ax.text(x, y, s, **{"va": "center", "ha": "left", "fontsize": 7, **kw})


def facts(rows):
    """rows of (item, value, source file at the tag, quoted source text); the check script verifies each quote"""
    return [dict(item=i, value=v, source=s, quote=q) for i, v, s, q in rows]


def fig1_design():
    c = Canvas(15.75)
    c.text(0.2, 0.3, "(a) Datasets", fontweight="bold", fontsize=9)
    c.box(0.6, 0.65, 4.7, 1.15, ["*COG-BCI", "29 subjects, three sessions"])
    c.box(6.4, 0.65, 4.7, 1.15, ["*STEW", "34 subjects retained"])
    c.box(12.2, 0.65, 4.7, 1.15, ["*ds003838", "65 subjects"])
    for x in (2.95, 8.75, 14.55): c.arrow(x, 1.8, x, 2.35)
    c.ax.plot([0.6, 16.9], [2.35, 2.35], color=INK2, lw=0.8)
    c.text(0.2, 2.85, "(b) Cells (train and test setups)", fontweight="bold", fontsize=9)
    c.box(0.6, 3.2, 5.0, 2.35, ["*Primary cross-dataset", "extreme label", "(rest vs demanding task)", "C1: COG-BCI to STEW", "C2: STEW to COG-BCI"], edge=INK, lw=1.4)
    c.box(5.9, 3.2, 5.7, 2.35, ["*Within-dataset", "C3: COG-BCI MATB, 3-class", "C4: ds003838 memory vs listening", "D1: COG-BCI rest vs demanding", "D2: STEW rest vs SIMKAP"])
    c.box(11.9, 3.2, 5.0, 2.35, ["*Secondary cross-dataset", "S1 to S4: ds003838 with", "COG-BCI or STEW, each way", "(construct mismatch,", "never pooled with the others)"])
    c.ax.patches[-1].set_linestyle((0, (3, 2)))
    c.box(0.6, 5.85, 16.3, 0.6, ["Common front end for every dataset: 14 channels, 128 Hz, 2 s epochs"], fill="#f3f2ef", edge="#f3f2ef")
    c.text(0.2, 6.95, "(c) Access to target data", fontweight="bold", fontsize=9)
    c.box(0.6, 7.3, 4.3, 1.95, ["*None", "source or training", "subjects only", "*Used in every cell"])
    c.box(5.2, 7.3, 5.2, 1.95, ["*Unlabeled target data", "Euclidean alignment,", "re-centering, CORAL, DANN", "*Used in C1 and C2 only"])
    c.box(10.7, 7.3, 6.2, 1.95, ["*Up to 50 labeled epochs per class", "frozen-probe and LoRA calibration,", "k = 5, 10, 20, 50", "*Used in C2, C3 and D1 only"])
    c.text(0.2, 9.75, "(d) Methods", fontweight="bold", fontsize=9)
    c.text(0.6, 10.25, "Four foundation models, each with a randomly initialized twin; used as a frozen probe or fine-tuned (LoRA, full)")
    c.text(0.6, 10.65, "Fine-tuning ran in C1 to C3; LoRA calibration ran in C2, C3 and D1")
    for i, m in enumerate(FMS):
        x = 0.6 + i * 4.13; name, col, _ = METHODS[m]
        c.box(x, 10.95, 1.85, 1.15, ["*" + name, "pretrained"], edge=col, lw=2)
        c.box(x + 2.0, 10.95, 1.85, 1.15, ["*" + name, "randomly", "initialized"], edge=col, lw=1)
        c.ax.patches[-1].set_linestyle((0, (3, 2)))
    c.text(0.6, 12.45, "Task-specific comparators")
    for i, (m, sub) in enumerate((("spectral", "pipeline"), ("riem", "pipeline"), ("csp", "pipeline"), ("eegnet", "supervised network"))):
        name, col, _ = METHODS[m]; x = 0.6 + i * 4.13                  # comparators: square neutral box with a coloured left bar
        c.ax.add_patch(Rectangle((x, 12.7), 3.85, 0.95, fc="#f3f2ef", ec=INK2, lw=0.6)); c.ax.add_patch(Rectangle((x, 12.7), 0.3, 0.95, fc=col, ec="none"))
        for j, (line, w) in enumerate(((name, "bold"), (sub, "normal"))): c.text(x + 2.07, 13.02 + j * 0.31, line, ha="center", fontweight=w)
    c.box(0.6, 14.1, 16.3, 1.45, ["*Reading rule for a paired difference between two methods", "a difference only if at least its minimum detectable effect (MDE) and BH q < 0.05, otherwise indistinguishable,",
                                  "for registered comparisons; comparisons outside the registered families are read by the MDE alone"], edge=INK, lw=1)
    pre = PE + "PHASE_E_prereg.md"; rm = "reports/phase5/RESULTS_MASTER.md"
    save(c.fig, "fig1_study_design", facts([
        ("COG-BCI subjects", "29", pre, "| **C1 (primary)** | COG-BCI -> STEW"), ("COG-BCI sessions", "3", pre, "possible for COG-BCI targets only** (3 sessions)"),
        ("STEW subjects retained", "34", pre, "train 29, test 34"), ("ds003838 subjects", "65", pre, "both classes share one recording | 65 |"),
        ("C1", "COG-BCI to STEW", pre, "| **C1 (primary)** | COG-BCI -> STEW"), ("C2", "STEW to COG-BCI", pre, "| **C2 (primary)** | STEW -> COG-BCI"),
        ("C3", "COG-BCI MATB 3-class", pre, "| C3 | COG-BCI MATB 3-class, within-dataset"), ("C4", "ds003838 memory vs listening", pre, "(memory vs listening; Sec. 14 amendment)"),
        ("D1, D2", "rest vs demanding; rest vs SIMKAP", pre, "COG-BCI extreme and STEW rest-vs-SIMKAP within-dataset"), ("S1-S4", "ds003838 cross-dataset, secondary", pre, "ds003838 <-> COG-BCI and ds003838 <-> STEW cross-dataset"),
        ("channels", "14", pre, "Epochs: 2 s, 14 Emotiv channels, 128 Hz"), ("sampling rate Hz", "128", pre, "14 Emotiv channels, 128 Hz"), ("epoch length s", "2", pre, "Epochs: 2 s"),
        ("unlabeled-target methods", "Euclidean alignment, re-centering, CORAL, DANN", pre, "(re-centering, Euclidean alignment, CORAL/DANN target-domain batches)"),
        ("k grid", "5, 10, 20, 50", pre, "k in {0, 5, 10, 20, 50}"), ("foundation models", "LaBraM, CBraMod, BIOT, REVE", pre, "LaBraM, CBraMod, BIOT, REVE-Base"),
        ("random-init twins", "each foundation model", pre, "**Random-init control for every FM, in every cell**"), ("fine-tuning modes", "LoRA, full", pre, "FM LoRA (rank 4, alpha 8) and full fine-tuning"),
        ("comparators", "spectral, Riemannian, CSP, EEGNet", pre, "Spectral view (70-d relative log band-power, RBF-SVM)"),
        ("reading rule", "|difference| >= MDE and BH q < 0.05", rm, "'A > B' / 'A < B' needs both"),
        ("outside registered families", "read by the MDE alone", PE + "E3_tables.md", "'indistinguishable' where |diff| < MDE; no p-values; outside the registered families"),
        ("primary label", "extreme label (rest vs demanding)", pre, 'harmonized "extreme" (rest vs demanding)'),
        ("no target data", "every cell (cross-dataset)", pre, "**P2 cross-dataset, source only, A0**"), ("no target data", "every cell (within-dataset)", pre, "**P1 within-dataset LOSO, A0.** Cells C3, C4, D1, D2."),
        ("unlabeled target data cells", "C1, C2", pre, "**F3** (A1, cells C1 and C2)"), ("labeled epoch cells", "C2, C3, D1", pre, "**P3 for frozen probes (E2, family F4)** on the COG-BCI targets C2, C3, D1"),
        ("fine-tuning cells", "C1, C2, C3", pre, "**F5** (fine-tuned vs frozen, A0, only if E3 runs; cells C1, C2, C3)"), ("LoRA calibration cells", "C2, C3, D1", pre, "**F6** (A2, fine-tuned label efficiency, only if E3 runs; cells C2, C3, D1)")]))


def figS2_progression():
    pr, dv, fz, oq = "PROGRESS.md", "reports/phase5/DEVIATIONS.md", PE + "FROZEN_VERSION.md", "PROGRESS.md"
    # (phase, date label, box lines, [(ISO date or "", source, quoted source text)])
    steps = [
        ("Original plan", "25 Sep; 5 Oct 2026", ["*Plan: reproduce the published SCDA results", "did not reproduce"],
         [("2026-09-25", pr, "## 2026-09-25 — Project reframed: Wang et al. 2024 (SCDA) replaces MSDG-FT as primary baseline"), ("2026-10-05", oq, "## B7 — Full joint grid (B2 x B3 x B4 x B6) still caps ~30 points below Wang et al.'s reported numbers — [ANSWERED 2026-10-05]")]),
        ("Phase A", "6 Oct 2026", ["*Gate 1: physiology check", "pass"], [("2026-10-06", pr, "## 2026-10-06 (cont.) — A1 complete: positive control passes cleanly; Gate 1 PASSES")]),
        ("Phase A", "7 Oct 2026", ["*Gate 2: reproduce the dataset authors' result", "fail"], [("2026-10-07", pr, "## 2026-10-07 (cont.) — Arm 2 n-back complete: Gate 2 FAILS decisively")]),
        ("Phase A", "9 Oct 2026", ["*Gate 2 failure traced to a", "recording-identity confound"], [("2026-10-09", pr, "## 2026-10-09 — A2b diagnostics: P1 not supported, P2 strongly confirmed")]),
        ("Phase B", "10 Oct 2026", ["*Evaluation protocol frozen"], [("2026-10-10", pr, "## 2026-10-10 (cont.) — Phase B day 1: `PROTOCOL.md` frozen")]),
        ("Phase C", "15 Oct 2026", ["*Dataset decision: Neuro2021 dropped", "as a duplicate of COG-BCI"], [("2026-10-15", pr, "Neuro2021 is dropped from the study.")]),
        ("Phase C", "15 Oct 2026", ["*Dataset decision: ds003838 added"], [("2026-10-15", pr, "**ds003838:** Section 14 amendment applied (within-task load contrast).")]),
        ("Phases C, D", "", ["*Model decision: REVE added;", "foundation models integrated"], [("", dv, "REVE-Base added (Phase C/D)")]),
        ("Phase E", "18 Oct 2026", ["*Phase E plan frozen"], [("2026-10-18", fz, "(d79e33a), 2026-10-18")]),
        ("Phase E", "19 Oct 2026", ["*Stop 1: a probe fit failed to converge", "one retry rule added"], [("2026-10-19", dv, "| A4 | 2026-10-19 | **Escalation 1")]),
        ("Phase E", "20 Oct 2026", ["*Stop 2: a stage exceeded twice its run-time estimate", "restarted before review"], [("2026-10-20", dv, "| A6 | 2026-10-20 | **E1b run-time trigger exceeded**")]),
        ("Phase E", "21 Oct 2026", ["*Stop 3: negative-control crossings", "frozen results left unchanged"], [("2026-10-21", dv, "| A7 | 2026-10-21 | **Escalation 2")]),
        ("Phase E", "22 Oct 2026", ["*Supplementary rebalanced control", "added afterwards and labeled as such"], [("2026-10-22", dv, "| A8 | 2026-10-22 | **Supplementary rebalanced control**")]),
        ("Phase E", "22 Oct 2026", ["*Go-ahead for fine-tuning and LoRA calibration", "with stated rules"], [("2026-10-22", dv, "| A11 | 2026-10-22 | **E3 approved under rules**")]),
        ("Phase E", "23 to 28 Oct 2026", ["*Fine-tuning and LoRA calibration run"], [("2026-10-23", pr, "**E3 launched 2026-10-23 00:11.**"), ("2026-10-28", pr, "## 2026-10-28 — E3 complete (F5, F6); stop")]),
        ("Phase E", "29 Oct 2026", ["*Sensitivity analyses after the primary results", "matched cleaning; learning-rate grid extension"],
         [("2026-10-29", pr, "**EOG-proxy sensitivity arm done**"), ("2026-10-29", pr, "**Learning-rate grid sensitivity done**")]),
        ("Phase 5", "29 Oct 2026", ["*Write-up inputs written: results master file,", "methods draft, deviations log, reporting checklist"],
         [("2026-10-29", pr, "- **Phase 5 inputs**: `reports/phase5/{RESULTS_MASTER,DEVIATIONS}.md`")]),
        ("Phase 5", "7 Nov 2026", ["*Comparison with the published SCDA", "numbers dropped"], [("2026-11-07", dv, "## D. Changed premise: the SCDA comparison is dropped (decision 2026-11-07")]),
        ("Phase 5", "25 to 29 Nov 2026", ["*Results tagged for the paper", "results-v1 (25 Nov)", "results-v1.1: corrected summary line (27 Nov)", "results-v1.2: confidence intervals, not yet pushed (29 Nov)"],
         [("2026-11-25", "git tag results-v1", "Frozen results for the paper (RESULTS_MASTER.md)"), ("2026-11-27", "git tag results-v1.1", "Results v1 with corrected 1.5 summary; numbers unchanged"),
          ("2026-11-29", "git tag results-v1.2", "Results v1.2: CI tables from stored scores added; numbers and readings unchanged")]),
    ]
    base, gap = 0.84, 0.24; heights = [max(base, 0.31 * len(st[2]) + 0.3) for st in steps]; c = Canvas(0.3 + sum(heights) + gap * (len(steps) - 1)); y, rows = 0.15, []
    for i, (ph, label, lines, sources) in enumerate(steps):
        h = heights[i]; heavy = "frozen" in lines[0] or lines[0].startswith("*Results tagged")
        c.text(0.4, y + h / 2, ph, fontweight="bold"); c.box(3.2, y, 10.2, h, lines, edge=INK if heavy else INK2, lw=1.4 if heavy else 0.8)
        c.text(13.8, y + h / 2, label or "no single date stated", color=INK if label else INK2)
        if i < len(steps) - 1: c.arrow(8.3, y + h, 8.3, y + h + gap)
        y += h + gap
        rows += [dict(order=i + 1, phase=ph, item=" ".join(l.lstrip("*") for l in lines), value=v, source=src, quote=q) for v, src, q in sources]
    save(c.fig, "figS2_progression", rows)


# ---------------------------------------------------------------- forest plots
def mark_marginal(ax, d, lo, hi, y):
    """one convention for marginal readings: an asterisk beyond the outer end of the interval"""
    ax.text(hi + 0.006 if d > 0 else lo - 0.006, y, "*", va="center", ha="left" if d > 0 else "right", fontsize=11, fontweight="bold")


def marginal_handle():
    return Line2D([], [], marker="$*$", color=INK, lw=0, ms=7, label="marginal reading: below 1.25 times its MDE")

def forest(name_, paired, height):
    ci = {s: table(PE + "CI_tables.md", f"## {s} (") for s in ("F1", "F2a", "F2b", "F2c", "T12", "T10")}
    reg = {r["comparison"]: r for s in ("F1", "F2a", "F2b", "F2c") for r in ci[s]}
    t12 = {(r["cell"], r["model"], r["mode"]): r for r in ci["T12"] if r["comparison"] == "vs EEGNet ERM"}
    t10 = {(r["cell"], r["model"], r["mode"]): r for r in ci["T10"]}
    # marginal registered readings, parsed from RESULTS_MASTER Part 4; any that falls on a plotted comparison is starred
    marg = set(re.findall(r"(C\d|D\d): (\w+) (pretrained - random-init|- EEGNet ERM)", text("reports/phase5/RESULTS_MASTER.md").split("## Part 4.")[1].split("## Part 5.")[0]))
    layout, y = [], 0.0
    for cell in ("C1", "C2", "C3", "C4", "D1", "D2"):
        layout.append(("head", y, CELL[cell])); y += 1
        for m in FMS: layout.append(("reg", y, (cell, m, "frozen"))); y += 1
        y += 0.2
    sep = y + 1.0; y += 2.5
    for cell in ("C1", "C2", "C3"):
        layout.append(("head", y, CELL[cell])); y += 1
        for m in FMS:
            if paired:                                       # one row per model: LoRA just above, full just below
                layout += [("desc", y - 0.12, (cell, m, "lora")), ("desc", y + 0.42, (cell, m, "full"))]; y += 1.3
            else:
                layout += [("desc", y, (cell, m, "lora")), ("desc", y + 1, (cell, m, "full"))]; y += 2
        y += 0.2
    fig = plt.figure(figsize=(DOUBLE, height / 2.54)); bottom, top = 1.15 / height, 1 - (1.45 if paired else 1.15) / height
    axes = [fig.add_axes([0.215, bottom, 0.375, top - bottom]), fig.add_axes([0.61, bottom, 0.38, top - bottom])]
    rows = []
    for p, (ax, letter) in enumerate(zip(axes, "ab")):
        ax.set_ylim(y - 0.3, -0.6); ax.set_xlim(-0.30, 0.30); ax.set_xticks([-0.2, -0.1, 0, 0.1, 0.2]); ax.axvline(0, color=INK2, lw=0.7, zorder=1); ax.grid(axis="x"); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.axhline(sep, color=INK, lw=1.1)
        for kind, yy, key in layout:
            if kind == "head": continue
            cell, m, md = key; name, col, mk = METHODS[m]
            if kind == "reg": r = reg[f"{cell}: {m} - EEGNet ERM" if p == 0 else f"{cell}: {m} pretrained - random-init"]; src = "CI_tables.md F1/F2"
            else: r = (t12 if p == 0 else t10)[(cell, m, md)]; src = "CI_tables.md T12" if p == 0 else "CI_tables.md T10"
            d, mde, lo, hi = (float(r[k]) for k in ("mean diff (A - B)", "MDE", "95% CI lower", "95% CI upper"))
            half = paired and kind == "desc"
            ax.barh(yy, 2 * mde, left=-mde, height=0.48 if half else 0.78, color=BAND, zorder=0, lw=0)
            ax.plot([lo, hi], [yy, yy], color=col, lw=1.1 if half else 1.4, zorder=2, solid_capstyle="butt")
            style = dict(mfc=col) if kind == "reg" else dict(mfc=col, fillstyle="left", markerfacecoloralt="white") if half and md == "full" else dict(mfc="white")
            ax.plot([d], [yy], marker=mk, ms=4.2 if half else 4.6, color=col, mec=col, mew=0.9 if half else 1.1, lw=0, zorder=3, **style)
            flag = []
            if kind == "reg" and (cell, m, "- EEGNet ERM" if p == 0 else "pretrained - random-init") in marg: flag.append("marginal"); mark_marginal(ax, d, lo, hi, yy)
            if p == 0 and key == ("C1", "reve", "full"): flag.append("not established"); ax.text(hi + 0.008, yy, "† not established", va="center", fontsize=6.5)
            rows.append(dict(panel=letter, comparison="foundation model - EEGNet" if p == 0 else "pretrained - random init", cell=cell, model=m, mode=md, status="registered" if kind == "reg" else "descriptive",
                             diff=r["mean diff (A - B)"], mde=r["MDE"], ci_lower=r["95% CI lower"], ci_upper=r["95% CI upper"], flag="; ".join(flag), source=src))
        panel(ax, letter, dy=3)
    axes[0].set_xlabel("AUC difference:\nfoundation model minus EEGNet", labelpad=1); axes[1].set_xlabel("AUC difference:\npretrained minus randomly initialized", labelpad=1)
    tr = matplotlib.transforms.blended_transform_factory(fig.transFigure, axes[0].transData)
    for kind, yy, key in layout:
        if kind == "head": axes[0].text(0.008, yy, key, transform=tr, va="center", fontweight="bold", fontsize=7); continue
        m, md = key[1], key[2]
        if paired and kind == "desc":
            if md == "lora": axes[0].text(0.207, yy + 0.27, METHODS[m][0] + ", fine-tuned", transform=tr, ha="right", va="center", fontsize=6.5)
        else: axes[0].text(0.207, yy, METHODS[m][0] + {"frozen": ", frozen", "lora": ", LoRA", "full": ", full"}[md], transform=tr, ha="right", va="center", fontsize=6.5)
    axes[0].text(0.008, sep - 0.5, "Above line: registered", transform=tr, fontsize=7, va="center", style="italic")
    axes[0].text(0.008, sep + 0.55, "Below line: descriptive", transform=tr, fontsize=7, va="center", style="italic")
    handles = [Line2D([], [], marker="o", color=INK2, lw=1.4, ms=5, label="registered: mean and 95% interval")]
    if paired:
        handles += [Line2D([], [], marker="o", color=INK2, mfc="white", lw=1.1, ms=5, label="descriptive: LoRA (upper)"),
                    Line2D([], [], marker="o", color=INK2, mfc=INK2, fillstyle="left", markerfacecoloralt="white", lw=1.1, ms=5, label="descriptive: full fine-tuning (lower)")]
    else: handles.append(Line2D([], [], marker="o", color=INK2, mfc="white", lw=1.4, ms=5, label="descriptive (fine-tuned)"))
    handles.append(Patch(color=BAND, label="within ± MDE of that comparison"))
    if any("marginal" in r_["flag"] for r_ in rows): handles.append(marginal_handle())
    fig.legend(handles=handles, loc="upper center", ncol=2 if paired else 3, frameon=False, bbox_to_anchor=(0.55, 1.0))
    save(fig, name_, rows)


def fig2_forest(): forest("fig2_forest", False, 19.9)




# ---------------------------------------------------------------- calibration
KS = [0, 5, 10, 20, 50]
SERIES = {"personal": ("-", 2.2, True, "personal adapter (own labels)"), "exchanged": ((0, (5, 2)), 0.7, False, "exchanged (another subject's labels)"), "target-only": ((0, (1, 1.5)), 0.8, False, "target-only (new model on the k epochs)")}


def calibration_values(init):
    """(protocol, cell, model, series, k) -> mean over target subjects, seeds averaged per subject first; exactly as tables T4 and T11"""
    p3 = pkls("p3_wB.pkl"); f6 = pkls("e3_f6_wA.pkl", "e3_f6_wB.pkl"); out = {}
    for cell in ("C2", "C3", "D1"):
        for m in FMS:
            for series, key in (("personal", "adapt"), ("exchanged", "exch"), ("target-only", "tonly")):
                for k in KS:
                    es = [p3[(cell, m, init, s)]["A"][k][key] for s in range(3)]
                    if all(len(e) for e in es): out[("frozen probe", cell, m, series, k)] = float(np.nanmean(np.nanmean(es, 0)))
            subs = sorted({key[4] for key in f6 if key[:3] == (cell, m, init)})
            for series, key in (("personal", "personal"), ("exchanged", "exch"), ("target-only", "tonly")):
                for k in KS:
                    if k == 0:
                        if series != "personal": continue
                        v = [np.mean([f6[(cell, m, init, s, h)]["k0"] for s in range(5)]) for h in subs]
                    elif all(k in f6[(cell, m, init, s, h)][key] for s in range(5) for h in subs):
                        v = [np.mean([f6[(cell, m, init, s, h)][key][k] for s in range(5)]) for h in subs]
                    else: continue
                    out[("LoRA", cell, m, series, k)] = float(np.nanmean(v))
    return out


def calibration(init, name):
    vals = calibration_values(init); cells = ("C2", "C3", "D1")
    fig, axes = plt.subplots(2, 3, figsize=(DOUBLE, 12.5 / 2.54), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.085, right=0.99, bottom=0.09, top=0.84, wspace=0.08, hspace=0.2)
    lo, hi = min(vals.values()), max(vals.values())
    for r, proto in enumerate(("frozen probe", "LoRA")):
        for c, cell in enumerate(cells):
            ax = axes[r, c]; ax.grid(axis="y")
            for m in FMS:
                _, col, mk = METHODS[m]
                for series, (ls, lw, filled, _l) in SERIES.items():
                    ks = [k for k in KS if (proto, cell, m, series, k) in vals]
                    ax.plot([KS.index(k) for k in ks], [vals[(proto, cell, m, series, k)] for k in ks], color=col, ls=ls, lw=lw, marker=mk,
                            ms=4.4 if filled else 2.8, mfc=col if filled else "white", mew=0.9 if filled else 0.6, alpha=1 if filled else 0.65, zorder=4 if filled else 2)
            ax.set_xticks(range(5), KS); ax.set_xlim(-0.25, 4.25); ax.set_ylim(np.floor(lo * 50) / 50 - 0.005, np.ceil(hi * 50) / 50 + 0.005)
            panel(ax, "abcdef"[3 * r + c], dy=2)
            ax.annotate(CELL[cell].replace("COG-BCI MATB", "MATB") + ", " + proto.replace(" probe", ""), (0.5, 1), xycoords="axes fraction", xytext=(8, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7, annotation_clip=False)
        axes[r, 0].set_ylabel("mean per-subject AUC")
    for ax in axes[1]: ax.set_xlabel("k (labeled target epochs per class)")
    fig.legend(handles=[mh(m) for m in FMS], loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.53, 1.0))
    fig.legend(handles=[Line2D([], [], color=INK2, ls=ls, lw=lw, marker="o", ms=4, mfc=INK2 if filled else "white", label=lab) for ls, lw, filled, lab in SERIES.values()],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.53, 0.955), handlelength=3)
    save(fig, name, [dict(init=init, protocol=p, cell=c, model=m, series=s, k=k, mean_auc=f"{v:.6f}", source="p3_wB.pkl" if p == "frozen probe" else "e3_f6_w*.pkl") for (p, c, m, s, k), v in vals.items()])


def table_calibration_means():
    """results/tables/calibration_means.csv: every point plotted in the two calibration figures"""
    printed = {"frozen probe": (table(PE + "PRE_E3_tables.md", "## T4."), "PRE_E3_tables.md T4"), "LoRA": (table(PE + "E3_tables.md", "## T11."), "E3_tables.md T11")}
    where = {key[:2]: n for n in ("e3_f6_wA.pkl", "e3_f6_wB.pkl") for key in pkls(n)}; rows = []
    for init in ("pre", "rand"):
        for (proto, cell, m, series, k), v in calibration_values(init).items():
            tab, tname = printed[proto]; t = next(r for r in tab if (r["cell"], r["model"], r["init"]) == (cell, m, init))
            col = "k=0" if (proto == "LoRA" and k == 0) else f"{series} k={k}"
            rows.append(dict(cell=cell, model=METHODS[m][0], initialization="pretrained" if init == "pre" else "randomly initialized", mode=proto, adapter=series, k=k,
                             mean_auc=f"{v:.6f}", table_value=t.get(col, ""), source=tname if col in t else PE + ("p3_wB.pkl" if proto == "frozen probe" else where[(cell, m)])))
    os.makedirs(TABLES, exist_ok=True)
    with open(os.path.join(TABLES, "calibration_means.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print("calibration_means", len(rows), "rows")


def fig3_calibration(): calibration("pre", "fig3_calibration")


def figS3_calibration_random_init(): calibration("rand", "figS3_calibration_random_init")


# ---------------------------------------------------------------- fragility
def unit_style(unit):
    """(method key, variant) from a unit name of SECONDARY_METRICS.md / the CI tables"""
    u = unit.lower()
    key = next((k for k in FMS if u.startswith(k) or u == "ea_" + k), None) or ("eegnet" if "eegnet" in u else "spectral" if "spectral" in u else "riem" if "riem" in u else "csp")
    variant = "unlabeled target" if (u.startswith(("ea_", "recenter")) or "coral" in u or "dann" in u) else "randomly initialized" if "random-init" in u else "default"
    return key, variant


def short(unit):
    key, _ = unit_style(unit); name = METHODS[key][0]
    if "frozen probe" in unit: return name + ", frozen"
    return name


def fig4_fragility():
    fig = plt.figure(figsize=(DOUBLE, 17.0 / 2.54)); rows = []
    # (a) per target subject, C1
    cl = pkls("classical_wA.pkl"); ax = fig.add_axes([0.075, 0.54, 0.31, 0.43])
    arr = {}
    for u in ("riem", "spectral"):
        es = [cl[("C1", u, s)] for s in range(3)]; assert all(list(e["subjects"]) == list(es[0]["subjects"]) for e in es)
        arr[u] = np.nanmean([e["auc"] for e in es], 0); subs = list(es[0]["subjects"])
    assert list(cl[("C1", "spectral", 0)]["subjects"]) == list(cl[("C1", "riem", 0)]["subjects"])
    for a, b in zip(arr["riem"], arr["spectral"]): ax.plot([0, 1], [a, b], color=BAND, lw=0.7, zorder=1)
    for x, u in enumerate(("riem", "spectral")):
        _, col, mk = METHODS[u]; ax.plot([x] * len(arr[u]), arr[u], marker=mk, ms=4, lw=0, color=col, alpha=0.75, mew=0, zorder=2)
        mean = arr[u].mean(); ax.plot([x - 0.13, x + 0.13], [mean, mean], color=INK, lw=2, zorder=3)
        ax.text(x + (-0.17 if x == 0 else 0.17), mean, f"mean\n{mean:.3f}", ha="right" if x == 0 else "left", va="center", fontsize=7)
        rows += [dict(panel="a", cell="C1", unit=u, subject=str(s), quantity="auc", value=f"{v:.6f}", flag="", source="classical_wA.pkl") for s, v in zip(subs, arr[u])]
    ax.axhline(0.5, color=INK2, lw=0.8, ls=(0, (4, 3))); ax.set_xticks([0, 1], ["Riemannian\n(validation-chosen)", "spectral"]); ax.set_xlim(-0.55, 1.55); ax.set_ylim(0, 1.02)
    ax.set_ylabel("AUC per target subject (STEW)"); panel(ax, "a", dx=-28, dy=0)
    # (b) AUC against balanced accuracy
    ax = fig.add_axes([0.50, 0.54, 0.30, 0.43]); pts = []
    for cell in ("C1", "C2"):
        for r in table(PE + "SECONDARY_METRICS.md", f"## {cell}:"):
            if float(r["mean AUC"]) >= 0.70: pts.append((cell, r))
    ax.plot([0.55, 0.85], [0.55, 0.85], color=INK2, lw=0.8, ls=(0, (4, 3))); ax.text(0.80, 0.815, "identity", rotation=45, rotation_mode="anchor", fontsize=6.5, color=INK2, ha="center")
    ax.set_xlim(0.55, 0.85); ax.set_ylim(0.55, 0.85); ax.set_aspect("equal", adjustable="box"); ax.grid(True)
    for cell, r in pts:
        key, variant = unit_style(r["unit"]); _, col, mk = METHODS[key]; x, y = float(r["mean balanced accuracy"]), float(r["mean AUC"])
        ax.plot([x], [y], marker=mk, ms=5.5, lw=0, mec=col, mew=1.2, mfc="white" if variant == "randomly initialized" else col)
        if variant == "unlabeled target": ax.plot([x], [y], marker=".", ms=3, color=INK, lw=0)
        rows.append(dict(panel="b", cell=cell, unit=r["unit"], subject="", quantity="auc;bacc;gap", value=f"{r['mean AUC']};{r['mean balanced accuracy']};{r['AUC - bacc gap']}", flag="", source="SECONDARY_METRICS.md"))
    ax.set_xlabel("mean balanced accuracy"); ax.set_ylabel("mean AUC")
    used = {unit_style(r["unit"])[0] for _, r in pts}
    ax.legend(handles=[mh(k) for k in METHODS if k in used] + [Line2D([], [], marker="o", color=INK2, mfc="white", lw=0, ms=5, label="randomly\ninitialized"),
                       Line2D([], [], marker=".", color=INK, lw=0, ms=5, label="black centre dot: uses\nunlabeled target data")],
              loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, handletextpad=0.3)
    panel(ax, "b", dx=-42, dy=0)
    # (c) matched cleaning
    su = table(PE + "CI_tables.md", "## S-A units (")
    reading = {r["comparison"]: r["reading"] for r in table(PE + "SENSITIVITY_tables.md", "### S-A (sensitivity family")}
    for i, cell in enumerate(("C1", "C2")):
        ax = fig.add_axes([0.19 + i * 0.41, 0.115, 0.38, 0.31]); rs = [r for r in su if r["cell"] == cell]
        ax.axvline(0, color=INK2, lw=0.7); ax.grid(axis="x"); ax.set_ylim(len(rs) - 0.4, -0.6); ax.set_xlim(-0.21, 0.21)
        for y, r in enumerate(rs):
            key, _ = unit_style(r["unit"]); _, col, mk = METHODS[key]
            d, mde, lo, hi = (float(r[k]) for k in ("mean diff (A - B)", "MDE", "95% CI lower", "95% CI upper"))
            ax.barh(y, 2 * mde, left=-mde, height=0.7, color=BAND, lw=0, zorder=0); ax.plot([lo, hi], [y, y], color=col, lw=1.5, zorder=2); ax.plot([d], [y], marker=mk, color=col, ms=5, lw=0, zorder=3)
            marginal = reading[f"{cell}: {r['unit']}"] != "indistinguishable" and abs(d) < 1.25 * mde      # screening rule of RESULTS_MASTER Part 4
            if marginal: mark_marginal(ax, d, lo, hi, y)
            rows.append(dict(panel="c", cell=cell, unit=r["unit"], subject="", quantity="diff;mde;ci_lower;ci_upper", value=";".join(r[k] for k in ("mean diff (A - B)", "MDE", "95% CI lower", "95% CI upper")), flag="marginal" if marginal else "", source="CI_tables.md S-A units"))
        ax.set_yticks(range(len(rs)), [short(r["unit"]) for r in rs] if i == 0 else [""] * len(rs)); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
        ax.set_xlabel("AUC change: matched minus primary cleaning"); ax.text(0.5, 1.01, CELL[cell], transform=ax.transAxes, ha="center", va="bottom", fontsize=7)
        if i == 0: panel(ax, "c", dx=-80, dy=0)
    fig.legend(handles=[Patch(color=BAND, label="within ± MDE"), Line2D([], [], color=INK2, marker="o", lw=1.5, ms=5, label="mean change and 95% interval"), marginal_handle()], loc="lower left", bbox_to_anchor=(0.17, 0.0), ncol=3, frameon=False)
    save(fig, "fig4_fragility", rows)


# ---------------------------------------------------------------- negative controls
ORDER = ["fm:labram", "fm:cbramod", "fm:biot", "fm:reve", "cls:ea_labram", "cls:ea_cbramod", "cls:ea_biot", "cls:ea_reve", "eegnet:erm", "eegnet:coral", "eegnet:dann",
         "cls:spectral", "cls:riem", "cls:ea_riem", "cls:recenter_riem", "cls:csp", "cls:ea_csp"]


def control_style(unit):
    u = unit.split(":", 1)[1]
    if unit.startswith("eegnet"): return "eegnet", u != "erm"
    adapted = u.startswith(("ea_", "recenter_"))
    return u.replace("ea_", "").replace("recenter_", ""), adapted


def figS1_negative_controls():
    main = table(PE + "PRE_E3_audit.md", "Every unit (cell, unit")
    reb = table(PE + "REBALANCED_control_results.md", "# Rebalanced control results")
    mc = table(PE + "SENSITIVITY_tables.md", "### Balanced-flip controls of the sensitivity arm")
    fig = plt.figure(figsize=(DOUBLE, 13.0 / 2.54)); rows = []

    def draw(ax, letter, data, cells, column, setname, source):
        x, ticks, centers = 0.0, [], []
        for cell in cells:
            rs = sorted((r for r in data if r["cell"] == cell), key=lambda r: ORDER.index(r["unit"])); x0 = x
            for r in rs:
                key, adapted = control_style(r["unit"]); _, col, mk = METHODS[key]; v = float(r[column]); cross = setname == "registered" and abs(v - 0.5) > 0.03
                ax.plot([x], [v], marker=mk, ms=4.4, lw=0, mec=col, mew=1.0, mfc="white" if adapted else col, zorder=3)
                if cross:
                    ax.annotate(f"{METHODS[key][0]} {v:.3f}", (x, v), xytext=(-34 if key == "spectral" else 30, -10), textcoords="offset points", fontsize=6.5, ha="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=INK2))
                rows.append(dict(panel=letter, control_set=setname, cell=cell, unit=r["unit"], mean_control_auc=r[column], crossing="yes" if cross else "no", source=source))
                x += 1
            centers.append((x0 + x - 1) / 2); ticks.append(cell); x += 1.5
            if cell != cells[-1]: ax.axvline(x - 1.25, color=GRID, lw=0.7)
        ax.axhspan(0.47, 0.53, color="#ecebe7", zorder=0, lw=0); ax.axhline(0.5, color=INK2, lw=0.7, ls=(0, (4, 3)), zorder=1)
        ax.set_xlim(-1.2, x - 0.8); ax.set_ylim(0.445, 0.545); ax.set_xticks(centers, ticks); ax.tick_params(axis="x", length=0); panel(ax, letter, dy=1)

    a = fig.add_axes([0.075, 0.50, 0.915, 0.37]); draw(a, "a", main, ["C1", "C2", "C3", "C4", "D1", "D2", "S1", "S2", "S3", "S4"], "mean", "registered", "PRE_E3_audit.md A1")
    b = fig.add_axes([0.075, 0.075, 0.43, 0.33]); draw(b, "b", reb, ["D1", "D2"], "REBALANCED mean", "rebalanced", "REBALANCED_control_results.md")
    c = fig.add_axes([0.56, 0.075, 0.43, 0.33]); draw(c, "c", mc, ["C1", "C2"], "mean of repetition means", "matched cleaning", "SENSITIVITY_tables.md")
    for ax, lab in ((a, "mean control AUC"), (b, "mean control AUC")): ax.set_ylabel(lab)
    a.text(1.0, 1.015, "registered controls", transform=a.transAxes, ha="right", va="bottom"); b.text(1.0, 1.015, "rebalanced controls (added afterwards)", transform=b.transAxes, ha="right", va="bottom")
    c.text(1.0, 1.015, "matched-cleaning controls", transform=c.transAxes, ha="right", va="bottom")
    fig.legend(handles=[mh(k) for k in METHODS] + [Line2D([], [], marker="o", color=INK2, mfc="white", lw=0, ms=5, label="open: variant using unlabeled target data"), Patch(color="#ecebe7", label="0.5 ± 0.03")],
               loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(0.53, 1.0), columnspacing=1.2, handletextpad=0.3)
    save(fig, "figS1_negative_controls", rows)


ALL = [fig1_design, fig2_forest, table_calibration_means, fig3_calibration, fig4_fragility, figS1_negative_controls, figS2_progression, figS3_calibration_random_init]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
