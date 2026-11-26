# Negative-control ("label-flipping lie detector") flowchart drawn from the podcast transcript negative_control_workflow_explanation.txt, fact-checked against the control's code and write-up.
# Usage: python nc_flowchart.py <output base name>   -> writes <base>.pdf, <base>.svg (vector) and <base>_4k.png / _8k.png / _16k.png.
import sys, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["svg.fonttype"] = "none"
W, H = 3840, 2160
SURF, INK, INK2 = "#fcfcfb", "#0b0b0b", "#52514e"
COL = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a", "D": "#6250d6", "E": "#e87ba4", "F": "#e34948", "G": "#008300", "H": "#7a5c3e"}
def tint(h, a=0.90):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5)); f = lambda c: int(c + (255 - c) * a) / 255; return (f(r), f(g), f(b))
B = {}
def box(k, st, x0, x1, head, body): B[k] = dict(st=st, x0=x0, x1=x1, y0=0, y1=0, head=head, body=body)
box(1, "A", 600, 3200, "BOX 1 · the question the control asks", [
    ("DO", "every method in the project is scored by per-subject ROC-AUC = the probability that a random high-workload epoch scores above a random low-workload epoch (1.0 = perfect, 0.5 = coin flip). The control scrambles the answer key so NO real link between brain signal and workload remains. A pipeline with no leak and no scoring bug must then score about 0.5; clearly above or below 0.5 means information is leaking or the scoring is biased. (A student who still gets 90% on a scrambled key cheated.)")])
box(2, "A", 600, 3200, "BOX 2 · the input box", [
    ("IN", "epochs X (2 s of 14 channels); a label y per epoch (0 low / 1 high; 3 classes for MATB); subject id and recording id per epoch (the recording id lets the block permutation shuffle labels at recording level)."),
    ("DO", "the SAME train / test split as the real run (leave-one-subject-out, or cross-dataset), training capped at 100 stratified epochs per subject. Hyperparameters (C, learning rate) are FIXED at the values found on the true labels: the control tests the finished pipeline, not the tuning search. Seed = 7000 + repetition number; it decides which subjects are flipped, so every method sees the same 20 flip patterns per dataset."),
    ("OUT", "epochs + true labels + split + fixed settings  ->  diamond")])
box(3, "B", 600, 1850, "BOX 3 · path A: balanced flipping", [
    ("DO", "n subjects in the dataset: pick exactly floor(n/2) of them at random (random permutation, take the first half). For each picked subject swap the two labels (0 <-> 1) on ALL of that subject's epochs, in the training labels AND the test labels. Cross-dataset cells: balanced inside each dataset separately (half of the source subjects, half of the target subjects, drawn independently)."),
    ("OUT", "flipped labels")])
box(4, "B", 2000, 3250, "BOX 4 · path B: within-subject block permutation", [
    ("DO", "inside each subject, randomly shuffle which class label goes with which recording or block; the number of epochs per class stays the same for that subject. Used where swapping half the people does not work: the 3-class MATB cell (one recording = one class) and the digit-memory cell (both classes share a recording, so blocks are shuffled)."),
    ("OUT", "permuted labels")])
box(5, "B", 1100, 2700, "BOX 5 · scrambled labels (merge)", [("OUT", "scrambled labels y' for every epoch, training and test. The epochs X are untouched; only the answer key is destroyed.")])
box(6, "C", 380, 3460, "BOX 6 · loop structure (the nested loops, outermost to innermost)", [
    ("DO", "(1) 98 units = cell x method (e.g. EEGNet on MATB); (2) within-dataset cells: for each held-out subject (fold) build the training set (foundation-model embeddings computed once here); (3) 20 repetitions = 20 random flip patterns, each refits the model on scrambled labels and scores the held-out subject. Cross-dataset cells: no fold loop, the source training sample is fixed once; each repetition refits once on scrambled source labels and scores EVERY target subject. Runs on seed 0 only (separate from the main pipeline's seed loop).")])
box(7, "C", 380, 1300, "BOX 7 · lane 1: classical views", [
    ("DO", "spectral, Riemannian and CSP views (and the alignment variants): features are extracted from the epochs, the classifier is refit on the SCRAMBLED training labels, and the held-out subject is scored against its scrambled labels."),
    ("NOTE", "CSP spatial filters are themselves learned from the scrambled labels: they hunt for a pattern that does not exist."),
    ("OUT", "scrambled-label predictions")])
box(8, "C", 1360, 2280, "BOX 8 · lane 2: EEGNet", [
    ("DO", "the small neural network (and its CORAL / DANN variants) is trained from scratch on the scrambled training labels in every repetition, with the learning rate fixed from the true-label run."),
    ("OUT", "scrambled-label predictions")])
box(9, "C", 2340, 3460, "BOX 9 · lane 3: frozen foundation models", [
    ("DO", "the FROZEN encoder turns raw epochs into embeddings and never looks at labels, so the embeddings are identical in all 20 repetitions: they are computed ONCE per fold and reused. The standardiser and the logistic-regression probe on top DO look at labels and are refit on the scrambled labels every repetition (C fixed)."),
    ("NOTE", "fine-tuned models are not put through this control."),
    ("OUT", "scrambled-label predictions")])
box(10, "D", 600, 3200, "BOX 10 · scoring", [("DO", "ROC-AUC of the held-out subject against that subject's scrambled test labels; average over subjects = one number per repetition.")])
box(11, "D", 600, 3200, "BOX 11 · outputs per unit", [("OUT", "20 repetition means, their grand mean, and their spread (standard deviation across repetitions). Also stored: flip counts per dataset, fit convergence logs and a count of numerical fallbacks.")])
box(12, "F", 30, 1330, "BOX 12 · why a unit can fall outside the band: the exact-balance bias", [
    ("DO", "STEW within-dataset cell: 34 subjects, 17 flipped, 17 unflipped; two units scored 0.4666 and 0.4685. Hold one subject out and the training pool of 33 has 16 subjects in the held-out subject's own flip state and 17 in the other: the held-out subject is ALWAYS in the minority. The model learns the majority relationship, then meets a held-out subject who follows the opposite one. With a strong real signal it is confidently wrong, so the AUC is pushed BELOW 0.5, more the stronger the true signal (correlation between true-label AUC and deviation about -0.59 over 16 units).")])
box(13, "G", 1400, 2700, "BOX 13 · the rebalanced control (the fix)", [
    ("DO", "inside the fold loop, for each held-out subject remove training subjects of the majority flip state at random (the minimum number) until flipped = unflipped (17 vs 16 -> drop one -> 16 vs 16). No majority is left to latch on to."),
    ("OUT", "the two outliers move to 0.493 and 0.480; all 16 rebalanced units of the binary within-dataset cells lie inside 0.5 +/- 0.03 (largest deviation 0.020). Added as a supplementary check; the original numbers are kept.")])
box(14, "H", 2770, 3815, "BOX 14 · what the control can and cannot tell you", [
    ("CAN", "detect leakage of held-out data into fitting or tuning; show the scoring code does not reward structure unrelated to the labels; the flip-and-refit machinery is symmetric; same 20 flip patterns for all methods, so differences reflect the methods."),
    ("CANNOT", "say whether the real labels mean workload, or whether the model generalises (that is the main analysis). It shows the room was secure, not that the student is clever.")])
box("p", "E", 2520, 3300, "PASS", [("", "no sign of leakage for this unit")])


fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=SURF); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
fig.canvas.draw(); rend = fig.canvas.get_renderer()
def charw(fs):
    t = ax.text(0, 0, "abcdefghijklmnopqrstuvwxyz ABCDEFGHIJKLM 0123456789 (|)", fontsize=fs); b = t.get_window_extent(rend); t.remove(); return b.width / 60
def layout(fs):
    cw = charw(fs); lh = fs * 100 / 72 * 1.28; res = {}
    for k, b in B.items():
        w = b["x1"] - b["x0"] - 28; lines = []
        for tag, text in b["body"]:
            tw = (62 if len(tag) <= 4 else 140) if tag else 0; n = max(12, int((w - tw) / cw * 0.93)); wl = textwrap.wrap(text, n) or [""]
            for j, l in enumerate(wl): lines.append((tag if j == 0 else "", l, tw))
        hh = 28 if k == "p" else 40; res[k] = (lines, hh + len(lines) * lh + 20, lh, hh)
    return res
def place(fs):
    res = layout(fs); y = 30; pos = {}; marks = {}
    def put(ks):
        nonlocal y
        h = max(res[k][1] for k in ks)
        for k in ks: pos[k] = (y, y + h)
        y += h
    put([1]); y += 40
    put([2]); y += 30; marks["D1"] = y; y += 140 + 50
    put([3, 4]); y += 50
    put([5]); y += 45; marks["loop_top"] = y - 15; y += 38
    put([6]); y += 38
    put([7, 8, 9]); marks["loop_bot"] = y + 25; y += 25 + 45
    put([10]); y += 40
    put([11]); y += 46
    marks["D2"] = y; ph = res["p"][1]; pos["p"] = (y + 62 - ph / 2, y + 62 + ph / 2); y += 124 + 60
    put([12, 13, 14])
    return res, pos, marks, y
fs = 18.0
while True:
    res, pos, marks, yend = place(fs)
    if yend <= H - 12 or fs < 8: break
    fs -= 0.25
print("body font", fs, "end y", round(yend))
for k, (y0, y1) in pos.items(): B[k]["y0"], B[k]["y1"] = y0, y1
for k, b in B.items():
    c = COL[b["st"]]; x0, y0, x1, y1 = b["x0"], b["y0"], b["x1"], b["y1"]; lines, need, lh, hh = res[k]
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=14", fc=tint(c), ec=c, lw=2.2, zorder=3))
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, hh, boxstyle="round,pad=0,rounding_size=14", fc=c, ec=c, lw=2.2, zorder=4))
    ax.text(x0 + 14, y0 + hh / 2, b["head"], color="white", fontsize=fs * 1.12 if hh == 40 else fs, fontweight="bold", va="center", ha="left", zorder=5)
    y = y0 + hh + 10 + lh * 0.5
    for tag, text, tw in lines:
        if tag: ax.text(x0 + 14, y, tag, color=c, fontsize=fs, fontweight="bold", va="center", ha="left", zorder=5)
        ax.text(x0 + 14 + tw, y, text, color=INK, fontsize=fs, va="center", ha="left", zorder=5); y += lh
lt, lb = marks["loop_top"], marks["loop_bot"]
ax.add_patch(FancyBboxPatch((330, lt), 3180, lb - lt, boxstyle="round,pad=0,rounding_size=28", fc="none", ec=INK2, lw=2.6, ls=(0, (9, 6)), zorder=1))
ax.text(350, lt + 18, "LOOP  ↻  for each unit -> each held-out subject -> each of the 20 flip patterns", color=INK2, fontsize=fs * 0.95, fontweight="bold", va="center", ha="left", zorder=6)
def cx(k): return (B[k]["x0"] + B[k]["x1"]) / 2
def poly(pts, color=INK2, lw=2.4, ls="-", label=None, lpos=None, arrow=True, z=2):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="round")
    if arrow:
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ax.annotate("", xy=(xb, yb), xytext=(xb - (xb - xa) * 0.001, yb - (yb - ya) * 0.001), arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=26), zorder=z + 1)
    if label:
        lx, ly = lpos if lpos else pts[0]; ax.text(lx, ly, label, color=color, fontsize=fs * 0.92, ha="left", va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1.5))
def diamond(cx_, cy, hw, hh, st, title, sub):
    ax.add_patch(Polygon([(cx_, cy - hh), (cx_ + hw, cy), (cx_, cy + hh), (cx_ - hw, cy)], closed=True, fc=tint(COL[st]), ec=COL[st], lw=2.4, zorder=4))
    ax.text(cx_, cy - 8, title, ha="center", va="center", fontsize=fs * 1.08, fontweight="bold", color=INK, zorder=5); ax.text(cx_, cy + 24, sub, ha="center", va="center", fontsize=fs * 0.88, color=INK2, zorder=5)
Y = lambda k: B[k]["y0"]; E = lambda k: B[k]["y1"]
poly([(cx(1), E(1)), (cx(1), Y(2))], label="secure the inputs first", lpos=(cx(1) + 14, (E(1) + Y(2)) / 2))
d1 = (1900, marks["D1"] + 70); diamond(*d1, 380, 70, "B", "which kind of cell?", "how are the labels scrambled?")
poly([(1900, E(2)), (1900, d1[1] - 70)])
poly([(d1[0] - 380, d1[1]), (cx(3), d1[1]), (cx(3), Y(3))], color=COL["B"], label="binary cell: rest vs demanding, extreme cells", lpos=(520, d1[1] - 24))
poly([(d1[0] + 380, d1[1]), (cx(4), d1[1]), (cx(4), Y(4))], color=COL["B"], label="3-class MATB or digit-memory cell", lpos=(2300, d1[1] - 24))
ym = (E(3) + Y(5)) / 2
poly([(cx(3), E(3)), (cx(3), ym), (1500, ym), (1500, Y(5))]); poly([(cx(4), E(4)), (cx(4), ym), (2300, ym), (2300, Y(5))])
poly([(1900, E(5)), (1900, Y(6))], label="noise flows into the model lanes", lpos=(1914, (E(5) + marks["loop_top"]) / 2 + 6))
for k in (7, 8, 9):
    poly([(cx(k), E(6)), (cx(k), Y(7))]); poly([(cx(k), E(7)), (cx(k), Y(10))])
poly([(cx(10), E(10)), (cx(10), Y(11))])
d2 = (1900, marks["D2"] + 62); poly([(cx(11), E(11)), (cx(11), d2[1] - 62)], label="per-unit table", lpos=(cx(11) + 14, (E(11) + d2[1] - 62) / 2))
diamond(*d2, 420, 62, "E", "pass rule: |mean - 0.5| <= 0.03 ?", "band 0.47 to 0.53; descriptive, no p-values")
poly([(d2[0] + 420, d2[1]), (B["p"]["x0"], d2[1])], color=COL["E"], label="inside the band", lpos=(2330, d2[1] + 34))
poly([(d2[0] - 420, d2[1]), (cx(12), d2[1]), (cx(12), Y(12))], color=COL["F"], label="outside the band: leak, or the balance bias?", lpos=(700, d2[1] - 24))
poly([(3100, E("p")), (3100, Y(14))], color=COL["E"]); ax.text(3114, (E("p") + Y(14)) / 2, "then the baseline can be trusted", color=COL["E"], fontsize=fs * 0.9, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1.5))
ymid = (Y(12) + E(12)) / 2
poly([(B[12]["x1"], ymid), (B[13]["x0"], ymid)], color=COL["F"]); poly([(B[13]["x1"], ymid), (B[14]["x0"], ymid)], color=COL["G"])
poly([(2050, Y(13)), (2050, d2[1] + 44)], color=COL["G"], ls=(0, (3, 4)), label="re-score with rebalanced folds", lpos=(2064, (Y(13) + d2[1]) / 2 + 20))
# no-p-values note under pass rule left edge
ax.text(30, 40, "NEGATIVE CONTROL FLOWCHART", fontsize=fs * 1.15, fontweight="bold", color=INK, va="top")
ax.text(30, 105, "the label-flipping 'lie detector'", fontsize=fs * 1.05, color=INK2, va="top")
ax.text(30, 150, "solid arrow = data flow", fontsize=fs * 0.95, color=INK2, va="top"); ax.text(30, 186, "dotted arrow = re-run / re-score", fontsize=fs * 0.95, color=INK2, va="top"); ax.text(30, 222, "dashed frame = nested loops", fontsize=fs * 0.95, color=INK2, va="top")
yy = 275
for st, name in [("A", "question and inputs"), ("B", "scrambling"), ("C", "models and loops"), ("D", "scoring and outputs"), ("E", "pass rule"), ("F", "the bias"), ("G", "the fix"), ("H", "scope")]:
    ax.add_patch(FancyBboxPatch((30, yy - 11), 26, 22, boxstyle="round,pad=0,rounding_size=5", fc=COL[st], ec="none", zorder=3)); ax.text(68, yy, name, fontsize=fs * 0.95, color=INK, va="center"); yy += 30
base = sys.argv[1]
fig.savefig(base + ".pdf", facecolor=SURF); fig.savefig(base + ".svg", facecolor=SURF)
for name, dpi in (("4k", 100), ("8k", 200), ("16k", 400)): fig.savefig(f"{base}_{name}.png", dpi=dpi, facecolor=SURF)
print("saved", base)
