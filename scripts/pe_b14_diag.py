# B14 exploratory diagnostic (implementation notes item 18). POST HOC, EXPLORATORY, CPU only; cannot change any registered reading.
# (a) systematic or minority: number of the 34 STEW subjects (C1 target) whose seed-averaged AUC is below 0.5, exact two-sided sign test, for the Riemannian and spectral views.
# (b) direction check: 14 shared channels, tangent space taken at each dataset's own Riemannian mean (per-dataset re-centering: both tangent spaces at the identity), the primary Riemannian tangent-space logistic
#     regression fitted separately on all COG-BCI subjects and on all STEW subjects (C = the C1 value of seed 0, plus the other two C values chosen by the C1 seeds as a stability check), weights converted to activation
#     patterns A = Cov(F) w (Haufe et al. 2014); Pearson correlation of the two patterns, five largest-|loading| features of each. Spectral view as reference (linear surrogate: the registered view is an RBF-SVM without weights).
import os, pickle, sys, warnings
import numpy as np
from scipy.stats import binomtest, pearsonr
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import pe_cells as CE, pe_common as PC, pe_lr, pe_classical as PCL
from pyriemann.estimation import Covariances
from pyriemann.tangentspace import TangentSpace
from pyriemann.utils.tangentspace import upper
from sklearn.preprocessing import StandardScaler
from stage1_classify_gate2p import spectral_features
import fm_adapter as A

OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE"); CH = A.OURS14; EDGE = {"AF3", "AF4", "F7", "F8", "T7", "T8"}
BANDS = ["delta", "theta", "alpha", "beta", "gamma"]
out = ["# B14 diagnostic (EXPLORATORY: post hoc, CPU only, cannot change any registered reading)", "",
       "Implementation notes item 18; `PROGRESS.md`, Blocker B14 'Resulting action' 3 (a) and (b). All numbers below are recomputed from the stored results and the epoch store; nothing registered is edited.", ""]
w = out.append

# ---- (a)
cl = pickle.load(open(os.path.join(OUT, "classical_wA.pkl"), "rb"))
w("## (a) Systematic or minority? C1 (COG-BCI -> STEW), 34 target subjects, seed-averaged per-subject AUC\n")
w("| view | mean AUC | subjects below 0.5 | of | exact two-sided sign test p | subjects equal to 0.5 |\n|---|---|---|---|---|---|")
for u in ("riem", "spectral", "csp"):
    a = np.nanmean([cl[("C1", u, s)]["auc"] for s in range(3)], 0); n = int(np.sum(a != 0.5)); k = int(np.sum(a < 0.5))
    w(f"| {u} | {a.mean():.3f} | {k} | {len(a)} | {binomtest(k, n, 0.5).pvalue:.3g} | {int(np.sum(a == 0.5))} |")
w("\nDescriptive; the sign test treats subjects as independent, which the shared source-trained model does not guarantee (see the LOSO caveat in the pre-E3 report).\n")

# ---- (b)
Xc, yc, sc_, rc = CE.task("T3"); Xs, ys, ss, rs = CE.task("T2")
tc = PC.cap_indices(yc, sc_, None, 0, 0); ts = PC.cap_indices(ys, ss, None, 0, 0)       # the capped all-subject samples the C1/C2 fits use (seed 0)
Xc_, Xs_ = np.asarray(Xc[tc]), np.asarray(Xs[ts]); yc_, ys_ = yc[tc], ys[ts]
iu = np.triu_indices(14); names = [f"{CH[i]}" if i == j else f"{CH[i]}x{CH[j]}" for i, j in zip(*iu)]
M = np.arange(196.0).reshape(14, 14); M = (M + M.T) / 2
order_ok = np.allclose(upper(M[None])[0][:3], [M[0, 0], M[0, 1] * np.sqrt(2), M[0, 2] * np.sqrt(2)])
w("## (b) Direction check: Riemannian tangent-space logistic regression fitted separately on each dataset\n")
w(f"Setup: 14 shared channels; OAS covariances; tangent space at each dataset's own Riemannian mean (per-dataset re-centering); features standardized; pyriemann feature order checked (first coordinates: diagonal AF3 then off-diagonal AF3xF7, AF3xF3: {order_ok}). Samples: the capped all-subject samples of seed 0 ({len(tc)} COG-BCI epochs, {len(ts)} STEW epochs).\n")
Cs = {int(s): float(cl[("C1", "riem", s)]["C"][0]) for s in range(3)}
w(f"Frozen C from C1 for seed 0: **{Cs[0]:g}** (the three C1 seeds chose {Cs[0]:g}, {Cs[1]:g}, {Cs[2]:g}: the choice is unstable across seeds); the other two values are run as a stability check.\n")


def fit_pattern(X, y, C, kind):
    if kind == "riem":
        Cv = Covariances(estimator="oas").transform(X); ts_ = TangentSpace().fit(Cv); F = ts_.transform(Cv)
    else:
        F = spectral_features(X, 128.0)
    sc = StandardScaler().fit(F); Fs = sc.transform(F); clf = pe_lr.fit_lr(pe_lr.new_lr(C), Fs, y, f"q14 {kind}")
    wv = clf.coef_[0]; pat = np.cov(Fs, rowvar=False) @ wv
    return wv, pat, (ts_ if kind == "riem" else None), Fs


res = {}
for C in sorted(set(Cs.values()), key=lambda c: (c != Cs[0], c)):
    wc, pc, tsc, _ = fit_pattern(Xc_, yc_, C, "riem"); wsr, ps, tss, _ = fit_pattern(Xs_, ys_, C, "riem"); res[C] = (wc, pc, wsr, ps)
w("| C | Pearson r between the COG-BCI and STEW activation patterns | Pearson r between the weight vectors | Spearman rho of the patterns |\n|---|---|---|---|")
from scipy.stats import spearmanr
for C, (wc, pc, wsr, ps) in res.items():
    w(f"| {C:g}{' (frozen, seed 0)' if C == Cs[0] else ''} | {pearsonr(pc, ps)[0]:+.3f} | {pearsonr(wc, wsr)[0]:+.3f} | {spearmanr(pc, ps)[0]:+.3f} |")
wc, pc, wsr, ps = res[Cs[0]]
w(f"\nFive largest-|loading| features of each activation pattern (frozen C = {Cs[0]:g}); coordinate = tangent-space entry (diagonal = a channel, XxY = a channel pair) in the re-centered (whitened) space, so channel names are approximate; sign = direction towards the 'high workload' class:\n")
w("| rank | COG-BCI pattern | loading | STEW pattern | loading |\n|---|---|---|---|---|")
tc_, tp_ = np.argsort(-np.abs(pc))[:5], np.argsort(-np.abs(ps))[:5]
for r in range(5): w(f"| {r + 1} | {names[tc_[r]]} | {pc[tc_[r]]:+.3f} | {names[tp_[r]]} | {ps[tp_[r]]:+.3f} |")


def edge_share(pat):
    d = np.abs(np.array([pat[k] for k, (i, j) in enumerate(zip(*iu)) if i == j])); chans = [CH[i] for i, j in zip(*iu) if i == j]
    return float(sum(v for v, c in zip(d, chans) if c in EDGE) / d.sum())


w(f"\nShare of the summed |diagonal loadings| that falls on the edge channels (AF3, AF4, F7, F8, T7, T8): COG-BCI {edge_share(pc):.2f}, STEW {edge_share(ps):.2f} (6 of 14 channels = 0.43 if spread evenly).\n")

# spectral reference (linear surrogate)
Cspec = float(cl[("C1", "spectral", 0)]["C"][0])
wc_s, pc_s, _, _ = fit_pattern(Xc_, yc_, Cspec, "spec"); ws_s, ps_s, _, _ = fit_pattern(Xs_, ys_, Cspec, "spec")
fn = [f"{CH[c]} {BANDS[b]}" for b in range(5) for c in range(14)]            # band-major flattening (spectral_features docstring)
if len(pc_s) != 70: fn = [f"feature {k}" for k in range(len(pc_s))]
w("## Spectral view as reference (linear logistic-regression surrogate of the registered RBF-SVM; same numeric C as the seed-0 C1 SVM = " + f"{Cspec:g}; features are band-major, as in `spectral_features`)\n")
w(f"Pearson r between the COG-BCI and STEW activation patterns: **{pearsonr(pc_s, ps_s)[0]:+.3f}** (Spearman {spearmanr(pc_s, ps_s)[0]:+.3f}); weight vectors {pearsonr(wc_s, ws_s)[0]:+.3f}.\n")
a1, a2 = np.argsort(-np.abs(pc_s))[:5], np.argsort(-np.abs(ps_s))[:5]
w("| rank | COG-BCI pattern | loading | STEW pattern | loading |\n|---|---|---|---|---|")
for r in range(5): w(f"| {r + 1} | {fn[a1[r]]} | {pc_s[a1[r]]:+.3f} | {fn[a2[r]]} | {ps_s[a2[r]]:+.3f} |")
open(os.path.join(OUT, "B14_diagnostic.md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
