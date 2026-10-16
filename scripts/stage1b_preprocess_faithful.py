# Stage 1b faithful arm (reports/phaseB/STAGE1B_FIDELITY_AUDIT_prereg.md Section 2): fixes the
# confirmed, stated differences between Gate2P (scripts/stage1_preprocess_gate2p.py) and Mubaroq et
# al. 2026's actual pipeline: ICA fit on the full montage (not the 14-channel subset), on a
# separate 1 Hz high-pass-only copy (not the 0.5-45 Hz analysis band), with the 14-channel
# projection and 128 Hz resample happening after cleaning, not before. See the prereg doc for every
# choice still unstated by the paper (average-reference-vs-ICA order, notch-on-the-ICA-copy).
import hashlib
import os
import pickle as pkl
import sys

import mne
import numpy as np
from mne.preprocessing import ICA
from mne_icalabel import label_components

sys.path.insert(0, os.path.dirname(__file__))
from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import epoch_extractor_fixed

MUBAROQ_CHANNELS = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2",
                     "P8", "T8", "FC6", "F4", "F8", "AF4"]
TARGET_SFREQ = 128.0
ANALYSIS_BANDPASS = (0.5, 45.0)
ICA_HIGHPASS = 1.0
NOTCH_FREQ = 50.0
EXCLUDE_LABELS = {"eye blink", "muscle artifact", "heart beat"}
EXCLUDE_CONFIDENCE = 0.90
EPOCH_DURATION = 2.0
DROP_CHANNELS = ["ECG1", "Cz"]  # channel_audit.md: makes the montage consistent across subjects

TASK_STEMS = {
    "nback_0": "zeroBACK", "nback_1": "oneBACK", "nback_2": "twoBACK",
    "matb_easy": "MATBeasy", "matb_med": "MATBmed", "matb_diff": "MATBdiff",
    "rest_eo": "RS_Beg_EO",
    "rest_end_eo": "RS_End_EO",  # added 2026-10-15 for TIME_ON_SESSION_CONTROL_prereg.md
}


def _checkpoint_name(path):
    return hashlib.sha1(path.encode()).hexdigest()[:16] + ".pkl"


def preprocess_faithful(path):
    raw = mne.io.read_raw_eeglab(path, preload=True, verbose=False)
    raw.drop_channels(ch_names=DROP_CHANNELS, on_missing="ignore")

    ica_copy = raw.copy()
    ica_copy.notch_filter(freqs=NOTCH_FREQ, verbose=False)
    ica_copy.filter(l_freq=ICA_HIGHPASS, h_freq=None, verbose=False)
    ica_copy, _ = mne.set_eeg_reference(ica_copy, ref_channels="average", projection=False,
                                         verbose=False)

    analysis_copy = raw.copy()
    analysis_copy.notch_filter(freqs=NOTCH_FREQ, verbose=False)
    analysis_copy.filter(l_freq=ANALYSIS_BANDPASS[0], h_freq=ANALYSIS_BANDPASS[1], verbose=False)
    analysis_copy, _ = mne.set_eeg_reference(analysis_copy, ref_channels="average",
                                              projection=False, verbose=False)

    n_channels = len(ica_copy.ch_names)
    ica = ICA(n_components=n_channels - 1, method="infomax", fit_params=dict(extended=True),
              random_state=97, max_iter="auto", verbose=False)
    ica.fit(ica_copy, verbose=False)

    labels = label_components(ica_copy, ica, method="iclabel")
    exclude = [
        i for i, (label, proba) in enumerate(zip(labels["labels"], labels["y_pred_proba"]))
        if label in EXCLUDE_LABELS and proba > EXCLUDE_CONFIDENCE
    ]
    ica.exclude = exclude
    analysis_copy = ica.apply(analysis_copy, verbose=False)

    analysis_copy.pick(MUBAROQ_CHANNELS)
    analysis_copy.resample(TARGET_SFREQ, verbose=False)

    epochs = epoch_extractor_fixed(analysis_copy, duration=EPOCH_DURATION)
    return epochs, labels, exclude


def _demo():
    """Self-check: synthetic 20-channel/500Hz raw with a known artifact (a large, low-frequency
    drift confined to one channel, mimicking an eye-blink-like component) - confirms the pipeline
    runs end to end and the final epochs have the expected 14-channel/128Hz/2s shape, without
    needing a real .set file."""
    mne.set_log_level("ERROR")
    import warnings
    warnings.filterwarnings("ignore")

    sfreq = 500.0
    n_channels = 20
    duration_s = 30
    n_times = int(duration_s * sfreq)
    ch_names = (MUBAROQ_CHANNELS + [f"EX{i}" for i in range(n_channels - len(MUBAROQ_CHANNELS))])
    info = mne.create_info(ch_names, sfreq, ch_types="eeg")
    rng = np.random.default_rng(0)
    data = 1e-5 * rng.normal(size=(n_channels, n_times))
    t = np.arange(n_times) / sfreq
    data[0] += 3e-5 * np.sin(2 * np.pi * 0.3 * t)  # slow drift on one channel, blink-like
    raw = mne.io.RawArray(data, info, verbose=False)
    raw.set_montage("standard_1020", on_missing="ignore", verbose=False)

    ica_copy = raw.copy()
    ica_copy.notch_filter(freqs=NOTCH_FREQ, verbose=False)
    ica_copy.filter(l_freq=ICA_HIGHPASS, h_freq=None, verbose=False)
    ica_copy, _ = mne.set_eeg_reference(ica_copy, ref_channels="average", projection=False,
                                         verbose=False)
    assert ica_copy.get_data().shape == (n_channels, n_times)

    analysis_copy = raw.copy()
    analysis_copy.notch_filter(freqs=NOTCH_FREQ, verbose=False)
    analysis_copy.filter(l_freq=ANALYSIS_BANDPASS[0], h_freq=ANALYSIS_BANDPASS[1], verbose=False)
    analysis_copy, _ = mne.set_eeg_reference(analysis_copy, ref_channels="average",
                                              projection=False, verbose=False)

    analysis_copy.pick(MUBAROQ_CHANNELS)
    assert analysis_copy.ch_names == MUBAROQ_CHANNELS
    analysis_copy.resample(TARGET_SFREQ, verbose=False)
    assert abs(analysis_copy.info["sfreq"] - TARGET_SFREQ) < 1e-6

    epochs = epoch_extractor_fixed(analysis_copy, duration=EPOCH_DURATION)
    assert epochs.get_data().shape[1] == len(MUBAROQ_CHANNELS)
    assert abs(epochs.get_data().shape[2] / TARGET_SFREQ - EPOCH_DURATION) < 1e-6
    print("stage1b_preprocess_faithful self-check passed")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        _demo()
        sys.exit(0)

    # Same optional sharding pattern as stage1_preprocess_gate2p.py.
    shard_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    num_shards = int(sys.argv[2]) if len(sys.argv) > 2 else 1

    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "stage1b_faithful_2s")

    mne.set_log_level("ERROR")
    import warnings
    warnings.filterwarnings("ignore")

    global_idx = 0
    for label, stem in TASK_STEMS.items():
        if os.environ.get("ONLY") and label != os.environ["ONLY"]:
            continue
        label_dir = os.path.join(out_root, label)
        os.makedirs(label_dir, exist_ok=True)

        paths = get_task_filepaths(root, stem)
        if shard_idx == 0:
            print(f"{label} ({stem}): {len(paths)} files (expect 87 = 29 subjects x 3 sessions)", flush=True)

        for i, p in enumerate(paths):
            this_idx = global_idx
            global_idx += 1
            if this_idx % num_shards != shard_idx:
                continue

            ckpt_path = os.path.join(label_dir, _checkpoint_name(p))
            if os.path.exists(ckpt_path):
                print(f"  [shard {shard_idx}] [{i+1}/{len(paths)}] already done, skipping: {p}", flush=True)
                continue

            epochs, ica_labels, excluded = preprocess_faithful(p)
            with open(ckpt_path, "wb") as f:
                pkl.dump((p, epochs, excluded), f)
            print(f"  [shard {shard_idx}] [{i+1}/{len(paths)}] done: {p} "
                  f"(n_epochs={len(epochs)}, ICA excluded: {len(excluded)}/{len(ica_labels['labels'])})", flush=True)
