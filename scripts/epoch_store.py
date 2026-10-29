# float32, memory-mapped epoch store: data/epoch_store/<task>/X.npy (N,14,256 float32, volts) + meta.npz (y, subj, rec).
# Workers open X with mmap_mode="r": the OS page cache is shared between processes, so two workers do not each hold a copy,
# and fancy indexing only materializes the rows requested. Tasks: T1 COG-BCI MATB, T2 STEW, T3 COG-BCI extreme, T4 ds003838.
import glob, json, os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "..")
STORE = os.environ.get("EPOCH_STORE_DIR") or os.path.join(ROOT, "data", "epoch_store")   # EPOCH_STORE_DIR: sensitivity arms (item 20 d)
STEW_EP = os.path.join(ROOT, "data", "stew", "epochs_2s")
sys.path.insert(0, os.path.dirname(__file__))


def _iter_subjects(task):
    """yield (subject, X float32 (n,14,256), y, rec) one subject at a time."""
    if task in ("T1", "T3"):
        from a2b_harder_splits import load_by_subject_then_session
        from stage1_classify_gate2p import FAITHFUL_DIR
        FAITHFUL_DIR = os.environ.get("FAITHFUL_DIR_OVERRIDE") or FAITHFUL_DIR      # EOG-proxy arm: data/cogbci/stage1b_eogproxy_2s
        labmap = ({"matb_easy": 0, "matb_med": 1, "matb_diff": 2} if task == "T1" else {"rest_eo": 0, "matb_diff": 1, "nback_2": 1})
        by = load_by_subject_then_session(FAITHFUL_DIR, list(labmap))
        for s in sorted(by):
            bs = by[s]
            if len(bs) != 3 or any(set(bs[x]) != set(labmap) for x in bs):
                continue
            X, y, rec = [], [], []
            for si, ses in enumerate(sorted(bs)):
                for li, lab in enumerate(sorted(labmap)):
                    d = bs[ses][lab].get_data().astype(np.float32)
                    X.append(d); y += [labmap[lab]] * len(d); rec += [si * 10 + li] * len(d)
            yield s, np.concatenate(X), np.array(y), np.array(rec)
    elif task == "T2":
        meta = json.load(open(os.path.join(STEW_EP, "meta.json")))
        for s in sorted({k[:5] for k in meta}):
            lo, hi = s + "_lo", s + "_hi"
            if lo not in meta or hi not in meta or min(meta[lo]["retention"], meta[hi]["retention"]) < 0.30:
                continue
            a, b = (np.load(os.path.join(STEW_EP, n + ".npy")).astype(np.float32) for n in (lo, hi))
            yield s, np.concatenate([a, b]), np.array([0] * len(a) + [1] * len(b)), np.array([0] * len(a) + [1] * len(b))
    elif task == "T4":
        for pth in sorted(glob.glob(os.path.join(ROOT, "data", "ds003838", "epochs", "sub-*.npz"))):
            z = np.load(pth); m = z["meta"]
            yield os.path.basename(pth)[:-4], z["X"].astype(np.float32), m[:, 0].astype(int), m[:, 3].astype(int)
    else:
        raise ValueError(task)


def build(task):
    d = os.path.join(STORE, task); os.makedirs(d, exist_ok=True)
    n = sum(len(y) for _, _, y, _ in _iter_subjects(task))
    X = np.lib.format.open_memmap(os.path.join(d, "X.tmp.npy"), mode="w+", dtype=np.float32, shape=(n, 14, 256))
    ys, ss, rs, i = [], [], [], 0
    for s, x, y, r in _iter_subjects(task):
        X[i:i + len(x)] = x; i += len(x); ys.append(y); ss += [s] * len(y); rs.append(r)
    X.flush(); del X
    np.savez(os.path.join(d, "meta.npz"), y=np.concatenate(ys), subj=np.array(ss), rec=np.concatenate(rs))
    os.replace(os.path.join(d, "X.tmp.npy"), os.path.join(d, "X.npy"))
    print(task, "stored", n, "epochs,", len(set(ss)), "subjects")


def open_task(task):
    """-> X (memmap, read-only), y, subj, rec. Builds the store on first use."""
    d = os.path.join(STORE, task)
    if not os.path.exists(os.path.join(d, "X.npy")):
        build(task)
    m = np.load(os.path.join(d, "meta.npz"))
    return np.load(os.path.join(d, "X.npy"), mmap_mode="r"), m["y"], m["subj"], m["rec"]


if __name__ == "__main__":
    for t in sys.argv[1:] or ["T2", "T3", "T1", "T4"]:
        build(t)
