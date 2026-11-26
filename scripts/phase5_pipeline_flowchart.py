# Pipeline flowchart (17 boxes, stages A-J) drawn from the structure narrated in the workflow podcast transcript, with the factual details
# checked against the project's unpublished methods draft and negative-control write-up. Output: exactly 3840 x 2160 px.
import sys, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
W, H = 3840, 2160
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d9d8d3"
COL = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a", "D": "#6250d6", "E": "#e87ba4", "F": "#b07d00", "G": "#e34948", "H": "#008300", "I": "#7a5c3e", "J": "#3b3b3b"}
def tint(h, a=0.90):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5)); f = lambda c: int(c + (255 - c) * a) / 255; return (f(r), f(g), f(b))

# ----------------------------------------------------------------------------------------------- content
# key: (stage, x0, y0, x1, y1, header, [(tag, text), ...])
B = {}
def box(k, st, x0, y0, x1, y1, head, body): B[k] = dict(st=st, x0=x0, y0=y0, x1=x1, y1=y1, head=head, body=body)
# datasets
box("d1", "A", 480, 30, 1030, 88, "COG-BCI", [("", "29 people x 3 sessions, 63 ch, 500 Hz")])
box("d3", "A", 1080, 30, 1630, 88, "Digit-memory (ds003838)", [("", "65 people, 63 ch, 1000 Hz")])
box("d2", "A", 2020, 30, 2570, 88, "STEW", [("", "48 people (34 kept), 14 ch, 128 Hz")])
box(1, "A", 480, 118, 1630, 335, "BOX 1 · high-density cleaning", [
    ("IN", "raw continuous EEG, 62-63 channels (COG-BCI and digit-memory)."),
    ("DO", "50 Hz notch, 0.5-45 Hz band-pass (ICA fitted on a 1 Hz high-passed copy), average reference. ICA on all channels = blind source separation: observed x = A s, find the unmixing W so the sources s are statistically independent (60 microphones, 60 voices). Automatic labelling gives each component a probability; remove eye-blink, muscle and heart components with p > 0.90, then rebuild the clean channels. Keep only the 14 Emotiv-matching channels, resample to 128 Hz."),
    ("OUT", "clean 14-channel continuous EEG  ->  Box 3")])
box(2, "A", 2020, 118, 3330, 335, "BOX 2 · low-density cleaning", [
    ("IN", "raw continuous 14-channel STEW EEG (too few channels for full ICA)."),
    ("DO", "notch + band-pass. Bad channels: robust z = 0.6745 (x - median) / MAD of the log peak-to-peak voltage; |z| > 3.5 (or flat) = bad, rebuilt by spherical-spline interpolation. Average reference. Eye proxy = mean(AF3, AF4); run ICA and drop components that correlate with the proxy (|z| > 3). Epochs above 200 uV peak-to-peak are rejected after cutting."),
    ("OUT", "clean 14-channel continuous EEG  ->  Box 3")])
box(3, "A", 1020, 375, 2420, 540, "BOX 3 · epoching + label harmonisation", [
    ("IN", "clean 14-channel continuous data from Boxes 1 and 2."),
    ("DO", "cut into non-overlapping 2 s epochs (256 samples at 128 Hz). Harmonised label: low = eyes-open rest; high = hardest MATB + 2-back (COG-BCI) or SIMKAP multitasking (STEW). Digit-memory keeps its own label (memory vs listening)."),
    ("OUT", "4 stored tasks: MATB 3-class, STEW, COG-BCI extreme (rest vs demanding), digit-memory. Each = epochs X, labels y, subject id, recording id.")])
box(4, "B", 1020, 580, 2420, 745, "BOX 4 · experimental cells", [
    ("IN", "the stored tasks."),
    ("DO", "define the train / test cells: two cross-dataset cells (train on one dataset, test every subject of the other, both directions), within-dataset leave-one-subject-out cells, secondary cells with digit-memory. Subject-disjoint everywhere; at most 100 epochs per training subject; 20% of training subjects become the validation set (source dataset only in cross-dataset cells)."),
    ("OUT", "train / validation / test batches for one (cell, held-out subject, seed).")])
box(10, "C", 600, 805, 3000, 905, "BOX 10 · optional alignment switch (bypassed unless access level A1)", [
    ("DO", "Euclidean alignment: multiply each subject's data by R^(-1/2), R = that subject's mean covariance, so every subject has the same average signal. Riemannian re-centring: C -> M^(-1/2) C M^(-1/2). CORAL (match source / target feature covariances) and DANN (a domain classifier fooled by gradient reversal) for EEGNet. All use unlabeled target data, never target labels.")])
LW, LG, LX = 464, 20, 600
for i, (k, head, body) in enumerate([
    (5, "BOX 5 · lane 1: foundation models", [
        ("DO", "resample 128 -> 200 Hz; model-specific scaling (volts / microvolts / percentile); FROZEN encoder (LaBraM, CBraMod, BIOT, REVE) turns each 2 s epoch into tokens; pool = mean over tokens or flatten; standardise; linear probe = logistic regression, i.e. one straight decision boundary through the token features."),
        ("TWIN", "the same encoder with random untrained weights, run identically: shows whether pre-training mattered."),
        ("OUT", "probe + twin predictions")]),
    (6, "BOX 6 · lane 2: spectral", [
        ("DO", "relative log band power per channel and band (delta, theta, alpha, beta, gamma): log of band power / total power = 70 'volume knobs'. RBF support-vector machine: kernel exp(-g |x - x'|^2) warps the space so a curved border separates high from low workload."),
        ("OUT", "spectral predictions")]),
    (7, "BOX 7 · lane 3: Riemannian", [
        ("DO", "covariance matrix C per epoch (channel-by-channel co-variation). C lives on a curved manifold, so whiten by a reference mean M and take the matrix logarithm: T = log(M^(-1/2) C M^(-1/2)). That flattens the manifold (tangent space); then logistic regression draws a straight line."),
        ("OUT", "Riemannian predictions")]),
    (8, "BOX 8 · lane 4: CSP", [
        ("DO", "common spatial patterns: solve the generalised eigenproblem S1 w = lambda (S1 + S2) w on the two class covariances; the extreme eigenvectors are spatial filters that make one state loud and the other quiet. Keep 6 filters, take log-variance features, classify with LDA."),
        ("OUT", "CSP predictions")]),
    (9, "BOX 9 · lane 5: EEGNet", [
        ("DO", "small convolutional network (about 1,300 parameters): temporal convolution, depthwise spatial convolution, separable convolution, trained from scratch (no pre-training) on the training epochs, class-balanced cross-entropy, Adam."),
        ("OUT", "EEGNet predictions")])]):
    box(k, "C", LX + i * (LW + LG), 945, LX + i * (LW + LG) + LW, 1325, head, body)
box(13, "F", 30, 945, 560, 1325, "BOX 13 · fine-tuning (side branch of lane 1)", [
    ("IN", "the foundation model of Box 5."),
    ("DO", "UNFREEZE it and train on source subjects. LoRA: keep weights W frozen, learn a low-rank update W' = W + (alpha / r) B A (rank r = 4, alpha = 8, 'sticky notes' on a frozen textbook); or full fine-tuning of every weight. AdamW (momentum + weight decay 0.05), cosine learning-rate decay to 1e-6, 20 epochs, rate chosen from 4 values on validation subjects. Then few-shot LoRA adaptation on a held-out person's support epochs."),
    ("OUT", "fine-tuned predictions  ->  Box 11")])
box(11, "D", 600, 1365, 3000, 1545, "BOX 11 · tuning + scoring", [
    ("IN", "features / predictions of all lanes."),
    ("DO", "per lane pick ONE hyperparameter from a grid of 4 on the validation subjects, refit on all training subjects, predict the blind held-out subjects. Probe objective: minimise the class-weighted log loss + L2 penalty (a rubber band pulling the weights toward 0): (1/n) sum_i w_c(i) log-loss_i + (lambda/2) |w|^2. Score each subject with ROC-AUC = probability that a random high-workload epoch scores above a random low-workload epoch (0.5 = coin flip). Seeds change the epoch-cap draw and initial weights; scores are averaged over seeds."),
    ("OUT", "stored vector of per-subject AUCs  ->  Box 15")])
box(12, "E", 3040, 945, 3815, 1305, "BOX 12 · labeled calibration design (access level A2)", [
    ("IN", "k labeled epochs per class from the target person."),
    ("DO", "support epochs = the first k epochs per class from the target's earlier sessions (1-2); query epochs = a later session (3): calibrate in the morning, test in the afternoon. Personal adapter: logistic regression on the support epochs with the L2 rubber band centred on the SOURCE weights, min C sum loss + (1/2)|w - w_source|^2, so the model adjusts but stays tied to what it learned from many people. Exchanged adapter: the same fitted on ANOTHER person's support epochs (does any support help?). Target-only model: same objective centred on 0, trained only on the k samples. All compared with the k = 0 reference."),
    ("OUT", "calibrated predictions  ->  Box 11")])
box(14, "G", 30, 1795, 1170, 2045, "BOX 14 · negative control (the lie detector)", [
    ("DO", "re-run Boxes 4-11 with scrambled labels: flip the labels of exactly floor(n/2) subjects (all their epochs, training and test labels), balanced inside each dataset; at least 20 random flip patterns; hyperparameters fixed from the true-label run. A leak-free pipeline must score AUC = 0.5; pass if |mean - 0.5| <= 0.03. Exact balance leaves the held-out person's flip state in the minority of every training fold and pushes strong-signal units BELOW 0.5, so a rebalanced version drops majority-state training subjects until flipped = unflipped."),
    ("OUT", "pass / fail stamp (descriptive; no p-values)")])
box(15, "H", 1250, 1795, 2550, 2045, "BOX 15 · statistics", [
    ("IN", "per-subject AUC vectors."),
    ("DO", "average over seeds, pair by subject, compare inside pre-defined families: paired Wilcoxon signed-rank test, Benjamini-Hochberg false-discovery-rate control, effect size d_z. MDE = (t_alpha/2 + t_beta) x SD_diff / sqrt(n)  (t quantiles at alpha 0.05 two-sided, power 0.80, df = n - 1; SD_diff = SD of the paired differences). A gap below the MDE (or q >= 0.05) = 'indistinguishable'."),
    ("OUT", "family tables  ->  Box 17")])
box(16, "I", 2650, 1795, 3815, 2045, "BOX 16 · sensitivity branches (the what-if box)", [
    ("DO", "re-clean COG-BCI with STEW's eye-proxy method and rerun the cross-dataset cells; widen the learning-rate grid by one value each side; vary pooling and normalisation; diagnostic: fit the probe separately on each dataset and compare the learned activation patterns A = Cov(F) w."),
    ("OUT", "altered scores  ->  Box 15")])
box(17, "J", 1250, 2075, 2550, 2150, "BOX 17 · outputs", [("", "tables, family readings (above / below / indistinguishable), figures. END")])

# ----------------------------------------------------------------------------------------------- drawing
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=SURF); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
fig.canvas.draw(); rend = fig.canvas.get_renderer()
def charw(fs):                                                         # average character width in px for the body font
    t = ax.text(0, 0, "abcdefghijklmnopqrstuvwxyz ABCDEFGHIJKLM 0123456789 (|)", fontsize=fs); b = t.get_window_extent(rend); t.remove(); return b.width / 60
def layout(fs):
    cw = charw(fs); lh = fs * 100 / 72 * 1.28; tagw = 62; res = {}
    for k, b in B.items():
        w = b["x1"] - b["x0"] - 28; lines = []
        for tag, text in b["body"]:
            tw = tagw if tag else 0; n = max(12, int((w - tw) / cw * 0.93))
            wl = textwrap.wrap(text, n) or [""]
            for j, l in enumerate(wl): lines.append((tag if j == 0 else "", l, tw))
        need = 40 + len(lines) * lh + 12 if k not in ("d1", "d2", "d3") else 24 + len(lines) * lh + 12
        res[k] = (lines, need, lh)
    return res
fs = 13.5
while True:
    res = layout(fs); over = [k for k, (l, need, lh) in res.items() if need > B[k]["y1"] - B[k]["y0"] + 1]
    if not over or fs < 8: break
    fs -= 0.25
print("body font", fs, "overflowing:", over)
head_fs = fs * 1.12
for k, b in B.items():
    c = COL[b["st"]]; x0, y0, x1, y1 = b["x0"], b["y0"], b["x1"], b["y1"]
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=14", fc=tint(c), ec=c, lw=2.2, zorder=3))
    hh = 40 if k not in ("d1", "d2", "d3") else 24
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, hh, boxstyle="round,pad=0,rounding_size=14", fc=c, ec=c, lw=2.2, zorder=4))
    ax.text(x0 + 14, y0 + hh / 2, b["head"], color="white", fontsize=head_fs if hh == 40 else fs, fontweight="bold", va="center", ha="left", zorder=5)
    lines, need, lh = res[k]; y = y0 + hh + 10 + lh * 0.5
    for tag, text, tw in lines:
        if tag: ax.text(x0 + 14, y, tag, color=c, fontsize=fs, fontweight="bold", va="center", ha="left", zorder=5)
        ax.text(x0 + 14 + tw, y, text, color=INK, fontsize=fs, va="center", ha="left", zorder=5); y += lh
# loop frame
from matplotlib.patches import Rectangle
ax.add_patch(FancyBboxPatch((6, 765), W - 12, 995, boxstyle="round,pad=0,rounding_size=30", fc="none", ec=INK2, lw=2.6, ls=(0, (9, 6)), zorder=1))
ax.text(40, 785, "LOOP  (Boxes 5-13): for each cell -> each held-out subject -> each seed (3 for frozen lanes, 5 for fine-tuning)", color=INK2, fontsize=fs * 1.05, fontweight="bold", va="center", ha="left", zorder=5)

def cx(k): return (B[k]["x0"] + B[k]["x1"]) / 2
def poly(pts, color=INK2, lw=2.4, ls="-", label=None, lpos=None, arrow=True, z=2):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="round")
    if arrow:
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ax.annotate("", xy=(xb, yb), xytext=(xb - (xb - xa) * 0.001, yb - (yb - ya) * 0.001), arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=26), zorder=z + 1)
    if label:
        lx, ly = lpos if lpos else pts[0]
        ax.text(lx, ly, label, color=color, fontsize=fs * 0.92, ha="left", va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1.5))
# stage A
poly([(755, 88), (755, 118)]); poly([(1355, 88), (1355, 118)]); poly([(2295, 88), (2295, 118)])
poly([(1055, 335), (1055, 355), (1330, 355), (1330, 375)], label="clean 14-channel EEG", lpos=(700, 355)); poly([(2675, 335), (2675, 355), (2110, 355), (2110, 375)], label="clean 14-channel EEG", lpos=(2705, 355))
poly([(cx(3), 540), (cx(3), 580)], label="4 stored tasks", lpos=(cx(3) + 14, 560)); poly([(cx(4), 745), (cx(4), 805)], label="train / validation / test batches", lpos=(cx(4) + 14, 783))
# B10 -> lanes, lanes -> B11
for i, k in enumerate([5, 6, 7, 8, 9]):
    poly([(cx(k), 905), (cx(k), 945)]); poly([(cx(k), 1325), (cx(k), 1365)])
ax.text(cx(7) + 14, 925, "data flows through to every lane", color=INK2, fontsize=fs * 0.88, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
ax.text(cx(7) + 14, 1345, "predictions merge", color=INK2, fontsize=fs * 0.88, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
# side branch: lane 1 -> B13 -> B11
poly([(600, 1100), (560, 1100)]); poly([(295, 1325), (295, 1455), (600, 1455)])
ax.text(40, 1400, "fine-tuned predictions", color=INK2, fontsize=fs * 0.9, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
# diamond
dcx, dcy, dw, dh = 1800, 1655, 400, 78
ax.add_patch(Polygon([(dcx, dcy - dh), (dcx + dw, dcy), (dcx, dcy + dh), (dcx - dw, dcy)], closed=True, fc=tint(COL["E"]), ec=COL["E"], lw=2.4, zorder=4))
ax.text(dcx, dcy - 6, "STAGE E  ·  which access level?", ha="center", va="center", fontsize=fs * 1.08, fontweight="bold", color=INK, zorder=5)
ax.text(dcx, dcy + 30, "how much target data may the model see?", ha="center", va="center", fontsize=fs * 0.9, color=INK2, zorder=5)
poly([(dcx, 1545), (dcx, dcy - dh)], label="per-subject AUC vectors", lpos=(dcx + 14, 1558))
poly([(dcx + dw, dcy), (3550, dcy), (3550, 1305)], color=COL["E"], label="A2  a few labeled target samples", lpos=(2260, dcy - 22))
poly([(3150, 1305), (3150, 1455), (3000, 1455)], color=COL["E"]); ax.text(3160, 1380, "calibrated predictions", color=COL["E"], fontsize=fs * 0.88, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
poly([(dcx - dw, dcy), (18, dcy), (18, 855), (600, 855)], color=COL["E"], label="A1  unlabeled target data  ->  activates Box 10 alignment", lpos=(70, dcy - 22))
poly([(dcx, dcy + dh), (dcx, 1795)], color=COL["E"], label="A0  no target data  ->  scores go on to Box 15", lpos=(dcx + 14, 1778))
# controls and what-ifs
poly([(600, 1760), (600, 1795)], color=COL["G"], ls=(0, (3, 4))); ax.text(612, 1778, "same data, scrambled labels", color=COL["G"], fontsize=fs * 0.88, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
poly([(1170, 1920), (1250, 1920)], color=COL["G"], ls=(0, (3, 4)))
poly([(3400, 1760), (3400, 1795)], color=COL["I"], ls=(0, (3, 4))); ax.text(3412, 1778, "altered cleaning / grids / pooling", color=COL["I"], fontsize=fs * 0.88, va="center", zorder=6, bbox=dict(fc=SURF, ec="none", pad=1))
poly([(2650, 1920), (2550, 1920)], color=COL["I"])
poly([(cx(15), 2045), (cx(15), 2075)])
# legend (bottom-left of stage A free area)
ax.text(30, 40, "PIPELINE FLOWCHART", fontsize=fs * 1.9, fontweight="bold", color=INK, va="top")
ax.text(30, 110, "Boxes 1-17, stages A-J.", fontsize=fs * 1.0, color=INK2, va="top")
ax.text(30, 148, "solid arrow = data flow", fontsize=fs * 0.95, color=INK2, va="top"); ax.text(30, 184, "dotted arrow = side check / re-run", fontsize=fs * 0.95, color=INK2, va="top")
ax.text(30, 220, "dashed frame = repeated loop", fontsize=fs * 0.95, color=INK2, va="top")
yy = 275
for st, name in [("A", "data to epochs"), ("B", "experimental cells"), ("C", "parallel feature lanes"), ("D", "tuning + scoring"), ("E", "target-data decision"), ("F", "fine-tuning"), ("G", "negative control"), ("H", "statistics"), ("I", "sensitivity"), ("J", "outputs")]:
    ax.add_patch(FancyBboxPatch((30, yy - 11), 26, 22, boxstyle="round,pad=0,rounding_size=5", fc=COL[st], ec="none", zorder=3)); ax.text(68, yy, f"Stage {st}: {name}", fontsize=fs * 0.95, color=INK, va="center"); yy += 30
base = sys.argv[1]                                                    # base path without extension: writes vector PDF + SVG and PNGs at 4K, 8K and 16K
fig.savefig(base + ".pdf", facecolor=SURF); fig.savefig(base + ".svg", facecolor=SURF)
for name, dpi in (("4k", 100), ("8k", 200), ("16k", 400)): fig.savefig(f"{base}_{name}.png", dpi=dpi, facecolor=SURF)
print("saved", base)
