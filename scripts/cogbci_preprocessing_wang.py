# CogBCI preprocessing for the Wang et al. 2024 (SCDA) reproduction thread - reuses read_filter/
# faster_artifact_correction/get_and_segregate_filepaths from cogbci_preprocessing.py (the same
# MINDSCOPE-derived, FASTER-based cleaning PLAN.md mandates reusing) but with Wang et al.'s own
# fixed 2-second epoching instead of the trial-locked ~1s epochs used for the (now secondary)
# MSDG-FT thread. These are two genuinely different epoch schemes for two different comparisons -
# not a replacement for cogbci_preprocessing.py's existing output.
import os
import pickle as pkl

import mne

from cogbci_preprocessing import (
    get_and_segregate_filepaths,
    read_filter,
    faster_artifact_correction,
)


def epoch_extractor_fixed(filtered_eeg, duration=2.0):
    """Wang et al. Section II.B: 'continuous EEG signals were segmented into 2-second intervals.'
    No overlap stated for the segmentation itself (Welch's 50% overlap, applied later in
    psd_features.py, is a separate spectral-estimation detail within each 2s segment)."""
    return mne.make_fixed_length_epochs(
        raw=filtered_eeg, duration=duration, preload=True, overlap=0.0, verbose=False,
    )


def eeg_preprocessor_fixed(path, duration=2.0):
    eeg = read_filter(filepath=path)
    epochs = epoch_extractor_fixed(eeg, duration=duration)
    return faster_artifact_correction(epochs=epochs)


if __name__ == "__main__":
    files_by_label = get_and_segregate_filepaths(
        os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    )

    out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "preprocessed_wang")
    os.makedirs(out_dir, exist_ok=True)

    for label, paths in files_by_label.items():
        label_epochs = [eeg_preprocessor_fixed(p) for p in paths]
        with open(os.path.join(out_dir, f"nback_{label}_epochs_2s.pkl"), "wb") as f:
            pkl.dump(label_epochs, f)
