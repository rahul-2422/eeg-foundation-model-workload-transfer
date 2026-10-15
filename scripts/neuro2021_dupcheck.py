# Neuro2021 vs COG-BCI duplicate check (reports/phaseC/NEURO2021_DUPLICATE_CHECK.md). Every stage caches per-item
# results to disk and skips finished items, so any run can be killed and restarted without losing progress.
import glob
import os
import pickle
import sys
from multiprocessing import Pool

import mne
import numpy as np
from scipy.fft import irfft, rfft

mne.set_log_level("ERROR")
ROOT = os.path.join(os.path.dirname(__file__), "..")
CACHE = os.path.join(ROOT, "data", "dupcheck")
COG = os.path.join(ROOT, "data", "cogbci", "raw")
FS = 250.0
MAXLAG = int(10 * FS)
NFFT = 2 ** 18


def cog_files():
    out = []
    for stem, fam in (("MATBeasy", "matb"), ("MATBmed", "matb"), ("MATBdiff", "matb"),
                      ("RS_Beg_EO", "rest"), ("RS_Beg_EC", "rest")):
        for p in sorted(glob.glob(os.path.join(COG, "**", "ses-*", "eeg", stem + ".set"), recursive=True)):
            parts = p.split(os.sep)
            sub = [x for x in parts if x.startswith("sub-")][0]
            ses = [x for x in parts if x.startswith("ses-")][0]
            out.append((f"{sub}_{ses}_{stem}", fam, p))
    return out


def cache_cog(item):
    key, fam, path = item
    dst = os.path.join(CACHE, "cogbci", key + ".npz")
    if os.path.exists(dst):
        return key
    raw = mne.io.read_raw_eeglab(path, preload=True)
    raw.drop_channels([c for c in raw.ch_names if c.upper().startswith("ECG")])
    raw.filter(1.0, 40.0)
    raw.resample(FS)
    np.savez(dst + ".tmp.npz", x=raw.get_data().astype(np.float32), ch=np.array(raw.ch_names))
    os.replace(dst + ".tmp.npz", dst)
    return key


def prep(x, ch, shared):
    idx = [ch.index(c) for c in shared]
    x = x[idx].astype(np.float64)
    x = x - x.mean(axis=0, keepdims=True)  # average reference over the shared set
    x = (x - x.mean(axis=1, keepdims=True)) / (x.std(axis=1, keepdims=True) + 1e-20)
    return x


def score(xa, xb):
    """median over channels of max normalized cross-correlation over +/-MAXLAG samples."""
    na, nb = xa.shape[1], xb.shape[1]
    A = rfft(xa, NFFT, axis=1)
    B = rfft(xb, NFFT, axis=1)
    cc = irfft(A * np.conj(B), NFFT, axis=1)  # cc[k] = sum_t a[t+k] b[t]
    lags = np.r_[0:MAXLAG + 1, NFFT - MAXLAG:NFFT]
    cc = cc[:, lags]
    lagv = np.r_[0:MAXLAG + 1, -MAXLAG:0]
    overlap = np.minimum(na, nb + lagv) - np.maximum(0, lagv)
    cc = cc / np.maximum(overlap, 1)
    return float(np.median(cc.max(axis=1)))


def load_cog(key):
    d = np.load(os.path.join(CACHE, "cogbci", key + ".npz"))
    return d["x"], list(d["ch"])


STATE = {}


def match_one(item):
    key, fam, _ = item
    shared, cogs, outdir = STATE["shared"], STATE["cogs"], STATE["outdir"]
    dst = os.path.join(outdir, key + ".pkl")
    if os.path.exists(dst):
        return key
    d = np.load(os.path.join(CACHE, "neuro", key + ".npz"))
    xa = prep(d["x"], list(d["ch"]), shared)
    sc = {}
    for ck, cf, _ in cogs:
        if cf != fam:
            continue
        xb, cb = load_cog(ck)
        sc[ck] = score(xa, prep(xb, cb, shared))
    pickle.dump(sc, open(dst + ".tmp", "wb"))
    os.replace(dst + ".tmp", dst)
    return key


def null_pair(args):
    ka, kb, shared = args
    xa, ca = load_cog(ka)
    xb, cb = load_cog(kb)
    return (ka, kb, score(prep(xa, ca, shared), prep(xb, cb, shared)))


if __name__ == "__main__":
    os.makedirs(os.path.join(CACHE, "cogbci"), exist_ok=True)
    mode = sys.argv[1]
    nproc = int(os.environ.get("NPROC", "12"))
    if mode == "cache-cog":
        items = cog_files()
        with Pool(nproc) as p:
            for i, k in enumerate(p.imap_unordered(cache_cog, items), 1):
                if i % 25 == 0:
                    print(i, "/", len(items), flush=True)

    NEURO = os.path.join(ROOT, "data", "neuro2021", "extracted")

    def neuro_items():
        out = []
        for p in sorted(glob.glob(os.path.join(NEURO, "P*", "S*", "eeg", "*.set"))):
            b = os.path.basename(p)[:-4]
            if b.endswith("RSraw"):
                fam = "rest"
            elif b.endswith("_RS"):
                continue  # cleaned/epoched rest: not used (raw rest preferred, pre-reg item 2)
            else:
                fam = "matb"
            out.append((b, fam, p))
        return out

    def cache_neuro(item):
        key, fam, path = item
        dst = os.path.join(CACHE, "neuro", key + ".npz")
        if os.path.exists(dst):
            return key
        if key.endswith("RSraw"):
            raw = mne.io.read_raw_eeglab(path, preload=True)
            raw.drop_channels([c for c in raw.ch_names if c.upper().startswith("ECG") or c.upper() in ("EKG", "HR")])
            raw.filter(1.0, 40.0)
            raw.resample(FS)
            x, ch = raw.get_data(), raw.ch_names
        else:
            e = mne.io.read_epochs_eeglab(path)
            d = e.get_data()  # (n, ch, t), already 250 Hz, cleaned
            x, ch = np.concatenate(list(d), axis=1), e.ch_names
        np.savez(dst + ".tmp.npz", x=x.astype(np.float32), ch=np.array(ch))
        os.replace(dst + ".tmp.npz", dst)
        return key

    def shared_channels():
        n = np.load(glob.glob(os.path.join(CACHE, "neuro", "*MATBeasy.npz"))[0])["ch"]
        c = np.load(glob.glob(os.path.join(CACHE, "cogbci", "*MATBeasy.npz"))[0])["ch"]
        return [x for x in n if x in set(c)]

    if mode == "cache-neuro":
        os.makedirs(os.path.join(CACHE, "neuro"), exist_ok=True)
        items = neuro_items()
        with Pool(nproc) as p:
            for i, k in enumerate(p.imap_unordered(cache_neuro, items), 1):
                if i % 20 == 0:
                    print(i, "/", len(items), flush=True)
    elif mode == "null":
        shared = shared_channels()
        print("shared channels:", len(shared), flush=True)
        dst = os.path.join(CACHE, "null.pkl")
        keys = {"matb": [k for k, f, _ in cog_files() if f == "matb"], "rest": [k for k, f, _ in cog_files() if f == "rest"]}
        rng = np.random.default_rng(0)
        pairs = []
        for fam in ("matb", "rest"):
            ks = keys[fam]
            while sum(1 for p in pairs if p[3] == fam) < 200:
                a, b = rng.choice(len(ks), 2, replace=False)
                pairs.append((ks[a], ks[b], shared, fam))
        with Pool(nproc) as p:
            res = p.map(null_pair, [(a, b, s) for a, b, s, _ in pairs])
        vals = np.array([r[2] for r in res])
        pickle.dump(dict(pairs=[(r[0], r[1]) for r in res], vals=vals), open(dst, "wb"))
        print("null: min %.4f median %.4f max %.4f  (n=%d)" % (vals.min(), np.median(vals), vals.max(), len(vals)))
    elif mode == "match":
        shared = shared_channels()
        null = pickle.load(open(os.path.join(CACHE, "null.pkl"), "rb"))["vals"]
        T = float(null.max() + 0.10)
        print("threshold T = %.4f" % T, flush=True)
        items = neuro_items()
        cogs = cog_files()
        outdir = os.path.join(CACHE, "match")
        os.makedirs(outdir, exist_ok=True)

        STATE.update(shared=shared, cogs=cogs, outdir=outdir)

        def _unused(item):
            key, fam, _ = item
            dst = os.path.join(outdir, key + ".pkl")
            if os.path.exists(dst):
                return key
            d = np.load(os.path.join(CACHE, "neuro", key + ".npz"))
            xa = prep(d["x"], list(d["ch"]), shared)
            sc = {}
            for ck, cf, _ in cogs:
                if cf != fam:
                    continue
                xb, cb = load_cog(ck)
                sc[ck] = score(xa, prep(xb, cb, shared))
            pickle.dump(sc, open(dst + ".tmp", "wb"))
            os.replace(dst + ".tmp", dst)
            return key

        with Pool(nproc) as p:
            for i, k in enumerate(p.imap_unordered(match_one, items), 1):
                if i % 10 == 0:
                    print(i, "/", len(items), flush=True)
