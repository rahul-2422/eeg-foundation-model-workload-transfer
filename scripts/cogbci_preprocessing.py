# Reused as-is from the MINDSCOPE preprocessing pipeline,
# same COG-BCI Zenodo dataset, per this project's PLAN.md. Written against mne==1.6.1 +
# mne-faster; not yet re-verified against this project's mne==1.13.2 pin or run end-to-end here.
import os
import mne
import pickle as pkl
from glob import glob
from mne_faster import (
    find_bad_epochs,
    find_bad_channels,
    find_bad_components,
    find_bad_channels_in_epochs,
)


# MSDG-FT (per the MSDG-FT paper) only uses CogBCI's n-back task, 3 classes (low/med/high).
# Rewritten for the actual Zenodo release layout: <root>/sub-XX/ses-{S1,S2,S3}/eeg/{zero,one,two}BACK.set
# (MINDSCOPE's original get_and_segregate_filepaths() assumed a flattened, differently-named
# dataset copy that doesn't match this layout — see PROGRESS.md).
NBACK_LABELS = {"zeroBACK": 0, "oneBACK": 1, "twoBACK": 2}


def get_task_filepaths(root, stem):
    """Generic single-stem file discovery (e.g. stem='MATBeasy' or 'twoBACK'), for tasks outside
    the n-back-only scope get_and_segregate_filepaths() below was originally built for (e.g. the
    Wang et al. cross-task thread also needs MATB-II files). Same recursive-glob rationale."""
    return sorted(glob(os.path.join(root, "**", "ses-*", "eeg", f"{stem}.set"), recursive=True))


def get_and_segregate_filepaths(root):
    """root: path to the extracted CogBCI dataset (contains sub-XX/ dirs).
    Returns {label: [filepaths]} for the three n-back conditions, across all subjects/sessions.

    Nesting depth is inconsistent across the original per-subject zips: sub-01/sub-02 extract as
    sub-XX/ses-*/eeg/*.set, but most others (verified: sub-03 onward) extract one level deeper as
    sub-XX/sub-XX/ses-*/eeg/*.set (confirmed present in the zip's own path listing, not an artifact
    of extraction). "**" makes discovery robust to that rather than assuming one fixed depth."""
    files_by_label = {}
    for stem, label in NBACK_LABELS.items():
        files_by_label[label] = sorted(
            glob(os.path.join(root, "**", "ses-*", "eeg", f"{stem}.set"), recursive=True)
        )
    return files_by_label


def read_filter(filepath):
    # reading data from set file
    raw = mne.io.read_raw_eeglab(filepath, preload=True, verbose=False)

    # dropping ecg1 and cz channels as cz is not present in all samples
    raw.drop_channels(
        ch_names=["ECG1", "Cz"],
        on_missing="ignore",  # can be set to raise, warn or ignore
    )

    # applying high pass filter with threshold 1hz
    high_pass_filtered_eeg = raw.filter(
        l_freq=1,
        h_freq=None,
        n_jobs=4,
        verbose=False,
    )

    # notch filtering with threshold 50hz
    filtered_eeg = high_pass_filtered_eeg.notch_filter(
        freqs=50,
        verbose=False,
    )

    return filtered_eeg


def eeg_event_extractor(filtered_eeg, task):
    # specifying the events to be included in annotations
    include_annots = [f"6{task}21", f"6{task}22"]

    # include only the specified events in the annotations
    include_mask = [
        annot in include_annots for annot in filtered_eeg.annotations.description
    ]

    included_annotations = mne.Annotations(
        onset=filtered_eeg.annotations.onset[include_mask],
        duration=filtered_eeg.annotations.duration[include_mask],
        description=filtered_eeg.annotations.description[include_mask],
    )
    filtered_eeg.set_annotations(included_annotations)

    # setting default eeg reference
    filtered_eeg, _ = mne.set_eeg_reference(
        filtered_eeg, ref_channels=[], copy=False, verbose=False
    )

    # extract events from the annotations and exclude any events not considered for epoching
    events, _ = mne.events_from_annotations(
        raw=filtered_eeg,
        event_id=None,
        verbose=False,
    )

    events = events[events[:, 2] <= len(include_annots)]
    event_id = {include_annots[i]: i + 1 for i in range(len(include_annots))}

    return events, event_id


def epoch_extractor(filtered_eeg, task):
    if task == "r":
        epochs = mne.make_fixed_length_epochs(
            raw=filtered_eeg,
            duration=1,
            preload=True,
            overlap=0.59,
            verbose=False,
        )

    else:
        events, event_id = eeg_event_extractor(filtered_eeg, task)

        # specify the time window for the epochs
        tmin, tmax = -0.05, 0.95

        epochs = mne.Epochs(
            raw=filtered_eeg,
            events=events,
            event_id=event_id,
            tmin=tmin,
            tmax=tmax,
            baseline=(None, 0),
            preload=True,
            verbose=False,
        )

    return epochs


def mark_and_interpolate_bad_chnls(epochs):
    epochs.info["bads"] = find_bad_channels(
        epochs=epochs,
        eeg_ref_corr=False,
    )

    if len(epochs.info["bads"]) > 0:
        epochs.interpolate_bads()

    return epochs


def mark_and_drop_bad_epochs(epochs):
    bad_epochs = find_bad_epochs(
        epochs=epochs,
    )

    if len(bad_epochs) > 0:
        epochs.drop(bad_epochs)

    return epochs


def clean_bad_ica_components(epochs):
    ica = mne.preprocessing.ICA(0.99999999).fit(epochs)
    ica.exclude = find_bad_components(
        ica,
        epochs,
        use_metrics=["kurtosis", "power_gradient", "hurst", "median_gradient"],
    )

    ica.apply(epochs)

    # Need to re-baseline data after ICA transformation
    epochs.apply_baseline(epochs.baseline)

    return epochs


def interpolate_bad_channels_per_epoch(epochs):
    bad_channels_per_epoch = find_bad_channels_in_epochs(
        epochs=epochs,
        eeg_ref_corr=False,
    )

    for i, b in enumerate(bad_channels_per_epoch):
        if len(b) > 0:
            ep = epochs[i]
            ep.info["bads"] = b
            ep.interpolate_bads()
            epochs._data[i, :, :] = ep._data[0, :, :]

    return epochs


def faster_artifact_correction(epochs):
    # Clean the data using FASTER

    # Step 1: mark and interpolate bad channels
    channel_interpolated_epochs = mark_and_interpolate_bad_chnls(epochs)

    # Step 2: mark and drop bad epochs
    good_epochs = mark_and_drop_bad_epochs(channel_interpolated_epochs)

    # Step 3: mark bad ICA components (using the build-in MNE functionality for this)
    cleaned_epochs = clean_bad_ica_components(good_epochs)

    # Step 4: mark bad channels for each epoch and interpolate them.
    interpolated_channels_per_epoch = interpolate_bad_channels_per_epoch(cleaned_epochs)

    return interpolated_channels_per_epoch


def eeg_prepocessor(path, task):
    eeg = read_filter(
        filepath=path,
    )

    epochs = epoch_extractor(
        filtered_eeg=eeg,
        task=task,
    )

    cleaned_epochs = faster_artifact_correction(
        epochs=epochs,
    )

    return cleaned_epochs


if __name__ == "__main__":
    # Verified against real data: each {zero,one,two}BACK.set carries trial-level annotations
    # '6{label}21'/'6{label}22' (~96/~48 per recording) matching MINDSCOPE's f"6{task}21" scheme
    # exactly, so eeg_event_extractor/epoch_extractor need no changes beyond the task digit.
    files_by_label = get_and_segregate_filepaths(
        os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    )

    out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "preprocessed")
    os.makedirs(out_dir, exist_ok=True)

    for label, paths in files_by_label.items():
        label_epochs = [eeg_prepocessor(p, task=str(label)) for p in paths]
        with open(os.path.join(out_dir, f"nback_{label}_epochs.pkl"), "wb") as f:
            pkl.dump(label_epochs, f)
