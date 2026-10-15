# STEW anchor (reports/phaseC/STEW_ANCHOR_prereg.md Section 3): Mubaroq et al. 2026 STEW pipeline.
# All unstated parameters are the frozen choices in that doc - do not tune.
import glob
import json
import os

import mne
import numpy as np

mne.set_log_level("ERROR")
RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "stew", "raw", "STEW Dataset")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "stew", "epochs_2s")
CH = "AF3 F7 F3 FC5 T7 P7 O1 O2 P8 T8 FC6 F4 F8 AF4".split()  # assumed Emotiv order (no header in files)
SFREQ = 128.0  # inferred: 19200 samples = 150 s
MAD_Z, FLAT_PTP, REJECT_PTP, MIN_RETENTION = 3.5, 1e-6, 200e-6, 0.30


def process(path):
    x = np.loadtxt(path).T * 1e-6  # (14, n) uV -> V
    info = mne.create_info(CH, SFREQ, "eeg")
    raw = mne.io.RawArray(x, info)
    raw.set_montage("standard_1020")
    raw.notch_filter(50.0)
    raw.filter(0.5, 45.0)
    # bad channels: MAD z-score on log10 peak-to-peak across channels, plus flat channels
    ptp = np.ptp(raw.get_data(), axis=1)
    lp = np.log10(np.maximum(ptp, 1e-12))
    z = 0.6745 * (lp - np.median(lp)) / (np.median(np.abs(lp - np.median(lp))) + 1e-12)
    bads = [CH[i] for i in range(14) if abs(z[i]) > MAD_Z or ptp[i] < FLAT_PTP]
    raw.info["bads"] = bads
    if bads:
        raw.interpolate_bads(reset_bads=True)
    raw.set_eeg_reference("average", projection=False)
    # ICA on 1 Hz copy, EOG proxy = mean(AF3, AF4)
    hp = raw.copy().filter(1.0, None)
    proxy = hp.get_data(picks=["AF3", "AF4"]).mean(axis=0, keepdims=True)
    eog = mne.io.RawArray(proxy, mne.create_info(["EOGP"], SFREQ, "eog"))
    hp.add_channels([eog], force_update_info=True)
    sv = np.linalg.svd(hp.get_data(picks="eeg"), compute_uv=False)
    rank = int((sv > 1e-6 * sv[0]).sum())
    ica = mne.preprocessing.ICA(n_components=rank, method="infomax",
                                fit_params=dict(extended=True), random_state=97, max_iter="auto")
    ica.fit(hp, picks="eeg")
    excl, _ = ica.find_bads_eog(hp, ch_name="EOGP", threshold=3.0, measure="zscore")
    ica.exclude = excl
    clean = ica.apply(raw.copy())
    ep = mne.make_fixed_length_epochs(clean, duration=2.0, preload=True)
    n_total = len(ep)
    ep.drop_bad(reject=dict(eeg=REJECT_PTP))
    meta = dict(n_total=n_total, n_kept=len(ep), retention=len(ep) / n_total, bads=bads,
                n_ica_comp=rank, n_ica_excluded=len(excl))
    return ep.get_data(), meta


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    metas = {}
    for p in sorted(glob.glob(os.path.join(RAW_DIR, "sub*_*.txt"))):
        name = os.path.basename(p)[:-4]
        data, meta = process(p)
        np.save(os.path.join(OUT_DIR, name + ".npy"), data.astype(np.float32))
        metas[name] = meta
        print(name, meta, flush=True)
    with open(os.path.join(OUT_DIR, "meta.json"), "w") as f:
        json.dump(metas, f, indent=1)


if __name__ == "__main__":
    main()
