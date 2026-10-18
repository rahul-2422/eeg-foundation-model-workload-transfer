import pickle, numpy as np, glob, itertools
P = "reports/phaseD/"
D = pickle.load(open(P + "crit1_diagnostic_raw.pkl", "rb"))
main = {}
for f in glob.glob(P + "gate3p_T2_*.pkl"): main.update(pickle.load(open(f, "rb")))
rng = np.random.default_rng(0)
out = []
def pr(s=""): print(s); out.append(s)
models = ["reve", "labram", "cbramod", "biot"]
NREP = max(r for (_, r) in D) + 1
pr(f"Repetitions per model in the null: {NREP} (reps 0-2 are the three repetitions of the original Gate 3P control).")
for m in models:
    rep_means = np.array([np.nanmean(D[(m, r)]["auc"]) for r in range(NREP)])
    flipped = np.array([D[(m, r)]["flipped"] for r in range(NREP)])
    orig = np.array([np.nanmean(main[(m, "pre", "native", 0)]["rows"][("mean", f"perm{r}")][:, 0]) for r in range(3)])
    # reproduction check of the original per-subject AUCs
    dif = max(np.nanmax(np.abs(D[(m, r)]["auc"] - main[(m, "pre", "native", 0)]["rows"][("mean", f"perm{r}")][:, 0])) for r in range(3))
    obs3 = orig.mean()
    trip_nonoverlap = rep_means[: NREP // 3 * 3].reshape(-1, 3).mean(1)
    trip_random = np.array([rng.choice(rep_means, 3, replace=False).mean() for _ in range(20000)])
    pr(f"\n### {m} (STEW, pretrained native, mean pooling)")
    pr(f"- original control: reps {np.round(orig,3).tolist()}, 3-rep mean {obs3:.3f}; reproduction: max |per-subject AUC difference| vs original run = {dif:.1e}")
    pr(f"- single-rep subject-mean AUC under the shuffle (n={NREP}): mean {rep_means.mean():.3f}, SD {rep_means.std(ddof=1):.3f}, 2.5/50/97.5 percentiles {np.percentile(rep_means,2.5):.3f}/{np.percentile(rep_means,50):.3f}/{np.percentile(rep_means,97.5):.3f}, min {rep_means.min():.3f}, max {rep_means.max():.3f}; fraction of reps >= 0.55: {(rep_means>=0.55).mean():.2f}")
    pr(f"- 3-rep mean null: non-overlapping triplets (n={len(trip_nonoverlap)}) mean {trip_nonoverlap.mean():.3f} SD {trip_nonoverlap.std(ddof=1):.3f}; random triplets (20,000 draws) SD {trip_random.std(ddof=1):.3f}; 97.5th percentile {np.percentile(trip_random,97.5):.3f}")
    pr(f"- where the observed 3-rep mean {obs3:.3f} falls: percentile {100*(trip_random<obs3).mean():.1f} of the random-triplet null (P[null >= observed] = {(trip_random>=obs3).mean():.3f}); fraction of triplets with mean > 0.55: {(trip_random>0.55).mean():.3f}")
    r_imb = np.corrcoef(rep_means, np.abs(flipped - 17))[0, 1]
    pr(f"- rep mean vs flip imbalance |flipped-17|: correlation {r_imb:+.2f} (flipped counts range {flipped.min()}-{flipped.max()} of 34)")
m = "reve"
pr("\n### REVE per-subject AUCs under the shuffle (34 held-out subjects, the three original repetitions)")
subs = main[(m, "pre", "native", 0)]["subjects"]
for r in range(3):
    a = D[(m, r)]["auc"]
    pr(f"- rep {r} (flipped {D[(m,r)]['flipped']}/34): subject-mean {np.nanmean(a):.3f}, SD across subjects {np.nanstd(a,ddof=1):.3f}, min {np.nanmin(a):.3f}, max {np.nanmax(a):.3f}")
    pr("  AUCs: " + ", ".join(f"{x:.2f}" for x in a))
open(P + "crit1_diagnostic_summary.md", "w").write("\n".join(out))
