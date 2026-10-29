# Pre-registered sensitivity arm "EOG-proxy on COG-BCI" (PROTOCOL.md Sec. 15; implementation notes item 20 d): the STEW cleaning method (scripts/stew_anchor_preprocess.py: MAD bad-channel
# detection + interpolation on the 14 channels, average reference, ICA on a 1 Hz copy with EOG proxy = mean(AF3, AF4) at |z| > 3, 2 s epochs, 200 uV peak-to-peak epoch rejection) applied to COG-BCI's own
# 14 Emotiv channels (picked FIRST, no full-montage ICA, no ICLabel). Same file set, labels and checkpoint layout as stage1b_preprocess_faithful.py so epoch_store can build the T3 store from it.
# Notch 50 Hz and 0.5-45 Hz band-pass as in both arms; resample to 128 Hz after cleaning (as the faithful COG-BCI arm).  Usage: SHARD=i/N python cogbci_eogproxy_preprocess.py
import hashlib, json, os, pickle as pkl, sys, time
import mne
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import epoch_extractor_fixed
from stage1b_preprocess_faithful import MUBAROQ_CHANNELS, DROP_CHANNELS, TASK_STEMS, NOTCH_FREQ, ANALYSIS_BANDPASS, TARGET_SFREQ, EPOCH_DURATION

MAD_Z, FLAT_PTP, REJECT_PTP = 3.5, 1e-6, 200e-6          # STEW pipeline constants (stew_anchor_preprocess.py)
LABELS = {"rest_eo": "RS_Beg_EO", "matb_diff": "MATBdiff", "nback_2": "twoBACK"}   # the three conditions the T3 (harmonized extreme) task uses
OUT_ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "stage1b_eogproxy_2s")


def preprocess_eogproxy(path):
    raw = mne.io.read_raw_eeglab(path, preload=True, verbose=False)
    raw.drop_channels(ch_names=DROP_CHANNELS, on_missing="ignore"); raw.pick(MUBAROQ_CHANNELS); raw.set_montage("standard_1020", on_missing="ignore", verbose=False)
    raw.notch_filter(NOTCH_FREQ, verbose=False); raw.filter(*ANALYSIS_BANDPASS, verbose=False)
    ptp = np.ptp(raw.get_data(), axis=1); lp = np.log10(np.maximum(ptp, 1e-12))
    z = 0.6745 * (lp - np.median(lp)) / (np.median(np.abs(lp - np.median(lp))) + 1e-12)
    bads = [MUBAROQ_CHANNELS[i] for i in range(14) if abs(z[i]) > MAD_Z or ptp[i] < FLAT_PTP]
    raw.info["bads"] = bads
    if bads: raw.interpolate_bads(reset_bads=True, verbose=False)
    raw.set_eeg_reference("average", projection=False, verbose=False)
    hp = raw.copy().filter(1.0, None, verbose=False)
    proxy = hp.get_data(picks=["AF3", "AF4"]).mean(axis=0, keepdims=True)
    hp.add_channels([mne.io.RawArray(proxy, mne.create_info(["EOGP"], hp.info["sfreq"], "eog"), verbose=False)], force_update_info=True)
    sv = np.linalg.svd(hp.get_data(picks="eeg"), compute_uv=False); rank = int((sv > 1e-6 * sv[0]).sum())
    ica = mne.preprocessing.ICA(n_components=rank, method="infomax", fit_params=dict(extended=True), random_state=97, max_iter="auto", verbose=False)
    ica.fit(hp, picks="eeg", verbose=False)
    excl, _ = ica.find_bads_eog(hp, ch_name="EOGP", threshold=3.0, measure="zscore", verbose=False)
    ica.exclude = excl; clean = ica.apply(raw.copy(), verbose=False); clean.resample(TARGET_SFREQ, verbose=False)
    ep = epoch_extractor_fixed(clean, duration=EPOCH_DURATION); n_total = len(ep); ep.drop_bad(reject=dict(eeg=REJECT_PTP), verbose=False)
    return ep, dict(n_total=n_total, n_kept=len(ep), bads=bads, n_ica_comp=rank, n_ica_excluded=len(excl)), list(excl)


if __name__ == "__main__":
    mne.set_log_level("ERROR"); import warnings; warnings.filterwarnings("ignore")
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw"); shard = os.environ.get("SHARD", "0/1"); si, sn = map(int, shard.split("/")); only = os.environ.get("ONLY_FILES")
    gi = 0
    for label, stem in LABELS.items():
        d = os.path.join(OUT_ROOT, label); os.makedirs(d, exist_ok=True)
        for p in get_task_filepaths(root, stem):
            gi += 1
            if (gi - 1) % sn != si: continue
            ck = os.path.join(d, hashlib.sha1(p.encode()).hexdigest()[:16] + ".pkl")
            if os.path.exists(ck): continue
            t0 = time.time(); ep, meta, excl = preprocess_eogproxy(p)
            pkl.dump((p, ep, excl, meta), open(ck + ".tmp", "wb")); os.replace(ck + ".tmp", ck)
            print(f"{label} {os.path.basename(p)} done in {time.time() - t0:.0f}s  {meta}", flush=True)
            if only: sys.exit(0)
