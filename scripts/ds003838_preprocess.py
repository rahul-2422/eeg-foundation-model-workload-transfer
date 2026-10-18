# ds003838 preprocessing, exactly as reports/phaseC/DS003838_PREREG.md (front-end rule: full-montage ICA, then project to 14 channels).
# One output file per subject (resumable): data/ds003838/epochs/<sub>.npz. Usage: python ds003838_preprocess.py [sub-032 ...]
import csv
import glob
import os
import re
import sys
import warnings

import h5py
import mne
import numpy as np
from mne.preprocessing import ICA
from mne_icalabel import label_components
from scipy.signal import resample_poly, welch

warnings.filterwarnings("ignore")
mne.set_log_level("ERROR")
ROOT = os.path.join(os.path.dirname(__file__), "..")
DS = os.path.join(ROOT, "data", "ds003838")
OUT = os.path.join(DS, "epochs")
OUT_SPEC = os.path.join(DS, "epochs_spec")  # --spec mode: extra features only (exploratory montage check)
OURS14 = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]
THETA_CLUSTER = ["Fz", "F1", "F2", "AFz"]
EXCLUDE_LABELS = {"eye blink", "muscle artifact", "heart beat"}
FS1, FS2, FS3 = 1000.0, 250.0, 128.0


def read_set(path):
    f = h5py.File(path, "r")
    labels = ["".join(chr(int(c)) for c in np.array(f[r]).ravel()) for r in f["chanlocs"]["labels"][:, 0]]
    data = f["data"]  # (pnts, nbchan), microvolts
    out = np.empty((data.shape[1], (data.shape[0] + 3) // 4), dtype=np.float32)
    step = 1_000_000
    for i in range(0, data.shape[0], step):  # anti-aliased 1000 -> 250 Hz in chunks that keep 4-sample alignment
        chunk = np.asarray(data[i:i + step], dtype=np.float32).T
        out[:, i // 4: i // 4 + (chunk.shape[1] + 3) // 4] = resample_poly(chunk, 1, 4, axis=1)[:, :(chunk.shape[1] + 3) // 4]
    return labels, out * 1e-6  # volts at 250 Hz


def parse_events(tsv):
    """-> list of sequences: dict(kind, n, onsets(list of digit onsets in s))."""
    seqs, cur = [], None
    for r in csv.DictReader(open(tsv), delimiter="\t"):
        m = re.match(r"(memory|control) (\d+)/(\d+)", r["trial_type"])
        if not m:
            continue
        k, n = int(m.group(2)), int(m.group(3))
        if k == 1:
            cur = dict(kind=m.group(1), n=n, onsets=[])
            seqs.append(cur)
        cur["onsets"].append(float(r["onset"]))
    return [s for s in seqs if len(s["onsets"]) == s["n"]]


def process(sub, spec=False):
    dst = os.path.join(OUT_SPEC if spec else OUT, sub + ".npz")
    if os.path.exists(dst):
        return
    eeg = os.path.join(DS, sub, "eeg", f"{sub}_task-memory_eeg.set")
    labels, x = read_set(eeg)  # (63, N) volts, 250 Hz
    info = mne.create_info(labels, FS2, "eeg")
    raw = mne.io.RawArray(x, info)
    raw.set_montage("standard_1020", on_missing="ignore")
    del x
    raw.notch_filter(50.0)
    ica_copy = raw.copy().filter(1.0, None)
    raw.filter(0.5, 45.0)
    for r in (raw, ica_copy):
        r.set_eeg_reference("average", projection=False)
    # ICA fitted on 10 x 60 s evenly spaced chunks of the ICA copy (computational deviation, logged in the prereg)
    n = ica_copy.n_times
    starts = np.linspace(0, n - 60 * int(FS2), 10).astype(int)
    chunks = np.concatenate([ica_copy.get_data(start=s, stop=s + 60 * int(FS2)) for s in starts], axis=1)
    fit_raw = mne.io.RawArray(chunks, ica_copy.info.copy())
    rank = int((np.linalg.svd(chunks[:, ::5], compute_uv=False) > 1e-6 * np.linalg.svd(chunks[:, ::5], compute_uv=False)[0]).sum())
    ica = ICA(n_components=rank, method="infomax", fit_params=dict(extended=True), random_state=97, max_iter="auto")
    ica.fit(fit_raw)
    lab = label_components(fit_raw, ica, method="iclabel")
    excl = [i for i, (l, p) in enumerate(zip(lab["labels"], lab["y_pred_proba"])) if l in EXCLUDE_LABELS and p > 0.90]
    ica.exclude = excl
    raw = ica.apply(raw)
    cleaned = raw.get_data()  # (63, N) 250 Hz, cleaned
    names = raw.ch_names
    # 14-channel projection, then 128 Hz
    x14 = resample_poly(cleaned[[names.index(c) for c in OURS14]], 64, 125, axis=1).astype(np.float32)
    ci = [names.index(c) for c in THETA_CLUSTER]
    seqs = parse_events(os.path.join(DS, sub, "eeg", f"{sub}_task-memory_events.tsv"))
    rows = []  # (cls, load, seq_id, block_id, pos_in_block, digit_pos, onset)
    cls_of = {"memory": 1, "control": 0}
    block, prev_kind, pos = 0, None, 0
    for si, s in enumerate(seqs):
        if s["kind"] != prev_kind:
            block += 1; pos = 0; prev_kind = s["kind"]
        pos += 1
        for k, t in enumerate(s["onsets"]):
            rows.append((cls_of[s["kind"]], s["n"], si, block, pos, k + 1, t))
        rows.append((cls_of[s["kind"]], s["n"], si, block, pos, s["n"] + 1, s["onsets"][-1] + 2.0))  # first 2 s of retention
    E, meta, theta_abs, theta_rel, S14, S63 = [], [], [], [], [], []
    i14 = [names.index(c) for c in OURS14]
    ntot = x14.shape[1]
    for r in rows:
        a = int(round(r[6] * FS3)); b = a + 256
        a2 = int(round(r[6] * FS2)); b2 = a2 + 500
        if b > ntot or b2 > cleaned.shape[1]:
            continue
        seg = x14[:, a:b]
        if np.ptp(seg, axis=1).max() > 200e-6:
            continue
        f, p = welch(cleaned[ci, a2:b2], fs=FS2, nperseg=500, axis=1)
        th = p[:, (f >= 4) & (f <= 8)].mean(); tot = p[:, (f >= 1) & (f <= 45)].mean()
        if spec:
            S14.append(cleaned[i14, a2:b2]); S63.append(cleaned[:, a2:b2])
        E.append(seg); meta.append(r[:6]); theta_abs.append(np.log10(th)); theta_rel.append(th / tot)
    if spec:  # features from the cleaned 250 Hz data: 14-channel subset and all 63 channels, same kept epochs
        from stage1_classify_gate2p import spectral_features
        os.makedirs(OUT_SPEC, exist_ok=True)
        np.savez(dst + ".tmp.npz", F14=spectral_features(np.stack(S14), FS2).astype(np.float32), F63=spectral_features(np.stack(S63), FS2).astype(np.float32),
                 meta=np.array(meta), n_kept=len(E), ch63=np.array(names))
        os.replace(dst + ".tmp.npz", dst)
        print(sub, "spec features for", len(E), "epochs", flush=True)
        return
    os.makedirs(OUT, exist_ok=True)
    np.savez(dst + ".tmp.npz", X=np.stack(E), meta=np.array(meta), theta_abs=np.array(theta_abs), theta_rel=np.array(theta_rel),
             n_events=len(rows), n_kept=len(E), ica_excluded=len(excl), ica_comps=rank, ica_labels=np.array(lab["labels"]))
    os.replace(dst + ".tmp.npz", dst)
    print(sub, "epochs kept", len(E), "of", len(rows), "ICA excluded", len(excl), "of", rank, flush=True)


if __name__ == "__main__":
    spec = "--spec" in sys.argv
    sys.argv = [a for a in sys.argv if a != "--spec"]
    shard = os.environ.get("SHARD")  # "i/N"
    subs = sys.argv[1:] or sorted(os.path.basename(p) for p in glob.glob(os.path.join(DS, "sub-*")))
    if shard:
        i, n = map(int, shard.split("/")); subs = subs[i::n]
    sys.path.insert(0, os.path.dirname(__file__))
    for s in subs:
        if os.path.exists(os.path.join(DS, s, "eeg", f"{s}_task-memory_eeg.set")):
            process(s, spec)
