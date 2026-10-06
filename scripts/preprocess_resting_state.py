# Phase A1 (PLAN.md): preprocess COG-BCI's resting-state recordings for the eyes-closed
# vs. eyes-open alpha positive control. Same Wang-style 2s-epoch FASTER pipeline as
# full_preprocess_wang.py, same per-file checkpointing (an earlier run lost ~2.3hrs of progress to
# an unplanned reboot before that fix existed - not repeating that mistake here).
import hashlib
import os
import pickle as pkl

from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import eeg_preprocessor_fixed

RS_STEMS = {
    "rs_beg_ec": "RS_Beg_EC",  # eyes closed, start of session
    "rs_beg_eo": "RS_Beg_EO",  # eyes open, start of session
}


def _checkpoint_name(path):
    return hashlib.sha1(path.encode()).hexdigest()[:16] + ".pkl"


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "resting_state")

    for label, stem in RS_STEMS.items():
        label_dir = os.path.join(out_root, label)
        os.makedirs(label_dir, exist_ok=True)

        paths = get_task_filepaths(root, stem)
        print(f"{label} ({stem}): {len(paths)} files (expect 87 = 29 subjects x 3 sessions)")

        for i, p in enumerate(paths):
            ckpt_path = os.path.join(label_dir, _checkpoint_name(p))
            if os.path.exists(ckpt_path):
                print(f"  [{i+1}/{len(paths)}] already done, skipping: {p}")
                continue

            epochs = eeg_preprocessor_fixed(p)
            with open(ckpt_path, "wb") as f:
                pkl.dump((p, epochs), f)
            print(f"  [{i+1}/{len(paths)}] done: {p}")
