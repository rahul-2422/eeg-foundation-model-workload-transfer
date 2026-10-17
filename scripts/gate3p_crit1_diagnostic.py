# Criterion-1 diagnostic (REVE on STEW, mean pooling, negative control 0.553): null distribution of the subject-mean AUC under the SAME
# recording-level shuffle (permuted_labels, T2), many repetitions, pretrained native encoders, mean pooling, seed-0 cap draws. Control design and gate rule are
# unchanged; this only repeats the pre-registered shuffle more times. Resumable (results saved per model and rep).
import os, pickle, sys, time, warnings
import numpy as np
import torch
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A
import gate3p_smoke as G

NREP = int(os.environ.get("NREP", "100"))
OUT = os.path.join(G.OUT, "crit1_diagnostic_raw.pkl")
CACHE = os.path.join(G.ROOT, "data", "gate3p_cache"); os.makedirs(CACHE, exist_ok=True)

def main(models):
    torch.set_num_threads(int(os.environ.get("THREADS", "10")))
    X, y, subj, rec = G.load_task("T2")
    subs = list(np.unique(subj)); ncls = 2
    caps = [G.cap_idx(y, subj, h, 0, f) for f, h in enumerate(subs)]
    tests = [np.where(subj == h)[0] for h in subs]
    res = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {}
    flips = {}
    for rep in range(NREP):
        rng = np.random.default_rng(1000 + rep)
        flips[rep] = np.array([rng.integers(0, 2) for _ in subs]).astype(bool)  # same draw order as permuted_labels for T2
    yperm = {rep: G.permuted_labels("T2", y, subj, rec, rep) for rep in range(NREP)}
    for m in models:
        todo = [r for r in range(NREP) if (m, r) not in res]
        if not todo:
            continue
        # embeddings (mean pooling only): fold-independent models once; REVE per fold (z-score statistics come from the training fold)
        cp = os.path.join(CACHE, f"stew_{m}_mean.pkl")
        if os.path.exists(cp):
            emb = pickle.load(open(cp, "rb"))
        else:
            t0 = time.time(); fm = A.FM(m, True, 0, "native")
            if m == "reve":
                emb = []
                for f, h in enumerate(subs):
                    tr, te = caps[f], tests[f]
                    fm.fit_norm(X[tr].astype(np.float64))
                    emb.append((fm.embed(X[tr].astype(np.float64))[0], fm.embed(X[te].astype(np.float64))[0]))
            else:
                M, _ = fm.embed(X.astype(np.float64))
                emb = [(M[caps[f]], M[tests[f]]) for f in range(len(subs))]
            pickle.dump(emb, open(cp, "wb")); print(m, "embedded in %.0fs" % (time.time() - t0), flush=True)
        for rep in todo:
            aucs = np.array([G.probe(emb[f][0], yperm[rep][caps[f]], emb[f][1], yperm[rep][tests[f]], ncls)[0] for f in range(len(subs))])
            res[(m, rep)] = dict(auc=aucs, flipped=int(flips[rep].sum()))
            pickle.dump(res, open(OUT + ".tmp", "wb")); os.replace(OUT + ".tmp", OUT)
            if rep < 3 or rep % 10 == 0:
                print(m, "rep", rep, "subject-mean AUC %.3f (flipped %d/%d)" % (np.nanmean(aucs), flips[rep].sum(), len(subs)), flush=True)

if __name__ == "__main__":
    main(sys.argv[1].split(",") if len(sys.argv) > 1 else ["reve", "labram", "cbramod", "biot"])
