# Phase A2 (execution plan v2 (`PLAN.md`) Section 4, A2): Arm 2 = Hinss-matched cleaning. Per the plan's table:
# "channel interpolation at 2 SD, full-rank average reference, ICA with ICLabel, remove eye,
# muscle and heart components above 90% confidence."
#
# The "2 SD" bad-channel criterion has no stated formula anywhere available to this project - see
# PROGRESS.md, Blocker B9. Using a clearly-marked placeholder (Interpretation, not Hinss et al.'s actual
# criterion) so the rest of Arm 2 isn't blocked on it: flag a channel bad if its broadband variance
# over the continuous recording is more than 2 SD from the across-channel mean variance.
#
# ICLabel's own documentation (mne_icalabel.iclabel.iclabel_label_components docstring) states its
# exact prerequisites: extended-infomax ICA, common-average reference, 1-100 Hz bandpass. Adding
# the 100 Hz low-pass here (not in read_filter(), which the Wang/SCDA thread and Arm 1 also use and
# which only high-pass + notch filters) since it's specific to ICLabel compatibility, not a general
# project-wide filtering choice.
#
# Full-rank average reference: averaging over all channels with no reference channel added back
# loses one degree of freedom. Standard fix (not Hinss-specific, but the standard way to make an
# average reference "full rank" for ICA): fit ICA with n_components = n_channels - 1.
import hashlib
import os
import pickle as pkl
import sys

import mne
import numpy as np
from mne.preprocessing import ICA
from mne_icalabel import label_components

from cogbci_preprocessing import get_task_filepaths, read_filter
from cogbci_preprocessing_wang import epoch_extractor_fixed

TASK_STEMS = {
    "nback_0": "zeroBACK", "nback_1": "oneBACK", "nback_2": "twoBACK",
    "matb_easy": "MATBeasy", "matb_med": "MATBmed", "matb_diff": "MATBdiff",
}
TARGET_SFREQ = 250.0
EXCLUDE_LABELS = {"eye blink", "muscle artifact", "heart beat"}
EXCLUDE_CONFIDENCE = 0.90


def _checkpoint_name(path):
    return hashlib.sha1(path.encode()).hexdigest()[:16] + ".pkl"


def interpolate_bad_channels_2sd(raw):
    """Placeholder bad-channel criterion per PROGRESS.md, Blocker B9 - Interpretation, not a verified
    reproduction of Hinss et al.'s exact formula."""
    data = raw.get_data(picks="eeg")
    variances = data.var(axis=1)
    z = (variances - variances.mean()) / variances.std()
    bad_idx = np.where(np.abs(z) > 2.0)[0]
    eeg_picks = mne.pick_types(raw.info, eeg=True)
    bad_names = [raw.ch_names[eeg_picks[i]] for i in bad_idx]
    raw.info["bads"] = bad_names
    if bad_names:
        raw.interpolate_bads(reset_bads=True, verbose=False)
    return raw, bad_names


def preprocess_arm2(path):
    eeg = read_filter(filepath=path)
    eeg.filter(l_freq=None, h_freq=100.0, verbose=False)  # ICLabel prerequisite: 1-100 Hz bandpass
    eeg.resample(TARGET_SFREQ, verbose=False)

    eeg, bad_channels = interpolate_bad_channels_2sd(eeg)

    eeg, _ = mne.set_eeg_reference(eeg, ref_channels="average", projection=False, verbose=False)

    n_channels = len(mne.pick_types(eeg.info, eeg=True))
    ica = ICA(n_components=n_channels - 1, method="infomax", fit_params=dict(extended=True),
              random_state=97, max_iter="auto", verbose=False)
    ica.fit(eeg, verbose=False)

    labels = label_components(eeg, ica, method="iclabel")
    exclude = [
        i for i, (label, proba) in enumerate(zip(labels["labels"], labels["y_pred_proba"]))
        if label in EXCLUDE_LABELS and proba > EXCLUDE_CONFIDENCE
    ]
    ica.exclude = exclude
    eeg = ica.apply(eeg, verbose=False)

    epochs = epoch_extractor_fixed(eeg, duration=5.0)
    return epochs, bad_channels, labels, exclude


if __name__ == "__main__":
    # Optional sharding for running several workers in parallel across free CPU cores: `python
    # a2_preprocess_arm2.py <shard_idx> <num_shards>` has this worker handle only the files whose
    # flat global index (across all labels, in a fixed order) is `== shard_idx (mod num_shards)`.
    # Disjoint by construction - no two shards ever touch the same file, no checkpoint race.
    # Already-done files are skipped near-instantly by every shard regardless of partitioning.
    shard_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    num_shards = int(sys.argv[2]) if len(sys.argv) > 2 else 1

    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "a2_arm2_5s")

    global_idx = 0
    for label, stem in TASK_STEMS.items():
        label_dir = os.path.join(out_root, label)
        os.makedirs(label_dir, exist_ok=True)

        paths = get_task_filepaths(root, stem)
        if shard_idx == 0:
            print(f"{label} ({stem}): {len(paths)} files (expect 87 = 29 subjects x 3 sessions)")

        for i, p in enumerate(paths):
            this_idx = global_idx
            global_idx += 1
            if this_idx % num_shards != shard_idx:
                continue

            ckpt_path = os.path.join(label_dir, _checkpoint_name(p))
            if os.path.exists(ckpt_path):
                print(f"  [shard {shard_idx}] [{i+1}/{len(paths)}] already done, skipping: {p}")
                continue

            epochs, bad_channels, ica_labels, excluded = preprocess_arm2(p)
            with open(ckpt_path, "wb") as f:
                pkl.dump((p, epochs, bad_channels, excluded), f)
            print(f"  [shard {shard_idx}] [{i+1}/{len(paths)}] done: {p} "
                  f"(bad channels: {bad_channels}, ICA excluded: {len(excluded)}/{len(ica_labels['labels'])})")
