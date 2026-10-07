# Phase A2 (execution plan v2 (`PLAN.md`) Section 4, A2): Arm 1 = this project's own FASTER pipeline, at the
# 5s epoch duration A2's spec calls for (vs. 2s for the Wang/SCDA thread) and resampled to 250 Hz
# (A2's stated spec; raw COG-BCI is natively 500 Hz - see PROGRESS.md). Same per-file checkpointed
# pattern as full_preprocess_wang.py/preprocess_resting_state.py - no architecture change from the
# existing FASTER pipeline, just duration=5.0 and an added resample step (A0 already identified
# this as the plan for Arm 1 - see reports/phaseA/A0_setup.md).
import hashlib
import os
import pickle as pkl

from cogbci_preprocessing import get_task_filepaths, read_filter, faster_artifact_correction
from cogbci_preprocessing_wang import epoch_extractor_fixed

TASK_STEMS = {
    "nback_0": "zeroBACK", "nback_1": "oneBACK", "nback_2": "twoBACK",
    "matb_easy": "MATBeasy", "matb_med": "MATBmed", "matb_diff": "MATBdiff",
}
TARGET_SFREQ = 250.0


def _checkpoint_name(path):
    return hashlib.sha1(path.encode()).hexdigest()[:16] + ".pkl"


def preprocess_arm1(path):
    eeg = read_filter(filepath=path)
    eeg.resample(TARGET_SFREQ, verbose=False)
    epochs = epoch_extractor_fixed(eeg, duration=5.0)
    return faster_artifact_correction(epochs=epochs)


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "a2_arm1_5s")

    for label, stem in TASK_STEMS.items():
        label_dir = os.path.join(out_root, label)
        os.makedirs(label_dir, exist_ok=True)

        paths = get_task_filepaths(root, stem)
        print(f"{label} ({stem}): {len(paths)} files (expect 87 = 29 subjects x 3 sessions)")

        for i, p in enumerate(paths):
            ckpt_path = os.path.join(label_dir, _checkpoint_name(p))
            if os.path.exists(ckpt_path):
                print(f"  [{i+1}/{len(paths)}] already done, skipping: {p}")
                continue

            epochs = preprocess_arm1(p)
            with open(ckpt_path, "wb") as f:
                pkl.dump((p, epochs), f)
            print(f"  [{i+1}/{len(paths)}] done: {p}")
