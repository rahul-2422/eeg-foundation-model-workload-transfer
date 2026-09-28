# Full 29-subject preprocessing for the Wang et al. (SCDA) reproduction thread, all 6 task-level
# files needed for the complete 3x3 n-back-pairing x MATB-pairing ablation grid (PROGRESS.md
# B2's addendum): 0/1/2-back and MATBeasy/med/diff. Supersedes pilot_preprocess.py's 5-subject,
# 4-file subset - same Wang-style 2s epoching, same reused FASTER cleaning.
#
# Checkpoints per-file (not just per-label): an unplanned reboot mid-run once lost ~2.3 hours of
# progress because the previous version only wrote output after all 87 files in a label finished.
# Each recording's cleaned epochs are now saved immediately under
# full_wang/<label>/<safe_path>.pkl, and already-saved files are skipped on restart.
import hashlib
import os
import pickle as pkl

from cogbci_preprocessing import get_task_filepaths
from cogbci_preprocessing_wang import eeg_preprocessor_fixed

TASK_STEMS = {
    "nback_0": "zeroBACK",
    "nback_1": "oneBACK",
    "nback_2": "twoBACK",
    "matb_easy": "MATBeasy",
    "matb_med": "MATBmed",
    "matb_diff": "MATBdiff",
}


def _checkpoint_name(path):
    """Short, filesystem-safe, collision-resistant name for one recording's checkpoint file."""
    return hashlib.sha1(path.encode()).hexdigest()[:16] + ".pkl"


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "raw")
    out_root = os.path.join(os.path.dirname(__file__), "..", "data", "cogbci", "full_wang")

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

            epochs = eeg_preprocessor_fixed(p)
            with open(ckpt_path, "wb") as f:
                pkl.dump((p, epochs), f)
            print(f"  [{i+1}/{len(paths)}] done: {p}")
